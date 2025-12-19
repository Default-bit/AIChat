def convert_history_to_messages(history: list[str], system_prompt: str):
    """
    Convert Redis history strings like "user:Hello"
    into OpenAI/HuggingFace-style messages:
    
    { "role": "user", "content": "Hello" }
    """
    messages = [{"role": "system", "content": system_prompt}]

    for entry in history:
        try:
            role, content = entry.split(":", 1)
        except ValueError:
            # safety — skip malformed entries
            continue

        if role not in ["user", "assistant"]:
            continue

        messages.append({"role": role, "content": content})

    return messages
