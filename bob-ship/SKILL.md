---
name: bob-ship
description: Delivers a reviewed feature to GitHub - splits the change into small PRs, optionally publishes the tasks as GitHub issues, then opens the PRs so each closes its issues. User-invoked, because it pushes branches and opens PRs.
disable-model-invocation: true
---

# Ship

Takes a feature whose code review is approved and delivers it on GitHub, in three stages. Every stage is optional and can run later from `progress.yaml`; the pipeline is complete without them. Nothing is pushed or opened without the user's go-ahead.

```mermaid
flowchart LR
    R[Review approved] --> P[1 Plan PRs] --> I[2 Publish issues, optional] --> O[3 Open PRs]
    P -. skip .-> O
```

*Caption: the delivery stages; issues are optional, and opening PRs needs a PR plan.*

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base.

## Inputs

- `review-code.md` (verdict `Approve`, or `Request Changes` the user agreed to follow up after PRs open; `Block` stops this skill)
- `tasks.md` (with each task's **Files changed**), `test-plan.md`, `feature-spec.md` TL;DR
- From `progress.yaml`: `source_control.branch` and `source_control.repos`, `stacks_in_scope`
- `.sdlc/config.yaml`: the `pr:` block (defaults applied) and the optional `github:` block
- GitHub access through the `gh` CLI, signed in

Each stage file lists exactly what it reads.

## Steps

### Step 1: Plan the PRs

Follow [references/plan-prs.md](references/plan-prs.md) to split the feature branch's diff into small PRs, grouped by repo and task, and write `pr-plan.md`. Read-only on the repos.

**Done when** `pr-plan.md` is written and approved by the user, with every changed file in exactly one PR.

### Step 2: Publish the tasks as GitHub issues (optional)

Ask whether to publish the tasks as issues now, later or not at all. If now, follow [references/issues.md](references/issues.md) and write `issue-sync.md`.

**Done when** the user declined (recorded as `skipped`), or every task has an issue and `progress.yaml.phases.ship.issues.tasks` maps each `T-NNN` to its number.

### Step 3: Open the PRs

Follow [references/open-prs.md](references/open-prs.md): pre-flight checks, then for each PR in dependency order, render and confirm it with the user, push its branch and open it (with `Closes #N` for its task issues when Step 2 ran). Write `pr-sync.md`.

**Done when** every planned PR is open, skipped by the user, or recorded as failed with its error and recovery, and `pr-sync.md` matches GitHub.
