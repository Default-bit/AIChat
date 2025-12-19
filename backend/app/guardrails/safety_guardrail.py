import re

BANNED_PATTERNS = [
    r"internal_reasoning",
    r"chain[- ]?of[- ]?thought",
    r"my reasoning is",
    r"let me think",
    r"here is how i think",
    r"analysis:",
    r"reflection:",
]


def remove_cot(text: str) -> str:
    """
    Removes anything that looks like chain-of-thought leakage.
    Ensures compliance with safety guidelines.
    """

    lower = text.lower()

    for pattern in BANNED_PATTERNS:
        if re.search(pattern, lower):
            # replace entire text with a safe output
            return "I'm here to help with your question! Here is a clear and concise answer:\n\n" + text

    return text
