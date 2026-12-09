#!/usr/bin/env python3
"""BoB's guard: flags changes that bypass a gate or drift from the approved design. See bob/resources/guard.md.

  python3 scripts/bob-guard.py --repo <path> --base <ref> [--head <ref>]
      [--footprint <path> ...] [--allow <text> ...] [--feature-dir <dir>] [--report-only]

Reads the diff between base and head and reports:
  test_weakened      a test file deleted, a test skipped or focused, or a file left with fewer assertions
  dependency_added   a line added to a dependency manifest
  schema_changed     a migration or schema file added or changed
  ci_changed         a CI workflow or lint config changed
  outside_footprint  a file changed outside the task's footprint (only with --footprint)

--allow drops a flag whose path or detail contains the text: use it for what the approved design names.
--feature-dir also records each flag in that feature's events.jsonl, escalated to the user.
Exits 1 when anything is flagged, unless --report-only.
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bob_event_log import append_new, now  # noqa: E402

TEST_FILE = re.compile(r"(^|/)(tests?|specs?|__tests__|e2e)/|(^|/)test_[^/]+$|[._-](test|spec)\.[a-z]+$|_test\.[a-z]+$")
# Markers that stop a test from running, or (`.only`) stop every other test in the file.
SKIP = re.compile(r"\.skip\(|\.only\(|\b(xit|xdescribe|xtest|fit|fdescribe)\(|@pytest\.mark\.(skip|xfail)|@unittest\.skip|\bt\.Skip\(|@Disabled|@Ignore\b")
ASSERTION = re.compile(r"\bexpect\(|\bassert|\bshould\b|\.should\(|\bverify\(")
MANIFEST = re.compile(r"(^|/)(package\.json|requirements[^/]*\.txt|pyproject\.toml|Pipfile|Gemfile|go\.mod|Cargo\.toml|pom\.xml|build\.gradle(\.kts)?|composer\.json)$")
SCHEMA = re.compile(r"(^|/)(migrations?|migrate)/|(^|/)schema\.(rb|prisma|sql|graphql)$|\.sql$")
CI = re.compile(r"^\.github/workflows/|(^|/)(\.gitlab-ci\.yml|\.circleci/|Jenkinsfile|\.eslintrc[^/]*|eslint\.config\.[a-z]+|\.rubocop\.yml|ruff\.toml|\.pre-commit-config\.yaml)")


def git(repo, *args):
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def changed_files(repo, span):
    """{path: status letter} for the diff; a rename counts as its new path."""
    files = {}
    for line in git(repo, "diff", "--name-status", span).splitlines():
        parts = line.split("\t")
        files[parts[-1]] = parts[0][0]
    return files


def changed_lines(repo, span):
    """{path: (added lines, removed lines)} without context lines."""
    lines, path = {}, None
    for line in git(repo, "diff", "--unified=0", "--no-color", span).splitlines():
        if line.startswith("diff --git"):
            path = None
        elif line.startswith(("--- a/", "+++ b/")):
            path = line[6:]  # a deleted file has only the "--- a/" name, a new one only "+++ b/"
        elif path and line[:1] in "+-" and not line.startswith(("+++", "---")):
            added, removed = lines.setdefault(path, ([], []))
            (added if line[0] == "+" else removed).append(line[1:].strip())
    return lines


def test_flags(path, status, added, removed):
    if not TEST_FILE.search(path):
        return []
    if status == "D":
        return [("test_weakened", path, "test file deleted")]
    flags = [("test_weakened", path, f"test skipped or focused: {line[:80]}") for line in added if SKIP.search(line)]
    lost = sum(1 for l in removed if ASSERTION.search(l)) - sum(1 for l in added if ASSERTION.search(l))
    if lost > 0:
        flags.append(("test_weakened", path, f"{lost} fewer assertion(s) than before"))
    return flags


def file_flags(path, status, added, removed):
    """Every flag one changed file raises, as (type, path, detail)."""
    flags = test_flags(path, status, added, removed)
    if MANIFEST.search(path):
        # A line that only gained or lost its trailing comma is the same dependency as before.
        before = {line.rstrip(",") for line in removed}
        flags += [("dependency_added", path, line[:80]) for line in added
                  if line.strip("{}[], ") and not line.startswith(("#", "//")) and line.rstrip(",") not in before]
    if SCHEMA.search(path):
        flags.append(("schema_changed", path, {"A": "added", "D": "deleted"}.get(status, "changed")))
    if CI.search(path):
        flags.append(("ci_changed", path, {"A": "added", "D": "deleted"}.get(status, "changed")))
    return flags


def inside(path, footprint):
    return any(path == entry.rstrip("/") or path.startswith(entry.rstrip("/") + "/") for entry in footprint)


def find_flags(repo, span, footprint, allow):
    files, lines = changed_files(repo, span), changed_lines(repo, span)
    flags = []
    for path, status in sorted(files.items()):
        added, removed = lines.get(path, ([], []))
        flags += file_flags(path, status, added, removed)
        if footprint and not inside(path, footprint):
            flags.append(("outside_footprint", path, "not in the task's footprint"))
    kept = [f for f in flags if not any(text in f[1] or text in f[2] for text in allow)]
    return merge(kept)


def merge(flags):
    """One flag per (type, path), so each is one event: events are unique by type and ref (events.md §1)."""
    details = {}
    for kind, path, detail in flags:
        details.setdefault((kind, path), []).append(detail)
    return [(kind, path, "; ".join(found)) for (kind, path), found in details.items()]


def record(feature_dir, flags, sha):
    """Guard flags go straight to the user: no loop may clear one by itself (events.md §1)."""
    events = [{"type": kind, "ref": f"{path}@{sha}", "detail": detail, "at": now(), "status": "escalated"}
              for kind, path, detail in flags]
    return append_new(os.path.join(feature_dir, "events.jsonl"), events)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--base", required=True, help="what the change is compared with, e.g. origin/main or the feature branch")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--footprint", action="append", default=[], help="a file or folder the task may change; repeatable")
    parser.add_argument("--allow", action="append", default=[], help="text in a path or detail that the design approved; repeatable")
    parser.add_argument("--feature-dir", help="record flags in this feature's events.jsonl")
    parser.add_argument("--report-only", action="store_true", help="exit 0 even when something is flagged")
    args = parser.parse_args()
    flags = find_flags(args.repo, f"{args.base}...{args.head}", args.footprint, args.allow)
    for kind, path, detail in flags:
        print(f"{kind}: {path}: {detail}")
    if args.feature_dir and flags:
        sha = git(args.repo, "rev-parse", "--short=7", args.head).strip()
        print(f"{len(record(args.feature_dir, flags, sha))} new event(s) recorded")
    print(f"{len(flags)} flag(s)" if flags else "no flags")
    sys.exit(1 if flags and not args.report_only else 0)


if __name__ == "__main__":
    main()
