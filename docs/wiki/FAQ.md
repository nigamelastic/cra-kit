# FAQ

**Is this legal advice?**
No. It is guidance. Verify with official sources and, if needed, a qualified
professional. The tool never says you are compliant or exempt.

**Why "likely in scope" instead of a yes or no?**
Applicability depends on facts and legal interpretation. The tool gives
direction and shows its reasons and sources. It does not decide for you.

**What if I answer "I don't know"?**
You get "needs more information". The tool never guesses.

**I'm non-commercial. Am I exempt?**
That is not something the tool decides. It shows the conditions in the official
text and asks you to verify them. The CRA may have an exception for some
non-commercial activity, with conditions.

**Does it send my answers anywhere?**
No. It runs entirely on your machine, with no network access.

**Can I use the output in a script?**
Yes. `cra-kit assess --answers answers.yaml --json` prints one JSON object
with the scope, role, reasons, official source URLs and the disclaimer.

**Which languages are supported?**
English content, with ES, FR and DE translations that still need human review.
`generate --language es|fr|de` selects one.

**Where do the sources come from?**
Official EUR-Lex pages, listed in `content/sources.md`.

**Where is the regulation?**
https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng
