# cra-kit

**Compliance in plain English, with a checklist you can actually finish.**

[![CI](https://github.com/nigamelastic/cra-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/nigamelastic/cra-kit/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/)
[![License: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue)](LICENSE)
[![Content: CC-BY-4.0](https://img.shields.io/badge/content-CC--BY--4.0-lightgrey)](LICENSE-CONTENT)

> **This is guidance, not legal advice.** Verify with official sources and, if
> needed, a qualified professional. cra-kit never tells you that you are
> compliant, certified, or exempt.

`cra-kit` is a free, local tool for the EU **Cyber Resilience Act (CRA)**. It
asks a few questions, tells you whether the rules are **likely** to apply to
you, and generates a plain-language checklist, process templates and a
machine-readable status file. Everything runs on your machine: no accounts, no
telemetry, no uploads.

It is an independent project. It is not affiliated with or endorsed by the
European Union or any authority.

---

## Why this exists

Many small organizations do not know whether the CRA applies to them. Small and
medium enterprises are the most dependent on open source and the least equipped
to handle compliance. What is missing is not more policy analysis. It is
operational toolkits and clear guidance.

`cra-kit` is that toolkit, in plain language, with every obligation linked to
official text. Sources are recorded in [content/sources.md](content/sources.md).

## What it does

- Asks a short questionnaire: what do you make, who sells it, is it your brand,
  is it non-commercial, where is it sold?
- Outputs **likely in scope / likely out of scope / needs more information**,
  never a legal verdict.
- Generates a checklist of obligations relevant to your role.
- Generates vulnerability-handling and incident-report templates.
- Writes a machine-readable `status.json` so progress is visible.
- Checks its own output for a missing disclaimer or verdict language.
- Renders a static, self-contained HTML report you can share.
- Links every obligation to an official EU source.
- Starts in English; ES, FR and DE translations are included and need human
  review.

## What it deliberately does not do

- No legal advice, no certification, no "you are compliant" statement.
- No automatic submission to authorities.
- No collection of your business data. Everything runs locally.
- No offensive security tooling.

See [docs/limitations.md](docs/limitations.md) for the full list.

---

## Quickstart

Install from the repository:

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

Imagine **Northwind Sensors**, a fictional team that builds a temperature logger
with software. They develop it themselves and sell it under their own name in
the EU. Their invented `answers.yaml` looks like this:

```yaml
has_digital_elements: true
placed_on_eu_market: true
develops_or_has_developed: true
own_branding: false
substantial_modification: false
non_commercial: false
```

Run the local commands (add `check ./compliance` and `report ./compliance`
to verify and share the result):

```bash
cra-kit assess --answers answers.yaml
cra-kit generate --answers answers.yaml --out ./compliance/
cra-kit status ./compliance/
cra-kit sources
```

Run `cra-kit assess` without `--answers` to answer six numbered questions
instead. Type `y`, `n`, or press Enter when you do not know.

`generate` writes a checklist, `status.json`, a source list and three process
templates into `./compliance/`. Edit `status.json` as you work; `status` then
shows your progress. `sources` lists the official links this kit uses.

## CLI

| Command | What it does |
|---|---|
| `cra-kit assess [--answers FILE] [--json]` | Ask (or read) the six questions and print scope guidance, or JSON for scripts. |
| `cra-kit generate --answers FILE --out DIR [--language LANG] [--content DIR] [--templates DIR] [--json]` | Write the checklist, status file, sources and templates. |
| `cra-kit status DIR [--json]` | Count item statuses and list items needing review. |
| `cra-kit sources [--json] [--content DIR]` | Print every official URL used by the kit. |
| `cra-kit check DIR [--json]` | Check generated documents for the disclaimer and verdict language. |
| `cra-kit report DIR [--out FILE]` | Write a static HTML report for a generated folder. |

`cra-kit --version` prints the installed version.

Exit codes: `0` success, `1` invalid input or a failed check, `2` missing local content,
`3` an attempted network call (blocked).

---

## How it decides

The questionnaire returns one of exactly three outcomes. Unknown answers
default to **needs more information**, and non-commercial answers show the
conditions to verify instead of declaring an exemption.

![Applicability outcomes](docs/cra-kit-branching-animated-light.svg)

Open the interactive version: [applicability outcomes](https://nigamelastic.github.io/cra-kit/cra-kit-branching.html).

## Architecture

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

![System architecture](docs/cra-kit-architecture.svg)

Open the interactive diagram: [system architecture](https://nigamelastic.github.io/cra-kit/cra-kit-architecture.html).
More detail is in [docs/architecture.md](docs/architecture.md).

## Project structure

```
src/cra_kit/        Python package: models, questionnaire, generators, report, CLI
content/            Obligation YAML, JSON schema and the official source ledger
templates/          Vulnerability process, incident report, evidence log
translations/       English glossary plus ES/FR/DE translations
tests/              Branching, schema, template, generator, CLI and language tests
docs/               Architecture, limitations, review and audit documents
```

---

## Roadmap

| Milestone | Scope | Status |
|---|---|---|
| M0 Foundation | Package, CI, disclaimer test, questionnaire, content schema | implemented |
| M1 Obligations | Four-role obligation content with official sources | awaiting human review |
| M2 Generators | Checklist, `status.json`, process templates | implemented |
| M3 Plain language | English review, glossary, worked example | awaiting human review |
| M4 CLI and pilot | Full CLI, end-to-end test, docs, pilot | CLI done; pilot pending |
| M5 Translations | ES, FR, DE with identical IDs and sources | awaiting human review |

Full detail: [ROADMAP.md](ROADMAP.md) and [TASKS.md](TASKS.md).

## Development

```bash
.venv/bin/ruff check src tests
.venv/bin/ruff format --check src tests
.venv/bin/mypy --strict src
PYTHONPATH=src .venv/bin/pytest
```

The test suite blocks network access and checks branch coverage of the
questionnaire and generators.

## Security

cra-kit has no server, no accounts and no network calls. Please report security
issues privately as described in [SECURITY.md](SECURITY.md). The latest audit is
in [docs/security-audit.md](docs/security-audit.md); the latest complete
repository audit is in [docs/audit-2026-12-13.md](docs/audit-2026-12-13.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md). Content
contributions need an official source link **and** a human reviewer. Everyone
participating agrees to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Legal notice and risk

cra-kit is an open-source project, not a law firm. It gives general
information about the CRA and does not provide legal advice, legal
representation, certification or an audit. Nothing it produces is a legal
opinion about you or your product.

The code and content are provided **"as is"**, without warranties or
conditions of any kind, express or implied, including merchantability,
fitness for a particular purpose and non-infringement. **Use it at your own
risk.** To the extent permitted by law, the authors and contributors are not
liable for any claim, damage or other liability arising from your use of the
tool or reliance on its output.

The licenses contain the binding warranty and liability terms:

- Code: Apache-2.0, sections 7 and 8 ([LICENSE](LICENSE)).
- Content: CC-BY-4.0 ([LICENSE-CONTENT](LICENSE-CONTENT)).

Always check the current rules in the
[official text](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng) and ask a
qualified professional about your situation. This notice is general
information, not legal advice.

## License

Code: [Apache-2.0](LICENSE). Content: [CC-BY-4.0](LICENSE-CONTENT) with
attribution. Translations must preserve legal meaning and cite the same sources
as the English original. Third-party notices for the generated diagrams
(Archify, JetBrains Mono, Simple Icons) are in
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
