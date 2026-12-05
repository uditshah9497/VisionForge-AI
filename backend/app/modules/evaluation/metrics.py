"""
VisionForge AI Evaluation Metrics Module
Implements comprehensive evaluation metrics including Accuracy, Precision, Recall, F1, MAE, IoU.
"""

import math
from typing import Dict, List, Any, Tuple, Optional
from collections import defaultdict


class MetricsCalculator:
    """Calculate comprehensive evaluation metrics for model benchmarking."""

    @staticmethod
    def calculate_accuracy(correct_count: int, total_count: int) -> float:
        """Calculate simple accuracy: correct / total."""
        if total_count == 0:
            return 0.0
        return round(correct_count / total_count, 4)

    @staticmethod
    def calculate_precision_recall_f1(
        responses: List[Dict[str, Any]],
        category: Optional[str] = None
    ) -> Dict[str, float]:
        """
        Calculate Precision, Recall, and F1 for a category.
        
        For multi-class: macro-average across all categories
        For binary: standard P/R/F1 calculation
        """
        # Filter by category if specified
        if category:
            filtered = [r for r in responses if r.get("category") == category]
        else:
            filtered = responses

        if not filtered:
            return {"precision": 0.0, "recall": 0.0, "f1": 0.0}

        # For each question, we have one prediction per model
        # Treat as binary: correct (TP) or incorrect (FP/FN)
        true_positives = sum(1 for r in filtered if r.get("is_correct", False))
        false_positives = 0  # Not applicable in single-label case
        false_negatives = len(filtered) - true_positives
        
        # For multi-class precision/recall, we average across categories
        precision = (
            true_positives / (true_positives + false_positives)
            if (true_positives + false_positives) > 0
            else 0.0
        )
        recall = (
            true_positives / (true_positives + false_negatives)
            if (true_positives + false_negatives) > 0
            else 0.0
        )
        f1 = (
            2 * (precision * recall) / (precision + recall)
            if (precision + recall) > 0
            else 0.0
        )

        return {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4)
        }

    @staticmethod
    def calculate_per_category_metrics(responses: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
        """Calculate precision, recall, F1 for each category separately."""
        categories = set(r.get("category") for r in responses if r.get("category"))
        metrics = {}

        for cat in categories:
            cat_responses = [r for r in responses if r.get("category") == cat]
            if cat_responses:
                cat_metrics = MetricsCalculator.calculate_precision_recall_f1(cat_responses, category=cat)
                accuracy = MetricsCalculator.calculate_accuracy(
                    sum(1 for r in cat_responses if r.get("is_correct")),
                    len(cat_responses)
                )
                metrics[cat] = {
                    **cat_metrics,
                    "accuracy": accuracy,
                    "sample_size": len(cat_responses)
                }

        return metrics

    @staticmethod
    def calculate_per_difficulty_metrics(responses: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
        """Calculate metrics for each difficulty level."""
        difficulties = set(r.get("difficulty") for r in responses if r.get("difficulty"))
        metrics = {}

        for diff in difficulties:
            diff_responses = [r for r in responses if r.get("difficulty") == diff]
            if diff_responses:
                diff_metrics = MetricsCalculator.calculate_precision_recall_f1(diff_responses)
                accuracy = MetricsCalculator.calculate_accuracy(
                    sum(1 for r in diff_responses if r.get("is_correct")),
                    len(diff_responses)
                )
                metrics[diff] = {
                    **diff_metrics,
                    "accuracy": accuracy,
                    "sample_size": len(diff_responses)
                }

        return metrics

    @staticmethod
    def calculate_mae(responses: List[Dict[str, Any]], answer_type: str = "integer") -> float:
        """
        Calculate Mean Absolute Error for numeric predictions.
        
        Only applicable for numeric answer_type (integer).
        """
        numeric_responses = []

        for r in responses:
            if r.get("answer_type") == answer_type or answer_type == "integer":
                try:
                    expected = float(r.get("expected_answer", 0))
                    predicted = float(r.get("normalized_answer", 0))
                    numeric_responses.append(abs(expected - predicted))
                except (ValueError, TypeError):
                    # Skip non-numeric responses
                    continue

        if not numeric_responses:
            return 0.0

        mae = sum(numeric_responses) / len(numeric_responses)
        return round(mae, 4)

    @staticmethod
    def calculate_iou(bbox1: List[float], bbox2: List[float]) -> float:
        """
        Calculate Intersection over Union for spatial localization tasks.
        
        bbox format: [x_min, y_min, x_max, y_max]
        Returns IoU in range [0, 1]
        """
        if not bbox1 or not bbox2 or len(bbox1) < 4 or len(bbox2) < 4:
            return 0.0

        x1_min, y1_min, x1_max, y1_max = bbox1[:4]
        x2_min, y2_min, x2_max, y2_max = bbox2[:4]

        # Calculate intersection area
        inter_xmin = max(x1_min, x2_min)
        inter_ymin = max(y1_min, y2_min)
        inter_xmax = min(x1_max, x2_max)
        inter_ymax = min(y1_max, y2_max)

        if inter_xmax < inter_xmin or inter_ymax < inter_ymin:
            # No intersection
            return 0.0

        inter_area = (inter_xmax - inter_xmin) * (inter_ymax - inter_ymin)

        # Calculate union area
        bbox1_area = (x1_max - x1_min) * (y1_max - y1_min)
        bbox2_area = (x2_max - x2_min) * (y2_max - y2_min)
        union_area = bbox1_area + bbox2_area - inter_area

        if union_area == 0:
            return 0.0

        iou = inter_area / union_area
        return round(iou, 4)

    @staticmethod
    def calculate_confidence_interval(
        correct_count: int,
        total_count: int,
        confidence: float = 0.95
    ) -> Tuple[float, float]:
        """
        Calculate confidence interval for accuracy using normal approximation.
        
        Returns: (lower_bound, upper_bound) for 95% CI by default
        """
        if total_count == 0:
            return (0.0, 0.0)

        p = correct_count / total_count
        se = math.sqrt(p * (1 - p) / total_count)

        # Critical value for 95% confidence
        z_scores = {
            0.90: 1.645,
            0.95: 1.96,
            0.99: 2.576
        }
        z = z_scores.get(confidence, 1.96)

        margin = z * se
        lower = max(0.0, p - margin)
        upper = min(1.0, p + margin)

        return (round(lower, 4), round(upper, 4))

    @staticmethod
    def calculate_latency_percentiles(latencies: List[float]) -> Dict[str, float]:
        """Calculate latency percentiles (p50, p95, p99)."""
        if not latencies:
            return {"p50": 0.0, "p95": 0.0, "p99": 0.0, "mean": 0.0, "max": 0.0}

        sorted_latencies = sorted(latencies)
        n = len(sorted_latencies)

        return {
            "mean": round(sum(latencies) / n, 2),
            "median": round(sorted_latencies[n // 2], 2),
            "p50": round(sorted_latencies[int(n * 0.50)], 2),
            "p95": round(sorted_latencies[int(n * 0.95)], 2),
            "p99": round(sorted_latencies[int(n * 0.99)], 2),
            "min": round(min(latencies), 2),
            "max": round(max(latencies), 2)
        }

    @staticmethod
    def calculate_cost_effectiveness(
        total_cost: float,
        overall_accuracy: float,
        total_evaluations: int
    ) -> Dict[str, float]:
        """Calculate cost-effectiveness metrics."""
        if total_evaluations == 0 or overall_accuracy == 0:
            return {
                "cost_per_correct_answer": 0.0,
                "accuracy_per_dollar": 0.0,
                "evaluations_per_dollar": 0.0
            }

        correct_answers = int(overall_accuracy * total_evaluations)
        
        return {
            "cost_per_evaluation": round(total_cost / total_evaluations, 6),
            "cost_per_correct_answer": round(total_cost / correct_answers, 6) if correct_answers > 0 else 0.0,
            "accuracy_per_dollar": round(overall_accuracy * 100 / (total_cost if total_cost > 0 else 1), 2),
            "evaluations_per_dollar": round(total_evaluations / (total_cost if total_cost > 0 else 1), 1)
        }

    @staticmethod
    def calculate_failure_distribution(responses: List[Dict[str, Any]]) -> Dict[str, int]:
        """Analyze failure categories and their frequency."""
        failures = defaultdict(int)

        for r in responses:
            if not r.get("is_correct"):
                failure_cat = r.get("failure_category", "unknown")
                failures[failure_cat] += 1

        return dict(failures)

    @staticmethod
    def compile_comprehensive_metrics(
        responses: List[Dict[str, Any]],
        total_cost: float = 0.0,
        run_duration_seconds: float = 0.0
    ) -> Dict[str, Any]:
        """
        Compile all metrics into a comprehensive report.
        """
        if not responses:
            return {}

        total = len(responses)
        correct = sum(1 for r in responses if r.get("is_correct", False))
        accuracy = MetricsCalculator.calculate_accuracy(correct, total)

        # Latency metrics
        latencies = [r.get("latency_ms", 0) for r in responses]
        latency_stats = MetricsCalculator.calculate_latency_percentiles(latencies)

        # Category metrics
        category_metrics = MetricsCalculator.calculate_per_category_metrics(responses)
        difficulty_metrics = MetricsCalculator.calculate_per_difficulty_metrics(responses)

        # Numeric error metrics
        mae = MetricsCalculator.calculate_mae(responses)

        # Confidence interval
        ci_lower, ci_upper = MetricsCalculator.calculate_confidence_interval(correct, total, 0.95)

        # Cost effectiveness
        cost_metrics = MetricsCalculator.calculate_cost_effectiveness(total_cost, accuracy, total)

        # Failure analysis
        failures = MetricsCalculator.calculate_failure_distribution(responses)

        return {
            "summary": {
                "total_evaluations": total,
                "correct_answers": correct,
                "overall_accuracy": accuracy,
                "confidence_interval_95": {
                    "lower": ci_lower,
                    "upper": ci_upper
                },
                "total_cost_usd": round(total_cost, 6),
                "run_duration_seconds": round(run_duration_seconds, 2)
            },
            "latency": latency_stats,
            "per_category": category_metrics,
            "per_difficulty": difficulty_metrics,
            "accuracy_metrics": {
                "mae": mae  # For numeric predictions
            },
            "cost_effectiveness": cost_metrics,
            "failure_analysis": {
                "failure_categories": failures,
                "failure_rate": round(sum(failures.values()) / total, 4) if total > 0 else 0.0,
                "top_failure": max(failures, key=failures.get) if failures else "none"
            }
        }
