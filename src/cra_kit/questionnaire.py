"""Applicability branching for the CRA questionnaire.

This implements SPEC section 5. The order is deliberate:

1. No EU-market placement -> needs more information, never "out of scope".
2. Any unanswered question -> needs more information, never a guess.
3. No digital elements -> likely out of scope, based on the official definition.
4. Non-commercial -> show the exemption conditions; decide nothing.
5. Own branding -> manufacturer path, with a cited note.
6. Substantial modification -> manufacturer path, with a cited note.
7. Developer -> manufacturer; otherwise -> distributor.

No branch declares anyone compliant or exempt. All sources are official EU
pages. Nothing here is legal advice.
"""

from __future__ import annotations

from cra_kit.models import Answers, ApplicabilityResult, Role, Scope

SOURCE_URLS: dict[str, str] = {
    "cra-eli-2024-2847": "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
    "cra-summary": (
        "https://eur-lex.europa.eu/EN/legal-content/summary/"
        "horizontal-cybersecurity-requirements-for-products-with-"
        "digital-elements-cyber-resilience-act.html"
    ),
}

_ALL_SOURCES: list[str] = list(SOURCE_URLS)

_SCOPE_LABELS: dict[Scope, str] = {
    Scope.LIKELY_IN_SCOPE: "Likely in scope",
    Scope.LIKELY_OUT_OF_SCOPE: "Likely out of scope",
    Scope.NEEDS_MORE_INFORMATION: "Needs more information",
}

_FIELD_LABELS: dict[str, str] = {
    "has_digital_elements": "whether the product has digital elements",
    "placed_on_eu_market": "whether the product is placed on the EU market",
    "develops_or_has_developed": (
        "whether you develop the product or have it developed"
    ),
    "own_branding": "whether the product uses your own name or trademark",
    "substantial_modification": "whether you substantially modify the product",
    "non_commercial": "whether you supply it only for non-commercial purposes",
}


def _result(*, scope: Scope, role: Role, reasons: list[str]) -> ApplicabilityResult:
    """Build a result with official sources and a plain-language summary."""
    return ApplicabilityResult(
        scope=scope,
        role=role,
        reasons=reasons,
        sources=list(_ALL_SOURCES),
        summary=f"{_SCOPE_LABELS[scope]}. {reasons[0]}",
    )


def evaluate(answers: Answers) -> ApplicabilityResult:
    """Turn six local answers into scope guidance, reasons and source keys."""
    if answers.placed_on_eu_market is False:
        return _result(
            scope=Scope.NEEDS_MORE_INFORMATION,
            role=Role.UNKNOWN,
            reasons=[
                "You said the product is not placed on the EU market.",
                "That does not tell us that CRA rules do not apply.",
                "Check where the product is made available, then answer again.",
            ],
        )

    known = answers.model_dump()
    missing = [label for field, label in _FIELD_LABELS.items() if known[field] is None]
    if missing:
        return _result(
            scope=Scope.NEEDS_MORE_INFORMATION,
            role=Role.UNKNOWN,
            reasons=[
                "We need more answers before we can give guidance.",
                "Please answer: " + "; ".join(missing) + ".",
            ],
        )

    if answers.has_digital_elements is False:
        return _result(
            scope=Scope.LIKELY_OUT_OF_SCOPE,
            role=Role.UNKNOWN,
            reasons=[
                "The CRA covers products with digital elements, including software.",
                "You said this product has none, so it is likely outside CRA scope.",
                (
                    "Check the official definition. Verify current status "
                    "in the official text."
                ),
            ],
        )

    if answers.non_commercial:
        return _result(
            scope=Scope.NEEDS_MORE_INFORMATION,
            role=Role.NON_COMMERCIAL,
            reasons=[
                (
                    "You said you develop or supply the product only for "
                    "non-commercial purposes."
                ),
                (
                    "The CRA has an exemption with conditions for some "
                    "non-commercial activity."
                ),
                (
                    "Check each condition in the official text, for example "
                    "hobby or research use."
                ),
                (
                    "We cannot decide for you. Verify the conditions or ask "
                    "a qualified professional."
                ),
            ],
        )

    if answers.own_branding:
        develops = answers.develops_or_has_developed
        role = Role.MANUFACTURER if develops else Role.IMPORTER
        note = (
            "You develop the product and place it on the EU market under your "
            "name or trademark."
            if develops
            else (
                "You place a product made by someone else on the EU market "
                "under your name or trademark."
            )
        )
        return _result(
            scope=Scope.LIKELY_IN_SCOPE,
            role=role,
            reasons=[
                note,
                (
                    "This points to the manufacturer path. Check the official "
                    "text for the exact rule."
                ),
            ],
        )

    if answers.substantial_modification:
        return _result(
            scope=Scope.LIKELY_IN_SCOPE,
            role=Role.MANUFACTURER,
            reasons=[
                "You substantially modify a product with digital elements.",
                (
                    "This can put you on the manufacturer path. Check how "
                    "the official text defines a substantial modification."
                ),
            ],
        )

    if answers.develops_or_has_developed:
        return _result(
            scope=Scope.LIKELY_IN_SCOPE,
            role=Role.MANUFACTURER,
            reasons=[
                (
                    "You develop the product, or have it developed, and place "
                    "it on the EU market."
                ),
                "This points to the manufacturer role. Check the official text.",
            ],
        )

    return _result(
        scope=Scope.LIKELY_IN_SCOPE,
        role=Role.DISTRIBUTOR,
        reasons=[
            (
                "You supply a product with digital elements on the EU market "
                "without changing it or using your own name."
            ),
            (
                "This points to the distributor role. Duties differ from "
                "manufacturer duties. Check the official text."
            ),
        ],
    )
