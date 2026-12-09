"""Rust-accelerated payload inspection with deterministic 1:1 Python fallback."""

from __future__ import annotations

from .fallback import PayloadMetrics, fnv1a_64_hex, inspect_payload_py
from .worker import call_worker, find_worker_binary


def inspect_payload(raw: str, *, use_rust: bool = True) -> PayloadMetrics:
    """Inspect payload using Pure Safe Rust worker when available, else Python fallback."""
    if use_rust:
        rust_res = call_worker(raw)
        if rust_res is not None:
            return rust_res
    return inspect_payload_py(raw)


__all__ = [
    "PayloadMetrics",
    "call_worker",
    "find_worker_binary",
    "fnv1a_64_hex",
    "inspect_payload",
    "inspect_payload_py",
]
