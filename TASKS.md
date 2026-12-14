# TASKS.md — cra-kit

Claim one card. **No legal advice, no verdict language, every obligation sourced.** Status: `[planned]` → `[in progress]` → `[review]` → `[done]`.

---

## T-01 — Bootstrap, CI, disclaimer test `[review]`

**Steps**
1. `pyproject.toml`: Python ≥3.12, typer, pydantic v2, PyYAML; dev extras pytest, ruff, mypy.
2. CI: ruff, format check, mypy, pytest (with branch coverage), socket guard.
3. `tests/conftest.py`: socket guard + `DISCLAIMER` constant imported from `src/cra_kit/constants.py`.
4. `constants.py`: exact disclaimer text from AGENTS.md §5 and `BANNED_PHRASES` list from SPEC §8.
5. `tests/test_language.py`: asserts every banned phrase is detected by the checker function and that the disclaimer contains "not legal advice".

**Acceptance criteria**
- Clean install and all checks pass.
- Banned-language checker demonstrated on a sample string.

**Files:** as listed. **Estimate:** 2 h. **Depends on:** none.

---

## T-02 — Questionnaire and branching `[review]`

**Steps**
1. `models.py`: `Answers`, `ApplicabilityResult` with `scope` enum (`likely_in_scope`, `likely_out_of_scope`, `needs_more_information`), `role`, `reasons[]`, `sources[]`.
2. `questionnaire.py`: `evaluate(answers)` implementing SPEC §5 rules exactly.
3. Default to `needs_more_information` on unknown/missing answers.
4. Tests covering all four roles and every branch, including own-branding, substantial modification, non-commercial, and no-EU-market.

**Acceptance criteria**
- Branch coverage ≥90% on `questionnaire.py`.
- No branch returns "compliant".
- Every result includes at least one reason and one source key.

**Files:** `models.py`, `questionnaire.py`, tests. **Estimate:** 4 h. **Depends on:** T-01.

---

## T-03 — Content schema and source ledger `[review]`

**Steps**
1. `content/schema.yaml`: JSON Schema for obligation items per SPEC §6.
2. `content/sources.md`: table of official sources used (EUR-Lex regulation, official EU guidance) with URLs and access dates. Each entry: title, URL, what it supports, date checked.
3. `content/items.schema.json`: machine-readable schema derived from the above.
4. `tests/test_content_schema.py`: valid item passes; item missing `source_url` fails; item with relative/non-official URL fails.

**Acceptance criteria**
- Every source URL is an official EU or EUR-Lex domain (test checks host allowlist).
- Schema rejects incomplete items.
- No blog or news URL in `sources.md`.

**Files:** `content/`. **Estimate:** 2 h. **Depends on:** T-01.

---

## T-04 — Map obligations for four roles `[review]`

**Steps**
1. Create `content/obligations/manufacturer.yaml`, `distributor.yaml`, `importer.yaml`, `non_commercial.yaml`.
2. Each item follows SPEC §6 with `plain` written in short sentences and an `action` that is concrete.
3. Cite official text for every item. Mark items containing dates with `verify_date: true`.
4. Add `docs/content-review.md` with a human review sign-off template (leave unsigned until reviewed).

**Acceptance criteria**
- 100% of items have official `source_url` and pass schema.
- Every item has `plain` and `action`.
- No legal-advice phrasing; no "exempt" verdict for non-commercial — show conditions instead.

**Files:** `content/obligations/`, `docs/`. **Estimate:** 5–8 h. **Depends on:** T-03. **Human review required before merge.**

---

## T-05 — Checklist and status generators `[review]`

**Steps**
1. `generators.py`: `generate_checklist(result, items) -> str`, `generate_status(result, items) -> dict`.
2. Filter items with `applies_when` against role and scope.
3. Prepend disclaimer to every Markdown file.
4. `status.json` uses SPEC §7 schema with `schema_version: 1`.
5. Tests for filtering correctness, disclaimer presence, and banned phrases.

**Acceptance criteria**
- Out-of-scope items never appear in the generated checklist.
- All generated text passes the banned-language checker.
- `status.json` validates.

**Files:** `generators.py`, tests. **Estimate:** 3 h. **Depends on:** T-02, T-04.

---

## T-06 — Process templates `[review]`

