"""Detect SPA HTML fallback traps on .well-known endpoints and export SARIF."""

import json

from agent_ready import generate_remediation_prompt, scan_bundle


def main() -> None:
    spa_html = "<!DOCTYPE html><html><body><div id='root'></div></body></html>"
    report = scan_bundle(
        {
            "/llms.txt": "# Example\n- [API](https://example.com/api)\n",
            "/.well-known/oauth-protected-resource": spa_html,
            "/.well-known/api-catalog": spa_html,
        },
        min_score=80,
    )
    print(generate_remediation_prompt(report))
    sarif = report.to_sarif()
    print("SARIF findings:", len(sarif["runs"][0]["results"]))
    if not isinstance(json.dumps(sarif), str):
        raise TypeError("Invalid SARIF output")


if __name__ == "__main__":
    main()
