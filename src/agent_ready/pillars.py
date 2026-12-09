"""12 EXP-024 + llms.txt discovery and readiness pillar specifications (100 pts)."""

from __future__ import annotations

from .models import PillarSpec

PILLAR_SPECS: tuple[PillarSpec, ...] = (
    PillarSpec(
        pillar_id="llms-txt",
        title="llms.txt Markdown Index",
        spec_ref="llms.txt / llms-full.txt",
        max_points=12,
        endpoints=("/llms.txt", "/llms-full.txt"),
        remediation_hint="Serve /llms.txt as text/markdown with an H1 title and curated Markdown [label](url) links.",
    ),
    PillarSpec(
        pillar_id="rfc9727-api-catalog",
        title="API Catalog Linkset",
        spec_ref="RFC 9727",
        max_points=10,
        endpoints=("/.well-known/api-catalog",),
        remediation_hint="Serve application/linkset+json at /.well-known/api-catalog with a non-empty 'linkset' array.",
    ),
    PillarSpec(
        pillar_id="rfc8288-link-headers",
        title="Web Linking Discovery",
        spec_ref="RFC 8288",
        max_points=8,
        endpoints=("/", "/index.html"),
        remediation_hint="Emit HTTP Link headers or HTML <link rel='api-catalog|service-desc|describedby'> tags.",
    ),
    PillarSpec(
        pillar_id="rfc9728-oauth-protected-resource",
        title="OAuth Protected Resource Metadata",
        spec_ref="RFC 9728",
        max_points=10,
        endpoints=("/.well-known/oauth-protected-resource",),
        remediation_hint="Serve JSON with 'resource' and 'authorization_servers'; bypass SPA try_files HTML fallback.",
    ),
    PillarSpec(
        pillar_id="rfc8414-auth-discovery",
        title="OAuth Authorization Server / auth.md",
        spec_ref="RFC 8414",
        max_points=8,
        endpoints=("/.well-known/oauth-authorization-server", "/auth.md"),
        remediation_hint="Publish /.well-known/oauth-authorization-server ('issuer', 'token_endpoint') or /auth.md.",
    ),
    PillarSpec(
        pillar_id="sep1649-mcp-server-card",
        title="MCP Server Card",
        spec_ref="SEP-1649",
        max_points=10,
        endpoints=("/.well-known/mcp/server-card.json",),
        remediation_hint="Publish /.well-known/mcp/server-card.json with 'name', 'version', and 'endpoints' or 'transport'.",
    ),
    PillarSpec(
        pillar_id="a2a-agent-card",
        title="Agent2Agent (A2A) Card",
        spec_ref="A2A v0.2",
        max_points=8,
        endpoints=("/.well-known/agent-card.json", "/.well-known/agent.json"),
        remediation_hint="Publish /.well-known/agent-card.json with 'name', 'url', and 'capabilities'.",
    ),
    PillarSpec(
        pillar_id="agent-skills-v020",
        title="Agent Skills Discovery Index",
        spec_ref="Agent Skills v0.2.0",
        max_points=8,
        endpoints=("/.well-known/agent-skills/index.json",),
        remediation_hint="Publish /.well-known/agent-skills/index.json with 'skills' entries and 64-char sha256 digests.",
    ),
    PillarSpec(
        pillar_id="web-bot-auth-jwks",
        title="Web Bot Auth Ed25519 JWKS",
        spec_ref="RFC 9421 / Web Bot Auth",
        max_points=8,
        endpoints=("/.well-known/http-message-signatures-directory",),
        remediation_hint="Publish /.well-known/http-message-signatures-directory with OKP/Ed25519 JWKS 'keys'.",
    ),
    PillarSpec(
        pillar_id="ard-ai-catalog",
        title="Agent Resource Discovery Catalog",
        spec_ref="ARD / urn:air",
        max_points=6,
        endpoints=("/.well-known/ai-catalog.json",),
        remediation_hint="Publish /.well-known/ai-catalog.json with 'urn:air:' identifier or 'resources'/'agentmap'.",
    ),
    PillarSpec(
        pillar_id="webmcp-declarative",
        title="WebMCP Tool Registration",
        spec_ref="WebMCP",
        max_points=6,
        endpoints=("/.well-known/webmcp.json", "/index.html"),
        remediation_hint="Publish /.well-known/webmcp.json or expose navigator.modelContext.registerTool in HTML.",
    ),
    PillarSpec(
        pillar_id="dns-aid-svcb",
        title="DNS-AID SVCB/HTTPS Manifest",
        spec_ref="DNS-AID",
        max_points=6,
        endpoints=("/.well-known/dns-aid.json",),
        remediation_hint="Publish /.well-known/dns-aid.json or _agents SVCB/HTTPS record manifest.",
    ),
)

PILLAR_BY_ID: dict[str, PillarSpec] = {spec.pillar_id: spec for spec in PILLAR_SPECS}
