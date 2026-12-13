# Security policy

cra-kit runs locally and does not collect personal or business data. It has no
server, no accounts, and no automatic uploads.

## Supported versions

Development builds only. There is no released stable version yet.

## Reporting a vulnerability

Please report potential vulnerabilities **privately**, not in a public issue.

Report it through GitHub's private vulnerability reporting:
https://github.com/nigamelastic/cra-kit/security/advisories/new

A maintainer will respond in the advisory thread. If the form is unavailable,
open a minimal public issue asking for a private channel; do not include
details of the vulnerability there.

Include:

- what you found and which file or version is affected;
- steps to reproduce, using local files only;
- the potential impact;
- any suggested fix.

You should receive an acknowledgement once a maintainer is assigned. Please do
not disclose the issue publicly until a fix or workaround is available.

## Scope

In scope: the Python generator, the CLI, template rendering, YAML parsing, and
local file handling.

Out of scope: third-party services, the content of external regulation pages,
and anything requiring network access. cra-kit intentionally makes no network
calls; a dependency that tries to do so is a bug.

## Safe handling of reports

Do not include real personal data, customer data, or confidential business
information in a report. A minimal reproduction is enough.
