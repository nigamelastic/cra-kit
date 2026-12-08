# Project management

This page mirrors how we run the project on GitHub. It follows the common
open-source pattern: issues for everything, labels for routing, milestones for
planning, and a written decision record for anything hard to reverse.

## Issues

Every change starts as an issue, unless it is a one-line typo fix.

- Use the bug, content-correction or feature templates.
- Security reports never go to the public tracker; see
  [SECURITY.md](../SECURITY.md).
- An issue is **ready** when it has a clear goal, acceptance criteria and a
  scope. A task card in [TASKS.md](../TASKS.md) is already in that shape.
- An issue is **done** when the code is merged, the tests pass, the docs are
  updated, and (for content) a human has signed off.

## Labels

| Group | Labels |
|---|---|
| Type | `type: bug`, `type: feature`, `type: content`, `type: docs`, `type: security` |
| Area | `area: questionnaire`, `area: generators`, `area: cli`, `area: content`, `area: translations`, `area: ci` |
| Status | `status: needs triage`, `status: blocked`, `status: needs human review`, `status: ready` |
| Priority | `priority: high`, `priority: medium`, `priority: low` |
| Welcome | `good first issue`, `help wanted` |

## Milestones

Milestones follow the roadmap: `M0 Foundation`, `M1 Obligations`,
`M2 Generators`, `M3 Plain language`, `M4 CLI and pilot`, `M5 Translations`.
Every task card belongs to one milestone.

## Triage

A maintainer triages new issues within one week:

1. Reproduce or clarify.
2. Add type, area and priority labels.
3. Attach a milestone or close with a reason.
4. Mark `good first issue` when the scope is small and documented.

## Decision records

Architecture and process decisions live in [adr/](adr/README.md). Open an ADR
when a choice is hard to reverse, changes a public contract, or would otherwise
be re-litigated in every PR.

## Definition of done

- Acceptance criteria met and tests pass.
- `ruff`, format check, `mypy --strict` and `pytest` pass.
- No legal-advice or verdict language.
- Every obligation has an official source link.
- Docs and changelog updated.
- Task card moved to `[review]`, then `[done]` after human review.
