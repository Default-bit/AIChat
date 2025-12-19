from app.core.company_rag_store import get_company_vectorstore

# Skip RAG search for trivial queries (greetings, etc.)
SKIP_PATTERNS = [
    "hello", "hi", "hey", "good morning", "good evening", "good afternoon",
    "how are you", "what's up", "thanks", "thank you", "bye", "goodbye",
    "ok", "okay", "yes", "no", "sure", "cool", "nice", "great",
]


async def company_rag_context(query: str, k: int = 4) -> str:
    """Retrieve relevant chunks from company-wide documents."""
    query_lower = query.lower().strip()
    
    # Skip RAG for trivial queries
    if any(query_lower.startswith(p) or query_lower == p for p in SKIP_PATTERNS):
        return "No relevant company documentation found."
    
    vs = get_company_vectorstore()
    docs = vs.similarity_search(query, k=k)

    if not docs:
        return "No relevant company documentation found."

    blocks = []
    for i, d in enumerate(docs, start=1):
        src = d.metadata.get("source", "unknown")
        text = d.page_content[:600]
        blocks.append(f"### Company Doc {i} (source: {src})\n\n{text}")

    return "\n\n".join(blocks)
