#!/usr/bin/env python3
"""BoB's night report: what an unattended run did, built from the records and git.

  python3 scripts/bob-night-report.py --feature-dir <dir> [--repo <path>] [--since <iso time>] [--run-id <id>] [--out <file>]

Writes two pages into <dir>/runs/<run-id>/: report.md, the one-screen brief (where the feature stands, what to
decide, what to hand an engineer), and detail.md, the evidence task by task. With --out, the brief goes to that
file and the detail beside it as <name>-detail.md. What each page holds and why: bob/resources/night-report.md.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bob_night_page import render_brief, render_detail  # noqa: E402
from bob_night_report import build_night  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--feature-dir", required=True, help="the feature folder, e.g. .sdlc/notes")
    parser.add_argument("--repo", default=".", help="the repository holding the feature branch (default .)")
    parser.add_argument("--since", help="when the run started; default progress.yaml unattended.started_at")
    parser.add_argument("--run-id", help="the run's id; default unattended.run_id, else the start time as YYYYMMDD-HHMM")
    parser.add_argument("--out", help="write the brief here instead of <dir>/runs/<run-id>/report.md")
    args = parser.parse_args()
    try:
        night = build_night(args.feature_dir, args.repo, args.since, args.run_id)
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"night report failed: {error}")
    brief = args.out or os.path.join(night["run"]["dir"], "report.md")
    stem = os.path.splitext(brief)[0]
    detail = os.path.join(os.path.dirname(brief), "detail.md") if os.path.basename(brief) == "report.md" else f"{stem}-detail.md"
    report_dir = os.path.dirname(os.path.abspath(brief))
    os.makedirs(report_dir, exist_ok=True)
    with open(brief, "w") as f:
        f.write(render_brief(night, os.path.basename(detail)))
    with open(detail, "w") as f:
        f.write(render_detail(night, report_dir, os.path.basename(brief)))
    blocking = sum(1 for row in night["decide"] if row["class"] == "Blocking")
    print(f"{brief}: {night['status']}, {blocking} blocking, {len(night['decide']) - blocking} question(s) open, "
          f"{len(night['watch'])} signal(s) for an engineer; detail in {detail}")


if __name__ == "__main__":
    main()
