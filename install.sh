#!/usr/bin/env bash
# Usage: install.sh <skill|all> [--agent claude|copilot|antigravity|gemini|codex|cursor|all] [--project]
set -euo pipefail
REPO="${SKILLS_REPO:-DevAhmedHady/Skills}"
BRANCH="${SKILLS_BRANCH:-main}"
skill="${1:-}"; shift || true
agent="claude"; project=0
while [ $# -gt 0 ]; do
  case "$1" in
    --agent) agent="${2:?missing agent}"; shift 2;;
    --project) project=1; shift;;
    *) echo "Unknown option: $1" >&2; exit 1;;
  esac
done
[ -n "$skill" ] || { echo "Usage: install.sh <skill|all> [--agent NAME] [--project]" >&2; exit 1; }

dir_for() {
  local g p
  case "$1" in
    claude) g=~/.claude/skills; p=.claude/skills;;
    copilot) g=~/.copilot/skills; p=.github/skills;;
    antigravity) g=~/.gemini/antigravity/skills; p=.agent/skills;;
    gemini) g=~/.gemini/skills; p=.gemini/skills;;
    codex) g=~/.codex/skills; p=.codex/skills;;
    cursor) g=~/.cursor/skills; p=.cursor/skills;;
    *) echo "Unknown agent: $1" >&2; exit 1;;
  esac
  if [ "$project" = 1 ]; then echo "$p"; else echo "$g"; fi
}

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
here="$(cd "$(dirname "$0")" 2>/dev/null && pwd || true)"
if [ -n "$here" ] && [ -d "$here/skills" ]; then
  src="$here/skills"
else
  curl -fsSL "https://github.com/$REPO/archive/refs/heads/$BRANCH.tar.gz" | tar -xz -C "$tmp"
  src="$(echo "$tmp"/*/skills)"
fi

if [ "$skill" = all ]; then
  names="$(cd "$src" && ls -d */ | tr -d /)"
else
  if ! [[ "$skill" =~ ^[A-Za-z0-9._-]+$ ]] || [ ! -d "$src/$skill" ]; then
    echo "Skill not found: $skill" >&2; exit 1
  fi
  names="$skill"
fi
if [ "$agent" = all ]; then agents="claude copilot antigravity gemini codex cursor"; else agents="$agent"; fi

for a in $agents; do
  dest="$(dir_for "$a")"; mkdir -p "$dest"
  for n in $names; do
    rm -rf "$dest/$n"; cp -R "$src/$n" "$dest/$n"
    echo "Installed $n -> $dest/$n ($a)"
  done
done
