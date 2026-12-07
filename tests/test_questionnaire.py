"""Tests for the SPEC section 5 branching rules."""

from __future__ import annotations

import pytest

from cra_kit.constants import check_language
from cra_kit.models import Answers, Role, Scope
from cra_kit.questionnaire import SOURCE_URLS, evaluate

_CLEAN = Answers(
    has_digital_elements=True,
    placed_on_eu_market=True,
    develops_or_has_developed=False,
    own_branding=False,
    substantial_modification=False,
    non_commercial=False,
)


def _answers(**changes: bool | None) -> Answers:
    return _CLEAN.model_copy(update=changes)


def test_no_eu_market_does_not_assume_out_of_scope() -> None:
    result = evaluate(_answers(placed_on_eu_market=False))
    assert result.scope is Scope.NEEDS_MORE_INFORMATION
    assert result.role is Role.UNKNOWN
    text = " ".join(result.reasons)
    assert "EU market" in text
    assert "do not apply" in text


def test_all_unknown_answers_return_needs_more_information() -> None:
    result = evaluate(Answers())
    assert result.scope is Scope.NEEDS_MORE_INFORMATION
    assert result.role is Role.UNKNOWN
    assert "develop" in " ".join(result.reasons)


def test_one_unknown_answer_returns_needs_more_information() -> None:
    result = evaluate(_answers(non_commercial=None))
    assert result.scope is Scope.NEEDS_MORE_INFORMATION
    assert "non-commercial" in " ".join(result.reasons)


def test_unknown_eu_market_is_not_treated_as_no() -> None:
    result = evaluate(_answers(placed_on_eu_market=None))
    assert result.scope is Scope.NEEDS_MORE_INFORMATION
    assert result.role is Role.UNKNOWN


def test_no_digital_elements_is_likely_out_of_scope() -> None:
    result = evaluate(_answers(has_digital_elements=False))
    assert result.scope is Scope.LIKELY_OUT_OF_SCOPE
    assert "official definition" in " ".join(result.reasons)


def test_developer_is_manufacturer() -> None:
    result = evaluate(_answers(develops_or_has_developed=True))
    assert result.scope is Scope.LIKELY_IN_SCOPE
    assert result.role is Role.MANUFACTURER


def test_own_branding_developer_is_manufacturer_with_cited_note() -> None:
    result = evaluate(_answers(develops_or_has_developed=True, own_branding=True))
    assert result.scope is Scope.LIKELY_IN_SCOPE
    assert result.role is Role.MANUFACTURER
    assert "manufacturer path" in " ".join(result.reasons)
    assert result.sources


def test_own_branding_non_developer_is_importer_with_cited_note() -> None:
    result = evaluate(_answers(own_branding=True))
    assert result.scope is Scope.LIKELY_IN_SCOPE
    assert result.role is Role.IMPORTER
    assert "someone else" in " ".join(result.reasons)
    assert result.sources


def test_substantial_modification_is_manufacturer_with_cited_note() -> None:
    result = evaluate(_answers(substantial_modification=True))
    assert result.scope is Scope.LIKELY_IN_SCOPE
    assert result.role is Role.MANUFACTURER
    assert "substantial modification" in " ".join(result.reasons)
    assert result.sources


def test_non_commercial_shows_conditions_without_declaring_exempt() -> None:
    result = evaluate(_answers(non_commercial=True))
    text = " ".join([result.summary, *result.reasons])
    assert result.scope is Scope.NEEDS_MORE_INFORMATION
    assert result.role is Role.NON_COMMERCIAL
    assert "exemption" in text
    assert "conditions" in text
    assert "cannot decide" in text
    assert check_language(text) == []


def test_non_commercial_is_checked_before_branding() -> None:
    result = evaluate(
        _answers(
            non_commercial=True,
            own_branding=True,
            develops_or_has_developed=True,
        )
    )
    assert result.scope is Scope.NEEDS_MORE_INFORMATION
    assert result.role is Role.NON_COMMERCIAL


def test_plain_supplier_is_distributor() -> None:
    result = evaluate(_answers())
    assert result.scope is Scope.LIKELY_IN_SCOPE
    assert result.role is Role.DISTRIBUTOR


_SCENARIO_CASES: tuple[tuple[str, Answers], ...] = (
    ("no-eu-market", _answers(placed_on_eu_market=False)),
    ("all-unknown", Answers()),
    ("no-digital-elements", _answers(has_digital_elements=False)),
    ("non-commercial", _answers(non_commercial=True)),
    (
        "branding-manufacturer",
        _answers(develops_or_has_developed=True, own_branding=True),
    ),
    ("branding-importer", _answers(own_branding=True)),
    ("modification", _answers(substantial_modification=True)),
    ("manufacturer", _answers(develops_or_has_developed=True)),
    ("distributor", _answers()),
)

_SCENARIOS = [pytest.param(answers, id=case_id) for case_id, answers in _SCENARIO_CASES]


@pytest.mark.parametrize("answers", _SCENARIOS)
def test_every_result_has_reasons_sources_and_no_verdict(answers: Answers) -> None:
    result = evaluate(answers)
    assert result.reasons
    assert result.sources
    assert set(result.sources) <= set(SOURCE_URLS)
    assert result.scope in set(Scope)
    output = " ".join([result.summary, *result.reasons])
    assert check_language(output) == []
    assert "compliant" not in output.lower()


def test_all_four_roles_are_reachable() -> None:
    roles = {evaluate(answers).role for _case_id, answers in _SCENARIO_CASES}
    assert {
        Role.MANUFACTURER,
        Role.DISTRIBUTOR,
        Role.IMPORTER,
        Role.NON_COMMERCIAL,
    } <= roles


def test_source_urls_are_official_eurlex_pages() -> None:
    assert SOURCE_URLS == {
        "cra-eli-2024-2847": "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "cra-summary": (
            "https://eur-lex.europa.eu/EN/legal-content/summary/"
            "horizontal-cybersecurity-requirements-for-products-with-"
            "digital-elements-cyber-resilience-act.html"
        ),
    }
    for url in SOURCE_URLS.values():
        assert url.startswith("https://eur-lex.europa.eu/")
