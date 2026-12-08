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
- CLI: `assess`, `generate`, `status`, `sources`, and `generate --language`.
- English glossary, a fictional worked example, and ES/FR/DE translations.
- Content JSON schema and an official-source ledger.
- Architecture and applicability diagrams.
- CI with linting, strict typing, branch coverage and a socket guard.
- Contributor docs: CONTRIBUTING, CODE OF CONDUCT, SECURITY, GOVERNANCE,
  MAINTAINERS, ADRs, issue and PR templates, Dependabot.

### Security

- No network access, no data collection; generated files use `0o600`.
- First internal audit recorded in `docs/security-audit.md`.

## [0.1.0] - TBD

First tagged release. Not published yet: content and translations still need
human sign-off.
