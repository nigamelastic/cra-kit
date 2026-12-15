# Review and pilot packet

This is guidance, not legal advice. Verify with official sources and, if needed, a qualified professional.

This packet gathers what a human reviewer needs. It does **not** sign anything
for you: the sign-off tables stay unsigned until you fill them in.

## 1. English content review

Read:

- `content/obligations/*.yaml` (23 items)
- `templates/*.md` (3 templates)
- `content/sources.md` (2 official sources)
- `docs/content-review.md` (the sign-off file)

### The 23 items

| ID | Role | Scope outcome | Date flag |
|---|---|---|---|
| `mfr-risk-assessment-01` | manufacturer | likely_in_scope | no |
| `mfr-tech-documentation-01` | manufacturer | likely_in_scope | no |
| `vuln-handling-01` | manufacturer | likely_in_scope | no |
| `mfr-security-updates-01` | manufacturer | likely_in_scope | no |
| `mfr-conformity-assessment-01` | manufacturer | likely_in_scope | no |
| `mfr-user-instructions-01` | manufacturer | likely_in_scope | no |
| `mfr-incident-reporting-01` | manufacturer | likely_in_scope | no |
| `mfr-declaration-ce-01` | manufacturer | likely_in_scope | no |
| `dist-verify-conformity-01` | distributor | likely_in_scope | no |
| `dist-keep-product-safe-01` | distributor | likely_in_scope | no |
| `dist-user-information-01` | distributor | likely_in_scope | no |
| `dist-cooperate-01` | distributor | likely_in_scope | no |
| `dist-traceability-01` | distributor | likely_in_scope | no |
| `imp-verify-manufacturer-01` | importer | likely_in_scope | no |
| `imp-no-unsafe-placement-01` | importer | likely_in_scope | no |
| `imp-own-branding-01` | importer | likely_in_scope | no |
| `imp-user-information-01` | importer | likely_in_scope | no |
| `imp-cooperate-01` | importer | likely_in_scope | no |
| `noncom-check-conditions-01` | non_commercial | needs_more_information | no |
| `noncom-record-purpose-01` | non_commercial | needs_more_information | no |
| `noncom-market-activity-01` | non_commercial | needs_more_information | no |
| `noncom-change-check-01` | non_commercial | needs_more_information | no |
| `noncom-ask-review-01` | non_commercial | needs_more_information | no |

### Automated evidence for each criterion

| Criterion in `content-review.md` | Automated evidence | What only a human can judge |
|---|---|---|
| Official sources | `tests/test_obligations.py`, `tests/test_content_schema.py`, `cra-kit sources` | Whether the cited page is the right source for that topic |
| Source notes are accurate | None | Compare each note with the official text |
| Plain language | `tests/test_plain_language.py`, glossary tests | Whether a non-expert understands it |
| Concrete actions | Schema requires a non-empty action | Whether the step is realistic for a small team |
| No verdict language | `tests/test_language.py`, banned phrases in `constants.py` | Whether a sentence implies a verdict without using a banned phrase |
| Non-commercial wording | Language and translation tests | Whether conditions are described without deciding an exemption |
| Own-branding wording | Source and language tests | Whether the importer item points clearly to manufacturer duties |
| Dates | `verify_date` field; no date is asserted in `plain` or `action` | Whether any new date is sourced and flagged |
| Scope mapping | `applies_when` enum tests, `item_applies` tests | Whether the listed outcomes are the right ones |
| Disclaimer | Generator and template tests | Nothing |
| Automated checks pass | `pytest`, `ruff`, `mypy --strict` | Nothing |
| No data collection | `tests/conftest.py` socket guard | Whether any text asks for data |

### Recording the sign-off

In `docs/content-review.md`, replace the unsigned row with your name, the date,
the files you reviewed and one of the two decisions
(`approved after changes noted` or `changes requested`). Tick only the boxes you
actually checked. Put requested changes under **Reviewer notes**.

