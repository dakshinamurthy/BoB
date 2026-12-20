# Test Plan Generation

Produces a complete test plan with prioritized test cases mapped to requirements and user flows. Detects whether the feature works on records inside containers (workspaces, projects, folders) and, if so, applies the access, content-rule and state matrix.

## Inputs

- `feature-spec.md`, `technical-design.md`, `security-review.md` (its hand-off list of security test cases), `user-flows.md`, all approved
- The normalised `stacks` and `stacks_in_scope`
- AI features only: `golden-data.{md,json}`. Every test case for an AI feature cites at least one `GD-NNN`. If the dataset is missing, warn at the top of the plan and continue with reduced traceability

## Stacks

Beyond the phase contract's stack rules: cover every in-scope stack with its own unit / integration / E2E cases using that stack's `test_framework`; give every test-case table a `Stack` column (cross-stack cases use `<provider> ↔ <consumer>` and sit in an integration section) so `build` can route each test; and report the coverage summary per stack as well as in total.

## Steps

### Step 1: Read the artifacts

From `security-review.md`, take the Findings table, the AI / LLM Risk Assessment, the Hand-Off Notes test list (`TC-SEC-` IDs to adopt as given) and the Mitigation Plan. From `user-flows.md`, every flow, decision point and exit. From the template, [templates/test-plan.md](../templates/test-plan.md).

**Done when** you can list every requirement, flow, security finding and mitigation the plan must cover. For an AI feature without a golden dataset, the warning banner ("Golden dataset missing: coverage by ID unavailable") is queued for the top of the plan.

### Step 2: Classify the feature's relationship to stored records

| Category | What it means | Cases to add |
|---|---|---|
| **Creates records** | Adds records through the UI, the API or generation | Who may create, and the rules a new record must meet |
| **Changes records** | Edits a record's fields, content or state | Who may change it, and the rules rechecked on change |
| **Reads or shows records** | Lists, queries or displays records | Who may see what |
| **No records** | Touches no stored records | Skip Step 3 |

**Done when** one category is recorded in the plan's overview.

### Step 3: Permissions and record states

Only when Step 2 found records: write the cases in [references/permissions-and-states.md](permissions-and-states.md).

**Done when** every role in the project's permission model has a case for each action, every rule the feature touches has a passing and a breaking case, and every record state and owning-group state the feature can meet is covered.

### Step 4: Scenario, integration and unit cases (outside in)

Write the most valuable tests first: E2E scenarios, then integration, then unit.

- **E2E**, from `user-flows.md`: each primary flow is a P0 scenario over its whole happy path; each alternative, error and edge flow gets a scenario too. Given/When/Then describes the user's journey, not function calls. Every E2E case uses the Playwright-ready format in [references/e2e-cases.md](e2e-cases.md).
- **Integration**, from `technical-design.md`: each endpoint gets valid, invalid, auth-failure and not-found cases; each service interaction gets success, failure and timeout; each data pipeline gets happy, malformed and empty input.
- **Unit**, from the requirements: at least one case per P0 and P1 requirement (P2 when straightforward), one per data-model validation rule, and render, interaction and error-state cases per new frontend component.

**Done when** every P0 requirement has a P0 case, every testable `N-` rule in the spec's Must Not table has a case proving it holds, every primary flow has an E2E scenario, every endpoint has success and failure cases, cases appear in E2E → integration → unit order, and every E2E case has Playwright-actionable steps with concrete test data and maps to a `TC-` ID, a requirement and a flow.

### Step 4-gold: Map golden cases (AI features only)

When `golden-data.{md,json}` exists, map every `GD-NNN` to test cases and build the Golden Coverage Matrix per [references/golden-mapping.md](golden-mapping.md).

**Done when** every `GD-NNN` is cited by at least one case (adversarial ones by a `TC-SEC-AI-` case with its LLM Top 10 ID and finding ID; regression ones by a regression case with its pattern ID), every case exercising a golden case fills the Golden Reference column, and any `Gap` row carries a one-line reason.

### Step 5: Failure cases (risk-based, MVP scope)

For each MVP flow, add the failure cases that carry real risk, working through the categories in [references/failure-cases.md](failure-cases.md). Security is never optional: every `security-review.md` finding gets a `TC-SEC-` or `TC-SEC-AI-` case.

**Done when**:
- every category the MVP touches has at least one case, and each skipped category is named with a reason;
- every Critical, High and Medium finding has a `TC-SEC-` case citing its finding ID;
- every LLM01–LLM10 entry the security review marked Pass, Gap or Risk has a `TC-SEC-AI-` case, and each entry marked N/A has a one-line negative test proving the surface really is absent (or, for a feature with no AI surface at all, the review's reason is carried over);
- every LLM-facing input has direct and indirect prompt-injection cases, plus system-prompt extraction and sensitive-data-in-prompt checks;
- AI-assisted dependency changes have a registry check (slopsquatting);
- each dependency's failure and the flag toggle have reliability cases, and the MVP limits in the design have performance cases;
- each MVP observability item has fire and no-fire cases;
- known bugs in the touched areas have regression cases (when a knowledge base is loaded);
- large combination matrices are covered in full or reduced pairwise, with the reduction stated.

### Step 6: Classify automation

Give every case an automation class (Playwright E2E, API, unit, performance, accessibility, semi-automated, manual) and summarise counts and execution order, per [references/automation-classification.md](automation-classification.md).

**Done when** no case is unclassified, no case tests a file's source text except for a security or architecture rule, every case that needs a tool the project lacks is a decision for the user (see "When the tool isn't there"), every manual case has a reason it can't be automated, the summary counts match the cases, every manual category with cases has an automation ROI note, and the automation roadmap gives an order and timing.

### Step 7: Traceability and gaps

Build three matrices: requirement → cases, user flow → cases, content rule → cases (pass and fail). Then list what's still uncovered: requirements, flows, design error states, endpoints missing success or failure cases, content rules, roles, record states, dependency failure modes.

**Done when** every matrix is filled in and every gap is either closed or listed with a reason.

### Step 8: Write the test plan

Write `<artifact_dir>/<feature-slug>/test-plan.md` from the template.

**Done when** the plan opens with its TL;DR (and the golden-dataset warning when it applies), every case is in Given/When/Then with its `Stack` column, the summary counts and automation chart match the cases, the policy and failure sections are filled where they apply, the E2E Case Registry lists every E2E case, deferred scope is left out, and the P0 cases alone would show the MVP works.
