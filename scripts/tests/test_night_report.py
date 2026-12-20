"""Run from the repo root: python3 -m unittest discover scripts/tests"""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest

import yaml

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPTS)
from bob_night_page import decide_section, render_brief, render_detail  # noqa: E402
from bob_night_report import build_night  # noqa: E402
from bob_run_cost import call_price  # noqa: E402
from bob_tasks import footprint, planned_tests, read_tasks  # noqa: E402

TASKS_MD = """# Notes - Task Breakdown

## Task Details

### T-001: Save a note

| Field | Value |
|:------|:------|
| **Status** | done |
| **Test Cases** | TC-001, TC-002 |
| **Requirements** | R-001 |
| **Footprint** | `src/`, `tests/` |

**Acceptance Criteria:**
- [x] A saved note appears in the list
- [x] An empty note is refused

**Files changed:** `src/notes.py`, `tests/test_notes.py`

### T-002: Search notes

| Field | Value |
|:------|:------|
| **Status** | in_progress |
| **Test Cases** | TC-003 |
| **Footprint** | `src/search.py` |

**Acceptance Criteria:**
- [ ] Search finds a note by title
"""

TASK_REPORT = """Task T-001: Save a note — done

Tests (red → green):
  api: TC-001 (1 test)
Acceptance criteria:
  [x] A saved note appears in the list — src/notes.py#save
  [x] An empty note is refused
Open TODOs: src/notes.py:12 — confirm the length limit with the spec
Next on the frontier: T-002
"""


