#!/usr/bin/env python3
"""Install official native Antigravity CLI atomically without changing credentials."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tarfile
import tempfile
import urllib.parse
import urllib.request

BASE = "https://antigravity-cli-auto-updater-974169037036.us-central1.run.app"

def verified_binary(payload, digest, output):
    hasher = hashlib.sha512()
    with payload.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            hasher.update(chunk)
    if hasher.hexdigest() != digest:
        raise ValueError("Checksum mismatch; existing executable retained")
    with tarfile.open(payload, "r:gz") as archive:
        member = archive.getmember("antigravity")
        if not member.isfile() or member.size > 1_000_000_000:
            raise ValueError("Unexpected native binary")
        with archive.extractfile(member) as source, output.open("wb") as target:
            shutil.copyfileobj(source, target)
    output.chmod(0o700)

def install(directory):
    if platform.system() != "Linux":
        raise ValueError("Use the official platform installer outside Linux")
    arch = {"x86_64": "amd64", "aarch64": "arm64"}.get(platform.machine())
    if not arch:
        raise ValueError("Unsupported architecture")
    suffix = "_musl" if "musl" in platform.libc_ver()[0] else ""
    with urllib.request.urlopen(f"{BASE}/manifests/linux_{arch}{suffix}.json", timeout=30) as response:
        manifest = json.load(response)
    url = urllib.parse.urlparse(manifest["url"])
    if url.scheme != "https" or url.hostname != "storage.googleapis.com" or not url.path.startswith("/antigravity-public/"):
        raise ValueError("Unexpected official download URL")
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".agy-install-", dir=directory) as temp:
        payload = Path(temp) / "release.tar.gz"
        binary = Path(temp) / "agy"
        with urllib.request.urlopen(manifest["url"], timeout=60) as source, payload.open("wb") as target:
            shutil.copyfileobj(source, target)
        verified_binary(payload, manifest["sha512"], binary)
        version = subprocess.check_output([str(binary), "--version"], text=True, timeout=15).strip()
        if version != manifest["version"]:
            raise ValueError("Native version differs from official release manifest")
        os.replace(binary, directory / "agy")
    return {"version": version, "binary": str(directory / "agy"), "checksum_verified": True, "credential_stores_modified": False}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path.home() / ".local/bin")
    print(json.dumps(install(parser.parse_args().dir), indent=2))
