# 0002: Local-first Python CLI

- **Status:** accepted
- **Date:** 2026-12-08

## Context

Users may answer questions about their product and business. Collecting that
would create privacy obligations, hosting costs and a reason to distrust the
tool. The CRA content is static text, so no server is needed to compute it.

## Decision

Ship a Python 3.12+ command-line tool that runs entirely on the user's machine.
No accounts, no telemetry, no uploads. Tests and every CLI command block
network access. Output is written to a folder the user chooses.

## Consequences

- Privacy is structural, not a policy promise.
- No hosting or accounts to build or secure.
- Distribution is through a package install, not a web app.
- Anything needing a server (sync, shared dashboards) is out of scope.
