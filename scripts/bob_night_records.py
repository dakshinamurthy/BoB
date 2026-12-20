"""Reads the parts of a feature's records a night report needs, in the shapes real records come in.

Records are written by agents over time, so the same fact can sit in more than one place: a task's status
in tasks.md and in progress.yaml, an arbiter verdict at the top of a log entry or under `arbiter:`. Each
reader here accepts every shape seen in practice and returns one, so the report's rules stay simple.
"""
import datetime as dt
import os
import re

import yaml

DONE = {"done", "completed", "merged"}


def read_yaml(path, required):
    if not os.path.exists(path):
        if required:
            raise OSError(f"{path} not found")
        return None
    with open(path) as f:
        return yaml.safe_load(f) or {}


def to_time(value):
    """A timezone-aware datetime from a YAML timestamp or an ISO string; None when there is none.

    A time with no zone is the machine's local time: that is how agents write "2026-12-19T00:50".
    """
    if value is None or value == "":
        return None
    if isinstance(value, str):
        value = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if isinstance(value, dt.date) and not isinstance(value, dt.datetime):
        value = dt.datetime(value.year, value.month, value.day)
    return value if value.tzinfo else value.astimezone()


def feature_name(progress, feature_dir):
    # Older records hold a mapping here (slug, issue, request) instead of the slug itself.
    feature = progress.get("feature")
    if isinstance(feature, dict):
        feature = feature.get("slug")
    return feature or os.path.basename(os.path.abspath(feature_dir))


def build_record(progress):
    return (progress.get("phases") or {}).get("build") or {}


def wave_records(progress):
    """Each task agent's record, and the verify run of the wave each task was in (parallel-build.md §9)."""
    agents, verify_runs = {}, {}
    for wave in (build_record(progress).get("parallel") or {}).get("waves") or []:
        for task_id in wave.get("tasks") or []:
            verify_runs[task_id] = wave.get("verify_run")
        for task_id, agent in (wave.get("agents") or {}).items():
            agents[task_id] = dict(agent or {}, wave=wave.get("id"), wave_status=wave.get("status"))
    return agents, verify_runs


def recorded_tasks(progress):
    """progress.yaml's own per-task record under phases.build.tasks, when the run kept one."""
    tasks = build_record(progress).get("tasks")
    return tasks if isinstance(tasks, dict) else {}


def feature_verify_run(progress):
    """The latest verify run of the whole feature, as a folder under the feature dir."""
    verify = progress.get("verify") or {}
    phase = (progress.get("phases") or {}).get("verify") or {}
    run = verify.get("latest_run") or verify.get("run") or phase.get("run")
    if not run:
        return None
    run = str(run)
    return os.path.dirname(run) if run.endswith(".md") else (run if run.startswith("verify/") else f"verify/{run}")


def verify_result(feature_dir, verify_run):
    """{"run", "verified"} from verify/<run>/report.md; verified is None when the report can't say."""
    if not verify_run:
        return None
    path = os.path.join(feature_dir, verify_run.rstrip("/"), "report.md")
    if not os.path.exists(path):
        return {"run": verify_run, "verified": None}
    with open(path) as f:
        text = f.read()
    # The template's line first; then the plain "**Passed" or "**Failed" a hand-written report opens with.
    match = re.search(r"\*\*Verified:\*\*\s*(yes|no)", text, re.I) or re.search(r"\*\*(Passed|Failed)\b", text)
    if not match:
        return {"run": verify_run, "verified": None}
    return {"run": verify_run, "verified": match.group(1).lower() in ("yes", "passed")}


def decisions(progress):
    """Every autonomy_log entry in one shape: verdict, task, proposal, reasons, goal, model, at, questions."""
    return [one_decision(entry) for entry in progress.get("autonomy_log") or [] if isinstance(entry, dict)]


def one_decision(entry):
    arbiter = entry.get("arbiter") if isinstance(entry.get("arbiter"), dict) else {}
    overridden = entry.get("orchestrator_decision") or {}
    task = entry.get("task")
    proposal = entry.get("proposal") or overridden.get("what") or entry.get("action") or ""
    reasons = list(entry.get("reasons") or [])
    for extra in (arbiter.get("note"), overridden.get("arbiter_ruling"), entry.get("decisions_inside")):
        if extra:
            reasons.append(str(extra))
    return {
        "verdict": entry.get("verdict") or arbiter.get("verdict"),
        "task": task,
        "proposal": f"{task}: {proposal}" if task and task not in proposal else proposal,
        "reasons": reasons,
        "goal": entry.get("goal"),
        "model": entry.get("model") or arbiter.get("model"),
        "at": to_time(entry.get("at")),
        "answered": entry.get("answered"),
        # "review debt TD-N" marks a tech-debt item the review routed through the arbiter (bob-review Step 5).
        "source": str(entry.get("source") or ""),
        "questions": [q for q in entry.get("held_for_user") or [] if isinstance(q, dict) and not q.get("answered")],
    }


def phases_waiting(progress):
    """Phases whose record says they wait for the user, each as one decide row (night-report.md §2)."""
    waiting = []
    for name, phase in (progress.get("phases") or {}).items():
        if isinstance(phase, dict) and phase.get("status") in ("awaiting_user", "waiting", "blocked"):
            waiting.append({
                "class": "Blocking",
                "what": f"{name} is waiting on you",
                "action": "Fix its open items, or accept them",
                "detail": "; ".join(str(item) for item in phase.get("open") or []) or phase.get("verdict"),
                "nothing": f"the feature can't move past {name}",
                "source": f"progress.yaml phases.{name}",
            })
    return waiting


def pipeline(progress, order):
    """(phase, status) for each phase the record holds, in pipeline order."""
    phases = progress.get("phases") or {}
    return [(name, phases[name].get("status") or "pending") for name in order if isinstance(phases.get(name), dict)]


def review_record(progress):
    """The review's verdict and finding counts as recorded, or None when there is no verdict yet."""
    review = (progress.get("phases") or {}).get("review")
    if not isinstance(review, dict) or not review.get("verdict"):
        return None
    findings = review.get("findings") if isinstance(review.get("findings"), dict) else {}
    return {"verdict": review["verdict"], "findings": findings}
