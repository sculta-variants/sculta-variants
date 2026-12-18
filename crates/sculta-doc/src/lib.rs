//! `Sculta-Doc`: pure-Rust Typst + Frame-tree structural linter for decks, briefs, and posters.
//!
//! Stage 1 deliverable specified in `docs/01-sculta-doc-brief.md`.

pub use sculta_core::{lint, mcp, meta, proof, tx};

/// Canonical CLI/MCP tool name.
pub const TOOL_NAME: &str = "sculta-doc";

/// Total schema token budget across the four MCP tools (`docs/01-sculta-doc-brief.md` §3).
pub const SCHEMA_TOKEN_BUDGET: usize = 950;

/// Uniform CLI subcommands specified in `docs/00-suite-charter.md` §4.2.
pub const SUBCOMMANDS: [&str; 5] = ["eval", "inspect", "export", "mcp", "bench"];

/// Returns the CLI usage summary for `sculta-doc`.
#[must_use]
pub fn usage() -> &'static str {
    "Usage: sculta-doc <COMMAND> [OPTIONS]\n\n\
     Commands:\n  \
       eval     Evaluate Typst source with Frame-tree linting\n  \
       inspect  Query invariants, lints, or @sculta/doc topics\n  \
       export   Export PDF, SVG, PNG, or grid proofs + .sculta-meta.json\n  \
       mcp      Run 4-tool stdio MCP server\n  \
       bench    Run Gate 1 benchmark suite\n\n\
     Options:\n  \
       -h, --help     Print help\n  \
       -V, --version  Print version"
}

#[cfg(test)]
mod tests {
    use super::{SCHEMA_TOKEN_BUDGET, SUBCOMMANDS, TOOL_NAME, usage};

    #[test]
    fn cli_contract_matches_charter() {
        assert_eq!(TOOL_NAME, "sculta-doc");
        assert_eq!(SCHEMA_TOKEN_BUDGET, 950);
        assert_eq!(SUBCOMMANDS, ["eval", "inspect", "export", "mcp", "bench"]);
        for cmd in SUBCOMMANDS {
            assert!(usage().contains(cmd));
        }
    }
}
