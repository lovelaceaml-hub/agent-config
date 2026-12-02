#!/usr/bin/env python3
"""Export the OM RCM Haiku team board (branch team-board) as JSON rows for the "RCM Team Board" dashboard.

    python3 -I team-board-export.py <out_dir>                     # on the Mac: reads GitHub through `gh`
    python3 -I team-board-export.py <out_dir> --git <repo_dir>    # in a cloud session: a checkout of the repo

Writes questions.json, ranked.json and activity.json (arrays of row objects) to out_dir. With --git it fetches the
team-board branch into that checkout and reads it with git (cloud sessions have git, not `gh`); otherwise it uses
the `gh` CLI. Standard library otherwise. The board holds no patient details (team/RULES.md), and nothing here adds
any: questions, proposal titles and commit subjects only.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = "lovelaceaml-hub/om-revenue-cycle-management"
BRANCH = "team-board"
# The team roster: name, commit-subject prefix, log key, where, schedule in Pacific time, what it owns, how often it
# runs (hours) and its daily window in Pacific hours [start, end) (0, 24 = all day). Mirrors team/RULES.md and
# docs/HAIKU-TEAM.md in the om-revenue-cycle-management repo.
ROSTER = [
    ("Coordinator", r"^coordinator\b", "coordinator", "Cloud", "Hourly",
     "Assigns every worker its next task, stops overlaps and rewrites the board.", 1, 0, 24),
    ("Chief of staff", r"^chief[ -]of[ -]staff\b", "chief-of-staff", "Cloud", "5:30 AM and 4:30 PM",
     "Writes your two-minute brief: what to decide, what to do next, what got done.", 12, 5, 17),
    ("Payer & rules watcher", r"^payer[ -](and[ -]rules[ -])?watcher\b", "payer-watcher", "Cloud", "Every 2 h, 5 AM to 5 PM",
     "Watches payer bulletins, CMS, Medicaid, TRICARE and VA for changes that affect your billing.", 2, 5, 17),
    ("Improvement researcher", r"^improvement[ -]researcher\b", "improvement-researcher", "Cloud", "6 AM, 11 AM, 3 PM",
     "Finds better methods, benchmarks and tools for your revenue cycle work.", 5, 6, 16),
    ("Backlog researcher", r"^researcher\b", "researcher", "Cloud", "Hourly, 5 AM to 5 PM",
     "Answers open backlog items with sourced one-page notes.", 1, 5, 17),
    ("Project scout", r"^scout\b", "scout", "Cloud", "Every 3 h, 5 AM to 5 PM",
     "Turns research and the backlog into one ranked list of projects.", 3, 5, 17),
    ("Builder", r"^builder\b", "builder", "Cloud", "Every 2 h, 6 AM to 6 PM",
     "Builds the top small project you have not declined.", 2, 6, 18),
    ("Code health", r"^code[ -]health\b", "code-health", "Cloud", "Every 2 h",
     "Correctness: bugs, failing tests and errors.", 2, 0, 24),
    ("Test watcher", r"^test[ -]watcher\b", "test-watcher", "Cloud", "Every 2 h",
     "Runs focused tests on new changes and writes missing tests.", 2, 0, 24),
    ("Refactorer", r"^refactorer\b", "refactorer", "Cloud", "Hourly, 6 PM to 4 AM",
     "Structure: duplication, long functions, unclear names, dead code.", 1, 18, 4),
    ("Docs keeper", r"^docs[ -]keeper\b", "docs-keeper", "Cloud", "Every 2 h",
     "Keeps every doc accurate against the code and your latest decisions.", 2, 0, 24),
    ("Docs consolidator", r"^docs[ -]consolidator\b", "docs-consolidator", "Cloud", "Every 2 h, 6 PM to 4 AM",
     "Keeps each fact in one place; merges repeated docs.", 2, 18, 4),
    ("Merge gate", r"^(merge[ -])?gate\b", "merge-gate", "Cloud", "Hourly",
     "The only one that merges fixes into the live code, after its checks and tests.", 1, 0, 24),
    ("Figures checker", r"^figures?([ -]checker)?\b", "figures-checker", "Mac", "Hourly at :40 (Mac job)",
     "Checks report figures against the bank totals.", 1, 0, 24),
]
WORKERS = [(r[1], r[0]) for r in ROSTER]


def clean(md: str) -> str:
    """Markdown to plain text for the dashboard: no backticks, bold or link syntax, one line per bullet."""
    md = re.sub(r"`([^`]*)`", r"\1", md)
    md = re.sub(r"\*\*([^*]*)\*\*", r"\1", md)
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    lines, out = md.splitlines(), []
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if s.startswith("- ") or not out:
            out.append(s[2:] if s.startswith("- ") else s)
        else:
            out[-1] += " " + s
    return "\n".join(out)


GIT_DIR: str | None = None  # set by --git: read the board from this checkout instead of through `gh`


def gh(path: str) -> str:
    return subprocess.run(["gh", "api", path], capture_output=True, text=True, check=True, timeout=60).stdout


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", GIT_DIR, *args], capture_output=True, text=True, check=True, timeout=120).stdout


def file_text(name: str) -> str:
    if GIT_DIR:
        return git("show", f"refs/remotes/origin/{BRANCH}:{name}")
    import base64
    return base64.b64decode(json.loads(gh(f"repos/{REPO}/contents/{name}?ref={BRANCH}"))["content"]).decode()


def questions() -> list[dict]:
    text = file_text("QUESTIONS.md")
    rows = []
    for status, section in (("open", "## Open"), ("answered", "## Answered")):
        body = text.split(section, 1)[1] if section in text else ""
        if status == "open":
            body = body.split("## Answered", 1)[0]
        for block in re.split(r"\n(?=### Q\d+)", body):
            m = re.match(r"### (Q\d+) \(([^,]+), (\d{4}-\d{2}-\d{2})\)\s*\n(.*)", block.strip(), re.S)
            if not m:
                continue
            q, who, day, rest = m.groups()
            answer = ""
            if "\nAnswer:" in "\n" + rest:
                rest, answer = re.split(r"\n?Answer:", rest, maxsplit=1)
            rest = " ".join(rest.split())
            rec = re.search(r"Recommendation: (.*?)(?= Proposal:|$)", rest)
            prop = re.search(r"Proposal: (\S+?)\.?$", rest)
            ask = re.split(r" Options:| Recommendation:", rest, maxsplit=1)[0]
            opts = re.search(r"Options: (.*?)(?= Recommendation:|$)", rest)
            opt_text = opts.group(1).strip() if opts else ""
            # "(a) yes, after ...; (b) no, ..." -> [{"key": "a", "text": "yes, after ..."}, ...] for answer buttons
            parts = re.split(r"\(([a-z])\)\s*", opt_text)
            choices = [{"key": k, "text": t.strip().rstrip(";. ")} for k, t in zip(parts[1::2], parts[2::2])]
            rec_text = rec.group(1).strip() if rec else ""
            rec_key = re.match(r"\(?([a-z])\)", rec_text)
            rows.append({"q": q, "from": who.strip().capitalize(), "date": day, "status": status,
                         "question": ask.strip(), "options": opt_text, "choices": choices,
                         "rec_key": rec_key.group(1) if rec_key else "",
                         "recommendation": rec_text,
                         "proposal": prop.group(1) if prop else "", "answer": " ".join(answer.split())})
    rows.sort(key=lambda r: (r["status"] != "open", int(r["q"][1:])))
    return rows


def ranked() -> list[dict]:
    rows = []
    for line in file_text("proposals/RANKED.md").splitlines():
        m = re.match(r"(\d+)\. (.*)", line.strip())
        if not m:
            continue
        rank, rest = m.groups()
        title = re.split(r" Benefit:", rest, maxsplit=1)[0].strip()
        benefit = re.search(r"Benefit: (.*?)(?= Size:|$)", rest)
        size = re.search(r"Size: (.*?)(?= File:|$)", rest)
        file = re.search(r"File: `?([^`\s]+)`?", rest)
        rows.append({"rank": int(rank), "title": title.rstrip("."), "benefit": benefit.group(1).strip() if benefit else "",
                     "size": size.group(1).strip().rstrip(".") if size else "", "file": file.group(1) if file else ""})
    return rows


def activity(hours: int = 48) -> list[dict]:
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    if GIT_DIR:
        log = git("log", f"refs/remotes/origin/{BRANCH}", f"--since={since}", "-n", "1000",
                  "--format=%H%x09%cI%x09%s")
        commits = [line.split("\t", 2) for line in log.splitlines() if line.count("\t") >= 2]
    else:
        commits = []
        for page in range(1, 11):
            got = json.loads(gh(f"repos/{REPO}/commits?sha={BRANCH}&since={since}&per_page=100&page={page}"))
            commits += [(c["sha"], c["commit"]["committer"]["date"], c["commit"]["message"].split("\n", 1)[0])
                        for c in got]
            if len(got) < 100:
                break
    rows = []
    for sha, at, subject in commits:
        subject = subject.strip()
        worker = next((name for pat, name in WORKERS if re.match(pat, subject, re.I)), "Other")
        what = re.sub(r"^[^:]{1,30}:\s*", "", subject)
        at = dt.datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        rows.append({"sha": sha[:8], "at": at, "worker": worker, "what": what})
    return rows


def board_listing(folder: str) -> list[str]:
    if GIT_DIR:
        return [n.rsplit("/", 1)[-1] for n in git("ls-tree", "--name-only", f"refs/remotes/origin/{BRANCH}", f"{folder}/").split()]
    return [e["name"] for e in json.loads(gh(f"repos/{REPO}/contents/{folder}?ref={BRANCH}"))]


def agents() -> list[dict]:
    """One row per agent: the roster, its newest log entry (as plain text) and its next tasks from TASKS.md."""
    logs = set(board_listing("log"))
    tasks_md = file_text("TASKS.md")
    rows = []
    for name, _pat, key, where, schedule, role, every_h, w0, w1 in ROSTER:
        last_head, last_report = "", ""
        if key == "merge-gate" and "merge-gate.md" not in logs and "gate.md" in logs:
            key_file = "gate.md"
        else:
            key_file = f"{key}.md"
        if key_file in logs:
            text = file_text(f"log/{key_file}")
            entries = re.split(r"\n(?=### )", text.strip())
            entry = next((e for e in entries if e.startswith("### ")), "")
            if entry:
                head, _, body = entry.partition("\n")
                last_head = head.lstrip("# ").strip()
                last_report = clean(body)[:1200]
        sec = re.search(rf"^## {re.escape(key)}\s*\n(.*?)(?=^## |\Z)", tasks_md, re.M | re.S)
        nxt = clean(sec.group(1))[:800] if sec else ""
        rows.append({"agent": name, "key": key, "where": where, "schedule": schedule, "role": role,
                     "every_hours": every_h, "window_start": w0, "window_end": w1,
                     "last_report_at": last_head, "last_report": last_report, "next": nxt})
    return rows


def gate() -> list[dict]:
    """The merge gate's decisions, newest first: when, branch, outcome, reason."""
    rows = []
    for m in re.finditer(r"^### (\S+ \S+) UTC (\S+) \((\w+)\): (\w+)\s*\n+(.*?)(?=^### |\Z)",
                         file_text("GATE.md"), re.M | re.S):
        at, branch, sha, outcome, reason = m.groups()
        prev = rows[-1] if rows else None
        if prev and (prev["branch"], prev["commit"], prev["outcome"]) == (branch, sha, outcome.capitalize()):
            # The gate logs a waiting branch every hour: keep the newest entry and count the repeats.
            prev["repeats"] = prev.get("repeats", 1) + 1
            prev["since"] = at.replace(" ", "T") + ":00Z"
            continue
        rows.append({"id": f"{at} {branch}", "at": at.replace(" ", "T") + ":00Z", "branch": branch, "commit": sha,
                     "outcome": outcome.capitalize(), "reason": " ".join(reason.split())})
    return rows


