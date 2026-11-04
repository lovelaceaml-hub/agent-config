#!/usr/bin/env python3
"""Prove the one-copy rules file lost nothing.

Every sentence and every quoted phrase in the 2026-11-03 snapshots must appear in rules/INSTRUCTIONS.md,
rules/cloud-preface.md or a file in rules/on-demand, or be listed with its reason in rules/not-carried.md. Also fails on a rule heading repeated
inside the rules file or in a thin pointer file, and on em or en dashes. Standard library only.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "rules" / "snapshots" / "2026-11-03"


def norm(text):
    text = text.replace("\u2013", " to ").replace("**", "")
    return re.sub(r"\s+", " ", text).strip()


def sentences(text):
    out = []
    for raw in re.split(r"\n(?=\s*(?:[-#>]|\n))", text):
        raw = norm(re.sub(r"^\s*(?:[-#>]+\s*)+", "", raw))
        if not raw:
            continue
        out += [s.strip() for s in re.split(r"(?<=[.!?:])\s+(?=[A-Z`\"*])", raw) if len(s.strip()) > 3]
    return out


ON_DEMAND = sorted((ROOT / "rules" / "on-demand").glob("*/SKILL.md"))
canon = norm(" ".join(f.read_text() for f in [ROOT / "rules" / "INSTRUCTIONS.md", ROOT / "rules" / "cloud-preface.md", *ON_DEMAND]))
canon = canon.replace("- ", " ")
canon = norm(canon)
carried_out = {}
for line in (ROOT / "rules" / "not-carried.md").read_text().splitlines():
    if line.startswith("- ") and " :: " in line:
        s, why = line[2:].split(" :: ", 1)
        carried_out[norm(s)] = why

missing, listed = [], 0
for f in sorted(SNAP.glob("*.md")):
    t = f.read_text()
    for s in sentences(t):
        clean = norm(s.replace("- ", " "))
        if clean in canon:
            continue
        if s in carried_out or clean in carried_out:
            listed += 1
            continue
        missing.append((f.name, s))
    for q in re.findall(r'"([^"\n]{12,})"', t):
        if norm(q) not in canon and not any(norm(q) in k for k in carried_out):
            missing.append((f.name, "QUOTE: " + q))

problems = 0
for name, s in missing:
    problems += 1
    print(f"MISSING  {name}: {s}")

text = (ROOT / "rules" / "INSTRUCTIONS.md").read_text()
heads = re.findall(r"(?m)^## .+$", text)
for h in sorted(set(x for x in heads if heads.count(x) > 1)):
    problems += 1
    print("REPEATED HEADING", h)
for f in (ROOT / "rules" / "thin").glob("*.md"):
    if re.search(r"(?m)^## ", f.read_text()):
        problems += 1
        print("THIN FILE HOLDS A RULE", f.name)
for f in [ROOT / "rules" / "INSTRUCTIONS.md", ROOT / "rules" / "cloud-preface.md", *ON_DEMAND, *(ROOT / "rules" / "thin").glob("*.md")]:
    if re.search("[\u2013\u2014]", f.read_text()):
        problems += 1
        print("DASH", f.name)

print(f"{'FAIL' if problems else 'OK'}: {problems} problems, {listed} sentences left out on purpose (see rules/not-carried.md)")
sys.exit(1 if problems else 0)
