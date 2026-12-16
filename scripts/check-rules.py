#!/usr/bin/env python3
"""Check the current cloud artifact, without importing retired historical rules."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rules = (ROOT / "rules/INSTRUCTIONS.md").read_bytes()
preface = (ROOT / "rules/cloud-preface.md").read_text(encoding="utf-8")
artifact = (ROOT / "cloud/setup.sh").read_text(encoding="utf-8")
source = json.loads((ROOT / "rules/source.json").read_text(encoding="utf-8"))
body = rules.decode("utf-8")
problems = []

if source.get("repository") != "lovelaceaml-hub/claude-config" or source.get("path") != "INSTRUCTIONS.md":
    problems.append("Wrong canonical source")
if not re.fullmatch(r"[0-9a-f]{40}", source.get("commit", "")):
    problems.append("Expected a full canonical commit")
git_blob = hashlib.sha1(f"blob {len(rules)}\0".encode() + rules).hexdigest()
if source.get("blob") != git_blob:
    problems.append("Snapshot does not match the recorded canonical Git blob")

marker = "EOF_ANTHONY_RULES"
emitted = artifact.partition(f"<<'{marker}'\n")[2].partition(f"\n{marker}\n")[0]
if emitted != preface.rstrip() + "\n\n" + body.rstrip():
    problems.append("Generated setup must contain the exact snapshot plus cloud preface")
# The shared file names the work storage boundary. Exempt only this exact
# routing sentence. Continue scanning the entire remainder, including its line.
routing = "Work data stays in the OptimuMedicine OneDrive, code in Git, keys in a password store."
if re.search(r"\b(?:optimu\s*medicine|advance\s*claim|om[ -]+rcm|payer|patient)\b", emitted.replace(routing, "", 1), re.I):
    problems.append("Work-only instructions in the general cloud copy")
headings = re.findall(r"(?m)^## .+$", body)
if len(headings) != len(set(headings)):
    problems.append("Duplicate heading in the shared source")
for path in (ROOT / "rules/thin").glob("*.md"):
    if re.search(r"(?m)^## ", path.read_text(encoding="utf-8")):
        problems.append(f"Thin pointer contains a standing rule: {path.name}")
for pointer in (
    'ln -sfn INSTRUCTIONS.md "$HOME/.claude/CLAUDE.md"',
    'ln -sfn ../.claude/INSTRUCTIONS.md "$HOME/.codex/AGENTS.md"',
):
    if pointer not in artifact:
        problems.append("Generated setup must link client entry points to one installed copy")
if subprocess.run(["bash", "-n", str(ROOT / "cloud/setup.sh")], check=False).returncode:
    problems.append("Generated setup is not valid shell")
if problems:
    raise SystemExit("\n".join(problems))
print(f"OK: scoped cloud setup matches canonical snapshot {source['commit'][:12]}")
