"""Where a project stands, read across every worktree and unmerged branch. See bob-status/SKILL.md.

Nothing here is kept or written by an agent: each run derives the page from what the orchestrators
already record (each feature's progress.yaml and its `handoff` block), from git, and from GitHub
when gh is signed in. Several orchestrators can run at once because each writes only its own
feature folder on its own branch; this reads them all, so no shared status file can conflict.
"""
import datetime as dt
import glob
import json
import os
import subprocess
import sys

import yaml

from bob_records import DONE, PHASES, summarise

WAITING_WORDS = ("wait", "blocked", "asked", "needs_user")
SETTLED = DONE | {"skipped", "superseded", "approved", "merged", "kept", "signed_off"}
STALE_DAYS = 7
MAX_STEPS = 10


def git(cwd, *args):
    """git's output, or None when the command fails (a ref that doesn't exist, say)."""
    result = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def collect(project, base="main", github=True, fetch=True, now=None):
    """Everything the page shows, as plain data."""
    if git(project, "rev-parse", "--git-dir") is None:
        raise SystemExit(f"{project} is not a git repository")
    # After a hiatus the remote has moved on: without a fetch, merged work looks unmerged.
    if fetch and git(project, "fetch", "--quiet", "--prune", "origin") is None:
        print("warning: git fetch failed; the page compares with the last fetched state", file=sys.stderr)
    now = now or dt.datetime.now(dt.timezone.utc)
    base_ref = f"origin/{base}" if git(project, "rev-parse", "--verify", "-q", f"origin/{base}") else base
    merged = set((git(project, "branch", "-a", "--merged", base_ref, "--format=%(refname:short)") or "").split())
    places = [place_info(project, p, base_ref, merged) for p in worktrees(project)]
    taken = {p["branch"] for p in places if p.get("branch")}
    places += [place_info(project, {"kind": "branch", "branch": b}, base_ref, merged) for b in loose_branches(project, base_ref, taken | merged)]
    prs, issues, github_note = read_github(project) if github else ([], [], "GitHub not read (--no-github).")
    features = compare_features(read_records(project, base_ref), places)
    data = {"project": project, "base": base_ref, "at": now, "places": places, "features": features, "prs": prs, "issues": issues, "github_note": github_note}
    data["steps"] = next_steps(data, now)
    return data


def worktrees(project):
    """Every checkout of the repository: its path, branch (None when detached) and HEAD."""
    places, current = [], None
    for line in (git(project, "worktree", "list", "--porcelain") or "").splitlines():
        key, _, value = line.partition(" ")
        if key == "worktree":
            current = {"kind": "worktree", "path": value, "branch": None}
            places.append(current)
        elif key == "branch" and current:
            current["branch"] = value.removeprefix("refs/heads/")
    return places


def loose_branches(project, base_ref, skip):
    """Branches not checked out anywhere and not merged into the base: work someone left."""
    names = (git(project, "for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes/origin") or "").split()
    local = {n for n in names if not n.startswith("origin/")}
    loose = []
    for name in names:
        short = name.removeprefix("origin/")
        # A remote branch with a local copy is the same work; the local one is listed.
        if name in ("origin", "origin/HEAD") or short == base_ref.removeprefix("origin/") or short in skip or name in skip or (name != short and short in local):
            continue
        loose.append(name)
    return loose


def place_info(project, place, base_ref, merged):
    ref = place.get("branch") or "HEAD"
    cwd = place.get("path", project)
    last = (git(cwd, "log", "-1", "--format=%cI%x09%s", ref) or "\t").strip().split("\t", 1)
    counts = (git(project, "rev-list", "--left-right", "--count", f"{base_ref}...{ref}") or "0 0").split() if place.get("branch") else ["0", "0"]
    dirty = (git(cwd, "status", "--porcelain") or "").splitlines() if place["kind"] == "worktree" else []
    return {**place, "last_at": last[0] or None, "last_subject": last[1] if len(last) > 1 else "",
            "behind": int(counts[0]), "ahead": int(counts[1]), "dirty": len(dirty),
            "merged": place.get("branch") in merged, "records": read_records(cwd, None if place["kind"] == "worktree" else ref),
            "changed": changed_features(project, cwd, base_ref, place)}


def changed_features(project, cwd, base_ref, place):
    """Features whose record this place changed since it left the base, committed or not.

    A branch that is only behind holds older records; those are not news, so only its own
    changes (three-dot diff from the merge base) and a worktree's uncommitted edits count."""
    paths = (git(project, "diff", "--name-only", f"{base_ref}...{place['branch']}", "--", ".sdlc") or "").split() if place.get("branch") else []
    if place["kind"] == "worktree":
        paths += [line[3:] for line in (git(cwd, "status", "--porcelain", "--", ".sdlc") or "").splitlines()]
    return {path.split("/")[1] for path in paths if path.count("/") >= 2}


def read_records(cwd, ref):
    """{feature slug: progress.yaml text}, from the files on disk (ref None) or from a git ref."""
    if ref is None:
        paths = glob.glob(os.path.join(cwd, ".sdlc", "*", "progress.yaml"))
        return {os.path.basename(os.path.dirname(p)): read_text(p) for p in paths}
    names = (git(cwd, "ls-tree", "-r", "--name-only", ref, "--", ".sdlc") or "").split()
    return {n.split("/")[1]: git(cwd, "show", f"{ref}:{n}") or "" for n in names if n.count("/") == 2 and n.endswith("/progress.yaml")}


