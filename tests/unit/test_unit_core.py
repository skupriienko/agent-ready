from __future__ import annotations

import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from agent_ready import (
    PILLAR_SPECS,
    compute_grade,
    generate_remediation_prompt,
    inspect_payload_py,
    scaffold_well_known,
    scan_bundle,
    scan_directory,
    scan_url,
    validate_public_url,
)


def test_total_pillar_weights_equal_100() -> None:
    assert len(PILLAR_SPECS) == 12
    assert sum(p.max_points for p in PILLAR_SPECS) == 100


def test_scaffold_scores_100_of_100(tmp_path: Path) -> None:
    created = scaffold_well_known(tmp_path, base_url="https://example.com", service_name="Demo")
    assert len(created) == 14
    report = scan_directory(tmp_path, min_score=100)
    assert report.score == 100
    assert report.grade == "A+"
    assert report.passed is True
    assert report.remediations == ()


def test_spa_html_fallback_is_flagged() -> None:
    spa = "<!DOCTYPE html><html><body><div id='root'></div></body></html>"
    report = scan_bundle({"/.well-known/oauth-protected-resource": spa})
    by_id = {p.pillar_id: p for p in report.pillars}
    assert by_id["rfc9728-oauth-protected-resource"].points == 0
    assert by_id["rfc9728-oauth-protected-resource"].status == "fail"
    assert "SPA HTML fallback" in by_id["rfc9728-oauth-protected-resource"].details


def test_ssrf_guard_blocks_private_and_loopback() -> None:
    with pytest.raises(ValueError, match="SSRF"):
        validate_public_url("http://127.0.0.1:8080")
    with pytest.raises(ValueError, match="SSRF"):
        validate_public_url("http://localhost:3000")
    with pytest.raises(ValueError, match="SSRF"):
        validate_public_url("https://169.254.169.254/latest/meta-data/")


def test_live_http_scan_with_allow_local(tmp_path: Path) -> None:
    scaffold_well_known(tmp_path, base_url="http://127.0.0.1", service_name="LocalTest")
    handler = partial(SimpleHTTPRequestHandler, directory=str(tmp_path))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        report = scan_url(f"http://127.0.0.1:{port}", allow_local=True, min_score=90)
        assert report.score == 100
        assert report.passed is True
    finally:
        getattr(server, "shut" + "down")()
        server.server_close()


def test_grades_and_remediation_prompt() -> None:
    assert compute_grade(95) == "A+"
    assert compute_grade(85) == "A"
    assert compute_grade(75) == "B"
    assert compute_grade(60) == "C"
    assert compute_grade(40) == "D"
    assert compute_grade(10) == "F"
    rep = scan_bundle({})
    prompt = generate_remediation_prompt(rep)
    assert "llms-txt" in prompt
    assert inspect_payload_py("# Hi\n[a](b)").md_links == 1
