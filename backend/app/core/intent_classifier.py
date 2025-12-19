import re
from app.core.metrics import record_intent

# Fast keyword-based intent classification (replaces slow LLM call)
# This reduces ~1.6s latency to ~1ms

WEBSEARCH_KEYWORDS = [
    "news", "latest", "recent", "current", "today", "update",
    "who is", "when did", "where is", "how much",
    "price", "stock", "weather", "score", "result",
    "happening", "trend", "announcement", "release",
]

# Keywords indicating user wants COMPANY/ADMIN documents
COMPANY_DOC_KEYWORDS = [
    "company", "our company", "our team", "we have", "our plan",
    "company policy", "policy", "internal", "employee", "hr ",
    "budget", "quarterly", "q1", "q2", "q3", "q4", "roadmap",
    "strategy", "organization", "corporate",
    "knowledge base", "admin docs", "company docs",
]

# Keywords indicating user wants THEIR UPLOADED documents
USER_DOC_KEYWORDS = [
    # Document references
    "this document", "this file", "this doc",
    "my document", "my file", "my doc",
    "the document", "the file", "the doc",
    "current document", "current file", "current doc",
    "uploaded document", "uploaded file", "uploaded doc",
    # Actions on documents
    "attached", "attachment", "i uploaded", "i attached",
    "summarize this", "summarize the", "summarize my",
    "what does this", "what does the doc", "what does my",
    "in the document", "in this file", "in the doc",
    "from the file", "from this document", "from the doc",
    "about the doc", "about this doc", "about my doc",
    "here is the doc", "here is my doc",
]

THINKING_KEYWORDS = [
    "analyze", "analysis", "evaluate", "compare", "plan",
    "step by step", "think through", "reason", "pros and cons",
    "decision", "strategy", "tradeoff", "design", "architect",
]

# Memory keywords - both for storing AND recalling personal info
MEMORY_KEYWORDS = [
    # Recall patterns (asking about remembered info)
    "what is my", "what's my", "do you remember", "do you know my",
    "what did i tell you", "what did i say", "you remember",
    "about me", "know about me", "remember about me",
    "who am i", "what am i", "tell me about myself",
    # Store patterns
    "i told you", "i mentioned", "remember when", "you said",
    "earlier i", "previously", "my name is", "i am", "i'm ",
    "i work", "i live", "i like", "my favorite", "my email",
    "my phone", "my birthday", "call me",
]


def classify_doc_source(user_message: str) -> str:
    """
    Determine which document source(s) to query.
    Returns: 'user_docs', 'company_docs', 'both', or 'none'
    """
    msg_lower = user_message.lower()
    
    wants_user_docs = any(kw in msg_lower for kw in USER_DOC_KEYWORDS)
    wants_company_docs = any(kw in msg_lower for kw in COMPANY_DOC_KEYWORDS)
    
    if wants_user_docs and wants_company_docs:
        return "both"
    elif wants_user_docs:
        return "user_docs"
    elif wants_company_docs:
        return "company_docs"
    else:
        return "none"


async def classify_intent(user_message: str) -> str:
    """
    Fast keyword-based intent classification.
    Falls back to direct_answer for simple queries.
    """
    msg_lower = user_message.lower()
    
    # Check for memory-related (personal info recall)
    if any(kw in msg_lower for kw in MEMORY_KEYWORDS):
        intent = "use_memory"
    
    # Check for document context (user or company)
    elif classify_doc_source(user_message) != "none":
        intent = "use_context"
    
    # Check for web search (news, facts, current events)
    elif any(kw in msg_lower for kw in WEBSEARCH_KEYWORDS):
        intent = "use_websearch"
    
    # Check for deep thinking/analysis
    elif any(kw in msg_lower for kw in THINKING_KEYWORDS):
        intent = "use_deep_thinking"
    
    # Default: direct answer (greetings, simple questions, etc.)
    else:
        intent = "direct_answer"
    
    record_intent(intent)
    return intent
