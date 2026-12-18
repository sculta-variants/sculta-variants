//! Millisecond CPU proof renderer, PNG encoding, and contact-sheet composer.
//!
//! Conforms to `docs/00-suite-charter.md` §4.6.

/// Default longest-edge pixel dimension for inline PNG proof renders.
pub const DEFAULT_PROOF_SIZE_PX: u32 = 1200;

#[cfg(test)]
mod tests {
    use super::DEFAULT_PROOF_SIZE_PX;

    #[test]
    fn default_proof_size_matches_brief() {
        assert_eq!(DEFAULT_PROOF_SIZE_PX, 1200);
    }
}
