"""End-to-end tests for the local-only command line interface."""

from __future__ import annotations

import json
import socket
from pathlib import Path
from typing import Any

import pytest
import typer
import yaml
from typer.testing import CliRunner

from cra_kit import cli
from cra_kit.cli import app
from cra_kit.constants import DISCLAIMER, check_language

_TEMPLATES = ("vulnerability-process.md", "incident-report.md", "evidence-log.md")
_GENERATED = ("checklist.md", "status.json", "sources.md") + _TEMPLATES
_OFFICIAL_URLS = (
    "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
    "https://eur-lex.europa.eu/EN/legal-content/summary/"
    "horizontal-cybersecurity-requirements-for-products-with-"
    "digital-elements-cyber-resilience-act.html",
)


def _write_answers(path: Path, **overrides: object) -> Path:
    """Write invented answers locally; no real entity or personal data."""
    answers: dict[str, object] = {
        "has_digital_elements": True,
        "placed_on_eu_market": True,
        "develops_or_has_developed": True,
        "own_branding": False,
        "substantial_modification": False,
        "non_commercial": False,
    }
    answers.update(overrides)
    path.write_text(yaml.safe_dump(answers, sort_keys=True), encoding="utf-8")
    return path


def _assert_clean(text: str) -> None:
    assert check_language(text) == []


def test_end_to_end_from_answers_to_status(tmp_path: Path) -> None:
    runner = CliRunner()
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "compliance"

    assessed = runner.invoke(app, ["assess", "--answers", str(answers_path)])
    assert assessed.exit_code == 0, assessed.output
    assert DISCLAIMER in assessed.output
    assert "likely_in_scope" in assessed.output
    assert "manufacturer" in assessed.output
    assert "1/6." not in assessed.output  # file mode skips the prompts
    for url in _OFFICIAL_URLS:
        assert url in assessed.output
    _assert_clean(assessed.output)

    generated = runner.invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(out_dir),
        ],
    )
    assert generated.exit_code == 0, generated.output
    assert DISCLAIMER in generated.output
    _assert_clean(generated.output)
    for name in _GENERATED:
        assert (out_dir / name).is_file(), name
    for name in _GENERATED:
        if name.endswith(".md"):
            text = (out_dir / name).read_text(encoding="utf-8")
            assert DISCLAIMER in text, name
            _assert_clean(text)
    templates_root = Path(__file__).resolve().parents[1] / "templates"
    for name in _TEMPLATES:
        assert (out_dir / name).read_bytes() == (templates_root / name).read_bytes()

    status_path = out_dir / "status.json"
    status_data: dict[str, Any] = json.loads(status_path.read_text(encoding="utf-8"))
    assert status_data["scope_result"] == "likely_in_scope"
    assert status_data["role"] == "manufacturer"
    assert len(status_data["items"]) >= 3
    assert all(item["status"] == "todo" for item in status_data["items"])

    status_data["items"][0]["status"] = "done"
    status_data["items"][1]["status"] = "in_progress"
    status_data["items"][2]["status"] = "needs_review"
    status_path.write_text(json.dumps(status_data), encoding="utf-8")

    shown = runner.invoke(app, ["status", str(out_dir)])
    assert shown.exit_code == 0, shown.output
    assert DISCLAIMER in shown.output
    assert "- todo: 5" in shown.output
    assert "- in_progress: 1" in shown.output
    assert "- done: 1" in shown.output
    assert "- needs_review: 1" in shown.output
    assert status_data["items"][2]["id"] in shown.output
    assert "Items needing review:" in shown.output
    _assert_clean(shown.output)


def test_sources_lists_official_urls() -> None:
    result = CliRunner().invoke(app, ["sources"])
    assert result.exit_code == 0, result.output
    assert DISCLAIMER in result.output
    for url in _OFFICIAL_URLS:
        assert url in result.output
    _assert_clean(result.output)


