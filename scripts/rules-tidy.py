#!/usr/bin/env python3
"""Check the rules for repeats, likely contradictions, stale facts, length and the token budget.

Read only: it never edits a rules file. It prints findings, or nothing to do. Findings the owner has already seen
(fingerprints in the --seen file) and lines in config/rules-tidy-ignore.txt stay quiet.

  python3 -I scripts/rules-tidy.py                        check this repo
  python3 -I scripts/rules-tidy.py --projects DIR         also check DIR/*/AGENTS.md
  python3 -I scripts/rules-tidy.py --seen FILE            skip findings whose fp:xxxxxxxx is in FILE
  python3 -I scripts/rules-tidy.py --report FILE          write the findings as Markdown

Exit 0: nothing new. Exit 3: new findings. Standard library only.
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STOP = set("the a an and or of to in on for with by is are be it its this that as at from not no never always must may "
           "should do does you your his he him anthony any all every each if then than when only use".split())
NEG = re.compile(r"\b(never|do not|don't|must not|not allowed|no longer|forbidden)\b", re.I)
POS = re.compile(r"\b(may|always|must|can|allowed|should)\b", re.I)


def norm(text):
    return re.sub(r"\s+", " ", text.replace("**", "")).strip()


def words(text):
    return {w for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in STOP and len(w) > 2}


def blocks(text):
    parts = [b for b in re.split(r"(?m)^(?=## )", text) if b.strip()]
    out = []
    for b in parts:
        head = b.splitlines()[0].lstrip("# ").strip()
        out.append((head, b))
    return out


def sentences(text):
    out = []
    in_code = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if in_code or line.startswith("#") or not line.strip():
            continue
        line = norm(re.sub(r"^\s*(?:[-*>]|\d+\.)\s+", "", line))
        out += [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`\"])", line) if len(s) > 40]
    return out


class Report:
    def __init__(self):
        self.items = []

    def add(self, kind, text, key=None):
        fp = hashlib.sha256(f"{kind}|{key or text}".encode()).hexdigest()[:8]
        self.items.append((kind, text, fp))


def check(root, cfg, projects, report, inventory_path):
    cpt = cfg["chars_per_token"]
    est = lambda s: int(len(s) / cpt)
    total = 0
    always = {}
    for rel in cfg["always_loaded"]:
        always[rel] = (root / rel).read_text()
        total += est(always[rel])
    if total > cfg["budget_tokens"]:
        report.add("budget", f"Always-loaded rules are about {total} tokens, over the budget of {cfg['budget_tokens']}.",
                   key=f"budget-{total // 200}")

    text = always[cfg["always_loaded"][0]]
    limits = cfg.get("block_limits", {})
    heads = [h for h, _ in blocks(text)]
    for head, body in blocks(text):
        limit = next((v for k, v in limits.items() if head.startswith(k)), cfg["block_limit_tokens"])
        if est(body) > limit:
            report.add("too long", f"\"{head}\" is about {est(body)} tokens (limit {limit}). Move detail to a skill.",
                       key=f"long-{head}")
    for h in sorted(set(x for x in heads if heads.count(x) > 1)):
        report.add("repeat", f"Heading appears twice in the rules: \"{h}\".", key=f"rephead-{h}")

    sents = sentences(text)
    seen = {}
    for s in sents:
        if s in seen:
            report.add("repeat", f"Sentence appears twice in the rules: \"{s[:110]}\"", key=f"rep-{s}")
        seen[s] = 1
    bags = [(s, words(s)) for s in sents]
    for i, (a, wa) in enumerate(bags):
        for b, wb in bags[i + 1:]:
            if len(wa) < 6 or len(wb) < 6:
                continue
            overlap = len(wa & wb) / len(wa | wb)
            if overlap >= 0.45 and bool(NEG.search(a)) != bool(NEG.search(b)) and (POS.search(a) or POS.search(b)):
                report.add("contradiction?", f"Check these agree: \"{a[:110]}\" and \"{b[:110]}\"", key=f"con-{a}|{b}")
            elif overlap >= 0.8 and a != b:
                report.add("near repeat", f"Nearly the same: \"{a[:90]}\" and \"{b[:90]}\"", key=f"near-{a}|{b}")

    for f in sorted((root / "rules" / "thin").glob("*.md")):
        t = f.read_text()
        if est(t) > cfg["thin_limit_tokens"] or re.search(r"(?m)^## ", t):
            report.add("repeat", f"Pointer file {f.name} is holding rules again ({est(t)} tokens).", key=f"thin-{f.name}")

    checked = {rel: always.get(rel) or (root / rel).read_text() for rel in [*cfg["always_loaded"], "rules/cloud-preface.md"]}
    for rel, t in checked.items():
        low = t.lower()
        for term in cfg.get("retired_terms", []):
            if term.lower() in low:
                report.add("stale", f"{rel} names retired item \"{term}\".", key=f"retired-{rel}-{term}")
        if re.search("[\u2013\u2014]", t):
            report.add("style", f"{rel} has an em or en dash.", key=f"dash-{rel}")

    known = [h for h in cfg.get("allowed_project_copies", [])]
    if projects:
        rule_sents = set(sents)
        for f in sorted(Path(projects).glob("*/AGENTS.md")):
            t = f.read_text(errors="ignore")
            name = f.parent.name
            for head, body in blocks(t):
                if any(head.startswith(k) for k in known):
                    continue
                dup = [s for s in sentences(body) if s in rule_sents]
                if len(dup) >= 2:
                    report.add("repeat", f"{name}/AGENTS.md repeats global rules under \"{head}\" ({len(dup)} sentences).",
                               key=f"projdup-{name}-{head}")
            size = est("\n".join(b for h, b in blocks(t) if not any(h.startswith(k) for k in known)))
            if size > cfg["project_file_limit_tokens"]:
                report.add("too long", f"{name}/AGENTS.md is about {size} tokens (limit {cfg['project_file_limit_tokens']}).",
                           key=f"projlong-{name}-{size // 1000}")

    if inventory_path.exists():
        inv = json.loads(inventory_path.read_text())
        made = datetime.date.fromisoformat(inv["checked"][:10])
        if (datetime.date.today() - made).days <= cfg["inventory_max_age_days"]:
            for p in inv.get("missing_paths", []):
                report.add("stale", f"The rules name a path missing on the Mac: {p}", key=f"path-{p}")
            for s in inv.get("missing_skills", []):
                report.add("stale", f"The rules name a skill missing on the Mac: {s}", key=f"skill-{s}")
            for name, tok in inv.get("live_pointer_tokens", {}).items():
                if tok > cfg["thin_limit_tokens"]:
                    report.add("repeat", f"Live file {name} on the Mac holds rules again (about {tok} tokens).",
                               key=f"live-{name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--projects")
    ap.add_argument("--seen")
    ap.add_argument("--report")
    args = ap.parse_args()
    root = Path(args.root)
    cfg = json.loads((root / "config" / "rules-tidy.json").read_text())
    report = Report()
    check(root, cfg, args.projects, report, root / "rules" / "mac-inventory.json")

    quiet = set()
    ignore = root / "config" / "rules-tidy-ignore.txt"
    if ignore.exists():
        quiet |= set(re.findall(r"\b[0-9a-f]{8}\b", ignore.read_text()))
    if args.seen and Path(args.seen).exists():
        quiet |= set(re.findall(r"fp:([0-9a-f]{8})", Path(args.seen).read_text()))
    new = [i for i in report.items if i[2] not in quiet]
    if not new:
        print("Nothing to do.")
        return 0
    lines = ["# Rules tidy: suggestions", "", "Nothing changes until Anthony approves. Closing this PR keeps these quiet.", ""]
    for kind, text, fp in new:
        lines.append(f"- **{kind}**: {text} <!-- fp:{fp} -->")
    out = "\n".join(lines) + "\n"
    print(out)
    if args.report:
        Path(args.report).write_text(out)
    return 3


if __name__ == "__main__":
    sys.exit(main())
