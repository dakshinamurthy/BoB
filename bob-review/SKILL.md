---
name: bob-review
description: Reviews a feature's code and tests against its spec, design, test plan and tasks, on a different model from the one that wrote them. Use when reviewing implemented code, a feature branch before PRs, or an open pull request (optionally only what changed since the last review).
---

# Code review

Checks the code an agent wrote against what was agreed: the spec, the design, the test plan and the tasks. It runs on the review model (Opus 5.5 unless the user chose another), a different one from the one that wrote the code, so it doesn't share the writer's blind spots.

**Two modes.** *Feature mode* (the steps below) reviews the whole feature branch as a pipeline phase. *PR mode* reviews an open pull request, or only the commits since the last recorded review, and can post the result to it; when the user names a PR or asks to review one, follow [references/pr-mode.md](references/pr-mode.md) instead.

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base.

## Inputs

- `feature-spec.md`, `technical-design.md`, `security-review.md`, `user-flows.md`, `test-plan.md`, `tasks.md`
- `docs/architecture.md` and the accepted ADRs in `docs/adr/`
- The files the feature changed (the feature-branch diff in each non-skipped repo), grouped by stack
- The latest `verify/<run-id>/report.md`: review only a build whose CI, launch and smoke-flow gates are green or whose red gate the user accepted; otherwise say so in the verdict
- AI features only: `golden-data.{md,json}`, `evals/eval-plan.md`, `evals/eval-report.md`
- `.sdlc/config.yaml` `models.review` (default `claude-opus-5-5`): the review runs on a different model from the one that wrote the code
- `docs/tech-debt.md`, the project's debt register (`templates/tech-debt.md` in BoB), when it exists: its open items, so the review can tell new debt from old and close what this change paid off

## Stacks

Beyond the phase contract's stack rules: group the changed files by the stack whose `source_dirs` or `test_dir` holds them (list any file that matches none under `<unscoped>`, as it's probably misplaced); review each stack with its own language and framework rules; put a `Stack:` field on every finding (`<provider> ↔ <consumer>` for cross-stack contract mismatches); and give one verdict for the whole review, driven by the most severe finding in any stack.

## Steps

### Step 1: Set up the review

Confirm `models.review` (default `claude-opus-5-5`) and that it differs from the model that wrote the code. Read the artifacts in Inputs; from `security-review.md`, note every Critical, High and Medium finding, since each must be addressed by code or a test.

**Done when** the review model is fixed and you have the list of security findings the code must answer.

### Step 2: Collect the changes

Take every source and test file the feature changed: the feature-branch diff in each non-skipped repo (`git -C <repo> diff --name-only origin/<base_branch>...HEAD`, plus uncommitted changes), falling back to the files recorded against `done` tasks in `tasks.md`. Group them by stack (see **Stacks**) and pair each source file with the tests that exercise it.

Then list **what already exists**, so the reviewer can see code the change wrote again: for each stack, every top-level function, class and constant in its `source_dirs` and test helpers *outside* the diff, with its file and signature (Python: `grep -nE '^(def|class|[A-Z_]+ =) '`; TypeScript: exported names). The diff alone can't show a helper that was copied instead of reused.

**Done when** every changed file is grouped by stack (or listed as unscoped) and paired with its tests, and the list of existing names is ready for the reviewer.

### Step 3: Run the independent review

