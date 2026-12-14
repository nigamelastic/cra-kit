# Audit (2026-12-13)

**Scope:** the whole repository (code, tests, content, translations, packaging,
CI, docs, wiki mirror, licensing, GitHub settings) and its public artifacts.

**Method:** automated checks (`pytest` with branch coverage, `ruff`, `mypy
--strict`, `pip-audit`, wheel and sdist builds, installed-wheel smoke test,
link scan, secret scan, schema validation) plus a manual read of every source
module, workflow and governance document. No network was used by the tool
itself; I only opened official links and the live site to confirm they resolve.

This is an internal engineering review, not a third-party certification or
legal review. Nothing here says a user is compliant.

## Result

No high or medium severity issues. The findings below were small defects or
stale documentation; all are fixed except the human-only gates.

## Automated checks

| Check | Result |
|---|---|
| `pytest` | 650 passed, no network |
| Branch coverage | 100% on every module (follow-up on 2026-12-14 covered the remaining error paths; it was 95% at audit time) |
| `ruff check` / `ruff format --check` | pass |
| `mypy --strict src` | pass (7 modules) |
| `pip-audit` | no known vulnerabilities in dependencies |
| Wheel | builds; contains `content/`, `templates/` and `translations/` under `cra_kit/resources/` |
| sdist | builds; contains source, content, translations, licenses and docs |
| Installed-wheel smoke test | `assess` → `generate` → `status` → `check` → `report` outside a checkout |
| Python versions | 3.12 (CI) plus 3.13 and 3.14 (compat matrix) |
| Secret scan | no keys, tokens or private keys in files or history |
| Dangerous calls | no `eval`, `exec`, `subprocess`, `os.system`, `pickle` or `yaml.load`; only socket patching for the network guard |
| Content schema | every item valid; 23 English items and 23 in each translation, same IDs, URLs and `applies_when` |
| Official sources | all obligation URLs are HTTPS on `europa.eu`; both ledger URLs resolve |

## Findings and fixes

| # | Area | Finding | Status |
|---|---|---|---|
| 1 | Docs | `GOVERNANCE.md` linked `../MAINTAINERS.md`, `../AGENTS.md` and `../SECURITY.md`, which point outside the repository | fixed |
| 2 | GitHub | `.github/ISSUE_TEMPLATE/config.yml` still contained the literal `OWNER` placeholder | fixed |
| 3 | Security | `SECURITY.md` had a placeholder instead of a private channel | fixed: GitHub private vulnerability reporting is enabled and linked |
| 4 | Community | `CODE_OF_CONDUCT.md` contained `[INSERT CONTACT METHOD]` | fixed: private maintainer report form |
| 5 | Packaging | No project URLs or classifiers; legacy license table | fixed: PEP 639 license expression, URLs, classifiers |
| 6 | CI | Every branch push ran the full CI a second time next to its pull request | fixed: push runs are limited to `main` |
| 7 | Accessibility | Dark-mode status pills had 2.4–3.4:1 contrast (white on bright colors) | fixed: dark ink in dark mode, 5.6–7.8:1; light `not_applicable` darkened |
| 8 | Docs | `SPEC.md` named an old template file, the wrong location for the banned-phrase list, and an incomplete CLI/dependency section | fixed |
| 9 | Docs | Branching docs said only `checks` is required and used a different branch prefix | fixed |
| 10 | Docs | README structure omitted `report.py`; the changelog command list was incomplete | fixed |
| 11 | GitHub | Homepage unset; vulnerability alerts, Dependabot security updates and private reporting disabled | fixed |
| 12 | Git | Two merged Dependabot branches left on the remote | deleted |
| 13 | GitHub | Pages deployment was queued for minutes and then failed with "Deployment failed, try again later"; the build job succeeded and the live site stayed at HTTP 200 | GitHub-side infrastructure; resolved on the next deployment (Pages now reports `built`) |

## What is healthy

- **Local-only:** no server, accounts, telemetry or uploads. Every command and
  every test blocks sockets.
- **No verdicts:** the three outcomes are the only ones; banned phrases are
  checked in content, translations, templates and generated output.
- **Sources:** every obligation has an official EU URL, and loaded items are
  validated at runtime.
- **Privacy:** generated files use `0600` where supported; no personal data is
  collected or stored.
- **Supply chain:** actions pinned to commit SHAs, least-privilege workflow
  permissions, CodeQL, Dependabot, secret scanning with push protection.
- **Branch protection:** pull request required, `checks` and `wheel` required,
  strict up-to-date, no force pushes or deletions, conversation resolution.
- **Licensing:** Apache-2.0 code, CC-BY-4.0 content, and notices for Archify,
  JetBrains Mono and Simple Icons in the generated diagrams.
- **Docs:** relative links were checked; the only unresolved ones are
  wiki-style page links inside `docs/wiki/` mirrors, which resolve on the wiki
  by design.

## Informational notes

1. **The network guard is a guardrail, not a sandbox.** It patches socket
   functions at runtime; deliberately malicious code inside the process could
   restore them. The tool has no data to exfiltrate and makes no network calls.
2. **Error-path coverage.** `cli.py` and `report.py` were at 93% during the
   audit; the uncovered unreadable-file and malformed-input branches were
   tested on 2026-12-14 and all modules are now at 100%.
3. **Pages deployment failed temporarily.** On 2026-12-13 the Pages deploy
   job sat in `deployment_queued` and then failed with "Deployment failed, try
   again later" (also on retry), while the build job and the live site (HTTP
   200) were fine. The next deployment succeeded and the Pages API now reports
   `built`. Nothing in the repository needed to change.
4. **Version 0.1.0 is not released.** There is no tag yet; `CHANGELOG.md`
   marks it `TBD`.

## What still needs a human

1. Sign `docs/content-review.md` after reviewing the English obligations.
2. Sign `translations/es/review.md`, `translations/fr/review.md` and
   `translations/de/review.md`; confirm that legal meaning is preserved.
3. Run the pilot in `docs/pilot-notes.md` with a small-organization tester.
4. Optionally replace the GitHub advisory link with a monitored email address
   in `SECURITY.md` and `CODE_OF_CONDUCT.md`.
5. Tag and publish `0.1.0` once the reviews are signed (see
   `docs/release-process.md`).

---

This is guidance, not legal advice. Verify with official sources and, if
needed, a qualified professional.
