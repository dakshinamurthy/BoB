# Opened PRs: <Feature Name>

> Feature: *<feature-slug>*
> Feature branch: *<source_control.branch>*
> Target branch: *<pr_config.target_branch>*
> Plan: [pr-plan.md](pr-plan.md)
> Feature issue: *<#number, if issues were created>*
> Written: *<ISO timestamp>*

## Where things stand

| | |
|:--|:--|
| **PRs planned** | *<n>* |
| **Opened** | *<n>* (`open` or `draft`) |
| **Skipped by you** | *<n>* |
| **Failed** | *<n>* (`blocked_conflict`, `push_failed` or `create_failed`) |
| **Files delivered** | *<n>* |
| **Lines delivered** | *<n>* |

## Merge order

*Worked out from each PR's dependencies. PRs on the same row can merge in any order; a PR can't merge until everything it depends on has.*

| Round | PRs |
|:--:|---|
| 1 | *PR-01* |
| 2 | *PR-02, PR-03* |
| 3 | *PR-04* |

## Every PR

| PR ID | Issues | URL | State | Sub-branch | Files | LOC | Repo | Created At |
|---|---|---|---|---|---|---|---|---|
| PR-01 | *#45, #46* | *<url>* | *open* | *`feature/12-reminders/pr-01`* | *5* | *286* | *`/abs/path/to/repo`* | *<iso>* |

## What failed and how to fix it

*One entry per PR that didn't open; leave this section empty if none failed.*

### PR-NN: `<state>`

- **Repo:** *`/abs/path/to/repo`*
- **Sub-branch:** *`feature/12-reminders/pr-NN`*
- **Error, exactly as reported:**

  ```
  <the git or gh output>
  ```

- **To fix:**
  - *`blocked_conflict`*: resolve the conflict on the feature branch against `origin/<target>`, then run Ship Step 3 again. It retries only the PRs that didn't open.
  - *`push_failed`*: check the repository's branch protection and your push access, then run Ship Step 3 again.
  - *`create_failed`*: read `gh`'s error. The usual causes are an expired sign-in (`gh auth login`), a label or template the body refers to that doesn't exist, or a repository rule for PRs. Then run Ship Step 3 again.

## Issues and the PRs that deliver them

| Issue | PRs |
|---|---|
| *#45* | *PR-01, PR-02* |
| *#46* | *PR-01* |
