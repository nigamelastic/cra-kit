"""Shared, non-negotiable language rules for every cra-kit output."""

DISCLAIMER = (
    "This is guidance, not legal advice. Verify with official sources and, "
    "if needed, a qualified professional."
)

BANNED_PHRASES: tuple[str, ...] = (
    "you are compliant",
    "you are certified",
    "guaranteed compliant",
    "no legal advice needed",
    "legally exempt",
)


def check_language(text: str) -> list[str]:
    """Return every banned phrase found in *text* (case-insensitive)."""
    lowered = text.lower()
    return [phrase for phrase in BANNED_PHRASES if phrase in lowered]


def with_disclaimer(text: str) -> str:
    """Prepend the mandatory disclaimer to a generated document."""
    return f"{DISCLAIMER}\n\n{text.lstrip()}"
