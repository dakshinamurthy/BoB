---
name: bob-review
description: Reviews a feature's code and tests against its spec, design, test plan and tasks, on a different model from the one that wrote them. Use when reviewing implemented code, a feature branch before PRs, or an open pull request (optionally only what changed since the last review).
---

# Code review

Checks the code an agent wrote against what was agreed: the spec, the design, the test plan and the tasks. It runs on the review model the user chose, a different one from the one that wrote the code, so it doesn't share the writer's blind spots.

**Two modes.** *Feature mode* (the steps below) reviews the whole feature branch as a pipeline phase. *PR mode* reviews an open pull request, or only the commits since the last recorded review, and can post the result to it; when the user names a PR or asks to review one, follow [references/pr-mode.md](references/pr-mode.md) instead.

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base.

## Inputs

- `feature-spec.md`, `technical-design.md`, `security-review.md`, `user-flows.md`, `test-plan.md`, `tasks.md`
- `docs/architecture.md` and the accepted ADRs in `docs/adr/`
- The files the feature changed (the feature-branch diff in each non-skipped repo), grouped by stack
- The latest `verify/<run-id>/report.md`: review only a build whose CI, launch and smoke-flow gates are green or whose red gate the user accepted; otherwise say so in the verdict
- AI features only: `golden-data.{md,json}`, `evals/eval-plan.md`, `evals/eval-report.md`
- `.sdlc/config.yaml` with `models.review` set: the review runs on a different model from the one that wrote the code; if it's unset, ask the user which model to use

## Stacks

Beyond the phase contract's stack rules: group the changed files by the stack whose `source_dirs` or `test_dir` holds them (list any file that matches none under `<unscoped>`, as it's probably misplaced); review each stack with its own language and framework rules; put a `Stack:` field on every finding (`<provider> ↔ <consumer>` for cross-stack contract mismatches); and give one verdict for the whole review, driven by the most severe finding in any stack.

## Steps

### Step 1: Set up the review

Confirm `models.review` (ask the user if it's unset) and that it differs from the model that wrote the code. Read the artifacts in Inputs; from `security-review.md`, note every Critical, High and Medium finding, since each must be addressed by code or a test.

**Done when** the review model is fixed and you have the list of security findings the code must answer.

### Step 2: Collect the changes

Take every source and test file the feature changed: the feature-branch diff in each non-skipped repo (`git -C <repo> diff --name-only origin/<base_branch>...HEAD`, plus uncommitted changes), falling back to the files recorded against `done` tasks in `tasks.md`. Group them by stack (see **Stacks**) and pair each source file with the tests that exercise it.

**Done when** every changed file is grouped by stack (or listed as unscoped) and paired with its tests.

### Step 3: Run the independent review

Launch a read-only sub-agent on `models.review` with the changed files, the artifacts, and the full text of [references/test-checklist.md](references/test-checklist.md) and [references/implementation-checklist.md](references/implementation-checklist.md) (it can't read them otherwise). It applies the test checklist to the tests (coverage, assertion quality, seams, independence, security tests, golden-dataset and eval results) and the implementation checklist to the code (completeness, correctness, design alignment, traditional and AI/LLM security, performance, conventions, scope).

Then check the architecture yourself against `templates/architecture-records.md` in BoB: every module, dependency and data store the code adds appears in `docs/architecture.md`; every map edit was proposed in the design's **Architecture Changes**; and no change contradicts an accepted ADR. A gap is a **Major** finding; contradicting an ADR without superseding it is **Critical**.

**Done when** the architecture check has a result, every checklist section has a result, and every finding has a severity, a `Stack:` field, the file and line, and the rule or artifact line it breaks.

### Step 4: Review the review

Run the meta-review in [references/meta-review.md](references/meta-review.md): missed areas, unsupported findings, severity calibration.

**Done when** the meta-review's corrections are applied to the findings.

### Step 5: Decide the verdict and write the report

Write `<artifact_dir>/<feature-slug>/review-code.md` in the format of [templates/review-code.md](templates/review-code.md).

- **Approve**: no critical or major findings.
- **Request Changes**: one or more major findings, no critical ones.
- **Block**: one or more critical findings.

**Always Critical.** Each of these is Critical whatever else the review finds, so it means Block:

- getting round sign-in or permissions, or reaching another account's data (IDOR, privilege escalation);
- injection on a path that can be reached: SQL, NoSQL, shell commands, templates, GraphQL, LDAP, XPath;
- stored XSS where other users will see it, CSRF on a request that changes something, SSRF that can reach internal services;
- secrets, keys or credentials in code, logs or error messages;
- certificate checks turned off, or CSRF, CORS or CSP loosened without the security review agreeing;
- calling a model provider's SDK directly instead of through the project's gateway;
- a dependency that doesn't really exist or is a look-alike of a real one;
- calls to functions, classes or constants that don't exist in the pinned version of a library;
- a destructive tool call that can happen without a person's approval;
- secrets, another account's data, or personal data not cleared for the provider, inside a prompt;
- injected content in the test fixtures that manages to trigger a tool call or leak data.

**Done when** the report opens with its TL;DR, the verdict follows the rules above, every security-review finding is shown as addressed or not, and (AI features) the eval results and (always) the verification status are stated.

### Step 6: Present

Give the verdict, finding counts by severity, the critical and major findings, and the report's path.

**Done when** the user has the verdict, the counts, the critical and major findings and the report path.


Then the user decides:
- **Approve**: the phase is complete and the next one starts.
- **Request Changes**: the user reads the findings, may have the affected tasks rebuilt with fixes, and the review runs again.
- **Block**: nothing moves on until the critical findings are fixed.
