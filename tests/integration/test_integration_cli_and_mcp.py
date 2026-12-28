from __future__ import annotations

import json
from pathlib import Path

from agent_ready.cli import main as cli_main
from agent_ready.mcp_server import MCP_TOOLS, handle_jsonrpc_request
from agent_ready.rust_core import find_worker_binary, inspect_payload, inspect_payload_py


def test_rust_worker_parity_when_built() -> None:
    samples = [
        "",
        "<!DOCTYPE html><html><div id='root'></div></html>",
        "Link: </.well-known/api-catalog>; rel='api-catalog'\n# H1\n[Doc](https://a.test)\nmodelContext.registerTool({});",
    ]
    for s in samples:
        assert inspect_payload(s, use_rust=True) == inspect_payload_py(s)
    if find_worker_binary() is not None:
        assert inspect_payload("ok", use_rust=True).fnv64_hex == inspect_payload_py("ok").fnv64_hex


def test_cli_scaffold_and_scan_ci(tmp_path: Path, capsys) -> None:
    rc_scaf = cli_main(["scaffold", str(tmp_path), "--base-url", "https://demo.test"])
    assert rc_scaf == 0
    capsys.readouterr()

    rc_scan = cli_main(["scan", str(tmp_path), "--ci", "--min-score", "100", "--format", "json"])
    assert rc_scan == 0
    out = json.loads(capsys.readouterr().out)
    assert out["score"] == 100

    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    rc_fail = cli_main(["scan", str(empty_dir), "--ci", "--min-score", "50", "--format", "sarif"])
    assert rc_fail == 1


def test_mcp_initialize_list_and_call(tmp_path: Path) -> None:
    init = handle_jsonrpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init["result"]["serverInfo"]["name"] == "agent-ready"

    listed = handle_jsonrpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert len(listed["result"]["tools"]) == len(MCP_TOOLS) == 6

    scaf = handle_jsonrpc_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "agent_ready_scaffold", "arguments": {"out_dir": str(tmp_path)}},
        }
    )
    payload = json.loads(scaf["result"]["content"][0]["text"])
    assert payload["created_count"] == 14