def sh(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


class NightReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = tmp.name
        self.feature = os.path.join(self.repo, ".sdlc", "notes")
        self.start = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=1)
        self.make_history()
        self.write_records()
        self.write_sessions()

    def write_sessions(self):
        """A session log in the run's repo: one call repeated over two lines, one call elsewhere, one before the run."""
        logs = tempfile.TemporaryDirectory()
        self.addCleanup(logs.cleanup)
        os.environ["BOB_SESSIONS_DIR"] = logs.name
        self.addCleanup(os.environ.pop, "BOB_SESSIONS_DIR", None)
        during = (self.start + dt.timedelta(minutes=10)).isoformat()
        usage = {"input_tokens": 1_000_000, "output_tokens": 100_000, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
        lines = [
            {"cwd": self.repo, "timestamp": during, "message": {"id": "m1", "model": "claude-opus-5-5", "usage": usage}},
            {"cwd": self.repo, "timestamp": during, "message": {"id": "m1", "model": "claude-opus-5-5", "usage": usage}},
            {"cwd": "/elsewhere", "timestamp": during, "message": {"id": "m2", "model": "claude-opus-5-5", "usage": usage}},
            {"cwd": self.repo, "timestamp": (self.start - dt.timedelta(hours=3)).isoformat(),
             "message": {"id": "m3", "model": "claude-opus-5-5", "usage": usage}},
        ]
        write(os.path.join(logs.name, "project", "s.jsonl"), "\n".join(json.dumps(line) for line in lines) + "\n")

    def test_cost_is_measured_once_per_call_in_the_run(self):
        money = build_night(self.feature, self.repo)["cost"]["money"]
        self.assertEqual(money["dollars"], 6.0)  # 1 M input at $4 + 0.1 M output at $20, counted once
        self.assertEqual(money["by_model"]["claude-opus-5-5"]["calls"], 1)

    def test_brief_shows_cost_in_money(self):
        brief = render_brief(build_night(self.feature, self.repo), "detail.md")
        self.assertIn("| **Cost** | $6.00 measured", brief)

    def commit(self, message, files, when=None):
        for path, text in files.items():
            write(os.path.join(self.repo, path), text)
        sh(self.repo, "git", "add", "-A")
        dated = dict(os.environ, GIT_AUTHOR_DATE=when.isoformat(), GIT_COMMITTER_DATE=when.isoformat()) if when else None
        subprocess.run(["git", "commit", "-q", "-m", message], cwd=self.repo, check=True, capture_output=True, env=dated)

    def make_history(self):
        sh(self.repo, "git", "init", "-q", "-b", "main")
        sh(self.repo, "git", "config", "user.email", "t@example.com")
        sh(self.repo, "git", "config", "user.name", "t")
        self.commit("start", {"src/notes.py": "x\n", "tests/test_notes.py": "a\nb\n"}, when=self.start - dt.timedelta(hours=2))
        sh(self.repo, "git", "checkout", "-q", "-b", "feature/notes")
        sh(self.repo, "git", "checkout", "-q", "-b", "feature/notes--T-001")
        self.commit("T-001 save", {"src/notes.py": "x\ny\n", "tests/test_notes.py": "a\nc\n", "db/migrate/1.sql": "create\n"})
        sh(self.repo, "git", "checkout", "-q", "feature/notes")
        sh(self.repo, "git", "merge", "-q", "--no-ff", "-m", "Merge branch 'feature/notes--T-001' into feature/notes", "feature/notes--T-001")
        self.commit("quick fix", {"src/other.py": "z\n"})
        sh(self.repo, "git", "checkout", "-q", "main")
        self.commit("main moves", {"README.md": "r\n"})
        sh(self.repo, "git", "checkout", "-q", "feature/notes")
        sh(self.repo, "git", "merge", "-q", "--no-ff", "-m", "Merge branch 'main' into feature/notes", "main")

    def write_records(self):
        after = (self.start + dt.timedelta(minutes=5)).isoformat()
        progress = {
            "feature": "notes",
            "unattended": {"started_at": self.start.isoformat(), "until": "review"},
            "source_control": {"branch": "feature/notes", "base_branch": "main"},
            "phases": {"build": {"status": "in_progress", "tokens": {"input": 1000, "output": 500, "model": "gen"},
                                 "parallel": {"waves": [{"id": 1, "tasks": ["T-001", "T-002"], "verify_run": "verify/v1", "status": "stopped",
                                                         "agents": {"T-001": {"attempts": 2, "result": "merged"},
                                                                    "T-002": {"attempts": 2, "result": "escalated", "reason": "verify red twice"}}}]}}},
            "autonomy_log": [
                {"at": (self.start - dt.timedelta(days=1)).isoformat(), "proposal": "old call", "verdict": "inside"},
                {"at": after, "proposal": "retry T-002", "verdict": "inside", "model": "arbiter"},
                {"at": after, "proposal": "keep T-001's limit at 500", "verdict": "edge", "goal": "G-1", "reasons": ["I-2 kept"]},
                {"at": after, "proposal": "skip security", "verdict": "outside", "answered": None},
            ],
        }
        write(os.path.join(self.feature, "progress.yaml"), yaml.safe_dump(progress))
        write(os.path.join(self.feature, "goal-contract.yaml"), yaml.safe_dump({"budgets": {"tokens_per_feature": 2000000, "wall_clock_hours": 8, "attempts_per_loop": 2}}))
        write(os.path.join(self.feature, "tasks.md"), TASKS_MD)
        write(os.path.join(self.feature, "verify", "v1", "report.md"), "**Verified:** no — smoke step 2\n")
        write(os.path.join(self.feature, "events.jsonl"), '{"type": "test_weakened", "ref": "tests/test_notes.py@abc1234", "status": "escalated"}\n')
        run_id = self.start.strftime("%Y%m%d-%H%M")
        write(os.path.join(self.feature, "runs", run_id, "T-001.md"), TASK_REPORT)

    def night(self):
        return build_night(self.feature, self.repo)

    def read_progress(self):
        with open(os.path.join(self.feature, "progress.yaml")) as f:
            return yaml.safe_load(f)

    def write_progress(self, progress):
        write(os.path.join(self.feature, "progress.yaml"), yaml.safe_dump(progress))

    def test_tasks_md_is_read(self):
        tasks = read_tasks(os.path.join(self.feature, "tasks.md"))
        self.assertEqual(sorted(tasks), ["T-001", "T-002"])
        self.assertEqual(footprint(tasks["T-001"]), ["src/", "tests/"])
        self.assertEqual(planned_tests(tasks["T-001"]), ["TC-001", "TC-002"])
        self.assertEqual([c["done"] for c in tasks["T-001"]["criteria"]], [True, True])

    def test_the_riskiest_task_comes_first_with_its_flags(self):
        night = self.night()
        first = night["tasks"][0]
        self.assertEqual(first["id"], "T-001")
        kinds = {kind for kind, _ in first["flags"]}
        self.assertEqual(kinds, {"unverified claim", "untested", "not verified", "outside footprint", "tests edited"})
        self.assertTrue(any("db/migrate/1.sql" in reason for reason in first["risk_reasons"]))
        self.assertTrue(any("edge call" in reason for reason in first["risk_reasons"]))

    def test_decide_lists_escalations_outside_calls_and_stopped_tasks(self):
        decide = [(row["class"], row["what"]) for row in self.night()["decide"]]
        self.assertEqual(decide, [
            ("Blocking", "a test was weakened at tests/test_notes.py@abc1234"),
            ("Blocking", "An agent proposed: skip security"),
            ("Blocking", "T-002 stopped: escalated"),
        ])

    def test_blocking_rows_hold_the_feature_and_questions_alone_do_not(self):
        self.assertEqual(self.night()["status"], "HOLD")
        os.remove(os.path.join(self.feature, "events.jsonl"))
        progress = self.read_progress()
        progress["autonomy_log"] = [{"task": "T-001", "arbiter": {"verdict": "inside"}, "held_for_user": [
            {"id": "H-1", "question": "Keep the row?", "effect_until_answered": "row stale"},
            {"id": "H-2", "question": "Name ok?", "effect_until_answered": "none; nothing waits"}]}]
        progress["phases"]["build"]["parallel"]["waves"][0]["agents"]["T-002"]["result"] = "merged"
        self.write_progress(progress)
        night = self.night()
        self.assertEqual([(row["class"], row["what"]) for row in night["decide"]],
                         [("Open question", "H-1: Keep the row?"), ("Housekeeping", "H-2: Name ok?")])
        self.assertEqual(night["status"], "GO")

    def test_debt_left_for_the_user_is_an_open_question_and_never_holds(self):
        os.remove(os.path.join(self.feature, "events.jsonl"))
        progress = self.read_progress()
        debt = {"source": "review debt TD-2", "answered": None, "reasons": ["Medium (0/1/2): debt.medium is ask"]}
        progress["autonomy_log"] = [
            {**debt, "proposal": "fix TD-2 now: move format_value", "verdict": "outside"},
            {**debt, "proposal": "record TD-4", "verdict": "inside", "source": "review debt TD-4"},
        ]
        progress["phases"]["build"]["parallel"]["waves"][0]["agents"]["T-002"]["result"] = "merged"
        self.write_progress(progress)
        night = self.night()
        self.assertEqual([(row["class"], row["what"]) for row in night["decide"]],
                         [("Open question", "Tech debt: fix TD-2 now: move format_value")])
        self.assertEqual(night["decide"][0]["action"], "Fix it now, or send it to the tracker")
        self.assertEqual(night["status"], "GO")

    def test_mission_reads_pipeline_tasks_verify_and_review(self):
        progress = self.read_progress()
        progress["phases"]["spec"] = {"status": "completed"}
        progress["phases"]["review"] = {"status": "awaiting_user", "verdict": "request_changes", "findings": {"major": 1, "minor": 2}}
        self.write_progress(progress)
        mission = self.night()["mission"]
        self.assertEqual(mission["pipeline"], [("spec", "completed"), ("build", "in_progress"), ("review", "awaiting_user")])
        self.assertEqual((mission["landed"], mission["planned"]), (1, 2))
        self.assertEqual(mission["verify"], {"run": "verify/v1", "verified": False})
        self.assertEqual(mission["review"], {"verdict": "request_changes", "findings": {"major": 1, "minor": 2}})

    def test_watch_lists_each_signal_once_with_its_tasks(self):
        watch = {row["signal"]: (row["class"], row["tasks"]) for row in self.night()["watch"]}
        self.assertEqual(watch["tests edited"], ("Check", ["T-001"]))
        self.assertEqual(watch["unfinished"], ("Check", ["T-002"]))
        self.assertEqual(watch["edge call"], ("Check", ["T-001"]))

    def test_only_tonights_calls_are_listed_with_edge_first(self):
        decisions = [d["proposal"] for d in self.night()["decisions"]]
        self.assertEqual(decisions, ["keep T-001's limit at 500", "retry T-002"])

    def test_a_commit_naming_no_task_is_undeclared_but_syncing_main_is_not(self):
        undeclared = self.night()["undeclared"]
        self.assertEqual([item["commit"]["subject"] for item in undeclared], ["quick fix"])

    def test_no_task_report_means_every_tick_is_unverified(self):
        run_id = self.start.strftime("%Y%m%d-%H%M")
        os.remove(os.path.join(self.feature, "runs", run_id, "T-001.md"))
        flags = dict(self.night()["tasks"][0]["flags"])
        self.assertEqual(flags["unverified claim"], "2 ticked criteria and no task report")

    def test_brief_is_one_short_page_for_the_director(self):
        brief = render_brief(self.night(), "detail.md")
        order = ["**🔴 HOLD** — 3 decisions holding the feature, 0 questions open", "## 1. Where the mission stands",
                 "## 2. Decide (3)", "### Notes", "## 3. Hand to an engineer", "[detail.md](detail.md)"]
        positions = [brief.index(text) for text in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("| **Tasks** | 1 of 2 landed, in 3 commits |", brief)
        self.assertIn("| **Verify** | red (verify/v1) |", brief)
        self.assertIn("| **Time** | 1.0 of 8 hours |", brief)
        self.assertIn("| 2 | An agent proposed: skip security | Blocking | Approve or reject it |", brief)
        self.assertIn("2. If you do nothing: the run stays paused at this point. _(from progress.yaml autonomy_log)_", brief)
        self.assertIn("| changed checks in tests that existed before the run | Check | T-001 |", brief)
        # no diff, file list or criterion reaches the director's page
        self.assertNotIn("src/notes.py", brief)
        self.assertLess(len(brief.splitlines()), 45)

    def test_a_long_question_is_cut_in_the_table_and_whole_in_the_notes(self):
        question = "May the architecture row gain one more word, " + "and so on " * 12 + "or not?"
        rows = [{"class": "Open question", "what": f"H-1: {question}", "action": "Answer it", "detail": None,
                 "nothing": "the row is stale", "source": "progress.yaml"}]
        page = "\n".join(decide_section(rows))
        self.assertIn("… | Open question | Answer it |", page)
        self.assertIn(f"1. H-1: {question} If you do nothing: the row is stale. _(from progress.yaml)_", page)

    def test_detail_holds_the_evidence_for_the_engineer(self):
        night = self.night()
        detail = render_detail(night, night["run"]["dir"], "report.md")
        order = ["[report.md](report.md)", "## 1. Task by task", "### T-001", "## 2. Calls made on your behalf", "## 3. Work no task declared"]
        positions = [detail.index(text) for text in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("| T-001 | Save a note | 3 files, 4 lines | Flagged (high) |", detail)
        self.assertIn("| T-002 | Search notes | 0 files, 0 lines | Unfinished |", detail)
        self.assertIn("**Agent says:** “src/notes.py:12 — confirm the length limit with the spec”", detail)
        self.assertIn("- **Criteria:** 2 of 2 ticked in tasks.md", detail)
        self.assertIn("| 1 | keep T-001's limit at 500 | edge |", detail)
        self.assertIn("1. Goal G-1. Reasons: I-2 kept.", detail)
        self.assertIn("| quick fix | names no task |", detail)

    def test_an_all_clear_run_says_so_plainly(self):
        self.assertIn("Nothing needs your decision.", "\n".join(decide_section([])))

    def test_a_run_without_a_start_time_is_refused(self):
        progress_path = os.path.join(self.feature, "progress.yaml")
        with open(progress_path) as f:
            progress = yaml.safe_load(f)
        del progress["unattended"]
        write(progress_path, yaml.safe_dump(progress))
        with self.assertRaises(ValueError):
            self.night()

    def test_the_recorded_run_id_names_the_report_folder(self):
        progress_path = os.path.join(self.feature, "progress.yaml")
        with open(progress_path) as f:
            progress = yaml.safe_load(f)
        progress["unattended"]["run_id"] = "night-1"
        write(progress_path, yaml.safe_dump(progress))
        self.assertTrue(self.night()["run"]["dir"].endswith(os.path.join("runs", "night-1")))

    def test_a_test_id_in_the_added_test_code_counts_as_tested(self):
        sh(self.repo, "git", "checkout", "-q", "feature/notes")
        self.commit("T-001 name the case", {"tests/test_notes.py": "a\nc\n# TC-002: empty note refused\n"})
        flags = dict(self.night()["tasks"][0]["flags"])
        self.assertNotIn("untested", flags)

    def test_held_questions_and_nested_verdicts_are_read(self):
        progress_path = os.path.join(self.feature, "progress.yaml")
        with open(progress_path) as f:
            progress = yaml.safe_load(f)
        progress["autonomy_log"] = [{"task": "T-001", "arbiter": {"verdict": "edge", "model": "sonnet"}, "action": "committed",
                                     "held_for_user": [{"id": "H-1", "question": "Keep the row?", "effect_until_answered": "row stale"}]}]
        write(progress_path, yaml.safe_dump(progress))
        night = self.night()
        self.assertEqual(night["decisions"][0]["proposal"], "T-001: committed")
        self.assertIn("H-1: Keep the row?", [row["what"] for row in night["decide"]])
        self.assertIn("edge call by the arbiter", night["tasks"][0]["risk_reasons"])

    def test_the_window_closes_when_the_run_ended(self):
        progress_path = os.path.join(self.feature, "progress.yaml")
        with open(progress_path) as f:
            progress = yaml.safe_load(f)
        progress["unattended"]["ended_at"] = (self.start + dt.timedelta(minutes=1)).astimezone().replace(tzinfo=None).isoformat()
        write(progress_path, yaml.safe_dump(progress))
        self.assertEqual(self.night()["commits"], [])

    def test_cli_writes_the_brief_and_the_detail(self):
        result = subprocess.run([sys.executable, os.path.join(SCRIPTS, "bob-night-report.py"), "--feature-dir", self.feature, "--repo", self.repo],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("HOLD, 3 blocking, 0 question(s) open", result.stdout)
        run_dir = os.path.join(self.feature, "runs", self.start.strftime("%Y%m%d-%H%M"))
        self.assertTrue(os.path.exists(os.path.join(run_dir, "report.md")))
        self.assertTrue(os.path.exists(os.path.join(run_dir, "detail.md")))


if __name__ == "__main__":
    unittest.main()


class PriceTest(unittest.TestCase):
    def test_cache_writes_and_reads_are_priced_by_kind(self):
        usage = {"cache_creation_input_tokens": 2_000_000, "cache_creation": {"ephemeral_1h_input_tokens": 1_000_000},
                 "cache_read_input_tokens": 10_000_000}
        # 1 M for an hour at 2x $4, 1 M for 5 minutes at 1.25x $4, 10 M reads at $0.20
        self.assertAlmostEqual(call_price("claude-opus-5-5", usage), 8 + 5 + 2)

    def test_unknown_model_has_no_price(self):
        self.assertIsNone(call_price("someone-elses-model", {"input_tokens": 5}))
