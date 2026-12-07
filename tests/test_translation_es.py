"""Guardrails for the Spanish translation.

Every check is local. The autouse socket guard in ``conftest.py`` forbids
network access, so no test can fetch a URL.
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
EN_DIR = ROOT / "content" / "obligations"
ES_DIR = ROOT / "translations" / "es"
ES_OBLIGATIONS = ES_DIR / "obligations"
ES_TEMPLATES = ES_DIR / "templates"

ROLES: tuple[str, ...] = (
    "manufacturer",
    "distributor",
    "importer",
    "non_commercial",
)
TRANSLATED_FIELDS: tuple[str, ...] = ("title", "plain", "action")
PRESERVED_FIELDS: tuple[str, ...] = (
    "id",
    "role",
    "source_url",
    "source_note",
    "applies_when",
    "verify_date",
    "priority",
)

ES_DISCLAIMER = (
    "Esto es una guía, no asesoramiento jurídico. Verifica con fuentes "
    "oficiales y, si es necesario, consulta a un profesional cualificado."
)

OFFICIAL_HOSTS = frozenset({"eur-lex.europa.eu"})
OFFICIAL_URL = "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng"

# Spanish equivalents of the English banned phrases. A translation must
# never turn scope guidance into a verdict about the user.
SPANISH_BANNED_PHRASES: tuple[str, ...] = (
    "usted cumple",
    "está certificado",
    "garantizado conforme",
    "exento legalmente",
    "no se necesita asesoramiento jurídico",
)

BLANK_PATTERN = re.compile(r"_{4,}")
URL_PATTERN = re.compile(r"https?://[^\s)\]>|'\"]+")
YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{2}\b")


def load_items(path: Path) -> list[dict[str, Any]]:
    """Load the item list from one obligation file."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, list), f"{path}: expected a list of items"
    assert all(isinstance(item, dict) for item in data), f"{path}: bad item"
    return data


EN_ITEMS = {role: load_items(EN_DIR / f"{role}.yaml") for role in ROLES}
ES_ITEMS = {role: load_items(ES_OBLIGATIONS / f"{role}.yaml") for role in ROLES}

CASES = [(role, index) for role in ROLES for index in range(len(ES_ITEMS[role]))]
CASE_IDS = [f"{role}:{ES_ITEMS[role][index]['id']}" for role, index in CASES]

MD_FILES = tuple(sorted(ES_DIR.rglob("*.md")))
TEMPLATE_FILES = tuple(sorted(ES_TEMPLATES.glob("*.md")))
ALL_ES_FILES = tuple(sorted(path for path in ES_DIR.rglob("*") if path.is_file()))


def file_id(path: Path) -> str:
    """Short, stable pytest ID for a translated file."""
    return str(path.relative_to(ROOT))


def test_translated_files_exist() -> None:
    for role in ROLES:
        assert (ES_OBLIGATIONS / f"{role}.yaml").is_file(), role
    assert len(TEMPLATE_FILES) == 3, "three templates must be translated"
    assert (ES_DIR / "review.md").is_file()
    assert not (ES_DIR / "README.md").exists(), "shared index is central"


@pytest.mark.parametrize("role", ROLES)
def test_ids_match_in_order(role: str) -> None:
    en_ids = [str(item["id"]) for item in EN_ITEMS[role]]
    es_ids = [str(item["id"]) for item in ES_ITEMS[role]]
    assert es_ids == en_ids, role


@pytest.mark.parametrize("role", ROLES)
def test_preserved_fields_match_english(role: str) -> None:
    for en_item, es_item in zip(EN_ITEMS[role], ES_ITEMS[role], strict=True):
        for field in PRESERVED_FIELDS:
            assert es_item.get(field) == en_item.get(field), (
                role,
                en_item["id"],
                field,
            )


@pytest.mark.parametrize(("role", "index"), CASES, ids=CASE_IDS)
def test_translated_fields_are_non_empty_and_changed(role: str, index: int) -> None:
    en_item = EN_ITEMS[role][index]
    es_item = ES_ITEMS[role][index]
    for field in TRANSLATED_FIELDS:
        value = es_item.get(field)
        assert isinstance(value, str) and value.strip(), (
            role,
            es_item["id"],
            field,
        )
        assert value != en_item.get(field), (role, es_item["id"], field)


@pytest.mark.parametrize(("role", "index"), CASES, ids=CASE_IDS)
def test_no_article_numbers_or_dates_added(role: str, index: int) -> None:
    item = ES_ITEMS[role][index]
    for field in TRANSLATED_FIELDS:
        text = str(item[field]).lower()
        assert not YEAR_PATTERN.search(text), (role, item["id"], field)
        assert "artículo" not in text, (role, item["id"], field)
        assert "art." not in text, (role, item["id"], field)


@pytest.mark.parametrize("path", ALL_ES_FILES, ids=file_id)
def test_only_official_source_urls(path: Path) -> None:
    for url in URL_PATTERN.findall(path.read_text(encoding="utf-8")):
        clean = url.rstrip(".,;:!?")
        parsed = urlparse(clean)
        assert parsed.scheme == "https", (path.name, clean)
        host = (parsed.hostname or "").lower()
        assert host in OFFICIAL_HOSTS or host.endswith(".europa.eu"), (
            path.name,
            clean,
        )


@pytest.mark.parametrize("path", MD_FILES, ids=file_id)
def test_disclaimer_is_first_line(path: Path) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines, path.name
    assert lines[0] == ES_DISCLAIMER, (path.name, lines[0])


@pytest.mark.parametrize("path", ALL_ES_FILES, ids=file_id)
def test_no_banned_phrases(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    lowered = text.lower()
    assert check_language(text) == [], (path.name, check_language(text))
    for phrase in (*BANNED_PHRASES, *SPANISH_BANNED_PHRASES):
        assert phrase not in lowered, (path.name, phrase)


@pytest.mark.parametrize("path", TEMPLATE_FILES, ids=file_id)
def test_templates_keep_blanks_and_official_url(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert BLANK_PATTERN.search(text), path.name
    assert OFFICIAL_URL in text, path.name


def test_evidence_log_keeps_checklist_item_id() -> None:
    text = (ES_TEMPLATES / "evidence-log.md").read_text(encoding="utf-8")
    assert "vuln-handling-01" in text


def test_review_placeholder_is_unsigned() -> None:
    text = (ES_DIR / "review.md").read_text(encoding="utf-8")
    for label in (
        "Nombre de la persona revisora",
        "Fecha de la revisión",
        "Decisión",
        "Notas",
    ):
        assert label in text, label
    assert "sin firmar" in text
    assert BLANK_PATTERN.search(text)
