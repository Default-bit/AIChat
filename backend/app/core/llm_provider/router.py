from app.core.llm_provider.huggingface_provider import HuggingFaceProvider
from app.core.llm_provider.openai_provider import OpenAIProvider
from app.core.llm_provider.anthropic_provider import AnthropicProvider

# HuggingFace Router models (OpenAI-compatible API)
HF_MODELS = [
    "Qwen/Qwen2.5-72B-Instruct",
    "meta-llama/Llama-3.3-70B-Instruct",
    "mistralai/Mistral-7B-Instruct-v0.3",
    "microsoft/Phi-3-mini-4k-instruct",
]

# OpenAI models
OPENAI_MODELS = [
    "gpt-4o",
    "gpt-4o-mini", 
    "gpt-4-turbo",
    "gpt-3.5-turbo",
]

# Anthropic Claude models
ANTHROPIC_MODELS = [
    "claude-sonnet-4-20250514",
    "claude-3-5-sonnet-20241022",
    "claude-3-5-haiku-20241022",
    "claude-3-opus-20240229",
]


def select_provider(model_name: str):
    """Select the appropriate LLM provider based on model name."""
    
    # OpenAI models
    if model_name in OPENAI_MODELS or model_name.startswith("gpt-"):
        return OpenAIProvider()
    
    # Anthropic Claude models
    if model_name in ANTHROPIC_MODELS or model_name.startswith("claude-"):
        return AnthropicProvider()
    
    # HuggingFace Router models (default for unknown models)
    if model_name in HF_MODELS:
        return HuggingFaceProvider()
    
    # Default to HuggingFace for any other model
    return HuggingFaceProvider()
