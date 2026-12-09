from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from agent_ready import inspect_payload, inspect_payload_py, scan_bundle


@given(st.text(max_size=500))
def test_rust_and_python_metrics_always_match(raw: str) -> None:
    assert inspect_payload(raw, use_rust=True) == inspect_payload_py(raw)


@given(
    st.dictionaries(
        keys=st.sampled_from(
            [
                "/llms.txt",
                "/.well-known/api-catalog",
                "/.well-known/oauth-protected-resource",
                "/.well-known/mcp/server-card.json",
                "/index.html",
            ]
        ),
        values=st.text(max_size=300),
    )
)
def test_scan_bundle_score_always_bounded(files: dict[str, str]) -> None:
    rep = scan_bundle(files)
    assert 0 <= rep.score <= 100
    assert rep.max_score == 100
    assert len(rep.pillars) == 12
