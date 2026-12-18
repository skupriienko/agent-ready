"""Verify Rust worker vs Python fallback parity and timing."""

import time

from agent_ready import inspect_payload, inspect_payload_py


def main() -> None:
    sample = (
        'Link: </.well-known/api-catalog>; rel="api-catalog"\n# Title\n[Docs](https://example.com)\n'
        * 50
    )
    t0 = time.perf_counter()
    py_res = inspect_payload_py(sample)
    t1 = time.perf_counter()
    rs_res = inspect_payload(sample, use_rust=True)
    t2 = time.perf_counter()
    if py_res != rs_res:
        raise RuntimeError(f"Parity mismatch: {py_res} != {rs_res}")
    print(
        f"Parity OK fnv64={rs_res.fnv64_hex} py={(t1 - t0) * 1000:.2f}ms rust={(t2 - t1) * 1000:.2f}ms"
    )


if __name__ == "__main__":
    main()
