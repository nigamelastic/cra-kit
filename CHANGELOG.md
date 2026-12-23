# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Question-based applicability engine with three outcomes and official sources.
- Obligation content for manufacturer, distributor, importer and non-commercial
  roles, each item linked to EUR-Lex.
- Checklist, `status.json` and source-list generators.
- Vulnerability-handling, incident-report and evidence-log templates.
- CLI: `assess`, `generate`, `status`, `sources`, `check` and `report`,
  with `--json` wherever it helps, plus `generate --language`.
- English glossary, a fictional worked example, and ES/FR/DE translations.
- Content JSON schema and an official-source ledger.
- Architecture and applicability diagrams.
- CI with linting, strict typing, branch coverage, a socket guard, pip-audit,
  CodeQL and a wheel-install job that runs the CLI outside the checkout.
- Content, templates and translations are packaged with the wheel, and loaded
  obligation sources must be official EU URLs.
- Obligation items are validated at runtime against the documented content
  shape (`ObligationItem`), mirroring `content/items.schema.json`.
- `generate` and `sources` accept `--content DIR` to use a local content
  folder instead of the bundled English one.
- `check DIR` scans generated documents for a missing disclaimer or verdict
  language, with `--json` output.
- `generate --json` prints the scope, language, written files, matching item
  count and disclaimer.
- `generate --templates DIR` uses a local templates folder.
- `report DIR` writes a static, self-contained HTML page with the scope,
  status counts, every checklist item and its official sources.
- `--version` flag on the CLI.
- Live interactive diagrams on GitHub Pages.
- Contributor docs: CONTRIBUTING, CODE OF CONDUCT, SECURITY, GOVERNANCE,
  MAINTAINERS, ADRs, issue and PR templates, Dependabot.

### Security

- No network access, no data collection; generated files use `0o600`.
- Network guards block TCP, UDP sends and DNS lookups in tests and CLI commands.
- Source URLs are validated as strict official EU HTTPS URLs across the
  schema, runtime model, source ledger and generators.
- Generated files and reports are written with owner-only permissions without
  following symlink targets; unreadable local content fails with exit code 2.
- HTML reports set a restrictive CSP and no-referrer policy and only link
  official EU sources.
- Workflows drop persisted git credentials, set timeouts and concurrency
  cancellation; Dependabot groups CodeQL action steps and uses a 7-day cooldown.
- Internal audits recorded in `docs/security-audit.md` and
  `docs/audit-2026-12-13.md`.

## [0.1.0] - TBD

First tagged release. Not published yet: content and translations still need
human sign-off.
