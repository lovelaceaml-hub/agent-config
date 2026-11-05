#!/usr/bin/env python3
"""Focused checks for scripts/rules-tidy.py: a clean set stays quiet and each kind of problem is caught."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = {
    "always_loaded": ["rules/INSTRUCTIONS.md", "rules/thin/projects-AGENTS.md"],
    "budget_tokens": 400, "block_limit_tokens": 200, "block_limits": {}, "thin_limit_tokens": 40,
    "project_file_limit_tokens": 100, "chars_per_token": 2.8, "allowed_project_copies": ["Full-suite"],
    "retired_terms": ["gemini 3.1"], "inventory_max_age_days": 45,
}
CLEAN = "# Rules\n\n## Reply (Anthony, 2026-11-03)\n\nLead with the result or the next step every single time you write back.\n"


def run(d, *args):
    return subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "rules-tidy.py"), "--root", str(d), *args],
                          capture_output=True, text=True)


def setup(rules=CLEAN, thin="# Projects\n\nRules live elsewhere.\n"):
    d = Path(tempfile.mkdtemp())
    (d / "rules" / "thin").mkdir(parents=True)
    (d / "config").mkdir()
    (d / "config" / "rules-tidy.json").write_text(json.dumps(CFG))
    (d / "rules" / "INSTRUCTIONS.md").write_text(rules)
    (d / "rules" / "cloud-preface.md").write_text("Cloud notes.\n")
    (d / "rules" / "thin" / "projects-AGENTS.md").write_text(thin)
    return d


cases = []
d = setup(); r = run(d); cases.append(("clean set is quiet", r.returncode == 0 and "Nothing to do" in r.stdout)); shutil.rmtree(d)
s = "Keep every browser call well below the sixty second runtime deadline for this tool."
d = setup(CLEAN + f"\n## A (x)\n\n- {s}\n\n## B (x)\n\n- {s}\n"); r = run(d)
cases.append(("repeat caught", r.returncode == 3 and "appears twice" in r.stdout)); shutil.rmtree(d)
d = setup(CLEAN + "\n## Old\n\nUse gemini 3.1 for everything you explore in the project tree.\n"); r = run(d)
cases.append(("retired term caught", "gemini 3.1" in r.stdout)); shutil.rmtree(d)
d = setup(CLEAN + "\n## Big\n\n" + "Words go here in a long rule. " * 60 + "\n"); r = run(d)
cases.append(("long block and budget caught", "too long" in r.stdout and "budget" in r.stdout)); shutil.rmtree(d)
d = setup(thin="# Projects\n\n## A rule\n\nA rule crept back in.\n"); r = run(d)
cases.append(("rule in pointer file caught", "Pointer file" in r.stdout)); shutil.rmtree(d)
d = setup(CLEAN + "\n## P\n\nPatient records may move between Claude and Codex without asking each time you work.\n\n## Q\n\nPatient records must never move between Claude and Codex without asking each time you work.\n")
r = run(d); cases.append(("likely contradiction caught", "contradiction?" in r.stdout)); shutil.rmtree(d)
d = setup(CLEAN + "\n## Old\n\nUse gemini 3.1 for everything you explore in the project tree.\n")
rep = d / "r.md"; run(d, "--report", str(rep)); r = run(d, "--seen", str(rep))
cases.append(("seen findings stay quiet", r.returncode == 0)); shutil.rmtree(d)
d = setup(); (d / "p" / "x").mkdir(parents=True)
(d / "p" / "x" / "AGENTS.md").write_text("# x\n\n## Full-suite (y)\n\n" + "Allowed copy text here. " * 40 + "\n")
r = run(d, "--projects", str(d / "p")); cases.append(("allowed project copy stays quiet", r.returncode == 0)); shutil.rmtree(d)

bad = [n for n, ok in cases if not ok]
for n, ok in cases:
    print("ok  " if ok else "FAIL", n)
sys.exit(1 if bad else 0)
