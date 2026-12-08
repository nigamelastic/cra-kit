# 0004: Three scope outcomes, never a verdict

- **Status:** accepted
- **Date:** 2026-12-08

## Context

Applicability depends on facts and legal interpretation. A tool that says
"you are compliant" or "you are exempt" would be wrong sometimes, could harm
users, and would be legal advice.

## Decision

The questionnaire returns exactly one of `likely_in_scope`,
`likely_out_of_scope` or `needs_more_information`. Unknown answers default to
`needs_more_information`. Non-commercial answers show conditions to verify and
never declare an exemption. A banned-phrase test enforces this in content,
generated output and translations. Every result carries reasons and source
keys.

## Consequences

- The output is honest about uncertainty.
- More questions may be needed before the user gets a direction.
- Any future phrasing that sounds like a verdict must fail the test suite.
