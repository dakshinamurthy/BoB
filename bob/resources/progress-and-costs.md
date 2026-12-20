# `progress.yaml` and costs

Part of the orchestrator; steps named here without a file are in `../SKILL.md`.

Each feature folder has one `progress.yaml`. It's the run's memory: what has finished, what each phase read and wrote, the branches, the PRs, and what it all cost. A new session resumes from it, so write to it as each thing happens, not at the end.

## The file

Create it at Setup:

```yaml
feature: {feature-slug}
created: {timestamp}

feature_profile:            # filled in after spec
  ai_driven: null           # true or false, from the spec's §10
  ai_surface: null          # the AI Surface Kind, or null
  prompt_artifact: null     # path to prompt.md, or null
  security_callouts: 0      # number of SC-NNN rows in the spec's §11c

stacks:                     # from stack: in the config, always as two lists (stacks.md)
  backends: []              # each: { name, language, framework, test_framework, source_dirs[], test_dir }
  frontends: []
stacks_in_scope: []         # set by design; empty means every stack

source_control:             # source-control.md
  branch: null              # chosen in Stage 1, before design
  base_branch: null         # conventions.base_branch, default main
  determined_at: null
  created_at: null          # when the first repository was branched
  repos: {}                 # one entry per repository from Stage 2, each with its stacks: [...]

pr:                         # set when ship (plan PRs) starts
  resolved_config: null     # the config's pr: block with defaults filled in
pr_plan:                    # set by ship (plan PRs)
  artifact: null            # pr-plan.md
  generated_at: null
  prs: []                   # one entry per planned PR (bob-ship/references/plan-prs.md, Step 6)

verify:                     # set by bob-verify after each build run
  latest_run: null          # run ID; details in verify/<run-id>/report.md
  ci: null                  # green | red | no_ci, with the run URL
  app_up: null              # true | false
  smoke: null               # pass | fail (step N)
  verified: false           # true only when CI, app and smoke are green in the same run
  accepted_red: null        # the user's own words, when they accept a red result

evals:                      # AI features only; details in evals/eval-report.md
  plan: null                # evals/eval-plan.md once approved
  baseline_run: null
  latest_run: null
  judge_trusted: {}         # criterion -> true | false, from the latest calibration
  release_decision: null    # pass | accepted_gap (with the user's reason, in their words)

pr_sync:                    # set by ship (open PRs)
  status: pending           # pending | in_progress | completed | completed_with_failures | failed | skipped
  prs: []                   # one entry per opened PR (bob-ship/references/open-prs.md, Step 5)

phases:
  spec: { status: pending, artifact: feature-spec.md, conversation_artifact: conversation-spec.md, back_propagation: { reviewed: false, upstream_edits: [], drift_notes: [] } }
  design: { status: pending, artifact: technical-design.md, grill: { status: pending, rounds: 0, decisions: 0, skip_reason: null }, conversation_artifact: conversation-design.md, back_propagation: { reviewed: false, upstream_edits: [], drift_notes: [] } }
  security: { status: pending, artifact: security-review.md, conversation_artifact: conversation-security.md, callouts_resolved: 0, back_propagation: { reviewed: false, upstream_edits: [], drift_notes: [] } }
  plan: { status: pending, artifacts: [user-flows.md, test-plan.md, tasks.md], conversation_artifact: conversation-plan.md, back_propagation: { reviewed: false, upstream_edits: [], drift_notes: [] } }
  eval-plan: { status: pending, artifact: evals/eval-plan.md, conversation_artifact: conversation-eval-plan.md, back_propagation: { reviewed: false, upstream_edits: [], drift_notes: [] } }   # skipped when ai_driven is false
  build: { status: pending, artifact: null, conversation_artifact: conversation-build.md, current_task: null, tasks: {}, parallel: null, back_propagation: { reviewed: false, upstream_edits: [], drift_notes: [] } }
  verify: { status: pending, artifact: verify/, conversation_artifact: conversation-verify.md }
  review: { status: pending, artifact: review-code.md, conversation_artifact: conversation-review.md, back_propagation: { reviewed: false, upstream_edits: [], drift_notes: [] } }
  ship: { status: pending, artifacts: [pr-plan.md, issue-sync.md, pr-sync.md], conversation_artifact: conversation-ship.md, issues: { parent: null, tasks: {} } }   # optional
```

