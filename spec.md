# agent-ready Technical Specification (v1.0.0)

## 1. Overview & Scope

`agent-ready` is a deterministic AI-agent web discovery and readiness scanner, scaffolder, and 6-tool Stdio JSON-RPC 2.0 MCP server. It evaluates static web-root directories (`dist/`, `public/`), in-memory URL-to-content bundles, and live HTTP(S) origins against 12 machine-discovery pillars (EXP-024 + `llms.txt`) on a 100-point rubric.

## 2. 12-Pillar EXP-024 + `llms.txt` Discovery Specification

Every scan evaluates the following 12 pillars in canonical order (`PILLAR_SPECS`). Total maximum score is **100 points**.

| # | Pillar ID | Standard / Spec Ref | Max Pts | Canonical Endpoint(s) |
| :-: | :--- | :--- | :-: | :--- |
| 1 | `llms-txt` | `llms.txt / llms-full.txt` | 12 | `/llms.txt`, `/llms-full.txt` |
| 2 | `rfc9727-api-catalog` | RFC 9727 | 10 | `/.well-known/api-catalog` |
| 3 | `rfc8288-link-headers` | RFC 8288 | 8 | `/`, `/index.html` |
| 4 | `rfc9728-oauth-protected-resource` | RFC 9728 | 10 | `/.well-known/oauth-protected-resource` |
| 5 | `rfc8414-auth-discovery` | RFC 8414 | 8 | `/.well-known/oauth-authorization-server`, `/auth.md` |
| 6 | `sep1649-mcp-server-card` | SEP-1649 | 10 | `/.well-known/mcp/server-card.json` |
| 7 | `a2a-agent-card` | A2A v0.2 | 8 | `/.well-known/agent-card.json`, `/.well-known/agent.json` |
| 8 | `agent-skills-v020` | Agent Skills v0.2.0 | 8 | `/.well-known/agent-skills/index.json` |
| 9 | `web-bot-auth-jwks` | RFC 9421 / Web Bot Auth | 8 | `/.well-known/http-message-signatures-directory` |
| 10 | `ard-ai-catalog` | ARD / `urn:air` | 6 | `/.well-known/ai-catalog.json` |
| 11 | `webmcp-declarative` | WebMCP | 6 | `/.well-known/webmcp.json`, `/index.html` |
| 12 | `dns-aid-svcb` | DNS-AID | 6 | `/.well-known/dns-aid.json` |

## 3. 100-Point Scoring Rubric & Grading

### 3.1 Per-Pillar Scoring Rules

- **`llms-txt` (12 pts):** `0` if `/llms.txt` is missing or returns SPA HTML. `+6` for `md_headings >= 1` (`# `, `## `, `### `), `+4` for `md_links >= 1` (`[label](url)`), `+2` if `/llms-full.txt` is present and not SPA HTML.
- **`rfc9727-api-catalog` (10 pts):** `0` if missing or SPA HTML/invalid JSON; `10` if `linkset` is a non-empty list; `4` (partial) if valid JSON object without a non-empty `linkset` list.
- **`rfc8288-link-headers` (8 pts):** `8` if HTTP `Link` header or HTML `<link>` tags expose `>= 1` RFC 8288 relation (`api-catalog`, `service-desc`, `describedby`, `oauth-protected-resource`); `0` otherwise.
- **`rfc9728-oauth-protected-resource` (10 pts):** `10` if JSON has non-empty string `resource` and non-empty list `authorization_servers`; `4` (partial) if JSON is valid but missing either field; `0` if missing/HTML/invalid JSON.
- **`rfc8414-auth-discovery` (8 pts):** `8` if `/.well-known/oauth-authorization-server` JSON contains `issuer` and `token_endpoint`; `4` (partial) if JSON is valid without both fields; `6` (partial) if `/auth.md` is non-empty and not SPA HTML; `0` otherwise.
- **`sep1649-mcp-server-card` (10 pts):** `10` if JSON has `name`, `version`, and (`endpoints` or `transport`); `5` (partial) if JSON is valid without all required keys; `0` if missing/HTML/invalid JSON.
- **`a2a-agent-card` (8 pts):** `8` if `/.well-known/agent-card.json` (or `agent.json`) has `name`, `url`, and `capabilities` dict; `4` (partial) if JSON is valid without those fields; `0` otherwise.
- **`agent-skills-v020` (8 pts):** `8` if `skills` is a non-empty list of objects, each with a 64-hex `sha256` digest matching the UTF-8 content of any local `url` path in the bundle; `4` (partial) if `sha256` format is invalid; `3` (partial) if `skills` is empty/malformed; `2` (fail) on SHA-256 mismatch.
- **`web-bot-auth-jwks` (8 pts):** `8` if `keys` list contains at least one object with `kty == "OKP"` and `crv == "Ed25519"`; `3` (partial) if valid JSON without an Ed25519 OKP key; `0` otherwise.
- **`ard-ai-catalog` (6 pts):** `6` if raw JSON contains `urn:air:` or object has `resources` or `agentmap`; `3` (partial) if valid JSON without those fields; `0` otherwise.
- **`webmcp-declarative` (6 pts):** `6` if `/.well-known/webmcp.json` has a non-empty `tools` list, OR HTML at `/index.html` or `/` has `webmcp_signals >= 1`; `0` otherwise.
- **`dns-aid-svcb` (6 pts):** `6` if `/.well-known/dns-aid.json` has a non-empty `records` list; `3` (partial) if valid JSON without `records`; `0` otherwise.

