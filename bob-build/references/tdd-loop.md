# TDD Loop

Build behaviour one **vertical slice** at a time: one failing test, then just enough code to pass it, then the next. This is the loop and the rules that keep its tests worth keeping. `bob-build` runs it once per task.

## Inputs

- The behaviour to build. In the pipeline this is one task from `tasks.md`: its acceptance criteria, linked test cases (`TC-`, `TC-SEC-`, `TC-SEC-AI-`, `E2E-`), and linked golden cases (`GD-`).
- `.sdlc/config.yaml`, for each in-scope stack's `test_framework`, `test_dir` and `source_dirs`.
- When they exist: `technical-design.md` (contracts and names), `security-review.md` (implementation constraints), `prompt.md` (AI-driven features), `GLOSSARY.md` (domain words for test names).

## What a good test is

A good test checks **behaviour through a public interface**. It reads like a line of the spec ("rejects a title longer than 2000 characters"), and it keeps passing when the code behind the interface is rewritten.

Its expected value comes from an independent source: the test plan's Given/When/Then, the design's contract, a golden case, or a worked example. A test that recomputes the expected value the way the code does passes by construction and proves nothing.

## Seams

A **seam** is the public boundary a test exercises: an HTTP endpoint, a service's public method, a component as a user sees it. Tests live at seams, never against private methods or internal collaborators.

**Agree the seams before the first test.** List the seams you plan to test for this task, each with one line on what it catches and what it misses, and confirm them with the user. Prefer seams the codebase already has, and the highest one that still gives a fast, clear failure. When the task links an `E2E-` case, the outermost seam (Playwright or a request spec) is usually the first one.

## The loop

Repeat until every acceptance criterion and linked test case for the task is covered:

1. **Red.** Pick the next behaviour, outermost first. Write one test for it at an agreed seam, following the project's existing test conventions (read two or three nearby tests first) and [references/writing-tests.md](writing-tests.md). Put the test-case ID in the test name or a comment above it. Run it and watch it fail for the right reason: missing behaviour, not a typo, import error or broken setup.
2. **Green.** Write the least production code that makes this test pass, honouring the design contracts and `security-review.md` constraints. Run the test, then the other tests in the files you touched.
3. **Next.** Let what this cycle taught you choose the next test. Don't write tests ahead of the code.

Rules for the loop:

- **One test per cycle.** Writing a batch of tests first locks in guesses about the code's shape, and those tests end up checking structure instead of behaviour.
- **Mock at system boundaries only**: network, clock, LLM gateway, third-party APIs. Never mock the module under test or its internal collaborators.
- **Refactoring happens after green, not inside the loop.** Tidy once the task's tests pass, re-running them as you go; larger restructuring belongs to code review.
- **Parameterise matrices.** When the test plan gives a combinatorial matrix (role × state × type), cover it with one parameterised test (`it.each`, `shared_examples`) once its first case is green.

## Special cases

- **Security cases** (`TC-SEC-`, `TC-SEC-AI-`): each is its own cycle. Follow [references/security-tests.md](security-tests.md).
- **Golden cases** (`GD-`, when `ai_driven: true`): write snapshot tests per [references/golden-snapshots.md](golden-snapshots.md). They cover the eval plan's deterministic criteria; judged criteria (quality that needs judgement) are measured by `bob-eval`, not by unit tests.
- **Manual and semi-automated cases**: record them per [references/manual-checklist.md](manual-checklist.md).
- **Several stacks**: when a task spans more than one in-scope stack (for example an API endpoint and the UI that calls it), run the loop in each stack's `test_dir` with that stack's `test_framework`. Write each stack's tests in its own directory.

## Done

The loop is done for a task when:

- every acceptance criterion and linked test case has a test that ran red and now runs green;
- the full test files for every touched area pass;
- no test is skipped, pending, or asserts a placeholder (`expect(true)`);
- manual cases linked to the task are in `manual-test-checklist.md`.

Report: seams used, tests written per stack (with test-case IDs), files changed, and anything you could not cover, with the reason.
