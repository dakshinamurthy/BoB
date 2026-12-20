"""The commits a night's run added to the feature branch, read from git rather than from any agent's account."""
import subprocess


def commits_between(repo, branch, since, until=None):
    """First-parent commits on `branch` from `since` to `until` (or now), oldest first, with the files each changed.

    First-parent only: in a parallel build each task lands as one --no-ff merge (parallel-build.md §6),
    so the merge commit is the task's whole change and its subject names the task branch. Merges from
    the base branch stay one commit each, so the base's own history never shows up as the run's.
    """
    window = [f"--since={since}"] + ([f"--until={until}"] if until else [])
    out = git(repo, "log", "--first-parent", "--reverse", *window, "--format=%H%x1f%P%x1f%s", branch)
    commits = []
    for line in out.splitlines():
        sha, parents, subject = line.split("\x1f", 2)
        parents = parents.split()
        parent = parents[0] if parents else None
        commits.append({
            "sha": sha,
            "parent": parent,
            "subject": subject,
            "merge": len(parents) > 1,
            "files": changed_files(repo, parent, sha),
            "added": added_lines(repo, parent, sha),
        })
    return commits


def added_lines(repo, parent, sha):
    """(path, text) for every line the commit added, so the report can find test ids in the code itself."""
    args = ["diff", "-U0", "--no-color", parent, sha] if parent else ["show", "-U0", "--no-color", "--format=", sha]
    lines, path = [], None
    for line in git(repo, *args).splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and path:
            lines.append((path, line[1:]))
    return lines


def paths_at(repo, revision):
    """Every file in the tree at `revision`; empty when there is no such revision (a repository's first commit)."""
    if not revision:
        return set()
    return set(git(repo, "ls-tree", "-r", "--name-only", revision).splitlines())


def changed_files(repo, parent, sha):
    args = ["diff", "--numstat", parent, sha] if parent else ["show", "--numstat", "--format=", sha]
    files = []
    for line in git(repo, *args).splitlines():
        if not line.strip():
            continue
        added, deleted, path = line.split("\t", 2)
        # Binary files show "-" for both counts.
        files.append({"path": path, "added": count(added), "deleted": count(deleted)})
    return files


def count(value):
    return int(value) if value.isdigit() else 0


def git(repo, *args):
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout
