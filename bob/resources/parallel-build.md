# Parallel Build

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

`build` normally runs one task at a time. With parallel build on, the orchestrator starts one sub-agent per ready task. Each sub-agent works in its own worktree and branch, verifies its task, and opens a PR into the **feature branch**. The orchestrator merges those PRs one at a time. The feature branch reaches `main` through a single PR, and only with the user's sign-off.

Why the feature branch and not `main`: `main` keeps moving while tasks run. If outside changes come in at one place, at known points, conflicts are found early and stay small. It also keeps one feature per branch, so the feature can be kept or thrown away whole.

```mermaid
flowchart LR
    P[tasks.md: blockers + footprints] --> W[waves]
    W --> S[sync main into feature branch]
    S --> A1[agent T-002] & A2[agent T-003] & A3[agent T-005]
    A1 & A2 & A3 --> Q[merge queue into feature branch]
    Q --> V[wave verify] --> S
    V -->|last wave| F[final PR to main, user signs off]
```

*Caption: each wave syncs main, builds its tasks side by side, merges them one at a time, and verifies the combined branch.*

## 1. Scope

**In:** waves worked out from blockers and footprints; contract tasks that land alone first; one worktree, branch and sub-agent per task; a merge queue run by BoB into the feature branch; syncing `main` at set points; verifying each wave; retries and stopping through the existing loop budgets; recording everything in `progress.yaml`.

