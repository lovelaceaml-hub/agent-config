#!/usr/bin/env python3
"""Export the OM RCM Haiku team board (branch team-board) as JSON rows for the "RCM Team Board" dashboard.

    python3 -I team-board-export.py <out_dir>                     # on the Mac: reads GitHub through `gh`
    python3 -I team-board-export.py <out_dir> --git <repo_dir>    # in a cloud session: a checkout of the repo

Writes questions.json, ranked.json and activity.json (arrays of row objects) to out_dir. With --git it fetches the
team-board branch into that checkout and reads it with git (cloud sessions have git, not `gh`); otherwise it uses
the `gh` CLI. Standard library otherwise. The board holds no patient details (team/RULES.md), and nothing here adds
any: questions, proposal titles and commit subjects only.
"""
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = "lovelaceaml-hub/om-revenue-cycle-management"
BRANCH = "team-board"
# The team roster: name, commit-subject prefix, log/TASKS key, where and when it runs, what it does.
ROSTER = [
    ("Coordinator", r"^coordinator\b", "coordinator", "Cloud", 47,
     "Assigns each worker its next tasks, keeps them off each other and rewrites the board."),
    ("Code health", r"^code[ -]health\b", "code-health", "Cloud", 5,
     "Fixes small mistakes: docs that no longer match the code, unused code, small bugs."),
    ("Docs keeper", r"^docs[ -]keeper\b", "docs-keeper", "Cloud", 12,
     "Keeps every doc current and consistent with the code and the newest decisions."),
    ("Test watcher", r"^test[ -]watcher\b", "test-watcher", "Cloud", 20,
     "Runs the focused tests for whatever changed recently."),
    ("Docs consolidator", r"^docs[ -]consolidator\b", "docs-consolidator", "Cloud", 27,
     "Merges repeated docs so each fact lives in one place, and trims bloat."),
    ("Researcher", r"^researcher\b", "researcher", "Cloud", 35,
     "Writes a sourced one-page note on an open question."),
    ("Refactorer", r"^refactorer\b", "refactorer", "Cloud", 42,
     "Makes small refactors that keep behavior exactly the same."),
    ("Project scout", r"^scout\b", "scout", "Cloud", 50,
     "Proposes new projects in a ranked list; never starts one."),
    ("Merge gate", r"^(merge[ -])?gate\b", "gate", "Mac", 40,
     "Merges a fix into the live code only when it is small and every check passes."),
    ("Figures checker", r"^figures?([ -]checker)?\b", "figures-checker", "Mac", 40,
     "Reruns the read-only report checks against the bank totals."),
]
WORKERS = [(pat, name) for name, pat, *_ in ROSTER]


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
            rows.append({"q": q, "from": who.strip().capitalize(), "date": day, "status": status,
                         "question": ask.strip(), "options": opts.group(1).strip() if opts else "",
                         "recommendation": rec.group(1).strip() if rec else "",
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
    for name, _pat, key, where, minute, role in ROSTER:
        last_head, last_report = "", ""
        if f"{key}.md" in logs:
            text = file_text(f"log/{key}.md")
            entries = re.split(r"\n(?=### )", text.strip())
            entry = next((e for e in entries if e.startswith("### ")), "")
            if entry:
                head, _, body = entry.partition("\n")
                last_head = head.lstrip("# ").strip()
                last_report = clean(body)[:1200]
        sec = re.search(rf"^## {re.escape(key)}\s*\n(.*?)(?=^## |\Z)", tasks_md, re.M | re.S)
        nxt = clean(sec.group(1))[:800] if sec else ""
        rows.append({"agent": name, "key": key, "where": where, "minute": minute, "role": role,
                     "last_report_at": last_head, "last_report": last_report, "next": nxt})
    return rows


def gate() -> list[dict]:
    """The merge gate's decisions, newest first: when, branch, outcome, reason."""
    rows = []
    for m in re.finditer(r"^### (\S+ \S+) UTC (\S+) \((\w+)\): (\w+)\s*\n+(.*?)(?=^### |\Z)",
                         file_text("GATE.md"), re.M | re.S):
        at, branch, sha, outcome, reason = m.groups()
        rows.append({"id": f"{at} {branch}", "at": at.replace(" ", "T") + ":00Z", "branch": branch, "commit": sha,
                     "outcome": outcome.capitalize(), "reason": " ".join(reason.split())})
    return rows


def main() -> None:
    global GIT_DIR
    out = Path(sys.argv[1])
    if "--git" in sys.argv:
        GIT_DIR = sys.argv[sys.argv.index("--git") + 1]
        git("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}")
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("questions", questions()), ("ranked", ranked()), ("activity", activity()),
                       ("agents", agents()), ("gate", gate())):
        (out / f"{name}.json").write_text(json.dumps(rows, indent=1))
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