def test_assess_interactive_accepts_yes_no_and_blank() -> None:
    result = CliRunner().invoke(app, ["assess"], input="y\ny\ny\nn\nn\nn\n")
    assert result.exit_code == 0, result.output
    assert "1/6." in result.output
    assert "6/6." in result.output
    assert "likely_in_scope" in result.output
    _assert_clean(result.output)


def test_assess_interactive_blank_never_assumes() -> None:
    result = CliRunner().invoke(app, ["assess"], input="y\ny\n\nn\nn\nn\n")
    assert result.exit_code == 0, result.output
    assert "needs_more_information" in result.output
    _assert_clean(result.output)


def test_assess_interactive_invalid_answer_exits_one() -> None:
    result = CliRunner().invoke(app, ["assess"], input="maybe\ny\ny\nn\nn\nn\n")
    assert result.exit_code == 1
    assert "y, n" in result.output
    _assert_clean(result.output)


def test_assess_interactive_eof_exits_one() -> None:
    result = CliRunner().invoke(app, ["assess"], input="")
    assert result.exit_code == 1
    _assert_clean(result.output)


@pytest.mark.parametrize(
    "document",
    [
        "has_digital_elements: maybe\n",
        "has_digital_elements: true\nunknown_field: true\n",
        "- not\n- a\n- mapping\n",
        "has_digital_elements: [\n",
    ],
)
def test_assess_invalid_answers_file_exits_one(tmp_path: Path, document: str) -> None:
    path = tmp_path / "bad.yaml"
    path.write_text(document, encoding="utf-8")
    result = CliRunner().invoke(app, ["assess", "--answers", str(path)])
    assert result.exit_code == 1
    _assert_clean(result.output)


def test_assess_missing_answers_file_exits_one(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        app, ["assess", "--answers", str(tmp_path / "absent.yaml")]
    )
    assert result.exit_code == 1
    _assert_clean(result.output)


def test_generate_missing_content_exits_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")
    monkeypatch.setattr(cli, "_resource_dir", lambda _name: tmp_path / "absent")
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
        ],
    )
    assert result.exit_code == 2
    assert "missing" in result.output.lower()
    assert not (tmp_path / "out").exists()
    _assert_clean(result.output)


def test_generate_missing_item_field_exits_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    content = tmp_path / "content"
    obligations = content / "obligations"
    obligations.mkdir(parents=True)
    broken_item = {
        "id": "broken-01",
        "title": "A title",
        "plain": "Plain text.",
        "action": "An action.",
        "applies_when": {"role": ["manufacturer"], "scope": ["likely_in_scope"]},
    }
    (obligations / "broken.yaml").write_text(
        yaml.safe_dump([broken_item]), encoding="utf-8"
    )
    templates = tmp_path / "empty-templates"
    templates.mkdir()

    def fake_resource_dir(name: str) -> Path:
        return content if name == "content" else templates

    monkeypatch.setattr(cli, "_resource_dir", fake_resource_dir)
    answers_path = _write_answers(tmp_path / "answers.yaml")
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
        ],
    )
    assert result.exit_code == 2
    assert "source_url" in result.output
    _assert_clean(result.output)


def test_generate_missing_template_exits_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real_resource_dir = cli._resource_dir
    empty_templates = tmp_path / "empty-templates"
    empty_templates.mkdir()

    def fake_resource_dir(name: str) -> Path:
        return empty_templates if name == "templates" else real_resource_dir(name)

    monkeypatch.setattr(cli, "_resource_dir", fake_resource_dir)
    answers_path = _write_answers(tmp_path / "answers.yaml")
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
        ],
    )
    assert result.exit_code == 2
    assert "template is missing" in result.output
    _assert_clean(result.output)


def test_generate_unreadable_template_exits_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    templates = tmp_path / "templates"
    templates.mkdir()
    for name in _TEMPLATES:
        (templates / name).write_text(DISCLAIMER + "\n", encoding="utf-8")
    original = Path.read_bytes

    def failing(path: Path, *args: object, **kwargs: object) -> bytes:
        if path.name == "evidence-log.md":
            raise PermissionError("denied")
        return original(path, *args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(Path, "read_bytes", failing)
    answers_path = _write_answers(tmp_path / "answers.yaml")
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
            "--templates",
            str(templates),
        ],
    )
    assert result.exit_code == 2
    assert "could not read the template" in result.output


