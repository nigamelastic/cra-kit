"""Tests for the questionnaire data models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from cra_kit.models import (
    Answers,
    ApplicabilityResult,
    ContentRole,
    ObligationItem,
    Role,
    Scope,
)


def test_answers_default_to_unknown() -> None:
    assert Answers().model_dump() == {
        "has_digital_elements": None,
        "placed_on_eu_market": None,
        "develops_or_has_developed": None,
        "own_branding": None,
        "substantial_modification": None,
        "non_commercial": None,
    }


def test_answers_reject_typo_fields() -> None:
    with pytest.raises(ValidationError):
        Answers(placed_on_eu_markt=True)  # type: ignore[call-arg]


def test_scope_values_are_exact() -> None:
    assert {member.value for member in Scope} == {
        "likely_in_scope",
        "likely_out_of_scope",
        "needs_more_information",
    }


def test_role_values_cover_four_roles_and_unknown() -> None:
    assert {member.value for member in Role} == {
        "manufacturer",
        "distributor",
        "importer",
        "non_commercial",
        "unknown",
    }


def test_result_requires_a_reason_and_a_source() -> None:
    with pytest.raises(ValidationError):
        ApplicabilityResult(
            scope=Scope.NEEDS_MORE_INFORMATION, reasons=[], sources=["cra-summary"]
        )
    with pytest.raises(ValidationError):
        ApplicabilityResult(
            scope=Scope.NEEDS_MORE_INFORMATION, reasons=["A reason."], sources=[]
        )


def valid_item() -> dict[str, object]:
    """Return an obligation item that matches content/items.schema.json."""
    return {
        "id": "vuln-handling-01",
        "title": "Have a vulnerability handling process",
        "plain": "Write down how you receive, assess and fix security issues.",
        "action": "Create a one-page document describing who does what.",
        "source_url": "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "role": "manufacturer",
        "applies_when": {"role": ["manufacturer"], "scope": ["likely_in_scope"]},
    }


def test_obligation_item_accepts_the_documented_shape() -> None:
    item = ObligationItem.model_validate(valid_item())
    assert item.applies_when.role == [ContentRole.MANUFACTURER]
    assert item.applies_when.scope == [Scope.LIKELY_IN_SCOPE]


def test_obligation_item_rejects_unknown_role() -> None:
    bad = valid_item() | {
        "applies_when": {"role": ["unknown"], "scope": ["likely_in_scope"]}
    }
    with pytest.raises(ValidationError):
        ObligationItem.model_validate(bad)


def test_obligation_item_rejects_duplicate_scope() -> None:
    bad = valid_item() | {
        "applies_when": {
            "role": ["manufacturer"],
            "scope": ["likely_in_scope", "likely_in_scope"],
        }
    }
    with pytest.raises(ValidationError):
        ObligationItem.model_validate(bad)


def test_obligation_item_rejects_extra_fields() -> None:
    with pytest.raises(ValidationError):
        ObligationItem.model_validate(valid_item() | {"legal_advice": "yes"})


def test_obligation_item_rejects_a_non_official_source() -> None:
    with pytest.raises(ValidationError):
        ObligationItem.model_validate(
            valid_item() | {"source_url": "https://example.com/reg"}
        )


@pytest.mark.parametrize(
    "bad_url",
    [
        "https://europa.eu/with space",
        "https://europa.eu/one\ntwo",
        "https://europa.eu/trailing\n",
        "https://europa.eu/\ttab",
        "https://europa.eu/<script>",
        "http://europa.eu/reg",
    ],
)
def test_obligation_item_rejects_unsafe_source_urls(bad_url: str) -> None:
    with pytest.raises(ValidationError):
        ObligationItem.model_validate(valid_item() | {"source_url": bad_url})


def test_obligation_item_rejects_duplicate_role() -> None:
    bad = valid_item() | {
        "applies_when": {
            "role": ["manufacturer", "manufacturer"],
            "scope": ["likely_in_scope"],
        }
    }
    with pytest.raises(ValidationError):
        ObligationItem.model_validate(bad)
