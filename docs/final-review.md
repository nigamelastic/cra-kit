# Final review against AGENTS.md §5 and §6

This page records the automated part of the definition of done. It is **not** a
human sign-off. Content still needs the review recorded in
[content-review.md](content-review.md) and in each `translations/<lang>/review.md`.

## Automated checks (run on `main`)

| Check | Result |
|---|---|
| `ruff check src tests` | pass |
| `ruff format --check src tests` | pass |
| `mypy --strict src` | pass |
| `pytest -q` (no network; socket guard active) | pass (full suite, 650 tests) |
| Branch coverage on `questionnaire.py` | 100% (required ≥90%) |
| Branch coverage on `generators.py` | 100% |
| Branch coverage overall | 100% (all seven modules) |
| `cra-kit --help` / `python -m cra_kit.cli --help` | six commands load |
| Real fictional run: `assess` → `generate` → `status` → `check` → `report` | 6 files, 8 filtered items, status edit reflected, HTML report written |

## §5 non-negotiable rules

| Rule | Status | Evidence |
|---|---|---|
| No legal advice; disclaimer in every generated document | automated | `constants.py`, generator and template tests |
| Cite the source for every obligation | automated | `tests/test_obligations.py`, `content/sources.md` |
| Dates verified and labelled | automated + human | `verify_date` field; no dates asserted in `plain`/`action` |
| No "compliant" verdict | automated | `BANNED_PHRASES`, language tests on generated output |
| No data collection | automated | socket guard; no accounts, uploads or telemetry |
| Plain language | automated + human | `tests/test_plain_language.py`, glossary, human review pending |
| Human review for content | **pending** | unsigned sign-off tables |

## §6 definition of done

- [x] Task acceptance criteria met for the implemented tasks.
- [x] Tests pass; branch coverage targets met.
- [x] `ruff`, format check, `mypy --strict`, `pytest` pass.
- [x] No legal-advice or "compliant" language in generated output (automated scan).
- [x] Every obligation has an official source link.
- [x] Disclaimer present in all generated output.
- [ ] Status moved to `[done]` — **blocked on human content review**.

## Open items for a human reviewer

1. Sign `docs/content-review.md`. Confirm the topic-to-article mapping: T-04
   could not verify article numbers from EUR-Lex, so no article number is
   asserted anywhere. This is deliberate, not an omission.
2. Sign `translations/es/review.md`, `translations/fr/review.md`, and
   `translations/de/review.md`. Confirm legal meaning is preserved.
3. Complete `docs/pilot-notes.md` with a real small-organization tester. No pilot
   has happened yet; the file is a blank template.
4. ~~Add a maintainer security contact to `SECURITY.md`.~~ Done: GitHub
   private vulnerability reporting is enabled and linked.
5. The `--language` option for `generate` is implemented (`en`, `es`, `fr`,
   `de`). Questionnaire output remains English. Translations still need sign-off.
6. The remaining [security-audit.md](security-audit.md) notes are
   informational. Runtime content validation, CI action pinning, dependency
   upper bounds and the private reporting channel are done.

All three translations (ES/FR/DE) are merged into `main` with item
IDs and source URLs identical to English. Their review files remain unsigned.

Nothing in this project tells a user they are compliant. Verify all official
sources and, if needed, a qualified professional.
