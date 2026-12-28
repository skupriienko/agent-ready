#![forbid(unsafe_code)]

use std::env;
use std::io::{self, BufRead, Write};

use agent_ready_core::{decode_hex, inspect_payload};

fn format_metrics(raw: &str) -> String {
    let m = inspect_payload(raw);
    let spa = if m.is_html_spa { 1 } else { 0 };
    format!(
        "{}\t{}\t{}\t{}\t{}\t{}\t{}",
        m.fnv64_hex, spa, m.rfc8288_links, m.webmcp_signals, m.md_headings, m.md_links, m.byte_len
    )
}

fn run_worker() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line_res in stdin.lock().lines() {
        let Ok(line) = line_res else {
            break;
        };
        let trimmed = line.trim();
        if trimmed == "__QUIT__" {
            break;
        }
        let formatted = match decode_hex(trimmed) {
            Some(bytes) => {
                let text = String::from_utf8_lossy(&bytes);
                format_metrics(&text)
            }
            None => "ERR\tinvalid_hex".to_string(),
        };
        if writeln!(out, "{formatted}").is_err() || out.flush().is_err() {
            break;
        }
    }
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.iter().any(|a| a == "--worker") {
        run_worker();
    } else {
        let m = inspect_payload("agent-ready-worker");
        println!("{}", m.fnv64_hex);
    }
}
