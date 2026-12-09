"""Pure-Python 1:1 fallback matching the Pure Safe Rust worker metrics."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PayloadMetrics:
    fnv64_hex: str
    is_html_spa: bool
    rfc8288_links: int
    webmcp_signals: int
    md_headings: int
    md_links: int
    byte_len: int


def fnv1a_64_hex(data: bytes) -> str:
    """Compute deterministic 64-bit FNV-1a hex digest."""
    h = 0xCBF29CE484222325
    mask = 0xFFFFFFFFFFFFFFFF
    for b in data:
        h ^= b
        h = (h * 0x100000001B3) & mask
    return f"{h:016x}"


def _count_md_links(raw: str) -> int:
    count = 0
    i = 0
    n = len(raw)
    while i < n:
        if raw[i] == "[":
            close_idx = raw.find("]", i + 1)
            if close_idx != -1:
                after = close_idx + 1
                if after < n and raw[after] == "(":
                    end_idx = raw.find(")", after + 1)
                    if end_idx != -1 and (end_idx - (after + 1)) > 0:
                        count += 1
                        i = end_idx + 1
                        continue
        i += 1
    return count


def inspect_payload_py(raw: str) -> PayloadMetrics:
    """Inspect payload in pure Python with 1:1 parity against agent-ready-worker."""
    trimmed_lower = raw.lstrip().lower()
    is_html_spa = (
        trimmed_lower.startswith(("<!doctype html", "<html"))
        or '<div id="root"' in trimmed_lower
        or '<div id="app"' in trimmed_lower
    )

    lower = raw.lower()
    rfc_rels = (
        "api-catalog",
        "service-desc",
        "describedby",
        "oauth-protected-resource",
    )
    rfc8288_links = 0
    for line in lower.splitlines():
        ltrim = line.lstrip()
        if ltrim.startswith("link:") or "<link" in ltrim:
            for rel in rfc_rels:
                if rel in ltrim:
                    rfc8288_links += 1

    webmcp_signals = (
        raw.count("modelContext.registerTool")
        + raw.count("modelContext.provideContext")
        + lower.count('"webmcp"')
    )

    md_headings = 0
    for line in raw.splitlines():
        t = line.lstrip()
        if t.startswith(("# ", "## ", "### ")):
            md_headings += 1

    md_links = _count_md_links(raw)
    raw_bytes = raw.encode("utf-8")

    return PayloadMetrics(
        fnv64_hex=fnv1a_64_hex(raw_bytes),
        is_html_spa=is_html_spa,
        rfc8288_links=rfc8288_links,
        webmcp_signals=webmcp_signals,
        md_headings=md_headings,
        md_links=md_links,
        byte_len=len(raw_bytes),
    )
