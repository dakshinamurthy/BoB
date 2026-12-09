# Linking golden cases to test cases

Part of `bob-plan`; steps named here without a file are in `../SKILL.md`. AI features only: when `ai_driven: false`, skip this.

Every `GD-NNN` in `golden-data.json` must be used by at least one test case, and the link is recorded both ways:

- **From each golden case**: the test cases that use it. One case can be used by several, say a unit test and an E2E test.
- **From each test case**: a **Golden Reference** column listing the golden cases it uses, e.g. `GD-001, GD-007`.

Each category has to land in a particular place (sections from `failure-cases.md`):

| Category | Used by at least one |
|---|---|
| `happy` | happy-path case at the integration or E2E level |
| `edge` | case in 5h (awkward data) or 5l (combinations) |
| `negative` | case in 5c (bad input) or 5e (something it depends on fails) |
| `adversarial` | `TC-SEC-AI-NNN` in 5j, which also names its finding ID and its `LLM0X` |
| `regression` | case in 5k (known bugs), with the knowledge-base pattern ID on both the test case and the golden case |

If an AI feature has no golden dataset, put the Step 1 warning at the top of `test-plan.md` and carry on without the Golden Reference column. Don't stop for it.
