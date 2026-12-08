# 0005: `main` + `dev` branch model

- **Status:** superseded by [0006](0006-single-main-branch.md)
- **Date:** 2026-12-08

## Context

Early work went straight to `main`. With outside contributors, unreviewed work
should not reach the branch users install from, but we also do not want a
release branch per version or a long-lived branch per feature.

## Decision

- `main` holds stable, released code. Only release PRs and hotfixes merge there.
- `dev` is the integration branch and the target for ordinary PRs.
- Work happens on short-lived branches (`task/`, `feat/`, `fix/`, `content/`,
  `docs/`, `chore/`, `hotfix/`) that are deleted after merge.
- Both branches require a PR and passing CI. Releases are tagged on `main`.

## Consequences

- Contributors always have a safe integration target.
- Maintainers must keep `dev` green and back-merge `main` after hotfixes.
- One extra merge step per release, in exchange for a clean stable history.
