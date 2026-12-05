"""
VisionForge AI Security Module
Implements ground truth leakage prevention, audit logging, and API security measures.
"""

import logging
import hashlib
import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from enum import Enum

# Configure audit logger
audit_logger = logging.getLogger("visionforge.audit")
audit_logger.setLevel(logging.INFO)

class GroundTruthLeakageDetector:
    """Detects and prevents ground truth leakage to models during evaluation."""

    # Context keys that must NEVER be passed to models
    FORBIDDEN_CONTEXT_KEYS = {
        "expected_answer",
        "ground_truth",
        "correct_answer",
        "reference_answer",
        "answer_key",
        "solution",
        "gt_"
    }

    @staticmethod
    def validate_evaluation_context(context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate context dict before passing to model adapter.
        Removes any ground truth or expected answer fields.
        
        Returns cleaned context safe for model evaluation.
        Raises ValueError if explicit ground truth is detected in critical places.
        """
        if context is None:
            return {}

        cleaned = {}
        leaked_keys = []

        for key, value in context.items():
            # Check for explicitly forbidden keys
            if key.lower() in GroundTruthLeakageDetector.FORBIDDEN_CONTEXT_KEYS:
                leaked_keys.append(key)
                # LOG SECURITY INCIDENT
                audit_logger.warning(
                    f"GROUND_TRUTH_LEAKAGE_ATTEMPT: Forbidden key '{key}' detected in context. "
                    f"This context would have been passed to model! Value type: {type(value).__name__}",
                    extra={"incident_type": "leakage_prevention"}
                )
                continue

            # Check for substring matches (case-insensitive)
            if any(forbidden.lower() in key.lower() for forbidden in GroundTruthLeakageDetector.FORBIDDEN_CONTEXT_KEYS):
                leaked_keys.append(key)
                audit_logger.warning(
                    f"GROUND_TRUTH_LEAKAGE_ATTEMPT: Suspicious key '{key}' contains forbidden substring. "
                    f"Filtered out before model evaluation.",
                    extra={"incident_type": "suspicious_key"}
                )
                continue

            # Only allow safe metadata keys
            safe_keys = {"category", "difficulty", "question_id", "scene_id", "image_family", "timestamp"}
            if key in safe_keys or key.startswith("_"):
                cleaned[key] = value

        if leaked_keys:
            raise ValueError(
                f"GROUND_TRUTH LEAKAGE PREVENTED: Context contained {len(leaked_keys)} "
                f"forbidden keys: {leaked_keys}. Models must never receive reference answers during evaluation."
            )

        return cleaned

    @staticmethod
    def audit_evaluation(
        question_id: str,
        model_name: str,
        is_correct: bool,
        raw_response: str,
        context_keys: list,
        timestamp: Optional[str] = None
    ):
        """Log evaluation for audit trail."""
        if timestamp is None:
            timestamp = datetime.now(timezone.utc).isoformat()

        # Hash response to prevent logging potentially sensitive info
        response_hash = hashlib.sha256(raw_response.encode()).hexdigest()[:16]

        audit_logger.info(
            f"EVALUATION: question_id={question_id}, model={model_name}, "
            f"correct={is_correct}, response_hash={response_hash}, context_keys={context_keys}",
            extra={
                "question_id": question_id,
                "model_name": model_name,
                "is_correct": is_correct,
                "response_hash": response_hash,
                "context_keys": context_keys,
                "timestamp": timestamp
            }
        )


class APISecurityEnforcer:
    """Enforces security policies at API layer."""

    # Maximum payload sizes
    MAX_IMAGE_SIZE_MB = 20
    MAX_QUESTION_LENGTH = 500
    MAX_COMPONENTS_PER_SCENE = 100
    MAX_DATASETS_PER_REQUEST = 10

    # Rate limiting parameters
    DEFAULT_RATE_LIMIT_PER_MINUTE = 100
    EVALUATION_RATE_LIMIT_PER_HOUR = 1000

    @staticmethod
    def validate_image_size(file_size_bytes: int) -> bool:
        """Check image file size is within limits."""
        max_bytes = APISecurityEnforcer.MAX_IMAGE_SIZE_MB * 1024 * 1024
        if file_size_bytes > max_bytes:
            raise ValueError(
                f"Image size {file_size_bytes / 1024 / 1024:.1f}MB exceeds maximum "
                f"{APISecurityEnforcer.MAX_IMAGE_SIZE_MB}MB"
            )
        return True

    @staticmethod
    def validate_question_length(question_text: str) -> bool:
        """Check question text length is reasonable."""
        if len(question_text) > APISecurityEnforcer.MAX_QUESTION_LENGTH:
            raise ValueError(
                f"Question text length {len(question_text)} exceeds maximum "
                f"{APISecurityEnforcer.MAX_QUESTION_LENGTH} characters"
            )
        return True

    @staticmethod
    def validate_component_count(count: int) -> bool:
        """Check component count is within limits."""
        if count > APISecurityEnforcer.MAX_COMPONENTS_PER_SCENE:
            raise ValueError(
                f"Component count {count} exceeds maximum "
                f"{APISecurityEnforcer.MAX_COMPONENTS_PER_SCENE}"
            )
        return True

    @staticmethod
    def mask_api_key(key: str, show_chars: int = 4) -> str:
        """Safely mask API key for logging/display."""
        if not key or len(key) < show_chars + 4:
            return "***MASKED***"
        return f"{key[:show_chars]}...{key[-show_chars:]}"

    @staticmethod
    def sanitize_error_message(error: Exception) -> str:
        """Remove sensitive info from error messages."""
        msg = str(error)
        
        # Remove common API key patterns
        import re
        msg = re.sub(r'api[_-]?key["\']?\s*[:=]\s*["\']?[a-zA-Z0-9\-_.]+["\']?', 'api_key=***MASKED***', msg, flags=re.IGNORECASE)
        msg = re.sub(r'bearer\s+[a-zA-Z0-9\-_.]+', 'bearer ***MASKED***', msg, flags=re.IGNORECASE)
        msg = re.sub(r'authorization["\']?\s*[:=]\s*["\']?[a-zA-Z0-9\-_.]+["\']?', 'authorization=***MASKED***', msg, flags=re.IGNORECASE)
        
        return msg


class APIErrorResponse:
    """Standardized API error response format."""

    def __init__(
        self,
        error_code: str,
        message: str,
        request_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        status_code: int = 400
    ):
        self.error_code = error_code
        self.message = message
        self.request_id = request_id or "unknown"
        self.details = details or {}
        self.status_code = status_code
        self.timestamp = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to response dict."""
        return {
            "error": {
                "code": self.error_code,
                "message": self.message,
                "request_id": self.request_id,
                "timestamp": self.timestamp,
                "details": self.details if self.details else None
            }
        }


class ModelProviderEnum(str, Enum):
    """Allowed model providers - strict enum to prevent spoofing."""
    GEMINI = "gemini"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    DEMO = "demo"

    @classmethod
    def validate(cls, provider: str) -> str:
        """Validate provider is in allowed list."""
        try:
            return cls(provider.lower()).value
        except ValueError:
            allowed = [p.value for p in cls]
            raise ValueError(
                f"Invalid provider '{provider}'. Must be one of: {', '.join(allowed)}"
            )


def setup_audit_logging(log_file: str = "data/audit.log"):
    """Configure audit logging for security events."""
    import os
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    handler = logging.FileHandler(log_file)
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    audit_logger.addHandler(handler)
    
    # Also add console handler for critical events
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)
    audit_logger.addHandler(console_handler)
