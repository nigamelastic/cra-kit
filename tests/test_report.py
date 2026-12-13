"""Tests for the static HTML report."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from cra_kit.constants import DISCLAIMER
from cra_kit.report import ReportError, read_report, render_report

_CHECKLIST = f"""{DISCLAIMER}

# Checklist

Scope result: likely_in_scope
Role used for filtering: manufacturer

## 1. First item

Plain one.

- [ ] Do one.

Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng
Source note: official text

## 2. Second <item>

Plain <two>.

- [ ] Do <two>.

Source: http://example.invalid/not-https
"""

_STATUS = {
    "generated_at": "2026-01-01T00:00:00Z",
    "scope_result": "likely_in_scope",
    "role": "manufacturer",
    "items": [
        {"id": "a-01", "status": "done", "evidence_path": None},
        {"id": "b-02", "status": "mystery", "evidence_path": "evidence/b.txt"},
    ],
}


def _write_folder(root: Path) -> Path:
    (root / "checklist.md").write_text(_CHECKLIST, encoding="utf-8")
    (root / "status.json").write_text(json.dumps(_STATUS), encoding="utf-8")
    return root


def test_read_report_joins_checklist_and_status(tmp_path: Path) -> None:
    report = read_report(_write_folder(tmp_path))
    assert report.scope == "likely_in_scope"
    assert report.role == "manufacturer"
    assert [item.identifier for item in report.items] == ["a-01", "b-02"]
    assert report.items[0].status == "done"
    assert report.items[1].status == "unknown"
    assert report.items[1].evidence_path == "evidence/b.txt"
    assert report.counts()["done"] == 1
    assert report.source_urls() == [
        "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "http://example.invalid/not-https",
    ]


def test_render_report_escapes_text_and_links_only_https(tmp_path: Path) -> None:
    page = render_report(read_report(_write_folder(tmp_path)))
    assert DISCLAIMER in page
    assert "Second &lt;item&gt;" in page
    assert "&lt;two&gt;" in page
    assert "<item>" not in page
    assert '<a href="https://eur-lex.europa.eu' in page
    assert '<a href="http://example.invalid' not in page
    assert "http://example.invalid/not-https" in page
    assert "Plain one." in page
    assert "Use at your own risk." in page


@pytest.mark.parametrize("missing", ["checklist.md", "status.json"])
def test_read_report_requires_generated_files(tmp_path: Path, missing: str) -> None:
    _write_folder(tmp_path)
    (tmp_path / missing).unlink()
    with pytest.raises(ReportError, match="missing"):
        read_report(tmp_path)


def test_read_report_rejects_mismatched_counts(tmp_path: Path) -> None:
    _write_folder(tmp_path)
    data = dict(_STATUS)
    data["items"] = _STATUS["items"][:1]
    (tmp_path / "status.json").write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ReportError, match="different item counts"):
        read_report(tmp_path)


def test_read_report_rejects_verdict_language(tmp_path: Path) -> None:
    _write_folder(tmp_path)
    text = (tmp_path / "checklist.md").read_text(encoding="utf-8")
    (tmp_path / "checklist.md").write_text(
        text.replace("Plain one.", "You are compliant."), encoding="utf-8"
    )
    with pytest.raises(ReportError, match="verdict language"):
        read_report(tmp_path)


def test_read_report_rejects_bad_json(tmp_path: Path) -> None:
    _write_folder(tmp_path)
    (tmp_path / "status.json").write_text("{", encoding="utf-8")
    with pytest.raises(ReportError, match="not valid JSON"):
        read_report(tmp_path)
