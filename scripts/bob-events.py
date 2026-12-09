#!/usr/bin/env python3
"""BoB's event log and digest. See bob/resources/events.md.

  python3 scripts/bob-events.py collect --feature-dir <dir> --repo <owner/name> --pr <n>
  python3 scripts/bob-events.py mark    --feature-dir <dir> --ref <ref> --status <status> [--loop <id>]
  python3 scripts/bob-events.py digest  --feature-dir <dir>

collect appends CI events for one PR to <dir>/events.jsonl, once per check and commit.
mark sets the status of the open events with that ref.
digest writes <dir>/digest.md from events.jsonl and progress.yaml.
"""
import argparse
import json
import os
import subprocess
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bob_event_log import now, read_events, write_events  # noqa: E402

# Check runs report a conclusion; legacy commit statuses report a state. Both map to red, green,
# or "not a result" (skipped, stale, neutral), which needs no loop.
RED = {"FAILURE", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE", "ERROR"}
GREEN = {"SUCCESS"}
STATUSES = {"open", "handled", "escalated", "ignored"}


def gh_json(args):
    try:
        result = subprocess.run(["gh", *args], capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("gh CLI not found: install it from https://cli.github.com")
    if result.returncode != 0:
        sys.exit(f"gh {' '.join(args)} failed: {result.stderr.strip()}")
    return json.loads(result.stdout)


def check_result(check):
    """(kind, name, outcome) for a finished check, or None while it runs or when it isn't a result."""
    if check.get("__typename") == "StatusContext":
        outcome, name = (check.get("state") or "").upper(), check.get("context") or "status"
    else:
        outcome = (check.get("conclusion") or "").upper()
        name = f"{check.get('workflowName') or 'checks'}/{check.get('name') or 'check'}"
    if outcome in RED:
        return "ci_red", name, outcome
    if outcome in GREEN:
        return "ci_green", name, outcome
    return None


def ci_events(pr):
    sha = (pr.get("headRefOid") or "")[:7]
    events = []
    for check in pr.get("statusCheckRollup") or []:
        result = check_result(check)
        if result:
            kind, name, outcome = result
            events.append({"type": kind, "ref": f"{name}@{sha}", "detail": outcome, "pr": pr.get("number")})
    return events


def collect(args):
    path = os.path.join(args.feature_dir, "events.jsonl")
    pr = gh_json(["pr", "view", str(args.pr), "--repo", args.repo, "--json", "number,headRefOid,statusCheckRollup"])
    seen = {(e.get("type"), e.get("ref")) for e in read_events(path)}
    new = []
    for event in ci_events(pr):
        key = (event["type"], event["ref"])
        if key in seen:
            continue  # the same check runs for push and pull_request; one event is enough
        seen.add(key)
        # Green needs no loop, so it is recorded already ignored (events.md §1).
        new.append(dict(event, at=now(), status="open" if event["type"] == "ci_red" else "ignored"))
    write_events(path, new, "a")
    print(f"{len(new)} new event(s) in {path}")


def mark(args):
    path = os.path.join(args.feature_dir, "events.jsonl")
    events = read_events(path)
    matched = [e for e in events if e.get("ref") == args.ref and e.get("status") == "open"]
    if not matched:
        sys.exit(f"no open event with ref {args.ref} in {path}")
    for event in matched:
        event["status"] = args.status
        if args.loop:
            event["loop"] = args.loop
    write_events(path, events, "w")
    print(f"marked {len(matched)} event(s) {args.status}")


def load_progress(feature_dir):
    path = os.path.join(feature_dir, "progress.yaml")
    if not os.path.exists(path):
        sys.exit(f"no progress.yaml in {feature_dir}")
    with open(path) as f:
        progress = yaml.safe_load(f) or {}
    if not isinstance(progress, dict):
        sys.exit(f"{path}: expected a mapping at the top level")
    loops, log = progress.get("loops") or {}, progress.get("autonomy_log") or []
    if not isinstance(loops, dict) or not isinstance(log, list):
        sys.exit(f"{path}: loops must be a map and autonomy_log a list (progress-and-costs.md)")
    progress["loops"] = {k: v for k, v in loops.items() if isinstance(v, dict)}
    progress["autonomy_log"] = [e for e in log if isinstance(e, dict)]
    return progress


def feature_slug(progress, feature_dir):
    # progress-and-costs.md writes `feature: <slug>`; older runs wrote a mapping with `slug`.
    feature = progress.get("feature")
    if isinstance(feature, str):
        return feature
    if isinstance(feature, dict) and feature.get("slug"):
        return feature["slug"]
    return os.path.basename(feature_dir.rstrip("/"))


def reasons(entry):
    return "; ".join(str(r) for r in entry.get("reasons") or [])


def waiting_for_user(progress, events):
    lines = [f"- {e.get('type')} `{e.get('ref')}`: {e.get('detail', '')}" for e in events if e.get("status") == "escalated"]
    for loop_id, loop in progress["loops"].items():
        if loop.get("status") == "broken":
            lines.append(f"- loop `{loop_id}` broke: {loop.get('broken_reason')}")
        if loop.get("status") == "awaiting_push":
            lines.append(f"- loop `{loop_id}` has a fix committed locally and needs your OK to push")
    for entry in progress["autonomy_log"]:
        if entry.get("verdict") == "outside" and not entry.get("answered"):
            lines.append(f"- {entry.get('proposal')}: {reasons(entry)}")
    return lines


def edge_calls(progress):
    return [
        f"- {e.get('proposal')} (goal {e.get('goal')}): {reasons(e)}"
        for e in progress["autonomy_log"]
        if e.get("verdict") == "edge"
    ]


def resolved_loops(progress):
    lines = []
    for loop_id, loop in progress["loops"].items():
        if loop.get("status") == "closed":
            hops = ", ".join(f"{h.get('skill')} {h.get('result')}" for h in loop.get("hops") or [] if isinstance(h, dict))
            lines.append(f"- `{loop_id}` ({loop.get('trigger')}): {hops}")
    return lines


def section(title, lines):
    return [f"## {title}", ""] + (lines or ["None."]) + [""]


def digest(args):
    progress = load_progress(args.feature_dir)
    events = read_events(os.path.join(args.feature_dir, "events.jsonl"))
    out = [f"# Digest: {feature_slug(progress, args.feature_dir)}", "", f"Written {now()}.", ""]
    out += section("Waiting for you", waiting_for_user(progress, events))
    out += section("Edge calls the agents made", edge_calls(progress))
    out += section("Resolved by the loops", resolved_loops(progress))
    out += section("Open events", [f"- {e.get('type')} `{e.get('ref')}`" for e in events if e.get("status") == "open"])
    path = os.path.join(args.feature_dir, "digest.md")
    with open(path, "w") as f:
        f.write("\n".join(out))
    print(f"wrote {path}")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--feature-dir", required=True)
    c.add_argument("--repo", required=True)
    c.add_argument("--pr", required=True, type=int)
    m = sub.add_parser("mark")
    m.add_argument("--feature-dir", required=True)
    m.add_argument("--ref", required=True)
    m.add_argument("--status", required=True, choices=sorted(STATUSES - {"open"}))
    m.add_argument("--loop")
    d = sub.add_parser("digest")
    d.add_argument("--feature-dir", required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    commands = {"collect": collect, "mark": mark, "digest": digest}
    commands[args.command](args)


if __name__ == "__main__":
    main()
