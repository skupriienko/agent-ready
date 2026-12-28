# Architecture — `agent-ready`

**`agent-ready`** (`v1.0.1`, `Apache-2.0`, `requires-python = ">=3.10"`, `dependencies = []`) is a **static CI/CD and live-URL scanner** for **AI agent web readiness**: validating `llms.txt`, **RFC 9727/9728**, **MCP server cards**, **A2A**, **WebMCP**, and **Bot Auth** with a Pure Safe Rust parity core (`src/agent_ready/rust_core/`) and a Stdio MCP server (`agent-ready-mcp`).

## Dual-Plane System Topology

```text
+------------------------------------------------------------------------------+
|                       Client & CI/CD Entrypoints                             |
|   CLI: agent-ready (agent_ready.cli:main)  |  MCP: agent-ready-mcp           |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
|                  Python Control Plane (src/agent_ready/)                     |
|   scanner.py   — static repo & live-URL readiness checks                     |
|                  (`llms.txt`, RFC 9727/9728, MCP cards, A2A, WebMCP, Auth)   |
|   rust_core/   — Pure Safe Rust dispatch + fallback.py (1:1 parity)          |
+--------------------+----------------------------------+----------------------+
                     |                                  |
                     v                                  v
+------------------------------------+  +--------------------------------------+
|   Pure Safe Rust Core (rust/)      |  |   Target Surface (Repo / Live URL)   |
|   #![forbid(unsafe_code)]          |  |   llms.txt | /.well-known/mcp.json   |
|   Zero external Rust crates        |  |   RFC 9727/9728 | A2A | WebMCP       |
+--------------------+---------------+  +------------------+-------------------+
                     |                                     |
                     +------------------+------------------+
                                        v
+------------------------------------------------------------------------------+
|                  Structured Readiness Report & CI Exit Code                  |
|   Pass/Fail gate | Actionable findings | Security & Bot Auth hygiene checks  |
+------------------------------------------------------------------------------+
```

## Core Scanning Planes

### 1. `llms.txt` Specification Scanner (`src/agent_ready/scanner.py`)
- Validates presence and structure of `llms.txt` (H1 title, blockquote summary, clean Markdown links, optional `llms-full.txt`).
- Works both statically against local repository/build artifacts in CI and against live URLs.

### 2. RFC 9727 / RFC 9728 Discovery & Auth Metadata
- Inspects API catalog and OAuth protected-resource metadata endpoints defined by RFC 9727 and RFC 9728.
- Catches missing or misconfigured agent discovery metadata before deploying breaking changes.

### 3. MCP Server Cards, A2A & WebMCP
- Checks discoverable MCP server manifests (e.g., `/.well-known/mcp.json`), Agent-to-Agent (`A2A`) metadata, and `WebMCP` readiness signals.
- Ensures autonomous agents can discover capabilities reliably without scraping human HTML pages.

### 4. Bot Auth & Security Hygiene
- Evaluates bot authentication declarations and security posture so legitimate AI agents can authenticate cleanly without weakening access controls.

### 5. Dual-Engine Rust/Python Parity (`src/agent_ready/rust_core/`)
- Zero runtime Python dependencies (`dependencies = []`, `requires-python = ">=3.10"`).
- `src/agent_ready/rust_core/fallback.py` provides an exact pure-Python fallback whenever the compiled Rust worker is absent.

## Key Source Modules & Symbols

| Module / Path | Primary Responsibility | Key Symbols / Contracts |
| :--- | :--- | :--- |
| `src/agent_ready/scanner.py` | Static & live-URL readiness scanner | `mutmut` target, `llms.txt`, RFC 9727/9728, MCP/A2A/WebMCP |
| `src/agent_ready/rust_core/fallback.py` | Exact pure-Python fallback | `mutmut` target, 1:1 parity with Rust core |
| `src/agent_ready/cli.py` | CLI entrypoint | `agent_ready.cli:main` (`agent-ready`) |
| `src/agent_ready/mcp_server.py` | Stdio MCP server entrypoint | `agent_ready.mcp_server:main` (`agent-ready-mcp`) |
| `examples/` | Runnable readiness scan examples | Shipped in `mutmut` `also_copy` |
| `tests/` | Unit, integration, property & fuzz suites | `pytest -W error`, `hypothesis>=6.100.0`, `fuzz_long` |

