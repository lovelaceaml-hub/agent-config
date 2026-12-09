#!/bin/bash
# Weekly GitHub check (Anthony's cloud-first rule: every project stays on GitHub, private and pushed).
# Lists folders with no repo or no GitHub remote, branches with unpushed commits, uncommitted changes, and any
# lovelaceaml-hub repo that is public. Reads local state only (no fetch), runs at low priority, changes nothing.
# Writes ~/Automation/github-check/latest.txt, one heartbeat line, and a notification only when something is off.
set -u
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
renice -n 19 $$ >/dev/null 2>&1

OUT_DIR="$HOME/Automation/github-check"
REPORT="$OUT_DIR/latest.txt"
HEARTBEATS="$HOME/Automation/heartbeats.jsonl"
IGNORE_FILE="$(cd "$(dirname "$0")/.." && pwd)/config/github-check-ignore.txt"
mkdir -p "$OUT_DIR"

ignored() {
  local name=$1 pat
  [ -f "$IGNORE_FILE" ] || return 1
  while IFS= read -r pat; do
    case "$pat" in ''|'#'*) continue ;; esac
    # shellcheck disable=SC2053
    [[ $name == $pat ]] && return 0
  done < "$IGNORE_FILE"
  return 1
}

issues=()
check_dir() {
  local dir=$1 name branch ahead
  name=$(basename "$dir")
  ignored "$name" && return
  if [ ! -d "$dir/.git" ]; then
    issues+=("not a git repo: $dir"); return
  fi
  if ! git -C "$dir" remote get-url origin >/dev/null 2>&1; then
    issues+=("no GitHub remote: $dir"); return
  fi
  [ -n "$(git -C "$dir" status --porcelain 2>/dev/null | head -1)" ] && issues+=("uncommitted changes: $dir")
  while read -r branch ahead; do
    [ "${ahead:-0}" -gt 0 ] && issues+=("$ahead unpushed commit(s) on $branch: $dir")
  done < <(git -C "$dir" for-each-ref --format='%(refname:short) %(upstream:track,nobracket)' refs/heads \
             | sed -n 's/^\([^ ]*\) ahead \([0-9]*\).*/\1 \2/p')
}

for dir in "$HOME"/Projects/*/ "$HOME/OM - Revenue Cycle Management/" "$HOME/Bible Education/"; do
  [ -d "$dir" ] && check_dir "${dir%/}"
done

public=$(gh repo list lovelaceaml-hub --visibility public --limit 200 --json name -q '.[].name' 2>/dev/null)
for r in $public; do issues+=("PUBLIC repo: lovelaceaml-hub/$r"); done

{
  echo "GitHub check $(date '+%Y-%m-%d %H:%M')"
  if [ ${#issues[@]} -eq 0 ]; then echo "All projects are on GitHub, private and pushed."; else printf '%s\n' "${issues[@]}"; fi
} > "$REPORT"

# "ok" means the check itself ran; found items mark the line "attention", which the fleet check shows without a failure alert.
status=""; [ ${#issues[@]} -eq 0 ] || status=',"status":"attention"'
printf '{"job":"github-check","ts":"%s","ok":true%s,"detail":"%s issue(s)"}\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$status" "${#issues[@]}" >> "$HEARTBEATS"
if [ -n "$status" ]; then
  osascript -e "display notification \"${#issues[@]} item(s) need attention. See ~/Automation/github-check/latest.txt\" with title \"GitHub check\"" >/dev/null 2>&1
fi
cat "$REPORT"
