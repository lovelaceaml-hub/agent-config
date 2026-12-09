#!/usr/bin/env python3
"""Mac only: record whether the paths and skills named in the rules still exist, and the size of the pointer files.

Cloud checks cannot see the Mac's own files, so run this on the Mac (scripts/sync.sh does not) and commit
rules/mac-inventory.json; scripts/rules-tidy.py reads it while it is newer than
inventory_max_age_days in config/rules-tidy.json.
It stores only paths and skill names already written in the rules. Standard library only.
"""
import datetime
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()
text = (ROOT / "rules" / "INSTRUCTIONS.md").read_text()
paths = set(re.findall(r"`(~/[^`\s<>*]+|/Users/anthony/[^`\s<>*]+)`", text))
missing = sorted(p for p in paths if not Path(os.path.expanduser(p)).exists())
skills = set(re.findall(r"`([a-z0-9-]+)` (?:skill|full-replacement)", text))
skill_roots = [HOME / ".claude" / "skills", HOME / ".agents" / "skills"]
gone = sorted(s for s in skills if not any((r / s / "SKILL.md").exists() for r in skill_roots))
pointers = {}
for label, rel in (("~/.claude/AGENTS.md", ".claude/AGENTS.md"), ("~/AGENTS.md", "AGENTS.md"), ("~/Projects/AGENTS.md", "Projects/AGENTS.md")):
    f = HOME / rel
    if f.exists():
        pointers[label] = int(f.stat().st_size / 2.8)
out = {
    "checked": datetime.date.today().isoformat(),
    "missing_paths": missing,
    "missing_skills": gone,
    "live_pointer_tokens": pointers,
}
(ROOT / "rules" / "mac-inventory.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out))
