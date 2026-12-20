---
name: bob
description: BoB, the feature builder - builds a new feature as a quick spike (prototype, thin build, keep or throw away) by default, or runs it from idea to verified, reviewed code (and optionally PRs), phase by phase, with the user's definition of done and approval at every step, and says which BoB skill to use for a single job. Use when the user says "start a feature", "run BoB", "resume the feature", or asks which BoB skill fits.
---

# BoB

BoB has two lanes. The **spike lane** (default for a new feature) prototypes, builds thinly in the app, and lets the user keep or throw the result away ([resources/spike.md](resources/spike.md)). The **full pipeline** below takes a feature from idea to a working, verified, reviewed MVP; it runs when the user asks for it or promotes a kept spike. This skill chains the phase skills, keeps `progress.yaml` as the auditable record of the run, and, when the user only wants one job done, points them at the right skill.

```mermaid
flowchart LR
    SP[spec] --> DS[design, with grill] --> SR[security] --> PL[plan]
    PL --> EP[eval-plan, AI only] --> BD[build, per task]
    PL --> BD
    BD --> V[verify] --> RV[review] --> SH[ship, optional]
```

*Caption: the phases in order; every arrow passes the user's definition of done and an approval gate.*

## Skills

| Phase | Skill | Use it on its own to… |
|-------|-------|-----------------------|
| prototype | `bob-prototype` | try a clickable HTML version and sign it off before any code |
| spec | `bob-spec` | turn an idea, doc or ticket into an MVP-scoped spec |
| design | `bob-design` | get a decision-complete technical design (it runs `bob-grill`) |
| security | `bob-security` | review a design for traditional and AI security risks |
| plan | `bob-plan` | map user flows, write a test plan, split work into tasks |
| eval-plan | `bob-eval` | plan, run or calibrate evals for an AI feature |
| build | `bob-build` | build one task test-first |
| verify | `bob-verify` | prove a build: CI green, app up, smoke flow passing |
| review | `bob-review` | independently review a branch's tests and code, or an open PR (PR mode) |
| ship | `bob-ship` | plan PRs, publish GitHub issues, open PRs |
| — | `bob-grill` | stress-test any plan by interview |
| — | `bob-explain` | understand code by being questioned on it |
| — | `bob-fix` | fix one reported bug in the codebase's own patterns, with no new side effects |
| — | `bob-status` | see where a project stands and what to do next, across every worktree and branch |
| — | `bob-merge` | resolve merge conflicts between branches, keeping both sides' intent |
| — | `bob-arbiter` | judge a delegated decision against the goal contract: inside, edge or outside |

Each skill's `manifest.json` is its contract: what it reads (`inputs`), writes (`outputs`), which phase it follows (`after`), which model runs it (`model`), whether it's AI-only, and where it runs (`runs`: a sandbox, one sandbox per task, or the main conversation). This skill reads those manifests; it holds no per-phase rules of its own.

## Setup

0. **Mode**: read `autonomy.mode` (conservative, moderate or aggressive; default conservative) and tell the user which gates it will answer for them ([resources/autonomy.md](resources/autonomy.md)). In moderate or aggressive mode, offer to collect every phase's definition of done now, since no mode can set one. Run `bob-status` and show its first next steps, so a return after a break starts from the whole project; then, if the feature has a `digest.md` newer than the last session, show it ([resources/events.md](resources/events.md) §3), then the latest night report's brief, if there is one newer ([resources/night-report.md](resources/night-report.md)).
1. **Project**: the cwd when it has `.sdlc/config.yaml`; otherwise create the config with the user from [resources/config-schema.md](resources/config-schema.md).
2. **BoB path**: `bob.module_path`; skills and templates resolve from there ([resources/paths.md](resources/paths.md)).
3. **Lane**: offer the spike lane as the default; run the full pipeline when the user asks for it or is promoting a kept spike. A spike follows [resources/spike.md](resources/spike.md) from here instead of the steps below.
4. **Session**: one feature per session, a new session at each phase of the full pipeline, and a hand-off at the first compaction; the feature folder is the hand-off ([resources/economy.md](resources/economy.md) §4).
5. **Feature**: ask what to build and keep the user's words verbatim.
6. **Feature folder**: create `<artifact_dir>/<feature-slug>/`, `progress.yaml`, and, when conversation capture is on (off by default), the per-phase logs ([resources/conversation-capture.md](resources/conversation-capture.md)).
7. **Stacks**: normalise `stack:` into `progress.yaml.stacks` ([resources/stacks.md](resources/stacks.md)).
8. **Resume**: continue from the first phase not `completed`. A phase whose back-propagation review never finished gets it first.

