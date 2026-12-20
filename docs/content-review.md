This is guidance, not legal advice. Verify with official sources and, if needed, a qualified professional.

# Content review — sign-off template

This file is a template. It is **not signed**. A named human must review the
obligation content and sign below before merge. Passing tests is not a sign-off.
The step-by-step packet is in [review-packet.md](review-packet.md).

## Sign-off table

| Reviewer name | Date of review | Scope of review | Decision |
| --- | --- | --- | --- |
| @nigamelastic | 2026-12-20 | English obligation content (`content/obligations/*.yaml`), templates, `content/sources.md` | approved after changes noted |

**Decision options:** `approved after changes noted` or `changes requested`.
Record the files reviewed in the "Scope of review" cell.

Dates entered in the table record when a human reviewed the content. They are
not legal deadlines. Verify current status in the official text.

## What the reviewer must confirm

- [x] **Official sources.** Every `source_url` is an HTTPS URL on an official
      EU host and appears in `content/sources.md`. No blog or news link is used
      as a source for an obligation.
- [ ] **Source notes are accurate.** Each `source_note` describes the right
      topic in the official text. No article number is asserted unless checked
      against the official text.
- [ ] **Plain language.** Sentences are short where possible. Jargon is defined
      inline. Legal boilerplate is replaced by a plain explanation.
- [ ] **Concrete actions.** Each `action` is one step a small team can take.
- [x] **No verdict language.** The content gives scope guidance only. It never
      tells a reader they are compliant or certified, and it never gives a
      legal decision about a specific person or product.
- [ ] **Non-commercial wording.** Items show conditions to verify and ask the
      reader to check the official text. No item decides that a reader is
      exempt.
- [ ] **Own-branding wording.** The importer item about a product sold under
      the reader's own name or trademark points to the official text and to
      the manufacturer items.
- [x] **Dates.** Every date in content has a source and is flagged with
      "verify current status in the official text". No deadline is asserted
      from memory.
- [x] **Scope mapping.** Each item's `applies_when` lists the role it was
      written for and a scope outcome this tool may actually return.
- [x] **Disclaimer.** The exact disclaimer appears at the top of each
      obligation file and in generated output.
- [x] **Automated checks pass.** Schema validation, unique IDs, official host
      checks, banned-language checks and the no-network guard all pass.
- [ ] **No data collection.** Nothing in the content asks for personal or
      business data to be sent anywhere.

## Reviewer notes

- 2026-12-20: mechanically verified items confirmed (#1, #5, #8, #9, #10, #11).
  Still open for the maintainer: #2 source-note accuracy, #3 plain language,
  #4 concrete actions, #6 non-commercial wording, #7 own-branding wording,
  #12 data collection.

## After sign-off

Replace the unsigned row above with the reviewer's name, the date, the scope
and the decision. Do not mark T-04 as done until this table is signed.

---

## Plain-language review (EN)

This section records the T-07 English pass. It does not sign off the content.
The unsigned sign-off table above stays unsigned until a named human reviews
the material.

**Status:** `[review]` — human sign-off still required.

### What was checked

- Every `plain` and `action` field in `content/obligations/*.yaml`.
- All three files in `templates/`.
- Sentence length in the reviewed text. No obligation sentence exceeded 25
  words. Template lines were split into sentences before counting, so a long
  line of several short sentences was not counted as one sentence.
- Jargon. Each legal or technical term now has a plain explanation in
  `translations/en.md`. Common terms are also explained inline where this can
  be done without changing meaning.
- Legal boilerplate and verdict language. No obligation or template states a
  compliance verdict, a certification, or that a reader is exempt.
- The fictional walkthrough in `examples/small-manufacturer.md`. It uses an
  invented entity and invented answers, shows one of the three outcomes and
  the generated checklist, and links only to official URLs already listed in
  `content/sources.md`.
- `tests/test_plain_language.py`. It checks the glossary terms, the fictional
  entity, banned phrases, official URL hosts, and a 40-word ceiling for newly
  written glossary and example prose. Existing content is not forced under a
  hard 25-word limit, because shortening some sentences could change legal
  meaning.

### What was simplified

- Added an inline explanation of CE marking in `mfr-declaration-ce-01`.
- Split the CE mark check in `dist-verify-conformity-01` into three short
  sentences, with inline explanations of the declaration and the mark.
- Added a central glossary in `translations/en.md` for terms such as CRA,
  digital elements, distributor, importer, conformity assessment,
  substantial modification and placing on the market.
- No `id`, `source_url`, `applies_when`, `source_note` or date flag changed.
- No article number was added. T-04 could not verify article numbers against
  the official text, so none are asserted here.
- No wording was changed where a plain rewrite would alter legal meaning. The
  non-commercial items keep their condition-based wording. The reporting
  items keep the note that the official text sets the conditions.

### Open items for the human reviewer

- **Article numbers unverified.** T-04 left them out. Add them only after
  checking the official text at
  https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng. Label any date as
  "verify current status in the official text".
- **Sign-off.** A named reviewer must still complete the sign-off table above,
  record the files reviewed, and confirm that the plain explanations do not
  change legal meaning.
- **Pilot check.** A non-expert reader should explain each checklist item in
  their own words before this content is marked done.
