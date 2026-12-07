"""Tests for the local, fill-in process templates."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlparse

import pytest

from cra_kit.constants import BANNED_PHRASES, DISCLAIMER, check_language

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"
TEMPLATES: tuple[Path, ...] = tuple(sorted(TEMPLATES_DIR.glob("*.md")))

OFFICIAL_URL = "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng"
ALLOWED_HOSTS = frozenset({"eur-lex.europa.eu"})

BLANK_PATTERN = re.compile(r"_{4,}")
URL_PATTERN = re.compile(r"https?://[^\s)>|\]]+")

MECHANISM_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"\b(?:submit|submits|submitted|submitting|submission|submissions)\b",
        r"\bupload(?:s|ed|ing)?\b",
        r"\bautomatic(?:ally)?\b",
        r"\bwebhook\b",
        r"\bendpoint\b",
        r"\bapi[\s_-]?endpoint\b",
        r"\bcurl\b|\bwget\b",
        r"\bfetch\s*\(",
        r"\brequests\s*\.\s*(?:post|put|send)\b",
        r"\bhttp[s]?\s*\.\s*(?:post|put)\b",
        r"\bxmlhttprequest\b",
        r"\bform\s+action\b",
        r"<\s*form\b",
        r"\bmailto:\b",
        r"\baction\s*=\s*[\"']https?://",
    )
)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_templates_exist() -> None:
    assert TEMPLATES, f"No Markdown templates found in {TEMPLATES_DIR}"


@pytest.mark.parametrize("path", TEMPLATES, ids=lambda path: path.name)
def test_disclaimer_is_the_first_line(path: Path) -> None:
    assert _read(path).splitlines()[0] == DISCLAIMER


@pytest.mark.parametrize("path", TEMPLATES, ids=lambda path: path.name)
def test_template_has_fill_in_blanks(path: Path) -> None:
    assert BLANK_PATTERN.search(_read(path)), f"{path.name} has no fill-in blank"


@pytest.mark.parametrize("path", TEMPLATES, ids=lambda path: path.name)
def test_template_has_no_banned_phrases(path: Path) -> None:
    text = _read(path)
    assert check_language(text) == [], path.name
    for phrase in BANNED_PHRASES:
        assert phrase not in text.lower(), (path.name, phrase)


@pytest.mark.parametrize("path", TEMPLATES, ids=lambda path: path.name)
def test_template_has_no_submission_mechanism(path: Path) -> None:
    text = _read(path)
    for pattern in MECHANISM_PATTERNS:
        assert not pattern.search(text), (path.name, pattern.pattern)
    assert "```" not in text, f"{path.name} contains an executable code block"


@pytest.mark.parametrize("path", TEMPLATES, ids=lambda path: path.name)
def test_template_links_only_to_official_sources(path: Path) -> None:
    for url in URL_PATTERN.findall(_read(path)):
        host = urlparse(url.rstrip(".,;:!?")).hostname
        assert host in ALLOWED_HOSTS, (path.name, url)


def test_incident_report_cites_official_text_and_reminds_to_verify() -> None:
    path = TEMPLATES_DIR / "incident-report.md"
    assert path in TEMPLATES
    text = _read(path)
    assert OFFICIAL_URL in text
    assert "verify current requirements in the official text" in text.lower()


def test_evidence_log_links_files_to_checklist_item_ids() -> None:
    path = TEMPLATES_DIR / "evidence-log.md"
    assert path in TEMPLATES
    text = _read(path)
    assert "vuln-handling-01" in text
    assert "Checklist item ID" in text
