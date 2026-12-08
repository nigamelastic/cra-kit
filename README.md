# cra-kit

**Compliance in plain English, with a checklist you can actually finish.**

`cra-kit` is a free local tool that asks a few questions, tells you whether the EU Cyber Resilience Act is likely to apply to you, and generates a plain-language checklist and templates you can work through.

---

## Why this exists

In 2026, a majority of small organizations still don't know whether the CRA applies to them. Small and medium enterprises are the most dependent on open source and the least equipped to handle compliance. What's missing is not policy analysis — it's operational toolkits and clear guidance.

`cra-kit` is that toolkit, in plain language, with every obligation linked to official text. (Sources: [content/sources.md](content/sources.md).)

---

## What it does

- Asks a short questionnaire: what do you make, who sells it, is it your brand, is it non-commercial, where is it sold?
- Outputs **likely in scope / likely out of scope / needs more information** — never a legal verdict.
- Generates a checklist of obligations relevant to your role.
- Generates vulnerability-handling and incident-report templates.
- Writes a machine-readable `status.json` so progress is visible.
- Links every obligation to an official EU source.
- Starts in English; translations are additive and reviewed by humans.

## What it deliberately does NOT do

- No legal advice, no certification, no "you are compliant" statement.
- No automatic submission to authorities.
- No collection of your business data — everything runs locally.
- No offensive security tooling.

---

## Quickstart

Imagine **Northwind Sensors**, a fictional team that builds a temperature logger with software. They develop it themselves and sell it under their own name in the EU. Their invented `answers.yaml` looks like this:

```yaml
has_digital_elements: true
placed_on_eu_market: true
develops_or_has_developed: true
own_branding: false
substantial_modification: false
non_commercial: false
```

Run the four local commands:

```bash
cra-kit assess --answers answers.yaml
cra-kit generate --answers answers.yaml --out ./compliance/
cra-kit status ./compliance/
cra-kit sources
```

Run `cra-kit assess` without `--answers` to answer six numbered questions instead. Type `y`, `n`, or press Enter when you do not know. The result is **scope guidance** — "likely in scope", "likely out of scope" or "needs more information" — not a legal verdict.

`generate` writes a checklist, a machine-readable `status.json`, a source list and three process templates into `./compliance/`. Edit `status.json` as you work; `status` then shows your progress. `sources` lists the official links this kit uses. Everything stays on your machine.

This is guidance, not legal advice. Verify with official sources and, if needed, a qualified professional.

---

## Intended users

| User | Use case |
|---|---|
| Small manufacturer | Figure out which obligations matter and make an evidence folder |
| OSS maintainer | Understand whether their project is in scope and what to prepare |
| Non-commercial developer | Check whether an exemption might apply — with sourced text |
| Consultant / helper | Use the generated checklist as a starting point with a client |

---

## CLI

```bash
cra-kit assess                          # interactive questionnaire
cra-kit assess --answers answers.yaml  # non-interactive
cra-kit generate --answers answers.yaml --out ./compliance/
cra-kit status ./compliance/            # show checklist progress
cra-kit sources                         # list all official links used
```

---

## Project status

**Status: all ten task cards implemented and in `[review]`.** Code, English
content, templates, CLI, and ES/FR/DE translations exist and the test suite
passes. Content and translations still need human sign-off before they are
treated as final.

- [Task list and status](TASKS.md)
- [Final review checklist](docs/final-review.md)
- [Security audit](docs/security-audit.md)
- [Limitations](docs/limitations.md)
- [Architecture notes and diagrams](docs/architecture.md)

---

## How to contribute

Read [CONTRIBUTING.md](CONTRIBUTING.md) and `AGENTS.md` first. Content contributions need an official source link **and** a human reviewer. Code contributions must never produce a compliance verdict. Everyone participating agrees to the [Code of Conduct](CODE_OF_CONDUCT.md). Report security issues privately as described in [SECURITY.md](SECURITY.md).

**Disclaimer:** This project provides guidance, not legal advice. Always verify against official sources and consult a qualified professional for your specific situation.

---

## License

Code: [Apache-2.0](LICENSE). Content: [CC-BY-4.0](LICENSE-CONTENT). Translations must preserve legal meaning and cite the same sources as the English original.
