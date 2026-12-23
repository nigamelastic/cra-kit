"""Static, self-contained HTML report for a generated cra-kit folder.

The report reads only local files. It never fetches a source URL and never
turns scope guidance into a compliance verdict.
"""

from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass
from pathlib import Path

from cra_kit.constants import DISCLAIMER, check_language, is_official_url

_STATUSES: tuple[str, ...] = (
    "todo",
    "in_progress",
    "done",
    "not_applicable",
    "needs_review",
)
_UNKNOWN = "unknown"

_HEADING = re.compile(r"^## \d+\. (?P<title>.+)$")
_ACTION_PREFIX = "- [ ] "
_SOURCE_PREFIX = "Source: "


class ReportError(ValueError):
    """A generated folder cannot be turned into a report."""


@dataclass(frozen=True)
class ReportItem:
    """One checklist item joined with its status entry."""

    identifier: str
    title: str
    plain: str
    action: str
    source_url: str
    status: str
    evidence_path: str | None


@dataclass(frozen=True)
class Report:
    """Everything the HTML page shows, read from a generated folder."""

    generated_at: str
    scope: str
    role: str
    items: list[ReportItem]

    def counts(self) -> dict[str, int]:
        """Count items per known status; unknown statuses are not counted."""
        counts = {name: 0 for name in _STATUSES}
        for item in self.items:
            if item.status in counts:
                counts[item.status] += 1
        return counts

    def source_urls(self) -> list[str]:
        """Return each distinct source URL in item order."""
        seen: dict[str, None] = {}
        for item in self.items:
            if item.source_url:
                seen.setdefault(item.source_url, None)
        return list(seen)


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        raise ReportError(f"We could not read {path.name}: {path}") from error


def _parse_checklist(text: str) -> list[dict[str, str]]:
    """Split the generated checklist into title, plain text, action and source."""
    sections: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    plain_lines: list[str] = []

    def finish() -> None:
        if current is None:
            return
        current["plain"] = " ".join(plain_lines).strip()
        sections.append(current)

    for line in text.splitlines():
        heading = _HEADING.match(line)
        if heading:
            finish()
            current = {
                "title": heading.group("title").strip(),
                "plain": "",
                "action": "",
                "source_url": "",
            }
            plain_lines = []
            continue
        if current is None:
            continue
        if line.startswith(_ACTION_PREFIX):
            if not current["action"]:
                current["action"] = line[len(_ACTION_PREFIX) :].strip()
            continue
        if line.startswith(_SOURCE_PREFIX):
            if not current["source_url"]:
                current["source_url"] = line[len(_SOURCE_PREFIX) :].strip()
            continue
        if line.strip() and not current["action"] and not current["source_url"]:
            plain_lines.append(line.strip())
    finish()
    return sections


