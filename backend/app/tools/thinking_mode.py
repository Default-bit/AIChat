from app.core.llm_provider import llm_call

THINKING_SYSTEM_PROMPT = """
You are AIChat's internal deep-thinking module.

Your job:
1. Carefully analyze the user's question.
2. Reason step by step, evaluate edge cases and trade-offs.
3. Reflect on whether your reasoning is consistent and complete.

Important:
- Your output is NOT shown directly to the user.
- Another model call will generate the final user-facing answer.
- You MUST return a clear, structured analysis in plain text,
  NOT an answer formatted for the user.
"""


async def thinking_mode(user_message: str, model: str | None = None) -> str:
    """
    Run an internal 'deep thinking' pass.
    Returns an analysis text that will not be shown directly to the user.
    """

    messages = [
        {"role": "system", "content": THINKING_SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    result = await llm_call(
        messages=messages,
        model=model,
        temperature=0.4,
    )

    # We return the internal reasoning text (not user-facing).
    return result["answer"]
