#!/bin/bash
# Refresh this checkout from a reviewed canonical commit. Does not commit, push or change a cloud environment.
set -euo pipefail
cd "$(dirname "$0")/.."
source_repo="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
if [ "$#" != 1 ]; then
  echo "Usage: $0 <published claude-config commit>" >&2
  exit 2
fi
commit="$(git -C "$source_repo" rev-parse --verify "$1^{commit}")"
if ! git -C "$source_repo" merge-base --is-ancestor "$commit" refs/remotes/origin/main; then
  echo "The requested commit is not in claude-config origin/main. Fetch and verify the published commit first." >&2
  exit 1
fi
blob="$(git -C "$source_repo" rev-parse "$commit:INSTRUCTIONS.md")"
git -C "$source_repo" show "$commit:INSTRUCTIONS.md" > rules/INSTRUCTIONS.md
python3 -I - "$commit" "$blob" <<'PY'
import json
import sys
from pathlib import Path

data = dict(repository="lovelaceaml-hub/claude-config", path="INSTRUCTIONS.md", commit=sys.argv[1], blob=sys.argv[2])
Path("rules/source.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY
python3 -I scripts/build.py
python3 -I scripts/check-rules.py
echo "Snapshot refreshed and verified locally. Review and publish only the intended changes."
