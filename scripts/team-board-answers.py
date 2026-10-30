#!/usr/bin/env python3
"""Write Anthony's answers from the RCM Team Board page into QUESTIONS.md on the team-board branch.

    python3 -I team-board-answers.py <answers.json> <QUESTIONS.md>

answers.json is a list of {"q": "Q3", "choice": "a", "choice_text": "approve both", "text": "...", "at": ISO time}
as the page saved them. Each open question whose Answer: line is still blank gets
"Answer: (Anthony, <date>, from the board) (a) approve both. <text>". A question that already has an answer, or
is not on the board, is left alone. Prints one line per answer: "<Q> written|already answered|not found", so the
caller marks only the written ones as sent. The coordinator moves answered questions to ## Answered as usual.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def answer_line(a: dict) -> str:
    day = (a.get("at") or "")[:10]
    parts = []
    if a.get("choice"):
        parts.append(f"({a['choice']}) {a.get('choice_text', '').strip()}".strip().rstrip(".") + ".")
    if (a.get("text") or "").strip():
        parts.append(" ".join(a["text"].split()))
    return f"Answer: (Anthony, {day}, from the board) " + " ".join(parts)


def main() -> None:
    answers = json.loads(Path(sys.argv[1]).read_text())
    path = Path(sys.argv[2])
    text = path.read_text()
    for a in answers:
        q = a.get("q", "")
        if not re.fullmatch(r"Q\d+", q) or not (a.get("choice") or (a.get("text") or "").strip()):
            print(f"{q} not found")
            continue
        m = re.search(rf"^### {q} \(.*?(?=^### |^## |\Z)", text, re.M | re.S)
        if not m:
            print(f"{q} not found")
            continue
        block = m.group(0)
        blank = re.search(r"^Answer:[ \t]*$", block, re.M)
        if not blank:
            print(f"{q} already answered")
            continue
        new_block = block[:blank.start()] + answer_line(a) + block[blank.end():]
        text = text[:m.start()] + new_block + text[m.end():]
        print(f"{q} written")
    path.write_text(text)


if __name__ == "__main__":
    main()
