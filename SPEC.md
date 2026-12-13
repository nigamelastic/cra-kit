# SPEC.md — cra-kit

`AGENTS.md` overrides anything here. **Nothing here is legal advice.**

---

## 1. Goals

| ID | Goal | Measurable success |
|---|---|---|
| G1 | Applicability guidance | Four roles covered; ≥90% branch coverage on logic |
| G2 | Every obligation sourced | 100% of obligation items have an official source URL |
| G3 | Plain language | Every item has a `plain` field; readability checked in review |
| G4 | Useful output | Generates checklist, templates, and `status.json` |
| G5 | No verdict language | Automated test asserts banned phrases never appear |
| G6 | Honest about dates | Every date carries a "verify in official text" flag |
| G7 | Local only | No network calls in default code paths or tests |

## 2. Non-goals

No legal advice, certification, audit, authority submissions, user data collection, or offensive tooling.

---

## 3. Personas & user stories

- **Small manufacturer:** "I make a connected device. Which rules apply, and what evidence should I keep?"
- **OSS maintainer:** "Is my project in scope, and what should I prepare?"
- **Non-commercial developer:** "Does an exemption apply to me? Show me the actual text."
- **Helper/consultant:** "Give me a neutral starting checklist for a small organization."

---

## 4. Architecture

```
answers.yaml / interactive CLI
        │
   [questionnaire.py] → ApplicabilityResult(scope, role, reasons[], sources[])
        │
   [content/obligations/*.yaml]  filtered by applies_when
        │
   [generators.py] → compliance/
                      ├── checklist.md
                      ├── vulnerability-process.md
                      ├── incident-report.md
                      ├── status.json
                      └── sources.md
```

Rules:
- Content is data (YAML), never embedded in Python logic.
- The questionnaire never outputs "compliant"; only scope guidance.
- Generators never invent content — they render approved YAML/Markdown.

---

## 5. Roles and branching (v1)

| Role | Triggers | Notes |
|---|---|---|
| `manufacturer` | Develops / has developed a product with digital elements and places it on the EU market | Core role |
| `distributor` | Supplies a product on the EU market without changing it | Different duties |
| `importer` | Places a third-party product on the EU market under their name/trademark | Treated as manufacturer in many cases — cite text |
| `non_commercial` | Developed/supplied product purely non-commercially (e.g. hobby, research) | Potential exemption — cite exact conditions |

Branching rules:
1. If no EU-market placement → `needs_more_information` with an explanation.
2. If own-branding under own name/trademark → manufacturer path, with a cited note.
3. If substantial modification → manufacturer path, with a cited note.
4. If non-commercial → show exemption conditions and ask the user to verify; never declare exempt.
5. Unknown answers → `needs_more_information`, never assume.

---

## 6. Content item schema

```yaml
id: vuln-handling-01
role: manufacturer
title: Have a vulnerability handling process
plain: "Write down how you receive, assess and fix security issues."
action: "Create a one-page document describing who does what and when."
source_url: "https://eur-lex.europa.eu/..."
source_note: "Official regulation text — verify current version"
applies_when:
  role: [manufacturer]
  scope: [likely_in_scope]
verify_date: true
priority: high
```

Every item must have: `id`, `title`, `plain`, `action`, `source_url`, `applies_when`. `verify_date: true` when a date appears in `plain` or `action`.

---

## 7. Status file

```json
{
  "schema_version": 1,
  "generated_at": "2026-12-06T00:00:00Z",
  "scope_result": "likely_in_scope",
  "role": "manufacturer",
  "items": [
    {"id": "vuln-handling-01", "status": "todo", "evidence_path": null}
  ],
  "disclaimer_acknowledged": true
}
```

Allowed statuses: `todo`, `in_progress`, `done`, `not_applicable`, `needs_review`.

---

## 8. Banned language (tested)

The tool must never output: "you are compliant", "you are certified", "guaranteed compliant", "no legal advice needed", "legally exempt". This list lives in `constants.py` (`BANNED_PHRASES`) and must be updated if new phrasing appears.

Every generated Markdown file starts with the disclaimer from AGENTS.md §5.

---

## 9. CLI surface

| Command | Behaviour |
|---|---|
| `cra-kit assess` | Interactive questionnaire |
| `cra-kit assess --answers FILE` | Non-interactive from YAML |
| `cra-kit generate --answers FILE --out DIR` | Generate compliance folder |
| `cra-kit status DIR` | Show progress from `status.json` |
| `cra-kit sources` | List all official source URLs used |
| `cra-kit check DIR` | Check generated documents for the disclaimer and verdict language |
| `cra-kit report DIR` | Write a static HTML report for a generated folder |
| `--json` | Machine-readable output on `assess`, `generate`, `status`, `sources` and `check` |

Exit codes: 0 success, 1 invalid input or failed check, 2 missing content item, 3 attempted network call.

---

## 10. Security & privacy

- No network calls; `tests/conftest.py` socket guard.
- No personal or business data leaves the machine.
- YAML loaded safely (`yaml.safe_load`), never `yaml.load`.
- Generated files use restrictive permissions where supported.
- No executable content in templates.

---

## 11. Risks & mitigations

| Risk | Mitigation |
|---|---|
| Outdated legal content | `source_url` + `verify_date` + visible "verify current status" note |
| Misinterpretation as legal advice | Disclaimer in every output + banned-language test |
| Wrong applicability result | `needs_more_information` default; never assume; human review |
| Translation changes meaning | Source-linked, human-reviewed translations only |
| Content drift from regulation | `cra-kit sources` + scheduled human review checklist |

---

## 12. Dependencies

Runtime: `typer`, `pydantic` v2 and `PyYAML`, with upper bounds. Development extras are listed in `pyproject.toml`. The `triage-bridge` and `sbom-lite` projects can later feed evidence into `status.json` via explicit user action, never automatically.
