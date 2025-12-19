import time
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from app.core.config import settings
from app.core.llm_provider.base import BaseLLMProvider
from app.core.metrics import (
    record_llm_call, record_llm_error, record_ttft, record_streaming_chunk
)
from app.core.pricing import estimate_cost


# HuggingFace Router provides an OpenAI-compatible API
HF_ROUTER_BASE_URL = "https://router.huggingface.co/v1"


class HuggingFaceProvider(BaseLLMProvider):
    """
    LangChain-based async provider for HuggingFace Router.
    Uses ChatOpenAI with custom base_url since HF Router is OpenAI-compatible.
    """

    def _convert_messages(self, messages: list) -> list:
        """Convert dict messages to LangChain message objects."""
        lc_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                lc_messages.append(SystemMessage(content=content))
            elif role == "assistant":
                lc_messages.append(AIMessage(content=content))
            else:
                lc_messages.append(HumanMessage(content=content))
        return lc_messages

    def _create_chat_model(self, model: str, temperature: float, top_p: float, 
                           max_tokens: int, streaming: bool = False) -> ChatOpenAI:
        """Create a ChatOpenAI instance configured for HuggingFace Router."""
        return ChatOpenAI(
            model=model,
            api_key=settings.hf_api_key,
            base_url=HF_ROUTER_BASE_URL,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            streaming=streaming,
        )

    async def completion(self, messages=None, message: str | None = None, model: str = None,
                         temperature: float = 0.7, top_p: float = 1.0, max_tokens: int = 1024,
                         system_prompt: str | None = None, **_):

        model = model or settings.default_model

        # Case 1: history mode (messages already contains system+history+user)
        if messages is not None:
            final_messages = messages
        # Case 2: simple mode (just one message)
        else:
            final_messages = []
            if system_prompt:
                final_messages.append({"role": "system", "content": system_prompt})
            final_messages.append({"role": "user", "content": message})

        # Convert to LangChain message format
        lc_messages = self._convert_messages(final_messages)

        # Create LangChain ChatOpenAI with HF Router base URL
        chat_model = self._create_chat_model(
            model=model,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            streaming=False,
        )

        start = time.perf_counter()
        
        try:
            # Use async invoke (ainvoke) - LangChain async
            response = await chat_model.ainvoke(lc_messages)
            
            latency = (time.perf_counter() - start)

            # Extract content from AIMessage
            out = response.content

            # Get token usage from response metadata if available
            usage = response.usage_metadata or {}
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)
            
            # Calculate cost
            cost = estimate_cost(model, input_tokens, output_tokens)
            
            # Record metrics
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
        model = model or settings.default_model

        # Prepare messages (same as completion)
        if messages is not None:
            final_messages = messages
        else:
            final_messages = []
            if system_prompt:
                final_messages.append({"role": "system", "content": system_prompt})
            final_messages.append({"role": "user", "content": message})

        # Convert to LangChain message format
        lc_messages = self._convert_messages(final_messages)

        # Create LangChain ChatOpenAI with streaming enabled
        chat_model = self._create_chat_model(
            model=model,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            streaming=True,
        )

        # Use async stream (astream) - LangChain async streaming
        start = time.perf_counter()
        first_chunk = True
        chunk_count = 0
        
        try:
            async for chunk in chat_model.astream(lc_messages):
                # Each chunk is an AIMessageChunk
                if chunk.content:
                    if first_chunk:
                        ttft = time.perf_counter() - start
                        record_ttft(model=model, ttft_seconds=ttft)
                        first_chunk = False
                    
                    chunk_count += 1
                    record_streaming_chunk(model=model)
                    yield chunk.content
            
            # Record successful streaming call (approximate tokens)
            latency = time.perf_counter() - start
            record_llm_call(
                model=model,
                latency_seconds=latency,
                input_tokens=0,  # Not available in streaming
                output_tokens=chunk_count * 4,  # Rough estimate
                cost=0,
                success=True
            )
        except Exception as e:
            error_type = type(e).__name__
            record_llm_error(model=model, error_type=error_type)
            raise
