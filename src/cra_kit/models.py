"""Pydantic models for the CRA applicability questionnaire.

Every answer is an optional boolean: ``None`` means "not answered". A missing
answer is never treated as ``False``. Results carry scope guidance, never a
legal verdict.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from cra_kit.constants import is_official_url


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


class ContentRole(StrEnum):
    """The four roles an obligation item may target.

    Unlike :class:`Role`, this never includes ``unknown``: content has to say
    which role an item is for.
    """

    MANUFACTURER = "manufacturer"
    DISTRIBUTOR = "distributor"
    IMPORTER = "importer"
    NON_COMMERCIAL = "non_commercial"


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


class AppliesWhen(BaseModel):
    """Which roles and scope results an obligation item is shown for."""

    model_config = ConfigDict(extra="forbid")

    role: list[ContentRole] = Field(min_length=1)
    scope: list[Scope] = Field(min_length=1)

    @model_validator(mode="after")
    def _no_duplicates(self) -> AppliesWhen:
        if len(self.role) != len(set(self.role)):
            raise ValueError("role entries must be unique")
        if len(self.scope) != len(set(self.scope)):
            raise ValueError("scope entries must be unique")
        return self


# Mirrors content/items.schema.json. Keep the two in sync.
class ObligationItem(BaseModel):
    """One obligation item, validated against the documented content shape."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    title: str = Field(min_length=1)
    plain: str = Field(min_length=1)
    action: str = Field(min_length=1)
    source_url: str
    role: ContentRole | None = None
    source_note: str | None = None
    verify_date: bool | None = None
    priority: str | None = Field(default=None, min_length=1)
    applies_when: AppliesWhen

    @field_validator("source_url")
    @classmethod
    def _source_url_is_official(cls, value: str) -> str:
        if not is_official_url(value):
            raise ValueError("source_url must be an official HTTPS europa.eu URL")
        return value
