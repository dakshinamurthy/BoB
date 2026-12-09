#!/usr/bin/env python3
"""Structural checks for BoB's skills. Run from the repo root: python3 scripts/check-skills.py"""
import glob, json, os, re, sys

problems = []
def fail(msg): problems.append(msg)

SKILLS = sorted(d for d in glob.glob("bob") + glob.glob("bob-*") if os.path.isdir(d))
MDS = sorted(set(glob.glob("bob/**/*.md", recursive=True) + glob.glob("bob-*/**/*.md", recursive=True) + glob.glob("templates/*.md") + ["README.md", "SAMPLE_USAGE.md"]))
BANNED = ["bmad", "switchmode", "callmcptool", "askquestion", "jira", "zephyr", "ui-mock", "plan-grill"]
ROUTERS = {"bob", "bob", "bob-grill"}
ORCHESTRATOR_STEPS = {"issue-sync"}  # phases the orchestrator runs itself, with no manifest

def strip_fences(text):
    out, fence = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            fence = not fence
            out.append("")
            continue
        out.append("" if fence else line)
    return "\n".join(out)

# 1. Every skill: SKILL.md with a name matching its folder, and a manifest that parses
caps = {}
for d in SKILLS:
    skill = os.path.join(d, "SKILL.md")
    if not os.path.exists(skill):
        fail(f"{d}: missing SKILL.md"); continue
    m = re.search(r"^name: (.*)$", open(skill).read(), re.M)
    if not m or m.group(1).strip() != d:
        fail(f"{skill}: name must be '{d}'")
    if not os.path.exists(os.path.join(d, "agents", "openai.yaml")):
        fail(f"{d}: missing agents/openai.yaml (Codex metadata)")
    man = os.path.join(d, "manifest.json")
    if not os.path.exists(man):
        fail(f"{d}: missing manifest.json"); continue
    try:
        data = json.load(open(man))
    except json.JSONDecodeError as e:
        fail(f"{man}: invalid JSON ({e})"); continue
    for c in data.get("capabilities", []):
        caps.setdefault(c["name"], []).append((man, c))

# 2. Manifest graph: references resolve, skill-name points at a folder, duplicated capabilities agree
for name, entries in caps.items():
    for man, c in entries:
        for key in ("after", "before", "follows"):
            for ref in c.get(key, []):
                if ref not in caps and ref not in ORCHESTRATOR_STEPS:
                    fail(f"{man}: {name}.{key} references unknown capability '{ref}'")
        sk = c.get("skill-name")
        if sk and not os.path.isdir(sk):
            fail(f"{man}: {name}.skill-name '{sk}' is not a skill folder")
    base = {k: v for k, v in entries[0][1].items() if k != "skill-name"}
    for man, c in entries[1:]:
        if {k: v for k, v in c.items() if k != "skill-name"} != base:
            fail(f"{man}: capability '{name}' differs from {entries[0][0]}")

# 3. Links and paths resolve; code fences balance; no banned terms
for f in MDS:
    text = open(f).read()
    if text.count("\n```") % 2:
        fail(f"{f}: unbalanced code fence")
    for target in re.findall(r"\]\(([^)#:\s]+\.(?:md|json))\)", text):
        path = os.path.normpath(os.path.join(os.path.dirname(f), target))
        if not os.path.exists(path) and "/templates/" not in f:
            fail(f"{f}: broken link {target}")
    for target in re.findall(r"`((?:bob(?:-[a-z]+)*|templates)/[A-Za-z0-9/._-]+\.(?:md|json))`", text):
        if target.startswith("templates/"):
            ok = os.path.exists(target) or any(os.path.exists(os.path.join(d, target)) for d in SKILLS)
        else:
            ok = os.path.exists(target)
        if not ok:
            fail(f"{f}: missing path {target}")
    low = text.lower()
    for word in BANNED:
        if re.search(r"(?<![a-z])" + re.escape(word) + r"(?![a-z])", low):
            fail(f"{f}: banned term '{word}'")
        # Phases are named (spec, design, build…), never numbered
        for m in re.finditer(r"\bPhases? [0-9]+[ab]?\b|\b(?:2b|6a|8a|9a)\b", text):
            fail(f"{f}: numbered phase '{m.group(0)}'; use the phase key")

# 4. Every reference/resource/template file in a skill is pointed at from that skill
for f in glob.glob("bob*/references/*.md") + glob.glob("bob*/resources/*.md") + glob.glob("bob*/templates/*"):
    skill = f.split("/")[0]
    rel = "/".join(f.split("/")[1:])
    others = "".join(open(x).read() for x in glob.glob(skill + "/**/*", recursive=True) if x != f and x.endswith(".md"))
    if rel not in others:
        fail(f"{f}: not referenced from {skill}")

# 5. Every step in a phase skill ends with a completion criterion
for d in SKILLS:
    if d in ROUTERS: continue
    text = strip_fences(open(os.path.join(d, "SKILL.md")).read())
    parts = re.split(r"^### (Step [^\n]*)$", text, flags=re.M)
    for title, body in zip(parts[1::2], parts[2::2]):
        body = re.split(r"^## ", body, flags=re.M)[0]
        if "Done when" not in body:
            fail(f"{d}/SKILL.md: '{title}' has no 'Done when'")

if problems:
    print("\n".join(problems))
    print(f"\n{len(problems)} problem(s)")
    sys.exit(1)
print(f"OK: {len(SKILLS)} skills, {len(MDS)} markdown files checked")
