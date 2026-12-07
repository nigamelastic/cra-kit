"""Tests for the German translation.

All checks are local. The autouse socket guard in ``conftest.py`` forbids
network access, so no test can fetch a URL or an official source.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import pytest
import yaml

from cra_kit.constants import BANNED_PHRASES, check_language

ROOT = Path(__file__).resolve().parents[1]
EN_OBLIGATIONS_DIR = ROOT / "content" / "obligations"
DE_DIR = ROOT / "translations" / "de"
DE_OBLIGATIONS_DIR = DE_DIR / "obligations"
DE_TEMPLATES_DIR = DE_DIR / "templates"

ROLES: tuple[str, ...] = ("manufacturer", "distributor", "importer", "non_commercial")

DE_DISCLAIMER = (
    "Dies ist eine Anleitung, keine Rechtsberatung. Prüfen Sie offizielle "
    "Quellen und, wenn nötig, eine qualifizierte Fachkraft."
)

TRANSLATED_FIELDS: tuple[str, ...] = ("title", "plain", "action")
UNCHANGED_FIELDS: tuple[str, ...] = (
    "id",
    "role",
    "source_url",
    "source_note",
    "applies_when",
    "verify_date",
    "priority",
)

EXPECTED_TEMPLATES: tuple[str, ...] = (
    "vulnerability-process.md",
    "incident-report.md",
    "evidence-log.md",
)
OFFICIAL_URL = "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng"
OFFICIAL_HOSTS = frozenset({"eur-lex.europa.eu"})
BLANK_PATTERN = re.compile(r"_{4,}")
URL_PATTERN = re.compile(r"https?://[^\s)>|\]]+")

MARKDOWN_FILES: tuple[Path, ...] = tuple(sorted(DE_DIR.rglob("*.md")))
TEMPLATE_FILES: tuple[Path, ...] = tuple(sorted(DE_TEMPLATES_DIR.glob("*.md")))
YAML_FILES: tuple[Path, ...] = tuple(
    DE_OBLIGATIONS_DIR / f"{role}.yaml" for role in ROLES
)
ALL_GERMAN_FILES: tuple[Path, ...] = YAML_FILES + MARKDOWN_FILES


def load_items(path: Path) -> list[dict[str, Any]]:
    """Load a YAML list of obligation items."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, list), f"{path.name}: expected a list of items"
    assert all(isinstance(item, dict) for item in data), f"{path.name}: bad item"
    return data


EN_ITEMS: dict[str, list[dict[str, Any]]] = {
    role: load_items(EN_OBLIGATIONS_DIR / f"{role}.yaml") for role in ROLES
}
DE_ITEMS: dict[str, list[dict[str, Any]]] = {
    role: load_items(DE_OBLIGATIONS_DIR / f"{role}.yaml") for role in ROLES
}
PAIRS: list[tuple[str, dict[str, Any], dict[str, Any]]] = [
    (role, en, de)
    for role in ROLES
    for en, de in zip(EN_ITEMS[role], DE_ITEMS[role], strict=False)
]
CASE_IDS = [f"{role}:{en.get('id', 'no-id')}" for role, en, _de in PAIRS]


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_all_german_files_exist() -> None:
    for path in YAML_FILES:
        assert path.is_file(), path.name
    for name in EXPECTED_TEMPLATES:
        assert (DE_TEMPLATES_DIR / name).is_file(), name
    assert (DE_DIR / "review.md").is_file()


@pytest.mark.parametrize("role", ROLES)
def test_item_counts_match_english(role: str) -> None:
    assert len(DE_ITEMS[role]) == len(EN_ITEMS[role]), role


@pytest.mark.parametrize("role", ROLES)
def test_item_ids_match_english_in_order(role: str) -> None:
    assert [item["id"] for item in DE_ITEMS[role]] == [
        item["id"] for item in EN_ITEMS[role]
    ]


@pytest.mark.parametrize(("role", "en", "de"), PAIRS, ids=CASE_IDS)
def test_unchanged_fields_match_english(
    role: str, en: dict[str, Any], de: dict[str, Any]
) -> None:
    assert set(de) == set(en), (role, en["id"])
    for field in UNCHANGED_FIELDS:
        assert de[field] == en[field], (role, en["id"], field)


@pytest.mark.parametrize(("role", "en", "de"), PAIRS, ids=CASE_IDS)
def test_translated_fields_are_non_empty(
    role: str, en: dict[str, Any], de: dict[str, Any]
) -> None:
    for field in TRANSLATED_FIELDS:
        value = de[field]
        assert isinstance(value, str) and value.strip(), (role, en["id"], field)
        assert value.strip() != str(en[field]).strip(), (role, en["id"], field)


@pytest.mark.parametrize(("role", "en", "de"), PAIRS, ids=CASE_IDS)
def test_german_items_cite_only_official_sources(
    role: str, en: dict[str, Any], de: dict[str, Any]
) -> None:
    url = str(de["source_url"])
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    assert parsed.scheme == "https", (role, en["id"], url)
    assert host in OFFICIAL_HOSTS or host.endswith(".europa.eu"), (
        role,
        en["id"],
        url,
    )


@pytest.mark.parametrize("path", ALL_GERMAN_FILES, ids=lambda path: path.name)
def test_all_urls_are_on_official_hosts(path: Path) -> None:
    for url in URL_PATTERN.findall(_read(path)):
        parsed = urlparse(url.rstrip(".,;:!?"))
        host = (parsed.hostname or "").lower()
        assert parsed.scheme == "https", (path.name, url)
        assert host in OFFICIAL_HOSTS or host.endswith(".europa.eu"), (
            path.name,
            url,
        )


def test_disclaimer_translation_says_no_legal_advice() -> None:
    assert "keine Rechtsberatung" in DE_DISCLAIMER
    assert "offizielle Quellen" in DE_DISCLAIMER
    assert "qualifizierte Fachkraft" in DE_DISCLAIMER


@pytest.mark.parametrize("path", MARKDOWN_FILES, ids=lambda path: path.name)
def test_disclaimer_is_first_line_of_every_markdown_file(path: Path) -> None:
    lines = _read(path).splitlines()
    assert lines[0] == DE_DISCLAIMER, path.name
    assert DE_DISCLAIMER in _read(path), path.name


@pytest.mark.parametrize("path", TEMPLATE_FILES, ids=lambda path: path.name)
def test_translated_templates_keep_blanks_and_official_url(path: Path) -> None:
    text = _read(path)
    assert BLANK_PATTERN.search(text), path.name
    assert OFFICIAL_URL in text, path.name


def test_review_file_is_unsigned() -> None:
    text = _read(DE_DIR / "review.md")
    assert "nicht unterzeichnet" in text
    assert "noch nicht geprüft" in text
    assert BLANK_PATTERN.search(text)


@pytest.mark.parametrize("path", ALL_GERMAN_FILES, ids=lambda path: path.name)
def test_no_english_banned_phrases(path: Path) -> None:
    text = _read(path)
    assert check_language(text) == [], path.name
    for phrase in BANNED_PHRASES:
        assert phrase not in text.lower(), (path.name, phrase)
