# 0006: Single `main` branch

- **Status:** accepted
- **Date:** 2026-12-08
- **Supersedes:** [0005](0005-main-dev-branch-model.md)

## Context

ADR 0005 introduced `dev` as an integration branch. In practice the project is
maintainer-led and small, contributors expect `main` to be the only long-lived
branch, and the extra branch added a merge step without adding safety: PRs and
required CI checks already protect `main`.

## Decision

- `main` is the only long-lived branch and the default branch.
- Every change uses a short-lived branch and a pull request into `main`.
- Every PR must pass the required `checks` workflow before merging.
- Releases are tags on `main`.
- The `dev` branch is deleted.

## Consequences

- Simpler mental model and fewer merge steps.
- Contributors always target `main`, matching most GitHub projects.
- `main` must stay green: required checks and PR review carry that burden.
- ADR 0005 is superseded and kept for history.
