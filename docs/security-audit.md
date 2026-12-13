# Security audit

**Date:** 2026-12-08
**Scope:** `src/cra_kit/`, `tests/`, dependency set, CI workflow, repository
contents on `main`.
**Method:** manual source review, pattern search for dangerous calls, secret
scan, `pip-audit`, and test/CI configuration review.

This audit is an internal engineering review. It is not a third-party
penetration test or certification. Re-run it when dependencies or code change.
The broader 2026-12-13 review is in [audit-2026-12-13.md](audit-2026-12-13.md).

## Summary

No high or medium severity issues were found in the application code. The
project has no server, no accounts, no network calls, and no data collection.
Three items were fixed during the audit; two informational notes remain.
Every finding is listed with its status.

## What was checked

| Area | Result |
|---|---|
| Unsafe YAML loading | Pass — `yaml.safe_load` only (`cli.py`, `generators.py`) |
| Command execution | Pass — no `subprocess`, `os.system`, `shell=True`, `eval`, `exec`, or `pickle` |
| Secrets in the repository | Pass — no keys, tokens, or passwords found |
| Network access | Pass — socket blocked in tests and during every CLI command |
| Output file permissions | Pass — generated files use `0o600` where supported |
| Path traversal from content | Pass — generator writes fixed file names into a user-chosen folder |
| Dependency vulnerabilities | Pass — `pip-audit`: no known vulnerabilities |
| Verdict language | Pass — banned phrases are tested in content and generated output |
| Official source hosts | Pass — tests restrict obligation URLs to EU hosts |

## Findings

### 1. Low: content directory can be shadowed from the working directory

`cli._resource_dir()` prefers the bundled `content/` folder, but falls back to
`./content` in the current directory when the bundled one is absent. A user who
runs the CLI inside an untrusted checkout could render that checkout's YAML
instead of the installed content.

**Recommendation:** validate loaded items against `content/items.schema.json`
at runtime, or require `--content DIR` instead of an implicit fallback.
**Status:** fixed. T-11 made the wheel ship `content/`, `templates/` and
`translations/` under `cra_kit/resources/`, and `_resource_dir` now prefers
them over the working directory. `_load_obligations` validates every item with
the `ObligationItem` pydantic model (the runtime mirror of the content schema,
including the official-URL pattern) and re-checks the parsed `source_url` host.
`generate` and `sources` also accept an explicit `--content DIR` override.

### 2. Low: CI actions are referenced by tag, not commit SHA

`.github/workflows/ci.yml` uses `actions/checkout@v4` and
`actions/setup-python@v5`. A moved tag is a supply-chain risk.

**Recommendation:** pin both actions to full commit SHAs and let Dependabot
update them.
**Status:** fixed — both actions are pinned to commit SHAs in `ci.yml`.

### 3. Low: dependencies have lower bounds only

`pyproject.toml` uses `typer>=0.12`, `pydantic>=2.6`, `PyYAML>=6.0`. An install
can pick up an untested future major version.

**Recommendation:** add upper bounds or a lock file for CI.
**Status:** fixed — upper bounds added in `pyproject.toml`.

### 4. Informational: the network guard is a guardrail, not a sandbox

The CLI patches socket functions at runtime. Code that deliberately restores
them could bypass the guard. This is acceptable for a local tool with no data
to exfiltrate, but do not treat it as a security boundary.

**Recommendation:** keep it as a safety net; do not rely on it against
malicious code.

### 5. Informational: `SECURITY.md` had no real contact

The private disclosure path was a placeholder.

**Recommendation:** add a maintainer address or GitHub Security Advisory link.
**Status:** fixed - GitHub private vulnerability reporting is enabled and
`SECURITY.md` points to
https://github.com/nigamelastic/cra-kit/security/advisories/new. Replace it
with a monitored email if the maintainer prefers.

## Positive controls kept for contributors

- Every pull request runs lint, format, strict typing and the full test suite.
- CodeQL static analysis and dependency review run on pull requests.
- Branch tests for every questionnaire path, with 100% branch coverage.
- A socket guard in `tests/conftest.py` that fails any network attempt.
- Official-host allowlists and schema validation for all obligation content.
- Banned-language checks on content, generated output, and translations.
- Mandatory disclaimer in every generated Markdown file.
- Human sign-off gates for content and translations.

## Re-running the audit

```bash
.venv/bin/pip-audit
grep -RnE 'subprocess|os\.system|eval\(|exec\(|pickle|yaml\.load\(' src
PYTHONPATH=src .venv/bin/pytest
```
