"""Tests for the mandatory disclaimer and banned-language checker."""

from cra_kit.constants import (
    BANNED_PHRASES,
    DISCLAIMER,
    check_language,
    with_disclaimer,
)


def test_disclaimer_is_exact_and_says_not_legal_advice() -> None:
    assert DISCLAIMER == (
        "This is guidance, not legal advice. Verify with official sources and, "
        "if needed, a qualified professional."
    )
    assert "not legal advice" in DISCLAIMER.lower()


def test_every_banned_phrase_is_detected() -> None:
    for phrase in BANNED_PHRASES:
        assert check_language(f"Result: {phrase}.") == [phrase]


def test_checker_is_case_insensitive_and_reports_all_matches() -> None:
    text = "YOU ARE COMPLIANT and guaranteed compliant."
    assert check_language(text) == ["you are compliant", "guaranteed compliant"]


def test_clean_text_passes() -> None:
    assert check_language("Likely in scope. Verify the official text.") == []


def test_with_disclaimer_prepends_once() -> None:
    output = with_disclaimer("# Checklist\n\n- item\n")
    assert output.startswith(DISCLAIMER)
    assert output.count(DISCLAIMER) == 1
    assert output.endswith("- item\n")
