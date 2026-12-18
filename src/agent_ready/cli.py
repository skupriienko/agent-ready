"""Command-line interface for agent-ready."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from . import mcp_server
from .pillars import PILLAR_SPECS
from .remediation import generate_remediation_prompt, scaffold_well_known
from .scanner import scan_directory, scan_url


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-ready", description="AI-agent web readiness scanner."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    scan_p = sub.add_parser("scan", help="Scan a static directory or HTTP(S) URL.")
    scan_p.add_argument("target", help="Directory path or HTTP(S) URL.")
    scan_p.add_argument(
        "--min-score", type=int, default=80, help="CI minimum passing score (0-100)."
    )
    scan_p.add_argument("--ci", action="store_true", help="Exit 1 if score < --min-score.")
    scan_p.add_argument("--format", choices=("json", "markdown", "sarif", "prompt"), default="json")
    scan_p.add_argument(
        "--allow-local", action="store_true", help="Allow localhost/private URLs in scan_url."
    )

    scaf_p = sub.add_parser("scaffold", help="Generate a 100/100 compliant .well-known/ bundle.")
    scaf_p.add_argument("out_dir", help="Target output directory.")
    scaf_p.add_argument("--base-url", default="https://example.com")
    scaf_p.add_argument("--name", default="Example Service")

    sub.add_parser("pillars", help="List all 12 scored discovery pillars.")
    sub.add_parser("mcp", help="Run the 6-tool Stdio JSON-RPC 2.0 MCP server.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "pillars":
        payload = [
            {
                "pillar_id": p.pillar_id,
                "title": p.title,
                "spec_ref": p.spec_ref,
                "max_points": p.max_points,
                "endpoints": list(p.endpoints),
            }
            for p in PILLAR_SPECS
        ]
        sys.stdout.write(json.dumps(payload, indent=2) + "\n")
        return 0

    if args.command == "scaffold":
        created = scaffold_well_known(
            Path(args.out_dir), base_url=args.base_url, service_name=args.name
        )
        sys.stdout.write(
            json.dumps({"created": len(created), "out_dir": args.out_dir}, indent=2) + "\n"
        )
        return 0

    if args.command == "mcp":
        return mcp_server.main()

    target = str(args.target)
    if target.startswith(("http://", "https://")):
        report = scan_url(target, allow_local=bool(args.allow_local), min_score=int(args.min_score))
    else:
        report = scan_directory(Path(target), min_score=int(args.min_score))

    if args.format == "json":
        sys.stdout.write(json.dumps(report.to_dict(), indent=2) + "\n")
    elif args.format == "markdown":
        sys.stdout.write(report.to_markdown())
    elif args.format == "sarif":
        sys.stdout.write(json.dumps(report.to_sarif(), indent=2) + "\n")
    else:
        sys.stdout.write(generate_remediation_prompt(report) + "\n")

    if args.ci and not report.passed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
