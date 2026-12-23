# Security

Policy and private reporting: https://github.com/nigamelastic/cra-kit/blob/main/SECURITY.md

Latest audit: https://github.com/nigamelastic/cra-kit/blob/main/docs/security-audit.md

## Summary

- No server, accounts, telemetry or uploads. Everything runs locally.
- Tests and every CLI command block TCP, UDP sends and DNS lookups.
- Content is loaded with `yaml.safe_load`; generated files use `0600`
  permissions and refuse symlink targets.
- Obligation sources are restricted to official EU HTTPS hosts, and source
  URLs are validated strictly in the schema, runtime model, ledger and
  generators.
- Obligation items are validated at runtime against the documented content
  shape (`ObligationItem`, mirroring `content/items.schema.json`).
- HTML reports use a restrictive CSP, no-referrer policy and official-only
  source links.
- Workflows are SHA-pinned (enforced by repository policy), do not persist git
  credentials, and require the CodeQL check; Dependabot groups CodeQL updates.
- Report vulnerabilities **privately**, never in a public issue.

Private reporting: https://github.com/nigamelastic/cra-kit/security/advisories/new