def read_text(path):
    with open(path) as f:
        return f.read()


def compare_features(base_records, places):
    """One entry per feature: its state on the base, and every place whose record moved past it."""
    slugs = set(base_records).union(*(p["records"] for p in places))
    features = []
    for slug in sorted(slugs):
        base_text = base_records.get(slug)
        ahead = [(p, p["records"][slug]) for p in places if slug in p["changed"] and slug in p["records"]]
        latest = ahead[0][1] if ahead else base_text
        features.append({"slug": slug, "on_base": base_text is not None, "ahead_on": [label(p) for p, _ in ahead], **feature_state(latest)})
    return features


def feature_state(text):
    try:
        progress = yaml.safe_load(text or "") or {}
    except yaml.YAMLError:
        return {"error": "progress.yaml is not valid YAML", "outcome": "unknown", "next_phase": None, "waiting": [], "handoff": None}
    phases = progress.get("phases") or {}
    summary = summarise(progress)
    # bob/resources/retro.md writes the outcome at merge as top-level feature_outcome.
    recorded = progress.get("feature_outcome") if isinstance(progress.get("feature_outcome"), dict) else {}
    return {"outcome": recorded.get("outcome") or summary["outcome"], "next_phase": next_phase(phases), "waiting": waiting(phases, progress), "handoff": progress.get("handoff")}


def next_phase(phases):
    """The first unsettled phase: the pipeline's order first, then any other (a spike's thin_build)."""
    # Other keys count only when they carry a status: records also hold notes as phase-shaped keys.
    extra = [n for n in phases if n not in PHASES and isinstance(phases[n], dict) and "status" in phases[n]]
    order = [n for n in PHASES if n in phases] + extra
    for name in order:
        status = str(phases[name].get("status", "")) if isinstance(phases[name], dict) else ""
        if status not in SETTLED:
            return f"{name} ({status or 'not started'})"
    return None


def waiting(phases, progress):
    """What the record says is waiting on a person: a waiting phase or an unanswered ask."""
    found = [f"{name}: {p.get('status')}" for name, p in phases.items()
             if isinstance(p, dict) and any(w in str(p.get("status", "")) for w in WAITING_WORDS)]
    for entry in progress.get("autonomy_log") or []:
        if isinstance(entry, dict) and entry.get("decision") in ("ask", "outside") and not entry.get("answered"):
            found.append(f"gate {entry.get('gate', '?')}: {entry.get('decision')}")
    return found


def read_github(project):
    """Open PRs and issues, or a note saying why GitHub could not be read."""
    try:
        prs = gh_json(project, "pr", "list", "--json", "number,title,headRefName,isDraft,mergeable")
        issues = gh_json(project, "issue", "list", "--limit", "15", "--json", "number,title,labels")
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError) as error:
        return [], [], f"GitHub not read: {error}"
    return prs, issues, None


def gh_json(project, *args):
    result = subprocess.run(["gh", *args], cwd=project, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def label(place):
    return place.get("branch") or os.path.basename(place.get("path", "")) or "detached"


def days_ago(text, now):
    if not text:
        return None
    return (now - dt.datetime.fromisoformat(text)).days


def next_steps(data, now):
    """Ranked: what only you can unblock, then what is ready to land, then tidying, then new work."""
    steps = []
    for f in data["features"]:
        steps += [f"Answer **{f['slug']}** ({where(f)}): {w}" for w in f["waiting"]]
    for pr in data["prs"]:
        if pr.get("isDraft"):
            continue
        verb = "Update from the base, then merge" if pr.get("mergeable") == "CONFLICTING" else "Review and merge"
        steps.append(f"{verb} PR #{pr['number']}: {pr['title']}")
    pr_heads = {pr.get("headRefName") for pr in data["prs"]}
    steps += tidy_steps(data["places"], pr_heads, data["base"].removeprefix("origin/"), now)
    for f in data["features"]:
        if f["outcome"] == "in_progress" and f["next_phase"] and not f["waiting"]:
            note = (f.get("handoff") or {}).get("next") if isinstance(f.get("handoff"), dict) else None
            steps.append(f"Resume **{f['slug']}** at {f['next_phase']} ({where(f)})" + (f": {note}" if note else ""))
    bugs = [i for i in data["issues"] if any(l.get("name") == "bug" for l in i.get("labels") or [])]
    steps += [f"Fix issue #{i['number']}: {i['title']}" for i in bugs[:3]]
    return steps[:MAX_STEPS]


def tidy_steps(places, pr_heads, base, now):
    steps = []
    for p in places:
        if p["kind"] == "worktree" and p["dirty"]:
            steps.append(f"Commit or discard {p['dirty']} uncommitted change(s) in {p['path']} ({label(p)})")
        if p["kind"] == "worktree" and p["merged"] and p.get("branch") not in (None, base) and not p["dirty"]:
            steps.append(f"Remove worktree {p['path']}: everything on {p['branch']} is already on {base}")
        age = days_ago(p["last_at"], now)
        if p["kind"] == "branch" and p["branch"].removeprefix("origin/") not in pr_heads and age is not None and age >= STALE_DAYS:
            steps.append(f"Decide on branch {p['branch']} (no PR, last commit {age} days ago): open a PR or delete it")
    return steps


def where(feature):
    return "on " + ", ".join(feature["ahead_on"]) if feature["ahead_on"] else "on the base"