def test_generate_write_failure_exits_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")

    def blocked(*_args: object, **_kwargs: object) -> list[Path]:
        raise OSError("denied")

    monkeypatch.setattr(cli, "write_bundle", blocked)
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
        ],
    )
    assert result.exit_code == 2
    assert "could not write" in result.output


def test_sources_missing_ledger_exits_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli, "_resource_dir", lambda _name: tmp_path / "absent")
    result = CliRunner().invoke(app, ["sources"])
    assert result.exit_code == 2
    _assert_clean(result.output)


@pytest.mark.parametrize(
    "document",
    ["{", "[]", '{"items": "not a list"}'],
)
def test_status_bad_file_exits_two(tmp_path: Path, document: str) -> None:
    (tmp_path / "status.json").write_text(document, encoding="utf-8")
    result = CliRunner().invoke(app, ["status", str(tmp_path)])
    assert result.exit_code == 2
    _assert_clean(result.output)


def test_status_missing_directory_exits_two(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["status", str(tmp_path / "absent")])
    assert result.exit_code == 2
    _assert_clean(result.output)


def test_network_attempt_exits_three(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")

    def try_network(_path: Path) -> object:
        with socket.socket() as connection:
            connection.connect(("example.invalid", 443))
        return {}

    monkeypatch.setattr(cli, "_load_answers", try_network)
    result = CliRunner().invoke(app, ["assess", "--answers", str(answers_path)])
    assert result.exit_code == 3
    assert "locally" in result.output
    _assert_clean(result.output)


def test_udp_send_attempt_exits_three(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")

    def try_udp(_path: Path) -> object:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as connection:
            connection.sendto(b"data", ("127.0.0.1", 9))
        return {}

    monkeypatch.setattr(cli, "_load_answers", try_udp)
    result = CliRunner().invoke(app, ["assess", "--answers", str(answers_path)])
    assert result.exit_code == 3
    _assert_clean(result.output)


def test_dns_lookup_attempt_exits_three(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")

    def try_dns(_path: Path) -> object:
        socket.getaddrinfo("example.invalid", 443)
        return {}

    monkeypatch.setattr(cli, "_load_answers", try_dns)
    result = CliRunner().invoke(app, ["assess", "--answers", str(answers_path)])
    assert result.exit_code == 3
    _assert_clean(result.output)


def _first_title(language: str, role: str) -> str:
    root = Path(__file__).resolve().parents[1]
    path = root / "translations" / language / "obligations" / f"{role}.yaml"
    items = yaml.safe_load(path.read_text(encoding="utf-8"))
    return str(items[0]["title"])


def test_generate_spanish_uses_translated_content(tmp_path: Path) -> None:
    runner = CliRunner()
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "es"

    result = runner.invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(out_dir),
            "--language",
            "es",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "Content language: es" in result.output
    _assert_clean(result.output)
    checklist = (out_dir / "checklist.md").read_text(encoding="utf-8")
    assert _first_title("es", "manufacturer") in checklist
    assert DISCLAIMER in checklist


def test_generate_rejects_unknown_language(tmp_path: Path) -> None:
    runner = CliRunner()
    answers_path = _write_answers(tmp_path / "answers.yaml")
    result = runner.invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
            "--language",
            "xx",
        ],
    )
    assert result.exit_code == 1
    assert "Unknown language" in result.output


def test_generate_missing_translation_exits_2(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runner = CliRunner()
    answers_path = _write_answers(tmp_path / "answers.yaml")
    monkeypatch.setattr(cli, "_resource_dir", lambda name: tmp_path / name)
    result = runner.invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
            "--language",
            "fr",
        ],
    )
    assert result.exit_code == 2


