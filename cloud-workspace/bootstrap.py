#!/usr/bin/env python3
"""Restore workspace files and tools. Run this after cloning the cloud-workspace branch."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile


def restore(source, target):
    manifest = json.loads((source / "manifest.json").read_text())
    archive = source / "latest.tar.gz"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != manifest["sha256"]:
        raise ValueError("Snapshot checksum mismatch")
    exact = {
        "AGENTS.md",
        "CLAUDE.md",
        ".github/copilot-instructions.md",
        ".agent/rules/workflow.md",
        ".tools/toolchain.json",
        ".tools/devkit/package.json",
        ".tools/devkit/package-lock.json",
        ".tools/devkit/playwright.config.cjs",
        ".tools/devkit/tests/browser.spec.cjs",
        ".tools/installers/claude.sh",
        ".tools/installers/antigravity.sh",
        "workflow/data/workflow.sqlite",
    }
    written = []
    preserved = []
    with tarfile.open(archive) as t:
        members = t.getmembers()
        for m in members:
            path = PurePosixPath(m.name)
            allowed = (
                m.name in exact
                or (
                    len(path.parts) == 2
                    and path.parts[0] == "workflow"
                    and path.suffix in [".py", ".json"]
                )
                or (
                    len(path.parts) == 3
                    and path.parts[:2] == ("workflow", "fixtures")
                    and path.suffix == ".json"
                )
            )
            if (
                not m.isfile()
                or path.is_absolute()
                or ".." in path.parts
                or not allowed
                or m.size > 50_000_000
            ):
                raise ValueError("Unexpected archive member: " + m.name)
            dest = target / m.name
            if dest.resolve() != dest.absolute() or any(
                parent.is_symlink() for parent in [dest, *dest.parents]
            ):
                raise ValueError("Symlink in restore destination: " + str(dest))
        # Existing memory is never replaced. Existing instruction/config files are preserved.
        if (target / "workflow/data/workflow.sqlite").exists():
            raise ValueError(
                "Local workflow memory already exists. Sync it first; this bootstrap will not overwrite it."
            )
        for m in members:
            dest = target / m.name
            if dest.exists():
                preserved.append(m.name)
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(t.extractfile(m).read())
            dest.chmod(0o700 if m.name.endswith(".py") else 0o600)
            written.append(m.name)
    return {"restored": written, "preserved_existing": preserved}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target", type=Path, default=Path("/workspace"))
    p.add_argument(
        "--files-only",
        action="store_true",
        help="Restore config and memory without installing tools; useful for verification",
    )
    a = p.parse_args()
    target = a.target.resolve()
    print(json.dumps(restore(Path(__file__).resolve().parent, target), indent=2))
    if a.files_only:
        return
    # Install the verified native CLI before the legacy restore step. The legacy
    # shell installer sees the existing agy executable and preserves it.
    subprocess.run(
        [sys.executable, str(Path(__file__).resolve().parent / "install_agy.py"),
         "--dir", str(Path.home() / ".local/bin")],
        check=True,
    )
    subprocess.run(
        [sys.executable, str(target / "workflow/restore.py"), "--apply"], check=True
    )
    # Refresh the installed command lookup in child processes; caller shells can source ~/.profile.
    subprocess.run(
        [sys.executable, str(target / "workflow/work.py"), "recovery", "status"],
        check=True,
    )
    print(
        "Workspace restored. Missing CLI logins require sign-in; credentials were not transferred."
    )


if __name__ == "__main__":
    main()
