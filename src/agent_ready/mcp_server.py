"""6-tool zero-dependency Stdio JSON-RPC 2.0 MCP server for agent-ready."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .pillars import PILLAR_SPECS
from .remediation import generate_remediation_prompt, scaffold_well_known
from .scanner import scan_bundle, scan_directory

MAX_MCP_CHARS = 8000

MCP_TOOLS: tuple[dict[str, Any], ...] = (
    {
        "name": "agent_ready_scan_dir",
        "description": "Scan a static web root directory across 12 AI-agent discovery pillars.",
    },
    {
        "name": "agent_ready_scan_bundle",
        "description": "Scan an in-memory path->content bundle across 12 AI-agent discovery pillars.",
    },
    {
        "name": "agent_ready_remediate",
        "description": "Generate remediation prompt instructions from a directory scan.",
    },
    {
        "name": "agent_ready_scaffold",
        "description": "Scaffold a 100/100 compliant .well-known/ and llms.txt bundle.",
    },
    {
        "name": "agent_ready_pillars",
        "description": "List all 12 EXP-024 + llms.txt discovery pillars and weights.",
    },
    {
        "name": "agent_ready_sarif",
        "description": "Export SARIF 2.1.0 findings for a static web root directory.",
    },
)


def _bound_output(payload: Any) -> str:
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if len(text) <= MAX_MCP_CHARS:
        return text
    return text[: MAX_MCP_CHARS - 20] + "\n... [TRUNCATED]"


def call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Dispatch one MCP tool call deterministically."""
    if name == "agent_ready_pillars":
        return {
            "pillars": [
                {
                    "pillar_id": p.pillar_id,
                    "title": p.title,
                    "spec_ref": p.spec_ref,
                    "max_points": p.max_points,
                    "endpoints": list(p.endpoints),
                }
                for p in PILLAR_SPECS
            ]
        }
    if name == "agent_ready_scan_dir":
        root = Path(str(arguments.get("path", ".")))
        min_score = int(arguments.get("min_score", 80))
        return scan_directory(root, min_score=min_score).to_dict()
    if name == "agent_ready_scan_bundle":
        files = dict(arguments.get("files", {}))
        headers = dict(arguments.get("headers", {}))
        min_score = int(arguments.get("min_score", 80))
        return scan_bundle(files, headers=headers, min_score=min_score).to_dict()
    if name == "agent_ready_remediate":
        root = Path(str(arguments.get("path", ".")))
        min_score = int(arguments.get("min_score", 80))
        rep = scan_directory(root, min_score=min_score)
        return {"score": rep.score, "prompt": generate_remediation_prompt(rep)}
    if name == "agent_ready_scaffold":
        out_dir = Path(str(arguments.get("out_dir", ".")))
        base_url = str(arguments.get("base_url", "https://example.com"))
        service_name = str(arguments.get("service_name", "Example Service"))
        created = scaffold_well_known(out_dir, base_url=base_url, service_name=service_name)
        return {"created_count": len(created), "files": [str(p) for p in created]}
    if name == "agent_ready_sarif":
        root = Path(str(arguments.get("path", ".")))
        return scan_directory(root).to_sarif()
    raise ValueError(f"Unknown tool: {name!r}")


def handle_jsonrpc_request(req: dict[str, Any]) -> dict[str, Any]:
    """Handle a single JSON-RPC 2.0 MCP request."""
    req_id = req.get("id")
    method = str(req.get("method", ""))
    params = req.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "agent-ready", "version": "1.0.1"},
                "capabilities": {"tools": {}},
            },
        }
    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": t["name"],
                        "description": t["description"],
                        "inputSchema": {"type": "object", "properties": {}},
                    }
                    for t in MCP_TOOLS
                ]
            },
        }
    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        args = params.get("arguments") or {}
        try:
            res = call_tool(tool_name, args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": _bound_output(res)}]},
            }
        except (ValueError, KeyError, TypeError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": str(exc)},
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> int:
    """Run Stdio JSON-RPC 2.0 MCP server loop."""
    for line in sys.stdin:
        text = line.strip()
        if not text:
            continue
        try:
            req = json.loads(text)
            resp = handle_jsonrpc_request(req)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
