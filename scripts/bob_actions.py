"""What the monitor's buttons ask Claude Code to do, and the headless runs that do it.

Each action becomes one fixed prompt for `claude -p`, run in the project folder. The prompt names the
BoB skill and the feature so the run picks up the record in .sdlc/<feature>/ like any other session.
"""
import datetime as dt
import itertools
import os
import re
import subprocess
import threading

import yaml

from bob_records import PHASES

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
OUTPUT_LIMIT = 200_000  # characters kept per run; older output is dropped first


SKILL_DIRS = ("~/.claude/skills/bob", "{project}/.claude/skills/bob")

# Every prompt starts with /bob so the run loads BoB's orchestrator skill instead of improvising from the record.
LOOP = ("run headless (resources/autonomy.md §5): carry the feature from its signed-off prototype through spec, "
        "design, security, plan, build, verify and review, with every hop checked by bob-arbiter against "
        "goal-contract.yaml and the loops in resources/loops.md. Gates the mode may answer, answer and record; "
        "any other gate, an outside verdict, a broken loop or a push leaves the phase waiting for the user.")


def skills_installed(project):
    return any(os.path.isfile(os.path.join(os.path.expanduser(d.format(project=project)), "SKILL.md")) for d in SKILL_DIRS)


def build_prompt(action, feature, phase="", text=""):
    """The prompt for one action, or ValueError naming what is missing."""
    if action == "new_feature":
        require(text, "an idea")
        return f"/bob Start a new feature from this idea, beginning with its first phase: {text}"
    require(SLUG.match(feature or ""), "a feature name")
    prompts = {
        "approve": lambda: (f"/bob Feature `{feature}`: the user approves the decision this feature is waiting on."
                            + note(text) + " Record the approval in its progress.yaml and continue."),
        "reject": lambda: require(text, "a reason") or (
            f"/bob Feature `{feature}`: the user rejects the decision this feature is waiting on. "
            f"Reason: {text} Record it in progress.yaml and stop for the user's next instruction."),
        "resume": lambda: require(phase in PHASES, "a phase") or (
            f"/bob Resume feature `{feature}` at its {phase} phase, from the record in .sdlc/{feature}/." + note(text)),
        "build_loop": lambda: f"/bob Feature `{feature}`: {LOOP}" + note(text),
        "draft_contract": lambda: (f"/bob Feature `{feature}`: draft .sdlc/{feature}/goal-contract.yaml from BoB's "
                                   "templates/goal-contract.yaml, using the signed-off prototype and spec. Mark it "
                                   "draft and change nothing else; the user reviews and approves it."),
        "instruct": lambda: require(text, "an instruction") or f"/bob Feature `{feature}`: {text}",
    }
    if action not in prompts:
        raise ValueError(f"unknown action: {action}")
    return prompts[action]()


def bob_folders(project):
    """BoB's own folders, so a headless run may read its rules: they live outside the project, and
    `claude -p` refuses reads outside its working folder unless they are added (--add-dir)."""
    folders = set()
    for d in SKILL_DIRS:
        skill = os.path.expanduser(d.format(project=project))
        if os.path.isfile(os.path.join(skill, "SKILL.md")):
            folders.add(os.path.dirname(os.path.realpath(skill)))  # the BoB checkout the skill links into
    module = module_path(project)
    if module:
        folders.add(module)
    inside = os.path.realpath(project) + os.sep  # with the separator, ~/Commonplace-bob isn't "inside" ~/Commonplace
    return sorted(f for f in folders if os.path.isdir(f) and not (f + os.sep).startswith(inside))


def module_path(project):
    """bob.module_path from the project's .sdlc/config.yaml, made absolute; None when unset or unreadable."""
    try:
        with open(os.path.join(project, ".sdlc", "config.yaml")) as f:
            value = ((yaml.safe_load(f) or {}).get("bob") or {}).get("module_path")
    except (OSError, yaml.YAMLError):
        return None
    if not isinstance(value, str) or not value:
        return None
    return os.path.realpath(os.path.join(project, os.path.expanduser(value)))


def require(value, what):
    if not value:
        raise ValueError(f"this action needs {what}")


def note(text):
    return f" The user adds: {text}" if text else ""


class Runs:
    """Headless Claude Code runs started from the monitor, kept in memory while the server lives."""

    def __init__(self, permission_mode):
        self.permission_mode = permission_mode
        self.runs = {}
        self.ids = itertools.count(1)
        self.lock = threading.Lock()

    def start(self, project, feature, action, prompt):
        command = ["claude", "-p", prompt, "--permission-mode", self.permission_mode]
        for folder in bob_folders(project):
            command += ["--add-dir", folder]
        process = subprocess.Popen(command, cwd=project, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   stdin=subprocess.DEVNULL, text=True)
        run = {"id": next(self.ids), "project": project, "feature": feature, "action": action, "prompt": prompt,
               "started_at": now(), "status": "running", "output": "", "process": process}
        with self.lock:
            self.runs[run["id"]] = run
        threading.Thread(target=self.collect, args=(run,), daemon=True).start()
        return public(run)

    def collect(self, run):
        for line in run["process"].stdout:
            with self.lock:
                run["output"] = (run["output"] + line)[-OUTPUT_LIMIT:]
        code = run["process"].wait()
        with self.lock:
            run["status"] = "done" if code == 0 else f"failed (exit {code})"
            run["ended_at"] = now()

    def stop(self, run_id):
        run = self.runs.get(run_id)
        if not run or run["status"] != "running":
            return False
        run["process"].terminate()
        return True

    def list(self):
        with self.lock:
            return [public(r) for r in sorted(self.runs.values(), key=lambda r: -r["id"])]


def public(run):
    return {k: v for k, v in run.items() if k != "process"}


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
