"""Local generators for the checklist, status file and source list.

Only fields from approved content items are rendered. This module never
invents obligations and never gives a compliance verdict. Everything runs
locally; no file is uploaded or sent anywhere.
"""

from __future__ import annotations

import contextlib
import json
import os
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import yaml

from cra_kit.constants import DISCLAIMER, check_language, is_official_url
from cra_kit.models import ApplicabilityResult

VERIFY_NOTE = "Verify current status in the official text."

_BAD_SHAPE = "expected a list of items or a mapping with an 'items' list"
_FILE_MODES = ("checklist.md", "status.json", "sources.md")


def _string_field(item: Mapping[str, object], field: str) -> str:
    """Return a content field as text; an absent or wrong-typed field is empty."""
    value = item.get(field)
    return value if isinstance(value, str) else ""


def _contains(value: object, expected: str) -> bool:
    """Check membership without treating a plain string as a collection."""
    if not isinstance(value, (list, tuple, set, frozenset)):
        return False
    return any(isinstance(entry, str) and entry == expected for entry in value)


def _clean(text: str) -> str:
    """Guard every generated document against banned verdict language."""
    found = check_language(text)
    if found:
        raise ValueError(f"Banned language in generated output: {', '.join(found)}")
    return text


def _official_source(url: str) -> str:
    """Refuse to render a non-official source link, even from custom content."""
    if url and not is_official_url(url):
        raise ValueError(f"Non-official source URL in generated output: {url}")
    return url


def load_items(directory: str | Path) -> list[dict[str, object]]:
    """Read every ``*.yaml`` file in *directory* with ``yaml.safe_load``.

    A file may hold a top-level list of items, or a mapping with an ``items``
    list. Anything else is an error: silently skipping a file could hide an
    obligation. Files are read in name order so output stays reproducible.
    """
    loaded: list[dict[str, object]] = []
    for path in sorted(Path(directory).glob("*.yaml"), key=lambda item: item.name):
        data: object = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            entries = cast(list[object], data)
        elif isinstance(data, dict):
            mapping = cast(dict[str, object], data)
            raw_items = mapping.get("items")
            if not isinstance(raw_items, list):
                raise ValueError(f"{path}: {_BAD_SHAPE}")
            entries = cast(list[object], raw_items)
        else:
            raise ValueError(f"{path}: {_BAD_SHAPE}")
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError(f"{path}: each item must be a mapping")
            loaded.append(cast(dict[str, object], entry))
    return loaded


def item_applies(item: Mapping[str, object], result: ApplicabilityResult) -> bool:
    """Return True only when both the role and the scope explicitly match.

    A missing or malformed ``applies_when`` means the item is not shown.
    Unknown roles and unknown scopes never match an obligation.
    """
    applies_when = item.get("applies_when")
    if not isinstance(applies_when, Mapping):
        return False
    return _contains(applies_when.get("role"), result.role.value) and _contains(
        applies_when.get("scope"), result.scope.value
    )


def _matching_items(
    result: ApplicabilityResult, items: Iterable[Mapping[str, object]]
) -> list[Mapping[str, object]]:
    return [item for item in items if item_applies(item, result)]


def generate_checklist(
    result: ApplicabilityResult, items: Iterable[Mapping[str, object]]
) -> str:
    """Render a Markdown checklist containing only the matching items."""
    lines: list[str] = [
        DISCLAIMER,
        "",
        "# Checklist",
        "",
        f"Scope result: {result.scope.value}",
        f"Role used for filtering: {result.role.value}",
        "",
    ]
    for number, item in enumerate(_matching_items(result, items), start=1):
        source_url = _official_source(_string_field(item, "source_url"))
        lines.extend(
            [
                f"## {number}. {_string_field(item, 'title')}",
                "",
                _string_field(item, "plain"),
                "",
                f"- [ ] {_string_field(item, 'action')}",
                "",
                f"Source: {source_url}",
            ]
        )
        note = _string_field(item, "source_note")
        if note:
            lines.append(f"Source note: {note}")
        if item.get("verify_date") is True:
            lines.append(VERIFY_NOTE)
        lines.append("")
    return _clean("\n".join(lines).rstrip() + "\n")


def generate_status(
    result: ApplicabilityResult,
    items: Iterable[Mapping[str, object]],
    generated_at: str | None = None,
) -> dict[str, object]:
    """Build the machine-readable status file described in SPEC section 7."""
    timestamp = (
        generated_at
        if generated_at is not None
        else datetime.now(tz=UTC).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    status_items: list[dict[str, object]] = [
        {
            "id": _string_field(item, "id"),
            "status": "todo",
            "evidence_path": None,
        }
        for item in _matching_items(result, items)
    ]
    return {
        "schema_version": 1,
        "generated_at": timestamp,
        "scope_result": result.scope.value,
        "role": result.role.value,
        "items": status_items,
        "disclaimer_acknowledged": True,
    }


def _render_sources(items: Iterable[Mapping[str, object]]) -> str:
    """List each distinct official URL used by the matching items."""
    lines: list[str] = [DISCLAIMER, "", "# Sources", ""]
    seen: dict[str, None] = {}
    for item in items:
        url = _string_field(item, "source_url")
        if not url or url in seen:
            continue
        _official_source(url)
        seen[url] = None
        lines.append(f"- {url}")
        title = _string_field(item, "title")
        if title:
            lines.append(f"  Title: {title}")
        note = _string_field(item, "source_note")
        if note:
            lines.append(f"  Source note: {note}")
        if item.get("verify_date") is True:
            lines.append(f"  {VERIFY_NOTE}")
    return _clean("\n".join(lines).rstrip() + "\n")


def write_private_bytes(path: Path, data: bytes) -> None:
    """Write bytes with owner-only permissions and refuse symlink targets."""
    if path.is_symlink():
        raise OSError(f"refusing to write through a symlink: {path}")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    flags |= getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags, 0o600)
    with contextlib.suppress(OSError, AttributeError):
        os.fchmod(descriptor, 0o600)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(data)
    with contextlib.suppress(OSError):
        path.chmod(0o600)


def write_private_text(path: Path, text: str) -> None:
    """Write UTF-8 text with owner-only permissions and no symlink following."""
    write_private_bytes(path, text.encode("utf-8"))


def write_bundle(
    result: ApplicabilityResult,
    items: Iterable[Mapping[str, object]],
    out_dir: str | Path,
) -> list[Path]:
    """Create *out_dir* and write the three generated files there."""
    materialized = list(items)
    directory = Path(out_dir)
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)

    checklist_path = directory / _FILE_MODES[0]
    status_path = directory / _FILE_MODES[1]
    sources_path = directory / _FILE_MODES[2]

    write_private_text(checklist_path, generate_checklist(result, materialized))
    status_text = json.dumps(
        generate_status(result, materialized), indent=2, ensure_ascii=False
    )
    write_private_text(status_path, status_text + "\n")
    write_private_text(
        sources_path, _render_sources(_matching_items(result, materialized))
    )
    return [checklist_path, status_path, sources_path]
