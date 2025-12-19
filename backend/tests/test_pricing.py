"""
Unit tests for pricing estimation.
"""
import pytest
from app.core.pricing import estimate_cost, MODEL_PRICING


class TestPricingEstimation:
    """Tests for LLM cost estimation."""

    def test_known_model_pricing(self):
        """Should calculate cost for known models."""
        # GPT-OSS model: $0.5/1M input, $1.5/1M output
        cost = estimate_cost(
            model="openai/gpt-oss-120b:fireworks-ai",
            input_tokens=1000,
            output_tokens=500
        )
        # Expected: (1000/1M * 0.5) + (500/1M * 1.5) = 0.0005 + 0.00075 = 0.00125
        assert cost == pytest.approx(0.00125, rel=1e-4)

    def test_unknown_model_fallback(self):
        """Should use fallback pricing for unknown models."""
        cost = estimate_cost(
            model="unknown/model",
            input_tokens=1000,
            output_tokens=500
        )
        # Fallback: $0.5/1M input, $1.5/1M output (same as default)
        assert cost > 0

    def test_zero_tokens(self):
        """Should return zero cost for zero tokens."""
        cost = estimate_cost(
            model="openai/gpt-oss-120b:fireworks-ai",
            input_tokens=0,
            output_tokens=0
        )
        assert cost == 0.0

    def test_cost_rounding(self):
        """Should round cost to 6 decimal places."""
        cost = estimate_cost(
            model="openai/gpt-oss-120b:fireworks-ai",
            input_tokens=1,
            output_tokens=1
        )
        # Very small cost, should be rounded properly
        assert isinstance(cost, float)
        # Check it doesn't have more than 6 decimal places in string repr
        cost_str = f"{cost:.10f}"
        assert cost == round(cost, 6)
