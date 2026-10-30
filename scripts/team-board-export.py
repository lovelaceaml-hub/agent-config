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
WORKERS = [  # commit-subject prefix -> worker name
    (r"^(code[ -]health)\b", "Code health"),
    (r"^(test[ -]watcher)\b", "Test watcher"),
    (r"^researcher\b", "Researcher"),
    (r"^scout\b", "Project scout"),
    (r"^coordinator\b", "Coordinator"),
    (r"^(merge[ -])?gate\b", "Merge gate"),
    (r"^figures?([ -]checker)?\b", "Figures checker"),
]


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


def activity(hours: int = 72) -> list[dict]:
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    if GIT_DIR:
        log = git("log", f"refs/remotes/origin/{BRANCH}", f"--since={since}", "-n", "100",
                  "--format=%H%x09%cI%x09%s")
        commits = [line.split("\t", 2) for line in log.splitlines() if line.count("\t") >= 2]
    else:
        commits = [(c["sha"], c["commit"]["committer"]["date"], c["commit"]["message"].split("\n", 1)[0])
                   for c in json.loads(gh(f"repos/{REPO}/commits?sha={BRANCH}&since={since}&per_page=100"))]
    rows = []
    for sha, at, subject in commits:
        subject = subject.strip()
        worker = next((name for pat, name in WORKERS if re.match(pat, subject, re.I)), "Other")
        what = re.sub(r"^[^:]{1,30}:\s*", "", subject)
        at = dt.datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        rows.append({"sha": sha[:8], "at": at, "worker": worker, "what": what})
    return rows


def main() -> None:
    global GIT_DIR
    out = Path(sys.argv[1])
    if "--git" in sys.argv:
        GIT_DIR = sys.argv[sys.argv.index("--git") + 1]
        git("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}")
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("questions", questions()), ("ranked", ranked()), ("activity", activity())):
        (out / f"{name}.json").write_text(json.dumps(rows, indent=1))
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
