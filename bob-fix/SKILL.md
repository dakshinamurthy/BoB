---
name: bob-fix
description: Fixes one reported bug in an existing codebase - learn the code and its rules around the bug, reproduce it with a failing test, fix it in the codebase's own patterns, and prove the test now passes with no new side effects. Use when the user reports a bug, points at a GitHub issue or docs/issues entry, or a CI check fails on built code.
---

# Bug Fix

**Goal:** the test that shows the bug fails before the fix and passes after it, and nothing else changes behaviour. Every other check gives the same result as before the fix, and the fix follows the repo's own rules and patterns.

A fix is written *into* a codebase, so it starts by understanding that codebase, never by proposing a change. It reads the feature's pinned artifacts but opens no new feature. A bug that needs a requirement or design change is not a fix: stop and send it to `bob-spec` with the work type "bug fix".

## Inputs

- The bug report: a GitHub issue (`gh issue view <n>`), a `docs/issues/NNNN-*.md` entry, a failing CI log, or the user's words recorded verbatim.
- The feature's `feature-spec.md`, `technical-design.md` and `test-plan.md` at their pinned versions (`progress.yaml.artifact_versions`), read only. They decide what *correct* means.
- The repo's rules: `CLAUDE.md` / `AGENTS.md`, `CODING_STANDARDS.md`, the linter and formatter configs, `docs/architecture.md`, accepted ADRs, and `templates/readable-code.md` in BoB.
- `.sdlc/config.yaml`: stacks, test commands, `autonomy.mode`.

## Steps

### Step 1: Pin down the bug

State it as **expected** (cite the spec, design or test-plan line) versus **actual** (the observed output, log line or screenshot). If no artifact says what's expected, ask the user; don't guess.

**Done when** expected and actual are each one sentence, expected has a citation or the user's answer, and the fix has an id (`gh-<n>`, `issue-NNNN`, or `fix-<date>-<slug>`).

### Step 2: Reproduce

Run the smallest command that shows the bug: one test, one script, one request. When it only shows on another machine (CI, another browser), name the difference that matters (OS, fonts, timing, data) and reproduce that condition locally when you can.

**Done when** a recorded command shows the actual behaviour, or you have named why it can't be reproduced here and the user agreed to go on from the evidence.

### Step 3: Learn the code around the bug

Before deciding anything, map the area the bug lives in:

1. **Ownership:** which module owns the failing behaviour (`docs/architecture.md`), what it may depend on, and the ADRs that govern it.
2. **Call graph:** trace the failing path end to end, citing `file:line`. List every **caller** of the functions on that path (search the repo), since each caller is a place a change can leak.
3. **Patterns:** read two or three neighbouring files that do the same kind of thing. Note how they:
   - name things;
   - handle errors and surface them;
   - validate input;
   - structure tests and select elements;
   - use shared helpers.

   A fix reuses those helpers and matches those shapes, and never invents a parallel one.
4. **Rules:** the repo's steering files, coding standards and linter limits that apply to these files.
5. **Tests that guard the area:** the unit and end-to-end tests that exercise the path and its callers. These are the side-effect net.

**Done when** you can state in a short note (kept for the fix record): the owning module, the failing path with citations, its callers, the patterns and helpers the fix must follow, the rules that apply, and the tests that guard it.

### Step 4: Find the cause

From that map, trace to the line responsible. Decide where the fault is: **code**, **test** (the test asserts the wrong thing), **environment**, or **artifact** (the spec or design is wrong). An artifact fault stops here and goes back to the user as an upstream edit; no mode delegates it.

**Done when** the cause is one sentence naming the file and line, its kind, and why it produces the actual behaviour.

### Step 5: Baseline

Before changing anything, run every check the project's CI runs: lint, type check, unit tests, audit, and the end-to-end suites. Record each command's result: pass and fail counts, and the names of any failing tests. This is what "no new side effects" is measured against. A test that already fails here is pre-existing and goes in the fix note, not into this fix.

**Done when** each check's result before the fix is recorded.

### Step 6: Red

Write or tighten a test that fails *because of this bug*, at the lowest level that shows it. Follow the area's test patterns from Step 3. Run it. For a test fault, the red is the corrected test failing on a deliberately broken copy of the code, then passing on the real code. Never weaken an assertion to get green: a fix may narrow *where* a test looks, but it must still fail when the behaviour it guards breaks.

**Done when** the test fails for the stated reason (its failure message names the bug), and the run is recorded.

### Step 7: Green, in the codebase's own way

Make the change in the module that owns the cause, with that module's patterns and helpers from Step 3 and within the repo's rules and limits. Keep the change to what makes the red test pass. If the right fix needs any of these, stop and ask the user:
- a new module, dependency or public interface;
- a change to a caller's contract;
- an ADR change.

**Done when** the red test passes, lint is clean on the changed files, and the diff touches only the cause, its test, and a doc line if behaviour a user reads changed.

### Step 8: Prove no side effects

1. Re-run every check from Step 5 and compare: the same tests pass, the new test is added, and nothing that passed now fails. Re-run any test that changed state three times to rule out flakiness.
2. For each caller from Step 3, confirm its tests are in that run and still pass. When a caller has no test, say so in the fix note and either add one (with the user's agreement) or name the gap.
3. Read the final diff once as a reviewer would, against the rules and patterns from Step 3.

**Done when** a before-and-after table of every check shows no new failure, every caller is covered or named as a gap, and the diff follows the area's patterns.

### Step 9: Record, commit and close

1. Write `<artifact_dir>/<feature-slug>/fixes/<id>.md` with:
   - expected and actual;
   - the code map from Step 3;
   - the cause;
   - the red and green runs;
   - the before-and-after table;
   - the commit.
2. Add `progress.yaml.fixes.<id>: {status: fixed, cause_kind, commit, checks_before, checks_after, at}`. If the fix changed what a test-plan case checks, update that case's line.
3. Commit the test and the fix together, referencing the issue (`fixes #<n>`).
   When the bug escaped (it was found after the feature was signed off or merged), add it to `progress.yaml.escaped_defects` and propose the harness update that would have caught it (`bob/resources/retro.md`, Harness updates). The user decides whether to make it now; either way the entry records the outcome.
4. **Leaving the machine** needs the user's go-ahead in every mode. That means pushing, commenting or closing the issue. On a yes:
   - push;
   - wait for CI on the pushed commit;
   - close the issue with a comment giving the commit, the CI run link and its test counts.

   A keyword like `fixes #n` only closes an issue on merge to the default branch. Close the issue explicitly when the fix lands on a feature branch.

**Done when** the fix note and `progress.yaml` entry exist, the commit is made, and the issue is closed with CI evidence or the user chose not to push yet.

## Autonomy

In moderate or aggressive mode the agent may answer Steps 6–8 itself when the cause is code or test, the before-and-after table shows no new failure, and the diff stays inside the owning module. These always go to the user (`bob/resources/autonomy.md` §4):
- an artifact fault;
- a weakened assertion;
- a new failure in Step 8;
- a contract change;
- anything that leaves the machine.

When a loop started this fix (`bob/resources/loops.md`), the attempt counts against the loop's budget, and a new failure in Step 8 breaks the loop.

## Several bugs

One issue may list several small items (a review's minor findings, say). Step 3 and Step 5 run once for the issue. Run Steps 4, 6 and 7 per item. Run Step 8 once on the combined change. Then make one commit and one close for the issue, listing each item with its evidence.
