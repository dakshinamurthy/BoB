# Between phases

Part of the orchestrator; steps named here without a file are in `../SKILL.md`.

After every phase is approved, three things happen in order: **A**, save what the phase produced; **B**, ask whether it changes anything earlier; **C**, agree the next phase's plan. `ship` (open PRs) is the last phase, so it gets A and B but not C; its B looks only at `tasks.md`, for slices that failed because of how the work was split.

Two rules hold throughout. Earlier artifacts are never changed without the user's yes. The next phase never starts without the user confirming its plan.

### Step A. Save the outcome

Write the phase's result to `progress.yaml`:

```yaml
phases:
  <phase>:
    status: completed                       # or skipped
    artifact: <path>
    completed_at: <ISO timestamp>
    tokens: { ... }                         # from the phase loop
    definition_of_done: { ... }             # the user's DoD and its result (templates/definition-of-done.md)
    artifact_versions: { <file>: <sha256> } # pinned on Approve (progress-and-costs.md, Artifact Versions)
```

With conversation capture on, end Step A by adding a `phase_end` entry to `conversation-<phase>.md`. It's always the last entry for that run of the phase:

```
Status: <completed | skipped | stale_review_needed>.
Artefact: <path or N/A> (<lines> lines).
Tokens: input <N>, output <N>. Model: <id>. Est cost: $<X.XX>.
```

For a skipped phase, leave out the tokens line.

### Step B. Does this change anything earlier?

Skip this after `spec`, which has nothing before it. After every other phase, ask the user, even when the phase looks like a clean follow-on. In moderate or aggressive mode the orchestrator may answer **N** itself, but only when the phase's report raised no question about the spec, design or ADRs; every other answer, and every edit, is the user's (`autonomy.md` §4).

"Earlier" means every artifact a previous phase wrote (the order is in `../SKILL.md`). What each phase most often turns up:

| After | Look for |
|---|---|
| `design` | Limits, non-functional needs or scope the spec doesn't state. |
| `security` | Mitigations that belong in the spec's §11 as callout resolutions, or in the design as binding constraints; for AI features, prompt changes for `prompt.md`. |
| `plan` (flows) | Error states and branches the spec never listed. |
| `plan` (test plan) | Edge cases the spec or design assumed away. |
| `plan` (tasks) | Risks, dependencies or ordering the design skipped over. |
| `eval-plan` | Quality bars the spec never set; gaps in the output contract in `prompt.md` or the design. |
| `build` | Contracts in the design that don't hold up once tested, libraries that don't work the way the design assumed, tasks that were split or ordered wrongly. |
| `review` | Contradictions with the design or spec that the code exposed. |
| `ship` (plan PRs) | A file that belongs to a different task than `tasks.md` says, or two tasks that should have been one. Usually `tasks.md`, rarely the design. |

Ask it like this:

```
<phase> is done. Before moving on: does anything from it mean an earlier document should change?
  - feature-spec.md
  - technical-design.md
  - <other earlier artifacts>
  - prompt.md (AI features only)

  [N] No, carry on.
  [Y] Yes, I'll list the changes.
  [D] Not now: note it as known drift and carry on.
  [V] Show me what changed in <phase>'s artifact first.
```

With conversation capture on, every answer is logged as a `back_prop_decision` entry (`Decision: N`, `Y`, `D` or `V`) before acting on it.

