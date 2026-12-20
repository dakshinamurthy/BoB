"""Assembles what one unattended run did, from the feature's records and git, for bob/resources/night-report.md.

Every fact here comes from a file or from git. The only words from an agent are its task report's open
TODOs, which the page quotes as "Agent says", so the report can't be talked into looking better.
"""
import datetime as dt
import fnmatch
import os
import re

from bob_night_git import commits_between, paths_at
from bob_handoff import PIPELINE
from bob_night_decide import decide_rows
from bob_run_cost import run_cost
from bob_night_records import (DONE, decisions, feature_name, feature_verify_run, pipeline, read_yaml,
                               recorded_tasks, review_record, to_time, verify_result, wave_records)
from bob_tasks import TEST_ID, footprint, planned_tests, read_task_report, read_tasks, requirements

TASK_ID = re.compile(r"\bT-\d+\b")
RISKY_PATH = re.compile(r"migrat|schema|auth|secur|permission|\.github/|(^|/)ci/|lock\.|\.lock$", re.I)
TEST_PATH = re.compile(r"(^|/)(tests?|spec|__tests__|e2e)/|[._-](test|spec)\.[a-z]+$", re.I)
RECORDS = ".sdlc/"  # the features' own records; the orchestrator writes them, so they're no task's code
LOW_WEIGHT = {"no task report", "records disagree", "own tests edited"}
# Kinds whose detail is a path list, for picking the files a reviewer should actually open.
FILE_FLAGS = {"outside footprint", "tests edited", "own tests edited"}
def build_night(feature_dir, repo, since=None, run_id=None):
    """The night's facts in two parts (night-report.md §1): what a director sees and acts on (mission,
    decide, watch), and the evidence an engineer checks (tasks, decisions, undeclared).
    """
    progress = read_yaml(os.path.join(feature_dir, "progress.yaml"), required=True)
    contract = read_yaml(os.path.join(feature_dir, "goal-contract.yaml"), required=False) or {}
    run = run_window(progress, feature_dir, since, run_id)
    commits = commits_between(repo, run["branch"], run["since"].isoformat(), run["until"] and run["until"].isoformat())
    tasks = read_tasks(os.path.join(feature_dir, "tasks.md"))
    agents, verify_runs = wave_records(progress)
    made = [d for d in decisions(progress) if d["at"] is None or d["at"] >= run["since"]]
    context = {"run": run, "tasks": tasks, "commits": commits, "agents": agents, "verify_runs": verify_runs,
               "recorded": recorded_tasks(progress), "feature_verify": feature_verify_run(progress),
               "before": paths_at(repo, commits[0]["parent"]) if commits else set()}
    entries = sorted([task_entry(task_id, context, made) for task_id in tasks_in_run(context)], key=lambda entry: -entry["risk"])
    decide = decide_rows(feature_dir, progress, agents, made)
    return {
        "run": run,
        "commits": commits,
        "tasks": entries,
        "undeclared": undeclared_work(commits, tasks, run["base"]),
        "decide": decide,
        # HOLD only when something holds the feature; a question an agent asked and carried on past doesn't.
        "status": "HOLD" if any(row["class"] == "Blocking" for row in decide) else "GO",
        "mission": mission(progress, context, entries),
        "watch": watch(entries, made),
        "decisions": sorted([d for d in made if d["verdict"] in ("inside", "edge")], key=lambda d: d["verdict"] != "edge"),
        "cost": cost(progress, contract, run, agents) | {"money": run_cost(repo, run["since"], run["until"]),
                                                         "money_budget": (contract.get("budgets") or {}).get("dollars_per_run")},
    }


def mission(progress, context, entries):
    """Where the feature stands, for the brief's first table: every value is read from a record."""
    # The feature's own verify run when there is one; else the last wave's, which covers what has merged.
    wave_runs = [run for run in context["verify_runs"].values() if run]
    verify_run = context["feature_verify"] or (wave_runs[-1] if wave_runs else None)
    return {
        "pipeline": pipeline(progress, PIPELINE),
        "landed": sum(1 for entry in entries if entry["commits"] and done(entry["status"])),
        "planned": len(context["tasks"]) or len(entries),
        "verify": verify_result(context["run"]["feature_dir"], verify_run),
        "review": review_record(progress),
    }


def watch(entries, made):
    """Each kind of signal once, with the tasks that raised it: the director's view of the engineering risk."""
    signals = {}
    for entry in entries:
        kinds = [kind for kind, _ in entry["flags"]]
        if not done(entry["status"]):
            kinds.append("unfinished")
        if any(d["verdict"] == "edge" and names_task(d, entry["id"]) for d in made):
            kinds.append("edge call")
        for kind in kinds:
            signals.setdefault(kind, []).append(entry["id"])
    rows = [{"signal": kind, "tasks": sorted(ids), "class": "Housekeeping" if kind in LOW_WEIGHT else "Check"}
            for kind, ids in signals.items()]
    return sorted(rows, key=lambda row: (row["class"] != "Check", -len(row["tasks"]), row["signal"]))