### 3.2 Letter Grades & CI Gate

- **Grades (`compute_grade`):** `A+` (`>= 95`), `A` (`>= 85`), `B` (`>= 75`), `C` (`>= 60`), `D` (`>= 40`), `F` (`< 40`).
- **CI Gate:** `passed = (score >= min_score)` (default `min_score = 80`).
- **SARIF 2.1.0:** Every pillar with `points < max_points` emits a SARIF result (`level: "error"` when `points == 0`, `"warning"` when `0 < points < max_points`).

## 4. SPA `try_files` HTML Trap Formalization

Single-Page Applications (SPAs) commonly configure reverse-proxy fallbacks such as Nginx `try_files $uri /index.html` that return HTTP `200 OK` with `index.html` for unknown `/.well-known/*` or `/llms.txt` paths.

The Pure Safe Rust worker (`agent-ready-worker`, `#![forbid(unsafe_code)]`) and its 1:1 Python fallback (`rust_core/fallback.py`) detect this trap deterministically before JSON/Markdown parsing:

```text
is_html_spa(raw) :=
    lstrip(lower(raw)).startswith("<!doctype html")
    OR lstrip(lower(raw)).startswith("<html")
    OR '<div id="root"' in lower(raw)
    OR '<div id="app"' in lower(raw)
```

When `is_html_spa == true`:
- `_parse_json_safe` immediately returns `(None, "SPA HTML fallback returned instead of JSON (check try_files routing)")`, awarding `0` points (`status = "fail"`).
- `_eval_llms_txt` immediately returns `(0, "fail", "/llms.txt returned HTML instead of Markdown")`.

### 4.1 Rust-Python 1:1 Parity Metrics (`PayloadMetrics`)

Both `agent-ready-worker` (hex-framed stdio) and `inspect_payload_py` compute bit-identical `PayloadMetrics`:
- `fnv64_hex`: 64-bit FNV-1a (`offset=0xcbf29ce484222325`, `prime=0x100000001b3`) over UTF-8 bytes.
- `is_html_spa`: Boolean SPA fallback flag.
- `rfc8288_links`: Count of `Link:` or `<link` lines matching `api-catalog`, `service-desc`, `describedby`, or `oauth-protected-resource`.
- `webmcp_signals`: Occurrences of `modelContext.registerTool`, `modelContext.provideContext`, and `"webmcp"` (case-insensitive).
- `md_headings`: Lines starting with `# `, `## `, or `### ` after `lstrip()`.
- `md_links`: Count of `[label](url)` pairs with non-empty `(url)`.
- `byte_len`: UTF-8 byte length.

## 5. SSRF Threat Model (`validate_public_url` & `scan_url`)

When scanning live HTTP(S) origins (`scan_url`), `agent-ready` enforces an SSRF guard before any socket connection:

1. **Scheme Enforcement:** Only `http` and `https` schemes with a non-empty `hostname` are permitted.
2. **Hostname Blocklist:** `localhost` and `localhost.localdomain` are rejected unless `allow_local=True`.
3. **DNS & IP Range Filtering:** If `allow_local=False`, the hostname is parsed as an IP literal or resolved via `socket.getaddrinfo()`. Every resolved IP address is rejected if `ip.is_private`, `ip.is_loopback`, `ip.is_link_local`, `ip.is_reserved`, or `ip.is_multicast` is `True`.
4. **Fetch Bounds:** Requests use a 15.0s default timeout (`timeout=15.0`), explicit `AgentReadyScanner/1.0` `User-Agent`, and a hard `512,000`-byte read cap per endpoint.

## 6. CLI & 6-Tool Stdio JSON-RPC 2.0 MCP Contract

### 6.1 CLI Commands (`agent-ready`)

- `agent-ready scan <target> [--min-score 80] [--ci] [--format json|markdown|sarif|prompt] [--allow-local]`
- `agent-ready scaffold <out_dir> [--base-url https://example.com] [--name "Example Service"]`
- `agent-ready pillars`
- `agent-ready mcp` (or `agent-ready-mcp`)

### 6.2 MCP Server Contract (`protocolVersion: "2024-11-05"`, `MAX_MCP_CHARS = 8000`)

All responses are serialized as JSON and truncated to `8000` characters (`MAX_MCP_CHARS`).

| Tool Name | Input Arguments | Output |
| :--- | :--- | :--- |
| `agent_ready_scan_dir` | `path` (str), `min_score` (int, default `80`) | `ScanReport` dict |
| `agent_ready_scan_bundle` | `files` (dict[str, str]), `headers` (dict), `min_score` (int) | `ScanReport` dict |
| `agent_ready_remediate` | `path` (str), `min_score` (int, default `80`) | `{"score": int, "prompt": str}` |
| `agent_ready_scaffold` | `out_dir` (str), `base_url` (str), `service_name` (str) | `{"created_count": int, "files": list[str]}` |
| `agent_ready_pillars` | `{}` | `{"pillars": list[PillarSpec]}` |
| `agent_ready_sarif` | `path` (str) | SARIF 2.1.0 JSON object |
