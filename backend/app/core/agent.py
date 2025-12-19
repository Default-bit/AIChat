from app.core.llm_provider import llm_call
from app.core.history_to_prompt import convert_history_to_messages
from app.core.history import get_history, add_session_cost, get_session_cost, save_message
from app.core.intent_classifier import classify_intent, classify_doc_source
from app.tools.tool_registry import run_tool
from app.core.memory import should_write_memory, write_memory, retrieve_memory
from app.guardrails.markdown_guardrail import enforce_markdown
from app.guardrails.safety_guardrail import remove_cot
from app.guardrails.tool_guardrail import validate_tool_output
from app.core.logging_config import setup_logging
from app.core.logging_state import metrics
from app.core.llm_provider import llm_stream
import time


logger = setup_logging()


SYSTEM_PROMPT = """
You are AIChat, an intelligent assistant.
You ALWAYS respond in clean Markdown.
You NEVER reveal internal reasoning or chain-of-thought,
even if the user asks.
"""


class Agent:

    async def run(
        self,
        session_id: str,
        user_message: str,
        model: str | None,
        temperature: float,
        top_p: float,
        top_k: int,
        thinking_mode: bool | None = None,
        user_id: str | None = None,
    ):
        logger.info(
            "agent_run_start",
            session_id=session_id,
            user_id=user_id,
            model=model,
            thinking_mode=thinking_mode,
        )

        # 1. Save user message
        await save_message(session_id, "user", user_message)

        # 2. Classify intent
        intent = await classify_intent(user_message)
        logger.debug("intent_classified", intent=intent)

        # 3. Load history + convert to messages
        history = await get_history(session_id)
        messages = convert_history_to_messages(history, SYSTEM_PROMPT)

        # 3.5. Smart document retrieval based on user's request
        doc_source = classify_doc_source(user_message)
        logger.debug("doc_source_classified", doc_source=doc_source)
        
        # Only query company docs if user explicitly wants company info
        if doc_source in ("company_docs", "both"):
            company_doc_context = await run_tool("company_rag_context", user_message)
            if company_doc_context and company_doc_context != "No relevant company documentation found.":
                sanitized_company = validate_tool_output(company_doc_context)
                messages.append({
                    "role": "system",
                    "content": f"(Company knowledge base)\n{sanitized_company}"
                })
        
        # Only query user docs if user mentions their uploaded document
        if doc_source in ("user_docs", "both"):
            doc_context = await run_tool("document_context", user_message, session_id=session_id)
            if doc_context and doc_context != "No relevant document context found.":
                sanitized_docs = validate_tool_output(doc_context)
                messages.append({
                    "role": "system",
                    "content": f"(Your uploaded document)\n{sanitized_docs}"
                })

        # Optional: Add thinking mode analysis if enabled
        thinking_analysis = None
        if thinking_mode:
            thinking_analysis = await run_tool(
                "thinking_mode",
                user_message,
                model=model,
            )
            if thinking_analysis:
                messages.append({
                    "role": "system",
                    "content": (
                        "Here is detailed analysis for your reference. "
                        "Use this to inform your response:\n"
                        f"{thinking_analysis}"
                    ),
                })

        # 4. Branch by intent

        # A) Direct answer
        if intent == "direct_answer":
            messages.append({"role": "user", "content": user_message})
            llm_result = await llm_call(
                messages=messages,
                model=model,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
            )

        # B) Web search
        elif intent == "use_websearch":
            tool_output = await run_tool("websearch", user_message)
            sanitized = validate_tool_output(tool_output)
            messages.append({
                "role": "assistant",
                "content": f"(Web search result)\n{sanitized}"
            })
            messages.append({"role": "user", "content": user_message})
            llm_result = await llm_call(
                messages=messages,
                model=model,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
            )

        # C) Company context - context already injected above
        elif intent == "use_context":
            messages.append({"role": "user", "content": user_message})
            llm_result = await llm_call(
                messages=messages,
                model=model,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
            )

        # D) Memory recall
        elif intent == "use_memory":
            recalled_list = await retrieve_memory(user_message, user_id or session_id)
            recalled = "\n".join(recalled_list) if recalled_list else "(No relevant memory found.)"
            logger.debug("memory_recalled", user_id=user_id or session_id, count=len(recalled_list))
            
            sanitized = validate_tool_output(recalled)
            messages.append({
                "role": "assistant",
                "content": f"(Recalled user memory)\n{sanitized}"
            })
            messages.append({"role": "user", "content": user_message})
            llm_result = await llm_call(messages=messages, model=model)

        # E) Deep thinking mode
        elif intent == "use_deep_thinking":
            if not thinking_analysis:
                thinking_analysis = await run_tool(
                    "thinking_mode",
                    user_message,
                    model=model,
                )
                messages.append({
                    "role": "system",
                    "content": (
                        "Here is detailed analysis for your reference:\n"
                        f"{thinking_analysis}"
                    ),
                })
            
            messages.append({"role": "user", "content": user_message})
            llm_result = await llm_call(
                messages=messages,
                model=model,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
            )

        # F) Fallback: treat as direct answer
        else:
            llm_result = await llm_call(
                messages=messages,
                model=model,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
            )

        answer = llm_result["answer"]

        # Apply guardrails
        answer = remove_cot(answer)
        answer = enforce_markdown(answer)
        llm_result["answer"] = answer
        
        # 5. Save assistant response
        await save_message(session_id, "assistant", llm_result["answer"])

        # 6. Write memory if triggered
        if await should_write_memory(user_message, llm_result["answer"]):
            logger.debug("memory_write", user_id=user_id or session_id)
            await write_memory(user_id or session_id, user_message, session_id=session_id)
        
        # 7. Track costs
        await add_session_cost(session_id, llm_result["cost"])
        session_cost = await get_session_cost(session_id)
        llm_result["session_cost"] = session_cost

        # 8. Update in-memory metrics
        m = metrics.setdefault(session_id, {"requests": 0, "total_latency": 0, "total_tokens": 0})
        m["requests"] += 1
        m["total_latency"] += llm_result["latency_ms"]
        m["total_tokens"] += llm_result["total_tokens"]
        m["avg_latency_ms"] = m["total_latency"] / m["requests"]
        
        logger.info(
            "agent_run_end",
            session_id=session_id,
            latency_ms=llm_result["latency_ms"],
            total_tokens=llm_result["total_tokens"],
        )

        return llm_result

    async def stream(
        self,
        session_id: str,
        user_message: str,
        model: str | None,
        temperature: float,
        top_p: float,
        top_k: int,
        thinking_mode: bool | None = None,
        user_id: str | None = None,
    ):
        stream_start = time.perf_counter()
        
        logger.info(
            "agent_stream_start",
            session_id=session_id,
            user_id=user_id,
            model=model,
            thinking_mode=thinking_mode,
        )
        
        # Save user message
        await save_message(session_id, "user", user_message)
        
        # Write memory EARLY - based on user message triggers (before streaming starts)
        memory_user = user_id or session_id
        if await should_write_memory(user_message, ""):
            logger.debug("memory_write_early", user_id=memory_user)
            await write_memory(memory_user, user_message, session_id=session_id)

        # Classify intent
        intent = await classify_intent(user_message)
        logger.debug("intent_classified", intent=intent)

        # Prepare messages
        history = await get_history(session_id)
        messages = convert_history_to_messages(history, SYSTEM_PROMPT)
        
        # Smart document retrieval based on user's request
        doc_source = classify_doc_source(user_message)
        logger.debug("doc_source_classified", doc_source=doc_source)
        
        # Only query company docs if user explicitly wants company info
        if doc_source in ("company_docs", "both"):
            company_doc_context = await run_tool("company_rag_context", user_message)
            if company_doc_context and company_doc_context != "No relevant company documentation found.":
                sanitized_company = validate_tool_output(company_doc_context)
                messages.append({
                    "role": "system",
                    "content": f"(Company knowledge base)\n{sanitized_company}"
                })
        
        # Only query user docs if user mentions their uploaded document
        if doc_source in ("user_docs", "both"):
            doc_context = await run_tool("document_context", user_message, session_id=session_id)
            if doc_context and doc_context != "No relevant document context found.":
                sanitized_docs = validate_tool_output(doc_context)
                messages.append({
                    "role": "system",
                    "content": f"(Your uploaded document)\n{sanitized_docs}"
                })

        # Optional: Add thinking mode analysis if enabled
        if thinking_mode:
            yield {"type": "status", "status": "thinking"}
            
            thinking_analysis = await run_tool(
                "thinking_mode",
                user_message,
                model=model,
            )
            if thinking_analysis:
                messages.append({
                    "role": "system",
                    "content": (
                        "Here is detailed analysis for your reference:\n"
                        f"{thinking_analysis}"
                    ),
                })
            
            yield {"type": "status", "status": "generating"}

        # Handle intent-based tool calls
        if intent == "use_websearch":
            tool_output = await run_tool("websearch", user_message)
            sanitized = validate_tool_output(tool_output)
            messages.append({
                "role": "assistant",
                "content": f"(Web search result)\n{sanitized}"
            })
        elif intent == "use_context":
            # Context already injected via company_rag_context + document_context above
            pass
        elif intent == "use_memory":
            recalled_list = await retrieve_memory(user_message, user_id or session_id)
            logger.debug("memory_recalled", user_id=user_id or session_id, count=len(recalled_list))
            recalled = "\n".join(recalled_list) if recalled_list else "(No relevant memory found.)"
            sanitized = validate_tool_output(recalled)
            messages.append({
                "role": "assistant",
                "content": f"(Recalled user memory)\n{sanitized}"
            })
        
        messages.append({"role": "user", "content": user_message})

        # Stream LLM response
        accumulated = ""
        first_token_time = None

        async for chunk in llm_stream(
            messages=messages,
            model=model,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
        ):
            if first_token_time is None:
                first_token_time = time.perf_counter()
                ttft_ms = (first_token_time - stream_start) * 1000
                logger.debug("ttft", ttft_ms=ttft_ms)
            accumulated += chunk
            yield chunk

        total_ms = (time.perf_counter() - stream_start) * 1000
        logger.info(
            "agent_stream_end",
            session_id=session_id,
            total_ms=total_ms,
            response_length=len(accumulated),
        )
        
        # Save final assistant message
        await save_message(session_id, "assistant", accumulated)