**Done when** the config, feature folder and stacks are recorded and the user knows which phase is next.

## Phase Loop

**Before `spec`, offer `prototype`**, recommending it for anything with a screen or a flow the user will click: a clickable HTML version they try and sign off in minutes, before any phase writes code ([../bob-prototype/SKILL.md](../bob-prototype/SKILL.md)). Skip it when they decline or the feature has nothing to click.

For each phase in order (skip `eval-plan` unless `feature_profile.ai_driven` is true). Core phases (`spec`, `design`, `plan`, `build`) always run; before a deferrable one (`security`, `eval-plan`, `verify`, `review`) ask whether to run it now, defer it until the basics are locked in, or skip it ([resources/deferrable-phases.md](resources/deferrable-phases.md)):

1. **Announce** the phase, its skill and model (from the manifest), and its outputs.
2. **Definition of done (blocking)**: the phase doesn't start until the user's DoD, or their explicit waiver, is in `progress.yaml.phases.<phase>.definition_of_done` (`templates/definition-of-done.md` §1). Never draft its items.
3. **Pre-flight**: run the orchestration that belongs between phases in [resources/preflight.md](resources/preflight.md): choosing the branch before `design`, creating it before `build`, and the delivery gates before `ship`.
4. **Run the skill** where its manifest says: in a fresh sandbox given exactly its declared `inputs`, the config, the matching knowledge-base entries and the user's DoD ([resources/sandboxes.md](resources/sandboxes.md)); or in the main conversation when it needs the user turn by turn (`design`, `verify`, `ship`). For an AI feature, pass `prompt.md` to every phase after `spec`.
5. **Present** the result, opening with its TL;DR, and estimate the cost ([resources/progress-and-costs.md](resources/progress-and-costs.md)).
6. **Check the DoD** item by item (met with evidence, not met, or for the user to check).
7. **Approve**: Approve / Request Changes / Skip / Stop; Approve only when every DoD item is met, confirmed or waived. In moderate or aggressive mode the orchestrator may answer this gate itself when the call is clear, and records why (`autonomy.md` §2–3).
8. **End of phase**: persist the outcome, ask whether this phase revealed changes to earlier artifacts (proposed as diffs, never applied silently), mark affected phases stale if the user agrees, and agree the next phase's plan with the user at a plan checkpoint in chat, collecting its DoD ([resources/end-of-phase.md](resources/end-of-phase.md)). `security` and `review` also follow [resources/review-phases.md](resources/review-phases.md).

**Done when** the phase is `completed` or `skipped` with its DoD result, approval and back-propagation decision recorded, and the next phase's plan is confirmed.

## Build, Verify and Evals

`build` runs one task at a time, each in a fresh sandbox holding only that task's context. Parallel build is on by default (unless `build.parallel.enabled: false`, or the user says no at the build plan checkpoint), and then it instead runs `tasks.md`'s waves: one sub-agent per task, each in its own worktree and branch. Task PRs merge one at a time into the feature branch, and a single PR goes to `main` ([resources/parallel-build.md](resources/parallel-build.md)). Follow-on work runs as sub-agents, not sessions. A sub-agent can't spawn one itself, so it hands the work back as a `TASK_REQUEST:` brief, and this skill spawns a fresh sub-agent for it ([resources/task-requests.md](resources/task-requests.md)). Steps 4–6 below still apply, with verify also run after each wave. Serial build:

1. **Next task**: the lowest-numbered `pending` task whose blockers are all `done` (or one the user picks from that frontier); record it as `phases.build.current_task`.
2. **Run `bob-build`** for it. The DoD the user set for `build` applies to every task.
3. **Per-task gate**: show the task report with each DoD item; Approve, Request changes (re-run with the feedback) or Stop. The mode decides who answers (`autonomy.md`). On Approve record the task and suggest committing the slice. A task left `incomplete` stays `in_progress`; the user chooses to re-run, edit upstream, or stop, and tasks it blocks wait.
4. **AI features**: after the harness task's baseline run, calibrate the judge with `bob-eval` before trusting its scores; later AI tasks show their eval results and any `prompt.md` change at the gate. When every task is done, run the holdout once; its release gate must pass or the user accepts the gap (`progress.yaml.evals.release_decision`).
5. **Trace test**: when every task is done, trace the main user action per `templates/readable-code.md` §3. A failure re-opens the task that owns the longest detour, unless the user accepts it with a reason.
6. **Verify** (unless deferred or skipped): run `bob-verify` when the tasks are done (and after each task when `verify.per_task: true`). `build` completes only on a run where CI, launch and smoke flow are all green, or the user explicitly accepts a red gate. A red gate re-opens the task that owns it.