def test_resource_dir_prefers_packaged_resources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    package = tmp_path / "pkg" / "cra_kit"
    packaged = package / "resources" / "content"
    packaged.mkdir(parents=True)
    (tmp_path / "content").mkdir()
    monkeypatch.setattr(cli, "__file__", str(package / "cli.py"))
    assert cli._resource_dir("content") == packaged


def test_resource_dir_uses_working_directory_last(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    package = tmp_path / "pkg" / "cra_kit"
    package.mkdir(parents=True)
    workdir = tmp_path / "work"
    (workdir / "content").mkdir(parents=True)
    monkeypatch.setattr(cli, "__file__", str(package / "cli.py"))
    monkeypatch.chdir(workdir)
    assert cli._resource_dir("content") == workdir / "content"


def test_load_obligations_rejects_unofficial_source(tmp_path: Path) -> None:
    item = {
        "id": "bad-01",
        "title": "Bad",
        "plain": "Bad source.",
        "action": "Fix it.",
        "source_url": "https://example.com/not-official",
        "applies_when": {"role": ["manufacturer"], "scope": ["likely_in_scope"]},
    }
    (tmp_path / "bad.yaml").write_text(yaml.safe_dump([item]), encoding="utf-8")
    with pytest.raises(typer.Exit) as caught:
        cli._load_obligations(tmp_path)
    assert caught.value.exit_code == 2


def test_load_obligations_rejects_invalid_applies_when(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    item = {
        "id": "bad-02",
        "title": "Bad",
        "plain": "Bad shape.",
        "action": "Fix it.",
        "source_url": "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "applies_when": {"role": "manufacturer", "scope": ["likely_in_scope"]},
    }
    (tmp_path / "bad.yaml").write_text(yaml.safe_dump([item]), encoding="utf-8")
    with pytest.raises(typer.Exit) as caught:
        cli._load_obligations(tmp_path)
    assert caught.value.exit_code == 2
    assert "applies_when" in capsys.readouterr().err


def test_load_obligations_bad_yaml_exits_two(tmp_path: Path) -> None:
    (tmp_path / "bad.yaml").write_text("[\n", encoding="utf-8")
    with pytest.raises(typer.Exit) as caught:
        cli._load_obligations(tmp_path)
    assert caught.value.exit_code == 2


def test_assess_json_output(tmp_path: Path) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")
    result = CliRunner().invoke(
        app, ["assess", "--answers", str(answers_path), "--json"]
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["scope"] == "likely_in_scope"
    assert payload["role"] == "manufacturer"
    assert payload["reasons"]
    assert payload["disclaimer"] == DISCLAIMER
    assert [source["url"] for source in payload["sources"]] == list(_OFFICIAL_URLS)
    _assert_clean(result.output)


def test_status_json_output(tmp_path: Path) -> None:
    data = {
        "items": [
            {"id": "a-01", "status": "done"},
            {"id": "a-02", "status": "needs_review"},
            {"id": "a-03", "status": "mystery"},
        ]
    }
    (tmp_path / "status.json").write_text(json.dumps(data), encoding="utf-8")
    result = CliRunner().invoke(app, ["status", str(tmp_path), "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["directory"] == str(tmp_path)
    assert payload["total"] == 3
    assert payload["counts"]["done"] == 1
    assert payload["counts"]["needs_review"] == 1
    assert payload["needs_review"] == ["a-02", "a-03 (status not recognised)"]
    assert payload["disclaimer"] == DISCLAIMER
    _assert_clean(result.output)


def test_sources_json_output() -> None:
    result = CliRunner().invoke(app, ["sources", "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["disclaimer"] == DISCLAIMER
    assert payload["sources"]
    for url in _OFFICIAL_URLS:
        assert url in payload["sources"]
    for url in payload["sources"]:
        assert url.startswith("https://")
        assert "europa.eu" in url
    _assert_clean(result.output)


def _write_content(root: Path, title: str = "Custom local obligation") -> Path:
    obligations = root / "obligations"
    obligations.mkdir(parents=True)
    item = {
        "id": "custom-01",
        "title": title,
        "plain": "A local item for testing.",
        "action": "Check it.",
        "source_url": "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "applies_when": {"role": ["manufacturer"], "scope": ["likely_in_scope"]},
    }
    (obligations / "custom.yaml").write_text(yaml.safe_dump([item]), encoding="utf-8")
    (root / "sources.md").write_text(
        "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng\n", encoding="utf-8"
    )
    return root


def test_generate_uses_explicit_content(tmp_path: Path) -> None:
    content = _write_content(tmp_path / "content")
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "out"
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(out_dir),
            "--content",
            str(content),
        ],
    )
    assert result.exit_code == 0, result.output
    checklist = (out_dir / "checklist.md").read_text(encoding="utf-8")
    assert "Custom local obligation" in checklist
    _assert_clean(result.output)


def test_generate_rejects_content_with_a_translation(tmp_path: Path) -> None:
    content = _write_content(tmp_path / "content")
    answers_path = _write_answers(tmp_path / "answers.yaml")
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
            "--language",
            "es",
            "--content",
            str(content),
        ],
    )
    assert result.exit_code == 1
    assert "English content only" in result.output


def test_sources_uses_explicit_content(tmp_path: Path) -> None:
    content = _write_content(tmp_path / "content")
    result = CliRunner().invoke(app, ["sources", "--content", str(content)])
    assert result.exit_code == 0, result.output
    assert "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng" in result.output
    _assert_clean(result.output)


def test_check_accepts_generated_documents(tmp_path: Path) -> None:
    runner = CliRunner()
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "out"
    generated = runner.invoke(
        app, ["generate", "--answers", str(answers_path), "--out", str(out_dir)]
    )
    assert generated.exit_code == 0, generated.output
    result = runner.invoke(app, ["check", str(out_dir)])
    assert result.exit_code == 0, result.output
    assert "No missing disclaimers or verdict language found." in result.output
    _assert_clean(result.output)


def test_check_reports_missing_disclaimer(tmp_path: Path) -> None:
    (tmp_path / "note.md").write_text("No disclaimer here.", encoding="utf-8")
    result = CliRunner().invoke(app, ["check", str(tmp_path)])
    assert result.exit_code == 1
    assert "missing disclaimer" in result.output


def test_check_reports_verdict_language(tmp_path: Path) -> None:
    (tmp_path / "bad.md").write_text(f"{DISCLAIMER}\n\nYou are compliant.\n")
    result = CliRunner().invoke(app, ["check", str(tmp_path)])
    assert result.exit_code == 1
    assert "verdict language: you are compliant" in result.output


def test_check_json_output(tmp_path: Path) -> None:
    (tmp_path / "bad.md").write_text(f"{DISCLAIMER}\n\nYou are certified.\n")
    result = CliRunner().invoke(app, ["check", str(tmp_path), "--json"])
    assert result.exit_code == 1
    payload = json.loads(result.output)
    assert payload["files"] == 1
    assert payload["problems"] == [
        {"file": "bad.md", "problem": "verdict language: you are certified"}
    ]
    assert payload["disclaimer"] == DISCLAIMER


def test_check_empty_directory_exits_two(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["check", str(tmp_path)])
    assert result.exit_code == 2
    _assert_clean(result.output)


def test_check_missing_directory_exits_two(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["check", str(tmp_path / "absent")])
    assert result.exit_code == 2
    _assert_clean(result.output)


def test_generate_json_output(tmp_path: Path) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "out"
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(out_dir),
            "--json",
        ],
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["scope"] == "likely_in_scope"
    assert payload["role"] == "manufacturer"
    assert payload["language"] == "en"
    assert payload["out_dir"] == str(out_dir)
    assert payload["matching_items"] >= 1
    assert payload["disclaimer"] == DISCLAIMER
    assert set(payload["written"]) == set(_GENERATED)
    for name in _GENERATED:
        assert (out_dir / name).is_file()
    _assert_clean(result.output)


def test_generate_uses_explicit_templates(tmp_path: Path) -> None:
    templates = tmp_path / "templates"
    templates.mkdir()
    for name in _TEMPLATES:
        (templates / name).write_text(
            f"# custom {name}\n\n{DISCLAIMER}\n", encoding="utf-8"
        )
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "out"
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(out_dir),
            "--templates",
            str(templates),
        ],
    )
    assert result.exit_code == 0, result.output
    copied = (out_dir / "vulnerability-process.md").read_text(encoding="utf-8")
    assert copied.startswith("# custom vulnerability-process.md")
    _assert_clean(result.output)


