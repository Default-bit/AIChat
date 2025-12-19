from langchain_tavily import TavilySearch
from app.core.config import settings
import json

tool = TavilySearch(tavily_api_key=settings.tavily_api_key, k=3)

async def websearch(query: str) -> str:
    """
    Async-compatible wrapper around Tavily search tool.
    Returns a formatted text summary of search results.
    """
    result = tool.run(query)

    try:
        # Convert the string output back to a Python list of dictionaries
        result = eval(result) 
    except Exception:
        # If parsing fails (e.g., if the tool returned an error string), treat the whole thing as one snippet
        return f"### Search Result\n{result}\nSource: Tavily"
    
    # Result is a list of JSON objects. Let's convert to clean text.
    formatted = []

    for item in result:
        title = item.get("title", "")
        url = item.get("url", "")
        snippet = item.get("content", "")

        formatted.append(f"### {title}\n{snippet}\nSource: {url}")

    return "\n\n".join(formatted)
