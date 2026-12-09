# Snapshot tests for the golden dataset

Part of `bob-build`, used by the TDD loop for every `GD-NNN` case linked to the task. Only when `ai_driven: true`.

Each golden case becomes a test that runs the feature on the case's inputs and checks the result against what the case says a correct answer must satisfy. The model is replaced by the project's LLM gateway, scripted to return a recorded reply for each case, so the tests are repeatable, offline and free.

These tests don't compare the model's wording. Wording changes with every model version and sampling setting, and exact-text tests fail for no real reason. What they check is the code around the model: does it validate the reply, transform it, store it, route it and trigger the right side effects, and does the result meet the case's rules (fields present, values in range, forbidden content absent)? That's where the bugs that matter live.

## Where the tests go

| What | Location |
|---|---|
| Backend tests | `<test_dir>/golden/<feature>.<ext>` |
| Frontend tests | `<test_dir>/golden/<feature>.golden.<ext>` |
| Recorded replies | `<test_dir>/golden/fixtures/<feature>/<GD-NNN>.json`, one per case |
| Adversarial cases | `<test_dir>/security/llm/golden/<feature>.<ext>`, beside the AI and LLM tests from `security-tests.md` |

## How a test is built

1. Read `<artifact_dir>/<feature-slug>/golden-data.json` once.
2. Run one test per entry in `cases`, using the framework's table-driven form (`it.each`, `pytest.mark.parametrize`, a loop over examples).
3. Before each one, script the gateway to return that case's recorded reply.
4. Call the feature's entry point with `inputs`.
5. Check every rule in `expected_output_contract.structural_invariants`.
6. Check every item in `expected_assertions`.
7. Tag the test with its `category`, so CI can run a slice: the adversarial cases in the security gate, the regression cases nightly.

In Python with pytest (the example feature answers questions about saved articles):

```python
# tests/golden/test_article_answers.py
import json, pytest
from pathlib import Path

CASES = json.loads(Path(".sdlc/article-answers/golden-data.json").read_text())["cases"]

@pytest.mark.parametrize("case", CASES, ids=lambda c: f'{c["id"]} ({c["category"]})')
def test_golden_case(case, fake_gateway):
    fake_gateway.reply_with(recorded_reply(case["id"]))

    result = answer_question(**case["inputs"])

    check_invariants(result, case["expected_output_contract"]["structural_invariants"])
    check_assertions(result, case["expected_assertions"])
```

In TypeScript with Vitest or Jest:

```typescript
// tests/golden/articleAnswers.golden.test.ts
import golden from '../../.sdlc/article-answers/golden-data.json';

describe('article answers: golden dataset', () => {
  beforeEach(() => fakeGateway.reset());

  it.each(golden.cases)('$id ($category) $title', async (gd) => {
    fakeGateway.replyWith(recordedReply(gd.id));

    const result = await answerQuestion(gd.inputs);

    checkInvariants(result, gd.expected_output_contract.structural_invariants);
    checkAssertions(result, gd.expected_assertions);
  });
});
```

`check_invariants` and `check_assertions` are small helpers the task writes once per feature, turning each rule in the dataset into a real assertion.

## Two ways to run

- **Recorded (the default, and what CI runs):** the gateway returns the recorded reply, and the test checks everything the feature does with it, exactly.
- **Live (by hand only):** a real model call, checking only the structural rules, never the wording. Keep it out of the normal run behind a switch such as `RUN_LIVE_GOLDENS=1`, and note at the top of the file roughly what a run costs and how long it takes.

## Adversarial and regression cases

- **Adversarial** (`category: "adversarial"`): each has a matching `TC-SEC-AI-NNN` in the test plan. Put the test in the security suite, script the gateway the way the AI and LLM tests in `security-tests.md` do, and include the `LLM0X` ID and the finding ID (`SR-NNN` or `F-N`) in the test name.
- **Regression** (`category: "regression"`): each cites a knowledge-base pattern. Check the fixed behaviour the pattern describes, not the old bug, and put the pattern ID in the name, e.g. `GD-016 (regression P012): dates shown in the user's time zone`.

## Before closing the task

Check that every `GD-NNN` linked to the task has a test, and list any that don't in the task summary.

## When the dataset is missing

If `feature-spec.md` says `ai_driven: true` but `golden-data.json` doesn't exist, don't stop the task. Put this at the top of the task summary and of `manual-test-checklist.md`:

> ⚠️ **No golden dataset for this AI feature.** Snapshot tests were skipped, so changes in model output may go unnoticed after merge. Write `golden-data.{md,json}` (`bob-spec/references/golden-dataset.md`) before shipping.

The orchestrator records it as deferred drift in `progress.yaml`, so it shows up in the final summary.