**Done when** every task is `done`, the eval release gate (AI features) and the verification gates are passed, explicitly accepted, or deferred by the user, the end-of-phase protocol ran once for `build`, and any deferred phases were offered again (`deferrable-phases.md` §3).

## Where the Details Live

| Read | When |
|------|------|
| [resources/spike.md](resources/spike.md) | Starting a new feature (default lane), keep-or-throw, promotion |
| [resources/economy.md](resources/economy.md) | Every run: tests, evidence, build targets, short sessions |
| [resources/autonomy.md](resources/autonomy.md) | At setup, and at every gate when the mode isn't conservative |
| [resources/task-requests.md](resources/task-requests.md) | When a sub-agent's result has a `TASK_REQUEST:` line, or a sub-agent finds follow-on work |
| [resources/unattended.md](resources/unattended.md) | Before starting any unattended or overnight run: the handoff check |
| [resources/night-report.md](resources/night-report.md) | After an unattended run, and at the start of the next session: the brief on where the feature stands and what to decide, and the detail behind it |
| [resources/loops.md](resources/loops.md) | When CI, verify, a review or a design change triggers work and the mode isn't conservative |
| [resources/retro.md](resources/retro.md) | When an iteration ends (merged, kept or thrown away), before the next starts |
| [resources/metrics.md](resources/metrics.md) | When a phase starts or ends, a gate is asked or answered, a session starts on a feature, or a bug escapes |
| [resources/dashboard.md](resources/dashboard.md) | At the end of each iteration, and whenever someone asks how a project is going |
| [resources/monitor.md](resources/monitor.md) | When the user wants to watch features live or act on them from a page |
| [resources/events.md](resources/events.md) | Headless runs, writing an event, and showing the digest at the start of a session |
| [resources/deferrable-phases.md](resources/deferrable-phases.md) | Before `security`, `eval-plan`, `verify` or `review`; after `build`; before `ship` |
| [resources/guard.md](resources/guard.md) | After each task's checks, in the merge queue, and before `review`: bypass and drift flags |
| [resources/parallel-build.md](resources/parallel-build.md) | At every build plan checkpoint, unless parallel build is turned off, and throughout a parallel `build` |
| [resources/preflight.md](resources/preflight.md) | Before `design`, `build` and `ship` |
| [resources/sandboxes.md](resources/sandboxes.md) | Packaging a sandbox prompt |
| [resources/end-of-phase.md](resources/end-of-phase.md) | After every approval |
| [resources/review-phases.md](resources/review-phases.md) | Running `security` or `review` |
| [resources/source-control.md](resources/source-control.md) | Choosing and creating the feature branch |
| [resources/stacks.md](resources/stacks.md) | Setup, and whenever a phase needs the in-scope stacks |
| [resources/knowledge-base.md](resources/knowledge-base.md) | Before each sandbox, when a knowledge base is configured |
| [resources/conversation-capture.md](resources/conversation-capture.md) | Only when `conversation_capture.enabled` is true: setup, and whenever logging an exchange |
| [resources/progress-and-costs.md](resources/progress-and-costs.md) | Writing `progress.yaml` or cost estimates |
| [resources/platforms.md](resources/platforms.md) | Choosing tools on Claude Code or Codex, and installing the skills |
| [resources/paths.md](resources/paths.md) | Resolving where a file lives |
| [resources/config-schema.md](resources/config-schema.md) | Creating or validating `.sdlc/config.yaml` |

## Completion

The pipeline is complete when `review` is approved and no phase is `deferred`. `ship` is optional; the user can run it later, and it asks before shipping without `security` or `review` (`deferrable-phases.md` §4).

Close with a summary:
1. The status of each phase and the artifact folder
2. Verification: CI, launch and smoke-flow results from the latest `verify/` run
3. GitHub issues (when `ship` published them): the feature issue and the number of task issues
4. PRs (when `ship` ran): planned, opened, skipped and failed, with a link to `pr-sync.md`
5. Token cost per phase and in total (`resources/progress-and-costs.md`)
6. Elapsed time from start to finish
