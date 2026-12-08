# 0001: Record architecture decisions

- **Status:** accepted
- **Date:** 2026-12-08

## Context

The project makes several choices that contributors will question: no network,
no verdicts, YAML content, a `main`/`dev` split. Re-explaining them in every PR
wastes review time and lets decisions drift.

## Decision

Every hard-to-reverse or contract-changing decision gets a short ADR in
`docs/adr/`. ADRs are numbered, immutable once accepted, and superseded by a
newer record instead of edited.

## Consequences

- Reviewers can point to a record instead of re-arguing.
- The history of *why* survives maintainer changes.
- Writing one is a small cost, so we only require it for decisions that matter.
