"""One feature's scorecard: how well it was governed, built and decided on, from its own records.

Reads only what one machine has: .sdlc/<feature>/progress.yaml and events.jsonl. The fields are in
bob/resources/metrics.md and the meaning of each number in bob/resources/dashboard.md. A number the
record can't support is None and shows as "—", never a guess.
"""
import datetime as dt
import json
import os
from collections import Counter

import yaml

from bob_records import DONE, GUARD_TYPES, days_between, duration, waived, when

UPSTREAM = ("prototype", "spec", "design", "security", "plan", "eval-plan")
DOWNSTREAM = ("build", "verify", "review")
WAITING = ("wait", "blocked", "asked", "needs_user")


def scorecard(progress, folder, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    phases = {k: v for k, v in (progress.get("phases") or {}).items() if isinstance(v, dict)}
    log = [e for e in progress.get("autonomy_log") or [] if isinstance(e, dict)]
    events = read_events(folder)
    return {
        "upstream": upstream(phases, progress),
        "execution": execution(phases, progress, events),
        "decisions": decisions(log, phases, now),
        "after": after_ship(progress),
    }


def read_events(folder):
    path = os.path.join(folder, "events.jsonl")
    if not os.path.exists(path):
        return []
    events = []
    with open(path) as f:
        for line in f:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue  # bob-events.py reports a broken log; the scorecard counts what it can read
            if isinstance(event, dict):
                events.append(event)
    return events


def upstream(phases, progress):
    """Governance before any code: where the time went, and which gates were weakened."""
    before = phase_days(phases, UPSTREAM)
    after = phase_days(phases, DOWNSTREAM)
    share = before / (before + after) if before is not None and after is not None and before + after > 0 else None
    statuses = Counter(p.get("status") for p in phases.values())
    return {
        "days_before_build": before,
        "days_build_onward": after,
        "upstream_share": share,
        "prototype_rounds": len((phases.get("prototype") or {}).get("versions") or []) or None,
        "back_propagations": len(progress.get("back_propagation_log") or []),
        "dod_waived": sorted(n for n, p in phases.items() if waived(p.get("definition_of_done"))),
        "phases_skipped": sorted(n for n, p in phases.items() if p.get("status") in ("skipped", "deferred")),
        "review_not_independent": sorted(n for n, p in phases.items() if p.get("review_model_waiver")),
        "phases_done": (sum(statuses[s] for s in DONE), len(phases)),
    }


def phase_days(phases, names):
    """Total recorded days across the named phases; None when none of them has both timestamps."""
    known = [d for d in (duration(phases[n]) for n in names if n in phases) if d is not None]
    return sum(known) if known else None


def execution(phases, progress, events):
    """What happened while agents built: retries, bypass and drift flags, red checks, the final gates."""
    build = phases.get("build") or {}
    tasks = [t for t in (build.get("tasks") or {}).values() if isinstance(t, dict)]
    loops = [l for l in (progress.get("loops") or {}).values() if isinstance(l, dict)]
    agents = parallel_agents(build)
    flags = Counter(e.get("type") for e in events if e.get("type") in GUARD_TYPES)
    verify = progress.get("verify") if isinstance(progress.get("verify"), dict) else {}
    evals = progress.get("evals") if isinstance(progress.get("evals"), dict) else {}
    return {
        "tasks": (sum(1 for t in tasks if t.get("status") in DONE), len(tasks)),
        "loops": len(loops),
        "loop_attempts": sum(int(l.get("attempts") or 0) for l in loops),
        "loops_broken": sum(1 for l in loops if l.get("status") == "broken"),
        "tasks_retried": sum(1 for a in agents if int(a.get("attempts") or 0) > 1),
        "tasks_escalated": sum(1 for a in agents if a.get("result") in ("escalated", "stopped")),
        "ci_red": sum(1 for e in events if e.get("type") == "ci_red"),
        "guard_flags": dict(flags),
        "verified": verify.get("verified") if verify.get("latest_run") else None,
        "accepted_red": verify.get("accepted_red"),
        "eval_release": evals.get("release_decision"),
        "fixes": len(progress.get("fixes") or {}),
    }


def parallel_agents(build):
    waves = (build.get("parallel") or {}).get("waves") if isinstance(build.get("parallel"), dict) else None
    agents = []
    for wave in waves or []:
        if isinstance(wave, dict) and isinstance(wave.get("agents"), dict):
            agents += [a for a in wave["agents"].values() if isinstance(a, dict)]
    return agents


def decisions(log, phases, now):
    """Who decided, how long work waited for a person, and what is waiting right now."""
    waits = [w for w in (days_between(e.get("asked_at"), e.get("at")) for e in log if e.get("by") == "user") if w is not None]
    open_asks = [e for e in log if (e.get("decision") in ("ask", "outside") or e.get("verdict") == "outside") and not e.get("answered")]
    ages = [a for a in (days_between(e.get("asked_at") or e.get("at"), now) for e in open_asks) if a is not None]
    by_agent = [e for e in log if e.get("by") == "agent" or e.get("verdict")]
    return {
        "by_user": sum(1 for e in log if e.get("by") == "user"),
        "by_agent": len(by_agent),
        "reversed": sum(1 for e in by_agent if e.get("overridden") is True),
        "edge_calls": sum(1 for e in log if e.get("verdict") == "edge"),
        "outside_calls": sum(1 for e in log if e.get("verdict") == "outside"),
        "wait_total_hours": sum(waits) * 24 if waits else None,
        "wait_longest_hours": max(waits) * 24 if waits else None,
        "waiting_now": len(open_asks) + sum(1 for p in phases.values() if any(w in str(p.get("status", "")) for w in WAITING)),
        "oldest_open_hours": max(ages) * 24 if ages else None,
    }


def after_ship(progress):
    defects = [d for d in progress.get("escaped_defects") or [] if isinstance(d, dict)]
    return {
        "escaped": len(defects),
        "no_harness_update": sum(1 for d in defects if not d.get("harness_update")),
        "merged_at": when((progress.get("feature") or {}).get("merged_at")) if isinstance(progress.get("feature"), dict) else None,
    }


def load(project, feature):
    """The scorecard for .sdlc/<feature>/ in the project, or None when its record can't be read."""
    folder = os.path.join(project, ".sdlc", feature)
    try:
        with open(os.path.join(folder, "progress.yaml")) as f:
            progress = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError):
        return None  # read_features already shows the broken record as a red row
    return scorecard(progress, folder) if isinstance(progress, dict) else None
