"""12-pillar EXP-024 + llms.txt scanner for directories, bundles, and live URLs."""

from __future__ import annotations

import hashlib
import ipaddress
import json
import re
import socket
import urllib.request
from collections.abc import Mapping
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse

from .models import PillarResult, ScanReport, compute_grade
from .pillars import PILLAR_BY_ID, PILLAR_SPECS
from .rust_core import inspect_payload

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_USER_AGENT = "AgentReadyScanner/1.0 (+https://github.com/skupriienko/agent-ready)"


def _normalize_path(path: str) -> str:
    clean = path.strip().replace("\\", "/")
    if not clean.startswith("/"):
        clean = "/" + clean
    return clean


def _parse_json_safe(raw: str) -> tuple[dict[str, Any] | None, str]:
    metrics = inspect_payload(raw)
    if metrics.is_html_spa:
        return None, "SPA HTML fallback returned instead of JSON (check try_files routing)"
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON: {exc.msg}"
    if not isinstance(parsed, dict):
        return None, "Expected top-level JSON object"
    return parsed, ""


def _eval_llms_txt(norm: dict[str, str]) -> tuple[int, str, str]:
    spec = PILLAR_BY_ID["llms-txt"]
    raw = norm.get("/llms.txt")
    if raw is None:
        return 0, "missing", "/llms.txt not found"
    metrics = inspect_payload(raw)
    if metrics.is_html_spa:
        return 0, "fail", "/llms.txt returned HTML instead of Markdown"
    pts = 0
    notes: list[str] = []
    if metrics.md_headings >= 1:
        pts += 6
    else:
        notes.append("missing H1/H2 Markdown heading")
    if metrics.md_links >= 1:
        pts += 4
    else:
        notes.append("missing Markdown [label](url) links")
    if "/llms-full.txt" in norm and not inspect_payload(norm["/llms-full.txt"]).is_html_spa:
        pts += 2
    else:
        notes.append("optional /llms-full.txt absent")
    status = "pass" if pts == spec.max_points else ("partial" if pts > 0 else "fail")
    detail = "Valid llms.txt" if not notes else "; ".join(notes)
    return pts, status, detail