Notes on particular keys:

- **`conversation_artifact`**: leave the key out entirely when `conversation_capture.enabled` is false. Don't set it to `null`; its absence is how a run shows capture was off.
- **`phases.build.parallel`**: `null` for a serial build; a parallel build fills it in (`parallel-build.md` §9).
- **`autonomy_log`** and **`loops`** sit at the top level beside `phases` when they're used. `autonomy_log` is a list with one entry per delegated decision, in the shape `bob-arbiter/SKILL.md` Step 4 gives; set `answered: <timestamp>` once the user decides an `outside` verdict. `loops` maps each loop's ID to its record (`loops.md` §4). `task_requests` lists each brief a sub-agent handed back, with its path, branch, depth and status (`pending`, `running`, `done`, `outside`) (`task-requests.md` §2). `unattended` holds the latest unattended run's `started_at` and `until` phase (`unattended.md`).

## After particular phases

- **After spec**, fill in `feature_profile`: `ai_driven` from the spec's §10 verdict, `ai_surface` from its AI Surface Kind, `prompt_artifact` as the path to `prompt.md` (both `null` when not AI-driven), and `security_callouts` as the number of `SC-NNN` rows in §11c.
- **After security**, set `phases.security.callouts_resolved` to how many of the spec's callouts the review's findings resolved.

## Back-propagation

Each phase's `back_propagation` block is filled in by Step B of `end-of-phase.md`:

```yaml
back_propagation:
  reviewed: true                    # once the user has answered
  upstream_edits:                   # when they chose Y
    - artifact: feature-spec.md
      summary: "Add the 50-per-import limit found during design"
      applied_at: 2026-11-02T10:15:00Z
      stale_phases: [plan]          # the phases the user marked stale
  drift_notes:                      # when they chose D
    - "Design caches imports in memory; the spec says nothing on it. Left for later, per the user."
```

When a phase marked `stale_review_needed` runs again, run its sandbox with the updated artifact and reset that phase's own `back_propagation` block.

## Artifact versions

Each phase must build on the approved version of what came before, not a draft and not a copy edited since. `progress.yaml` pins them:

```yaml
phases:
  spec:
    artifact_versions:              # written on Approve, one entry per file the phase wrote
      feature-spec.md: 9c41e2…      # sha256 of the content
  design:
    inputs_read:                    # written when the phase starts, one entry per input
      feature-spec.md: 9c41e2…
```

1. **Pin on approval.** When the user approves a phase, record the hash of each file it wrote in `artifact_versions`. An edit applied through back-propagation pins the edited file again.
2. **Check before each phase.** Hash each input and compare it with its pin. If they differ, don't start the phase: tell the user which file changed since it was approved, show the change if version control has it, and ask whether to **[R] re-approve** it (pin it again, then mark the phases that read it stale) or **[U] undo** it. Never give a phase an unpinned version.
3. **Record what was read.** Save the hashes the phase was given as `inputs_read`. A finished phase whose `inputs_read` no longer matches the current pins is stale, and the next plan checkpoint lists it.

The config, conversation logs, and source and test files aren't pinned.

## Costs

After each phase, estimate what it cost and record it under the phase:

```yaml
phases:
  design:
    status: completed
    artifact: technical-design.md
    tokens:
      input: 14000          # roughly, the tokens of everything the phase read
      output: 9000          # roughly, the tokens of what it wrote
      model: <model id>
      estimated_cost: $0.31 # input and output tokens at that model's prices
```

Price each phase at the model it actually ran on: the one its manifest names (`thinking`, `generation` or `review`). These are estimates from the size of what was read and written, not billing figures; say so when you show them. For an unattended run, the night report measures the real cost from the session logs instead (night-report.md §2).

When the pipeline finishes, show a table of every phase with its model, input and output tokens and estimated cost, and the totals, so the team can see what building the feature this way cost.
