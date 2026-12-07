"""Tests for the questionnaire data models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from cra_kit.models import Answers, ApplicabilityResult, Role, Scope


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
