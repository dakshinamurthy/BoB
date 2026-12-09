#!/usr/bin/env python3
"""Where a project stands and what to do next, across every worktree and branch. See bob-status/SKILL.md.

  python3 scripts/bob-status.py --project <folder> [--base main] [--no-github] [--no-fetch] [--markdown] [--out status.md]

Prints the page as ASCII sections (--markdown for markdown); --out also writes it as markdown. Read-only apart from --out.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bob_status
import bob_status_page


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", required=True)
    parser.add_argument("--base", default="main")
    parser.add_argument("--no-github", action="store_true", help="skip open PRs and issues")
    parser.add_argument("--no-fetch", action="store_true", help="compare with the last fetched state")
    parser.add_argument("--markdown", action="store_true", help="print markdown instead of ASCII sections")
    parser.add_argument("--out", help="also write the page as markdown")
    args = parser.parse_args()
    data = bob_status.collect(os.path.abspath(args.project), args.base, github=not args.no_github, fetch=not args.no_fetch)
    print(bob_status_page.render(data) if args.markdown else bob_status_page.render_text(data))
    if args.out:
        with open(args.out, "w") as f:
            f.write(bob_status_page.render(data) + "\n")


if __name__ == "__main__":
    main()
