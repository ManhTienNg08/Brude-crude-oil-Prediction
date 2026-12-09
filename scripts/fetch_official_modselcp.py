"""Fetch the official ModSel-CP implementation into vendor/ModSel-CP at a pinned commit.

The upstream repository (https://github.com/RuitingL/ModSel-CP) has no license file, so its
code is not copied into this repository. This script clones it locally; vendor/ is git-ignored.
tests/test_official_equivalence.py uses it to check that src/conformal_methods.py gives the
same results as the official functions, and is skipped when vendor/ModSel-CP is absent.

Usage:
    python scripts/fetch_official_modselcp.py
"""
from __future__ import annotations

import pathlib
import subprocess

REPO_URL = "https://github.com/RuitingL/ModSel-CP"
PINNED_COMMIT = "ab070b9ac164fdc7d944c6ec8489569c1b6acbba"  # upstream HEAD on 2026-12-10
ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "vendor" / "ModSel-CP"


def run(*args: str, cwd: pathlib.Path | None = None) -> str:
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def main() -> None:
    if not TARGET.exists():
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        run("git", "clone", "--quiet", REPO_URL, str(TARGET))
    run("git", "fetch", "--quiet", "origin", PINNED_COMMIT, cwd=TARGET)
    run("git", "checkout", "--quiet", PINNED_COMMIT, cwd=TARGET)
    head = run("git", "rev-parse", "HEAD", cwd=TARGET)
    print(f"vendor/ModSel-CP at {head}")
    if head != PINNED_COMMIT:
        raise RuntimeError("Checked-out commit differs from the pinned commit.")


if __name__ == "__main__":
    main()
