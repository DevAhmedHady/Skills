# Skills

My personal agent skills, installable on Claude Code, GitHub Copilot, Antigravity, Gemini CLI, Codex and Cursor.

## Add a skill
Create `skills/<name>/SKILL.md` (with `name` and `description` frontmatter; see `skills/example-skill`) and push to `main`.
The GitHub Pages site (`https://<user>.github.io/Skills/`) is rebuilt automatically and lists every skill with its install commands.
Enable it once under **Settings → Pages → Source: GitHub Actions**.

## Install
```bash
curl -fsSL https://raw.githubusercontent.com/DevAhmedHady/Skills/main/install.sh | bash -s -- <skill|all> --agent <claude|copilot|antigravity|gemini|codex|cursor|all> [--project]
```
`--project` installs into the current project instead of your home directory.

## Build the page locally
```bash
python3 scripts/build_site.py   # writes docs/index.html and docs/skills.json
```
