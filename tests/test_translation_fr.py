"""Checks for the French translation. All checks run locally.

The autouse socket guard in ``conftest.py`` forbids network access, so no test
fetches a URL. Source URLs are compared as strings only.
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
EN_TEMPLATES_DIR = ROOT / "templates"
FR_DIR = ROOT / "translations" / "fr"
FR_OBLIGATIONS_DIR = FR_DIR / "obligations"
FR_TEMPLATES_DIR = FR_DIR / "templates"

ROLES: tuple[str, ...] = (
    "manufacturer",
    "distributor",
    "importer",
    "non_commercial",
)
TEMPLATE_NAMES: tuple[str, ...] = (
    "vulnerability-process.md",
    "incident-report.md",
    "evidence-log.md",
)

FR_DISCLAIMER = (
    "Ceci est un guide, et non un conseil juridique. Vérifiez auprès de "
    "sources officielles et, si nécessaire, consultez un professionnel "
    "qualifié."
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

OFFICIAL_HOSTS = frozenset({"eur-lex.europa.eu"})
BLANK_PATTERN = re.compile(r"_{4,}")
URL_PATTERN = re.compile(r"https?://[^\s)>|\]]+")


def load_items(path: Path) -> list[dict[str, Any]]:
    """Load a YAML list of obligation items."""
    data: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, list), f"{path}: expected a list of items"
    assert all(isinstance(item, dict) for item in data), f"{path}: bad item"
    return data


def items(directory: Path, role: str) -> list[dict[str, Any]]:
    """Load the items for one role from *directory*."""
    return load_items(directory / f"{role}.yaml")


def fr_yaml_files() -> list[Path]:
    """Return the translated obligation files in stable order."""
    return sorted(FR_OBLIGATIONS_DIR.glob("*.yaml"))


def markdown_files() -> list[Path]:
    """Return every translated Markdown file in stable order."""
    return sorted(FR_DIR.rglob("*.md"))


def fr_checked_files() -> list[Path]:
    """Return every translated file that may contain URLs or banned text."""
    return [*fr_yaml_files(), *markdown_files()]


def test_french_files_exist() -> None:
    assert len(fr_yaml_files()) == len(ROLES)
    for role in ROLES:
        assert (FR_OBLIGATIONS_DIR / f"{role}.yaml").is_file()
    for name in TEMPLATE_NAMES:
        assert (FR_TEMPLATES_DIR / name).is_file()
    assert (FR_DIR / "review.md").is_file()


@pytest.mark.parametrize("role", ROLES)
def test_item_ids_match_english_in_order(role: str) -> None:
    french = items(FR_OBLIGATIONS_DIR, role)
    english = items(EN_OBLIGATIONS_DIR, role)
    fr_ids = [str(item["id"]) for item in french]
    en_ids = [str(item["id"]) for item in english]
    assert fr_ids == en_ids


@pytest.mark.parametrize(
    ("role", "field"),
    [(role, field) for role in ROLES for field in UNCHANGED_FIELDS],
)
def test_unchanged_fields_match_english(role: str, field: str) -> None:
    french = items(FR_OBLIGATIONS_DIR, role)
    english = items(EN_OBLIGATIONS_DIR, role)
    assert [item[field] for item in french] == [item[field] for item in english]


@pytest.mark.parametrize(
    ("role", "field"),
    [(role, field) for role in ROLES for field in TRANSLATED_FIELDS],
)
def test_translated_fields_are_non_empty(role: str, field: str) -> None:
    for item in items(FR_OBLIGATIONS_DIR, role):
        assert str(item[field]).strip(), (role, item["id"], field)


@pytest.mark.parametrize(
    ("role", "field"),
    [(role, field) for role in ROLES for field in TRANSLATED_FIELDS],
)
def test_translated_fields_differ_from_english(role: str, field: str) -> None:
    french = items(FR_OBLIGATIONS_DIR, role)
    english = items(EN_OBLIGATIONS_DIR, role)
    assert [item[field] for item in french] != [item[field] for item in english]


@pytest.mark.parametrize(
    "path",
    fr_checked_files(),
    ids=lambda path: str(path.relative_to(ROOT)),
)
def test_urls_use_official_hosts_only(path: Path) -> None:
    for url in URL_PATTERN.findall(path.read_text(encoding="utf-8")):
        host = (urlparse(url.rstrip(".,;:!?")).hostname or "").lower()
        assert host in OFFICIAL_HOSTS, (path.name, url)


@pytest.mark.parametrize("path", markdown_files(), ids=lambda path: path.name)
def test_disclaimer_is_first_line(path: Path) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == FR_DISCLAIMER, path.name


@pytest.mark.parametrize("path", markdown_files(), ids=lambda path: path.name)
def test_disclaimer_says_not_legal_advice(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert "non un conseil juridique" in text, path.name


@pytest.mark.parametrize(
    "path",
    fr_checked_files(),
    ids=lambda path: str(path.relative_to(ROOT)),
)
def test_no_english_banned_phrases(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    lowered = text.lower()
    assert check_language(text) == [], path.name
    for phrase in BANNED_PHRASES:
        assert phrase not in lowered, (path.name, phrase)


@pytest.mark.parametrize("name", TEMPLATE_NAMES)
def test_templates_keep_fill_in_blanks(name: str) -> None:
    english = (EN_TEMPLATES_DIR / name).read_text(encoding="utf-8")
    french = (FR_TEMPLATES_DIR / name).read_text(encoding="utf-8")
    en_blanks = len(BLANK_PATTERN.findall(english))
    fr_blanks = len(BLANK_PATTERN.findall(french))
    assert fr_blanks == en_blanks, name


@pytest.mark.parametrize("name", TEMPLATE_NAMES)
def test_templates_keep_official_urls(name: str) -> None:
    english = (EN_TEMPLATES_DIR / name).read_text(encoding="utf-8")
    french = (FR_TEMPLATES_DIR / name).read_text(encoding="utf-8")
    assert URL_PATTERN.findall(french) == URL_PATTERN.findall(english), name


def test_review_is_unsigned() -> None:
    text = (FR_DIR / "review.md").read_text(encoding="utf-8")
    assert "non renseigné" in text
    assert "en attente" in text
    for blank in ("Nom du réviseur", "Date de la revue", "Notes du réviseur"):
        assert blank in text, blank
