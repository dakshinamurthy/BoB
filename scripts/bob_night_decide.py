"""What an unattended run left for the user to decide, one row each, for the night brief's Decide table.

A row holds its class (how much rides on it), a one-liner, the action, the detail, what happens if
nothing is done, and the record it came from. Rules: bob/resources/night-report.md §2.
"""
import os

from bob_event_log import read_events
from bob_night_records import decisions, phases_waiting

# Decide rows are read in this order: what holds the feature, what an agent asked and carried on, what changes nothing.
CLASSES = ["Blocking", "Open question", "Housekeeping"]
# An escalated event's one-liner, filled with its ref, and the action it needs (events.md §1).
EVENTS = {
    "ci_red": ("{ref} is red", "Fix it and re-run"),
    "verify_red": ("verify failed at {ref}", "Fix it and re-run"),
    "test_weakened": ("a test was weakened at {ref}", "Accept it, or have it undone"),
    "dependency_added": ("a dependency was added at {ref}", "Accept it, or have it undone"),
    "schema_changed": ("the schema changed at {ref}", "Accept it, or have it undone"),
    "ci_changed": ("the CI config changed at {ref}", "Accept it, or have it undone"),
    "outside_footprint": ("a file outside the task's footprint changed ({ref})", "Accept it, or have it undone"),
    "finding": ("a review finding is open at {ref}", "Resolve or waive it"),
    "design_change": ("a design decision changed ({ref})", "Approve or reject it"),
}


def decide_rows(feature_dir, progress, agents, made):
    """Every row of the brief's Decide table, blocking ones first."""
    rows = waiting_items(feature_dir, progress, agents) + held_questions(made) + debt_questions(progress)
    return sorted(rows, key=lambda row: CLASSES.index(row["class"]))


def waiting_items(feature_dir, progress, agents):
    """Every gate autonomy.md §4 never delegates, as one decide row each. All of them hold the feature."""
    items = escalated_events(feature_dir)
    for decision in decisions(progress):
        if decision["verdict"] == "outside" and not decision["answered"] and not is_debt(decision):
            items.append({
                "class": "Blocking", "what": f"An agent proposed: {decision['proposal']}", "action": "Approve or reject it",
                "detail": "; ".join(decision["reasons"]), "nothing": "the run stays paused at this point",
                "source": "progress.yaml autonomy_log",
            })
    for task_id, agent in sorted(agents.items()):
        if agent.get("result") not in (None, "merged"):
            items.append({
                "class": "Blocking", "what": f"{task_id} stopped: {agent.get('result')}", "action": "Retry, edit, or stop it",
                "detail": agent.get("reason"), "nothing": f"{task_id} stays stopped, and any task waiting on it stays queued",
                "source": f"progress.yaml build wave {agent.get('wave')}",
            })
    return items + phases_waiting(progress)


def held_questions(made):
    """Questions an agent held for the user and carried on past, one decide row each."""
    return [held_question(q, d["task"]) for d in made for q in d["questions"]]


def held_question(question, task):
    effect = str(question.get("effect_until_answered") or "")
    return {
        # The agent's own "none" means nothing waits on the answer, so it is read last.
        "class": "Housekeeping" if effect.lower().startswith("none") else "Open question",
        "what": f"{question.get('id', '?')}: {question.get('question')}", "action": "Answer it",
        "detail": None, "nothing": effect or None,
        "source": f"progress.yaml autonomy_log ({task or 'run'})",
    }


def debt_questions(progress):
    """Tech-debt items the review left for the user: Medium ones, and High ones whose fix the arbiter
    judged outside. They are open questions, not blocking ones: debt never holds a feature (bob-review Step 5).
    """
    return [{
        "class": "Open question", "what": f"Tech debt: {decision['proposal']}", "action": "Fix it now, or send it to the tracker",
        "detail": "; ".join(decision["reasons"]) or None, "nothing": "it stays pending in docs/tech-debt.md",
        "source": f"progress.yaml autonomy_log ({decision['source']})",
    } for decision in decisions(progress)
        if is_debt(decision) and decision["verdict"] == "outside" and not decision["answered"]]


def is_debt(decision):
    return decision["source"].startswith("review debt")


def escalated_events(feature_dir):
    items = []
    for event in read_events(os.path.join(feature_dir, "events.jsonl")):
        if event.get("status") != "escalated":
            continue
        template, action = EVENTS.get(event.get("type"), (f"{event.get('type')} at {{ref}}", "Decide what to do"))
        items.append({
            "class": "Blocking", "what": template.format(ref=event.get("ref")), "action": action,
            "detail": event.get("detail"), "nothing": "the run stays stopped at this point",
            "source": f"events.jsonl ({event.get('type')})",
        })
    return items
