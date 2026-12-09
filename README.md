# agent-ready

Websites silently break AI agents when `.well-known` discovery endpoints fall back to SPA HTML or omit `llms.txt`, RFC 9727/9728, MCP server cards, and Bot Auth JWKS. `agent-ready` scores static directories, bundles, and live origins across 12 protocols (0–100) with a Pure Safe Rust core and 6-tool Stdio MCP server.

## Quickstart

```bash
pip install -e .
agent-ready scaffold ./dist --base-url https://example.com --name "Example API"
agent-ready scan ./dist --ci --min-score 90
```

## 12 Scored Discovery Pillars (100 Points)

| Pillar | Standard | Weight |
| :--- | :--- | :-: |
| `llms-txt` | `llms.txt` & `llms-full.txt` | 12 |
| `rfc9727-api-catalog` | RFC 9727 API Catalog Linkset | 10 |
| `rfc8288-link-headers` | RFC 8288 Web Linking | 8 |
| `rfc9728-oauth-protected-resource` | RFC 9728 Protected Resource Metadata | 10 |
| `rfc8414-auth-discovery` | RFC 8414 Auth Discovery / `auth.md` | 8 |
| `sep1649-mcp-server-card` | SEP-1649 MCP Server Card | 10 |
| `a2a-agent-card` | A2A Agent Card | 8 |
| `agent-skills-v020` | Agent Skills v0.2.0 (`sha256` verified) | 8 |
| `web-bot-auth-jwks` | Ed25519 Web Bot Auth JWKS | 8 |
| `ard-ai-catalog` | ARD `ai-catalog.json` | 6 |
| `webmcp-declarative` | WebMCP `registerTool` / `webmcp.json` | 6 |
| `dns-aid-svcb` | DNS-AID `SVCB`/`HTTPS` Manifest | 6 |

## CLI & MCP Usage

- `agent-ready scan <dir_or_url> --ci --min-score 80 --format json|markdown|sarif|prompt`
- `agent-ready scaffold <out_dir> --base-url https://example.com`
- `agent-ready pillars`
- `agent-ready mcp` (or `agent-ready-mcp`)

## When NOT to Use

Do **not** use `agent-ready` to audit local Git repository coding readiness (use `donegate`) or to scan third-party agent skill Markdown for prompt-injection exploits (use `skill-scanner`). `agent-ready` specifically audits web origin and static `dist/` AI-agent discovery surfaces.
