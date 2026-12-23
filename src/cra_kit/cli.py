"""Local-only command line interface for cra-kit.

The CLI asks a few questions, gives scope guidance and writes files on this
machine. It never sends data anywhere and never gives a legal verdict.
"""

from __future__ import annotations

import json
import re
import socket
from collections.abc import Iterator
from contextlib import contextmanager
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Annotated, NoReturn
from unittest.mock import patch

import typer
import yaml
from pydantic import ValidationError

from cra_kit.constants import DISCLAIMER, check_language, is_official_url
from cra_kit.generators import (
    item_applies,
    load_items,
    write_bundle,
    write_private_bytes,
    write_private_text,
)
from cra_kit.models import Answers, ApplicabilityResult, ObligationItem
from cra_kit.questionnaire import SOURCE_URLS, evaluate
from cra_kit.report import ReportError, read_report, render_report

app = typer.Typer(
    name="cra-kit",
    help="Plain-language CRA scope guidance. Everything runs locally.",
    add_completion=False,
    no_args_is_help=True,
)


def _version() -> str:
    """Return the installed version, or a source-tree fallback."""
    try:
        return version("cra-kit")
    except PackageNotFoundError:
        return "0.0.0-dev"


@app.callback(invoke_without_command=True)
def _main(
    show_version: Annotated[
        bool,
        typer.Option("--version", help="Show the cra-kit version and exit."),
    ] = False,
) -> None:
    """Plain-language CRA scope guidance. Everything runs locally."""
    if show_version:
        typer.echo(f"cra-kit {_version()}")
        raise typer.Exit()


_FIELD_QUESTIONS: tuple[tuple[str, str], ...] = (
    (
        "has_digital_elements",
        "Does the product contain software or other digital parts?",
    ),
    (
        "placed_on_eu_market",
        "Is the product placed or made available on the EU market?",
    ),
    (
        "develops_or_has_developed",
        "Do you develop the product, or have someone develop it for you?",
    ),
    (
        "own_branding",
        "Is the product sold under your own name or trademark?",
    ),
    (
        "substantial_modification",
        "Do you substantially change it after it reaches the market?",
    ),
    (
        "non_commercial",
        "Do you develop or supply it only for non-commercial purposes?",
    ),
)

_TEMPLATE_NAMES: tuple[str, ...] = (
    "vulnerability-process.md",
    "incident-report.md",
    "evidence-log.md",
)
_STATUSES: tuple[str, ...] = (
    "todo",
    "in_progress",
    "done",
    "not_applicable",
    "needs_review",
)
_URL_PATTERN = re.compile(r"https?://[^\s<>|)]+")
_LANGUAGES: tuple[str, ...] = ("en", "es", "fr", "de")


def _exit_invalid(message: str) -> NoReturn:
    """Print a plain error and use exit code 1 for bad user input."""
    typer.echo(message, err=True)
    raise typer.Exit(code=1)


def _exit_missing(message: str) -> NoReturn:
    """Print a plain error and use exit code 2 for missing local content."""
    typer.echo(message, err=True)
    raise typer.Exit(code=2)


@contextmanager
def _no_network() -> Iterator[None]:
    """Block socket calls during a command; an attempt uses exit code 3."""

    def blocked(*_args: object, **_kwargs: object) -> NoReturn:
        typer.echo(
            "This tool only works locally. No network call was made. Stopping.",
            err=True,
        )
        raise typer.Exit(code=3)

    with (
        patch.object(socket.socket, "connect", blocked),
        patch.object(socket.socket, "connect_ex", blocked),
        patch.object(socket.socket, "sendto", blocked, create=True),
        patch.object(socket.socket, "sendmsg", blocked, create=True),
        patch.object(socket.socket, "send", blocked, create=True),
        patch.object(socket.socket, "sendall", blocked, create=True),
        patch.object(socket, "create_connection", blocked),
        patch.object(socket, "getaddrinfo", blocked),
        patch.object(socket, "gethostbyname", blocked),
        patch.object(socket, "gethostbyname_ex", blocked),
        patch.object(socket, "gethostbyaddr", blocked),
        patch.object(socket, "getnameinfo", blocked),
        patch.object(socket, "getfqdn", blocked),
    ):
        yield


