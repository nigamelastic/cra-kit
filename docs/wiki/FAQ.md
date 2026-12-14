# FAQ

**Is it legal to use?**
Yes, it is open source: Apache-2.0 for code and CC-BY-4.0 for content. It is
provided as-is, without warranty, so use it at your own risk. It gives
general information, not legal advice; ask a qualified professional about
your situation.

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
Yes. `assess`, `generate`, `status` and `sources` accept `--json` and print
one JSON object each, for example `cra-kit assess --answers answers.yaml --json`.

**Which version do I have?**
Run `cra-kit --version`.

**Which languages are supported?**
English content, with ES, FR and DE translations that still need human review.
`generate --language es|fr|de` selects one.

**Can I get a shareable page?**
Yes. `cra-kit report DIR` writes `DIR/report.html`: one self-contained
page with the scope, status counts, checklist items and official sources.
It works offline and uploads nothing.

**Can I use my own templates?**
Yes. `cra-kit generate --templates DIR` copies your folder's
`vulnerability-process.md`, `incident-report.md` and `evidence-log.md`
instead of the bundled ones.

**How do I know the generated files are safe to share?**
Run `cra-kit check DIR` on the generated folder. It reports any Markdown
document that is missing the disclaimer or contains verdict language, and
exits non-zero if it finds one.

**Can I use my own obligation content?**
Yes. `cra-kit generate` and `cra-kit sources` accept `--content DIR` with a
folder laid out like `content/` (an `obligations/` folder and `sources.md`).
It replaces the bundled English content and is validated the same way.

**Where do the sources come from?**
Official EUR-Lex pages, listed in `content/sources.md`.

**Where is the regulation?**
https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng
