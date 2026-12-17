#!/usr/bin/env python3
"""Scan skills/*/SKILL.md and generate docs/index.html and docs/skills.json."""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("GITHUB_REPOSITORY", "DevAhmedHady/Skills")
BRANCH = os.environ.get("SKILLS_BRANCH", "main")

# agent id, label, global skills dir, project skills dir
AGENTS = [
    ("claude", "Claude Code", "~/.claude/skills", ".claude/skills"),
    ("copilot", "GitHub Copilot", "~/.copilot/skills", ".github/skills"),
    ("antigravity", "Antigravity", "~/.gemini/antigravity/skills", ".agent/skills"),
    ("gemini", "Gemini CLI", "~/.gemini/skills", ".gemini/skills"),
    ("codex", "Codex", "~/.codex/skills", ".codex/skills"),
    ("cursor", "Cursor", "~/.cursor/skills", ".cursor/skills"),
]


def parse(path):
    text = open(path, encoding="utf-8").read()
    meta = {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip("\"'")
    return meta


def load_skills():
    out = []
    base = os.path.join(ROOT, "skills")
    for name in sorted(os.listdir(base)):
        f = os.path.join(base, name, "SKILL.md")
        if os.path.isfile(f):
            meta = parse(f)
            out.append({"id": name, "name": meta.get("name", name),
                        "description": meta.get("description", "")})
    return out


def cmd(skill, agent, scope):
    flag = " --project" if scope == "project" else ""
    return ("curl -fsSL https://raw.githubusercontent.com/%s/%s/install.sh"
            " | bash -s -- %s --agent %s%s" % (REPO, BRANCH, skill, agent, flag))


def render(skills):
    e = html.escape
    cards = []
    for s in skills:
        rows = []
        for aid, label, _, _ in AGENTS:
            rows.append("<details><summary>%s</summary>"
                        "<p>Global</p><pre>%s</pre>"
                        "<p>Current project</p><pre>%s</pre></details>"
                        % (e(label), e(cmd(s["id"], aid, "global")),
                           e(cmd(s["id"], aid, "project"))))
        rows.append("<details><summary>All agents</summary><pre>%s</pre></details>"
                    % e(cmd(s["id"], "all", "global")))
        cards.append("<section class='card'><h2>%s</h2><p>%s</p>%s</section>"
                     % (e(s["name"]), e(s["description"]), "".join(rows)))
    body = "".join(cards) or "<p>No skills yet.</p>"
    return ("""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Skills</title>
<style>body{font-family:system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem}
.card{border:1px solid #ccc;border-radius:8px;padding:1rem;margin:1rem 0}
pre{background:#f4f4f4;padding:.6rem;overflow:auto}</style></head><body>
<h1>Skills</h1><p>Install any skill with one command. Source:
<a href="https://github.com/%s">%s</a></p>
%s</body></html>""" % (e(REPO), e(REPO), body))


def main():
    skills = load_skills()
    d = os.path.join(ROOT, "docs")
    os.makedirs(d, exist_ok=True)
    data = {"repo": REPO, "skills": skills,
            "agents": [{"id": a, "name": n, "global": g, "project": p}
                       for a, n, g, p in AGENTS]}
    with open(os.path.join(d, "skills.json"), "w") as fh:
        json.dump(data, fh, indent=2)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render(skills))
    print("Generated site for %d skill(s)" % len(skills))


if __name__ == "__main__":
    sys.exit(main())
