---
name: bob-verify
description: Proves a prototype works end to end before it counts as built - CI is green on the pushed commit, the app starts with the user's own launch command, and a short smoke flow drives the workflow just implemented against the running app. Use after implementing a feature or task, when asked to verify, demo or smoke-test a build, or before code review.
---

# Verify the Prototype

Tests passing on one machine isn't proof the prototype works. A build counts as verified only when three things are true, checked in this order:

```mermaid
flowchart LR
    CI{CI green on the pushed commit?} -- yes --> UP{App starts with the user's command?}
    UP -- yes --> SMOKE{Smoke flow passes against the running app?}
    SMOKE -- yes --> OK[Verified]
    CI -- no --> FIX[Fix, push, re-run]
    UP -- no --> FIX
    SMOKE -- no --> FIX
    FIX --> CI
```

*Caption: the three gates. Any red sends the build back to be fixed; all green means verified.*

Every run writes `<artifact_dir>/<feature-slug>/verify/<run-id>/` with the report and the evidence (CI link, launch log, smoke-flow output), so each prototype's state can be checked later.

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base.

## Inputs

- `.sdlc/config.yaml` → `verify:` (launch command, ready check, base URL, CI settings; see `bob/resources/config-schema.md`)
- `tasks.md` (what was built in this run), `user-flows.md` (the flows the smoke test walks), `technical-design.md` (endpoints and screens)
- `progress.yaml.source_control` (branch and repos)

## Step 1: Get what only the user can supply

- **Launch command**: the exact command that starts the app locally or in a test environment, from `verify.launch.command`. If it's missing, ask the user for it and save it to config with their approval. **Never guess or construct one.** Also take the ready check (a URL that returns 2xx, or a log line), the base URL, and the startup timeout; ask for any that are missing.
- **Where the app runs**: the base URL must be local (`localhost`, `127.0.0.1`, `*.localhost`, `*.test`) or a host the user named as a test environment. Never run the smoke flow against production.
- **Permission to push**: CI runs on a pushed commit, and pushing is visible to others. Push only when `verify.ci.auto_push: true` is set or the user says yes for this run.

## Step 2: CI is green

1. Make sure the work is committed on the feature branch (the user commits; if there are uncommitted changes, stop and ask).
2. Push the branch (with permission, per Step 1), or use the commit already pushed.
3. Find the CI run for that exact commit (for GitHub Actions: `gh run list --commit <sha>`, or the PR's checks; for another CI, the command in `verify.ci.status_command`). Wait for it to finish, checking at a sensible interval up to `verify.ci.timeout_minutes`.
4. **Green** when every required check passed. **Red**: download the failing job's log, quote the first real error, and name the likely cause (test, lint, build, environment). If the repo has no CI, say so plainly: the build can't be verified green, and the user decides whether to accept that for this run.

## Step 3: The app is up

1. Start the app with the launch command exactly as given, in the background, capturing its output to `verify/<run-id>/launch.log`.
2. Poll the ready check until it passes or the timeout is reached.
3. **Up** when the ready check passes. **Down**: report the last lines of the log and the likely cause. Stop any process you started before reporting.

## Step 4: The smoke flow passes

The smoke flow is a short, repeatable test that does what a user would do with the workflow just built: the primary flow from `user-flows.md` for this run's tasks, end to end, against the running app.

1. **Write it once, then extend it.** If `verify.smoke.path` (or `<e2e test dir>/smoke/<feature-slug>`) doesn't hold a smoke test for this feature yet, write one in the project's E2E tool (Playwright when configured; otherwise HTTP calls in the project's test language) following `templates/smoke-flow.md`: 3–8 steps, each a user action and a visible check. Show the steps to the user and get their OK that this is the workflow they expect to see working. On later runs, add steps for newly built workflows rather than starting over.
2. Run it against the base URL. Save its output, plus a text, DOM or response capture per step (a screenshot only when the user asks, `bob/resources/economy.md` §2), to `verify/<run-id>/`.
3. **Pass** when every step's check holds. **Fail**: name the step, what was expected, what happened, and attach the evidence.
4. Stop the app.

## Step 5: Report

Write `verify/<run-id>/report.md` from `templates/verify-report.md` and update `progress.yaml.verify`. Show the user the TL;DR: three gates, each green or red with its evidence link.

When any gate is red, propose the smallest fix and where it belongs (a task to re-open in `build`, a CI configuration fix, an environment issue for the user). After a fix, run all three gates again from Step 2; a build is verified only when one run shows all three green.

## Rules

- **The user supplies the launch command.** BoB runs it as given and never edits it.
- **Evidence or it didn't happen.** Every green carries a link or file: the CI run URL, the ready-check response, the smoke-flow output.
- **Clean up.** Stop every process this skill started, even when a gate fails.
- **No production.** The smoke flow only touches local or user-named test environments, with test data.