def _resource_roots(name: str) -> list[Path]:
    """Candidate folders for bundled data, most trusted first.

    An installed package keeps the data under ``cra_kit/resources``. A source
    checkout has it at the repository root. The working directory is the last
    resort, so an untrusted checkout cannot shadow the installed content.
    """
    module_dir = Path(__file__).resolve().parent
    return [
        module_dir / "resources" / name,
        module_dir.parents[1] / name,
        Path.cwd() / name,
    ]


def _resource_dir(name: str) -> Path:
    """Find a bundled folder, with a fallback to the current directory."""
    for candidate in _resource_roots(name):
        if candidate.is_dir():
            return candidate
    _exit_missing(f"The local {name} folder is missing. Run cra-kit from a checkout.")


def _require_dir(directory: Path, label: str) -> Path:
    """Return an existing directory or exit with code 2."""
    if not directory.is_dir():
        _exit_missing(f"The {label} folder is missing: {directory}")
    return directory


def _load_answers(path: Path) -> Answers:
    """Read answers from YAML with ``safe_load``; bad input exits with 1."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        _exit_invalid(f"We could not read the answers file: {path}")
    try:
        data: object = yaml.safe_load(text)
    except yaml.YAMLError:
        _exit_invalid(f"The answers file is not valid YAML: {path}")
    if not isinstance(data, dict):
        _exit_invalid("The answers file must hold a list of question and answer pairs.")
    try:
        return Answers.model_validate(data)
    except ValidationError:
        _exit_invalid("Some answers are not valid. Use true, false or leave a blank.")


def _parse_yes_no(raw: str) -> tuple[bool, bool | None]:
    """Turn one typed answer into a value, or flag it as invalid."""
    if raw in {"y", "yes"}:
        return True, True
    if raw in {"n", "no"}:
        return True, False
    if raw in {"", "?", "unknown", "skip"}:
        return True, None
    return False, None


def _collect_answers(answers_file: Path | None) -> Answers:
    """Read a YAML file, or ask six numbered questions in the terminal."""
    if answers_file is not None:
        return _load_answers(answers_file)

    values: dict[str, bool | None] = {}
    total = len(_FIELD_QUESTIONS)
    for number, (field, question) in enumerate(_FIELD_QUESTIONS, start=1):
        prompt = f"{number}/{total}. {question} (y = yes, n = no, Enter = unknown)"
        try:
            raw: object = typer.prompt(prompt, default="", show_default=False)
        except typer.Abort:
            _exit_invalid("No answers were entered. Run the command again.")
        if not isinstance(raw, str):
            _exit_invalid("Please answer with y, n, or an empty line.")
        accepted, value = _parse_yes_no(raw.strip().lower())
        if not accepted:
            _exit_invalid("Please answer with y, n, or an empty line.")
        values[field] = value
    return Answers.model_validate(values)


def _print_result(result: ApplicabilityResult) -> None:
    """Print scope guidance, reasons and the official source URL map."""
    typer.echo(DISCLAIMER)
    typer.echo("")
    typer.echo(f"Scope guidance (not a legal verdict): {result.scope.value}")
    typer.echo(f"Role used for filtering: {result.role.value}")
    typer.echo("Why this result:")
    for reason in result.reasons:
        typer.echo(f"- {reason}")
    typer.echo("Official sources:")
    for key in result.sources:
        url = SOURCE_URLS.get(key)
        if url is None:
            typer.echo(f"- {key}: no local URL found; check the official ledger")
            continue
        typer.echo(f"- {key}: {url}")


def _result_json(result: ApplicabilityResult) -> str:
    """Serialize the result for scripts; source URLs are resolved, not fetched."""
    payload = {
        "scope": result.scope.value,
        "role": result.role.value,
        "reasons": result.reasons,
        "sources": [
            {"key": key, "url": SOURCE_URLS.get(key)} for key in result.sources
        ],
        "summary": result.summary,
        "disclaimer": DISCLAIMER,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def _is_official_url(value: str) -> bool:
    """True for HTTPS URLs on europa.eu, the only accepted obligation hosts."""
    return is_official_url(value)


def _load_obligations(directory: Path) -> list[dict[str, object]]:
    """Load items and refuse to work if any item breaks the content shape."""
    try:
        items = load_items(directory)
    except (OSError, ValueError, yaml.YAMLError):
        _exit_missing(f"We could not read the obligation items in {directory}")
    if not items:
        _exit_missing(f"No obligation items were found in {directory}")
    for item in items:
        try:
            validated = ObligationItem.model_validate(item)
        except ValidationError as error:
            location = error.errors()[0]["loc"]
            field = ".".join(str(part) for part in location) or "item"
            _exit_missing(f"An obligation item has an invalid {field}: {directory}")
        if not _is_official_url(validated.source_url):
            _exit_missing(f"An obligation item has a non-official source: {directory}")
    return items


def _copy_templates(templates_dir: Path, out_dir: Path) -> None:
    """Copy the three local process templates into the output folder."""
    for name in _TEMPLATE_NAMES:
        source = templates_dir / name
        if not source.is_file():
            _exit_missing(f"The local template is missing: {source}")
        try:
            data = source.read_bytes()
        except OSError:
            _exit_missing(f"We could not read the template: {source}")
        destination = out_dir / name
        write_private_bytes(destination, data)


@app.command()
def assess(
    answers_file: Annotated[
        Path | None,
        typer.Option(
            "--answers",
            help="Read six answers from a local YAML file instead of asking.",
        ),
    ] = None,
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Print the result as JSON for scripts."),
    ] = False,
) -> None:
    """Ask six questions, then print scope guidance and official sources."""
    with _no_network():
        answers = _collect_answers(answers_file)
        result = evaluate(answers)
        if json_output:
            typer.echo(_result_json(result))
        else:
            _print_result(result)


def _content_root(content_dir: Path | None) -> Path:
    """Return the content folder, preferring an explicit local override."""
    if content_dir is None:
        return _resource_dir("content")
    return _require_dir(content_dir, "content")


def _templates_root(templates_dir: Path | None) -> Path:
    """Return the templates folder, preferring an explicit local override."""
    if templates_dir is None:
        return _resource_dir("templates")
    return _require_dir(templates_dir, "templates")


def _content_paths(
    language: str,
    content_dir: Path | None = None,
    templates_dir: Path | None = None,
) -> tuple[Path, Path]:
    """Return the obligation and template folders for a language."""
    if language == "en":
        root = _content_root(content_dir)
        return root / "obligations", _templates_root(templates_dir)
    if content_dir is not None:
        _exit_invalid(
            "--content applies to English content only. Drop it or use --language en."
        )
    language_dir = _require_dir(
        _resource_dir("translations") / language, f"{language} translation"
    )
    templates = (
        _templates_root(templates_dir)
        if templates_dir is not None
        else language_dir / "templates"
    )
    return language_dir / "obligations", templates


@app.command()
def generate(
    answers_file: Annotated[
        Path,
        typer.Option("--answers", help="Local YAML file with the six answers."),
    ],
    out_dir: Annotated[
        Path,
        typer.Option(
            "--out",
            help="Folder for the generated checklist, status file and templates.",
        ),
    ],
    language: Annotated[
        str,
        typer.Option(
            "--language",
            help=(
                "Content language for the checklist and templates: "
                "en (default), es, fr or de. Questionnaire output stays English."
            ),
        ),
    ] = "en",
    content_dir: Annotated[
        Path | None,
        typer.Option(
            "--content",
            help=(
                "Use a local content folder (with obligations/) instead of the "
                "bundled English one. Only valid with --language en."
            ),
        ),
    ] = None,
    templates_dir: Annotated[
        Path | None,
        typer.Option(
            "--templates",
            help="Use a local templates folder instead of the bundled one.",
        ),
    ] = None,
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Print the generation summary as JSON."),
    ] = False,
) -> None:
    """Write a local checklist, status file, sources and process templates."""
    with _no_network():
        if language not in _LANGUAGES:
            _exit_invalid(
                f"Unknown language: {language}. Choose one of: "
                + ", ".join(_LANGUAGES)
                + "."
            )
        answers = _load_answers(answers_file)
        result = evaluate(answers)

        obligations_dir, resolved_templates = _content_paths(
            language, content_dir, templates_dir
        )
        obligations_dir = _require_dir(obligations_dir, "obligations")
        items = _load_obligations(obligations_dir)
        resolved_templates = _require_dir(resolved_templates, "templates")

        try:
            written = write_bundle(result, items, out_dir)
            _copy_templates(resolved_templates, out_dir)
        except OSError:
            _exit_missing(f"We could not write the output files in {out_dir}")

        matching = sum(1 for item in items if item_applies(item, result))
        if json_output:
            payload = {
                "scope": result.scope.value,
                "role": result.role.value,
                "language": language,
                "out_dir": str(out_dir),
                "written": [path.name for path in written] + list(_TEMPLATE_NAMES),
                "matching_items": matching,
                "disclaimer": DISCLAIMER,
            }
            typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))
            return
        typer.echo(DISCLAIMER)
        typer.echo("")
        typer.echo(f"Scope guidance (not a legal verdict): {result.scope.value}")
        typer.echo(f"Role used for filtering: {result.role.value}")
        typer.echo(f"Content language: {language}")
        template_count = len(_TEMPLATE_NAMES)
        typer.echo(f"Wrote {matching} checklist items and {template_count} templates.")
        typer.echo(f"Files are in {out_dir}: " + ", ".join(p.name for p in written))
        typer.echo(f"Edit status.json as you work. Then run: cra-kit status {out_dir}")


def _read_status(path: Path) -> tuple[int, dict[str, int], list[str]]:
    """Read status.json and return its item count, status counts and review list."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        _exit_missing(f"We could not read the status file: {path}")
    try:
        data: object = json.loads(text)
    except json.JSONDecodeError:
        _exit_missing(f"The status file is not valid JSON: {path}")
    if not isinstance(data, dict):
        _exit_missing(f"The status file must hold a record: {path}")
    raw_items = data.get("items")
    if not isinstance(raw_items, list):
        _exit_missing(f"The status file has no items list: {path}")

    counts = {name: 0 for name in _STATUSES}
    needs_review: list[str] = []
    for entry in raw_items:
        if not isinstance(entry, dict):
            _exit_missing(f"The status file has a badly shaped item: {path}")
        identifier = entry.get("id")
        label = identifier if isinstance(identifier, str) else "unknown id"
        value = entry.get("status")
        if isinstance(value, str) and value in counts:
            counts[value] += 1
        else:
            needs_review.append(f"{label} (status not recognised)")
        if value == "needs_review":
            needs_review.append(label)
    return len(raw_items), counts, needs_review