def read_report(directory: Path) -> Report:
    """Read status.json and checklist.md, refusing unsafe or mismatched input."""
    status_path = directory / "status.json"
    checklist_path = directory / "checklist.md"
    if not status_path.is_file():
        raise ReportError(f"The status file is missing: {status_path}")
    if not checklist_path.is_file():
        raise ReportError(f"The checklist is missing: {checklist_path}")

    try:
        data: object = json.loads(_read_text(status_path))
    except json.JSONDecodeError as error:
        raise ReportError(
            f"The status file is not valid JSON: {status_path}"
        ) from error
    if not isinstance(data, dict):
        raise ReportError(f"The status file must hold a record: {status_path}")
    raw_items = data.get("items")
    if not isinstance(raw_items, list):
        raise ReportError(f"The status file has no items list: {status_path}")

    entries: list[dict[str, object]] = []
    for entry in raw_items:
        if not isinstance(entry, dict):
            raise ReportError(f"The status file has a badly shaped item: {status_path}")
        entries.append(entry)

    parsed = _parse_checklist(_read_text(checklist_path))
    if not parsed:
        raise ReportError(f"No checklist items were found: {checklist_path}")
    if len(parsed) != len(entries):
        raise ReportError(
            "The checklist and status file have different item counts. "
            "Regenerate the folder before making a report."
        )

    items: list[ReportItem] = []
    for section, entry in zip(parsed, entries, strict=True):
        identifier = entry.get("id")
        status = entry.get("status")
        evidence = entry.get("evidence_path")
        items.append(
            ReportItem(
                identifier=identifier if isinstance(identifier, str) else "",
                title=section["title"],
                plain=section["plain"],
                action=section["action"],
                source_url=section["source_url"],
                status=(
                    status
                    if isinstance(status, str) and status in _STATUSES
                    else _UNKNOWN
                ),
                evidence_path=(
                    evidence if isinstance(evidence, str) and evidence else None
                ),
            )
        )

    generated_at = data.get("generated_at")
    scope = data.get("scope_result")
    role = data.get("role")
    report = Report(
        generated_at=generated_at if isinstance(generated_at, str) else "",
        scope=scope if isinstance(scope, str) else "unknown",
        role=role if isinstance(role, str) else "unknown",
        items=items,
    )

    visible = [report.generated_at, report.scope, report.role]
    for item in report.items:
        visible.extend(
            [
                item.identifier,
                item.title,
                item.plain,
                item.action,
                item.source_url,
                item.status,
                item.evidence_path or "",
            ]
        )
    found = check_language("\n".join(visible))
    if found:
        phrases = ", ".join(found)
        raise ReportError(
            f"The generated folder contains verdict language: {phrases}. "
            "Run cra-kit check on it and fix the documents first."
        )
    return report


def _escape(value: str) -> str:
    """Escape text for HTML, including quotes."""
    return html.escape(value, quote=True)


def _source_link(url: str) -> str:
    """Render a source as a link only when it is an official EU HTTPS URL."""
    if not is_official_url(url):
        return _escape(url)
    escaped = _escape(url)
    return f'<a href="{escaped}" rel="noopener noreferrer">{escaped}</a>'


_CSP = (
    "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
)

_STYLE = """
:root {
  color-scheme: light dark;
  --bg: #f6f7f9;
  --surface: #ffffff;
  --text: #1b2430;
  --muted: #5b6675;
  --border: #dfe3e8;
  --accent: #1f6feb;
  --pill-ink: #fff;
  --todo: #5b6675;
  --in_progress: #9a6700;
  --done: #1a7f37;
  --not_applicable: #57606a;
  --needs_review: #bc4c00;
  --unknown: #82071e;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0d1117;
    --surface: #161b22;
    --text: #e6edf3;
    --muted: #9da7b3;
    --border: #30363d;
    --accent: #58a6ff;
    --pill-ink: #0d1117;
    --todo: #9da7b3;
    --in_progress: #d29922;
    --done: #3fb950;
    --not_applicable: #8b949e;
    --needs_review: #db6d28;
    --unknown: #f85149;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font: 16px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif;
}
main { max-width: 56rem; margin: 0 auto; padding: 2.5rem 1.25rem 4rem; }
h1 { font-size: 1.9rem; margin: 0 0 .25rem; }
h2 { font-size: 1.1rem; margin: 0; }
.subtitle { color: var(--muted); margin: 0 0 1.5rem; }
.facts { display: flex; flex-wrap: wrap; gap: .5rem 1.25rem; margin: 0 0 1.5rem; }
.facts div { color: var(--muted); font-size: .92rem; }
.facts strong { color: var(--text); font-weight: 600; }
.notice {
  border: 1px solid var(--border);
  border-left: 4px solid var(--accent);
  background: var(--surface);
  border-radius: .5rem;
  padding: .9rem 1rem;
  margin: 0 0 1.75rem;
  font-size: .95rem;
}
.summary {
  display: flex;
  flex-wrap: wrap;
  gap: .5rem;
  margin: 0 0 1.75rem;
  padding: 0;
  list-style: none;
}
.summary li {
  display: flex;
  align-items: center;
  gap: .4rem;
  color: var(--muted);
  font-size: .9rem;
}
.pill {
  display: inline-block;
  border-radius: 999px;
  padding: .1rem .6rem;
  font-size: .78rem;
  font-weight: 600;
  color: var(--pill-ink);
  background: var(--todo);
}
.pill.in_progress { background: var(--in_progress); }
.pill.done { background: var(--done); }
.pill.not_applicable { background: var(--not_applicable); }
.pill.needs_review { background: var(--needs_review); }
.pill.unknown { background: var(--unknown); }
.item {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: .6rem;
  padding: 1.1rem 1.2rem;
  margin: 0 0 1rem;
}
.item header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}
.item .id {
  color: var(--muted);
  font: .82rem/1.3 ui-monospace, SFMono-Regular, Menlo, monospace;
  margin: .2rem 0 .7rem;
}
.item p { margin: .55rem 0; }
.item .action { border-left: 3px solid var(--border); padding-left: .75rem; }
.item .meta { color: var(--muted); font-size: .9rem; overflow-wrap: anywhere; }
.item .meta code { font-size: .85rem; }
a { color: var(--accent); }
.sources { margin-top: 2rem; }
.sources ul { padding-left: 1.1rem; overflow-wrap: anywhere; }
footer {
  margin-top: 3rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border);
  color: var(--muted);
  font-size: .85rem;
}
"""


