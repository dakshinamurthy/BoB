#!/usr/bin/env python3
"""BoB's handoff check: refuses an unattended run until every gate it would reach is already answered.

  python3 scripts/bob-handoff.py --project <dir> --feature <slug> [--until <phase>]

Reads .sdlc/config.yaml and .sdlc/<feature>/{progress.yaml,goal-contract.yaml}. Prints each gate the run
would stop at, and exits 1 when there is any; prints "ready" and exits 0 otherwise. Rules and reasons are
in bob/resources/unattended.md. The run always stops before `ship`, since pushing to `main` and opening
the final PR stay with the user (autonomy.md §4).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bob_handoff import check  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", default=".", help="the project root holding .sdlc/")
    parser.add_argument("--feature", required=True, help="the feature slug, as in .sdlc/<slug>/")
    parser.add_argument("--until", default="review", help="the last phase the run should finish (default review)")
    args = parser.parse_args()
    try:
        gaps = check(args.project, args.feature, args.until)
    except (OSError, ValueError) as error:
        sys.exit(f"handoff check failed: {error}")
    if not gaps:
        print("ready")
        return
    print(f"Not ready for an unattended run: {len(gaps)} gate(s) would wait for the user.")
    for gap in gaps:
        print(f"- {gap}")
    sys.exit(1)


if __name__ == "__main__":
    main()
