# Branching strategy

We use a single long-lived branch: `main`. Every change is a short-lived branch
and a pull request.

```
task/T-04-obligations ─┐
docs/wiki-pages ──────┤──► pull request ──► main ──► tag vX.Y.Z
fix/cli-exit-code ────┘
hotfix/security ──────┘
```

## The one long-lived branch

| Branch | Purpose | Rules |
|---|---|---|
| `main` | Stable, released code and the default branch | PR only, CI must pass, tagged for releases |

There is no `dev` branch. A change is ready when its pull request passes CI and
has been reviewed, and it merges straight into `main`.

## Short-lived branches

| Prefix | Use |
|---|---|
| `task/T-0X-short-name` | A card from [TASKS.md](../TASKS.md) (required for roadmap work) |
| `feature/short-name` | A new capability without a task card yet |
| `fix/short-name` | A bug fix |
| `content/short-name` | Obligation, template or translation content |
| `docs/short-name` | Documentation only |
| `chore/short-name` | Tooling, dependencies, CI |
| `hotfix/short-name` | Urgent fix |

## Pull requests

- Every branch opens a PR **into `main`**.
- Every PR runs the automated checks in `.github/workflows/` (lint, format,
  strict typing, tests with branch coverage, and a socket guard). The required
  checks on `main` are `checks` and `wheel`.
- Squash merge is the default, so `main` has one commit per change. Delete the
  branch after merging.
- A release is a tag on `main`, not a separate branch.

## Commit messages

Prefix with the task ID or type, keep the subject under 72 characters:

```
T-04: map manufacturer obligations
docs: explain the release checklist
fix: return exit code 2 when content is missing
```

## Protected branch

`main` requires a pull request and passing `checks` and `wheel` runs. No direct pushes, no
force pushes. Maintainers can bypass in an emergency, and the reason must be
recorded in an issue or ADR afterwards.
