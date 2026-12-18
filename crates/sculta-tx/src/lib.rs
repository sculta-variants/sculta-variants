//! Generic Copy-on-Write (CoW) snapshot transaction engine.
//!
//! Conforms to `docs/00-suite-charter.md` §4.1 and §4.6.

/// Copy-on-write state snapshot operations exposed via the `tx` MCP tool.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TxAction {
    /// Capture a named or anonymous snapshot of the active state.
    Checkpoint,
    /// Roll back to the latest or tagged checkpoint.
    Rollback,
    /// Revert the most recent mutation step.
    Undo,
    /// Clear active state back to an empty workspace.
    Reset,
}

impl TxAction {
    /// Returns the canonical lowercase action identifier.
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Checkpoint => "checkpoint",
            Self::Rollback => "rollback",
            Self::Undo => "undo",
            Self::Reset => "reset",
        }
    }
}

#[cfg(test)]
mod tests {
    use super::TxAction;

    #[test]
    fn action_names_match_protocol() {
        assert_eq!(TxAction::Checkpoint.as_str(), "checkpoint");
        assert_eq!(TxAction::Rollback.as_str(), "rollback");
        assert_eq!(TxAction::Undo.as_str(), "undo");
        assert_eq!(TxAction::Reset.as_str(), "reset");
    }
}
