import time
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from app.core.config import settings
from app.core.llm_provider.base import BaseLLMProvider
from app.core.metrics import (
    record_llm_call, record_llm_error, record_ttft, record_streaming_chunk
)
from app.core.pricing import estimate_cost


class AnthropicProvider(BaseLLMProvider):
    """
    LangChain-based async provider for Anthropic Claude API.
    """

    def _convert_messages(self, messages: list) -> list:
        """
        Convert dict messages to LangChain message objects.
        Merges all system messages into a single one (Anthropic requirement).
        """
        # Collect all system message contents
        system_parts = []
        other_messages = []
        
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                system_parts.append(content)
            elif role == "assistant":
                other_messages.append(AIMessage(content=content))
            else:
                other_messages.append(HumanMessage(content=content))
        
        # Build final list: single system message (if any) + rest
        lc_messages = []
        if system_parts:
            lc_messages.append(SystemMessage(content="\n\n".join(system_parts)))
        lc_messages.extend(other_messages)
        
        return lc_messages

    def _create_chat_model(self, model: str, temperature: float, top_p: float, 
                           max_tokens: int, streaming: bool = False,
                           top_k: int | None = None) -> ChatAnthropic:
        """Create a ChatAnthropic instance. Anthropic supports top_k unlike OpenAI."""
        kwargs = {
            "model": model,
            "api_key": settings.anthropic_api_key,
            "temperature": temperature,
            "top_p": top_p,
            "max_tokens": max_tokens,
            "streaming": streaming,
        }
        # Only pass top_k if explicitly set (Anthropic-specific parameter)
        if top_k is not None:
            kwargs["top_k"] = top_k
        return ChatAnthropic(**kwargs)

    async def completion(self, messages=None, message: str | None = None, model: str = None,
                         temperature: float = 0.7, top_p: float = 1.0, top_k: int | None = None,
                         max_tokens: int = 1024, system_prompt: str | None = None, **_):

        model = model or "claude-sonnet-4-20250514"

        # Case 1: history mode
        if messages is not None:
            final_messages = messages
        # Case 2: simple mode
        else:
            final_messages = []
            if system_prompt:
                final_messages.append({"role": "system", "content": system_prompt})
            final_messages.append({"role": "user", "content": message})

        lc_messages = self._convert_messages(final_messages)

        chat_model = self._create_chat_model(
            model=model,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            max_tokens=max_tokens,
            streaming=False,
        )

        start = time.perf_counter()
        
        try:
            response = await chat_model.ainvoke(lc_messages)
            
            latency = (time.perf_counter() - start)

            out = response.content
            usage = response.usage_metadata or {}
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)
            
            cost = estimate_cost(model, input_tokens, output_tokens)
            
            record_llm_call(
                model=model,
                latency_seconds=latency,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost=cost,
                success=True
            )

            return {
                "answer": out,
                "model": model,
                "latency_ms": latency * 1000,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": usage.get("total_tokens", 0),
            }
        except Exception as e:
            latency = (time.perf_counter() - start)
            error_type = type(e).__name__
            record_llm_error(model=model, error_type=error_type)
            raise
    
    async def stream(
        self,
        messages=None,
        message: str | None = None,
        model: str = None,
        temperature: float = 0.7,
        top_p: float = 1.0,
        top_k: int = 50,
        max_tokens: int = 1024,
        system_prompt: str | None = None,
        **_,
    ):
        model = model or "claude-sonnet-4-20250514"

        if messages is not None:
            final_messages = messages
        else:
            final_messages = []
            if system_prompt:
                final_messages.append({"role": "system", "content": system_prompt})
            final_messages.append({"role": "user", "content": message})

        lc_messages = self._convert_messages(final_messages)

        chat_model = self._create_chat_model(
            model=model,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            max_tokens=max_tokens,
            streaming=True,
        )

        start = time.perf_counter()
        first_chunk = True
        chunk_count = 0
        
        try:
            async for chunk in chat_model.astream(lc_messages):
                if chunk.content:
                    if first_chunk:
                        ttft = time.perf_counter() - start
                        record_ttft(model=model, ttft_seconds=ttft)
                        first_chunk = False
                    
                    chunk_count += 1
                    record_streaming_chunk(model=model)
                    yield chunk.content
            
            latency = time.perf_counter() - start
            record_llm_call(
                model=model,
                latency_seconds=latency,
                input_tokens=0,
                output_tokens=chunk_count * 4,
                cost=0,
                success=True
            )
        except Exception as e:
            error_type = type(e).__name__
            record_llm_error(model=model, error_type=error_type)
            raise