@app.command()
def status(
    directory: Path,
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Print the counts as JSON for scripts."),
    ] = False,
) -> None:
    """Show counts from a local status.json and list items needing review."""
    with _no_network():
        folder = _require_dir(directory, "output")
        total, counts, needs_review = _read_status(folder / "status.json")

        if json_output:
            payload = {
                "directory": str(folder),
                "total": total,
                "counts": counts,
                "needs_review": needs_review,
                "disclaimer": DISCLAIMER,
            }
            typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))
            return

        typer.echo(DISCLAIMER)
        typer.echo("")
        typer.echo(f"Progress in {folder} ({total} items):")
        for name in _STATUSES:
            typer.echo(f"- {name}: {counts[name]}")
        if needs_review:
            typer.echo("Items needing review:")
            for label in needs_review:
                typer.echo(f"- {label}")
        else:
            typer.echo("Items needing review: none.")


def _collect_source_urls(content_dir: Path | None = None) -> list[str]:
    """Return every official URL from the ledger and the obligation items."""
    root = _content_root(content_dir)
    ledger = root / "sources.md"
    if not ledger.is_file():
        _exit_missing(f"The local source ledger is missing: {ledger}")

    urls: list[str] = []
    try:
        ledger_text = ledger.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        _exit_missing(f"We could not read the source ledger: {ledger}")
    for url in _URL_PATTERN.findall(ledger_text):
        clean_url = url.rstrip(".,;:")
        if not _is_official_url(clean_url):
            _exit_missing(f"A local source is not an official EU URL: {clean_url}")
        if clean_url not in urls:
            urls.append(clean_url)

    obligations_dir = _require_dir(root / "obligations", "obligations")
    for item in _load_obligations(obligations_dir):
        url = item.get("source_url")
        if isinstance(url, str) and url and url not in urls:
            urls.append(url)
    return urls


