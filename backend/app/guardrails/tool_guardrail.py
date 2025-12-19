def validate_tool_output(output: str) -> str:
    """
    Validate and sanitize tool output before sending to LLM.
    """

    if output is None or output.strip() == "":
        return "(Tool returned no useful information.)"

    # Prevent prompt injection (tools returning fake roles)
    if "assistant:" in output.lower() or "system:" in output.lower():
        return "(Tool output sanitized.)"

    # Limit length (prevent flooding prompt)
    if len(output) > 5000:
        return output[:5000] + "\n\n... (truncated for safety)"

    return output
