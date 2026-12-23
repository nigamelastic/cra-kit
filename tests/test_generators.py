"""Tests for the local checklist, status and source generators."""

from __future__ import annotations

import json
import os
import re
import stat
from pathlib import Path
from typing import Any

import pytest
import yaml

from cra_kit import generators
from cra_kit.constants import DISCLAIMER, check_language
from cra_kit.generators import (
    generate_checklist,
    generate_status,
    item_applies,
    load_items,
    write_bundle,
)
from cra_kit.models import ApplicabilityResult, Role, Scope

OFFICIAL_URL = "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng"
VERIFY_NOTE = "Verify current status in the official text."


def _item(
    item_id: str,
    title: str,
    *,
    roles: tuple[str, ...] | None = ("manufacturer",),
    scopes: tuple[str, ...] | None = ("likely_in_scope",),
    plain: str = "Plain explanation for this item.",
    action: str = "Take the concrete step.",
    verify_date: bool = False,
) -> dict[str, object]:
    item: dict[str, object] = {
        "id": item_id,
        "title": title,
        "plain": plain,
        "action": action,
        "source_url": OFFICIAL_URL,
        "source_note": "Official regulation text",
    }
    if roles is not None and scopes is not None:
        item["applies_when"] = {"role": roles, "scope": scopes}
    if verify_date:
        item["verify_date"] = True
    return item


def _result(
    *, scope: Scope = Scope.LIKELY_IN_SCOPE, role: Role = Role.MANUFACTURER
) -> ApplicabilityResult:
    return ApplicabilityResult(
        scope=scope,
        role=role,
        reasons=["A plain-language reason."],
        sources=["cra-eli-2024-2847"],
    )


def _write_yaml(path: Path, payload: object) -> Path:
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    return path


@pytest.fixture
def sample_items() -> list[dict[str, object]]:
    """One matching item plus three that must never be rendered."""
    return [
        _item(
            "vuln-handling-01",
            "Have a vulnerability process",
            plain="Write down how you receive and fix security reports.",
            action="Create a one-page document describing who does what.",
            verify_date=True,
        ),
        _item("distributor-01", "Distributor duty", roles=("distributor",)),
        _item("out-of-scope-01", "Outside-scope duty", scopes=("likely_out_of_scope",)),
        _item("no-rule-01", "Item without a rule", roles=None, scopes=None),
    ]


# --- load_items -----------------------------------------------------------


def test_load_items_accepts_top_level_list(tmp_path: Path) -> None:
    _write_yaml(
        tmp_path / "items.yaml",
        [_item("first-one", "First item"), _item("second-one", "Second item")],
    )
    loaded = load_items(tmp_path)
    assert [item["id"] for item in loaded] == ["first-one", "second-one"]


def test_load_items_accepts_items_mapping(tmp_path: Path) -> None:
    _write_yaml(
        tmp_path / "items.yaml",
        {"items": [_item("wrapped-one", "Wrapped item")]},
    )
    loaded = load_items(tmp_path)
    assert [item["id"] for item in loaded] == ["wrapped-one"]


def test_load_items_reads_all_yaml_files_in_name_order(tmp_path: Path) -> None:
    _write_yaml(tmp_path / "b.yaml", [_item("b-one", "B item")])
    _write_yaml(tmp_path / "a.yaml", {"items": [_item("a-one", "A item")]})
    _write_yaml(tmp_path / "ignored.yml", [_item("ignored-one", "Ignored item")])
    assert [item["id"] for item in load_items(tmp_path)] == ["a-one", "b-one"]


def test_load_items_uses_safe_load_not_an_unsafe_loader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_yaml(tmp_path / "items.yaml", [_item("safe-one", "Safe item")])
    original_load = yaml.load

    def guarded_load(*args: object, **kwargs: object) -> object:
        loader = kwargs.get("Loader", args[1] if len(args) > 1 else None)
        if loader is not yaml.SafeLoader:
            raise AssertionError("unsafe YAML loader used")
        return original_load(*args, **kwargs)

    monkeypatch.setattr(generators.yaml, "load", guarded_load)
    assert [item["id"] for item in load_items(tmp_path)] == ["safe-one"]


@pytest.mark.parametrize(
    "payload",
    [
        "just a string",
        {"no_items_here": []},
        {"items": "not a list"},
        ["not a mapping"],
        [{"id": "valid-one"}, "not a mapping"],
    ],
)
def test_load_items_rejects_malformed_files(tmp_path: Path, payload: object) -> None:
    _write_yaml(tmp_path / "bad.yaml", payload)
    with pytest.raises(ValueError, match="bad.yaml"):
        load_items(tmp_path)


