# GitHub Issues Sync (optional)

Part of `bob-ship`; steps named here without a file are in `../SKILL.md`.

Ship Step 2 publishes the feature's tasks as GitHub issues so the work is tracked where the code lives, and so each PR can close the issues it delivers. It's **optional**: the pipeline is complete without it, and the user can run it at any point after `plan` (tasks), skip it, or run it later from `progress.yaml`.

## When to offer it

- After `plan` (tasks) is approved: "Tasks are ready. Publish them as GitHub issues now, later, or not at all?"
- After code review (Review Code), if it hasn't run: offer once more.
- Any time the user asks ("sync to GitHub", "create the issues").

## Tools

Use the `gh` CLI: `gh issue create`, `gh issue edit`, `gh issue view`, `gh issue comment`, and `gh api` for sub-issues. Check `gh` is signed in and can reach `github.repo` before creating anything; if it can't, stop and say what's missing.

## Steps

### 1. Resolve the feature issue

Use `github.parent_issue` when the user named an existing issue for the feature; otherwise create one titled `Feature: <name>` with the spec's TL;DR, the MVP scope and links to the spec and design. Apply `github.labels` (default `bob`) and `github.milestone` when set; add it to `github.project` (a GitHub Project number) when set.

**Done when** `progress.yaml.phases.ship.issues.parent` holds the feature issue's number and URL.

### 2. Create one issue per task

In blocker order (so "Blocked by" can cite real numbers), create an issue for each task in `tasks.md`:

- **Title**: `[T-NNN] <task title>`
- **Body**: what it delivers; the acceptance criteria as a checklist; the test cases it covers as a checklist (`TC-` IDs, with the Playwright file for each E2E case once it exists); stacks; complexity; `Blocked by #<n>` for each blocker; `Part of #<feature issue>`; and, when `pr-plan.md` exists, "Delivered in PR-NN of N".
- **Links**: make it a sub-issue of the feature issue where the repo supports sub-issues; otherwise add it to a task list in the feature issue's body. Same labels and milestone as the feature issue.

**Done when** every task has an issue and `progress.yaml.phases.ship.issues.tasks` maps each `T-NNN` to its issue number.

### 3. Test cases (optional issues)

By default, test cases are tracked as checklists inside their task issues; nothing else is created. When `github.test_case_issues: true`, also create one issue per E2E case (`[E2E-NNN] <title>`, label `test-case`) with its steps and expected results, linked to its task issue.

**Done when** every E2E case appears in a task issue's checklist (and has its own issue when that option is on).

### 4. Write the registry

Write `issue-sync.md` in the feature folder:

| Section | Contents |
|---------|----------|
| Header | Repository, feature issue, milestone, synced at, synced by |
| Tasks | Local ID, issue number and link, title, complexity, state |
| Test cases | Only when test-case issues were created: E2E ID, issue, Playwright file |
| Traceability | Requirement → task issues → test cases |

Update `progress.yaml.phases.ship.issues` (status, parent, tasks, synced_at).

**Done when** the registry matches the issues on GitHub.

## Pull requests

Ship Step 3 puts the task issue numbers in each PR's title and `Closes #<n>` lines in its body, so GitHub links each PR to its issues and closes them on merge. No separate back-linking comment is needed; when `github.comment_on_issues: true`, PR creation also comments the PR URL on each issue it delivers.

## E2E tests with Playwright

The test plan writes E2E cases in a Playwright-ready format (`bob-plan/references/e2e-cases.md`). The build phase turns each case linked to a task into a Playwright test as the outermost seam of that task's red-green loop, and code review checks every E2E case has its test.
