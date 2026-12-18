//! Cross-tool `.sculta-meta.json` sidecar provenance and anchor metadata.
//!
//! Conforms to `docs/00-suite-charter.md` §4.4.

use std::path::{Path, PathBuf};

/// Current sidecar schema version string.
pub const SCHEMA_VERSION: &str = "1.0";

/// Suffix appended to exported artifact paths to form the sidecar path.
pub const SIDECAR_SUFFIX: &str = ".sculta-meta.json";

/// Returns the `.sculta-meta.json` sidecar path associated with `artifact_path`.
#[must_use]
pub fn sidecar_path_for(artifact_path: &Path) -> PathBuf {
    let mut path = artifact_path.as_os_str().to_os_string();
    path.push(SIDECAR_SUFFIX);
    PathBuf::from(path)
}

#[cfg(test)]
mod tests {
    use std::path::Path;

    use super::{SCHEMA_VERSION, SIDECAR_SUFFIX, sidecar_path_for};

    #[test]
    fn sidecar_path_appends_suffix_to_artifact_path() {
        assert_eq!(SCHEMA_VERSION, "1.0");
        assert_eq!(SIDECAR_SUFFIX, ".sculta-meta.json");
        assert_eq!(
            sidecar_path_for(Path::new("architecture.svg")),
            Path::new("architecture.svg.sculta-meta.json")
        );
        assert_eq!(
            sidecar_path_for(Path::new("out/deck.pdf")),
            Path::new("out/deck.pdf.sculta-meta.json")
        );
    }
}
