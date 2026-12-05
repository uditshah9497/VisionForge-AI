"""
VisionForge AI: Ground Truth Leakage Prevention Tests

Verifies that expected answers are never passed to model adapters during evaluation.
"""

import pytest
from backend.app.core.security import GroundTruthLeakageDetector, ModelProviderEnum


class TestGroundTruthLeakageDetection:
    """Test ground truth leakage prevention mechanisms."""

    def test_forbidden_keys_detected(self):
        """Test that forbidden context keys are detected."""
        malicious_context = {
            "category": "counting",
            "expected_answer": "5",  # FORBIDDEN
            "difficulty": "medium"
        }

        with pytest.raises(ValueError, match="GROUND_TRUTH LEAKAGE PREVENTED"):
            GroundTruthLeakageDetector.validate_evaluation_context(malicious_context)

    def test_ground_truth_key_detected(self):
        """Test that 'ground_truth' key is detected."""
        malicious_context = {
            "category": "identification",
            "ground_truth": "yes",  # FORBIDDEN
            "difficulty": "easy"
        }

        with pytest.raises(ValueError, match="GROUND_TRUTH LEAKAGE PREVENTED"):
            GroundTruthLeakageDetector.validate_evaluation_context(malicious_context)

    def test_suspicious_substring_detected(self):
        """Test that keys containing suspicious substrings are filtered."""
        malicious_context = {
            "category": "spatial",
            "my_expected_answer": "left",  # Contains "expected_answer"
            "difficulty": "hard"
        }

        with pytest.raises(ValueError, match="GROUND_TRUTH LEAKAGE PREVENTED"):
            GroundTruthLeakageDetector.validate_evaluation_context(malicious_context)

    def test_answer_key_variations_detected(self):
        """Test that answer key variations are caught."""
        dangerous_variations = [
            "answer_key",
            "reference_answer",
            "correct_answer",
            "solution",
            "gt_answer",
            "GT_ANSWER",
        ]

        for key in dangerous_variations:
            context = {
                "category": "identification",
                key: "some_value",
                "difficulty": "medium"
            }

            with pytest.raises(ValueError):
                GroundTruthLeakageDetector.validate_evaluation_context(context)

    def test_safe_context_passes_validation(self):
        """Test that safe, non-leaking context is allowed."""
        safe_context = {
            "category": "counting",
            "difficulty": "medium",
            "question_id": "q_12345",
            "scene_id": "sc_67890",
            "image_family": "mechanical_assembly"
        }

        cleaned = GroundTruthLeakageDetector.validate_evaluation_context(safe_context)

        # All keys should be preserved
        assert cleaned["category"] == "counting"
        assert cleaned["difficulty"] == "medium"
        assert cleaned["question_id"] == "q_12345"
        assert cleaned["scene_id"] == "sc_67890"
        assert cleaned["image_family"] == "mechanical_assembly"

    def test_none_context_returns_empty_dict(self):
        """Test that None context returns empty dict."""
        cleaned = GroundTruthLeakageDetector.validate_evaluation_context(None)
        assert cleaned == {}

    def test_empty_context_returns_empty_dict(self):
        """Test that empty context returns empty dict."""
        cleaned = GroundTruthLeakageDetector.validate_evaluation_context({})
        assert cleaned == {}

    def test_private_keys_are_allowed(self):
        """Test that private keys (starting with _) are preserved."""
        context = {
            "category": "spatial",
            "_internal_id": "debug_123",
            "difficulty": "easy"
        }

        cleaned = GroundTruthLeakageDetector.validate_evaluation_context(context)
        assert "_internal_id" in cleaned
        assert cleaned["_internal_id"] == "debug_123"