def test_generate_missing_templates_override_exits_two(tmp_path: Path) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")
    result = CliRunner().invoke(
        app,
        [
            "generate",
            "--answers",
            str(answers_path),
            "--out",
            str(tmp_path / "out"),
            "--templates",
            str(tmp_path / "absent"),
        ],
    )
    assert result.exit_code == 2
    _assert_clean(result.output)


def test_report_writes_html(tmp_path: Path) -> None:
    runner = CliRunner()
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "out"
    generated = runner.invoke(
        app, ["generate", "--answers", str(answers_path), "--out", str(out_dir)]
    )
    assert generated.exit_code == 0, generated.output
    result = runner.invoke(app, ["report", str(out_dir)])
    assert result.exit_code == 0, result.output
    page = (out_dir / "report.html").read_text(encoding="utf-8")
    assert page.startswith("<!doctype html>")
    assert DISCLAIMER in page
    assert "cra-kit scope report" in page
    _assert_clean(result.output)


def test_report_out_option_creates_parents(tmp_path: Path) -> None:
    runner = CliRunner()
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "out"
    runner.invoke(
        app, ["generate", "--answers", str(answers_path), "--out", str(out_dir)]
    )
    destination = tmp_path / "pages" / "report.html"
    result = runner.invoke(app, ["report", str(out_dir), "--out", str(destination)])
    assert result.exit_code == 0, result.output
    assert destination.is_file()


