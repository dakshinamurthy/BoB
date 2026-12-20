---
name: bob-build
description: Builds one task from tasks.md test-first, from agreed seams to green tests and met acceptance criteria, under secure-by-default rules. Use when implementing the next task of a feature, building a specific task (T-NNN), or writing production code for an approved task breakdown.
---

# Implement

Builds **one task** from `tasks.md`: the tests that pin its behaviour and the production code that makes them pass. Each task is a vertical slice, so one run of this skill delivers one working, reviewable behaviour. Run it again for the next task, in a fresh session; everything a task needs is in its `tasks.md` entry and the artifacts it points to.

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base. The user's `build` definition of done is set once and applies to every task; report each item for this task in Step 7.

## Inputs

- `tasks.md`, and the task ID to build. With no ID, take the first task on the **frontier**: status `pending` and every task in its "Blocked by" list `done`.
- `test-plan.md`, for the test cases the task links to; `golden-data.json` for linked `GD-` cases when `ai_driven: true`.
- `technical-design.md`, `security-review.md` (Mitigation Plan and **Hand-Off Notes → Implementation constraints**), and `prompt.md` when `ai_driven: true`.
- `.sdlc/config.yaml`, plus the normalized `stacks` and `stacks_in_scope` the orchestrator passes in (see `bob/resources/stacks.md`). When `stacks_in_scope` is empty, every configured stack is in scope.

## Steps

### Step 1: Pick the task

Find the task. Check that every task in its "Blocked by" list is `done`; if not, stop and tell the user which blockers remain. Set the task's status to `in_progress` in `tasks.md`.

Read only what this task needs: its entry, the spec's Must Not table (`feature-spec.md` §5; every `N-` rule binds every task), the test cases and golden cases it links to, the design sections those touch, the security constraints that apply, and `prompt.md` if it calls an LLM. Other tasks' details stay out of context.

**Done when** the task is `in_progress`, all its blockers are `done`, and you've read only what it needs.

### Step 2: Study the code it touches

Read the files the task lists as likely, and two or three neighbours that do something similar. Confirm where the change really lands; the paths in `tasks.md` are hints. Note the conventions you'll match: structure, naming, error handling, how existing tests are written. Leave skipped repos alone (`templates/phase-contract.md` §4).

**Done when** you know the real files the change lands in and the conventions you'll match, and any skipped repo is noted.

### Step 3: Agree the seams

List the public interfaces you'll test this task through, each with a line on what it catches and what it misses, and confirm them with the user before writing a test (see **Seams** in [references/tdd-loop.md](references/tdd-loop.md)). In a headless run, record the seams you chose and why in the report instead.

**Done when** the user confirmed the seams (or, headless, the report says which you chose and why).

### Step 4: Build it test-first

Follow [references/tdd-loop.md](references/tdd-loop.md) to run the red-green loop until every acceptance criterion and linked test case is covered. While writing production code in each green step:

- write the real behaviour the design and acceptance criteria require, following [references/writing-code.md](references/writing-code.md): no stubs, no values hardcoded only to satisfy a test, no `TODO: implement`;
- apply every rule in [references/secure-by-default.md](references/secure-by-default.md) and every constraint in `security-review.md`; where they conflict with anything else, they win;
- use the prompts in `prompt.md`; when evals show a prompt needs to change, change it **in `prompt.md`** (never inline in code), keep every rule the security review added, and record the change and the eval result that motivated it;
- when the task spans stacks, build the provider first (the API) and match its contract exactly in the consumer (the UI).

**AI tasks are eval-driven** (the task links `GD-` cases or `C-N` criteria). After the deterministic checks pass in the TDD loop, run `bob-eval` in run mode on the dev split. Below a threshold is red: find the likely cause in the failing cases, make the smallest change (prompt, retrieval, post-processing or code), and run again. Green is every threshold in `evals/eval-plan.md` met on dev with no criterion below the baseline. Never look at or tune on the holdout split. The first AI task builds the harness and records the baseline instead.

A `TODO` is allowed only for something you can't verify or decide: an unconfirmed package or API, a secret still to be provisioned, a product decision the artifacts leave open. Each one goes in the report.

**Done when** every acceptance criterion and linked test case has a test that went red then green, the code has no stubs or placeholder values, every security constraint is applied, and for an AI task the dev-split evals meet the plan's thresholds with nothing below baseline.

### Step 5: Run the full checks

