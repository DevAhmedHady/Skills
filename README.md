# Skills

My personal agent skills, installable on Claude Code, GitHub Copilot, Antigravity, Gemini CLI, Codex and Cursor.

## Add a skill
Add a folder such as `skills/my-skill/` containing a `SKILL.md` file with `name` and `description` frontmatter, then push to `main`. The GitHub Pages site automatically lists every skill it finds and provides copyable install commands for the supported agents.

The site is published at [devahmedhady.github.io/Skills](https://devahmedhady.github.io/Skills/). To enable publishing, open **Settings → Pages** and select **GitHub Actions** as the build and deployment source. The workflow rebuilds and deploys the site on every push to `main`.

## Install
```bash
curl -fsSL https://raw.githubusercontent.com/DevAhmedHady/Skills/main/install.sh | bash -s -- <skill|all> --agent <claude|copilot|antigravity|gemini|codex|cursor|all> [--project]
```
`--project` installs into the current project instead of your home directory.

## Build the page locally
```bash
python3 scripts/build_site.py   # writes docs/index.html and docs/skills.json
```
