#!/bin/bash
# Put the one-copy rules live on the Mac. Only Anthony's approval starts this with --apply.
#   bash scripts/apply-one-copy.sh            show what would change, touch nothing
#   bash scripts/apply-one-copy.sh --apply    back up, then change the six live paths
#   bash scripts/apply-one-copy.sh --undo     put the backed-up files back
# It stops if a live rules file changed after the 2026-11-03 snapshot, so no newer rule gets overwritten.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
BACKUP="$HOME/.claude/backups/rules-before-one-copy-2026-11-03"
mode=${1:-show}
hash_of() { if [ -e "$1" ]; then shasum -a 256 "$1" | awk '{print $1}'; else echo missing; fi; }

# name in rules/snapshots/2026-11-03 | live path under $HOME
PAIRS="claude-AGENTS.md|.claude/AGENTS.md
claude-CLAUDE.md|.claude/CLAUDE.md
claude-INSTRUCTIONS.md|.claude/INSTRUCTIONS.md
home-AGENTS.md|AGENTS.md
projects-AGENTS.md|Projects/AGENTS.md
projects-anthony-policy.md|Projects/.claude/rules/anthony-policy.md"

if [ "$mode" = "--undo" ]; then
  [ -d "$BACKUP" ] || { echo "No backup at $BACKUP"; exit 1; }
  while IFS='|' read -r snap live; do
    rm -f "$HOME/$live"
    mkdir -p "$(dirname "$HOME/$live")"
    cp -p "$BACKUP/$snap" "$HOME/$live"
    echo "restored ~/$live"
  done <<< "$PAIRS"
  for d in "$ROOT"/rules/on-demand/*/; do
    n=$(basename "$d")
    rm -f "$HOME/.agents/skills/$n"
    rm -rf "$HOME/.claude/skills/$n"
    echo "removed on-demand rule $n"
  done
  exit 0
fi

python3 -I scripts/check-rules.py
changed=0
while IFS='|' read -r snap live; do
  if [ "$(hash_of "$HOME/$live")" != "$(hash_of "rules/snapshots/2026-11-03/$snap")" ]; then
    echo "CHANGED SINCE SNAPSHOT: ~/$live"
    changed=1
  fi
done <<< "$PAIRS"
if [ "$changed" = 1 ]; then
  echo "Stopped. Carry the new wording into rules/INSTRUCTIONS.md, refresh the snapshot, then run this again."
  exit 1
fi

cat <<PLAN
~/.claude/INSTRUCTIONS.md                     replaced by rules/INSTRUCTIONS.md
~/.claude/CLAUDE.md                           becomes a link to INSTRUCTIONS.md (the 2026-09-30 layout the audit checks)
~/.claude/AGENTS.md                           becomes a pointer
~/AGENTS.md                                   becomes a pointer
~/Projects/AGENTS.md                          becomes a pointer
~/.claude/skills/<name>                       on-demand rules installed: $(ls "$ROOT/rules/on-demand" | tr '\n' ' ')
~/Projects/.claude/rules/anthony-policy.md    removed from the Mac folder (kept in the backup; 7 project repos keep their copy)
Backup: $BACKUP
Codex and Gemini already link to INSTRUCTIONS.md, so they pick this up with no change.
PLAN
[ "$mode" = "--apply" ] || { echo; echo "Nothing changed. Run with --apply to do this."; exit 0; }

mkdir -p "$BACKUP"
while IFS='|' read -r snap live; do cp -p "$HOME/$live" "$BACKUP/$snap"; done <<< "$PAIRS"
cp "$ROOT/rules/INSTRUCTIONS.md" "$HOME/.claude/INSTRUCTIONS.md"
ln -sfn INSTRUCTIONS.md "$HOME/.claude/CLAUDE.md"
cp "$ROOT/rules/thin/claude-AGENTS.md" "$HOME/.claude/AGENTS.md"
cp "$ROOT/rules/thin/home-AGENTS.md" "$HOME/AGENTS.md"
cp "$ROOT/rules/thin/projects-AGENTS.md" "$HOME/Projects/AGENTS.md"
rm -f "$HOME/Projects/.claude/rules/anthony-policy.md"
for d in "$ROOT"/rules/on-demand/*/; do
  n=$(basename "$d")
  mkdir -p "$HOME/.claude/skills/$n" "$HOME/.agents/skills"
  cp "$d/SKILL.md" "$HOME/.claude/skills/$n/SKILL.md"
  ln -sfn "$HOME/.claude/skills/$n" "$HOME/.agents/skills/$n"
done
echo "Done. New sessions use the one-copy rules. Open sessions keep what they loaded until they compact, then read the new file. No rule is lost either way."
