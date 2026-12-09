---
name: bob-plan
description: Plans how a designed feature gets proven and built - maps every user flow, derives a risk-based test plan with Playwright-ready E2E cases, then splits the work into vertical-slice tasks with blockers. Use after design and security review, or when mapping user flows, writing a test plan, or breaking a feature into tasks.
---

# Plan

Turns an approved design into the three things the build needs, in order: the **flows** a user can take, the **tests** that prove each flow works (and fails safely), and the **tasks** that build it one thin end-to-end slice at a time. Each stage feeds the next, so they run in sequence with a short check-in between them.

```mermaid
flowchart LR
    F[1 User flows] --> T[2 Test plan] --> K[3 Tasks]
    SR[security-review.md] --> F
    SR --> T
    T --> K
```

*Caption: flows feed the E2E cases; test cases are assigned to tasks.*

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base.

## Inputs

- `feature-spec.md`, `technical-design.md`, `security-review.md` (its abuse and failure flows, security test cases and mitigations), all approved
- The normalised `stacks` and `stacks_in_scope`
- Designs the user provides (a Figma link or screenshots), when there are any
- AI features only: `golden-data.{md,json}`, and `evals/eval-plan.md` when it exists (Stage 3 needs it)

Each stage file lists exactly what it reads.

## Steps

### Step 1: Map the user flows

Follow [references/flows.md](references/flows.md) and write `<artifact_dir>/<feature-slug>/user-flows.md`. Show the user its TL;DR and continue when they're happy with it.

**Done when** every P0 requirement has a flow, there is at least one error and one edge-case flow, every flow has a diagram and its success and failure exits, the security review's abuse flows are mapped, and the user has seen the flows.

### Step 2: Write the test plan

Follow [references/test-plan.md](references/test-plan.md) and write `<artifact_dir>/<feature-slug>/test-plan.md`, using Step 1's flows for the E2E cases. Show the user its TL;DR and continue when they're happy with it.

**Done when** every completion criterion in the test-plan stage is met (including every security finding covered and every E2E case in the registry) and the user has seen the plan.

### Step 3: Break the work into tasks

Follow [references/tasks.md](references/tasks.md) and write `<artifact_dir>/<feature-slug>/tasks.md`, assigning every test case from Step 2 to exactly one task.

**Done when** every completion criterion in the tasks stage is met, the user approved the breakdown, and every automatable test case and `GD-` case belongs to exactly one task.
