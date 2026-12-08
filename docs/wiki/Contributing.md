# Contributing

Full guide: https://github.com/nigamelastic/cra-kit/blob/main/CONTRIBUTING.md

## Short version

1. Read `AGENTS.md`. It is authoritative.
2. Pick an issue or a task card in `TASKS.md`.
3. Branch from `main`: `task/T-0X-short-name` or `fix/short-name`.
4. Keep the rules: no legal advice, no verdicts, official sources only, local
   only, plain language.
5. Run the checks:

   ```bash
   .venv/bin/ruff check src tests
   .venv/bin/ruff format --check src tests
   .venv/bin/mypy --strict src
   PYTHONPATH=src .venv/bin/pytest
   ```

6. Open a PR into `main`. CI runs automatically.

Content and translations need a **human reviewer** even if tests pass.
Security issues go through `SECURITY.md`, never a public issue.
