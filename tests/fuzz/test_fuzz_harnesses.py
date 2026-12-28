from __future__ import annotations

import pytest

from agent_ready import inspect_payload, scan_bundle


@pytest.mark.parametrize(
    "payload",
    [
        "",
        "\x00\xff\xfe",
        "{bad json",
        "[]",
        "<!doctype html><html></html>",
        "[" * 200 + "]" * 200,
        "Link: " + "api-catalog " * 100,
    ],
)
def test_fuzz_malformed_inputs_never_crash(payload: str) -> None:
    m = inspect_payload(payload)
    assert len(m.fnv64_hex) == 16
    rep = scan_bundle({"/.well-known/api-catalog": payload, "/llms.txt": payload})
    assert 0 <= rep.score <= 100