**Steps**
1. `templates/vulnerability-process.md`: who receives reports, how to assess, fix, document, and keep evidence — plain language, blanks for the user to fill.
2. `templates/incident-report.md`: structured fields, no legal conclusions, reminder to verify official requirements.
3. `templates/evidence-log.md`: table template for linking evidence to checklist IDs.
4. Tests assert every template starts with the disclaimer and contains no banned phrases.

**Acceptance criteria**
- Templates have fill-in blanks, not invented facts.
- Disclaimer present at top of each.
- No automatic submission mechanism anywhere.

**Files:** `templates/`, tests. **Estimate:** 2 h. **Depends on:** T-01.

---

## T-07 — Plain-language review (EN) `[review]`

**Steps**
1. Review all English content for sentences >25 words, jargon without definition, and legal boilerplate.
2. Add `translations/en.md` glossary mapping legal terms to plain explanations.
3. Add `examples/small-manufacturer.md` walking through a full fictional example.
4. Record review in `docs/content-review.md`.

**Acceptance criteria**
- No unexplained jargon remains.
- Example uses a fictional entity and no real company data.
- Reviewer sign-off recorded.

**Files:** content, translations, docs. **Estimate:** 3 h. **Depends on:** T-04, T-05. **Human review required.**

---

## T-08 — CLI and end-to-end test `[review]`

**Steps**
1. `cli.py`: `assess`, `generate`, `status`, `sources` per SPEC §9.
2. Interactive mode uses simple numbered prompts; non-interactive reads YAML.
3. `sources` prints all official URLs from generated content.
4. E2E test: answers → assess → generate → status shows progress after editing `status.json`.
5. README quickstart with a fictional example.

**Acceptance criteria**
- E2E passes from clean checkout.
- No verdict language in any CLI output.
- Socket guard passes.

**Files:** `cli.py`, tests, README. **Estimate:** 3 h. **Depends on:** T-02, T-05, T-06.

---

## T-09 — Translation (claim one language per card) `[review]`

**Steps**
1. Translate `content/obligations/*.yaml` `plain`, `action`, `title` fields and templates into the target language.
2. Keep `id`, `source_url`, `applies_when` unchanged.
3. Translate the disclaimer; verify it still says "not legal advice" in that language.
4. Add reviewer name/date in `translations/README.md`.

**Acceptance criteria**
- Item IDs and sources match English exactly.
- Disclaimer present in translated output.
- Human reviewer confirms legal meaning preserved.

**Files:** `translations/<lang>/`. **Estimate:** 3–5 h per language. **Depends on:** T-07. **Human review required.**

---

## T-10 — Docs and pilot `[review]`

**Steps**
1. `docs/limitations.md`: what the tool cannot do, why it is not legal advice, why dates need verification.
2. `docs/pilot-notes.md`: record feedback from at least one small-organization tester.
3. `SECURITY.md`: private disclosure path.
4. Final review against AGENTS.md §5 and §6.

**Acceptance criteria**
- Every limitation has a plain explanation.
- No accuracy or compliance claim in docs.
- Safety checklist fully checked.

**Files:** docs. **Estimate:** 2 h. **Depends on:** T-08.

---

## T-11 — Package data with the wheel and validate sources `[review]`

**Steps**
1. `pyproject.toml`: force-include `content/`, `templates/` and `translations/`
   into the wheel as `cra_kit/resources/`.
2. `cli._resource_roots`: prefer packaged resources, then the checkout, then
   the working directory.
3. `cli._load_obligations`: reject any obligation whose `source_url` is not an
   HTTPS URL on `europa.eu`.

**Acceptance criteria**
- The installed CLI finds its data outside a checkout.
- An untrusted working directory cannot shadow packaged content.
- Non-official obligation sources exit with code 2.
- Tests cover the preference order and the host check.

**Files:** `pyproject.toml`, `cli.py`, tests. **Estimate:** 2 h. **Depends on:** T-08.

---

## T-12 — Machine-readable assess output `[review]`

**Steps**
1. `cli.assess`: add `--json`.
2. `cli._result_json`: serialize scope, role, reasons, resolved source URLs,
   summary and disclaimer.
3. `tests/test_cli.py`: parse the JSON output and check it stays clean.

**Acceptance criteria**
- `--json` prints one valid JSON object and no prose around it.
- Every source key is resolved to its official URL.
- The disclaimer is included, and the output never contains a verdict.

**Files:** `cli.py`, tests. **Estimate:** 1 h. **Depends on:** T-08.

---

## T-13 — Machine-readable status and sources output `[review]`

