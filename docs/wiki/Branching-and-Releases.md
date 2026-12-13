# Branching and releases

Full detail: https://github.com/nigamelastic/cra-kit/blob/main/docs/branching-strategy.md

```
task/* ─┐
docs/* ─┤──► pull request ──► main ──► tag vX.Y.Z
fix/* ──┘
```

- `main` is the only long-lived branch and the default branch. PR only.
- Every change uses a short-lived branch and a PR into `main`.
- Every PR must pass the required `checks` and `wheel` workflows: lint,
  format, strict typing, tests with branch coverage and a socket guard, plus
  the installed-wheel smoke test.
- Squash merge; delete the branch after merging.
- Releases are tags on `main`, following Semantic Versioning and Keep a
  Changelog. See
  https://github.com/nigamelastic/cra-kit/blob/main/docs/release-process.md
  and `CHANGELOG.md`.
