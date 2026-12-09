"""Run from the repo root: python3 -m unittest discover scripts/tests"""
import datetime as dt
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bob_status
import bob_status_page

NOW = dt.datetime(2026, 12, 20, tzinfo=dt.timezone.utc)


def sh(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


class StatusTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.repo = os.path.join(self.root, "app")
        os.makedirs(self.repo)
        sh(self.repo, "git", "init", "-q", "-b", "main")
        sh(self.repo, "git", "config", "user.email", "t@example.com")
        sh(self.repo, "git", "config", "user.name", "t")
        write(os.path.join(self.repo, ".sdlc/old/progress.yaml"), "feature_outcome: {outcome: shipped}\nphases: {build: {status: completed}}\n")
        write(os.path.join(self.repo, ".sdlc/search/progress.yaml"), "phases: {spec: {status: completed}, design: {status: in_progress}}\n")
        self.commit(self.repo, "start")

    def commit(self, cwd, message):
        sh(cwd, "git", "add", "-A")
        sh(cwd, "git", "commit", "-q", "-m", message)

    def worktree(self, branch, record=None):
        path = os.path.join(self.root, branch)
        sh(self.repo, "git", "worktree", "add", "-q", "-b", branch, path)
        if record:
            write(os.path.join(path, record[0]), record[1])
            self.commit(path, branch)
        return path

    def collect(self):
        return bob_status.collect(self.repo, github=False, fetch=False, now=NOW)

    def search(self, data):
        return next(f for f in data["features"] if f["slug"] == "search")

    def test_a_feature_moved_on_its_branch_is_read_from_there(self):
        waiting = "phases: {design: {status: waiting on the user}}\nhandoff: {next: pick the index layout}\n"
        self.worktree("feat-search", (".sdlc/search/progress.yaml", waiting))
        data = self.collect()
        self.assertEqual(self.search(data)["ahead_on"], ["feat-search"])
        self.assertEqual(self.search(data)["waiting"], ["design: waiting on the user"])
        self.assertTrue(data["steps"][0].startswith("Answer **search** (on feat-search)"))

    def test_a_branch_only_behind_the_base_is_not_news(self):
        self.worktree("stale")
        write(os.path.join(self.repo, ".sdlc/search/progress.yaml"), "phases: {design: {status: completed}, plan: {status: in_progress}}\n")
        self.commit(self.repo, "design done")
        search = self.search(self.collect())
        self.assertEqual(search["ahead_on"], [])
        self.assertEqual(search["next_phase"], "plan (in_progress)")

    def test_tidying_steps_for_uncommitted_and_merged_worktrees(self):
        dirty = self.worktree("wip")
        write(os.path.join(dirty, "notes.txt"), "draft")
        self.worktree("done")
        steps = self.collect()["steps"]
        self.assertTrue(any(s.startswith("Commit or discard 1 uncommitted change(s)") for s in steps))
        self.assertTrue(any("Remove worktree" in s and "done is already on main" in s for s in steps))

    def test_resume_uses_the_handoff_and_the_page_renders(self):
        write(os.path.join(self.repo, ".sdlc/search/progress.yaml"), "phases: {design: {status: in_progress}}\nhandoff: {next: answer D-3}\n")
        self.commit(self.repo, "handoff")
        data = self.collect()
        self.assertIn("Resume **search** at design (in_progress) (on the base): answer D-3", data["steps"])
        page = bob_status_page.render(data)
        self.assertIn("| search | in_progress | design (in_progress) | — | answer D-3 |", page)
        self.assertIn("1 other feature(s) shipped", page)

    def test_the_terminal_page_is_ascii_sections(self):
        self.worktree("feat-search", (".sdlc/search/progress.yaml", "phases: {design: {status: waiting on the user}}\n"))
        text = bob_status_page.render_text(self.collect())
        self.assertTrue(text.isascii())
        for heading in ("NEXT STEPS\n+", "IN FLIGHT\n+", "FEATURES NOT FINISHED, OR MOVING ON A BRANCH\n+"):
            self.assertIn(heading, text)
        self.assertIn("| 1   | Answer search (on feat-search): design: waiting on the user", text)

    def test_a_spike_resumes_at_its_thin_build(self):
        write(os.path.join(self.repo, ".sdlc/search/progress.yaml"), "phases: {prototype: {status: completed}, thin_build: {status: in_progress}}\n")
        self.assertEqual(self.search(self.collect())["next_phase"], "thin_build (in_progress)")


if __name__ == "__main__":
    unittest.main()
