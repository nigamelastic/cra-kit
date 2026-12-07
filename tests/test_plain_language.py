"""Checks for the T-07 English plain-language pass.

Only the newly written glossary and example prose has a sentence ceiling. We
do not force the existing obligation text under a hard 25-word limit, because
shortening some sentences could change legal meaning.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlparse

import pytest

from cra_kit.constants import BANNED_PHRASES, DISCLAIMER, check_language

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / "translations" / "en.md"
EXAMPLE = ROOT / "examples" / "small-manufacturer.md"
LEDGER = ROOT / "content" / "sources.md"

REQUIRED_TERMS: tuple[str, ...] = (
    "CRA",
    "Digital elements",
    "Manufacturer",
    "Distributor",
    "Importer",
    "Conformity assessment",
    "Vulnerability",
    "Substantial modification",
    "Placing on the market",
)
FICTIONAL_ENTITY = "Fenlight Devices"
OUTCOMES: tuple[str, ...] = (
    "likely in scope",
    "likely out of scope",
    "needs more information",
)
OFFICIAL_HOSTS = frozenset({"eur-lex.europa.eu"})
WORD_CEILING = 40

URL_PATTERN = re.compile(r"https?://[^\s)>|\]]+")
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _sentences(text: str) -> list[str]:
    """Split prose into sentences without breaking inside URLs."""
    without_urls = URL_PATTERN.sub(" ", text)
    found: list[str] = []
    for line in without_urls.splitlines():
        stripped = line.strip()
        if not stripped or set(stripped) <= set("|-: "):
            continue
        cleaned = stripped.lstrip("#").lstrip("-").strip()
        for part in SENTENCE_SPLIT.split(cleaned):
            words = part.strip().strip("|").split()
            if words:
                found.append(" ".join(words))
    return found


def test_glossary_exists_and_starts_with_disclaimer() -> None:
    assert GLOSSARY.is_file()
    assert _read(GLOSSARY).splitlines()[0] == DISCLAIMER


@pytest.mark.parametrize("term", REQUIRED_TERMS)
def test_glossary_defines_each_required_term(term: str) -> None:
    pattern = re.compile(rf"\|\s*{re.escape(term)}\s*\|")
    assert pattern.search(_read(GLOSSARY)), f"Missing glossary term: {term}"


def test_glossary_links_to_official_sources() -> None:
    text = _read(GLOSSARY)
    ledger = _read(LEDGER)
    urls = [url.rstrip(".,;:!?") for url in URL_PATTERN.findall(text)]
    assert urls
    for url in urls:
        assert (urlparse(url).hostname or "") in OFFICIAL_HOSTS, url
        assert url in ledger, url


def test_example_exists_and_starts_with_disclaimer() -> None:
    assert EXAMPLE.is_file()
    assert _read(EXAMPLE).splitlines()[0] == DISCLAIMER


def test_example_uses_a_fictional_entity_and_invented_answers() -> None:
    lowered = _read(EXAMPLE).lower()
    assert FICTIONAL_ENTITY.lower() in lowered
    assert "fictional" in lowered
    assert "invented" in lowered
    assert "not a real company" in lowered


def test_example_has_no_banned_phrases() -> None:
    text = _read(EXAMPLE)
    assert check_language(text) == []
    lowered = text.lower()
    for phrase in BANNED_PHRASES:
        assert phrase not in lowered, phrase


def test_example_shows_all_three_outcomes_and_no_verdict() -> None:
    lowered = _read(EXAMPLE).lower()
    for outcome in OUTCOMES:
        assert outcome in lowered, outcome
    assert "scope guidance, not a verdict" in lowered
    assert "not a legal decision" in lowered


def test_example_links_only_to_official_ledger_urls() -> None:
    text = _read(EXAMPLE)
    ledger = _read(LEDGER)
    urls = [url.rstrip(".,;:!?") for url in URL_PATTERN.findall(text)]
    assert urls
    for url in urls:
        assert (urlparse(url).hostname or "") in OFFICIAL_HOSTS, url
        assert url in ledger, url


@pytest.mark.parametrize("path", (GLOSSARY, EXAMPLE), ids=lambda p: p.name)
def test_new_prose_stays_under_the_generous_word_ceiling(path: Path) -> None:
    for sentence in _sentences(_read(path)):
        count = len(sentence.split())
        assert count <= WORD_CEILING, (path.name, count, sentence)
