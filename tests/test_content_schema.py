"""Validate obligation items against the content schema and source rules.

URLs are checked by parsing only. The global socket guard forbids network access.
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

CONTENT_DIR = Path(__file__).resolve().parents[1] / "content"

# Canonical hosts named in the source ledger. Any other *.europa.eu
# subdomain is official too, so the suffix check below also applies.
OFFICIAL_HOSTS = frozenset({"eur-lex.europa.eu", "data.europa.eu"})


def load_json_schema() -> dict[str, Any]:
    """Load the machine-readable schema from disk."""
    text = (CONTENT_DIR / "items.schema.json").read_text(encoding="utf-8")
    return json.loads(text)


def valid_item() -> dict[str, Any]:
    """Return an item that satisfies every rule in the schema."""
    return {
        "id": "vuln-handling-01",
        "role": "manufacturer",
        "title": "Have a vulnerability handling process",
        "plain": "Write down how you receive, assess and fix security issues.",
        "action": "Create a one-page document describing who does what and when.",
        "source_url": "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "source_note": "Official regulation text - verify current version",
        "applies_when": {
            "role": ["manufacturer"],
            "scope": ["likely_in_scope"],
        },
        "verify_date": False,
        "priority": "high",
    }


def schema_errors(item: dict[str, Any]) -> list[str]:
    """Return schema error messages for *item*."""
    validator = Draft202012Validator(load_json_schema())
    return [error.message for error in validator.iter_errors(item)]


def is_official_source_url(url: str) -> bool:
    """Return True only for HTTPS URLs on official EU hosts.

    Parse the URL; never open a connection. Accept europa.eu itself and
    any subdomain of it, including the canonical EUR-Lex and data hosts.
    """
    parsed = urlparse(url)
    if parsed.scheme != "https":
        return False
    host = (parsed.hostname or "").lower()
    if not host:
        return False
    return host in OFFICIAL_HOSTS or host == "europa.eu" or host.endswith(".europa.eu")


def test_valid_item_passes_schema_and_host_check() -> None:
    item = valid_item()
    assert schema_errors(item) == []
    assert is_official_source_url(item["source_url"])


@pytest.mark.parametrize(
    "field", ["id", "title", "plain", "action", "source_url", "applies_when"]
)
def test_required_fields_are_enforced(field: str) -> None:
    item = valid_item()
    item.pop(field)
    assert any(field in message for message in schema_errors(item))


@pytest.mark.parametrize(
    "bad_url",
    [
        "/eli/reg/2024/2847/oj/eng",
        "eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "http://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "https://example.com/cra",
        "https://eur-lex.europa.eu.example.com/cra",
        "https://not-official.example.org/eli/reg/2024/2847",
    ],
)
def test_relative_and_non_official_urls_are_rejected(bad_url: str) -> None:
    item = valid_item()
    item["source_url"] = bad_url
    assert schema_errors(item), f"schema must reject: {bad_url}"
    assert not is_official_source_url(bad_url)


@pytest.mark.parametrize(
    "bad_url",
    [
        "https://europa.eu/with space",
        "https://europa.eu/<script>",
        "https://europa.eu/one\ntwo",
        "https://europa.eu/\ttab",
    ],
)
def test_schema_rejects_whitespace_and_markup_in_source_urls(bad_url: str) -> None:
    item = valid_item()
    item["source_url"] = bad_url
    assert schema_errors(item), f"schema must reject: {bad_url!r}"


@pytest.mark.parametrize(
    "url",
    [
        "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "https://data.europa.eu/doi/example",
        "https://commission.europa.eu/example",
        "https://europa.eu/example",
    ],
)
def test_official_hosts_pass_url_checks(url: str) -> None:
    assert is_official_source_url(url)
    item = valid_item()
    item["source_url"] = url
    assert schema_errors(item) == []


def test_applies_when_enums_are_enforced() -> None:
    item = valid_item()
    item["applies_when"] = {"role": ["manufacturer"], "scope": ["unknown_scope"]}
    assert schema_errors(item)


def test_unknown_role_is_rejected() -> None:
    item = valid_item()
    item["applies_when"] = {"role": ["unknown_role"], "scope": ["likely_in_scope"]}
    assert schema_errors(item)


def test_yaml_schema_matches_json_schema() -> None:
    yaml_text = (CONTENT_DIR / "schema.yaml").read_text(encoding="utf-8")
    assert yaml.safe_load(yaml_text) == load_json_schema()


def test_sources_md_has_only_official_urls() -> None:
    text = (CONTENT_DIR / "sources.md").read_text(encoding="utf-8")
    urls = re.findall(r"https?://[^\s|)]+", text)
    assert urls, "sources.md must list at least one source URL"
    for url in urls:
        assert is_official_source_url(url), url


def test_sources_md_has_canonical_entries_and_date_note() -> None:
    text = (CONTENT_DIR / "sources.md").read_text(encoding="utf-8")
    assert "cra-eli-2024-2847" in text
    assert "cra-summary" in text
    assert "2026-12-07" in text
    assert "verify" in text.lower()
