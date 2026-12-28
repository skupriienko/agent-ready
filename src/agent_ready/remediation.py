"""Automated .well-known/ scaffolder and remediation prompt generator."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .models import ScanReport


def scaffold_well_known(
    out_dir: Path,
    *,
    base_url: str = "https://example.com",
    service_name: str = "Example Service",
) -> list[Path]:
    """Generate a 100/100 compliant static AI-discovery bundle in out_dir."""
    origin = base_url.rstrip("/")
    root = Path(out_dir)
    created: list[Path] = []

    def _write(rel: str, content: str) -> None:
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(target)

    _write(
        "index.html",
        (
            "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>{service_name}</title>"
            "<link rel='api-catalog' href='/.well-known/api-catalog'>"
            "</head><body><script>window.navigator.modelContext?.registerTool?.({});</script>"
            "</body></html>\n"
        ),
    )
    _write(
        "llms.txt",
        f"# {service_name}\n\n> Machine-readable index for AI agents.\n\n## Docs\n- [API Catalog]({origin}/.well-known/api-catalog)\n",
    )
    _write("llms-full.txt", f"# {service_name} Full Context\n\nComplete reference for {origin}.\n")

    _write(
        ".well-known/api-catalog",
        json.dumps(
            {
                "linkset": [
                    {
                        "anchor": f"{origin}/api",
                        "service-desc": [
                            {"href": f"{origin}/openapi.json", "type": "application/openapi+json"}
                        ],
                    }
                ]
            },
            indent=2,
        )
        + "\n",
    )
    _write(
        ".well-known/oauth-protected-resource",
        json.dumps(
            {
                "resource": origin,
                "authorization_servers": [origin],
                "scopes_supported": ["read", "mcp:tools"],
            },
            indent=2,
        )
        + "\n",
    )
    _write(
        ".well-known/oauth-authorization-server",
        json.dumps(
            {
                "issuer": origin,
                "authorization_endpoint": f"{origin}/oauth/authorize",
                "token_endpoint": f"{origin}/oauth/token",
            },
            indent=2,
        )
        + "\n",
    )
    _write(
        ".well-known/mcp/server-card.json",
        json.dumps(
            {
                "name": service_name,
                "version": "1.0.1",
                "transport": "streamable-http",
                "endpoints": {"http": f"{origin}/mcp"},
            },
            indent=2,
        )
        + "\n",
    )
    _write(
        ".well-known/agent-card.json",
        json.dumps(
            {
                "name": service_name,
                "url": f"{origin}/a2a",
                "version": "0.2.0",
                "capabilities": {"streaming": True, "pushNotifications": False},
            },
            indent=2,
        )
        + "\n",
    )

    skill_content = (
        f"# {service_name} Skill\n\nUse `/.well-known/mcp/server-card.json` for discovery.\n"
    )
    _write(".well-known/agent-skills/default/SKILL.md", skill_content)
    skill_sha = hashlib.sha256(skill_content.encode("utf-8")).hexdigest()
    _write(
        ".well-known/agent-skills/index.json",
        json.dumps(
            {
                "version": "0.2.0",
                "skills": [
                    {
                        "name": "default",
                        "url": "/.well-known/agent-skills/default/SKILL.md",
                        "sha256": skill_sha,
                    }
                ],
            },
            indent=2,
        )
        + "\n",
    )
    _write(
        ".well-known/http-message-signatures-directory",
        json.dumps(
            {
                "keys": [
                    {
                        "kty": "OKP",
                        "crv": "Ed25519",
                        "kid": "agent-ready-key-1",
                        "x": "11qYAYKxCrfVS_7TyWQHOg7hcvPapiMlrwIaaPcHURo",
                    }
                ]
            },
            indent=2,
        )
        + "\n",
    )
    _write(
        ".well-known/ai-catalog.json",
        json.dumps(
            {
                "id": f"urn:air:{service_name.lower().replace(' ', '-')}",
                "resources": [f"{origin}/llms.txt", f"{origin}/.well-known/mcp/server-card.json"],
            },
            indent=2,
        )
        + "\n",
    )
    _write(
        ".well-known/webmcp.json",
        json.dumps(
            {"tools": [{"name": "search_docs", "description": "Search service documentation."}]},
            indent=2,
        )
        + "\n",
    )
    _write(
        ".well-known/dns-aid.json",
        json.dumps(
            {
                "records": [
                    {"name": "_agents", "type": "HTTPS", "target": origin.replace("https://", "")}
                ]
            },
            indent=2,
        )
        + "\n",
    )
    return created


def generate_remediation_prompt(report: ScanReport) -> str:
    """Generate a concise actionable prompt for fixing failing pillars."""
    failing = [p for p in report.pillars if p.points < p.max_points]
    if not failing:
        return "All 12 AI-agent discovery pillars scored 100/100; no remediation required."
    lines = [
        f"Remediate AI-agent readiness for {report.target} (current score: {report.score}/{report.max_score}):",
        "",
    ]
    for p in failing:
        lines.append(
            f"- [{p.pillar_id}] ({p.points}/{p.max_points} pts, {p.spec_ref}): {p.remediation}"
        )
    return "\n".join(lines)