## AIAG-VDA FMEA Failure Mode Matrix

| Failure Mode | Potential Effect | Severity | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Missing or malformed `llms.txt` | Agents fail to discover site docs | Medium | High | High | Static + live-URL `llms.txt` check in `scanner.py` |
| Broken RFC 9727/9728 metadata | OAuth/API discovery failures for agents | High | Medium | High | Explicit RFC 9727/9728 validation rules |
| Missing MCP server card / A2A metadata | Agent cannot enumerate tools | Medium | High | High | Manifest presence & schema checks |
| Exposed/misconfigured Bot Auth policy | Blocked legitimate agents or weak auth | High | Medium | Medium | Bot Auth hygiene checks |
| Missing compiled Rust worker | Broken CI invocation | Low | Medium | High | Pure-Python fallback in `rust_core/fallback.py` |
| Divergent Rust vs Python verdicts | Inconsistent CI pass/fail | High | Low | High | `mutmut` + `hypothesis` differential testing |
| Live-URL check flakiness in offline CI | False CI failures | Medium | Medium | High | Static repo scan mode for offline pipelines |
| Misuse as dynamic penetration tester | Unchecked runtime vulnerabilities | High | Low | Medium | Pair with runtime DAST / AppSec tooling |

## Verification & Quality Gates

- **Tests:** `pytest` (`testpaths = ["tests"]`, `pythonpath = ["src"]`, `addopts = "-W error"`, `hypothesis>=6.100.0`, `fuzz_long`).
- **Static Checks:** `ruff` (`line-length = 100`, `target-version = "py310"`), `mypy` (`warn_return_any = true`), `bandit>=1.7.0`.
- **Mutation Testing:** `mutmut` targeting `src/agent_ready/scanner.py` and `src/agent_ready/rust_core/fallback.py`.
- **License:** `Apache-2.0` (`LICENSE`, `NOTICE`).

## Operational & Scope Boundaries

- `agent-ready` verifies **agent web/API discoverability and metadata conformance** (`llms.txt`, RFC 9727/9728, MCP cards, A2A, WebMCP, Bot Auth).
- It does **not** rewrite OpenAPI prose, generate MCP servers automatically, or replace runtime WAF/DAST security testing.

## Appendix: Package Metadata

- **Version:** `1.0.1` (`Development Status :: 5 - Production/Stable`).
- **Entrypoints:** `agent-ready = "agent_ready.cli:main"`, `agent-ready-mcp = "agent_ready.mcp_server:main"`.
- **Python Support:** `3.10`, `3.11`, `3.12`, `3.13` (`dependencies = []`).
- **Repository:** `https://github.com/skupriienko/agent-ready`.
- **Issue Tracker:** `https://github.com/skupriienko/agent-ready/issues`.
- **Keywords:** `ai-agents`, `llms-txt`, `mcp`, `rfc9727`, `rfc9728`, `webmcp`, `a2a`, `security`, `rust`.
- **Static Typing:** `py.typed` and `rust_core/py.typed` packaged.
- **License Files:** `LICENSE` and `NOTICE` included in distributions.
- **CI Mode:** Run static checks offline on every PR, live-URL scans post-deploy.
- **MCP Mode:** `agent-ready-mcp` lets coding agents self-audit repo/site readiness.
- **Parity Guarantee:** `rust_core/fallback.py` matches the Rust worker deterministically.
- **Security Discipline:** `bandit>=1.7.0` included in `[project.optional-dependencies].dev`.
- **Maintainer:** Serhii Kupriienko (`@skupriienko`).
- **Documentation Sync:** Keep `README.md` matrix aligned with `docs/COMPETITIVE_RESEARCH.md`.
- **Mutation Coverage:** Both `scanner.py` and `rust_core/fallback.py` are mutation-tested.
- **Build Backend:** `setuptools>=75.0.0`.
- **Distribution:** Pure Python wheel with optional Rust worker acceleration.
- **Zero Runtime Deps:** Eliminates Node.js/npx supply-chain overhead in Python CI.
