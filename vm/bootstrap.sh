#!/bin/bash
# Turn a fresh Debian 12 VM into Anthony's always-on agent base.
# Run on the VM as the normal user:  bash bootstrap.sh
# Afterwards, sign in by hand (these need a browser): `claude` (claude.ai login), `codex login`, `gh auth login`,
# then start the server: tmux new -d -s rc 'claude remote-control --spawn worktree'
set -e
sudo apt-get update -q
sudo apt-get install -y -q git jq tmux python3 python3-venv curl ca-certificates gnupg unzip

# Node LTS (Codex CLI and MCP servers need it).
if ! command -v node >/dev/null; then
  curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
  sudo apt-get install -y -q nodejs
fi

# GitHub CLI.
if ! command -v gh >/dev/null; then
  curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" \
    | sudo tee /etc/apt/sources.list.d/github-cli.list >/dev/null
  sudo apt-get update -q && sudo apt-get install -y -q gh
fi

# Claude Code (native installer) and Codex.
command -v claude >/dev/null || curl -fsSL https://claude.ai/install.sh | bash
command -v codex >/dev/null || sudo npm install -g @openai/codex

# Anthony's rules for both tools, same as the cloud environments.
bash "$(dirname "$0")/../cloud/setup.sh"

# Codex helpers on Luna.
mkdir -p "$HOME/.codex"
grep -q default_subagent_model "$HOME/.codex/config.toml" 2>/dev/null \
  || printf 'default_subagent_model = "gpt-6-luna"\nsandbox_mode = "workspace-write"\n' >> "$HOME/.codex/config.toml"

mkdir -p "$HOME/repos"
echo "Done. Next: claude (sign in), codex login, gh auth login && gh auth setup-git,"
echo "then: tmux new -d -s rc 'claude remote-control --spawn worktree'"