def test_report_missing_folder_exits_two(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["report", str(tmp_path / "absent")])
    assert result.exit_code == 2
    _assert_clean(result.output)


def test_resource_dir_missing_exits_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli, "_resource_roots", lambda _name: [tmp_path / "absent"])
    with pytest.raises(typer.Exit) as caught:
        cli._resource_dir("content")
    assert caught.value.exit_code == 2


def test_interactive_prompt_rejects_a_non_string(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(cli.typer, "prompt", lambda *_args, **_kwargs: 5)
    with pytest.raises(typer.Exit) as caught:
        cli._collect_answers(None)
    assert caught.value.exit_code == 1


def test_assess_handles_a_source_without_a_url(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")
    monkeypatch.setattr(cli, "SOURCE_URLS", {})
    result = CliRunner().invoke(app, ["assess", "--answers", str(answers_path)])
    assert result.exit_code == 0, result.output
    assert "no local URL found" in result.output


def test_load_obligations_empty_directory_exits_two(tmp_path: Path) -> None:
    with pytest.raises(typer.Exit) as caught:
        cli._load_obligations(tmp_path)
    assert caught.value.exit_code == 2


def test_load_obligations_rechecks_the_parsed_host(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    item = {
        "id": "ok-01",
        "title": "Ok",
        "plain": "Fine.",
        "action": "Do it.",
        "source_url": "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
        "applies_when": {"role": ["manufacturer"], "scope": ["likely_in_scope"]},
    }
    (tmp_path / "ok.yaml").write_text(yaml.safe_dump([item]), encoding="utf-8")
    monkeypatch.setattr(cli, "_is_official_url", lambda _url: False)
    with pytest.raises(typer.Exit) as caught:
        cli._load_obligations(tmp_path)
    assert caught.value.exit_code == 2


def test_status_without_a_status_file_exits_two(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["status", str(tmp_path)])
    assert result.exit_code == 2


def test_status_bad_item_exits_two(tmp_path: Path) -> None:
    (tmp_path / "status.json").write_text('{"items": [1]}', encoding="utf-8")
    result = CliRunner().invoke(app, ["status", str(tmp_path)])
    assert result.exit_code == 2


def test_status_reports_no_review_items(tmp_path: Path) -> None:
    data = {"items": [{"id": "a-01", "status": "done"}]}
    (tmp_path / "status.json").write_text(json.dumps(data), encoding="utf-8")
    result = CliRunner().invoke(app, ["status", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert "Items needing review: none." in result.output


def test_sources_deduplicates_ledger_urls(tmp_path: Path) -> None:
    content = _write_content(tmp_path / "content")
    url = "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng"
    (content / "sources.md").write_text(f"{url}\n{url}\n", encoding="utf-8")
    result = CliRunner().invoke(app, ["sources", "--content", str(content)])
    assert result.exit_code == 0, result.output
    assert result.output.count(url) == 1


def test_sources_adds_obligation_urls_missing_from_the_ledger(tmp_path: Path) -> None:
    content = _write_content(tmp_path / "content")
    (content / "sources.md").write_text("No links here.\n", encoding="utf-8")
    result = CliRunner().invoke(app, ["sources", "--content", str(content)])
    assert result.exit_code == 0, result.output
    assert "https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng" in result.output


def test_sources_rejects_banned_language(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(cli, "check_language", lambda _text: ["banned"])
    result = CliRunner().invoke(app, ["sources"])
    assert result.exit_code == 2


@pytest.mark.parametrize(
    "bad_url",
    [
        "https://example.com/not-official",
        "http://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng",
    ],
)
def test_sources_rejects_non_official_ledger_urls(tmp_path: Path, bad_url: str) -> None:
    content = _write_content(tmp_path / "content")
    (content / "sources.md").write_text(f"{bad_url}\n", encoding="utf-8")
    result = CliRunner().invoke(app, ["sources", "--content", str(content)])
    assert result.exit_code == 2
    _assert_clean(result.output)


def test_sources_unreadable_ledger_exits_two(tmp_path: Path) -> None:
    content = _write_content(tmp_path / "content")
    (content / "sources.md").write_bytes(b"\xff\xfe\x00")
    result = CliRunner().invoke(app, ["sources", "--content", str(content)])
    assert result.exit_code == 2
    _assert_clean(result.output)


def test_check_unreadable_document_exits_two(tmp_path: Path) -> None:
    (tmp_path / "trap.md").mkdir()
    result = CliRunner().invoke(app, ["check", str(tmp_path)])
    assert result.exit_code == 2


def test_report_rejects_a_bad_status_file(tmp_path: Path) -> None:
    (tmp_path / "checklist.md").write_text(DISCLAIMER, encoding="utf-8")
    (tmp_path / "status.json").write_text("{", encoding="utf-8")
    result = CliRunner().invoke(app, ["report", str(tmp_path)])
    assert result.exit_code == 2


def test_report_write_failure_exits_two(tmp_path: Path) -> None:
    answers_path = _write_answers(tmp_path / "answers.yaml")
    out_dir = tmp_path / "out"
    CliRunner().invoke(
        app, ["generate", "--answers", str(answers_path), "--out", str(out_dir)]
    )
    blocker = tmp_path / "blocked"
    blocker.write_text("not a folder", encoding="utf-8")
    result = CliRunner().invoke(
        app, ["report", str(out_dir), "--out", str(blocker / "report.html")]
    )
    assert result.exit_code == 2


def test_version_option() -> None:
    result = CliRunner().invoke(app, ["--version"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == f"cra-kit {cli._version()}"


def test_version_falls_back_without_installed_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def missing(_name: str) -> str:
        raise cli.PackageNotFoundError("cra-kit")

    monkeypatch.setattr(cli, "version", missing)
    assert cli._version() == "0.0.0-dev"
