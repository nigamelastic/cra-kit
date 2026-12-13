# AGENTS.md — cra-kit

**Authoritative instructions. This file wins on conflict.**

---

## 1. Mission

Build a free, plain-language starter kit that helps small teams figure out whether the EU Cyber Resilience Act (CRA) applies to them and what they should do about it.

One-sentence product: *"Compliance in plain English, with a checklist you can actually finish."*

---

## 2. Scope guard

**IN SCOPE**
- An applicability questionnaire with clearly documented branching logic.
- Generated checklists, templates, and a machine-readable status file.
- Vulnerability-handling and incident-report process templates.
- Links to official regulation text for every obligation.
- Translations (plain language, consistent terminology).
- Tests for branching logic and template rendering.

**OUT OF SCOPE — do not add**
- Legal advice, legal opinions, or "you are compliant" statements.
- Certification, attestation, or audit services.
- Automatic submission to any authority.
- Guessing regulation dates without citing the official text.
- Any offensive security tooling.
- Collecting personal or business data from users; everything runs locally.

If a task asks for any of these: **stop and ask a human.**

---

## 3. Technical conventions

| Area | Decision |
|---|---|
| Language | Python 3.12+ for the generator; Markdown/YAML for content |
| Layout | `src/cra_kit/`, `content/`, `templates/`, `translations/`, `tests/` |
| CLI | `typer` |
| Content | Markdown + YAML front matter; every item has an `id`, `text`, `source_url`, `applies_when` |
| Data | `pydantic` v2 for questionnaire and status models |
| Testing | `pytest`; branch coverage ≥90% on questionnaire logic |
| Lint | `ruff`, `ruff format --check`, `mypy --strict src` |
| License | Apache-2.0 code; content CC-BY-4.0 with attribution |

**Commands:**
```bash
pip install -e ".[dev]"
ruff check src tests && ruff format --check src tests
mypy --strict src
pytest -q
cra-kit --help
```

---

## 4. Working protocol

1. Read `AGENTS.md`, `README.md`, `SPEC.md`, `ROADMAP.md`, `TASKS.md`.
2. Claim one task ID and announce it.
3. Branch `task/T-0X-short-name`; touch only listed files.
4. For **content tasks**: draft in plain language, attach at least one official source URL, and have a human review before merging.
5. Run checks, update status to `[review]`, stop.

**Commit style:** `T-04: map manufacturer obligations` — task ID prefix, under 72 chars.

---

## 5. Non-negotiable rules

1. **No legal advice.** Every generated document starts with: "This is guidance, not legal advice. Verify with official sources and, if needed, a qualified professional."
2. **Cite the source.** Every obligation item includes a URL to the official regulation text (EUR-Lex or an official EU source) or an official guidance document. No blog-only citations for obligations.
3. **Dates must be verified.** Any date in content must have a source and be labeled "verify current status in the official text". Do not assert a deadline from memory.
4. **No "compliant" verdict.** The tool outputs "likely in scope / likely out of scope / needs more information" — never "you are compliant".
5. **No data collection.** No telemetry, no accounts, no uploads. Everything runs locally.
6. **Plain language.** Sentences under ~25 words where possible; define jargon inline; avoid legal boilerplate where a plain explanation works.
7. **Human review for content.** Content PRs need a human reviewer even if tests pass.

---

## 6. Definition of done

- [ ] Task acceptance criteria met.
- [ ] Tests pass (branch coverage where specified).
- [ ] `ruff`, format check, `mypy --strict`, `pytest` pass.
- [ ] No legal-advice or "compliant" language anywhere.
- [ ] Every obligation has an official source link.
- [ ] Disclaimer present in all generated output.
- [ ] Status moved to `[review]`.

---

## 7. Task dispatch

| ID | Task | Primary files |
|---|---|---|
| T-01 | Bootstrap + CI + disclaimer test | `pyproject.toml`, CI, tests |
| T-02 | Questionnaire model + branching engine | `questionnaire.py`, `models.py`, tests |
| T-03 | Role/content schema + official source ledger | `content/schema.yaml`, `content/sources.md` |
| T-04 | Map obligations for four roles | `content/obligations/*.yaml` |
| T-05 | Checklist and status generators | `generators.py`, `templates/`, tests |
| T-06 | Vulnerability-handling + incident templates | `templates/`, tests |
| T-07 | Plain-language review pass (EN) | `content/**`, `translations/en.md` |
| T-08 | CLI + end-to-end test | `cli.py`, tests |
| T-09 | ES/FR/DE translations (one per task claim) | `translations/` |
| T-10 | Docs, human review checklist, pilot | README, `docs/` |

Later cards (T-11 and up) are added to `TASKS.md` as work is scoped.

---

## 8. Stop conditions

- A task asks you to state that a user is compliant.
- A date or obligation cannot be sourced officially.
- A translation would change legal meaning — flag instead of guessing.
- A user asks for advice about their specific situation — point to official sources and a professional.
- You find a real vulnerability in a dependency — report privately.

---

## 9. Vocabulary

| Term | Meaning here |
|---|---|
| CRA | Cyber Resilience Act — EU rules for products with digital elements. |
| Applicability | Whether the rules apply to a given person/product/role. |
| Manufacturer | Under the CRA, the person/entity that develops or has a product developed and places it on the market. |
| Obligation | Something the regulation requires; always linked to official text here. |
| Status file | Machine-readable record of which checklist items are done. |
