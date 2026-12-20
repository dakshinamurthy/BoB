# PR Mode

Part of `bob-review`; steps named here without a file are in `../SKILL.md`.

Review an open pull request. It reuses feature mode's checklists, severities and verdict rules; what changes is the **scope** (a PR, or a delta of it) and the **delivery** (a comment on the PR, after the user approves).

## Step 1: Fix the scope

1. Identify the PR (`gh pr view <n> --json number,baseRefName,headRefName,headRefOid,commits,files`) and the feature folder it belongs to (the branch in `progress.yaml`, else ask).
2. Find the **last reviewed commit**: `progress.yaml.phases.review.reviewed_sha`, else the newest `review-code*.md` header's commit, else none.
3. Offer the scope, recommending the delta when a last review exists:
   ```
   PR #<n>: <files> files, <commits> commits.
     [D] Delta: <last_sha>..<head_sha> (<k> files) — the rest was reviewed in <report>
     [F] Full: <base>...<head>
   ```
   When a loop started this review (`bob/resources/loops.md`), take the delta without asking.

**Done when** the PR, the head commit and the scope (delta or full, with its file list) are recorded.

## Step 2: Check CI first

Read the PR's checks (`gh pr checks <n>`). A red or pending check is stated in the verdict, with the failing step and its log line; review anyway, since the user may want both.

**Done when** each check's state for the head commit is recorded, with evidence for any that failed.

## Step 3: Review

Run feature mode's Step 3 and Step 4 on the scoped files only, plus the tests that exercise them. In delta mode, also confirm each change doesn't break a finding the last review resolved, and carry the last review's open findings forward unchanged (named, not re-reviewed). Then run feature mode's Step 5 on the scoped change: list the debt it adds or pays off, and ask whether to handle each item now or send it to `docs/tech-debt.md`.

**Done when** every scoped file has a result, every finding has a severity, file and line, and the rule it breaks, and every debt item has a decision.

## Step 4: Write and present

Write `<artifact_dir>/<feature-slug>/review-pr-<n>-<short_sha>.md` (feature mode's template, with Scope and CI sections added), set `phases.review.reviewed_sha` to the head commit, and show the user the verdict, counts, findings and a draft comment: verdict, CI evidence, a table of scoped files with their assessment, and known gaps.

**Done when** the report is written and the user has seen the draft comment.

## Step 5: Post (user's call)

Posting leaves the machine, so it needs the user's go-ahead in every autonomy mode (`bob/resources/autonomy.md` §4). On a yes, post with `gh pr comment <n> --body-file <draft>` and record the comment URL in the report. Minor findings the user wants fixed go to `bob-fix` as one issue.

**Done when** the comment URL is recorded, or the user declined posting.