@app.command()
def sources(
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Print the official URLs as JSON for scripts."),
    ] = False,
    content_dir: Annotated[
        Path | None,
        typer.Option(
            "--content",
            help="Use a local content folder instead of the bundled one.",
        ),
    ] = None,
) -> None:
    """Print every official URL in the local ledger and obligation items."""
    with _no_network():
        urls = _collect_source_urls(content_dir)

        if json_output:
            payload = {"sources": urls, "disclaimer": DISCLAIMER}
            typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))
            return

        output = (
            DISCLAIMER
            + "\n\nOfficial sources used by this kit:\n"
            + "\n".join(f"- {url}" for url in urls)
        )
        found = check_language(output)
        if found:
            phrases = ", ".join(found)
            _exit_missing(f"A local source contains banned language: {phrases}")
        typer.echo(output)


def _document_problems(path: Path) -> list[str]:
    """Return the safety problems found in one Markdown document."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        _exit_missing(f"We could not read the document: {path}")
    problems: list[str] = []
    if DISCLAIMER not in text:
        problems.append("missing disclaimer")
    for phrase in check_language(text):
        problems.append(f"verdict language: {phrase}")
    return problems


@app.command()
def check(
    directory: Path,
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Print the findings as JSON for scripts."),
    ] = False,
) -> None:
    """Check a generated folder for missing disclaimers and verdict language."""
    with _no_network():
        folder = _require_dir(directory, "output")
        documents = sorted(folder.glob("*.md"), key=lambda item: item.name)
        if not documents:
            _exit_missing(f"No Markdown documents were found in {folder}")

        findings: list[dict[str, str]] = []
        for path in documents:
            for problem in _document_problems(path):
                findings.append({"file": path.name, "problem": problem})

        if json_output:
            payload = {
                "directory": str(folder),
                "files": len(documents),
                "problems": findings,
                "disclaimer": DISCLAIMER,
            }
            typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            typer.echo(DISCLAIMER)
            typer.echo("")
            typer.echo(f"Checked {len(documents)} documents in {folder}.")
            if findings:
                for finding in findings:
                    typer.echo(f"- {finding['file']}: {finding['problem']}")
            else:
                typer.echo("No missing disclaimers or verdict language found.")

        if findings:
            raise typer.Exit(code=1)


@app.command()
def report(
    directory: Path,
    out_file: Annotated[
        Path | None,
        typer.Option(
            "--out",
            help="Where to write the HTML report. Defaults to DIR/report.html.",
        ),
    ] = None,
) -> None:
    """Write a static HTML report for a generated folder."""
    with _no_network():
        folder = _require_dir(directory, "output")
        destination = out_file if out_file is not None else folder / "report.html"
        try:
            document = render_report(read_report(folder))
        except ReportError as error:
            _exit_missing(str(error))
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            write_private_text(destination, document)
        except OSError:
            _exit_missing(f"We could not write the report: {destination}")
        typer.echo(f"Wrote {destination}")


if __name__ == "__main__":  # pragma: no cover
    app()
