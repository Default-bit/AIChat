import re


def enforce_markdown(text: str) -> str:
    """
    Ensures the output follows Markdown formatting conventions.
    Adds structure if missing.
    """

    cleaned = text.strip()

    # If no markdown headers exist, wrap with a default heading
    if not re.search(r"^#+\s", cleaned, re.MULTILINE):
        cleaned = "### Response\n\n" + cleaned

    # Replace multiple blank lines with a single one
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

    return cleaned
