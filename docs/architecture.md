# Architecture at a glance

This page describes the planned data flow in `SPEC.md` §4. It is a map of the
intended tool, not a claim that every component exists yet.

Interactive diagrams:

- [System architecture](https://nigamelastic.github.io/cra-kit/cra-kit-architecture.html) — inputs, modules, and generated files.
- [Applicability outcomes](https://nigamelastic.github.io/cra-kit/cra-kit-branching.html) — the three possible results.

## The short version

1. You answer a few questions (`answers.yaml` or the interactive CLI).
2. `questionnaire.py` turns the answers into an applicability result:
   **likely in scope**, **likely out of scope**, or **needs more information**.
3. Obligation items live as YAML data in `content/obligations/`, never inside
   Python code. Each item has an official source URL.
4. `generators.py` filters those items by role and scope, then writes a
   `compliance/` folder containing the checklist, process templates,
   `status.json`, and `sources.md`.
5. `report.py` turns a generated folder into one self-contained HTML page.
6. Everything runs on your machine. There are no network calls in normal use.

## Rules the diagram encodes

- The questionnaire never returns a compliance verdict.
- Generators do not invent content; they only render approved YAML and Markdown.
- Every generated Markdown document begins with the disclaimer.
- Any date shown in content is marked **verify current status in the official text**.

The diagram was generated from the committed specification at revision
`59f100a69c2311b70231eaabee25cd770a2298a9`. Automated validation, delivery,
provenance, and browser checks passed. It has not been visually reviewed by a
human.
