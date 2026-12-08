# Architecture decision records

An ADR records a decision that is hard to reverse, changes a public contract,
or would otherwise be argued again in every pull request. We use the lightweight
format from Michael Nygard: context, decision, consequences, status.

## Index

| ADR | Title | Status |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | accepted |
| [0002](0002-local-first-python-cli.md) | Local-first Python CLI | accepted |
| [0003](0003-content-as-data-with-official-sources.md) | Content as data with official sources | accepted |
| [0004](0004-three-scope-outcomes-never-a-verdict.md) | Three scope outcomes, never a verdict | accepted |
| [0005](0005-main-dev-branch-model.md) | `main` + `dev` branch model | superseded by 0006 |
| [0006](0006-single-main-branch.md) | Single `main` branch | accepted |

## Adding one

1. Copy the newest file to `NNNN-short-title.md`.
2. Fill in context, decision and consequences.
3. Open a PR. Lazy consensus applies; a maintainer sets the status to
   `accepted` or `rejected`.
4. Never edit an accepted ADR's decision. Supersede it with a new one.
