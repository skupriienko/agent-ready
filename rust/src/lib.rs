#![forbid(unsafe_code)]

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PayloadMetrics {
    pub fnv64_hex: String,
    pub is_html_spa: bool,
    pub rfc8288_links: usize,
    pub webmcp_signals: usize,
    pub md_headings: usize,
    pub md_links: usize,
    pub byte_len: usize,
}

pub fn fnv1a_64_hex(data: &[u8]) -> String {
    let mut hash: u64 = 0xcbf29ce484222325;
    for &b in data {
        hash ^= u64::from(b);
        hash = hash.wrapping_mul(0x100000001b3);
    }
    format!("{hash:016x}")
}

fn count_substr(haystack: &str, needle: &str) -> usize {
    if needle.is_empty() {
        return 0;
    }
    haystack.match_indices(needle).count()
}

fn count_md_links(raw: &str) -> usize {
    let bytes = raw.as_bytes();
    let mut count = 0usize;
    let mut i = 0usize;
    while i < bytes.len() {
        if bytes[i] == b'[' {
            if let Some(rel_close) = raw[i + 1..].find(']') {
                let after = i + 1 + rel_close + 1;
                if after < bytes.len() && bytes[after] == b'(' {
                    if let Some(rel_end) = raw[after + 1..].find(')') {
                        if rel_end > 0 {
                            count += 1;
                            i = after + 1 + rel_end + 1;
                            continue;
                        }
                    }
                }
            }
        }
        i += 1;
    }
    count
}

pub fn inspect_payload(raw: &str) -> PayloadMetrics {
    let trimmed_lower = raw.trim_start().to_ascii_lowercase();
    let is_html_spa = trimmed_lower.starts_with("<!doctype html")
        || trimmed_lower.starts_with("<html")
        || trimmed_lower.contains("<div id=\"root\"")
        || trimmed_lower.contains("<div id=\"app\"");

    let lower = raw.to_ascii_lowercase();
    let rfc_rels = [
        "api-catalog",
        "service-desc",
        "describedby",
        "oauth-protected-resource",
    ];
    let mut rfc8288_links = 0usize;
    for line in lower.lines() {
        let ltrim = line.trim_start();
        if ltrim.starts_with("link:") || ltrim.contains("<link") {
            for rel in rfc_rels {
                if ltrim.contains(rel) {
                    rfc8288_links += 1;
                }
            }
        }
    }

    let webmcp_signals = count_substr(raw, "modelContext.registerTool")
        + count_substr(raw, "modelContext.provideContext")
        + count_substr(&lower, "\"webmcp\"");

    let mut md_headings = 0usize;
    for line in raw.lines() {
        let t = line.trim_start();
        if t.starts_with("# ") || t.starts_with("## ") || t.starts_with("### ") {
            md_headings += 1;
        }
    }

    let md_links = count_md_links(raw);

    PayloadMetrics {
        fnv64_hex: fnv1a_64_hex(raw.as_bytes()),
        is_html_spa,
        rfc8288_links,
        webmcp_signals,
        md_headings,
        md_links,
        byte_len: raw.len(),
    }
}

pub fn decode_hex(hex_str: &str) -> Option<Vec<u8>> {
    let s = hex_str.trim();
    if s.len() % 2 != 0 {
        return None;
    }
    let mut out = Vec::with_capacity(s.len() / 2);
    let bytes = s.as_bytes();
    let mut i = 0usize;
    while i < bytes.len() {
        let hi = (bytes[i] as char).to_digit(16)?;
        let lo = (bytes[i + 1] as char).to_digit(16)?;
        out.push(((hi << 4) | lo) as u8);
        i += 2;
    }
    Some(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn detects_html_spa_fallback() {
        let m = inspect_payload("<!DOCTYPE html><html><body><div id=\"root\"></div></body></html>");
        assert!(m.is_html_spa);
        assert_eq!(m.fnv64_hex.len(), 16);
    }

    #[test]
    fn counts_rfc8288_and_webmcp_and_md() {
        let body = "Link: </.well-known/api-catalog>; rel=\"api-catalog\"\n# Docs\n[Spec](https://example.com)\nmodelContext.registerTool({});\n";
        let m = inspect_payload(body);
        assert!(!m.is_html_spa);
        assert_eq!(m.rfc8288_links, 1);
        assert_eq!(m.webmcp_signals, 1);
        assert_eq!(m.md_headings, 1);
        assert_eq!(m.md_links, 1);
    }

    #[test]
    fn hex_roundtrip_works() {
        let raw = "hello world";
        let hex = raw.bytes().map(|b| format!("{b:02x}")).collect::<String>();
        let dec = decode_hex(&hex).expect("valid hex");
        assert_eq!(dec, raw.as_bytes());
    }
}
