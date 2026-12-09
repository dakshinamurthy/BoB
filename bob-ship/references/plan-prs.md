# Pull Request Planning

Produces `pr-plan.md` — a deterministic split of the feature branch's changes into reviewable PR slices that each fit a 30-minute review window. The plan is the input to Ship Step 3 (open PRs); it does NOT open any PRs itself.

## Inputs

Below, `pr_config` means the `pr:` block from `.sdlc/config.yaml` with defaults applied.

- `review-code.md` with verdict `Approve`, or `Request Changes` the user confirmed will be followed up after PRs open. A `Block` verdict stops this phase
- `tasks.md` (task IDs, blockers, and the **Files changed** the build phase recorded for each task) and the "Hand-off to PR Plan" hints in `review-code.md` (hints, not rules)
- From `progress.yaml`: `source_control.branch`, `source_control.repos` (only `action != skipped`), `stacks_in_scope`, and `phases.ship.issues.tasks` if Ship Step 2 already ran
- `.sdlc/config.yaml` `pr:` block, defaults applied: `max_loc_per_pr` 400, `max_files_per_pr` 8, `target_branch` = `conventions.base_branch` (`main`), `title_template` `"{summary} ({issues})"`, `draft_by_default` false
- Read-only `git` access to each repo (`git diff`, `git rev-parse`); this phase never pushes or creates branches

## Steps

Ship Step 1, after code review is approved. Read-only on the repos: this phase plans PRs, Ship Step 3 opens them.

### Step 1: Measure the diff

For each repo in `source_control.repos` with `action != skipped`, list the changed files and their size with read-only git: `git -C <R> diff --name-only` and `--numstat` between `origin/<target_branch>` and the repo's feature branch (LOC weight = additions + deletions). A repo with no changes produces no PRs.

**Done when** you have the changed files and their LOC weight for every non-skipped repo.

### Step 2: Tag each file

Give every file:

- **task**: the task whose **Files changed** in `tasks.md` lists it (recorded by the build phase). A file changed by several tasks goes to the earliest task in blocker order; a file no task lists is `misc`.
- **stack**: the in-scope stack whose `source_dirs` or `test_dir` holds it (longest matching prefix), or `unscoped` with a warning.
- **test cases**: the union of the `TC-` IDs of its task.

**Done when** every changed file has its repo, task and stack, or is marked `misc` or `unscoped`.

### Step 3: Group by repo and task

Each task is a vertical slice, so it's the natural PR: group files by (repo, task). A PR never mixes tasks or repos; an oversized task splits into several PRs of the same task.

**Done when** every file belongs to exactly one group.

### Step 4: Pack groups into size-limited PRs

Within each group, sort files by LOC (largest first, ties by name) and fill PRs greedily: start a new PR when adding a file would exceed `max_files_per_pr` or `max_loc_per_pr`. A single file over the LOC cap becomes its own PR with an `oversized_file: <path>` warning; never split a file. Number PRs `PR-01` onwards across the plan: repos by path, tasks in blocker order (`misc` last), then the packer's order.

**Done when** every PR is within the caps (except oversized-file PRs with their warning), PR IDs run from `PR-01` with no gaps, and sub-branch names (`<feature branch>/pr-NN`) are unique.

### Step 5: Record dependencies

A PR depends on another when its task is blocked by that PR's task in `tasks.md`, or when its files import files in that PR (detection rules in [references/plan-details.md](plan-details.md)). Record `depends_on: [PR-NN]`; don't reorder. Break any cycle by dropping the edge to the later-numbered PR and warn about it.

**Done when** every `depends_on` is recorded, and any cycle is a warning at the top of the plan, not buried in a row.

### Step 6: Write `pr-plan.md`

Use [templates/pr-plan.md](../templates/pr-plan.md) with the fields per PR listed in [references/plan-details.md](plan-details.md), a summary (totals, PRs per repo and per task, warnings) and the Merge Order diagram.

**Done when** the Merge Order diagram matches the dependencies; the union of every slice's files equals the diff (no duplicates, no omissions); every grouping suggested in `review-code.md`'s hand-off is accepted or rejected with a reason in Warnings; and the plan ends with Next Steps (Ship Step 2 references it, Ship Step 3 opens the PRs). Then tell the orchestrator: PR count, total LOC and files, repos covered and skipped (with reason), and the top three concerns (oversized, unscoped, cycles).