**Steps**
1. `cli.status`: add `--json` and move the parsing into `_read_status`.
2. `cli.sources`: add `--json` and move URL collection into `_collect_source_urls`.
3. `tests/test_cli.py`: parse both outputs and check counts, review labels,
   official URLs and the disclaimer.

**Acceptance criteria**
- Both commands print one valid JSON object and no prose around it.
- Human-readable output is unchanged.
- The disclaimer is included in both payloads.

**Files:** `cli.py`, tests. **Estimate:** 1 h. **Depends on:** T-08.

---

## T-14 — Explicit content override `[review]`

**Steps**
1. `cli._content_root`: use `--content DIR` when given, else the bundled folder.
2. `cli.generate` and `cli.sources`: accept `--content`.
3. Restrict the override to English content, where the layout is known.
4. `tests/test_cli.py`: custom item appears in the checklist, the ledger is
   read from the override, and `--content` with a translation exits 1.

**Acceptance criteria**
- A local content folder replaces the bundled English one for both commands.
- Items from the override still pass the runtime shape and source checks.
- Mixing `--content` with `--language es|fr|de` is a clear error (exit 1).

**Files:** `cli.py`, tests. **Estimate:** 2 h. **Depends on:** T-08, T-11.

---

## T-15 — Check generated documents `[review]`

**Steps**
1. `cli.check`: scan `*.md` in a folder, with `--json`.
2. `cli._document_problems`: require the disclaimer and run `check_language`.
3. `tests/test_cli.py`: clean generated folder, missing disclaimer, verdict
   language, JSON payload, empty and missing directory.

**Acceptance criteria**
- A generated folder passes with exit 0.
- A missing disclaimer or a banned phrase fails with exit 1 and names the file.
- An empty or missing folder exits 2.
- The check never declares a document legally valid; it only reports safety
  problems.

**Files:** `cli.py`, tests. **Estimate:** 2 h. **Depends on:** T-05, T-08.

---

## T-16 — Machine-readable generate summary `[review]`

**Steps**
1. `cli.generate`: add `--json`.
2. Emit scope, role, language, output folder, written files, matching item
   count and the disclaimer.
3. `tests/test_cli.py`: parse the payload and confirm the files exist.

**Acceptance criteria**
- `--json` prints one valid JSON object and no prose around it.
- The human-readable summary is unchanged.
- `written` lists exactly the files placed in the output folder.

**Files:** `cli.py`, tests. **Estimate:** 1 h. **Depends on:** T-05, T-08.

---

## T-17 — Explicit templates override `[review]`

**Steps**
1. `cli._templates_root`: use `--templates DIR` when given, else the bundled
   folder.
2. `cli.generate`: accept `--templates` and pass it to `_content_paths`.
3. `tests/test_cli.py`: custom templates are copied, and a missing override
   exits 2.

**Acceptance criteria**
- A local templates folder replaces the bundled one.
- All three template names are still required.
- A missing override folder exits 2 with a clear message.

**Files:** `cli.py`, tests. **Estimate:** 1 h. **Depends on:** T-06, T-08.

---

## T-18 — Static HTML report `[review]`

**Steps**
1. `report.py`: parse the generated checklist, join it with `status.json`, and
   refuse mismatched or unsafe input.
2. Render one self-contained HTML page (inline CSS, no scripts, no external
   assets) with scope, role, counts, items, evidence paths and sources.
3. `cli.report`: write it to `DIR/report.html` or `--out FILE`.
4. Tests: parsing, escaping, HTTPS-only links, missing files, count mismatch,
   verdict language and the CLI path.

**Acceptance criteria**
- The page works offline and opens from the filesystem.
- All text is HTML-escaped; only HTTPS sources become links.
- A folder with verdict language is refused (exit 2) with a pointer to
  `cra-kit check`.
- The report repeats the disclaimer and never gives a compliance verdict.

**Files:** `report.py`, `cli.py`, tests. **Estimate:** 4 h. **Depends on:** T-05, T-08.

---

## T-19 — Version flag `[review]`

**Steps**
1. `cli._version`: read the installed package version, with a source-tree
   fallback.
2. `cli._main`: add `--version` and exit after printing it.
3. `tests/test_cli.py`: check the option and the fallback.

**Acceptance criteria**
- `cra-kit --version` prints `cra-kit <version>` and exits 0.
- Running without arguments still shows help.
- No network or file access beyond package metadata.

**Files:** `cli.py`, tests. **Estimate:** 30 min. **Depends on:** T-08.
