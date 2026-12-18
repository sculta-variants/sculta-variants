//! Shared MCP server transport, CLI runner contracts, and standardized exit codes.
//!
//! Conforms to `docs/00-suite-charter.md` §4.1–§4.2.

/// Maximum allowed MCP schema token budget per exposed tool (`eval`, `inspect`, `tx`, `export`).
pub const MAX_SCHEMA_TOKENS_PER_TOOL: usize = 1000;

/// Standardized process exit codes across all `sculta-*` binaries.
#[repr(u8)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ExitCode {
    /// Evaluation and deterministic lints succeeded (warnings allowed).
    Success = 0,
    /// Syntax, type, evaluation, or domain kernel failure.
    EvalError = 1,
    /// CLI usage, missing input file, or filesystem I/O error.
    CliIoError = 2,
    /// Compilation succeeded, but a strict structural lint invariant failed.
    StrictLintFailure = 3,
}

impl ExitCode {
    /// Returns the numeric process exit code.
    #[must_use]
    pub const fn code(self) -> u8 {
        self as u8
    }
}

impl From<ExitCode> for std::process::ExitCode {
    fn from(value: ExitCode) -> Self {
        Self::from(value.code())
    }
}

#[cfg(test)]
mod tests {
    use super::{ExitCode, MAX_SCHEMA_TOKENS_PER_TOOL};

    #[test]
    fn exit_codes_match_charter() {
        assert_eq!(ExitCode::Success.code(), 0);
        assert_eq!(ExitCode::EvalError.code(), 1);
        assert_eq!(ExitCode::CliIoError.code(), 2);
        assert_eq!(ExitCode::StrictLintFailure.code(), 3);
        assert_eq!(MAX_SCHEMA_TOKENS_PER_TOOL, 1000);
    }
}