## 2. Translation reviews

Files: `translations/{es,fr,de}/review.md`.

Parity is already verified mechanically: each language has the same 23 IDs, the
same `source_url` and the same `applies_when` as English, and the templates carry
a translated disclaimer. What remains is meaning:

1. Read each item's `title`, `plain` and `action` next to the English item.
2. Flag anything that changes legal meaning instead of guessing a translation.
3. Fill the table in that language's `review.md`: reviewer name, date, decision
   and notes.
4. If a translation cannot preserve meaning, the decision is
   `changes requested`, not approval.

## 3. Pilot

Use `docs/pilot-notes.md` to record it. One participant is enough for the
roadmap exit gate.

**Before the session**

- Explain the purpose: testing a free, local CRA checklist tool.
- Ask for consent to record anonymized feedback.
- Do not record the company name, product name, customer data or anything
  personal. "Small manufacturer, EU" is enough.

**During the session (about 20 minutes)**

1. Give the participant only the README. Do not help for the first 10 minutes.
2. They run `cra-kit assess` with fictional answers.
3. They run `cra-kit generate --answers ... --out ...`.
4. They open `checklist.md` and explain one item in their own words.
5. They edit `status.json` and run `cra-kit status`.
6. Optionally, they run `cra-kit check` and `cra-kit report`.

**Record**

- Time from README to a generated folder.
- Words that needed explaining.
- Any output that sounded like legal advice or a compliance verdict.
- Whether the "needs more information" path was clear.
- Whether the source links were easy to find and open.
- Complete the exit check and the sign-off line in `docs/pilot-notes.md`.

## 4. Release after sign-off

When the three reviews are signed:

1. Update `CHANGELOG.md`: replace `[0.1.0] - TBD` with the release date.
2. Open the release PR, let CI pass, merge it.
3. Tag and publish:

   ```bash
   git checkout main && git pull
   git tag -a v0.1.0 -m "v0.1.0"
   git push origin v0.1.0
   gh release create v0.1.0 --title v0.1.0 --notes-from-tag
   ```

4. Confirm the tag is on `main` and the release notes match the changelog.

The full process is in `docs/release-process.md`.

## Appendix: agent pre-review (not a sign-off)

This is a mechanical and editorial first pass, done on 2026-12-15. It is **not**
a human review and it records no decision. Use it to decide where to spend
your reading time.

**Verified mechanically**

- 23 items across four roles, all with official HTTPS `europa.eu` sources.
- Every `applies_when` role and scope is a valid enum value, and each item's
  `role` matches its file.
- No date appears in any `plain` or `action`, and every `verify_date` is false.
- No banned verdict phrase appears in content, templates or translations.
- Each translation has the same 23 IDs, source URLs and `applies_when` as
  English, and translated templates carry a translated disclaimer.

**Places worth a human's attention**

1. **Source notes assert no article number.** Every `source_note` names a
   topic, not an article. Check each topic against the official text; add an
   article number only after finding it there.
2. **`noncom-check-conditions-01` cites the EUR-Lex summary**, not the
   regulation itself. Decide whether that is acceptable for an obligation item
   or change it to the regulation URL.
3. **Simplified legal definitions.** Read these with the official text:
   CE marking and the declaration of conformity (`mfr-declaration-ce-01`,
   `dist-verify-conformity-01`), the conformity assessment route
   (`mfr-conformity-assessment-01`), and the own-branding importer rule
   (`imp-own-branding-01`).
4. **Non-commercial items only appear for `needs_more_information`.** Confirm
   that this matches the rule that the tool never decides an exemption.
5. **Cooperation items describe no submission mechanism.** They only say to
   keep records and help authorities, which matches the template rules.

**What this pass cannot check**

- Whether an item's explanation is legally accurate.
- Whether the official text actually places the duty where the note says.
- Whether a translation preserves legal meaning.

Those are exactly the judgments the sign-off records.
