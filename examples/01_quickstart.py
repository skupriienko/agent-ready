"""Quickstart: scaffold a 100/100 compliant AI-discovery bundle and scan it."""

import tempfile
from pathlib import Path

from agent_ready import scaffold_well_known, scan_directory


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        scaffold_well_known(out, base_url="https://api.example.com", service_name="Example API")
        report = scan_directory(out, min_score=90)
        print(f"Score: {report.score}/{report.max_score} ({report.grade}) passed={report.passed}")


if __name__ == "__main__":
    main()
