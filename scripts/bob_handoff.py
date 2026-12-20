"""The gates an unattended run would reach before `--until`, and which of them nobody has answered yet.

Each rule mirrors one never-delegated gate in bob/resources/autonomy.md §4 or one question the mode
can't answer on its own; bob/resources/unattended.md lists them with their reasons.
"""
import os

import yaml

PIPELINE = ["prototype", "spec", "design", "security", "eval-plan", "plan", "build", "verify", "review"]
DEFERRABLE = {"security", "eval-plan", "verify", "review"}
FINISHED = {"completed", "done", "skipped"}
BUDGETS = ["tokens_per_feature", "wall_clock_hours"]


def check(project, feature, until):
    """Every unanswered gate, as one readable line each; empty when the run can start."""
    if until not in PIPELINE:
        raise ValueError(f"--until must be one of {', '.join(PIPELINE)}")
    sdlc = os.path.join(project, ".sdlc")
    config = read_yaml(os.path.join(sdlc, "config.yaml"), required=True)
    progress = read_yaml(os.path.join(sdlc, feature, "progress.yaml"), required=True)
    contract = read_yaml(os.path.join(sdlc, feature, "goal-contract.yaml"), required=False)
    if progress.get("lane") == "spike":
        return ["spike lane: keep-or-throw is always the user's call (spike.md §7); run it attended"]
    mode = (config.get("autonomy") or {}).get("mode", "conservative")
    gaps = mode_gaps(mode) + contract_gaps(contract)
    for phase in phases_to_run(progress, until):
        gaps += phase_gaps(phase, progress, config, mode)
    return gaps


def read_yaml(path, required):
    if not os.path.exists(path):
        if required:
            raise OSError(f"{path} not found")
        return None
    with open(path) as f:
        return yaml.safe_load(f) or {}


def mode_gaps(mode):
    if mode in ("moderate", "aggressive"):
        return []
    return [f"autonomy.mode is {mode}: every gate asks the user; set moderate or aggressive in .sdlc/config.yaml"]


def contract_gaps(contract):
    if contract is None:
        return ["no goal-contract.yaml: the arbiter rules every decision outside (bob-arbiter Inputs)"]
    gaps = [] if contract.get("goals") else ["goal-contract.yaml has no goals"]
    budgets = contract.get("budgets") or {}
    for name in BUDGETS:
        value = budgets.get(name)
        if not isinstance(value, (int, float)) or value <= 0:
            gaps.append(f"goal-contract.yaml budgets.{name} is not set: nothing caps the night's spend")
    return gaps


def phases_to_run(progress, until):
    """The phases from the first unfinished one through `until`, without eval-plan when the feature isn't AI."""
    phases = progress.get("phases") or {}
    ai_driven = (progress.get("feature_profile") or {}).get("ai_driven")
    started = [i for i, phase in enumerate(PIPELINE) if status(phases, phase) != "pending"]
    furthest = max(started, default=-1)
    remaining = []
    for index, phase in enumerate(PIPELINE[: PIPELINE.index(until) + 1]):
        if phase == "eval-plan" and ai_driven is False:
            continue
        # A phase with no entry before one already under way was never on this feature's route
        # (an older record with no prototype, say), so the run won't reach it.
        if phase not in phases and index < furthest:
            continue
        if status(phases, phase) not in FINISHED:
            remaining.append(phase)
    return remaining


def status(phases, phase):
    return (phases.get(phase) or {}).get("status", "pending")


def phase_gaps(phase, progress, config, mode):
    if phase == "prototype":
        return ["prototype: sign-off is never delegated (autonomy.md §4); finish or skip it first"]
    record = (progress.get("phases") or {}).get(phase) or {}
    gaps = []
    if phase in DEFERRABLE:
        policy = (config.get("phase_policy") or {}).get(phase, "ask")
        if mode == "moderate" and policy == "ask":
            gaps.append(f"{phase}: run, defer or skip would ask; set phase_policy.{phase} to run or defer")
        if record.get("status") == "deferred" or policy == "defer":
            return gaps  # a deferred phase gets its DoD when it runs (deferrable-phases.md)
    if not has_definition_of_done(phase, record, config):
        gaps.append(f"{phase}: no definition of done recorded; only the user can set one (autonomy.md §4)")
    if phase == "build":
        gaps += parallel_gaps(record, config)
    return gaps


def has_definition_of_done(phase, record, config):
    recorded = record.get("definition_of_done")
    if isinstance(recorded, dict) and recorded.get("waived") is True:
        return True
    if recorded:
        return True
    defaults = config.get("definition_of_done") or {}
    # Older configs call the build DoD implement: (config-schema.md).
    return bool(defaults.get(phase) or (phase == "build" and defaults.get("implement")))


def parallel_gaps(record, config):
    parallel = record.get("parallel") or {}
    configured = ((config.get("build") or {}).get("parallel") or {}).get("enabled", True)  # on by default
    enabled = parallel.get("enabled", configured)
    if not enabled:
        return []
    gaps = []
    if not isinstance(parallel.get("push_approved"), bool):
        gaps.append("build: the push question is unanswered; record build.parallel.push_approved (parallel-build.md §3)")
    if parallel.get("waves_approved") is not True:
        gaps.append("build: the waves aren't approved; record build.parallel.waves_approved (parallel-build.md §3)")
    return gaps
