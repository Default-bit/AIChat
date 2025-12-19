from app.core.llm_provider.router import select_provider
from app.core.logging_config import setup_logging
from app.core.pricing import estimate_cost
from app.core.metrics import record_llm_call
from app.core.config import settings

logger = setup_logging()


async def llm_call(**kwargs):

    model = kwargs.get("model")
    logger.info("llm_call_start", model=model)

    provider = select_provider(model)

    result = await provider.completion(**kwargs)

    cost = estimate_cost(
        model=result["model"],
        input_tokens=result.get("input_tokens", 0),
        output_tokens=result.get("output_tokens", 0),
    )
    
    # Record metrics using the centralized function
    record_llm_call(
        model=result["model"],
        latency_seconds=result.get("latency_ms", 0) / 1000,
        input_tokens=result.get("input_tokens", 0),
        output_tokens=result.get("output_tokens", 0),
        cost=cost,
        success=True
    )

    result["cost"] = cost

    logger.info(
        "llm_call_end",
        model=result.get("model"),
        latency_ms=result.get("latency_ms"),
        input_tokens=result.get("input_tokens"),
        output_tokens=result.get("output_tokens"),
        total_tokens=result.get("total_tokens"),
        cost=cost,
    )

    return result

async def llm_stream(**kwargs):
    # same logic as llm_call
    model = kwargs.get("model") or settings.default_model

    provider = select_provider(model)

    # call provider.stream(...) instead of completion
    async for chunk in provider.stream(**kwargs):
        yield chunk
