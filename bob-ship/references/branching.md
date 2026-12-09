# Making a PR's branch

Part of `bob-ship`, used by Step 4 of `open-prs.md`; steps named here without a file are in `../SKILL.md`.

For an approved PR `P` in repository `R` (`P.repo`):

1. **Start from the target branch.**

   ```bash
   git -C <R> checkout -B <P.sub_branch> origin/<pr_config.target_branch>
   ```

   This is the one place BoB uses `-B`. The branch is meant to be new: pre-flight has already checked no such branch exists on the remote, or the user chose **[O]** Overwrite. So replacing a leftover local copy is the right thing to do.

2. **Bring over only this PR's files** from the feature branch, one of two ways:

   - **Restore the files** (the default, `checkout-restore`). The PR gets one commit containing exactly its files, and the feature branch is left as it was:

     ```bash
     git -C <R> checkout <source_control.repos[R].branch> -- <P.files...>
     git -C <R> add <P.files...>
     git -C <R> commit -m "<P.suggested_title>"
     ```

   - **Replay the commits** (`pr_config.commit_strategy: cherry-pick`). For each commit on the feature branch since `origin/<target_branch>` that touches any of `P.files`: `git -C <R> cherry-pick -n <sha>`, unstage every file not in `P.files`, then commit. This keeps the feature branch's commit history, so it's only worth it when those commits are small and focused on files.

   Either way, check the result with `git -C <R> diff --name-only origin/<target>...HEAD`. It must list only files in `P.files`. If anything else appears, BoB's own working files included, stop: the plan is wrong, so fix it in Ship Step 1 rather than working around the check.

3. **Check for conflicts before pushing.** Run `git -C <R> merge-tree --write-tree origin/<target> HEAD`. If it reports a conflict, show it to the user, mark the PR `state: blocked_conflict`, don't push, and go on to the next PR. The user resolves it and runs Ship Step 3 again, which retries only the blocked PRs.

4. **Push.** `git -C <R> push origin <P.sub_branch>`. If the remote refuses (branch protection, or it would need a force-push), show the error and mark the PR `state: push_failed`.
