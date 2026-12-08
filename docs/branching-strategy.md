# Branching strategy

We use a two-branch model: `main` is what users get, `dev` is where work lands.

```
task/T-04-obligations ─┐
docs/wiki-pages ──────┤──► dev ──► release PR ──► main ──► tag vX.Y.Z
fix/cli-exit-code ────┘                     ▲
hotfix/security ────────────────────────────┘
```

## Long-lived branches

| Branch | Purpose | Rules |
|---|---|---|
| `main` | Stable, released code | PR only, CI must pass, tagged for releases |
| `dev` | Integration of finished work | PR only, CI must pass |

## Short-lived branches

| Prefix | Use |
|---|---|
| `task/T-0X-short-name` | A card from [TASKS.md](../TASKS.md) (required for roadmap work) |
| `feat/short-name` | A new capability without a task card yet |
| `fix/short-name` | A bug fix |
| `content/short-name` | Obligation, template or translation content |
| `docs/short-name` | Documentation only |
| `chore/short-name` | Tooling, dependencies, CI |
| `hotfix/short-name` | Urgent fix branched from `main` |

## Pull requests

- Feature, content, docs and chore branches open PRs **into `dev`**.
- `dev` opens a **release PR into `main`**. That PR is the release note.
- A `hotfix/*` opens a PR into `main`, then is back-merged into `dev`.
- Use squash merge for ordinary PRs and a merge commit for `dev` → `main`, so
  each release is one visible point in history.
- Delete the branch after merging.

## Commit messages

Prefix with the task ID or type, keep the subject under 72 characters:

```
T-04: map manufacturer obligations
docs: explain the release checklist
fix: return exit code 2 when content is missing
```

## Protected branches

`main` and `dev` require a pull request and a passing CI check. No direct
pushes, no force pushes. Maintainers can bypass in an emergency, and the reason
must be recorded in an issue or ADR afterwards.
