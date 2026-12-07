This is guidance, not legal advice. Verify with official sources and, if needed, a qualified professional.

# Content review — sign-off template

This file is a template. It is **not signed**. A named human must review the
obligation content and sign below before merge. Passing tests is not a sign-off.

## Sign-off table

| Reviewer name | Date of review | Scope of review | Decision |
| --- | --- | --- | --- |
| _(unsigned)_ | _(unsigned)_ | _(unsigned)_ | _(unsigned)_ |

**Decision options:** `approved after changes noted` or `changes requested`.
Record the files reviewed in the "Scope of review" cell.

Dates entered in the table record when a human reviewed the content. They are
not legal deadlines. Verify current status in the official text.

## What the reviewer must confirm

- [ ] **Official sources.** Every `source_url` is an HTTPS URL on an official
      EU host and appears in `content/sources.md`. No blog or news link is used
      as a source for an obligation.
- [ ] **Source notes are accurate.** Each `source_note` describes the right
      topic in the official text. No article number is asserted unless checked
      against the official text.
- [ ] **Plain language.** Sentences are short where possible. Jargon is defined
      inline. Legal boilerplate is replaced by a plain explanation.
- [ ] **Concrete actions.** Each `action` is one step a small team can take.
- [ ] **No verdict language.** The content gives scope guidance only. It never
      tells a reader they are compliant or certified, and it never gives a
      legal decision about a specific person or product.
- [ ] **Non-commercial wording.** Items show conditions to verify and ask the
      reader to check the official text. No item decides that a reader is
      exempt.
- [ ] **Own-branding wording.** The importer item about a product sold under
      the reader's own name or trademark points to the official text and to
      the manufacturer items.
- [ ] **Dates.** Every date in content has a source and is flagged with
      "verify current status in the official text". No deadline is asserted
      from memory.
- [ ] **Scope mapping.** Each item's `applies_when` lists the role it was
      written for and a scope outcome this tool may actually return.
- [ ] **Disclaimer.** The exact disclaimer appears at the top of each
      obligation file and in generated output.
- [ ] **Automated checks pass.** Schema validation, unique IDs, official host
      checks, banned-language checks and the no-network guard all pass.
- [ ] **No data collection.** Nothing in the content asks for personal or
      business data to be sent anywhere.

## Reviewer notes

_(Add findings, requested changes and the date they were resolved.)_

## After sign-off

Replace the unsigned row above with the reviewer's name, the date, the scope
and the decision. Do not mark T-04 as done until this table is signed.
