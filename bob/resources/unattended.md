# Unattended Runs

An unattended run (overnight, or any headless run in `events.md` §2) stalls at the first gate nobody has answered. Then it sits idle until morning. So before one starts, the orchestrator runs the handoff check, and does not start the run until the check prints `ready`:

```bash
python3 scripts/bob-handoff.py --project <dir> --feature <slug> [--until <phase>]
```

`--until` names the last phase the run should finish (default `review`). The run always stops before `ship`, because pushing to `main` and opening the final PR stay with the user (`autonomy.md` §4).

## 1. What it checks

| Gate the run would reach | Answered when | Why it can't wait |
|---|---|---|
| Every gate, in conservative mode | `autonomy.mode` is moderate or aggressive | conservative asks the user at every gate |
| Every arbiter call | `goal-contract.yaml` exists with goals | with no contract, every verdict is outside |
| The night's spend | `budgets.tokens_per_feature` and `budgets.wall_clock_hours` are set | per-loop caps don't cap the whole run |
| Prototype sign-off | the prototype is completed or skipped | never delegated |
| Each remaining phase's definition of done | recorded in `progress.yaml`, waived, or a default in config `definition_of_done` | only the user sets one |
| Run, defer or skip a deferrable phase (moderate mode) | `phase_policy.<phase>` is `run` or `defer` | moderate asks when the policy is `ask` |
| Parallel build's push question | `build.parallel.push_approved` is true or false | asked once before the first wave |
| Parallel build's waves | `build.parallel.waves_approved: true` | approved at the build plan checkpoint |

A deferred phase needs no definition of done; it is collected when the phase runs. `eval-plan` counts unless `feature_profile.ai_driven` is `false`. The spike lane is refused, since keep-or-throw is always the user's call.

## 2. What it can't check

Some gates only show up during the run: a red verify accepted, a Critical or High security finding, an upstream edit, an arbiter **outside** verdict. Each one stops only its own task or phase, as the stop rules say (`parallel-build.md` §7), and is listed in the morning digest. The check also can't keep the machine awake or prevent a usage limit. Start the run where it can last the night.

**Done when** the check prints `ready`, and the run's start time, id and `--until` phase are recorded in `progress.yaml.unattended` (`started_at`, `run_id` as `YYYYMMDD-HHMM` of the start, `until`).

## 3. In the morning

When the run ends, write the night report (`night-report.md`): a one-screen brief on where the feature stands and what to decide, and the detail behind it. Record `unattended.ended_at` and `ended_because` first, so the report covers the run and nothing after it.
