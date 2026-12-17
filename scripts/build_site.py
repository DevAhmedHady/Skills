#!/usr/bin/env python3
"""Scan skills/*/SKILL.md and generate docs/index.html and docs/skills.json."""
import html
import json
import os
import re
import shlex
import sys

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
    if not os.path.isdir(base):
        return out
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
            " | bash -s -- %s --agent %s%s"
            % (REPO, BRANCH, shlex.quote(skill), shlex.quote(agent), flag))


def render(skills):
    e = html.escape
    cards = []
    for s in skills:
        options = "".join(
            "<option value='%s'>%s</option>" % (e(aid, quote=True), e(label))
            for aid, label, _, _ in AGENTS
        )
        options += "<option value='all'>All supported agents</option>"
        global_command = e(cmd(s["id"], "claude", "global"), quote=True)
        project_command = e(cmd(s["id"], "claude", "project"), quote=True)
        cards.append(
            "<article class='skill-card' data-search='%s'>"
            "<div class='card-heading'><div><span class='eyebrow'>SKILL</span>"
            "<h2>%s</h2></div><code class='slug'>%s</code></div>"
            "<p class='description'>%s</p>"
            "<details><summary>Install this skill</summary>"
            "<div class='install-controls'><label>Agent<select class='agent-select'>%s"
            "</select></label><label>Install location<select class='scope-select'>"
            "<option value='global'>Personal (all projects)</option>"
            "<option value='project'>Current project</option></select></label></div>"
            "<div class='command-row'><code class='install-command' "
            "data-global='%s' data-project='%s'>%s</code>"
            "<button class='copy-button' type='button'>Copy command</button></div>"
            "<p class='copy-status' aria-live='polite'></p></details></article>"
            % (e((s["name"] + " " + s["description"] + " " + s["id"]).lower(), quote=True),
               e(s["name"]), e(s["id"]), e(s["description"]), options,
               global_command, project_command, global_command)
        )
    body = "".join(cards) or (
        "<div class='empty-state'><span class='empty-icon' aria-hidden='true'>✦</span>"
        "<h2>Your skill shelf is ready</h2><p>No skills have been added yet. "
        "Push a skill folder containing <code>SKILL.md</code> to the "
        "<code>skills/</code> directory and it will appear here automatically.</p>"
        "<a class='button-link' href='https://github.com/%s/tree/main/skills'>"
        "View the skills folder</a></div>" % e(REPO, quote=True)
    )
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#101318">
<meta name="description" content="A personal library of portable AI agent skills.">
<title>Skills — Personal Agent Skill Library</title>
<style>
:root{color-scheme:dark;--bg:#101318;--panel:#171c23;--line:#2a323e;--muted:#a3adba;
--text:#f2f5f8;--accent:#a5f3c5;--accent-ink:#102219}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50%% -20%%,#263d39 0,transparent 50%%),var(--bg);color:var(--text);font:16px/1.6 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
a{color:inherit}.shell{width:min(100%% - 40px,980px);margin:auto}
header{height:76px;border-bottom:1px solid #ffffff12}.topbar{height:100%%;display:flex;align-items:center;justify-content:space-between}
.brand{font-weight:750;letter-spacing:-.03em;text-decoration:none}.brand-mark{color:var(--accent);margin-right:9px}
.github-link{color:var(--muted);font-size:.9rem;text-decoration:none}.github-link:hover{color:var(--text)}
main{padding:82px 0 90px}.hero{max-width:730px;margin:0 auto 42px;text-align:center}
.eyebrow{color:var(--accent);font-size:.73rem;font-weight:750;letter-spacing:.15em}
h1{font-size:clamp(2.5rem,7vw,4.6rem);line-height:1.04;letter-spacing:-.065em;margin:19px 0}
.hero p{color:var(--muted);font-size:1.12rem;margin:0 auto;max-width:620px}
.repo-link{color:var(--accent);text-decoration:none}.repo-link:hover{text-decoration:underline}
.library-bar{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:0 0 16px}
.count{color:var(--muted);font-size:.9rem}.search{width:min(100%%,320px);background:#171c23;border:1px solid var(--line);border-radius:8px;color:var(--text);padding:11px 14px;font:inherit}
.search:focus,select:focus,button:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.skill-card{background:linear-gradient(145deg,#191f28,#151920);border:1px solid var(--line);border-radius:14px;padding:24px;margin:14px 0;box-shadow:0 12px 30px #00000014}
.card-heading{display:flex;align-items:center;justify-content:space-between;gap:16px}.card-heading .eyebrow{font-size:.65rem}
h2{letter-spacing:-.035em;line-height:1.2}.card-heading h2{margin:6px 0 0;font-size:1.5rem}
.slug,.description{color:var(--muted)}.slug{background:#ffffff08;padding:5px 9px;border-radius:6px;font-size:.8rem}
.description{margin:12px 0 20px}details{border-top:1px solid var(--line);padding-top:15px}
summary{cursor:pointer;font-weight:650}summary::marker{color:var(--accent)}
.install-controls{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0 12px}
label{display:grid;gap:6px;color:var(--muted);font-size:.82rem}select{min-width:190px;background:#101318;border:1px solid var(--line);border-radius:7px;color:var(--text);padding:9px 30px 9px 11px;font:inherit}
.command-row{display:flex;gap:10px;align-items:stretch}.install-command{flex:1;min-width:0;overflow-wrap:anywhere;background:#0d1117;border:1px solid #252d38;border-radius:8px;padding:12px;color:#d9e3ed;font: .82rem/1.55 ui-monospace,SFMono-Regular,Consolas,monospace}
button,.button-link{border:0;border-radius:8px;background:var(--accent);color:var(--accent-ink);font:700 .88rem system-ui;cursor:pointer;padding:0 14px;text-decoration:none;display:inline-flex;align-items:center;justify-content:center;white-space:nowrap}
button:hover,.button-link:hover{background:#c1f8d7}.copy-status{min-height:1.2em;margin:7px 0 0;color:var(--accent);font-size:.82rem}
.empty-state{text-align:center;border:1px dashed #3b4654;border-radius:14px;background:#ffffff04;padding:48px 24px;max-width:650px;margin:24px auto}
.empty-icon{display:inline-grid;place-items:center;width:48px;height:48px;background:#a5f3c51a;color:var(--accent);border-radius:50%%;font-size:1.5rem}
.empty-state h2{margin:16px 0 8px}.empty-state p{color:var(--muted);max-width:500px;margin:0 auto 20px}
.button-link{min-height:42px;padding:0 16px}.hidden{display:none!important}
footer{border-top:1px solid #ffffff12;color:var(--muted);font-size:.85rem;padding:24px 0 34px}
footer .shell{display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap}
@media(max-width:600px){main{padding:54px 0 64px}.library-bar{align-items:stretch;flex-direction:column}.search{width:100%%}.skill-card{padding:18px}.command-row{flex-direction:column}.copy-button{min-height:42px}.card-heading{align-items:flex-start}.slug{max-width:45%%;overflow-wrap:anywhere}}
@media(prefers-reduced-motion:no-preference){.skill-card{animation:appear .35s ease both}@keyframes appear{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}}
</style></head><body>
<header><div class="shell topbar"><a class="brand" href="./"><span class="brand-mark">✳</span>SKILLS / LIBRARY</a>
<a class="github-link" href="https://github.com/%s">View repository ↗</a></div></header>
<main class="shell"><section class="hero"><span class="eyebrow">PERSONAL AGENT SKILL LIBRARY</span>
<h1>One skill.<br>Every workflow.</h1><p>A growing collection of reusable skills for AI agents.
Browse what’s here, choose where to install, and take your workflow anywhere.</p>
<p style="margin-top:14px"><a class="repo-link" href="https://github.com/%s">%s</a></p></section>
<section aria-label="Skill library"><div class="library-bar"><span class="count" id="skill-count"></span>
<input class="search" id="skill-search" type="search" placeholder="Search skills…" aria-label="Search skills"></div>
<div id="skill-list">%s</div><p class="count hidden" id="no-results">No skills match your search.</p>
</section></main><footer><div class="shell"><span>Skills are loaded from this repository and published automatically.</span>
<span>Built for your agent toolbox ✳</span></div></footer>
<script>
const cards=[...document.querySelectorAll('.skill-card')];
const count=document.querySelector('#skill-count');
count.textContent=`${cards.length} ${cards.length===1?'skill':'skills'} in the library`;
document.querySelector('#skill-search').addEventListener('input',event=>{
 const query=event.target.value.trim().toLowerCase();let visible=0;
 cards.forEach(card=>{const show=card.dataset.search.includes(query);card.classList.toggle('hidden',!show);if(show)visible++});
 document.querySelector('#no-results').classList.toggle('hidden',visible!==0);
});
document.querySelectorAll('.skill-card').forEach(card=>{
 const agent=card.querySelector('.agent-select'),scope=card.querySelector('.scope-select');
 const command=card.querySelector('.install-command');
 const update=()=>{command.textContent=command.dataset[scope.value];
  if(agent.value!=='claude')command.textContent=command.textContent.replace('--agent claude',`--agent ${agent.value}`)};
 agent.addEventListener('change',update);scope.addEventListener('change',update);
 card.querySelector('.copy-button').addEventListener('click',async event=>{
  const status=card.querySelector('.copy-status'),button=event.currentTarget;
  try{await navigator.clipboard.writeText(command.textContent);status.textContent='Copied to clipboard.'}
  catch{status.textContent='Copy unavailable. Select and copy the command above.'}
  button.textContent=status.textContent==='Copied to clipboard.'?'Copied!':'Copy command';
  setTimeout(()=>{button.textContent='Copy command'},1600);
 });
});
</script></body></html>""" % (e(REPO), e(REPO), e(REPO), body)


def main():
    skills = load_skills()
    d = os.path.join(ROOT, "docs")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, ".nojekyll"), "w").close()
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