def run_window(progress, feature_dir, since, run_id):
    """When the run started and ended, which branch it worked on, and where its files go."""
    unattended = progress.get("unattended") or {}
    start = to_time(since or unattended.get("started_at"))
    if start is None:
        raise ValueError("no start time: pass --since or record progress.yaml.unattended.started_at")
    source = progress.get("source_control") or {}
    created = progress.get("source_control_created") or {}
    run = {
        "id": run_id or unattended.get("run_id") or start.strftime("%Y%m%d-%H%M"),
        "feature": feature_name(progress, feature_dir),
        "since": start,
        # Work done with the user after the run ended isn't the run's, so the window closes at ended_at.
        "until": None if since else to_time(unattended.get("ended_at")),
        "ended_because": None if since else unattended.get("ended_because"),
        "branch": source.get("branch") or created.get("branch") or "HEAD",
        "base": source.get("base_branch") or created.get("base") or "main",
        "feature_dir": feature_dir,
    }
    run["dir"] = os.path.join(feature_dir, "runs", run["id"])
    return run


def tasks_in_run(context):
    """Tasks that landed in the run, tasks whose agent hasn't finished, and tasks with a report from this run."""
    found = set()
    for commit in context["commits"]:
        found.update(TASK_ID.findall(commit["subject"]))
    for task_id, agent in context["agents"].items():
        if agent.get("result") != "merged":
            found.add(task_id)
    run_dir = context["run"]["dir"]
    if os.path.isdir(run_dir):
        found.update(name[:-3] for name in os.listdir(run_dir) if name.endswith(".md") and TASK_ID.fullmatch(name[:-3]))
    return sorted(found)


def task_entry(task_id, context, made):
    task = context["tasks"].get(task_id) or {"id": task_id, "title": "(not in tasks.md)", "fields": {}, "criteria": []}
    commits = [c for c in context["commits"] if task_id in TASK_ID.findall(c["subject"])]
    agent = context["agents"].get(task_id, {})
    recorded = context["recorded"].get(task_id) or {}
    verify_run = context["verify_runs"].get(task_id) or context["feature_verify"]
    entry = {
        "id": task_id,
        "title": task["title"],
        "status": recorded.get("status") or task["fields"].get("status") or agent.get("result") or "unknown",
        "tasks_md_status": task["fields"].get("status"),
        "requirements": requirements(task),
        "criteria": task["criteria"],
        "planned_tests": planned_tests(task),
        "commits": commits,
        "files": [f for f in merged_files(commits) if not f["path"].startswith(RECORDS)],
        "records": [f["path"] for f in merged_files(commits) if f["path"].startswith(RECORDS)],
        "tests_in_code": sorted({test for c in commits for path, text in c["added"]
                                 if TEST_PATH.search(path) for test in TEST_ID.findall(text)}),
        "report": read_task_report(os.path.join(context["run"]["dir"], f"{task_id}.md")),
        "verify": verify_result(context["run"]["feature_dir"], verify_run),
        "attempts": agent.get("attempts") if isinstance(agent.get("attempts"), int) else None,
    }
    entry["flags"] = task_flags(entry, footprint(task), context["before"])
    entry["files_to_check"] = files_to_check(entry)
    entry["risk"], entry["risk_reasons"] = risk(entry, made)
    entry["classification"] = classify_task(entry)
    return entry


def files_to_check(entry):
    """The paths a reviewer should actually open, pulled from the flags that name files."""
    paths = []
    for kind, detail in entry["flags"]:
        if kind in FILE_FLAGS:
            paths += [path.strip() for path in detail.split(",")]
    return sorted(set(paths))


def classify_task(entry):
    """Clean, Flagged, Flagged (high) or Unfinished: the task table's triage column (night-report.md §4)."""
    if not done(entry["status"]):
        return "Unfinished"
    if entry["risk"] == 0:
        return "Clean"
    return "Flagged (high)" if entry["risk"] >= 8 else "Flagged"


def merged_files(commits):
    files = {}
    for commit in commits:
        for change in commit["files"]:
            seen = files.setdefault(change["path"], {"path": change["path"], "added": 0, "deleted": 0})
            seen["added"] += change["added"]
            seen["deleted"] += change["deleted"]
    return sorted(files.values(), key=lambda change: change["path"])


