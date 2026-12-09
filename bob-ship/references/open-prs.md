# Opening the PRs

Ship Step 3, the last step of the pipeline. It takes the approved `pr-plan.md`, gives each planned PR its own branch holding only that PR's files, and opens the PRs on GitHub with the `gh` CLI.

The orchestrator runs this itself rather than in a sandbox: it runs `git` and `gh` directly and writes `pr-sync.md`. No step here calls for judgement from a model. Every step is mechanical, and running it again is safe.

## What it needs

`pr_config` below means the `pr:` block of `.sdlc/config.yaml`, with defaults filled in.

- `pr-plan.md`, approved in Ship Step 1, and `issue-sync.md` when Ship Step 2 created issues.
- From `progress.yaml`: `pr_plan.prs[]`, `phases.ship.issues.tasks` if issues exist, `source_control.branch` and `source_control.repos`.
- `pr_config` with `provider: github` and a `target_branch`, already checked by the orchestrator.
- Network access to GitHub and each repository's `origin`, with `gh` signed in. `pr-sync.md` goes in `<artifact_dir>/<feature-slug>/`.

## Steps

### Step 1: Check before touching anything

Run every check in [references/preflight.md](preflight.md): `gh` is installed, signed in and can see each repository; each `origin` is on GitHub; working trees are clean; the feature branches exist; the target branch can be fetched; and none of the planned PR branches already exists on the remote (if one does, the user picks Overwrite, Rename, Skip or Abort; Abort is the default).

**Done when** every check passes. If any fails, open no PRs: write `pr-sync.md` with `status: failed` and the failing check's output, and stop.

### Step 2: Put the PRs in order

Order the PRs so each comes after the ones in its `depends_on`. That way a PR can link to the PRs it depends on, because they already exist. A dependency loop should have been removed in Ship Step 1; if one is left, stop.

**Done when** there's a single order covering every PR.

### Step 3: Show each PR before opening it

In that order, fill in each PR's title from `pr_config.title_template` (with issue numbers in place of `T-NNN` when Ship Step 2 ran) and its body from [templates/pr-body.md](../templates/pr-body.md). Show both and ask: approve all the rest, confirm this one, edit, skip, or stop. [references/pr-prompt.md](pr-prompt.md) has the details.

**Done when** the user has answered for this PR. A skipped PR is recorded as `state: skipped`; stop saves progress and ends the phase.

### Step 4: Make and push the PR's branch

Create `P.sub_branch` fresh from `origin/<target_branch>`, bring over only this PR's files (by restoring them from the feature branch, the default, or by cherry-picking when `pr_config.commit_strategy: cherry-pick`), check for conflicts and push, as [references/branching.md](branching.md) describes.

**Done when** the pushed branch differs from the target by exactly this PR's files, or the PR is marked `blocked_conflict` or `push_failed` with its error and the phase moves to the next one.

### Step 5: Open it

1. Use the `(owner, repo)` found in Step 1.
2. Write the body to a file, so the shell can't mangle its formatting, then run `gh pr create --repo <owner>/<repo> --base <pr_config.target_branch> --head <P.sub_branch> --title <title> --body-file <file>`, adding `--draft` when `pr_config.draft_by_default` is true. Use the title and body as the user left them in Step 3.
3. If it opens, record it in `progress.yaml.pr_sync.prs[<P.id>]`:

   ```yaml
   id: PR-02
   url: https://github.com/<owner>/<repo>/pull/<number>
   number: 57
   state: open                 # draft when pr_config.draft_by_default
   sub_branch: feature/12-reminders/pr-02
   target_branch: main
   repo: /abs/path/to/repo
   commit_strategy: checkout-restore
   created_at: <ISO timestamp>
   issues_closed: [47]
   issue_comment_posted: false
   ```

4. If it fails, save `gh`'s message as `error` in the same entry, set `state: create_failed`, and go on to the next PR.

**Done when** the PR is open with its URL, number and state recorded, or it's `create_failed` with the error and the phase has moved on.

### Step 6: Link the issues

Each PR body's `Closes #N` lines already link the PR to its task issues and close them when it merges. If `github.comment_on_issues: true`, also comment `Pull request opened: <url> (<P.id>)` on each of those issues and set `issue_comment_posted: true`. A comment that fails never fails the PR.

**Done when** each PR body lists the issues it closes (when Ship Step 2 ran), and any comments asked for are posted or their failure noted.

### Step 7: Write `pr-sync.md`

Once every PR has been opened, skipped or has failed, write `pr-sync.md` from [templates/pr-sync.md](../templates/pr-sync.md): the totals, a row per PR (`PR ID | Issues | URL | State | Sub-branch | Files | LOC | Repo | Created At`), and for each `blocked_conflict`, `push_failed` or `create_failed` PR, the exact error and how to fix it.

**Done when** `pr-sync.md` has the totals, a row for every PR and a fix for every failure.

### Step 8: Tell the user

Say how many PRs are open for review, the order to merge them in (from Step 2), what failed and how to recover (usually: fix the cause, then run Ship Step 3 again), and where `pr-sync.md` is.

Mark the ship phase `completed` in `progress.yaml` if every PR is `open` or `draft`; otherwise `completed_with_failures`, with the number that failed.

**Done when** the user knows what's open, the merge order, how to recover anything that failed and where `pr-sync.md` is, and the phase status is set.

## Running it again

Ship Step 3 is built to be rerun after a failure. Each time, before Step 3, the orchestrator reads `progress.yaml.pr_sync.prs[]` again:

- a PR whose `state` is `open`, `draft`, `merged` or `skipped` is left alone;
- a PR whose `state` is `blocked_conflict`, `push_failed`, `create_failed` or unset goes through Steps 3–6 again.

So the way to recover is to fix the cause (resolve the conflict, restore the network, `gh auth login`) and run it again; only the PRs that didn't open are retried.

## Never

- Push to `pr_config.target_branch`. Only to each PR's own branch.
- Force-push, unless the user chose **[O]** Overwrite in pre-flight (`preflight.md`, check 8).
- Open a second PR for the same planned PR. Once one is `open`, it stays the only one.
- Put BoB's own working files (`.sdlc/<feature>/*.md`) on a PR branch. The branch check in `branching.md` catches it; if it seems in the way, the mistake is in the plan from Ship Step 1, so fix that rather than the check.
