# Architecture

Full detail: https://github.com/nigamelastic/cra-kit/blob/main/docs/architecture.md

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

- Content is data (YAML), never embedded in Python logic.
- The questionnaire never outputs a compliance verdict.
- Generators render approved content; they do not invent it.
- No network access in normal paths or tests.

Interactive diagrams: `docs/cra-kit-architecture.html` and
`docs/cra-kit-branching.html` in the repository.
