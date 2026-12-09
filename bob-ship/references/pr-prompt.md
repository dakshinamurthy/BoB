# Writing and confirming each PR

Part of `bob-ship`; steps named here without a file are in `../SKILL.md`.

Take the slices in dependency order, so a PR's dependencies are always opened first. For each:

1. **Title**: fill in `pr_config.title_template`: `{summary}` is the slice's summary from `pr-plan.md`, `{task_ids}` its `T-NNN` IDs, and `{issues}` the task issue numbers (`#45, #46`) from `progress.yaml`'s `phases.ship.issues.tasks`, or the `T-NNN` IDs if no issues were published (Ship Step 2).
2. **Body**: fill in [templates/pr-body.md](../templates/pr-body.md) with the values that file lists. It always has:
   - **Closes**: one `Closes #<n>` per task issue, when issues were published, so merging the PR closes them;
   - **Depends on PRs**: each PR this one depends on, with its URL from `progress.yaml`'s `pr_sync.prs[].url` (already there, since those were opened first);
   - **Review scope**: the slice's task, stack, files and estimated lines.
3. **Ask**:

   ```
   PR <id> of <total>: <title>

   <the first 30 lines of the body>

     [A] Approve all remaining: open this and every later PR without asking again
     [C] Confirm this one: open it, and ask again for the next
     [E] Edit the title or body first
     [S] Skip this PR (its files stay only on the feature branch)
     [Stop] Stop here; pick up later from progress.yaml
   ```

4. **Act on the answer**: after an edit, show the PR again. `[A]` stops asking for the rest. `[S]` sets that PR's `pr_sync.prs[<id>].state: skipped` and moves on. `[Stop]` saves where things are and ends.
