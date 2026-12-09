# Architecture and Rationale

## 1. Problem Statement
Modern SPAs frequently rewrite unknown routes (`/.well-known/*`, `/llms.txt`) to `index.html`, returning HTTP 200 HTML instead of machine-readable JSON or Markdown.

## 2. Architecture
- **Pure Safe Rust Worker (`agent-ready-worker`)**: Inspects raw payloads over a persistent hex-framed stdio pipe (`fnv1a_64_hex`, SPA HTML detection, RFC 8288 links, WebMCP signals, Markdown metrics).
- **1:1 Python Fallback (`rust_core/fallback.py`)**: Bit-identical implementation when the compiled binary is absent.
- **SSRF-Guarded Scanner (`scanner.py`)**: Blocks loopback, private, and link-local IP ranges via `ipaddress` before live HTTP(S) fetches.
- **Scaffolder & SARIF (`remediation.py`, `models.py`)**: Generates 100/100 compliant `.well-known/` bundles and CI-ready SARIF 2.1.0 reports.