**Out:** stacked task branches (a task never starts from another task's unmerged branch); merging task PRs straight into `main`; GitHub's own merge queue; running more than one feature at a time; running in parallel in the spike lane (a spike is one thin build).

**Done for this lane when** a feature's tasks are built in waves, merged one at a time into the feature branch with the full suite green after each merge, every wave is verified on the combined branch, and one PR to `main` waits for the user.

## 2. When it runs

- Full pipeline only. On by default. A project turns it off with `build.parallel.enabled: false` in `.sdlc/config.yaml` (`config-schema.md`), or the user says no at the `build` plan checkpoint. Then tasks are built one at a time.
- Needs `tasks.md` with a **Footprint** and a **Wave** for every task (`bob-plan/references/tasks.md` Step 5). An older `tasks.md` without them is built one task at a time. Offer to re-run that step to add them.
- Needs sub-agents and git worktrees. Where the platform has no sub-agents (`platforms.md`), build the waves one task at a time, in wave order, and say so.
- When only one task is ready, the wave has a single agent. Nothing else changes.

## 3. Before the first wave

1. Create the feature branch as usual (`source-control.md` Stage 2). It is the **integration branch**: every task PR targets it.
2. Ask once, for the whole build: may BoB push task branches and the feature branch, and open task PRs into the feature branch? Record the answer in `progress.yaml.build.parallel.push_approved`. With no, or no `pr:` block, task branches merge into the feature branch locally, with the same queue rules (§6).
3. Show the waves: which tasks run together, the contract tasks that run alone, and the concurrency cap (`max_agents`, default 3). Ask for approval at the build plan checkpoint, and record it as `progress.yaml.build.parallel.waves_approved: true`.

**Done when** the feature branch exists, the push answer is recorded and the user approved the waves.

## 4. Each wave: sync `main` first

Before a wave starts, bring `main` into the feature branch with `bob-merge`. Target: the feature branch. Source: `origin/<base_branch>`. Run the full test suite afterwards. Red, or a conflict that needs a product decision, stops the run and goes to the user. No task branch is cut from a feature branch that hasn't been synced and isn't green.

Sync again before the final PR (§8). Don't sync in the middle of a wave: task branches cut at the wave start would drift away from the feature branch.

**Done when** the feature branch contains the latest `main` and the full suite is green on it.

## 5. Each wave: one agent per task

For each task in the wave, at most `max_agents` at once. When the wave is bigger, the rest start as slots free up:

1. **Worktree and branch.** `git worktree add <build.parallel.worktrees_dir>/<feature-slug>-T-NNN -b <feature-branch>--T-NNN <feature-branch>`. The `--T-NNN` suffix keeps task branches next to their feature branch and easy to clean up.
2. **Sub-agent.** Package it as for any `build` sandbox (`sandboxes.md`), and add:
   - its own conversation log, `conversation-build-T-NNN.md`, since agents run at the same time (`conversation-capture.md`);
   - the worktree path, which is the only place it may write;
   - the task's footprint. Touching a file outside it is a "stop and report", not a judgement call, because another agent may own that file;
   - that it commits on its task branch, unlike a serial build (`bob-build` Rules);
   - that it runs the task checks in §5.1 before reporting.
3. **Report.** The agent reports as `bob-build` Step 7 does, plus its branch head SHA and the verify result. A task that ends `incomplete` doesn't enter the queue (§7).

### 5.1 Task verify

In the worktree: the affected tests, lint and type check for each stack touched (`economy.md` §1). The full suite runs in the merge queue (§6), after the rebase, so the agent doesn't run it too. When `push_approved` is set, the agent pushes its branch and opens the task PR into the feature branch (title `T-NNN: <title>`, body: what it delivers, linked test cases, checks run). It doesn't merge it.

**Done when** every task in the wave is either in the queue with green checks or stopped with a reason.

## 6. The merge queue

The orchestrator merges task branches into the feature branch **one at a time**, in task-ID order within the wave. For each one:

1. **Rebase onto the tip.** Bring the task branch up to the feature branch's current head. The agent's worktree is safe to rewrite because no one else uses it. On a conflict, run `bob-merge` (target: task branch, source: feature branch). A conflict between two tasks in the same wave means their footprints overlapped. Record it in `progress.yaml` so `plan` can learn from it.
2. **Guard.** Run `bob-guard.py` on the rebased branch against the feature branch, with the task's footprint (`guard.md`). A flag sends the task back or to the user; it never merges.
3. **Full suite.** Run the whole test suite on the rebased branch, not just the task's tests. Two branches can each be green and still break each other: a renamed function, a duplicate migration number, the same route added twice.
4. **Gate.** In conservative mode, show the task report and ask Approve / Request changes / Stop, exactly as the serial per-task gate does. In moderate or aggressive mode, ask `bob-arbiter` and answer the gate when it says inside (`autonomy.md`).
5. **Merge.** On approval and green, merge it into the feature branch with `--no-ff`, so each task stays one revertible commit. If there is a PR, merge that PR instead. Mark the task `done`, remove its worktree and delete its task branch.
6. **Next.** The next task in the queue starts again at step 1, on the new tip.

Red after rebase sends the task back to its agent with the failing output. That counts as one attempt (§7).

**Done when** every green task in the wave is merged into the feature branch and its worktree is removed.

## 7. Failures and attempts

- A failed task (incomplete build, red verify, red in the queue) gets a new agent in the same worktree, with the failure attached. Attempts count against `budgets.attempts_per_loop` in the goal contract, default 2, the same budget as `loops.md` §3.
- When the attempts run out, the task stays `in_progress` and goes to the user: retry, edit the task or split it, or stop. Tasks that depend on it wait. Tasks in the same wave carry on.
- A task that needs to touch a file outside its footprint stops. The orchestrator moves it to a later wave, so it runs after whichever task owns that file. In moderate or aggressive mode, `bob-arbiter` judges the move, and outside goes to the user.
- Git work follows `source-control.md` (Safe git work). In particular, never force-push the feature branch, and never resolve a conflict in it by dropping a merged task's changes.

## 8. After each wave, and at the end

- **Wave verify.** Run `bob-verify` on the feature branch: CI, launch and smoke flow, as configured. Red re-opens the task that owns the failure (`loops.md` §1 when the mode allows). The next wave doesn't start until the feature branch is green.
- **Final PR.** When every wave is merged: sync `main` once more (§4), run the build's trace test and `bob-verify`, then hand over to `review` as usual. The feature branch reaches `main` through one PR (`ship`, or the user's own PR), and only with the user's sign-off. Parallel build never merges into `main`.

## 9. Record

In `progress.yaml.phases.build`, beside `tasks` (`progress-and-costs.md`):

```yaml
parallel:
  enabled: true
  max_agents: 3
  push_approved: true
  waves_approved: true
  waves:
    - id: 1
      tasks: [T-001]              # contract or tracer task, alone
      synced_main_at: <sha>
      status: merged              # pending | running | merging | verifying | merged | stopped
    - id: 2
      tasks: [T-002, T-003, T-005]
      synced_main_at: <sha>
      agents:
        T-002: {branch: feature/notes--T-002, worktree: <path>, attempts: 1, head: <sha>, pr: 41, result: merged}
        T-003: {branch: feature/notes--T-003, worktree: <path>, attempts: 2, head: <sha>, pr: 42, result: merged}
        T-005: {branch: feature/notes--T-005, worktree: <path>, attempts: 2, result: escalated, reason: "verify red twice: TC-019"}
      footprint_clashes: []       # tasks in this wave that conflicted in the queue
      verify_run: verify/<run-id>
      status: stopped
```

On resume, the orchestrator reads this block. It leaves merged tasks alone, reuses worktrees that still exist, and restarts the queue from the first task not merged.