# The page's database refuses a document over 262,144 bytes (seen 2026-12-02: gate and updates went
# unrefreshed from 2026-11-29 because each had grown past it). Keep the newest rows within a margin.
DOC_BYTE_LIMIT = 230_000


def fit(rows: list[dict]) -> list[dict]:
    """Drop the oldest rows (lists are newest first) until the stored document fits the limit."""
    size = lambda r: len(json.dumps({"rows": r, "at": "2026-01-01T00:00:00Z"}, ensure_ascii=False).encode())
    while rows and size(rows) > DOC_BYTE_LIMIT:
        rows = rows[: max(1, int(len(rows) * 0.95))] if len(rows) > 20 else rows[:-1]
    return rows


def board_file(name: str) -> str:
    return file_text(name) if name in board_listing_root() else ""


def board_listing_root() -> list[str]:
    if GIT_DIR:
        return git("ls-tree", "--name-only", f"refs/remotes/origin/{BRANCH}").split()
    return [e["name"] for e in json.loads(gh(f"repos/{REPO}/contents?ref={BRANCH}"))]


def brief() -> list[dict]:
    """The chief of staff's brief as rows: one per section line."""
    text, rows, section, title = board_file("BRIEF.md"), [], "", ""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            title = s[2:].strip()
        elif s.startswith("## "):
            section = s[3:].strip()
        elif s and section:
            rows.append({"n": len(rows) + 1, "title": title, "section": section, "text": clean(s)})
        elif s and not section and title:
            rows.append({"n": len(rows) + 1, "title": title, "section": "Headline", "text": clean(s)})
    return rows


