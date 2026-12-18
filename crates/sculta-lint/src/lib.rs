//! Standardized deterministic lint envelope, diagnostic registry, and spatial/contrast checks.
//!
//! Conforms to `docs/00-suite-charter.md` §4.3.

/// Diagnostic severity level within the standardized lint envelope.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Severity {
    /// Structural invariant failure; triggers rollback when `strict=true`.
    Error,
    /// Non-fatal quality or readability warning.
    Warning,
}

/// Canonical diagnostic codes shared across the `Sculta-*` suite.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DiagnosticCode {
    /// Rendered glyph/content bounds exceed container or artboard bounds.
    Overflow,
    /// Non-nested sibling elements intersect or occlude each other.
    Collision,
    /// Foreground/background WCAG 2.1 luminance ratio below AA threshold.
    Contrast,
    /// Physical, corridor, or trace separation below minimum rule.
    Clearance,
    /// Elements within suspicious near-contact gap.
    NearGap,
    /// Dangling port, broken connector, floating net, or unreachable room.
    Unconnected,
    /// Electrical rule failure in schematic checks.
    ErcError,
    /// Physical PCB design rule failure.
    DrcError,
    /// Out-of-gamut/peak sample clipping or viewport truncation.
    Clipping,
    /// Dwell-time shortfall, teleport jump, or splice click discontinuity.
    Timing,
    /// Marker/label occlusion density above threshold or unreadable ticks.
    Occlusion,
    /// Negative stereo correlation or mono fold-down cancellation.
    Phase,
    /// Integrated LUFS drift outside target delivery tolerance.
    Loudness,
    /// Tileable texture edge wrap delta above threshold.
    SeamDiscontinuity,
}

impl DiagnosticCode {
    /// Returns the canonical `SCREAMING_SNAKE_CASE` diagnostic code string.
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Overflow => "OVERFLOW",
            Self::Collision => "COLLISION",
            Self::Contrast => "CONTRAST",
            Self::Clearance => "CLEARANCE",
            Self::NearGap => "NEAR_GAP",
            Self::Unconnected => "UNCONNECTED",
            Self::ErcError => "ERC_ERROR",
            Self::DrcError => "DRC_ERROR",
            Self::Clipping => "CLIPPING",
            Self::Timing => "TIMING",
            Self::Occlusion => "OCCLUSION",
            Self::Phase => "PHASE",
            Self::Loudness => "LOUDNESS",
            Self::SeamDiscontinuity => "SEAM_DISCONTINUITY",
        }
    }
}

#[cfg(test)]
mod tests {
    use super::{DiagnosticCode, Severity};

    #[test]
    fn canonical_diagnostic_codes_match_charter() {
        let expected = [
            (DiagnosticCode::Overflow, "OVERFLOW"),
            (DiagnosticCode::Collision, "COLLISION"),
            (DiagnosticCode::Contrast, "CONTRAST"),
            (DiagnosticCode::Clearance, "CLEARANCE"),
            (DiagnosticCode::NearGap, "NEAR_GAP"),
            (DiagnosticCode::Unconnected, "UNCONNECTED"),
            (DiagnosticCode::ErcError, "ERC_ERROR"),
            (DiagnosticCode::DrcError, "DRC_ERROR"),
            (DiagnosticCode::Clipping, "CLIPPING"),
            (DiagnosticCode::Timing, "TIMING"),
            (DiagnosticCode::Occlusion, "OCCLUSION"),
            (DiagnosticCode::Phase, "PHASE"),
            (DiagnosticCode::Loudness, "LOUDNESS"),
            (DiagnosticCode::SeamDiscontinuity, "SEAM_DISCONTINUITY"),
        ];

        for (code, text) in expected {
            assert_eq!(code.as_str(), text);
        }
        assert_ne!(Severity::Error, Severity::Warning);
    }
}
