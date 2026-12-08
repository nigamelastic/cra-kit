# Contributing to cra-kit

Thanks for helping. This project gives plain-language guidance about the EU
Cyber Resilience Act (CRA). It never gives legal advice and never tells anyone
they are compliant.

Before you start, read [AGENTS.md](AGENTS.md). It is authoritative if anything
here conflicts with it.

## Ground rules

1. **No legal advice and no verdicts.** The tool may output "likely in scope",
   "likely out of scope", or "needs more information" — never "you are
   compliant", "certified", or "legally exempt".
2. **Cite official sources.** Every obligation item needs an HTTPS URL on an
   official EU host (EUR-Lex, data.europa.eu, or a europa.eu site). Blogs, news
   articles, and vendor pages are not sources for obligations.
3. **Verify dates.** If you write a date, link the official text and add
   "verify current status in the official text". Do not write a deadline from
   memory.
4. **Plain language.** Keep sentences short. Define jargon inline.
5. **Local only.** No telemetry, no accounts, no uploads, no network calls in
   normal code paths or tests.
6. **Human review for content.** Content changes need a human reviewer even
   when all tests pass.

## Set up

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

Run the checks before every commit:

```bash
.venv/bin/ruff check src tests
.venv/bin/ruff format --check src tests
.venv/bin/mypy --strict src
PYTHONPATH=src .venv/bin/pytest
```

The tests fail if code tries to open a network connection. That is deliberate.

## Claim a task

Tasks live in [TASKS.md](TASKS.md). Claim one card, announce the ID, and use a
branch named `task/T-0X-short-name`. Touch only the files the task lists.

Open your pull request **into `dev`**, not `main`. See
[docs/branching-strategy.md](docs/branching-strategy.md) for the full model.

Commit messages start with the task ID, for example:

```
T-04: map manufacturer obligations
```

Releases go from `dev` to `main`; the process is in
[docs/release-process.md](docs/release-process.md). Project conventions,
labels and decision records are in
[docs/project-management.md](docs/project-management.md),
[GOVERNANCE.md](GOVERNANCE.md) and [docs/adr/](docs/adr/README.md).

## Content changes

- Follow the item schema in `content/items.schema.json`.
- Keep `id`, `source_url`, and `applies_when` stable. Translators depend on them.
- For non-commercial questions, show conditions to verify. Never declare an
  exemption.
- Add your review notes to [docs/content-review.md](docs/content-review.md) and
  leave the sign-off table unsigned until a human reviews it.

## Translations

See [translations/README.md](translations/README.md). Translate only `title`,
`plain`, and `action`. Keep IDs, sources, and applicability values identical to
English. If a phrase cannot be translated without changing legal meaning, flag
it instead of guessing.

## Pull requests

Use the pull request template. A good PR:

- names the task ID;
- says what changed and why;
- lists the checks you ran;
- updates the task status to `[review]` (a maintainer marks it `[done]`);
- keeps generated diagrams and unrelated files out of the diff.

## Reporting bugs and security issues

- Ordinary bugs: open an issue with the template.
- Security problems: **do not open a public issue.** Follow
  [SECURITY.md](SECURITY.md).

## Code of conduct

By participating you agree to follow the
[Code of Conduct](CODE_OF_CONDUCT.md).

## License

Code is licensed under Apache-2.0 ([LICENSE](LICENSE)). Content is licensed
under CC-BY-4.0 with attribution ([LICENSE-CONTENT](LICENSE-CONTENT)).
By contributing, you agree your work is published under those terms.
