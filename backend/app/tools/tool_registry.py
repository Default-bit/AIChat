from app.tools.websearch import websearch
from app.tools.company_rag_context import company_rag_context
from app.tools.thinking_mode import thinking_mode
from app.core.logging_config import setup_logging
from app.tools.document_context import document_context
from app.core.metrics import record_tool_call

logger = setup_logging()

async def run_tool(tool_name: str, query: str, **kwargs):
    logger.info("tool_start", tool=tool_name, query=query)

    try:
        if tool_name == "websearch":
            result = await websearch(query)
        
        elif tool_name == "company_rag_context":
            result = await company_rag_context(query)
        
        elif tool_name == "thinking_mode":
            model = kwargs.get("model")
            result = await thinking_mode(query, model=model)
        
        elif tool_name == "document_context":
            session_id = kwargs.get("session_id")
            result = await document_context(query, session_id=session_id)

        else:
            raise ValueError(f"Unknown tool: {tool_name}")

        record_tool_call(tool_name=tool_name, success=True)
        
        logger.info(
            "tool_end",
            tool=tool_name,
            output_length=len(str(result)),
        )

        return result
        
    except Exception as e:
        record_tool_call(tool_name=tool_name, success=False)
        logger.error("tool_error", tool=tool_name, error=str(e))
        raise
