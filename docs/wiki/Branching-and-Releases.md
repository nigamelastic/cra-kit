# Branching and releases

Full detail: https://github.com/nigamelastic/cra-kit/blob/main/docs/branching-strategy.md

```
task/* ─┐
docs/* ─┤──► dev ──► release PR ──► main ──► tag vX.Y.Z
fix/* ──┘                  ▲
hotfix/* ──────────────────┘
```

- `main`: stable, released, tagged. PR only.
- `dev`: integration branch. PR only, target for ordinary work.
- Short-lived branches are deleted after merge.
- Squash merge for ordinary PRs; merge commit for `dev` → `main`.

Releases follow Semantic Versioning and Keep a Changelog. The checklist lives
in https://github.com/nigamelastic/cra-kit/blob/main/docs/release-process.md
and the history in `CHANGELOG.md`.
