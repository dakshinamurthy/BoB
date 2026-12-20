"""Run from the repo root: python3 -m unittest discover scripts/tests"""
import os
import subprocess
import sys
import tempfile
import unittest

import yaml

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPTS)
from bob_handoff import check  # noqa: E402

DOD = {"definition_of_done": ["tests pass"]}
READY_CONFIG = {
    "autonomy": {"mode": "moderate"},
    "phase_policy": {"security": "run", "eval-plan": "run", "verify": "run", "review": "run"},
}
READY_CONTRACT = {"goals": [{"id": "G-1"}], "budgets": {"tokens_per_feature": 2000000, "wall_clock_hours": 8}}


def ready_progress():
    phases = {"prototype": {"status": "skipped"}, "spec": {"status": "completed"}, "design": {"status": "completed"}}
    for phase in ["security", "plan", "build", "verify", "review"]:
        phases[phase] = {"status": "pending", **DOD}
    phases["build"]["parallel"] = {"enabled": True, "push_approved": False, "waves_approved": True}
    return {"feature_profile": {"ai_driven": False}, "phases": phases}


class HandoffTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = tmp.name
        self.write("config.yaml", READY_CONFIG)
        self.write("notes/progress.yaml", ready_progress())
        self.write("notes/goal-contract.yaml", READY_CONTRACT)

    def write(self, name, data):
        path = os.path.join(self.project, ".sdlc", name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            yaml.safe_dump(data, f)

    def gaps(self, until="review"):
        return check(self.project, "notes", until)

    def test_ready_when_every_gate_is_answered(self):
        self.assertEqual(self.gaps(), [])

    def test_conservative_mode_is_refused(self):
        self.write("config.yaml", {**READY_CONFIG, "autonomy": {"mode": "conservative"}})
        self.assertIn("autonomy.mode is conservative", self.gaps()[0])

    def test_missing_contract_and_budgets(self):
        os.remove(os.path.join(self.project, ".sdlc/notes/goal-contract.yaml"))
        self.assertIn("no goal-contract.yaml", self.gaps()[0])
        self.write("notes/goal-contract.yaml", {"goals": [{"id": "G-1"}], "budgets": {"tokens_per_feature": 5}})
        self.assertEqual([g for g in self.gaps() if "wall_clock_hours" in g], [self.gaps()[0]])

    def test_phase_without_definition_of_done(self):
        progress = ready_progress()
        del progress["phases"]["verify"]["definition_of_done"]
        self.write("notes/progress.yaml", progress)
        self.assertEqual(len(self.gaps()), 1)
        self.assertIn("verify: no definition of done", self.gaps()[0])

    def test_config_default_and_waiver_count_as_answered(self):
        progress = ready_progress()
        del progress["phases"]["build"]["definition_of_done"]
        progress["phases"]["plan"]["definition_of_done"] = {"waived": True}
        self.write("notes/progress.yaml", progress)
        self.write("config.yaml", {**READY_CONFIG, "definition_of_done": {"implement": ["lint passes"]}})
        self.assertEqual(self.gaps(), [])

    def test_until_stops_checking_later_phases(self):
        progress = ready_progress()
        del progress["phases"]["review"]["definition_of_done"]
        self.write("notes/progress.yaml", progress)
        self.assertEqual(self.gaps(until="build"), [])

    def test_moderate_mode_needs_a_phase_policy(self):
        self.write("config.yaml", {"autonomy": {"mode": "moderate"}})
        self.assertEqual(len(self.gaps()), 3)  # security, verify, review; eval-plan isn't needed
        self.write("config.yaml", {"autonomy": {"mode": "aggressive"}})
        self.assertEqual(self.gaps(), [])

    def test_deferred_phase_needs_no_definition_of_done(self):
        progress = ready_progress()
        progress["phases"]["security"] = {"status": "deferred"}
        self.write("notes/progress.yaml", progress)
        self.assertEqual(self.gaps(), [])

    def test_parallel_build_needs_push_answer_and_wave_approval(self):
        progress = ready_progress()
        progress["phases"]["build"]["parallel"] = {}  # on by default, so its questions still apply
        self.write("notes/progress.yaml", progress)
        gaps = self.gaps()
        self.assertEqual(len(gaps), 2)
        self.assertIn("push_approved", gaps[0])
        self.assertIn("waves_approved", gaps[1])

    def test_parallel_build_turned_off_in_config(self):
        progress = ready_progress()
        progress["phases"]["build"]["parallel"] = None
        self.write("notes/progress.yaml", progress)
        self.write("config.yaml", {**READY_CONFIG, "build": {"parallel": {"enabled": False}}})
        self.assertEqual(self.gaps(), [])

    def test_unknown_ai_profile_keeps_eval_plan(self):
        progress = ready_progress()
        progress["feature_profile"]["ai_driven"] = None
        self.write("notes/progress.yaml", progress)
        self.assertIn("eval-plan: no definition of done", self.gaps()[0])

    def test_unfinished_prototype_and_spike_lane_are_refused(self):
        progress = ready_progress()
        progress["phases"]["prototype"]["status"] = "in_progress"
        self.write("notes/progress.yaml", progress)
        self.assertIn("prototype: sign-off", self.gaps()[0])
        self.write("notes/progress.yaml", {"lane": "spike"})
        self.assertIn("spike lane", self.gaps()[0])

    def test_phase_absent_before_one_under_way_is_off_the_route(self):
        progress = ready_progress()
        del progress["phases"]["prototype"]
        self.write("notes/progress.yaml", progress)
        self.assertEqual(self.gaps(), [])
        self.write("notes/progress.yaml", {"phases": {}})
        self.assertIn("prototype: sign-off", " ".join(self.gaps()))

    def test_cli_exit_codes(self):
        script = os.path.join(SCRIPTS, "bob-handoff.py")
        args = [sys.executable, script, "--project", self.project, "--feature", "notes"]
        ready = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual((ready.returncode, ready.stdout.strip()), (0, "ready"))
        self.write("config.yaml", {"autonomy": {"mode": "conservative"}})
        blocked = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(blocked.returncode, 1)
        missing = subprocess.run([*args[:-1], "nope"], capture_output=True, text=True)
        self.assertIn("handoff check failed", missing.stderr)


if __name__ == "__main__":
    unittest.main()
