# Security

Policy and private reporting: https://github.com/nigamelastic/cra-kit/blob/main/SECURITY.md

Latest audit: https://github.com/nigamelastic/cra-kit/blob/main/docs/security-audit.md

## Summary

- No server, accounts, telemetry or uploads. Everything runs locally.
- Tests and every CLI command block network access.
- Content is loaded with `yaml.safe_load`; generated files use `0600`
  permissions.
- Obligation sources are restricted to official EU hosts.
- Obligation items are validated at runtime against the documented content
  shape (`ObligationItem`, mirroring `content/items.schema.json`).
- Report vulnerabilities **privately**, never in a public issue.

Private reporting: https://github.com/nigamelastic/cra-kit/security/advisories/new