# --- item_applies ---------------------------------------------------------


def test_item_applies_for_matching_role_and_scope() -> None:
    item = _item(
        "one",
        "One",
        roles=("distributor", "manufacturer"),
        scopes=("other", "likely_in_scope"),
    )
    assert item_applies(item, _result())


@pytest.mark.parametrize(
    ("roles", "scopes", "result"),
    [
        (("distributor",), ("likely_in_scope",), _result()),
        (("manufacturer",), ("likely_out_of_scope",), _result()),
        (None, None, _result()),
        ((), ("likely_in_scope",), _result()),
        (("manufacturer",), (), _result()),
        ("manufacturer", "likely_in_scope", _result()),
        ((42,), ("likely_in_scope",), _result()),
        (("manufacturer",), (42,), _result()),
        (("manufacturer",), ("likely_in_scope",), _result(role=Role.UNKNOWN)),
        (
            ("manufacturer",),
            ("likely_in_scope",),
            _result(scope=Scope.NEEDS_MORE_INFORMATION),
        ),
    ],
)
def test_item_applies_defaults_to_false(
    roles: tuple[str, ...] | None,
    scopes: tuple[str, ...] | None,
    result: ApplicabilityResult,
) -> None:
    item = _item("one", "One", roles=roles, scopes=scopes)
    assert not item_applies(item, result)


def test_item_applies_ignores_malformed_applies_when() -> None:
    for value in ("manufacturer", 42, None, ["manufacturer"]):
        assert not item_applies({"applies_when": value}, _result())
    assert not item_applies({}, _result())
    assert not item_applies({"applies_when": {"role": ["manufacturer"]}}, _result())
    assert not item_applies({"applies_when": {"scope": ["likely_in_scope"]}}, _result())


# --- generate_checklist ---------------------------------------------------


def test_checklist_renders_only_matching_items(
    sample_items: list[dict[str, object]],
) -> None:
    text = generate_checklist(_result(), sample_items)
    assert text.splitlines()[0] == DISCLAIMER
    assert "Have a vulnerability process" in text
    assert "Write down how you receive and fix security reports." in text
    assert "- [ ] Create a one-page document describing who does what." in text
    assert OFFICIAL_URL in text
    assert "Source note: Official regulation text" in text
    for absent in ("Distributor duty", "Outside-scope duty", "Item without a rule"):
        assert absent not in text
    assert check_language(text) == []


def test_checklist_notes_only_items_with_verified_dates(
    sample_items: list[dict[str, object]],
) -> None:
    text = generate_checklist(_result(), sample_items)
    assert text.count(VERIFY_NOTE) == 1


def test_checklist_has_no_verify_note_without_dates() -> None:
    text = generate_checklist(_result(), [_item("plain-one", "Plain item")])
    assert VERIFY_NOTE not in text


def test_checklist_handles_no_matching_items() -> None:
    text = generate_checklist(
        _result(scope=Scope.NEEDS_MORE_INFORMATION, role=Role.UNKNOWN),
        [_item("manufacturer-one", "Manufacturer item")],
    )
    assert text.splitlines()[0] == DISCLAIMER
    assert "- [ ]" not in text
    assert check_language(text) == []


def test_checklist_omits_absent_optional_source_note() -> None:
    item = _item("no-note", "No note item")
    del item["source_note"]
    text = generate_checklist(_result(), [item])
    assert "Source note:" not in text
    assert f"Source: {OFFICIAL_URL}" in text


def test_checklist_refuses_banned_language_from_content() -> None:
    item = _item("bad-language", "Bad item", plain="You are compliant.")
    with pytest.raises(ValueError, match="Banned language"):
        generate_checklist(_result(), [item])


def test_checklist_refuses_non_official_source_links() -> None:
    item = _item("bad-source", "Bad source")
    item["source_url"] = "https://example.com/not-official"
    with pytest.raises(ValueError, match="Non-official source"):
        generate_checklist(_result(), [item])


# --- generate_status ------------------------------------------------------


def test_status_matches_spec_shape(sample_items: list[dict[str, object]]) -> None:
    status = generate_status(
        _result(), sample_items, generated_at="2026-12-06T00:00:00Z"
    )
    assert status == {
        "schema_version": 1,
        "generated_at": "2026-12-06T00:00:00Z",
        "scope_result": "likely_in_scope",
        "role": "manufacturer",
        "items": [{"id": "vuln-handling-01", "status": "todo", "evidence_path": None}],
        "disclaimer_acknowledged": True,
    }


