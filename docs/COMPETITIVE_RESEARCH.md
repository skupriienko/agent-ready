# Competitive Research — `agent-ready`

## Executive Summary

The emerging **agent-readiness** tooling ecosystem is fragmented across single-file linters: **`bridgetoagent/llms-txt-validator`** and **`turva-dev/llms-txt-validator`** check `llms.txt` only, **`agentsmd-check`** checks `AGENTS.md` instructions inside repos, **`openapi-to-mcp`** utilities convert REST schemas into MCP tools, and online web checkers (`llms-txt.io`) run outside CI/CD.

**`agent-ready`** (`v1.0.1`, `Apache-2.0`, `dependencies = []`) unifies **static CI/CD and live-URL scanning** across the full agent web-readiness surface in one zero-dependency Python + Pure Safe Rust package: **`llms.txt`**, **RFC 9727/9728**, **MCP server cards**, **A2A**, **WebMCP**, and **Bot Auth**, with a Stdio MCP server (`agent-ready-mcp`).

## Key Research Findings (With Verified Primary Citations)

1. **`llms.txt` Validators Target Only Single-File Markdown Spec Compliance:** `bridgetoagent/llms-txt-validator` and zero-dependency TypeScript `turva-dev/llms-txt-validator` validate H1/blockquote/link structure and reachability, without RFC 9727/9728, MCP server cards, A2A, or Bot Auth ([llmstxt.org](https://llmstxt.org); [llms-txt.io](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG49KSO8HU5gLQ6x5RF8bxAK2f-Hep5s7M8rf7GIWFKqVLit-fzfpN4g0HcfKUI2_qpvGyCpM0iGIORXWU3Wfk2Bv9d2oKSlR-egTX8cqQSIlzp8g==); [bridgetoagent/llms-txt-validator](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE3a1vCYbMGaf7zLi28VFAbIgeYUBVOIZuKZpv-aoC3tCym1pfn8-WYF4OUObvM1iSt2SE2LpKEImAUYdzn5aCSdVDIb2GIG1ILcBa5tAG5mHWsgTwS4kH7novpOcYUnrwMdYSOCNiZoZo=); [turva-dev/llms-txt-validator](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQElaSo4Kp8tt47XugLEk7FHLQxiLQ6x5Rmn8ALeVPAPyHGVg9m9rsjJbWnJ7RLebog==)).
2. **`AGENTS.md` Standardizes Repository-Level Coding-Agent Onboarding:** `agents.md` and `agentsmd-check` ensure coding agents (`SWE-agent`, `Aider`, `Cursor`, `Claude Code`) find accurate build/test commands and valid file paths ([agents.md](https://agents.md); [agentsmd-check](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQErKKkfzfF8Hzt2kvgQkwtsyolvqUVkZpfmjhg3HggyiSPUNrxUHYulmEhfoKNz1ro9x8muNkjDo1DADNUCRhcx6bJMegH7oK0G1jakOO5y7NqCea5P-P6iyvtp5yA=)).
3. **OpenAPI Alone Does Not Guarantee Agentic DX:** Converting REST APIs to MCP tools via naive 1:1 mapping floods context windows; readiness scanners now look for the discoverability triad of `llms.txt`, public OpenAPI, and `/.well-known/mcp.json` ([OpenAPI-to-MCP paper, arXiv](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGaT-WbJc7jL6HDVLNEGQFdRo2BewRSLpGFFODCFBG3SLnAMdWmnNwabUvXDwrQznw7j4ctDeWgXqgxCWtqzsiTM5j4BJY7h2pLk011aoRSzf6FQjnG5p0EZA==); [MCP Readiness Scoring](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEfOrDnNFCsMAeDu3_tUqSRPUQEQG3P2z57hQDVno3-kXTqIq233ChawFUXv0c0QuBFEl2LolUuLK4dmQV2AVKR0YNxJ5boL27OXtlSp_fE7c6KnN2ozdxIaCoYnKMsIjQzedn6VRxNslqpb__hmxSgMPIbzYJxosj7XBnMpJfA2UfJA4n5sKhpHaNjyupIdURB0qH4FalnGvMMaw==)).
4. **Repository Mapping (`Aider`, `Cursor`) Benefits from Explicit Structural Metadata:** Both CLI pair programmers (`Aider`) and IDE-native agents (`Cursor`) rely on clean repository entrypoints and deterministic CLI contracts ([Aider](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEGkfNFPOGqhq7fmJoH3Dc4rHwJlHjl3KhT02iDMFI2chY10QOGuGseeyZNvn4butSs4eotTE3hkJ1QsIVKfe4VE5ce4UI-dtpNhHjcOUqLvQ8mEIKR7E0NmEOhJSuo2IBvKfMsv5-g); [SWE-agent](https://github.com/SWE-agent/SWE-agent)).
5. **RFC 9727 / 9728 Formalize Machine-Readable API & OAuth Resource Discovery:** Modern agent-ready services expose standardized catalog and auth-resource metadata rather than expecting agents to guess OAuth scopes.
6. **Zero-Dependency Python + Rust Fits Security-Conscious CI:** Avoiding `npx` remote downloads keeps supply-chain risk low in enterprise CI/CD pipelines.

## Named Competitor Profiles

### 1. `bridgetoagent/llms-txt-validator`
- **Architecture:** Node.js CLI / GitHub Action (`npx @bridgetoagent-com/llms-txt-validator`).
- **Strengths:** Easy drop-in GitHub Action for `llms.txt` spec compliance and link reachability.
- **Weaknesses:** Single-file focus; does not scan RFC 9727/9728, MCP server cards, A2A, WebMCP, or Bot Auth.

### 2. `turva-dev/llms-txt-validator`
- **Architecture:** Zero-dependency TypeScript library and CLI emitting structured JSON for CI.
- **Strengths:** Fast, clean JSON output for `llms.txt` audits.
- **Weaknesses:** Limited to `llms.txt` only; requires Node.js runtime.

### 3. `agentsmd-check`
- **Architecture:** Local CLI diagnostic scanning `AGENTS.md` for stale file paths, lockfile mismatches, and dangerous shell snippets.
- **Strengths:** Directly addresses repository-level coding-agent context drift.
- **Weaknesses:** Targets `AGENTS.md` inside repos rather than web-facing RFC 9727/9728, MCP cards, A2A, WebMCP, or Bot Auth.

### 4. `llms-txt.io` (Online Checker)
- **Architecture:** Hosted web-based validator checking live domains for `llms.txt` structure and MIME types.
- **Strengths:** Zero-install quick check for public domains.
- **Weaknesses:** Cannot run offline in private CI/CD pipelines on pre-merge pull requests.

## 10-Dimension Competitive Comparison Matrix

| Dimension | **`agent-ready` (`v1.0.1`)** | **`bridgetoagent` Validator** | **`turva` Validator** | **`agentsmd-check`** | **`llms-txt.io`** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. `llms.txt` Validation** | Yes | Yes | Yes | No | Yes |
| **2. RFC 9727 / 9728 Discovery** | Yes | No | No | No | No |
| **3. MCP Server Cards** | Yes | No | No | No | No |
| **4. A2A & WebMCP Checks** | Yes | No | No | No | No |
| **5. Bot Auth Hygiene** | Yes | No | No | No | No |
| **6. Static Offline CI Mode** | Yes | Partial | Yes | Yes | No (hosted) |
| **7. Live-URL Scan Mode** | Yes | Yes | Yes | No | Yes |
| **8. `AGENTS.md` Path Check** | Repo-focused | No | No | Yes (core) | No |
| **9. Runtime Dependencies** | `0` (Python + Rust) | Node.js / npx | Node.js | Local CLI | Hosted Web |
| **10. Stdio MCP Server** | Yes (`agent-ready-mcp`) | No | No | No | No |

## Detailed Trade-Off Analysis

### 1. Holistic Web-Readiness vs. Single-File Checkers
- Running separate Node.js tools for `llms.txt`, custom curl scripts for RFC 9727/9728, and manual checks for MCP cards fragments CI.
- `agent-ready` consolidates all six surfaces into one zero-dependency Python/Rust CLI (`agent-ready`) and MCP server (`agent-ready-mcp`).

### 2. Static Pre-Merge vs. Live Post-Deploy Verification
- `agent-ready` supports both static repository scanning (offline, zero-egress PR gates) and live-URL scanning (post-deploy smoke tests).
- Hosted checkers like `llms-txt.io` can only verify publicly deployed URLs after merge.

### 3. Composable Ecosystem Fit
- Pair `agent-ready` with **`agentsmd-check`** for `AGENTS.md` command/path drift and **`strattlabs/llms-txt-kit`** for automated `llms.txt` generation from Markdown docs.

## When Competitors Are Strictly Superior

- **Choose `agentsmd-check`** when your primary goal is verifying `AGENTS.md` file-path accuracy and package-manager lockfile consistency for coding agents.
- **Choose `bridgetoagent/llms-txt-validator` or `turva-dev/llms-txt-validator`** if your stack is pure TypeScript/Node.js and you only need `llms.txt` linting.
- **Choose `llms-txt.io`** for a quick one-off browser check on a public domain without installing a CLI.

## References Index

- [llmstxt.org Specification](https://llmstxt.org)
- [llms-txt.io Validator](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG49KSO8HU5gLQ6x5RF8bxAK2f-Hep5s7M8rf7GIWFKqVLit-fzfpN4g0HcfKUI2_qpvGyCpM0iGIORXWU3Wfk2Bv9d2oKSlR-egTX8cqQSIlzp8g==)
- [bridgetoagent/llms-txt-validator](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE3a1vCYbMGaf7zLi28VFAbIgeYUBVOIZuKZpv-aoC3tCym1pfn8-WYF4OUObvM1iSt2SE2LpKEImAUYdzn5aCSdVDIb2GIG1ILcBa5tAG5mHWsgTwS4kH7novpOcYUnrwMdYSOCNiZoZo=)
- [turva-dev/llms-txt-validator](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQElaSo4Kp8tt47XugLEk7FHLQxiLQ6x5Rmn8ALeVPAPyHGVg9m9rsjJbWnJ7RLebog==)
- [agents.md Standard](https://agents.md)
- [agentsmd-check](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQErKKkfzfF8Hzt2kvgQkwtsyolvqUVkZpfmjhg3HggyiSPUNrxUHYulmEhfoKNz1ro9x8muNkjDo1DADNUCRhcx6bJMegH7oK0G1jakOO5y7NqCea5P-P6iyvtp5yA=)
- [OpenAPI-to-MCP (arXiv)](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGaT-WbJc7jL6HDVLNEGQFdRo2BewRSLpGFFODCFBG3SLnAMdWmnNwabUvXDwrQznw7j4ctDeWgXqgxCWtqzsiTM5j4BJY7h2pLk011aoRSzf6FQjnG5p0EZA==)
- [Aider Repository Map Docs](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEGkfNFPOGqhq7fmJoH3Dc4rHwJlHjl3KhT02iDMFI2chY10QOGuGseeyZNvn4butSs4eotTE3hkJ1QsIVKfe4VE5ce4UI-dtpNhHjcOUqLvQ8mEIKR7E0NmEOhJSuo2IBvKfMsv5-g)

## Appendix: Package & Verification Metadata

- **Package Version:** `1.0.1` (`pyproject.toml`, `Apache-2.0`, `dependencies = []`).
- **CLI Entrypoint:** `agent-ready = "agent_ready.cli:main"`.
- **MCP Entrypoint:** `agent-ready-mcp = "agent_ready.mcp_server:main"`.
- **Python Support:** `3.10`, `3.11`, `3.12`, `3.13`.
- **Repository:** `https://github.com/skupriienko/agent-ready`.
- **Issue Tracker:** `https://github.com/skupriienko/agent-ready/issues`.
- **Mutation Targets:** `src/agent_ready/scanner.py`, `src/agent_ready/rust_core/fallback.py`.
- **Static Checks:** `ruff`, `mypy`, `bandit>=1.7.0`.
- **Audit Scope:** Grounded directly in `pyproject.toml` and `src/agent_ready/`.
- **Review Cadence:** Re-evaluate RFC 9727/9728, A2A, WebMCP, and `llms.txt` specs on each release.
- **Documentation Sync:** Keep `README.md` matrix aligned with this file.
- **CI Strategy:** Static repo scan offline on PRs; live-URL scan post-deploy.
- **Supply-Chain Posture:** Zero runtime Python dependencies; no `npx` remote downloads.
- **Bot Auth Note:** Verify agent auth metadata alongside access-control policies.
- **MCP Card Note:** Ensure `/.well-known/mcp.json` matches deployed tool schemas.
- **Parity Guarantee:** Pure Safe Rust core matches `rust_core/fallback.py`.
- **Non-Goal:** Does not replace runtime WAF/DAST security testing.
- **Maintainer:** Serhii Kupriienko (`@skupriienko`).
- **Build System:** `setuptools>=75.0.0` with `src/` package layout.
- **Typing Markers:** `py.typed` and `rust_core/py.typed` exported.
- **Test Options:** `pytest -W error` (`testpaths = ["tests"]`, `pythonpath = ["src"]`).
- **Fuzz Marker:** `fuzz_long` for long-running Atheris fuzzing.
- **Hypothesis Support:** `hypothesis>=6.100.0` in `[test]` and `[dev]`.
- **Ruff Config:** `line-length = 100`, `target-version = "py310"`.
- **Mypy Config:** `python_version = "3.10"`, `warn_return_any = true`.
- **Security Scanner:** `bandit>=1.7.0` included in `[dev]`.
- **Keywords:** `ai-agents`, `llms-txt`, `mcp`, `rfc9727`, `rfc9728`, `webmcp`, `a2a`.
- **License Files:** `LICENSE` and `NOTICE` (`Apache-2.0`).
- **CLI Usage:** `agent-ready` runs both static repo and live-URL scans.
- **MCP Usage:** `agent-ready-mcp` exposes deterministic checks over Stdio JSON-RPC 2.0.
- **Rust Worker:** Optional `#![forbid(unsafe_code)]` acceleration with 1:1 fallback.
- **Fallback Module:** `src/agent_ready/rust_core/fallback.py` (mutation-tested).
- **Scanner Module:** `src/agent_ready/scanner.py` (mutation-tested).
- **Discoverability Check:** Verifies `llms.txt` and `/.well-known/mcp.json`.
- **Auth Metadata Check:** Verifies RFC 9727/9728 and Bot Auth declarations.
- **Protocol Coverage:** Includes A2A and WebMCP readiness checks.
- **Ecosystem Pair (`AGENTS.md`):** Pair with `agentsmd-check` for repo-path drift.
- **Ecosystem Pair (`llms.txt` Gen):** Pair with `strattlabs/llms-txt-kit` for generation.
- **Offline CI Benefit:** Static scan runs with zero external network access.
- **Live Smoke Test:** Post-deploy URL scan verifies production headers and routes.
- **Supply-Chain Hygiene:** Zero runtime Python deps; no `npx` remote downloads.
- **Source Verification:** Competitor links verified against GitHub, specs, and arXiv.
- **Changelog Policy:** Track new RFC/protocol checks in `CHANGELOG.md`.
- **Documentation Sync:** Keep `README.md` matrix aligned with this file.