class TestModelProviderValidation:
    """Test model provider enum validation."""

    def test_valid_providers_accepted(self):
        """Test that valid providers are accepted."""
        valid_providers = ["gemini", "openai", "anthropic", "demo"]

        for provider in valid_providers:
            validated = ModelProviderEnum.validate(provider)
            assert validated in [p.value for p in ModelProviderEnum]

    def test_case_insensitive_validation(self):
        """Test that validation is case-insensitive."""
        assert ModelProviderEnum.validate("GEMINI") == "gemini"
        assert ModelProviderEnum.validate("OpenAI") == "openai"
        assert ModelProviderEnum.validate("ANTHROPIC") == "anthropic"
        assert ModelProviderEnum.validate("Demo") == "demo"

    def test_invalid_provider_rejected(self):
        """Test that invalid providers are rejected."""
        with pytest.raises(ValueError, match="Invalid provider"):
            ModelProviderEnum.validate("invalid_provider")

    def test_error_message_lists_valid_providers(self):
        """Test that error message includes valid provider list."""
        with pytest.raises(ValueError) as exc_info:
            ModelProviderEnum.validate("bad_provider")

        error_message = str(exc_info.value)
        assert "gemini" in error_message
        assert "openai" in error_message
        assert "anthropic" in error_message
        assert "demo" in error_message


class TestAPIKeyMasking:
    """Test API key masking for security."""

    def test_api_key_masking(self):
        """Test that API keys are properly masked."""
        from backend.app.core.security import APISecurityEnforcer

        long_key = "sk-proj-1234567890abcdefghijklmnopqrstuvwxyz"
        masked = APISecurityEnforcer.mask_api_key(long_key, show_chars=4)

        assert "sk-p" in masked
        assert "wxyz" in masked
        assert len(long_key) >= len(masked)
        # The mask format is: beginning...ending with ... in the middle
        assert "..." in masked

    def test_short_key_fully_masked(self):
        """Test that short API keys are fully masked."""
        from backend.app.core.security import APISecurityEnforcer

        short_key = "short"
        masked = APISecurityEnforcer.mask_api_key(short_key)

        assert masked == "***MASKED***"


class TestErrorMessageSanitization:
    """Test error message sanitization for API responses."""

    def test_error_message_removes_api_key(self):
        """Test that error messages don't expose API keys."""
        from backend.app.core.security import APISecurityEnforcer

        error_msg = "Failed to authenticate. API_KEY='sk-proj-secretkey123' was invalid."
        sanitized = APISecurityEnforcer.sanitize_error_message(error_msg)

        assert "sk-proj" not in sanitized
        assert "secretkey123" not in sanitized
        assert "***MASKED***" in sanitized

    def test_bearer_token_removed(self):
        """Test that Bearer tokens are removed."""
        from backend.app.core.security import APISecurityEnforcer

        error_msg = "Authorization failed: Bearer sk-eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid"
        sanitized = APISecurityEnforcer.sanitize_error_message(error_msg)

        assert "Bearer" not in sanitized or "***MASKED***" in sanitized


class TestAuditLogging:
    """Test audit logging of evaluations."""

    def test_audit_evaluation_logging(self, caplog):
        """Test that evaluations are logged to audit trail."""
        import logging
        
        logger = logging.getLogger("visionforge.audit")
        logger.setLevel(logging.INFO)

        GroundTruthLeakageDetector.audit_evaluation(
            question_id="q_test123",
            model_name="gpt-4o",
            is_correct=True,
            raw_response="The answer is 5.",
            context_keys=["category", "difficulty"]
        )

        # Verify audit record was created (would be in audit.log file)
        # This test verifies the method doesn't raise exceptions

    def test_response_hashing_in_audit(self):
        """Test that responses are hashed in audit logs, not stored verbatim."""
        # Sensitive responses should not be logged in full
        sensitive_response = "Confidential model reasoning: API key = xyz"

        # The audit_evaluation method hashes the response
        # We just verify it doesn't crash
        GroundTruthLeakageDetector.audit_evaluation(
            question_id="q_test456",
            model_name="claude-3-5",
            is_correct=False,
            raw_response=sensitive_response,
            context_keys=["scene_id"]
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
