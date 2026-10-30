#!/bin/bash
# Cloud first, my Mac last (Anthony's instruction, 2026-10-29).
# PreToolUse hook on Bash: asks before heavy local commands (OCR, PDF
# rendering, video/audio, media downloads, big conversions) and reports the
# 1-minute load plus the top non-AI processes. Light commands pass through;
# when load is above the threshold they get a reminder for the model only.
# Usage: cloud-first-check.sh [claude|codex]. Codex hooks cannot "ask", so in
# codex mode heavy commands are denied until Anthony approves; the agent then
# reruns them prefixed with CLOUD_FIRST_OK=1.

THRESHOLD=20
mode=${1:-claude}
cmd=$(jq -r '.tool_input.command // empty')
[ -z "$cmd" ] && exit 0
printf '%s' "$cmd" | grep -qE '(^|[[:space:]])CLOUD_FIRST_OK=1([[:space:]]|$)' && exit 0

load=$(sysctl -n vm.loadavg | awk '{print $2}')
high=$(awk -v l="$load" -v t="$THRESHOLD" 'BEGIN{print (l>t)?1:0}')

heavy_re='(^|[[:space:]|;&(/])(tesseract|ocrmypdf|ffmpeg|ffprobe|yt-dlp|youtube-dl|whisper|whisper-cli|pdftoppm|pdftocairo|magick|convert|gs|soffice|libreoffice|HandBrakeCLI|sox)([[:space:]]|$)'

top_procs() {
  ps -Ao pcpu=,comm= | sort -rn \
    | grep -viE 'claude|codex|node|python|bash|zsh|ps$|sort$' \
    | head -3 | awk '{n=$2; sub(".*/","",n); printf "%s%s %s%%", (NR>1?", ":""), n, $1}'
}

if printf '%s' "$cmd" | grep -qE "$heavy_re"; then
  reason="Cloud-first rule: this looks like heavy local work (OCR, PDF rendering, media or big conversion). Prefer a remote/cloud agent. Load now ${load} (threshold ${THRESHOLD}). Top non-AI processes: $(top_procs)."
  decision=ask
  if [ "$mode" = codex ]; then
    decision=deny
    reason="$reason Move it to a Codex cloud task, or ask Anthony; if he approves running it locally, rerun prefixed with CLOUD_FIRST_OK=1 nice -n 19."
  fi
  jq -n --arg d "$decision" --arg r "$reason" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:$d,permissionDecisionReason:$r}}'
  exit 0
fi

if [ "$high" = 1 ]; then
  ctx="Cloud-first reminder: Mac 1-minute load is ${load} (above ${THRESHOLD}). Keep local work light, use nice -n 19, start no new heavy local jobs or agents; move heavy work to the cloud or ask Anthony. Top non-AI processes: $(top_procs)."
  jq -n --arg c "$ctx" '{hookSpecificOutput:{hookEventName:"PreToolUse",additionalContext:$c}}'
fi
exit 0
