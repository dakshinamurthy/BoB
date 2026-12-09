# Task Breakdown

Splits the feature into **vertical slices**: tasks that each cut a thin but complete path through every layer they need (schema, API, UI, tests) and deliver one behaviour you can demo or verify on its own. The build phase builds one task at a time, test first, in a fresh context, so each task must carry everything that build needs.

## Inputs

- `feature-spec.md`, `technical-design.md`, `user-flows.md`, `test-plan.md`, `security-review.md`, all approved
- AI features only: `golden-data.json`, `evals/eval-plan.md`

## Instructions

### Step 1: Read All Prior Artifacts

1. Read `feature-spec.md` -- requirements and scope
2. Read `technical-design.md` -- contracts, data model, components, file locations
3. Read `user-flows.md` -- interaction paths, including abuse and failure flows
4. Read `test-plan.md` -- every test case (`TC-`, `TC-SEC-`, `TC-SEC-AI-`, `E2E-`) and, when `ai_driven: true`, the golden cases (`GD-`)
5. Read `security-review.md` -- implementation constraints and mitigations
6. Read `.sdlc/config.yaml` -- stacks and project structure
7. Read the template at [templates/tasks.md](../templates/tasks.md)

**Done when** you can list every requirement, test case, `GD-` case and security mitigation to place.

### Step 2: Find Prefactoring

Look for changes to existing code that would make the feature easy to add: extracting a shared helper, widening an interface, adding a seam that tests can reach. Each becomes a task at the front of the graph, with its own tests showing behaviour is unchanged. Make the change easy, then make the easy change.

**Done when** each prefactor is a task at the front with tests proving behaviour unchanged.

### Step 3: Draft Vertical Slices

Split the rest of the work into slices:

- **The first slice is a tracer bullet**: the thinnest path that runs end to end through every layer the feature touches, even if it handles only the simplest case. Later slices widen it.
- **Each slice delivers a behaviour, not a layer.** "User can save a draft with a title" is a slice; "add drafts table" or "build drafts API" is a layer and goes inside the slice that first needs it.
- **Each slice fits one fresh session**: roughly a day or two of work, small enough that one build run can build and test it without carrying context from other tasks.
- **Must Not rules are explicit.** Each `N-` rule in `feature-spec.md` §5 is an acceptance criterion ("N-001 still holds") on every task that could break it; a rule no single task owns goes on the tracer bullet and the last task.
- **Security mitigations are explicit.** Each mitigation in `security-review.md` becomes an acceptance criterion on the slice it protects, or its own slice when it stands alone (rate limiting, audit logging).
- **AI features start with their evals** (`ai_driven: true`). The first task touching the AI surface builds the eval harness (`bob-eval/references/harness.md`) and records a baseline run on the dev split, before any prompt tuning. Every later AI task links the `GD-` cases and eval criteria (`C-N`) it affects, and its acceptance criteria include "eval-plan thresholds met on the dev split, no criterion below baseline".
- **Wide refactors are the exception.** A mechanical change that breaks many call sites at once (renaming a column, retyping a shared symbol) can't land as one green slice. Sequence it as expand, migrate, contract: add the new form beside the old; move call sites over in batches, one task per batch; then remove the old form in a task blocked by every batch.

**Done when** the first task is an end-to-end tracer bullet, every task delivers a behaviour rather than a layer, every security mitigation is an acceptance criterion or a task, and an AI feature's first AI task builds the eval harness.

### Step 4: Set Blocking Edges

For each task, list the tasks that must be finished before it can start. Include only real blockers: a task that merely touches the same area isn't one. Tasks with no blockers form the starting **frontier**; the graph must have no cycles.

**Done when** every blocker is real and the graph has no cycles.

### Step 5: Footprints and Waves

Parallel build (`bob/resources/parallel-build.md`) runs tasks side by side, so each task says what it touches and the graph is split into waves. Fill these in even when the build will run serially; they cost little and let the user turn parallel on later.

- **Footprint**: the files and shared surfaces the task will change, from the design's components and file locations (Step 7's likely files must fall inside it): modules, migrations, route tables, config, lockfiles, shared types. Keep it coarse; when unsure, name the folder rather than the file. A footprint that's too wide only costs speed, but one that's too narrow causes conflicts.
- **Contract tasks**: when several tasks code against the same new interface, schema or route table, put that shared piece in its own small task. It blocks every task that uses it.
- **Waves**: wave 1 is the tracer bullet and any contract task, alone. Each later wave holds tasks whose blockers sit in earlier waves **and** whose footprints don't overlap. Two tasks with overlapping footprints go in different waves even when neither blocks the other. Lockfiles, migrations and shared config always count as overlapping.

**Done when** every task has a footprint and a wave, no two tasks in one wave share a footprint entry, and every contract task sits in an earlier wave than the tasks that use it.

### Step 6: Link Test Cases and Requirements

Assign every automatable test case and every `GD-` case to exactly one task, the one whose behaviour it verifies. This list is what the build phase builds test-first, so a test case missing from every task never gets built. Also link each task to the requirements (`R-`) it delivers.

**Done when** every requirement maps to a task and every automatable test case and `GD-` case to exactly one task.

### Step 7: Size and Describe Each Task

For each task record:

- **What it delivers**: the behaviour, from the user's point of view.
- **Acceptance criteria**: checkboxes, including validation limits, error states and the security mitigations from Step 3.
- **Stacks**: which in-scope stacks it touches.
- **Complexity**: S (under a day), M (1–2 days), L (split it).
- **Likely files**: hints from the design for where the change lands. The implementer confirms them against the code.
- **Footprint** and **Wave**: from Step 5.

**Done when** no task is sized L and each fits one fresh build run.

### Step 8: Review the Breakdown with the User

Present the tasks as a numbered list, each with its title, blockers, wave and what it delivers. Ask:

- Is the granularity right, or are some tasks too coarse or too fine?
- Does each blocking edge reflect a real dependency?
- Should any tasks be merged or split?
- Is any footprint missing a file the task will clearly touch?

Revise until the user approves.

**Done when** the user approved the breakdown.

### Step 9: Write the Task Breakdown

Write `<artifact_dir>/<feature-slug>/tasks.md` using the template. Every task starts with `Status: pending`; the build phase updates it.

Each task carries the fields the optional `ship` (issues) publishes:

| Field | Becomes on GitHub | Example |
|-------|-----------------|---------|
| **ID** | Issue title prefix, mapped to the issue number | `T-001` |
| **Title** | Issue title | `User can save a draft with a title` |
| **What it delivers + acceptance criteria** | Issue body, criteria as a checklist | |
| **Complexity** | Noted in the body (or a label) | `M` |
| **Blocked by** | "Blocked by #N" lines | `T-001, T-003` |
| **Requirements** | Listed in the body | `R-001, R-002` |
| **Test cases** | Checklist in the body | `TC-001, TC-SEC-002, E2E-002` |
| **Footprint**, **Wave** | Noted in the body | `db/migrate/, app/models/note.rb`; `2` |

**Done when** `tasks.md` opens with its TL;DR, dependency graph and waves, and every task has the fields above and `Status: pending`.

