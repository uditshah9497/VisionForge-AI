import uuid
import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from backend.app.modules.evaluation.adapters.base import BaseModelAdapter
from backend.app.modules.evaluation.adapters.gemini_adapter import GeminiAdapter
from backend.app.modules.evaluation.adapters.openai_adapter import OpenAIAdapter
from backend.app.modules.evaluation.adapters.anthropic_adapter import AnthropicAdapter
from backend.app.modules.evaluation.adapters.demo_adapter import DemoAdapter
from backend.app.modules.evaluation.normalizer import normalize_model_response
from backend.app.modules.evaluation.metrics import MetricsCalculator
from backend.app.core.config import GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY
from backend.app.core.security import GroundTruthLeakageDetector, ModelProviderEnum

def get_adapter_for_model(provider: str, model_name: str) -> BaseModelAdapter:
    """Factory to instantiate the appropriate multimodal model adapter."""
    p = provider.lower()
    if p == "gemini":
        if not GEMINI_API_KEY:
            # Fall back to demo with clear labeling
            return DemoAdapter(model_name=f"demo-{model_name} (No API key)")
        return GeminiAdapter(model_name=model_name, api_key=GEMINI_API_KEY)
    elif p == "openai":
        if not OPENAI_API_KEY:
            return DemoAdapter(model_name=f"demo-{model_name} (No API key)")
        return OpenAIAdapter(model_name=model_name, api_key=OPENAI_API_KEY)
    elif p == "anthropic":
        if not ANTHROPIC_API_KEY:
            return DemoAdapter(model_name=f"demo-{model_name} (No API key)")
        return AnthropicAdapter(model_name=model_name, api_key=ANTHROPIC_API_KEY)
    else:
        return DemoAdapter(model_name=model_name or "visionforge-demo-v1")

class EvaluationEngine:
    """Orchestrates benchmark evaluation runs across multimodal models."""

    @staticmethod
    def run_benchmark(
        tasks: List[Dict[str, Any]],
        provider: str = "demo",
        model_name: str = "visionforge-demo-v1"
    ) -> Dict[str, Any]:
        """Execute evaluation for a list of validated tasks.

        tasks: List of dicts, each with keys:
          - question_id
          - category
          - difficulty
          - question_text
          - expected_answer (NOT passed to adapter)
          - answer_type
          - image_path
          
        SECURITY: expected_answer is NEVER passed to model adapter to prevent ground truth leakage.
        """
        # Validate provider
        try:
            provider = ModelProviderEnum.validate(provider)
        except ValueError as e:
            raise ValueError(str(e))

        adapter = get_adapter_for_model(provider, model_name)
        run_id = f"run_{uuid.uuid4().hex[:8]}"
        started_at = datetime.now(timezone.utc)
        started_at_iso = started_at.isoformat()

        responses = []
        total_latency = 0.0
        total_cost = 0.0
        latencies = []

        for task in tasks:
            img_path = task.get("image_path", "")
            q_text = task.get("question_text", "")
            expected = task.get("expected_answer", "")  # STORED locally, never sent to adapter
            atype = task.get("answer_type", "text")
            cat = task.get("category", "identification")
            difficulty = task.get("difficulty", "medium")

            # Build safe context - NEVER includes expected_answer
            safe_context = {
                "category": cat,
                "difficulty": difficulty,
                "question_id": task.get("question_id", ""),
                "scene_id": task.get("scene_id", "")
            }

            # Validate context for ground truth leakage
            try:
                safe_context = GroundTruthLeakageDetector.validate_evaluation_context(safe_context)
            except ValueError as e:
                # This should never happen with our safe_context, but good defensive check
                raise e

            try:
                eval_res = adapter.evaluate(img_path, q_text, context=safe_context)
                raw = eval_res["raw_response"]
                lat = eval_res["latency_ms"]
                cost = eval_res["estimated_cost_usd"]
                p_tokens = eval_res["prompt_tokens"]
                c_tokens = eval_res["completion_tokens"]
            except Exception as e:
                raw = f"API Evaluation Error: {str(e)}"
                lat = 0.0
                cost = 0.0
                p_tokens = 0
                c_tokens = 0

            norm_ans, is_correct, failure = normalize_model_response(raw, expected, atype)

            total_latency += lat
            total_cost += cost
            latencies.append(lat)

            # Audit log this evaluation
            GroundTruthLeakageDetector.audit_evaluation(
                question_id=task.get("question_id", ""),
                model_name=adapter.model_name,
                is_correct=is_correct,
                raw_response=raw,
                context_keys=list(safe_context.keys()),
                timestamp=datetime.now(timezone.utc).isoformat()
            )

            responses.append({
                "question_id": task.get("question_id"),
                "scene_id": task.get("scene_id", ""),
                "category": cat,
                "difficulty": difficulty,
                "question_text": q_text,
                "expected_answer": expected,  # STORED in result for analysis, clearly labeled
                "raw_response": raw,
                "normalized_answer": norm_ans,
                "is_correct": is_correct,
                "latency_ms": lat,
                "prompt_tokens": p_tokens,
                "completion_tokens": c_tokens,
                "estimated_cost_usd": cost,
                "failure_category": failure,
                "answer_type": atype
            })

        # Calculate comprehensive metrics
        total_tasks = len(responses)
        correct_tasks = sum(1 for r in responses if r["is_correct"])
        overall_acc = MetricsCalculator.calculate_accuracy(correct_tasks, total_tasks)
        avg_lat = MetricsCalculator.calculate_latency_percentiles(latencies)["mean"] if latencies else 0.0

        # Compile comprehensive metrics
        comprehensive_metrics = MetricsCalculator.compile_comprehensive_metrics(
            responses,
            total_cost=total_cost,
            run_duration_seconds=(datetime.now(timezone.utc) - started_at).total_seconds()
        )

        # Build backward-compatible metrics dict
        metrics_dict = {}
        cm = comprehensive_metrics
        
        # Add per-category metrics
        for cat, cat_metrics in cm.get("per_category", {}).items():
            metrics_dict[f"acc_{cat}"] = cat_metrics.get("accuracy", 0.0)
        
        # Add per-difficulty metrics
        for diff, diff_metrics in cm.get("per_difficulty", {}).items():
            metrics_dict[f"acc_diff_{diff}"] = diff_metrics.get("accuracy", 0.0)

        completed_at = datetime.now(timezone.utc).isoformat()

        return {
            "run_id": run_id,
            "model_name": adapter.model_name,
            "model_provider": provider,
            "is_demo": adapter.is_demo,
            "total_tasks": total_tasks,
            "evaluated_tasks": total_tasks,
            "overall_accuracy": overall_acc,
            "avg_latency_ms": avg_lat,
            "total_cost_usd": round(total_cost, 6),
            "metrics": metrics_dict,  # Backward compatibility
            "comprehensive_metrics": comprehensive_metrics,  # New comprehensive metrics
            "responses": responses,
            "started_at": started_at_iso,
            "completed_at": completed_at,
            "status": "completed"
        }
