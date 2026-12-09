"""Reads each feature's .sdlc/<feature>/progress.yaml and retro.md into the numbers the dashboard shows.

Field meanings are in bob/resources/metrics.md. A value the record doesn't hold is None, never a guess.
"""
import datetime as dt
import glob
import json
import os
import re

import yaml

PHASES = ["prototype", "spec", "design", "security", "plan", "build", "verify", "review"]
DONE = {"completed", "done"}


def read_features(project):
    """One entry per .sdlc/<feature>/, or the reason its record can't be read."""
    features = []
    for path in sorted(glob.glob(os.path.join(project, ".sdlc", "*", "progress.yaml"))):
        folder = os.path.dirname(path)
        entry = {"name": os.path.basename(folder), "retro": read_retro(folder)}
        try:
            with open(path) as f:
                progress = yaml.safe_load(f) or {}
        except yaml.YAMLError as error:
            # A broken record is itself something a manager should see, so it is shown, not skipped.
            mark = getattr(error, "problem_mark", None)
            entry["error"] = f"progress.yaml is not valid YAML (line {mark.line + 1 if mark else '?'})"
            features.append(entry)
            continue
        entry.update(summarise(progress))
        entry["flags"] = guard_flags(folder)
        features.append(entry)
    return features



def waived(definition_of_done):
    # Hand-written records sometimes hold a sentence here instead of the mapping; that is not a waiver.
    return isinstance(definition_of_done, dict) and definition_of_done.get("waived") is True

GUARD_TYPES = {"test_weakened", "dependency_added", "schema_changed", "ci_changed", "outside_footprint"}


def guard_flags(folder):
    """How many bypass and drift flags scripts/bob-guard.py recorded for the feature (guard.md)."""
    path = os.path.join(folder, "events.jsonl")
    if not os.path.exists(path):
        return 0
    count = 0
    with open(path) as f:
        for line in f:
            try:
                count += json.loads(line).get("type") in GUARD_TYPES
            except (json.JSONDecodeError, AttributeError):
                continue  # bob-events.py reports a broken log; the dashboard only counts what it can read
    return count


def summarise(progress):
    feature = progress.get("feature") if isinstance(progress.get("feature"), dict) else {}
    phases = progress.get("phases") or {}
    log = [e for e in progress.get("autonomy_log") or [] if isinstance(e, dict)]
    tasks = ((phases.get("build") or {}).get("tasks")) or {}
    return {
        "statuses": {name: (phases.get(name) or {}).get("status", "—") for name in PHASES if name in phases},
        "durations": {name: duration(phases.get(name) or {}) for name in PHASES if name in phases},
        "tasks": (sum(1 for t in tasks.values() if isinstance(t, dict) and t.get("status") in DONE), len(tasks)),
        "mode": (progress.get("autonomy") or {}).get("mode", "—"),
        "lane": feature.get("lane") or progress.get("lane") or "full",
        "outcome": outcome(feature, phases),
        "lead_days": lead_days(feature, phases),
        "sessions": [str(s)[:8] for s in feature.get("sessions") or []],
        "gates": gate_numbers(log),
        "rework": rework(phases, progress),
        "waivers": sum(1 for p in phases.values() if isinstance(p, dict) and waived(p.get("definition_of_done"))),
        "escaped": len(progress.get("escaped_defects") or []),
        # An escaped defect with no harness update can come back as the same kind of bug (retro.md).
        "unhardened": sum(1 for d in progress.get("escaped_defects") or [] if not (isinstance(d, dict) and d.get("harness_update"))),
        "waves": parallel_waves(phases.get("build") or {}),
    }


def parallel_waves(build):
    """A parallel build's waves (bob/resources/parallel-build.md §9); None for a serial build."""
    parallel = build.get("parallel") if isinstance(build, dict) else None
    if not isinstance(parallel, dict) or not parallel.get("waves"):
        return None
    waves = []
    for wave in parallel["waves"]:
        if not isinstance(wave, dict):
            continue
        agents = wave.get("agents") if isinstance(wave.get("agents"), dict) else {}
        waves.append({
            "id": wave.get("id", len(waves) + 1),
            "status": wave.get("status", "pending"),
            "tasks": [wave_task(task, agents.get(task), wave.get("status")) for task in wave.get("tasks") or []],
            "clashes": len(wave.get("footprint_clashes") or []),
        })
    return waves


def wave_task(task, agent, wave_status):
    """One task in a wave: its agent's result, attempts, PR and the reason it stopped, when recorded."""
    agent = agent if isinstance(agent, dict) else {}
    # A wave of one (a tracer or contract task) may record no agent; its result is then the wave's.
    fallback = "merged" if wave_status == "merged" else "pending"
    return {
        "id": str(task),
        "result": agent.get("result", fallback),
        "attempts": agent.get("attempts"),
        "pr": agent.get("pr"),
        "reason": agent.get("reason"),
    }


def when(value):
    """A YAML date or date-time as an aware datetime; None when absent or unreadable."""
    if isinstance(value, dt.datetime):
        return value if value.tzinfo else value.replace(tzinfo=dt.timezone.utc)
    if isinstance(value, dt.date):
        return dt.datetime(value.year, value.month, value.day, tzinfo=dt.timezone.utc)
    if isinstance(value, str):
        try:
            return when(dt.datetime.fromisoformat(value.replace("Z", "+00:00")))
        except ValueError:
            return None
    return None


def days_between(start, end):
    start, end = when(start), when(end)
    if not start or not end:
        return None
    return max((end - start).total_seconds() / 86400, 0)


def duration(phase):
    return days_between(phase.get("started_at"), phase.get("completed_at"))


def outcome(feature, phases):
    if feature.get("outcome"):
        return feature["outcome"]
    # Older records have no outcome field: a completed review or verify is the nearest sign of shipping.
    finished = any((phases.get(p) or {}).get("status") in DONE for p in ("review", "verify"))
    return "shipped" if finished else "in_progress"


def lead_days(feature, phases):
    end = feature.get("merged_at") or feature.get("ended_at")
    if not end:
        ends = [when((p or {}).get("completed_at")) for p in phases.values() if isinstance(p, dict)]
        ends = [e for e in ends if e]
        end = max(ends) if ends and outcome(feature, phases) != "in_progress" else None
    return days_between(feature.get("started_at"), end)


def gate_numbers(log):
    """Who decided, how long people kept the work waiting, and how often the user reversed the agent."""
    by_agent = [e for e in log if e.get("by") == "agent"]
    waits = [days_between(e.get("asked_at"), e.get("at") or e.get("answered")) for e in log if e.get("by") == "user"]
    waits = [w for w in waits if w is not None]
    return {
        "agent": len(by_agent),
        "user": sum(1 for e in log if e.get("by") == "user"),
        "overridden": sum(1 for e in by_agent if e.get("overridden") is True),
        "wait_days": sum(waits) if waits else None,
    }


def rework(phases, progress):
    versions = len(((phases.get("prototype") or {}).get("versions")) or [])
    return max(versions - 1, 0) + len(progress.get("back_propagation_log") or [])


def read_retro(folder):
    """The first three findings, and the 'Change for next time' actions not yet marked landed."""
    path = os.path.join(folder, "retro.md")
    if not os.path.exists(path):
        return None
    findings, open_actions, section = [], 0, ""
    with open(path) as f:
        for line in f:
            if line.startswith("#"):
                section = line.lower()
            elif line.startswith("- "):
                findings.append(line[2:].strip())
                if "change for next time" in section and not re.search(r"\(landed:", line):
                    open_actions += 1
    return {"findings": findings[:3], "open_actions": open_actions}