def _eval_rfc9727(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/api-catalog")
    if raw is None:
        return 0, "missing", "/.well-known/api-catalog not found"
    data, err = _parse_json_safe(raw)
    if data is None:
        return 0, "fail", err
    linkset = data.get("linkset")
    if isinstance(linkset, list) and len(linkset) > 0:
        return 10, "pass", f"Valid RFC 9727 linkset ({len(linkset)} entries)"
    return 4, "partial", "JSON present but 'linkset' array is missing or empty"


def _eval_rfc8288(norm: dict[str, str], headers: Mapping[str, str]) -> tuple[int, str, str]:
    link_header = ""
    for k, v in headers.items():
        if k.lower() == "link":
            link_header = v
            break
    if link_header:
        m = inspect_payload(f"Link: {link_header}")
        if m.rfc8288_links >= 1:
            return 8, "pass", f"HTTP Link header exposes {m.rfc8288_links} relation(s)"
    html = norm.get("/index.html") or norm.get("/") or ""
    if html:
        m = inspect_payload(html)
        if m.rfc8288_links >= 1:
            return 8, "pass", f"HTML <link> exposes {m.rfc8288_links} RFC 8288 relation(s)"
    return 0, "missing", "No RFC 8288 Link header or HTML discovery <link> found"


def _eval_rfc9728(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/oauth-protected-resource")
    if raw is None:
        return 0, "missing", "/.well-known/oauth-protected-resource not found"
    data, err = _parse_json_safe(raw)
    if data is None:
        return 0, "fail", err
    has_res = isinstance(data.get("resource"), str) and bool(data["resource"])
    auth_srv = data.get("authorization_servers")
    has_srv = isinstance(auth_srv, list) and len(auth_srv) > 0
    if has_res and has_srv:
        return 10, "pass", "Valid RFC 9728 protected-resource metadata"
    return 4, "partial", "Missing 'resource' or non-empty 'authorization_servers'"


def _eval_rfc8414(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/oauth-authorization-server")
    if raw is not None:
        data, err = _parse_json_safe(raw)
        if data is None:
            return 0, "fail", err
        if data.get("issuer") and data.get("token_endpoint"):
            return 8, "pass", "Valid RFC 8414 authorization-server metadata"
        return 4, "partial", "Missing 'issuer' or 'token_endpoint'"
    auth_md = norm.get("/auth.md")
    if (
        auth_md is not None
        and not inspect_payload(auth_md).is_html_spa
        and len(auth_md.strip()) > 0
    ):
        return (
            6,
            "partial",
            "Found /auth.md (add /.well-known/oauth-authorization-server for full score)",
        )
    return 0, "missing", "Neither RFC 8414 metadata nor /auth.md found"


def _eval_sep1649(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/mcp/server-card.json")
    if raw is None:
        return 0, "missing", "/.well-known/mcp/server-card.json not found"
    data, err = _parse_json_safe(raw)
    if data is None:
        return 0, "fail", err
    has_meta = bool(data.get("name")) and bool(data.get("version"))
    has_ep = bool(data.get("endpoints") or data.get("transport"))
    if has_meta and has_ep:
        return 10, "pass", "Valid SEP-1649 MCP server-card.json"
    return 5, "partial", "Missing 'name', 'version', or 'endpoints'/'transport'"


def _eval_a2a(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/agent-card.json") or norm.get("/.well-known/agent.json")
    if raw is None:
        return 0, "missing", "/.well-known/agent-card.json not found"
    data, err = _parse_json_safe(raw)
    if data is None:
        return 0, "fail", err
    if data.get("name") and data.get("url") and isinstance(data.get("capabilities"), dict):
        return 8, "pass", "Valid A2A agent card"
    return 4, "partial", "Missing 'name', 'url', or 'capabilities' object"


def _eval_agent_skills(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/agent-skills/index.json")
    if raw is None:
        return 0, "missing", "/.well-known/agent-skills/index.json not found"
    data, err = _parse_json_safe(raw)
    if data is None:
        return 0, "fail", err
    skills = data.get("skills")
    if not isinstance(skills, list) or not skills:
        return 3, "partial", "'skills' list is missing or empty"
    for item in skills:
        if not isinstance(item, dict):
            return 3, "partial", "Skill entry must be an object"
        digest = str(item.get("sha256", "")).lower()
        if not _SHA256_RE.match(digest):
            return 4, "partial", "Skill entry missing valid 64-hex 'sha256'"
        url_path = str(item.get("url", ""))
        if url_path.startswith("/") and url_path in norm:
            actual = hashlib.sha256(norm[url_path].encode("utf-8")).hexdigest()
            if actual != digest:
                return 2, "fail", f"SHA-256 mismatch for {url_path}"
    return 8, "pass", f"Valid Agent Skills v0.2.0 index ({len(skills)} skill(s))"


def _eval_web_bot_auth(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/http-message-signatures-directory")
    if raw is None:
        return 0, "missing", "/.well-known/http-message-signatures-directory not found"
    data, err = _parse_json_safe(raw)
    if data is None:
        return 0, "fail", err
    keys = data.get("keys")
    if isinstance(keys, list) and any(
        isinstance(k, dict) and k.get("kty") == "OKP" and k.get("crv") == "Ed25519" for k in keys
    ):
        return 8, "pass", "Valid Ed25519 OKP JWKS directory"
    return 3, "partial", "JWKS missing OKP Ed25519 key"


def _eval_ard(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/ai-catalog.json")
    if raw is None:
        return 0, "missing", "/.well-known/ai-catalog.json not found"
    data, err = _parse_json_safe(raw)
    if data is None:
        return 0, "fail", err
    raw_lower = raw.lower()
    if "urn:air:" in raw_lower or bool(data.get("resources") or data.get("agentmap")):
        return 6, "pass", "Valid ARD ai-catalog.json"
    return 3, "partial", "Missing 'urn:air:' identifier or 'resources'/'agentmap'"


def _eval_webmcp(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/webmcp.json")
    if raw is not None:
        data, err = _parse_json_safe(raw)
        if data is not None and isinstance(data.get("tools"), list) and len(data["tools"]) > 0:
            return 6, "pass", f"Valid /.well-known/webmcp.json ({len(data['tools'])} tool(s))"
        if err:
            return 0, "fail", err
    html = norm.get("/index.html") or norm.get("/") or ""
    if html and inspect_payload(html).webmcp_signals >= 1:
        return 6, "pass", "WebMCP modelContext registration detected in HTML"
    return 0, "missing", "No WebMCP manifest or modelContext.registerTool found"


def _eval_dns_aid(norm: dict[str, str]) -> tuple[int, str, str]:
    raw = norm.get("/.well-known/dns-aid.json")
    if raw is None:
        return 0, "missing", "/.well-known/dns-aid.json not found"
    data, err = _parse_json_safe(raw)
    if data is None:
        return 0, "fail", err
    records = data.get("records")
    if isinstance(records, list) and len(records) > 0:
        return 6, "pass", f"Valid DNS-AID manifest ({len(records)} record(s))"
    return 3, "partial", "Missing non-empty 'records' array"


def scan_bundle(
    files: Mapping[str, str],
    *,
    headers: Mapping[str, str] | None = None,
    target: str = "bundle://in-memory",
    min_score: int = 80,
) -> ScanReport:
    """Evaluate an in-memory mapping of URL paths to file contents."""
    norm = {_normalize_path(k): v for k, v in files.items()}
    hdrs = dict(headers or {})

    evaluators = {
        "llms-txt": lambda: _eval_llms_txt(norm),
        "rfc9727-api-catalog": lambda: _eval_rfc9727(norm),
        "rfc8288-link-headers": lambda: _eval_rfc8288(norm, hdrs),
        "rfc9728-oauth-protected-resource": lambda: _eval_rfc9728(norm),
        "rfc8414-auth-discovery": lambda: _eval_rfc8414(norm),
        "sep1649-mcp-server-card": lambda: _eval_sep1649(norm),
        "a2a-agent-card": lambda: _eval_a2a(norm),
        "agent-skills-v020": lambda: _eval_agent_skills(norm),
        "web-bot-auth-jwks": lambda: _eval_web_bot_auth(norm),
        "ard-ai-catalog": lambda: _eval_ard(norm),
        "webmcp-declarative": lambda: _eval_webmcp(norm),
        "dns-aid-svcb": lambda: _eval_dns_aid(norm),
    }

    results: list[PillarResult] = []
    remediations: list[str] = []
    total_score = 0
    max_score = 0

    for spec in PILLAR_SPECS:
        pts, status, details = evaluators[spec.pillar_id]()
        pts = max(0, min(spec.max_points, pts))
        total_score += pts
        max_score += spec.max_points
        rem = "" if pts == spec.max_points else spec.remediation_hint
        if rem:
            remediations.append(f"[{spec.pillar_id}] {rem}")
        results.append(
            PillarResult(
                pillar_id=spec.pillar_id,
                title=spec.title,
                spec_ref=spec.spec_ref,
                points=pts,
                max_points=spec.max_points,
                status=status,
                details=details,
                remediation=rem,
            )
        )

    return ScanReport(
        target=target,
        score=total_score,
        max_score=max_score,
        grade=compute_grade(total_score),
        passed=total_score >= min_score,
        min_score=min_score,
        pillars=tuple(results),
        remediations=tuple(remediations),
    )


def scan_directory(root: Path, *, min_score: int = 80) -> ScanReport:
    """Scan a static website / Cloudflare Pages / dist output directory."""
    base = Path(root)
    if not base.is_dir():
        raise FileNotFoundError(f"Directory not found: {base}")
    files: dict[str, str] = {}
    for file_path in sorted(base.rglob("*")):
        if not file_path.is_file():
            continue
        rel = "/" + file_path.relative_to(base).as_posix()
        files[rel] = file_path.read_text(encoding="utf-8", errors="ignore")
    return scan_bundle(files, target=str(base), min_score=min_score)


def validate_public_url(url: str, *, allow_local: bool = False) -> str:
    """Validate URL scheme and block SSRF into loopback/private/link-local hosts."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise ValueError(f"Invalid HTTP(S) URL: {url!r}")
    host = parsed.hostname.lower()
    if not allow_local and host in {"localhost", "localhost.localdomain"}:
        raise ValueError(f"SSRF guard blocked local host: {host!r}")
    if not allow_local:
        try:
            ip_obj = ipaddress.ip_address(host)
            ips = [ip_obj]
        except ValueError:
            try:
                infos = socket.getaddrinfo(
                    host, parsed.port or (443 if parsed.scheme == "https" else 80)
                )
                ips = [ipaddress.ip_address(info[4][0]) for info in infos]
            except OSError:
                ips = []
        for ip in ips:
            if (
                ip.is_private
                or ip.is_loopback
                or ip.is_link_local
                or ip.is_reserved
                or ip.is_multicast
            ):
                raise ValueError(f"SSRF guard blocked non-public IP {ip} for {host!r}")
    return f"{parsed.scheme}://{parsed.netloc}"


def scan_url(
    url: str,
    *,
    timeout: float = 15.0,
    allow_local: bool = False,
    min_score: int = 80,
) -> ScanReport:
    """Fetch discovery endpoints from a live HTTP(S) origin with SSRF protection."""
    origin = validate_public_url(url, allow_local=allow_local)
    endpoints: list[str] = ["/"]
    for spec in PILLAR_SPECS:
        for ep in spec.endpoints:
            if ep not in endpoints:
                endpoints.append(ep)

    files: dict[str, str] = {}
    headers: dict[str, str] = {}
    req_headers = {
        "User-Agent": _USER_AGENT,
        "Accept": "application/json, text/markdown, text/html;q=0.9, */*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    for ep in endpoints:
        full_url = f"{origin}{ep}"
        parsed_ep = urlparse(full_url)
        if parsed_ep.scheme not in {"https", "http"}:
            continue
        req = urllib.request.Request(full_url, headers=req_headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310
                if resp.status == 200:
                    body = resp.read(512_000).decode("utf-8", errors="ignore")
                    files[ep] = body
                    if ep == "/" and "Link" in resp.headers:
                        headers["Link"] = str(resp.headers["Link"])
        except HTTPError as exc:
            exc.close()
            continue
        except (URLError, TimeoutError, OSError):
            continue

    return scan_bundle(files, headers=headers, target=origin, min_score=min_score)
