# Security audit

**Date:** 2026-12-23 (supersedes the 2026-12-08 audit; the broader repository
review is in [audit-2026-12-13.md](audit-2026-12-13.md)).
**Scope:** `src/cra_kit/`, `tests/`, content and templates, dependency set,
GitHub Actions workflows, Dependabot configuration, repository security
settings and public artifacts.
**Method:** manual source review, pattern search for dangerous calls, static
analysis (`ruff`, `mypy --strict`, `bandit`, `zizmor`), secret scan, dependency
audit (`pip-audit`), `pytest` with branch coverage, and GitHub API checks for
alerts, branch protection, Actions permissions and security settings.

This audit is an internal engineering review. It is not a third-party
penetration test or certification. Re-run it when dependencies or code change.

## Summary

No high or medium severity vulnerabilities were found in the application code.
One operational supply-chain defect was found in the new Dependabot pull
requests: all three CodeQL action bumps failed because CodeQL requires `init`,
`autobuild` and `analyze` to use the same version. None of those three pull
requests can be merged on its own. They were superseded by one combined update
to v4.39.7, and Dependabot now groups `github/codeql-action` updates into one
pull request.

Defense-in-depth findings in input validation, file writing, the local network
guard, report rendering and CI were fixed in the same audit. Remaining notes
are informational or human review items.

## Automated checks

| Check | Result |
|---|---|
| `pytest` | pass, 100% statement and branch coverage on every module |
| `ruff check` / `ruff format --check` | pass |
| `mypy --strict src` | pass |
| `bandit -r src` | no issues identified |
| `zizmor .github/workflows .github/dependabot.yml` | no actionable findings after the fixes below |
| `pip-audit --timeout 60` | no known vulnerabilities in the installed dependency set |
| `detect-secrets scan --all-files` | no credentials found; only commit hashes and cache tags flagged |
| GitHub secret scanning alerts | none open |
| GitHub code scanning (CodeQL) alerts | none open |
| GitHub Dependabot alerts | none open |
| Release tags / published releases | none; version 0.1.0 is not released |
| Danger search | no `eval`, `exec`, `subprocess`, `os.system`, `pickle` or unsafe YAML load in `src/` |
| Official source hosts | every obligation URL is HTTPS on `europa.eu`; runtime, schema, ledger and generator checks agree |
| Public docs artifacts | static diagram pages have no external scripts/styles and no `innerHTML`, `eval`, `fetch` or `sendBeacon` sinks |

## Findings and fixes

### 1. Low: Dependabot opened three separate CodeQL PRs that all fail

PRs #48, #49 and #50 each bumped one CodeQL step (`autobuild`, `init`,
`analyze`) from 4.39.6 to 4.39.7. The `codeql` check failed with:

> Loaded a configuration file for version '4.39.6', but running version '4.39.7'.
> All steps in a workflow that use `github/codeql-action` must use the same version.

**Status:** fixed. `.github/workflows/security.yml` now pins all three steps to
v4.39.7 (`536ab0cf61cdc964bbc218ac93b5274e7c297b2c`), and
`.github/dependabot.yml` groups `github/codeql-action*` updates so future
bumps move together. The three split PRs are superseded and closed. A
7-day Dependabot cooldown was also added for version updates (security updates
are not delayed).

### 2. Low: source URL validation allowed whitespace and line breaks

The schema and Pydantic pattern checked only the start of the URL. A value
such as `https://europa.eu/\nhttps://example.com` passed validation and could
inject extra Markdown lines into generated checklists or source files when
untrusted content was loaded with `--content`. Runtime validation also did
not check URLs read from a custom `sources.md` ledger.

**Status:** fixed. A single strict pattern in `constants.py` (mirrored in
`content/items.schema.json` and `content/schema.yaml`) rejects whitespace,
angle brackets and trailing-input tricks. `ObligationItem` validates with the
same helper, `cli.sources` validates ledger URLs and refuses non-official
entries, generators refuse to render non-official links, and the HTML report
only links official EU URLs.

### 3. Low: generated files could follow symlink targets

