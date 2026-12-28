# Changelog

## [1.0.1] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## 1.0.0 (2026-12-09)

- Initial standalone OSS release of `agent-ready`.
- 12-pillar EXP-024 + `llms.txt` static/CI & live-URL scanner with SSRF guard.
- Pure Safe Rust worker (`agent-ready-worker`) with 1:1 Python fallback.
- Automated `.well-known/` scaffolder, remediation prompt generator, SARIF export, and 6-tool Stdio MCP server.
