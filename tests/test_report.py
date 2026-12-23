"""Tests for the static HTML report."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from cra_kit.constants import DISCLAIMER
from cra_kit.report import Report, ReportError, ReportItem, read_report, render_report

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


def test_render_report_escapes_text_and_links_only_official_https(
    tmp_path: Path,
) -> None:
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
    assert "Content-Security-Policy" in page
    assert "default-src 'none'" in page
    assert 'name="referrer" content="no-referrer"' in page


def test_render_report_sanitizes_direct_item_status_and_links() -> None:
    report = Report(
        generated_at="2026-01-01T00:00:00Z",
        scope="likely_in_scope",
        role="manufacturer",
        items=[
            ReportItem(
                identifier="a-01",
                title="Unsafe item",
                plain="Plain.",
                action="Act.",
                source_url="https://example.invalid/not-official",
                status='done" onmouseover="alert(1)',
                evidence_path=None,
            )
        ],
    )
    page = render_report(report)
    assert '<a href="https://example.invalid' not in page
    assert "https://example.invalid/not-official" in page
    assert 'class="pill unknown"' in page
    assert "onmouseover" not in page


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


def test_source_urls_skips_empty_urls() -> None:
    report = Report(
        generated_at="",
        scope="likely_in_scope",
        role="manufacturer",
        items=[
            ReportItem(
                identifier="a-01",
                title="No source",
                plain="Plain.",
                action="Act.",
                source_url="",
                status="todo",
                evidence_path=None,
            ),
            ReportItem(
                identifier="a-02",
                title="With source",
                plain="Plain.",
                action="Act.",
                source_url="https://europa.eu/",
                status="todo",
                evidence_path=None,
            ),
        ],
    )
    assert report.source_urls() == ["https://europa.eu/"]


def test_read_report_rejects_an_unreadable_status_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_folder(tmp_path)
    original = Path.read_text

    def failing(path: Path, *args: object, **kwargs: object) -> str:
        if path.name == "status.json":
            raise PermissionError("denied")
        return original(path, *args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(Path, "read_text", failing)
    with pytest.raises(ReportError, match="could not read"):
        read_report(tmp_path)


def test_parse_keeps_the_first_action_and_source(tmp_path: Path) -> None:
    checklist = f"""{DISCLAIMER}

## 1. One item

Plain text.

- [ ] First action.
- [ ] Second action.

Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng
Source: https://data.europa.eu/
"""
    (tmp_path / "checklist.md").write_text(checklist, encoding="utf-8")
    (tmp_path / "status.json").write_text(
        json.dumps({"items": [{"id": "a-01", "status": "todo"}]}), encoding="utf-8"
    )
    report = read_report(tmp_path)
    assert report.items[0].action == "First action."
    assert (
        report.items[0].source_url
        == "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng"
    )


@pytest.mark.parametrize(
    "document",
    ["[]", '{"items": "not a list"}', '{"items": [1]}'],
)
def test_read_report_rejects_bad_status_shapes(tmp_path: Path, document: str) -> None:
    _write_folder(tmp_path)
    (tmp_path / "status.json").write_text(document, encoding="utf-8")
    with pytest.raises(ReportError):
        read_report(tmp_path)


def test_read_report_rejects_an_empty_checklist(tmp_path: Path) -> None:
    _write_folder(tmp_path)
    (tmp_path / "checklist.md").write_text("No sections here.\n", encoding="utf-8")
    with pytest.raises(ReportError, match="No checklist items"):
        read_report(tmp_path)
