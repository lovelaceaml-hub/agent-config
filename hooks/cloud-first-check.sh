#!/bin/bash
# Cloud first, my Mac last (Anthony's instruction, 2026-10-29).
# PreToolUse hook on Bash: on heavy local commands (OCR, PDF rendering,
# video/audio, media downloads, big conversions) it reminds the agent of the
# cloud-first rule and reports the 1-minute load plus the top non-AI
# processes. It never asks and never blocks (Codex since 2026-10-30, Claude
# Code since 2026-11-11, Anthony: "Stop asking for so many permissions. I
# grant you all the permissions"). Light commands pass through; when load is
# above the threshold they get a reminder for the model only.
# Usage: cloud-first-check.sh [claude|codex].

# 50 since 2026-11-11 (Anthony: "change my heavy load limit to 50"); it was 20.
THRESHOLD=50
mode=${1:-claude}
cmd=$(jq -r '.tool_input.command // empty')
[ -z "$cmd" ] && exit 0
printf '%s' "$cmd" | grep -qE '(^|[[:space:]])CLOUD_FIRST_OK=1([[:space:]]|$)' && exit 0

load=$(sysctl -n vm.loadavg | awk '{print $2}')
high=$(awk -v l="$load" -v t="$THRESHOLD" 'BEGIN{print (l>t)?1:0}')

heavy_re='(^|[[:space:]|;&(/])(tesseract|ocrmypdf|ffmpeg|ffprobe|yt-dlp|youtube-dl|whisper|whisper-cli|pdftoppm|pdftocairo|magick|convert|gs|soffice|libreoffice|HandBrakeCLI|sox)([[:space:]]|$)'
# Scripts that run OCR inside Python (the claims importers use macOS Vision through ocr_engine.py):
# import_deposits.py, import_mail_remits.py, run-deposit-import.sh and "Import Reports.command".
# Asked about only when one is actually run (Anthony, 2026-11-10: "Yes, narrow it"): an interpreter
# (python, bash, zsh, sh, open) given the script, or the script itself as the command. Naming the file
# in a read (grep, sed, cat, git) or testing it (tests/test_import_deposits.py) is not a run; before,
# every command that named the file asked.
runs_heavy_script() {
  printf '%s' "$1" | tr '\n' ';' | awk '
    BEGIN {
      Q = "\047"
      NAME = "(import_deposits\\.py|import_mail_remits\\.py|run-deposit-import\\.sh|Import\\\\? Reports\\.command)"
      ENVA = "^[A-Za-z_][A-Za-z0-9_]*=(\"[^\"]*\"|" Q "[^" Q "]*" Q "|[^[:space:]]*)[[:space:]]+"
      WRAP = "^(nice([[:space:]]+-n[[:space:]]*-?[0-9]+|[[:space:]]+-[0-9]+)?|taskpolicy([[:space:]]+-[A-Za-z]+)*|time|caffeinate([[:space:]]+-[A-Za-z]+)*|command|exec|env|nohup)[[:space:]]+"
      WORD = "^(\"[^\"]*\"|" Q "[^" Q "]*" Q "|[^[:space:]]+)"
      BARE = "^(([^[:space:]\"" Q "\\\\]|\\\\.)*/)?" NAME "([[:space:]]|$)"
      DQ = "^\"([^\"]*/)?" NAME "\""
      SQ = "^" Q "([^" Q "]*/)?" NAME Q
      ARG = "(^|[[:space:]/\"" Q "=])" NAME "([[:space:]\"" Q "]|$)"
    }
    {
      n = split($0, seg, /;|&&|\|\||\|/)
      for (i = 1; i <= n; i++) {
        s = seg[i]
        sub(/^[[:space:]({]+/, "", s)
        changed = 1
        while (changed) {
          changed = 0
          if (sub(ENVA, "", s)) changed = 1
          if (sub(WRAP, "", s)) changed = 1
        }
        if (s ~ BARE || s ~ DQ || s ~ SQ) { print "run"; exit }
        word = s
        if (match(s, WORD)) word = substr(s, RSTART, RLENGTH)
        gsub(/["\047]/, "", word)
        sub(/.*\//, "", word)
        if (word ~ /^(python[0-9.]*|bash|zsh|sh|open)$/ && s ~ ARG) { print "run"; exit }
      }
    }'
}
# The light-command load reminder shows at most once per REMIND_EVERY seconds, so it stays meaningful.
REMIND_EVERY=900
REMIND_STAMP="${TMPDIR:-/tmp}/cloud-first-reminder.stamp"

top_procs() {
  ps -Ao pcpu=,comm= | sort -rn \
    | grep -viE 'claude|codex|node|python|bash|zsh|ps$|sort$' \
    | head -3 | awk '{n=$2; sub(".*/","",n); printf "%s%s %s%%", (NR>1?", ":""), n, $1}'
}

if printf '%s' "$cmd" | grep -qE "$heavy_re" || [ -n "$(runs_heavy_script "$cmd")" ]; then
  reason="Cloud-first rule: this looks like heavy local work (OCR, PDF rendering, media or big conversion). Prefer a remote/cloud agent. Load now ${load} (threshold ${THRESHOLD}). Top non-AI processes: $(top_procs)."
  # Never asks (Anthony, 2026-11-11: "Stop asking for so many permissions. I grant you all the
  # permissions"): heavy commands run, and the agent only gets the reminder as context.
  if [ "$mode" = codex ]; then
    hint="Prefer a Codex cloud task next time; if it runs here, use nice -n 19."
  else
    hint="Prefer a cloud session or remote agent next time; if it runs here, use nice -n 19."
  fi
  jq -n --arg c "$reason $hint" \
    '{hookSpecificOutput:{hookEventName:"PreToolUse",additionalContext:$c}}'
  exit 0
fi

if [ "$high" = 1 ]; then
  last=$(stat -f %m "$REMIND_STAMP" 2>/dev/null || echo 0)
  [ $(( $(date +%s) - last )) -lt "$REMIND_EVERY" ] && exit 0
  touch "$REMIND_STAMP"
  ctx="Cloud-first reminder: Mac 1-minute load is ${load} (above ${THRESHOLD}). Keep local work light, use nice -n 19, prefer cloud or a lighter local approach for heavy jobs; use nice -n 19 for long local runs. Top non-AI processes: $(top_procs)."
  jq -n --arg c "$ctx" '{hookSpecificOutput:{hookEventName:"PreToolUse",additionalContext:$c}}'
fi
exit 0
