# ROADMAP.md — cra-kit

Content milestones require human review in addition to passing tests.

---

## M0 — Foundation *(T-01, T-02, T-03)*

**Deliverables:** package, CI, disclaimer test, questionnaire model and branching engine, content schema, source ledger.

**Exit gate**
- ≥90% branch coverage on questionnaire logic.
- Banned-language test exists and passes.
- Socket guard confirms no network.
- Content schema validates a sample item.

---

## M1 — Obligations content *(T-04)*

**Deliverables:** obligation items for manufacturer, distributor, importer, non-commercial roles.

**Exit gate**
- 100% of items have official source URLs.
- Every item has `plain` and `action` fields.
- Human reviewer signed off in `docs/content-review.md`.

---

## M2 — Generators *(T-05, T-06)*

**Delivers:** checklist, status.json, vulnerability-process template, incident-report template.

**Exit gate**
- Generated checklist contains only items matching the applicability result.
- All generated files start with the disclaimer.
- Banned-language test passes on generated output.

---

## M3 — Plain-language pass *(T-07)*

**Deliverables:** English plain-language review, glossary, examples.

**Exit gate**
- A non-expert tester can explain what each checklist item asks.
- No unexplained jargon remains.
- Human review recorded.

---

## M4 — CLI & pilot *(T-08, T-10)*

**Deliverables:** full CLI, end-to-end test, docs, pilot notes.

**Exit gate**
- A small-manufacturer persona completes `assess` + `generate` in <15 min from README alone.
- Status command reflects edits to `status.json`.
- No verdict language anywhere.

---

## M5 — Translations *(T-09, one task per language)*

**Deliverables:** ES, FR, DE translations with identical structure and source links.

**Exit gate**
- Each translation has the same item IDs as English.
- Human reviewer confirms legal meaning preserved.
- Disclaimer translated and present.

---

## Dependency graph

```
M0 ──► M1 ──► M2 ──► M3 ──► M4 ──► M5
```