def _render_item(item: ReportItem) -> str:
    evidence = ""
    if item.evidence_path:
        evidence = (
            f'<p class="meta">Evidence: <code>{_escape(item.evidence_path)}</code></p>'
        )
    status = item.status if item.status in _STATUSES else _UNKNOWN
    return f"""      <article class="item">
        <header>
          <h2>{_escape(item.title)}</h2>
          <span class="pill {status}">{_escape(status)}</span>
        </header>
        <p class="id">{_escape(item.identifier)}</p>
        <p>{_escape(item.plain)}</p>
        <p class="action"><strong>Action:</strong> {_escape(item.action)}</p>
        <p class="meta">Source: {_source_link(item.source_url)}</p>
        {evidence}
      </article>"""


def render_report(report: Report) -> str:
    """Render the report as one self-contained HTML document."""
    counts = report.counts()
    summary = "\n".join(
        f'        <li><span class="pill {name}">{_escape(name)}</span>'
        f" {counts[name]}</li>"
        for name in _STATUSES
    )
    items = "\n".join(_render_item(item) for item in report.items)
    sources = "\n".join(
        f"          <li>{_source_link(url)}</li>" for url in report.source_urls()
    )
    generated = _escape(report.generated_at) if report.generated_at else "unknown"
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta
      http-equiv="Content-Security-Policy"
      content="{_CSP}"
    />
    <meta name="referrer" content="no-referrer" />
    <title>cra-kit scope report</title>
    <style>{_STYLE}</style>
  </head>
  <body>
    <main>
      <h1>cra-kit scope report</h1>
      <p class="subtitle">Plain-language CRA guidance, generated locally.</p>

      <div class="facts">
        <div>Scope guidance: <strong>{_escape(report.scope)}</strong></div>
        <div>Role: <strong>{_escape(report.role)}</strong></div>
        <div>Generated: <strong>{generated}</strong></div>
      </div>

      <p class="notice">{_escape(DISCLAIMER)}</p>

      <ul class="summary">
{summary}
      </ul>

{items}

      <section class="sources">
        <h2>Official sources</h2>
        <ul>
{sources}
        </ul>
      </section>

      <footer>
        <p>This page was generated on your machine. Nothing was uploaded.</p>
        <p>Provided as-is, without warranty. Use at your own risk.</p>
        <p>Verify current status in the official text.</p>
      </footer>
    </main>
  </body>
</html>
"""
