# PR plan: <Feature Name>

> Written to `templates/doc-standard.md` in BoB: a reviewer can read it in 15–20 minutes, summary first.

## TL;DR

- *How many PRs, and the order they merge in.*
- *Which PR carries the most risk, and why.*
- *Anything that couldn't fit the size limit.*

> Feature: *<feature-slug>*
> Feature branch: *<source_control.branch>*
> PRs target: *<pr_config.target_branch>*
> Size limit per PR: *at most <pr_config.max_loc_per_pr> changed lines and <pr_config.max_files_per_pr> files*
> Written: *<ISO timestamp>*

## At a glance

| | |
|:--|:--|
| **PRs** | *<n>* |
| **Files changed** | *<n>* |
| **Lines changed** | *<n>* |
| **Repositories** | *<n>* |
| **Tasks** | *<T-NNN list>* |

| Repository | PRs | Files | Lines |
|---|---|---|---|
| *`/abs/path/to/repo`* | *<n>* | *<n>* | *<n>* |

| Task | PRs | Files | Lines |
|---|---|---|---|
| *T-001* | *<n>* | *<n>* | *<n>* |

### Warnings

*One line per warning from the planner; leave the section empty when there are none. The kinds are:*
*`oversized-file` (one file is over the line limit, so it gets a PR of its own),*
*`unscoped-file` (a changed file belongs to no stack in `stacks_in_scope`),*
*`cycle-broken` (PRs depended on each other in a loop and the planner removed one link),*
*`reviewer-hint-rejected` (`review-code.md` suggested a grouping the planner didn't follow, and why).*

- *e.g. `oversized-file`: `server/migrations/0042_add_reminders.sql` has 512 changed lines, over the 400 limit; it's PR-04 on its own.*

---

## Merge order

```mermaid
graph LR
    PR01[PR-01 short title] --> PR02[PR-02 short title]
    PR01 --> PR03[PR-03 short title]
```

*An arrow means "merge after". The PRs below are listed in the order the planner wrote them, which isn't necessarily the merge order; use **Depends on** and this graph for that.*

## PRs

### PR-01: *<title>*

| | |
|:--|:--|
| **Repository** | *`/abs/path/to/repo`* |
| **Target branch** | *`main`* |
| **Sub-branch** | *`feature/12-reminders/pr-01`* |
| **Task** | *`T-001`* |
| **Stack** | *`api`* |
| **Files** | *5* |
| **Estimated LOC** | *286* |
| **Related tasks** | *T-001, T-003* |
| **Test cases** | *TC-001, TC-002, TC-007* |
| **Depends on** | *nothing* |
| **Suggested title** | *`Add the reminders table and model (T-001, T-003)`* |
| **Body template** | *`templates/pr-body.md`* |

Files:

- *`server/migrations/0041_create_reminders.sql`*
- *`server/reminders/model.py`*
- *`server/tests/reminders/test_model.py`*
- *…*

### PR-02: *<title>*

| | |
|:--|:--|
| **Repository** | *`/abs/path/to/repo`* |
| **Target branch** | *`main`* |
| **Sub-branch** | *`feature/12-reminders/pr-02`* |
| **Task** | *`T-002`* |
| **Stack** | *`api`* |
| **Files** | *3* |
| **Estimated LOC** | *174* |
| **Related tasks** | *T-002* |
| **Test cases** | *TC-003, TC-004* |
| **Depends on** | *PR-01* |
| **Suggested title** | *`Add the reminders API endpoint (T-002)`* |
| **Body template** | *`templates/pr-body.md`* |

Files:

- *`server/reminders/routes.py`*
- *…*

---

## What happens next

1. **You review this plan.** Rename PRs, move files between them or combine two if you'd split it differently. The orchestrator reads this file again before going on, so your edits stand.
2. **Issues (optional, Ship Step 2).** If it runs, each task issue says which PR delivers it ("Delivered in PR-02 of 4"), and each PR closes its task issues.
3. **Opening the PRs (Ship Step 3).** Using this plan, BoB cuts each PR's branch from `origin/<target_branch>`, pushes it and opens the PR with the `gh` CLI.

> **If you edit this file before approving it:**
> - PR IDs stay unique and numbered in order.
> - Branch names stay unique within each repository.
> - When you move files between PRs, update **Files** and **Estimated LOC** too, so Ship Step 3's size checks still add up.
> - Don't delete a PR: every file in `git diff --name-only origin/<target>...<feature-branch>` must be in exactly one PR.
