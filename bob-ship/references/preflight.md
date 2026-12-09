# Pre-Flight Checks

Part of `bob-ship`; steps named here without a file are in `../SKILL.md`.

## Checks

GitHub work goes through the `gh` CLI: `gh pr create`, `gh pr view`, `gh pr edit`, `gh pr ready` and, when `github.comment_on_issues: true`, `gh issue comment`.

Before touching any repo, the orchestrator MUST verify all of the following. **Any failure aborts Ship Step 3; no partial PR creation is acceptable.**

1. **`gh` installed and signed in**: `gh auth status` exits 0. If it doesn't, stop and tell the user to run `gh auth login`.
2. **`origin` remotes** — for every repo `R` in `pr_plan.prs[].repo` (deduplicated), run `git -C <R> remote get-url origin` and verify the URL parses as a GitHub repo (`https://github.com/<owner>/<repo>.git` or `git@github.com:<owner>/<repo>.git`). Extract `(owner, repo)` per `R` and store it.
3. **Repo reachable**: `gh repo view <owner>/<repo>` succeeds for every repo found in check 2; a failure names the repo the account can't see.
4. **Working tree clean** — `git -C <R> status --porcelain` MUST be empty for every repo. Uncommitted changes here would contaminate the slice branches.
5. **Feature branch reachable** — `git -C <R> rev-parse --verify --quiet refs/heads/<source_control.repos[R].branch>` MUST succeed.
6. **Target branch fresh** — `git -C <R> fetch origin <pr_config.target_branch>` MUST succeed.
7. **No duplicate sub-branches on the remote** — for each `pr_plan.prs[].sub_branch`, `git -C <R> ls-remote --exit-code --heads origin <sub_branch>` MUST exit non-zero (i.e., the remote does NOT already have this branch). If a duplicate is found, prompt the user:

   ```
   <sub_branch> already exists on GitHub in <R>.

     [O] Overwrite it (force-push; the commits on it now are lost)
     [R] Rename this slice's branch
     [S] Skip this PR
     [A] Abort opening PRs
   ```

   Do what the user picks; with no answer, abort.

If any check fails, write `pr-sync.md` with `status: failed` and the failing check's output, and stop.
