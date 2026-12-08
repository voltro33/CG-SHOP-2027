//! The story page: the whole project told chapter by chapter, with every
//! approach animated on real tours. `tools/slides/story/build.py` checks
//! the tours and writes the page; the menus build it, then open it.

use std::path::{Path, PathBuf};
use std::process::Command;

use crate::data::Paths;

/// The script that builds the page, relative to the repository root.
pub const SCRIPT: &str = "tools/slides/story/build.py";

/// Where the page is written: `data/rust/view/story.html`.
pub fn page(paths: &Paths) -> PathBuf {
    paths.data.join("view").join("story.html")
}

/// Builds the page with the repository's Python and returns its path.
pub fn build(paths: &Paths) -> Result<PathBuf, String> {
    let script = paths.root.join(SCRIPT);
    if !script.is_file() {
        return Err(format!("{} is missing", script.display()));
    }

    let page = page(paths);
    let folder = page.parent().unwrap_or(Path::new("."));
    std::fs::create_dir_all(folder).map_err(|e| format!("cannot create {}: {e}", folder.display()))?;

    let python = mow_verify::python_in(&paths.root);
    let output = Command::new(&python)
        .arg(&script)
        .arg(&page)
        .arg("--standalone")
        .current_dir(&paths.root)
        .output()
        .map_err(|e| format!("cannot run {}: {e}", python.display()))?;

    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        let reason = stderr
            .lines()
            .rfind(|l| !l.trim().is_empty())
            .unwrap_or("no message");
        return Err(format!("the story page did not build: {reason}"));
    }

    Ok(page)
}