def task_flags(entry, footprint_paths, before):
    """What the records can't back up, as (kind, detail) pairs. Kinds are listed in night-report.md §2."""
    flags = claim_flags(entry)
    verify = entry["verify"]
    if entry["commits"] and verify is None:
        flags.append(("not verified", "no verify run is recorded for this task"))
    elif verify and entry["commits"] and verify["verified"] is not True:
        flags.append(("not verified", f"{verify['run']} is not green"))
    outside = [f["path"] for f in entry["files"] if footprint_paths and not in_footprint(f["path"], footprint_paths)]
    if outside:
        flags.append(("outside footprint", ", ".join(outside)))
    edited = [f["path"] for f in entry["files"] if TEST_PATH.search(f["path"]) and f["deleted"] > 0]
    if [path for path in edited if path in before]:
        flags.append(("tests edited", ", ".join(path for path in edited if path in before)))
    if [path for path in edited if path not in before]:
        flags.append(("own tests edited", ", ".join(path for path in edited if path not in before)))
    if entry["tasks_md_status"] and done(entry["status"]) != done(entry["tasks_md_status"]):
        flags.append(("records disagree", f"tasks.md says {entry['tasks_md_status']}, progress.yaml says {entry['status']}"))
    return flags


def done(status):
    return str(status).lower() in DONE


def claim_flags(entry):
    ticked = sum(1 for criterion in entry["criteria"] if criterion["done"])
    report = entry["report"]
    flags = []
    if report is None and ticked:
        flags.append(("unverified claim", f"{ticked} ticked criteria and no task report"))
    elif report is None and entry["commits"]:
        flags.append(("no task report", "the criteria are checked against the code only"))
    elif report and report["evidenced"] < ticked:
        flags.append(("unverified claim", f"{ticked - report['evidenced']} of {ticked} ticked criteria cite no evidence"))
    found = set(entry["tests_in_code"]) | set((report or {}).get("tests", []))
    missing = [test for test in entry["planned_tests"] if test not in found]
    if missing and (entry["commits"] or report):
        flags.append(("untested", "planned, but in neither the test code nor the report: " + ", ".join(missing)))
    return flags


def in_footprint(path, footprint_paths):
    for allowed in footprint_paths:
        allowed = allowed.split()[0]  # footprints are often written "`path` (new)"
        if path == allowed or (allowed.endswith("/") and path.startswith(allowed)) or fnmatch.fnmatch(path, allowed):
            return True
        # A bare file name in a footprint list shares the directory of the path written before it.
        if "/" not in allowed and os.path.basename(path) == allowed:
            return True
    return False


def risk(entry, made):
    """A rough score for reading order, with the reasons behind it; higher means read it first."""
    reasons = []
    lines = sum(f["added"] + f["deleted"] for f in entry["files"])
    if lines >= 80:
        reasons.append((2 if lines >= 200 else 1, f"{lines} lines changed"))
    risky = [f["path"] for f in entry["files"] if RISKY_PATH.search(f["path"])]
    if risky:
        reasons.append((3, "touches " + ", ".join(risky[:3])))
    reasons += [(1 if kind in LOW_WEIGHT else 2, f"{kind}: {detail}") for kind, detail in entry["flags"]]
    if (entry["attempts"] or 0) > 1:
        reasons.append((1, f"took {entry['attempts']} attempts"))
    reasons += [(2, "edge call by the arbiter") for d in made if d["verdict"] == "edge" and names_task(d, entry["id"])]
    return sum(weight for weight, _ in reasons), [text for _, text in reasons]


def names_task(decision, task_id):
    # A log entry filed under a task is about that task, whatever other ids its text mentions.
    if decision["task"]:
        return decision["task"] == task_id
    return task_id in TASK_ID.findall(decision["proposal"])


def undeclared_work(commits, tasks, base):
    """Commits in the run that name no task in tasks.md. Syncing the base branch in is expected, not undeclared."""
    found = []
    for commit in commits:
        named = TASK_ID.findall(commit["subject"])
        if commit["merge"] and re.search(rf"['/ ]{re.escape(base)}['\s]", commit["subject"] + " "):
            continue
        if not named:
            found.append({"commit": commit, "why": "names no task"})
        elif any(task_id not in tasks for task_id in named):
            unknown = ", ".join(task_id for task_id in named if task_id not in tasks)
            found.append({"commit": commit, "why": f"names {unknown}, which tasks.md doesn't have"})
    return found


def cost(progress, contract, run, agents):
    budgets = contract.get("budgets") or {}
    tokens, models = 0, set()
    for phase in (progress.get("phases") or {}).values():
        spent = (phase or {}).get("tokens") if isinstance(phase, dict) else None
        if isinstance(spent, dict):
            tokens += (spent.get("input") or 0) + (spent.get("output") or 0)
            models.update([spent["model"]] if spent.get("model") else [])
    models.update(d["model"] for d in decisions(progress) if d["model"])
    end = run["until"] or dt.datetime.now(dt.timezone.utc)
    return {
        "tokens": tokens, "tokens_budget": budgets.get("tokens_per_feature"),
        "hours": round((end - run["since"]).total_seconds() / 3600, 1), "hours_budget": budgets.get("wall_clock_hours"),
        "attempts": {task_id: agent.get("attempts") for task_id, agent in agents.items() if isinstance(agent.get("attempts"), int)},
        "attempts_budget": budgets.get("attempts_per_loop") or budgets.get("attempts_per_task"),
        "models": sorted(str(model) for model in models),
    }
