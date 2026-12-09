# agent-ready

Websites silently break AI agents when `.well-known` discovery endpoints fall back to SPA HTML or omit `llms.txt`, RFC 9727/9728, MCP server cards, and Bot Auth JWKS. `agent-ready` scores static directories, bundles, and live origins across 12 protocols (0–100) with a Pure Safe Rust core and 6-tool Stdio MCP server.

See [spec.md](spec.md) (mirrored at [docs/spec.md](docs/spec.md)) for the full 100-point rubric, SSRF threat model, SPA HTML trap formalization, and MCP contract.

## Why Teams Need This — User & Customer Pain Points Solved

| Team / Buyer Pain | Root Cause | How `agent-ready` Solves It |
| :--- | :--- | :--- |
| **Silent SPA HTML Fallback** | Nginx/CDN `try_files $uri /index.html` returns HTTP 200 HTML for `/.well-known/*` and `/llms.txt`. | Pure Safe Rust worker (`agent-ready-worker`) flags `<!doctype html`, `<html`, `#root`, and `#app` traps before JSON parsing, awarding `0` points with exact remediation hints. |
| **Fragmented Discovery Specs** | Teams struggle to track 12 evolving standards (`llms.txt`, RFC 9727/9728/8414/8288, SEP-1649, A2A, WebMCP, DNS-AID). | `scaffold` generates a 100/100 compliant `.well-known/` + `llms.txt` bundle; `scan` scores every pillar on a deterministic 0–100 rubric. |
| **Unverified Skill Integrity** | Agent Skills v0.2.0 indexes break silently when `sha256` digests drift from hosted skill files. | `_eval_agent_skills` verifies 64-hex `sha256` digests against local bundle contents and fails on mismatch. |
| **SSRF Risk in Live Scanners** | Scanning user-supplied URLs can probe cloud metadata (`169.254.169.254`) or internal RFC 1918 services. | `validate_public_url` resolves DNS and blocks loopback, private, link-local, reserved, and multicast IPs before any socket opens. |
| **CI/CD & Agent Gate Gaps** | Manual spot-checks miss regressions during frontend deploys. | `--ci --min-score 90 --format sarif` exports SARIF 2.1.0 for GitHub Code Scanning; `agent-ready-mcp` exposes 6 bounded JSON-RPC tools. |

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

## Runnable Examples (CLI, Python SDK, MCP JSON-RPC)

### CLI

```bash
agent-ready pillars
agent-ready scan ./dist --ci --min-score 80 --format markdown
agent-ready scan https://example.com --format sarif
```

### Python SDK

```python
from pathlib import Path
from agent_ready.remediation import scaffold_well_known
from agent_ready.scanner import scan_directory

scaffold_well_known(Path("./dist"), base_url="https://example.com", service_name="Example API")
report = scan_directory(Path("./dist"), min_score=90)
print(report.score, report.grade, report.passed)
```

### Stdio MCP JSON-RPC 2.0

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"agent_ready_pillars","arguments":{}}}' | agent-ready-mcp
```

## When NOT to Use

Do **not** use `agent-ready` to audit local Git repository coding readiness (use `donegate`) or to scan third-party agent skill Markdown for prompt-injection exploits (use `skill-scanner`). `agent-ready` specifically audits web origin and static `dist/` AI-agent discovery surfaces.