def updates() -> list[dict]:
    """UPDATES.md entries: number, who, date, title and the labelled lines under each."""
    rows = []
    for m in re.finditer(r"^### (U\d+) \(([^,]+), (\d{4}-\d{2}-\d{2})\) (.*?)\n(.*?)(?=^### |^## |\Z)",
                         board_file("UPDATES.md"), re.M | re.S):
        uid, who, day, title, body = m.groups()
        fields = dict(re.findall(r"\*\*([^*]+)\*\*:?\s*(.*?)(?=\n\*\*|\n-\s\*\*|\Z)", body, re.S))
        rows.append({"id": uid, "from": who.strip(), "date": day, "title": clean(title),
                     "body": clean(body)[:1500], "todo": clean(fields.get("What to do", fields.get("Suggested step", "")))[:400]})
    rows.sort(key=lambda r: -int(r["id"][1:]))
    return rows


def main() -> None:
    global GIT_DIR
    out = Path(sys.argv[1])
    if "--git" in sys.argv:
        GIT_DIR = sys.argv[sys.argv.index("--git") + 1]
        git("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}")
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("questions", questions()), ("ranked", ranked()), ("activity", activity()),
                       ("agents", agents()), ("gate", fit(gate())), ("brief", brief()), ("updates", fit(updates()))):
        (out / f"{name}.json").write_text(json.dumps(rows, indent=1))
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
