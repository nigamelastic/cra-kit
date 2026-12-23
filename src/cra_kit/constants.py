"""Shared, non-negotiable language rules for every cra-kit output."""

from __future__ import annotations

import re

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

# Mirrored in content/items.schema.json. Only HTTPS URLs on europa.eu hosts
# are accepted; whitespace and angle brackets are rejected so a URL cannot
# break out of its line in generated Markdown.
OFFICIAL_SOURCE_URL_PATTERN = r"^https://([a-z0-9-]+\.)*europa\.eu(?:/[^\s<>]*)?$"
_OFFICIAL_SOURCE_URL = re.compile(OFFICIAL_SOURCE_URL_PATTERN)


def check_language(text: str) -> list[str]:
    """Return every banned phrase found in *text* (case-insensitive)."""
    lowered = text.lower()
    return [phrase for phrase in BANNED_PHRASES if phrase in lowered]


def is_official_url(value: str) -> bool:
    """Return True only for HTTPS URLs on official europa.eu hosts."""
    return _OFFICIAL_SOURCE_URL.fullmatch(value) is not None


def with_disclaimer(text: str) -> str:
    """Prepend the mandatory disclaimer to a generated document."""
    return f"{DISCLAIMER}\n\n{text.lstrip()}"