- **N**: record `back_propagation.reviewed: true, decisions: []` and go to Step C.
- **Y**: the user lists the changes, or asks the agent to propose them. Show each as a diff and apply it only once the user approves that file. Then:
  1. Record each edit under `back_propagation.upstream_edits`. With conversation capture on, add a `back_prop_edit` entry per edit: the file, what changed and any `stale_phases:` from step 3.
  2. Find every completed phase that reads an edited file (`context.md` lists each phase's inputs).
  3. Ask once:

     ```
     These finished phases used the old <artifact>:
       - <phase>   (reads <files>)
       - <phase>   (reads <files>)

       [A] Mark them all stale, to redo when we get to them.
       [S] Mark some of them; I'll choose.
       [N] Leave them as they are and accept the difference.
     ```

     Set `status: stale_review_needed` on the phases the user picks, leave the rest `completed`, and list the picked ones under `stale_phases:` in that edit's entry.
  4. When a stale phase runs again, Step A sets it back to `completed`.
- **D**: add a one-line note to `back_propagation.drift_notes` and carry on. Drift notes are shown to the user again when the pipeline finishes. With conversation capture on, add the same line as a `drift_note` entry.
- **V**: show the diff (or a summary when there's no earlier version), then ask again with N, Y or D. Both answers stay in the log as separate `back_prop_decision` entries, which shows the user looked first.

A design never rewrites product requirements on its own: changes flowing back from the design to the spec are always proposals.

### Step C. Agree the next phase's plan

Stop and agree the next phase with the user in chat. Change no files and start nothing until they confirm. In moderate or aggressive mode the orchestrator may confirm the plan itself when the next phase's definition of done is already recorded (`autonomy.md`). This works the same in any agent; it doesn't depend on an editor's plan mode.

1. Say the phase just finished, and the next one is waiting on them.
2. Lay out the plan:
   - **Phase** and **skill** (`bob-<phase>`, with the path to its `SKILL.md`).
   - **Model**: `models.thinking`, `models.generation` or `models.review`.
   - **Inputs**: the files the sandbox gets, from the skill manifest's `inputs`.
   - **Output**: the file it writes, and where.
   - **How it ends**: the usual Approve / Request Changes / Skip / Stop.
   - **Run, defer or skip**, for deferrable phases only: ask this first (`deferrable-phases.md` §1). On defer or skip, record it and plan the phase after instead.
   - **Definition of done**: what must be true for the user to accept this phase (`templates/definition-of-done.md` §1). Offer the team default from `definition_of_done.<phase>` in config, if there is one, to accept or edit, and save the user's answer in `progress.yaml.phases.<next-phase>.definition_of_done`. The plan isn't confirmed until this is.
   - **Stale phases**: any marked `stale_review_needed`, and whether to redo them now or carry on in order.
   - **Branches**, before `design` and before `build` only (`source-control.md`):
     - Before `design`: the proposed branch name, base branch and repositories. The user can change any of them.
     - Before `build`: if config has no `verify.launch.command` (with its ready check and base URL), ask the user for it now and save it with their approval; verification needs it, and BoB never writes one itself. Show the branch name, base and repositories, and say that the next step runs `git fetch` and `git checkout -b` in each. This is the last point to back out before any repository changes.
3. The user confirms, asks for changes (adjust and show the plan again) or stops (resume later from `progress.yaml`).
4. If the agreed plan changes what the next phase reads or the order of phases ("redo the flows first"), update `progress.yaml` to match.
5. On confirmation, start the next phase at step 1 of the phase loop.

With conversation capture on, record the discussion as a `plan_mode` entry in the **next** phase's `conversation-<next-phase>.md`, before its `phase_start`: what the user reviewed, whether they confirmed it as is, changed it or reordered phases, and any change to the phase's inputs. Free-text guidance the user gave for the next phase can go just before it as a `user_input` entry.

### Resuming

If a later session finds the last completed phase with `back_propagation.reviewed` false or unset, run Step B for it before anything else; quitting doesn't skip it. Step C runs on every resume that has a next phase.

## Stale phases

A phase is stale when something it read has changed since. That happens two ways:

- **After an approved edit in Step B**: the user marks the phases that read the edited file.
- **On its own**: a phase's recorded `inputs_read` hash no longer matches the producing phase's current `artifact_versions` (`progress-and-costs.md`, Artifact Versions). The plan checkpoint lists these alongside the marked ones.

A phase's `status` in `progress.yaml` is one of:

- **`completed`**: it ran, and nothing it reads has changed since, or the user accepted the change.
- **`stale_review_needed`**: something it reads changed. The user is asked about it before the next phase runs; running it again sets it back to `completed`.
- **`pending`**, **`in_progress`** or **`skipped`**: not affected by any of this.

Conversation logs, `.sdlc/config.yaml` and the source and test folders never make a phase stale. BoB doesn't notice edits made outside it; if the user says they edited an artifact by hand, treat that as a **Y** in Step B and do steps 2 and 3 for it.

BoB never reruns a stale phase on its own. It lists them, and the user decides.
