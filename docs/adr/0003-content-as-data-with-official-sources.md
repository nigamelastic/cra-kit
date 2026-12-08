# 0003: Content as data with official sources

- **Status:** accepted
- **Date:** 2026-12-08

## Context

Obligation text changes with the regulation and with translations. Embedding it
in Python would mix legal content with code, make review hard, and invite
invented wording.

## Decision

Obligations live as YAML under `content/obligations/` (and
`translations/<lang>/obligations/`), validated by a JSON schema. Every item has
`id`, `title`, `plain`, `action`, `source_url` and `applies_when`. Source URLs
must be official EU hosts. Generators only render data; they never invent it.
Dates must be flagged "verify current status in the official text".

## Consequences

- Translators can work without touching code.
- A schema test catches missing or unofficial sources.
- The tool is only as good as the reviewed content, so human sign-off is a
  required gate.