`write_bundle`, template copying and `report` wrote through `Path.open` or
`shutil.copyfile` and only changed permissions after writing. A pre-existing
symlink in a shared output directory could redirect a write to another file,
and there was a short window with default permissions.

**Status:** fixed. `generators.write_private_bytes` / `write_private_text`
refuse symlinks, open with `O_NOFOLLOW` where available, create with mode
`0o600` and apply `fchmod(0o600)` before writing. Template copying and report
writing use the same helper. Malformed YAML, unreadable templates and ledger
read errors now return exit code 2 instead of a traceback.

### 4. Low: network guard missed UDP sends and DNS lookups

`_no_network` and the pytest fixture patched TCP connect paths and
`getaddrinfo`, but not `sendto`, `sendmsg`, `send`, `sendall` or
`gethostbyname*`/`getnameinfo`. The product still makes no network calls, but
the guard was incomplete as a guardrail.

**Status:** fixed. Both guards now block those socket operations as well, and
tests cover UDP `sendto` and DNS lookup attempts (exit code 3).

### 5. Low: HTML report defense-in-depth

`render_report` inserted `ReportItem.status` into a CSS class without
checking it (CLI paths sanitized it, direct library callers were not checked),
and any HTTPS URL became a link even if it was not on an official host. The
page also had no CSP or referrer policy.

**Status:** fixed. Status is limited to known values or `unknown`, links are
restricted to official EU HTTPS URLs, and the page includes a restrictive
`Content-Security-Policy` (`default-src 'none'`) and
`referrer: no-referrer`. All text remains HTML-escaped.

### 6. Low: GitHub Actions credential persistence and workflow hardening

`actions/checkout` persisted the job token in `.git/config` by default
(`artipacked` finding in `zizmor`). Workflows also lacked timeouts and
concurrency cancellation, and the CodeQL job's write permission had no
explanatory comment.

**Status:** fixed. All checkout steps set `persist-credentials: false`, jobs
have 15-minute timeouts, workflows cancel superseded non-main runs, and the
`security-events: write` permission is documented. Repository settings now
require SHA-pinned actions (`sha_pinning_required`), require the `codeql` check
in addition to `checks` and `wheel`, and delete merged branches.

### 7. Informational: repository settings and residual risks

- The network guard is a guardrail, not a sandbox: deliberately malicious
  in-process code could bypass Python socket patching. The tool has no data to
  exfiltrate and makes no network calls.
- Branch protection still allows administrator bypass (sole maintainer) and
  does not require a second reviewer. Enable `enforce_admins` or add a reviewer
  when the project has more maintainers.
- GitHub secret scanning is enabled with push protection, but the optional
  validity checks and non-provider patterns could not be enabled through the
  repository API from this session; enable them in repository settings when
  available.
- Content and translation review gates remain human-only and are tracked in
  `docs/content-review.md` and `translations/*/review.md`. This audit does not
  sign them.

## Positive controls kept for contributors

- Every pull request runs lint, format, strict typing, `pip-audit`, the full
  test suite and the wheel smoke test; CodeQL runs on push, pull request and
  weekly schedule.
- Branch tests cover every questionnaire path with 100% branch coverage.
- Both test and CLI socket guards cover TCP, UDP and DNS paths.
- Official-host allowlists and schema validation cover content, ledger and
  generated output; generated files use `0600` and symlink-safe writes.
- Banned-language checks cover content, generated output and translations.
- Mandatory disclaimer in every generated Markdown file; HTML report has a
  restrictive CSP and only official source links.
- Actions are pinned to commit SHAs and repository-level SHA pinning is
  enforced; Dependabot runs weekly with a cooldown and CodeQL grouping.
- Human sign-off gates for content and translations.

## Re-running the audit

```bash
.venv/bin/pip-audit --timeout 60
uvx bandit -r src
uvx zizmor .github/workflows .github/dependabot.yml
uvx detect-secrets scan --all-files
grep -RnE 'subprocess|os\.system|eval\(|exec\(|pickle|yaml\.load\(' src
PYTHONPATH=src .venv/bin/pytest
```
