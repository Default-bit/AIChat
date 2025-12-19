"""
Model pricing per 1M tokens (USD).

Prices are approximate and used for cost estimation only.
"""

MODEL_PRICING = {
    # OpenAI models (Dec 2024 pricing)
    "gpt-4o": {"input": 2.50, "output": 10.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4-turbo": {"input": 10.00, "output": 30.00},
    "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
    
    # Anthropic Claude models (Dec 2024 pricing)
    "claude-sonnet-4-20250514": {"input": 3.00, "output": 15.00},
    "claude-3-5-sonnet-20241022": {"input": 3.00, "output": 15.00},
    "claude-3-opus-20240229": {"input": 15.00, "output": 75.00},
    "claude-3-sonnet-20240229": {"input": 3.00, "output": 15.00},
    "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
    
    # HuggingFace / Open models (estimated)
    "gpt-oss-120b": {"input": 0.50, "output": 1.50},
    "openai/gpt-oss-120b:fireworks-ai": {"input": 0.50, "output": 1.50},
    "meta-llama/Meta-Llama-3-8B-Instruct": {"input": 0.20, "output": 0.20},
    "meta-llama/Llama-3.3-70B-Instruct": {"input": 0.50, "output": 0.50},
    "tiiuae/falcon-7b-instruct": {"input": 0.10, "output": 0.10},
    
    # Free tier / fallback
    "huggingface/free-model": {"input": 0.0, "output": 0.0},
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """
    Estimate cost in USD for a single request.
    """

    if model not in MODEL_PRICING:
        # fallback pricing if unknown
        price_in = 0.5
        price_out = 1.5
    else:
        price_in = MODEL_PRICING[model]["input"]
        price_out = MODEL_PRICING[model]["output"]

    # Prices are per 1M tokens → convert
    cost = (input_tokens / 1_000_000) * price_in + \
           (output_tokens / 1_000_000) * price_out

    return round(cost, 6)
