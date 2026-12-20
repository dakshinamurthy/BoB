# Reviewing the tests

Part of `bob-review`; steps named here without a file are in `../SKILL.md`.

The reviewer reads the feature's tests against the test plan, the spec and the security review, and works through every section below. Each finding names its file and line.

### 4a: Is everything in the plan tested?

- Every P0 and P1 case in `test-plan.md` has a test; P2 cases do where the plan asks.
- Each test carries its case ID (`TC-NNN`) so it can be traced.
- Any planned case without a test has a stated reason.
- The plan's own choices hold up: a case planned as a unit test of a file's text, or as manual, when its behaviour needs a browser or a running app, is a finding against the plan (§4j), not a pass because the test matches it.

### 4b: Do the assertions prove anything?

- Each assertion checks a specific, meaningful result, never something that's always true.
- The test body follows the case's Given/When/Then.
- Expected values match the spec's acceptance criteria, and come from the spec, the plan or a worked example, not recomputed the way the code computes them (a test like that passes by construction).
- Error cases check the specific error, code or message, not just that something failed.
- Edge cases test the boundaries, not only the happy path.
- Tests go through public seams (endpoints, public functions, rendered components), not private methods or internal collaborators. Fakes sit only at the system's edges.

### 4c: Do they follow the project's conventions?

- File names, folders and grouping match the project's existing tests.
- Setup (fixtures, `let`, `beforeEach`) and faking follow the project's existing style.
- Imports are correct.

### 4d: Do they stand alone?

- No test depends on running order or on state another test left behind.
- Fakes and stubs are scoped to the test, never global.

### 4e: What's missing or weak?

- Requirements in `feature-spec.md` with no test.
- Flows in `user-flows.md` with no test.
- Tests that pass without testing anything.
- Tests so tied to the implementation that harmless refactoring would break them.

### 4f: Security tests

These are mandatory.

- Every `TC-SEC-` and `TC-SEC-AI-` case in the plan has a test that runs: not skipped, not pending, no placeholder assertions.
- AI security tests run against the project's LLM gateway, faked; none calls a real provider.
- **LLM01, direct**: every input that reaches a model is tested with real injection attempts, not placeholders.
- **LLM01, indirect**: injected text is planted the way real content arrives (upload, retrieval index, webhook), not edited into the prompt.
- **LLM02**: tool arguments that break the schema are refused, and model output is shown escaped.
- **Extraction**: attempts to get the hidden instructions are tested with a structured check (a refusal flag, an audit entry), not just by matching words.
- **LLM08**: destructive tool calls are blocked without a human-approval token.
- **LLM05**: when AI-assisted work added dependencies, the registry check in `bob-build/references/secure-by-default.md` runs on every one.
- Permission, IDOR, SSRF, open-redirect, secrets-in-logs, rate-limit and ReDoS tests are there wherever the plan and the security review call for them.
- Every Critical, High and Medium finding in `security-review.md` leads to at least one test.

### 4g: The knowledge base (when one is loaded)

- Test names, structure and faking follow the style guide's test conventions.
- Nothing is faked that the knowledge base says not to fake.
- Regression tests carry their pattern or ticket ID in the name and check the fixed behaviour.

### 4h: Golden dataset (when `ai_driven: true` and `golden-data.json` exists)

- Every `GD-NNN` has at least one snapshot test.
- The tests read `golden-data.json` itself; copies of cases pasted into a test drift from the dataset (**Major**).
- Adversarial cases are in the security suite and name their `GD-NNN`, `TC-SEC-AI-NNN`, `LLM0X` and finding ID.
- Regression cases check the fixed behaviour from their knowledge-base pattern, and the pattern ID is in the test name.
- Tests check structural rules and `expected_assertions`, never the model's exact wording.
- The recorded suite never calls a real model; live runs sit behind an explicit switch (`RUN_LIVE_GOLDENS` or similar).
- The test plan's golden coverage shows no gaps, or each gap has a reason carried into this review.

A missing golden dataset for an AI feature is **Major**, not Critical: recommend writing one (`bob-spec/references/golden-dataset.md`), but don't block on it alone.

### 4i: Eval results (when `ai_driven: true`)

- `evals/eval-report.md` has a holdout run on the code being reviewed, and it meets every threshold in `evals/eval-plan.md`.
- No criterion fell further from the baseline than allowed, and holdout isn't far below dev (a big gap suggests tuning to dev).
- The run logs show the holdout set wasn't used while iterating.
- For every judged criterion, the judge agrees with people at least as often as the plan requires; criteria below that were scored by people.
- Every prompt change is in `prompt.md` with the eval result behind it, and no security-review rule was weakened.

### 4j: Do they test behaviour or the source text?

A test that reads a source file as text (`read_text()` on the code, its styles, the README or docs, then string or regex checks) breaks on harmless edits and still scores well on mutation testing, because almost any edit fails it. A good mutation score doesn't clear it.

- Tests read the code's *output* (a built page, a response, a return value), not the code's *source*. A source-text test is **Minor** debt (Step 5), unless it guards a security or architecture rule that can't be checked another way: "the script never builds markup", "this module imports nothing from that one".
- Behaviour that needs a browser (pointer, keyboard, focus, layout at a width) has a browser test, or a recorded reason none can run. A regular expression over the script or the stylesheet is not that test: list the gap as debt and point it at `bob-verify`'s smoke flow.
- Line-count, file-size and style checks belong to the linter, not to the test suite.
- The same behaviour tested from several sides (a unit test and a page test of one escaping rule) is fine; the same assertion written out several times is duplication to merge into one parametrised test.