Once the loop is done, tidy the code you wrote against `templates/readable-code.md` in BoB while its tests stay green. If the project's linter doesn't yet enforce that file's limits (§1), configure them in this task and make CI run them. Then, for each stack the task touched, run its type checker or linter if the project has one, and the tests the change affects, following `bob/resources/economy.md` §1 (the full suite runs once, before pushing). Commands by `test_framework`:

| `test_framework` | Command |
|---|---|
| rspec | `bundle exec rspec` |
| jest | `npx jest` |
| vitest | `npx vitest run` |
| pytest | `pytest` |

Then run BoB's guard on the task's diff (`bob/resources/guard.md`): `python3 {bob.module_path}/scripts/bob-guard.py --repo <repo> --base <the commit the task started from>`, with `--allow` only for what the design names. A flag is a failed check. Undo the change, or stop and report it for the user; never skip, delete or loosen a test to get to green.

If anything fails, read the output, fix the production code, and re-run, up to 3 rounds. A test that existed before this task is the specification: when it fails, your change broke current behaviour, so fix the source. If a test you wrote in this task turns out to contradict the spec, fix the test and say so. If failures remain after 3 rounds, stop and report them with the failure output and what you think needs to change.

**Done when** the linter enforces the readable-code limits, every exceeded limit carries a `limit:` reason, the type checker or linter and the affected tests pass for every touched stack (the run is stated), the guard reports no flags (or each one is reported for the user), or the remaining failures are reported after three fix rounds.

### Step 6: Check the acceptance criteria

For each acceptance criterion on the task, record where it is met (file and function) or why it isn't. A criterion no code meets is a failure even when every test passes.

**Done when** every criterion is marked met (file and function) or not met (why).

### Step 7: Record and report

When this task lands code that the design's **Architecture Changes** describe (a new module, dependency or data store), apply that part of the diff to `docs/architecture.md` in the same change, and nothing beyond it; a needed change the design didn't name goes to the user as a back-propagation proposal. Then, in `tasks.md`, list every file the task changed under the task's **Files changed** (PR planning groups PRs by task from this list), set the task's status to `done` (or leave it `in_progress` with a note if criteria are unmet or tests still fail), and tick the criteria that are met.

Report:

```
Task T-NNN: <title> — done | incomplete

Seams: <seam> — <what it catches>
Tests (red → green):
  <stack>: TC-012, TC-SEC-003, ... (<n> tests)
Files:
  <stack>: path/to/service.rb (new), path/to/routes.rb (modified)
Checks: type check passing; affected tests (<which>) passing | <n> failing
Evals (AI tasks): run <run-id> on dev — C-1 100% (≥100%), C-3 4.2 (≥4.0); baseline 3.1
Acceptance criteria:
  [x] <criterion> — path/to/service.rb#method
  [ ] <criterion> — <why not>
Definition of done (user's):
  [met] DoD-1 <item> — <evidence>
  [you check] DoD-2 <item>
Open TODOs: <file:line> — <what needs verifying>
Next on the frontier: T-NNN, T-NNN
```

In a headless run (`progress.yaml.unattended` is set), also save this report to `{artifact_dir}/{feature-slug}/runs/<unattended.run_id>/T-NNN.md`. Nobody reads the chat overnight; the night report reads this file, and a ticked criterion with no evidence here shows as an unverified claim (`bob/resources/night-report.md`).

**Done when** `tasks.md` shows the task's status, ticked criteria and **Files changed**, `docs/architecture.md` matches the code this task added, and the report above is given to the user.

## Rules

- **One task per run.** Don't start the next task in the same session; its context should come from `tasks.md`, not from this one.
- **Must Not rules are hard limits.** A change that would break an `N-` rule stops the task and goes to the user, even when a test or criterion seems to need it.
- **No scope creep.** Build what the task, its linked test cases and the design call for. Anything else belongs to another task or a change request.
- **No invented dependencies, APIs or secrets.** If a package, function, environment variable or constant can't be verified against the project's manifests, the official registry or the library's docs, don't use it: leave a `TODO` and report it.
- **Match the project.** Follow the conventions from Step 2; where a knowledge-base style guide covers something, it wins over what you inferred. Never introduce an anti-pattern the knowledge base documents.
- **No commits.** Leave the changes in the working tree for the user to review and commit. Exception: in a parallel build (`bob/resources/parallel-build.md` §5), commit on your task branch, in your worktree only.
- **Parallel build: stay inside the footprint.** When the orchestrator gives you a worktree and a footprint, write only there. If the task needs a file outside its footprint, stop and report it. Another agent may be changing that file.
