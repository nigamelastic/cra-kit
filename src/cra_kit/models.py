"""Pydantic models for the CRA applicability questionnaire.

Every answer is an optional boolean: ``None`` means "not answered". A missing
answer is never treated as ``False``. Results carry scope guidance, never a
legal verdict.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Scope(StrEnum):
    """The only three scope outcomes the tool may give."""

    LIKELY_IN_SCOPE = "likely_in_scope"
    LIKELY_OUT_OF_SCOPE = "likely_out_of_scope"
    NEEDS_MORE_INFORMATION = "needs_more_information"


class Role(StrEnum):
    """Approximate role used to pick checklist items later.

    A role is guidance for filtering content. It is not a legal classification.
    """

    MANUFACTURER = "manufacturer"
    DISTRIBUTOR = "distributor"
    IMPORTER = "importer"
    NON_COMMERCIAL = "non_commercial"
    UNKNOWN = "unknown"


class Answers(BaseModel):
    """Six answers gathered locally from the user.

    ``bool | None`` is the same as ``Optional[bool]``: unknown stays unknown.
    Unknown fields are forbidden so a typo cannot silently become an answer.
    """

    model_config = ConfigDict(extra="forbid")

    has_digital_elements: bool | None = Field(
        default=None,
        description="Does the product contain software or other digital parts?",
    )
    placed_on_eu_market: bool | None = Field(
        default=None,
        description="Is the product placed or made available on the EU market?",
    )
    develops_or_has_developed: bool | None = Field(
        default=None,
        description="Do you develop the product, or have someone develop it for you?",
    )
    own_branding: bool | None = Field(
        default=None,
        description="Is the product sold under your own name or trademark?",
    )
    substantial_modification: bool | None = Field(
        default=None,
        description=(
            "Do you substantially change the product after it reaches the market?"
        ),
    )
    non_commercial: bool | None = Field(
        default=None,
        description="Do you develop or supply it only for non-commercial purposes?",
    )


class ApplicabilityResult(BaseModel):
    """Scope guidance with reasons and official source keys.

    ``sources`` holds keys from ``questionnaire.SOURCE_URLS``, not raw URLs,
    so every item can be resolved to an official EU page.
    """

    model_config = ConfigDict(extra="forbid")

    scope: Scope
    role: Role = Role.UNKNOWN
    reasons: list[str] = Field(min_length=1)
    sources: list[str] = Field(min_length=1)
    summary: str = ""
