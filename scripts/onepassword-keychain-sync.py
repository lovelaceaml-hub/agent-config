#!/usr/bin/env python3
"""Copies every Login item of Anthony's 1Password into the Mac's login keychain (Anthony, 2026-10-30: "All my logins
in 1Password"), so automations on this Mac can sign in with no Touch ID.

    python3 scripts/onepassword-keychain-sync.py          copy (1Password asks for Touch ID once)
    python3 scripts/onepassword-keychain-sync.py --list   what is copied: titles and web addresses only

Each login is one keychain item: service `1password-login`, account = the 1Password item id, value = JSON with title,
web addresses, user name, password, authenticator (its otpauth:// address) and other text fields by label. Read one
with `security find-generic-password -s 1password-login -a <item id> -w` (a long one is stored in parts
`<item id>#1`, `#2`, ..., and that item then holds {"parts": n}: `read()` here joins them). A login deleted from 1Password is removed
from the keychain at the next sync. 1Password stays the source: change a password there, then sync again.

Values go to `security` on its standard input as hex, never on a command line; this prints titles and counts only,
never a user name or password. Items are read with no prompt by any program running as Anthony on this Mac: that is
the point, and the risk he chose.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys

SERVICE = "1password-login"
INDEX = "_index"   # the item ids copied last time, so deleted logins are removed


def op(*args: str):
    path = shutil.which("op") or "/opt/homebrew/bin/op"
    done = subprocess.run([path, *args, "--format", "json"], capture_output=True, text=True, timeout=180)
    if done.returncode != 0:
        sys.exit("1Password refused (is the app unlocked, with Settings > Developer > Integrate with 1Password CLI on?)")
    return json.loads(done.stdout or "null")


def _text(out: str) -> str:
    """`security -w` prints a value with characters outside plain text (accents, line breaks) as hex instead."""
    if out and not out.startswith("{") and all(c in "0123456789abcdef" for c in out) and len(out) % 2 == 0:
        return bytes.fromhex(out).decode("utf-8")
    return out


def read(account: str):
    done = subprocess.run(["security", "find-generic-password", "-s", SERVICE, "-a", account, "-w"],
                          capture_output=True, text=True, timeout=15)
    if done.returncode != 0:
        return None
    try:
        data = json.loads(_text(done.stdout.strip()))
    except ValueError:
        return None
    if isinstance(data, dict) and set(data) == {"parts"}:
        chunks = [read(f"{account}#{n}") for n in range(1, int(data["parts"]) + 1)]
        if not all(isinstance(c, str) for c in chunks):
            return None
        try:
            return json.loads("".join(chunks))
        except ValueError:
            return None
    return data


LINE_MAX = 3600   # `security -i` cuts a command line at about 4,000 characters: a longer value goes in parts
PART = 1500       # characters of the JSON text per part (hex doubles them)


def _put(account: str, data) -> None:
    hexed = json.dumps(data).encode("utf-8").hex()
    subprocess.run(["security", "-i"], input=f"add-generic-password -U -s {SERVICE} -a {account} -X {hexed}\n",
                   capture_output=True, text=True, timeout=30)


def write(account: str, data) -> bool:
    text = json.dumps(data)
    if len(text.encode("utf-8").hex()) <= LINE_MAX:
        _put(account, data)
    else:   # parts `<id>#1`, `<id>#2`, ... and `<id>` = {"parts": n}; read() joins them
        chunks = [text[k:k + PART] for k in range(0, len(text), PART)]
        for n, chunk in enumerate(chunks, 1):
            _put(f"{account}#{n}", chunk)
        _put(account, {"parts": len(chunks)})
    return read(account) == data


def delete(account: str) -> None:
    for name in [account] + [f"{account}#{n}" for n in range(1, 20)]:
        subprocess.run(["security", "delete-generic-password", "-s", SERVICE, "-a", name], capture_output=True,
                       timeout=15)


def fields(item: dict) -> dict:
    out = {"title": item.get("title") or "", "vault": (item.get("vault") or {}).get("name", ""),
           "urls": [u.get("href", "") for u in item.get("urls") or []],
           "username": "", "password": "", "totp_secret": "", "extra": {}}
    for f in item.get("fields") or []:
        purpose, kind = f.get("purpose"), f.get("type")
        label, value = str(f.get("label") or "").strip().lower(), str(f.get("value") or "")
        if purpose == "USERNAME":
            out["username"] = value
        elif purpose == "PASSWORD":
            out["password"] = value
        elif kind == "OTP":
            out["totp_secret"] = value
        elif kind in ("STRING", "CONCEALED", "EMAIL", "URL", "PHONE") and label and value and label != "notesplain":
            out["extra"][label] = value
    return out


def main() -> int:
    if "--list" in sys.argv:
        for account in read(INDEX) or []:
            data = read(account) or {}
            print(f"{data.get('title', '?')} | {', '.join(data.get('urls') or []) or '(no web address)'}")
        return 0
    items = op("item", "list", "--categories", "Login") or []
    copied, failed, ids = 0, [], []
    for i in items:
        data = fields(op("item", "get", i["id"], "--reveal") or {})
        if write(i["id"], data):
            copied += 1
            ids.append(i["id"])
        else:
            failed.append(i.get("title") or i["id"])
    gone = [a for a in (read(INDEX) or []) if a not in ids and a not in [x["id"] for x in items]]
    for account in gone:
        delete(account)
    write(INDEX, ids + [x["id"] for x in items if x["id"] not in ids and (x.get("title") or x["id"]) in failed])
    print(f"1Password logins copied to the keychain: {copied} of {len(items)}; removed (deleted in 1Password): "
          f"{len(gone)}.")
    if failed:
        print("Could not be saved: " + ", ".join(failed) + ".")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
