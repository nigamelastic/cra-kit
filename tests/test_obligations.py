"""Validate the obligation content for all four roles.

Every check is local. The autouse socket guard in ``conftest.py`` forbids
network access, so no test can fetch a URL.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import pytest
import yaml
from jsonschema import Draft202012Validator

from cra_kit.constants import BANNED_PHRASES, DISCLAIMER, check_language

ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = ROOT / "content"
OBLIGATIONS_DIR = CONTENT_DIR / "obligations"
ROLES: tuple[str, ...] = ("manufacturer", "distributor", "importer", "non_commercial")

ELI_URL = "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng"
SUMMARY_URL = (
    "https://eur-lex.europa.eu/EN/legal-content/summary/"
    "horizontal-cybersecurity-requirements-for-products-with-digital-elements-"
    "cyber-resilience-act.html"
)
LEDGER_URLS = frozenset({ELI_URL, SUMMARY_URL})
OFFICIAL_HOSTS = frozenset({"eur-lex.europa.eu"})
YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{2}\b")

REQUIRED_TOPICS: dict[str, tuple[str, ...]] = {
    "manufacturer": (
        "risk",
        "documentation",
        "vulnerability",
        "fix",
        "conformity",
        "instruction",
        "incident",
    ),
    "distributor": ("ce mark", "safe", "instruction", "authorities", "maker"),
    "importer": ("maker", "eu market", "trademark", "instruction", "authorities"),
    "non_commercial": ("conditions", "hobby", "share", "professional"),
}

SCHEMA: dict[str, Any] = json.loads(
    (CONTENT_DIR / "items.schema.json").read_text(encoding="utf-8")
)
LEDGER_TEXT = (CONTENT_DIR / "sources.md").read_text(encoding="utf-8")


def load_items(path: Path) -> list[dict[str, Any]]:
    """Load a list of items, or the ``items`` key of a mapping."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        raw: Any = data
    elif isinstance(data, dict):
        raw = data.get("items")
    else:
        raw = None
    assert isinstance(raw, list), f"{path.name}: expected a list of items"
    assert all(isinstance(item, dict) for item in raw), f"{path.name}: bad item"
    return raw


ITEMS_BY_ROLE: dict[str, list[dict[str, Any]]] = {
    role: load_items(OBLIGATIONS_DIR / f"{role}.yaml") for role in ROLES
}
CASES: list[tuple[str, dict[str, Any]]] = [
    (role, item) for role in ROLES for item in ITEMS_BY_ROLE[role]
]
CASE_IDS = [f"{role}:{item.get('id', 'no-id')}" for role, item in CASES]


def item_text(item: dict[str, Any]) -> str:
    """Join the user-visible text fields of one item."""
    return " ".join(str(item.get(field, "")) for field in ("title", "plain", "action"))


def test_all_role_files_exist() -> None:
    for role in ROLES:
        assert (OBLIGATIONS_DIR / f"{role}.yaml").is_file()


@pytest.mark.parametrize("role", ROLES)
def test_each_role_has_items(role: str) -> None:
    assert ITEMS_BY_ROLE[role], f"{role}.yaml has no items"


@pytest.mark.parametrize(("role", "item"), CASES, ids=CASE_IDS)
def test_item_matches_schema(role: str, item: dict[str, Any]) -> None:
    errors = [error.message for error in Draft202012Validator(SCHEMA).iter_errors(item)]
    assert errors == [], (role, item.get("id"), errors)


def test_ids_are_unique() -> None:
    ids = [str(item["id"]) for _role, item in CASES]
    assert len(ids) == len(set(ids)), "obligation IDs must be unique"
    assert "vuln-handling-01" in ids, "evidence-log.md refers to this item ID"


@pytest.mark.parametrize(("role", "item"), CASES, ids=CASE_IDS)
def test_source_url_is_official_and_in_ledger(role: str, item: dict[str, Any]) -> None:
    url = str(item["source_url"])
    assert url in LEDGER_URLS, (role, item["id"], url)
    assert url in LEDGER_TEXT, (role, item["id"], url)
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    assert parsed.scheme == "https", (role, item["id"], url)
    assert host in OFFICIAL_HOSTS or host.endswith(".europa.eu"), (
        role,
        item["id"],
        url,
    )


@pytest.mark.parametrize(("role", "item"), CASES, ids=CASE_IDS)
def test_plain_and_action_are_non_empty(role: str, item: dict[str, Any]) -> None:
    assert str(item["plain"]).strip(), (role, item["id"])
    assert str(item["action"]).strip(), (role, item["id"])


@pytest.mark.parametrize(("role", "item"), CASES, ids=CASE_IDS)
def test_no_banned_phrases(role: str, item: dict[str, Any]) -> None:
    text = " ".join(str(value) for value in item.values()).lower()
    assert check_language(text) == [], (role, item["id"])
    for phrase in BANNED_PHRASES:
        assert phrase not in text, (role, item["id"], phrase)


@pytest.mark.parametrize(("role", "item"), CASES, ids=CASE_IDS)
def test_applies_when_matches_file_role(role: str, item: dict[str, Any]) -> None:
    assert role in item["applies_when"]["role"], (role, item["id"])


@pytest.mark.parametrize(("role", "item"), CASES, ids=CASE_IDS)
def test_dates_are_flagged(role: str, item: dict[str, Any]) -> None:
    if YEAR_PATTERN.search(str(item["plain"]) + " " + str(item["action"])):
        assert item.get("verify_date") is True, (role, item["id"])


@pytest.mark.parametrize(("role", "item"), CASES, ids=CASE_IDS)
def test_source_note_prompts_verification(role: str, item: dict[str, Any]) -> None:
    note = str(item.get("source_note", ""))
    assert note, (role, item["id"])
    assert "verify" in note.lower(), (role, item["id"])


@pytest.mark.parametrize("role", ROLES)
def test_required_topics_are_covered(role: str) -> None:
    text = " ".join(item_text(item) for item in ITEMS_BY_ROLE[role]).lower()
    for topic in REQUIRED_TOPICS[role]:
        assert topic in text, (role, topic)


def test_files_carry_the_disclaimer() -> None:
    for role in ROLES:
        raw = (OBLIGATIONS_DIR / f"{role}.yaml").read_text(encoding="utf-8")
        assert DISCLAIMER in raw, role


def test_non_commercial_items_show_conditions_without_a_verdict() -> None:
    for item in ITEMS_BY_ROLE["non_commercial"]:
        text = item_text(item).lower()
        assert "exempt" not in text, item["id"]
        assert "verify" in str(item.get("source_note", "")).lower(), item["id"]
        assert item["applies_when"]["scope"] == ["needs_more_information"]