Launch a read-only sub-agent on `models.review` with the changed files, the artifacts, the list of existing names, and the full text of [references/test-checklist.md](references/test-checklist.md) and [references/implementation-checklist.md](references/implementation-checklist.md) (it can't read them otherwise). It applies the test checklist to the tests (coverage, assertion quality, seams, independence, security tests, golden-dataset and eval results) and the implementation checklist to the code (completeness, correctness, design alignment, traditional and AI/LLM security, performance, conventions, scope, and the debt the change adds).

Then check the architecture yourself against `templates/architecture-records.md` in BoB: every module, dependency and data store the code adds appears in `docs/architecture.md`; every map edit was proposed in the design's **Architecture Changes**; and no change contradicts an accepted ADR. A gap is a **Major** finding; contradicting an ADR without superseding it is **Critical**.

**Done when** the architecture check has a result, every checklist section has a result, and every finding has a severity, a `Stack:` field, the file and line, and the rule or artifact line it breaks.

### Step 4: Review the review

Run the meta-review in [references/meta-review.md](references/meta-review.md): missed areas, unsupported findings, severity calibration.

**Done when** the meta-review's corrections are applied to the findings.

### Step 5: List the tech debt, cost it and route it

Debt is code that works and passes its tests but will cost the next change: what checklist §5j and test checklist §4j find, plus three things that would otherwise vanish:

- every Minor or Nit finding the review recommends *accepting* rather than fixing (an accepted finding is debt, not a closed one);
- every plan or design decision that bends the code around a limit (a workaround, a test that stands in for a missing tool, a file split only to stay under a limit);
- every open item in `docs/tech-debt.md` that this change touched, made worse or paid off.

Give each item a `TD-N` ID, where it is, why it will cost later and what would retire it. Then score its **cost** (Low, Medium or High, from its risk, interest and reach) and its **fix size** in lines, citing the evidence for each score, by [references/debt-cost.md](references/debt-cost.md). Debt never changes the verdict on its own; a debt item that is also a correctness, security or Major finding stays that finding.

Then hand each item to `bob-arbiter` as a proposal ("fix TD-N now: <fix>, about N lines in <files>"). It routes the item by its cost under the contract's `debt` policy:

- **Low: ignored.** No task and no question. It is still added to `docs/tech-debt.md` as `low`, so the pile stays visible and a later item that makes it worse can raise it.
- **Medium: the user decides.** Ask, in one round for all Medium items (see `templates/conversation-protocol.md` in BoB), whether to handle each **now** (a task) or send it to the **tracker**. In an unattended run, add them to `docs/tech-debt.md` as `pending`; the user decides in the morning.
- **High: fixed now.** The arbiter judges the fix like any other proposal. **Inside** or **edge**: the item becomes a fix task in `tasks.md` (`T-NNN`, "debt: TD-N") and is built in this fix round, with the findings. **Outside** (the fix breaks an invariant, touches a hard stop such as CI or a security control, or would spend past `debt.fix_budget_lines` or another budget): it is not built; ask the user, or record it as `pending` when unattended.

Items sent to the tracker go to `docs/tech-debt.md` (create it from `templates/tech-debt.md` in BoB) with the feature, the date, the cost and the review that found it. Items this change paid off are marked closed there.

**Done when** every debt item has an ID, a cost and fix size with their evidence, and a route (ignored, now, later, or pending), every **now** item is a task, every other item is in `docs/tech-debt.md`, and the arbiter's verdict for each High item is in `progress.yaml.autonomy_log`.

### Step 6: Decide the verdict and write the report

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

**Done when** the report opens with its TL;DR, the verdict follows the rules above, every security-review finding is shown as addressed or not, the **Tech debt** section lists every item with its decision and the register's count before and after, and (AI features) the eval results and (always) the verification status are stated.

### Step 7: Present

Give the verdict, finding counts by severity, the critical and major findings, the debt items with their cost and route (and the open count in `docs/tech-debt.md`, before and after), and the report's path.

**Done when** the user has the verdict, the counts, the critical and major findings, the debt and the report path.


Then the user decides:
- **Approve**: the phase is complete and the next one starts.
- **Request Changes**: the user reads the findings, may have the affected tasks rebuilt with fixes (and the **now** debt tasks with them), and the review runs again.

**The fix round is reviewed too.** Fixes are new code, and a fix can add debt of its own (a test pinned to source text to prove a finding is closed, say). After any fix round, run PR mode's delta review ([references/pr-mode.md](references/pr-mode.md), "only what changed since the last review") on the fix commits, Step 5 included, before the phase counts as done. If the user skips it, record `not_done: "no review of the fix round"` in `progress.yaml`, so it shows as an open item.
- **Block**: nothing moves on until the critical findings are fixed.