def test_status_defaults_to_utc_timestamp() -> None:
    status = generate_status(_result(), [])
    generated_at = status["generated_at"]
    assert isinstance(generated_at, str)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", generated_at)


def test_status_uses_scope_and_role_from_result() -> None:
    result = _result(scope=Scope.NEEDS_MORE_INFORMATION, role=Role.NON_COMMERCIAL)
    status = generate_status(result, [], generated_at="2026-12-06T00:00:00Z")
    assert status["scope_result"] == "needs_more_information"
    assert status["role"] == "non_commercial"
    assert status["items"] == []


def test_status_filters_out_non_matching_items(
    sample_items: list[dict[str, object]],
) -> None:
    status = generate_status(_result(), iter(sample_items))
    items = status["items"]
    assert isinstance(items, list)
    assert [item["id"] for item in items] == ["vuln-handling-01"]


# --- write_bundle ---------------------------------------------------------


def test_write_bundle_creates_the_three_files(
    tmp_path: Path, sample_items: list[dict[str, object]]
) -> None:
    out_dir = tmp_path / "compliance"
    paths = write_bundle(_result(), iter(sample_items), out_dir)
    assert [path.name for path in paths] == [
        "checklist.md",
        "status.json",
        "sources.md",
    ]
    assert all(path.is_file() for path in paths)

    checklist = paths[0].read_text(encoding="utf-8")
    status_text = paths[1].read_text(encoding="utf-8")
    sources = paths[2].read_text(encoding="utf-8")

    assert checklist.splitlines()[0] == DISCLAIMER
    assert sources.splitlines()[0] == DISCLAIMER
    assert OFFICIAL_URL in sources
    json_data: Any = json.loads(status_text)
    assert json_data["schema_version"] == 1
    assert json_data["disclaimer_acknowledged"] is True
    assert [item["id"] for item in json_data["items"]] == ["vuln-handling-01"]

    for text in (checklist, status_text, sources):
        assert check_language(text) == []
    assert not (out_dir / "vulnerability-process.md").exists()
    assert not (out_dir / "incident-report.md").exists()
    assert not (out_dir / "evidence-log.md").exists()


def test_write_bundle_sources_are_deduplicated_and_verified(
    tmp_path: Path,
) -> None:
    no_url = _item("no-url", "Item without a URL")
    no_url["source_url"] = ""
    items = [
        _item("dated-one", "First title", verify_date=True),
        _item("second-one", "Second title"),
        no_url,
    ]
    paths = write_bundle(_result(), items, tmp_path / "sources")
    sources = paths[2].read_text(encoding="utf-8")
    assert sources.count(OFFICIAL_URL) == 1
    assert "Title: First title" in sources
    assert VERIFY_NOTE in sources
    assert "Item without a URL" not in sources
    assert check_language(sources) == []


def test_write_bundle_renders_minimal_source_entry(tmp_path: Path) -> None:
    item = _item("bare-one", "")
    del item["title"]
    del item["source_note"]
    paths = write_bundle(_result(), [item], tmp_path / "minimal")
    sources = paths[2].read_text(encoding="utf-8")
    assert sources.splitlines()[0] == DISCLAIMER
    assert f"- {OFFICIAL_URL}" in sources
    assert "Title:" not in sources
    assert "Source note:" not in sources


def test_write_bundle_uses_private_file_permissions(
    tmp_path: Path, sample_items: list[dict[str, object]]
) -> None:
    paths = write_bundle(_result(), sample_items, tmp_path / "private")
    if os.name == "posix":
        for path in paths:
            assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_write_bundle_survives_unsupported_chmod(
    tmp_path: Path,
    sample_items: list[dict[str, object]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def blocked_chmod(_path: Path, _mode: int) -> None:
        raise OSError("chmod unsupported")

    monkeypatch.setattr(Path, "chmod", blocked_chmod)
    paths = write_bundle(_result(), sample_items, tmp_path / "no-chmod")
    assert all(path.is_file() for path in paths)


def test_write_bundle_refuses_symlink_targets(
    tmp_path: Path, sample_items: list[dict[str, object]]
) -> None:
    out_dir = tmp_path / "symlink-out"
    out_dir.mkdir()
    victim = tmp_path / "victim.txt"
    victim.write_text("keep", encoding="utf-8")
    link = out_dir / "checklist.md"
    try:
        link.symlink_to(victim)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks are not supported on this platform")
    with pytest.raises(OSError, match="symlink"):
        write_bundle(_result(), sample_items, out_dir)
    assert victim.read_text(encoding="utf-8") == "keep"
