# <Feature Name> — Design

> Follows `templates/doc-standard.md` in BoB: readable in 15–20 minutes, TL;DR first. An alternative to the default `bob-design/templates/technical-design.md`, for teams that prefer a considered-solutions layout.

| Field | Value |
|:------|:------|
| **Author** | *<name>* |
| **Reviewers** | *<people who must approve the design before implementation>* |
| **Stakeholders** | *<people affected by this work or with relevant expertise>* |
| **Issue** | *<GitHub issue, if any>* |
| **Status** | *Draft / In review / Approved* |
| **Feature flag** | *<flag name, or "None">* |

## TL;DR

- *What we're building, in one line.*
- *MVP boundary and what's deferred.*
- *The 2–3 decisions that shape the code most (full list in the Decision Log).*
- *Open questions that block building.*

## Decision Log

*Every decision that affects how the code is written, including defaults, limits, naming, error behaviour and data migration.*

| # | Decision | Chosen | Rejected alternative | Why |
|---|----------|--------|----------------------|-----|
| D-1 | | | | |

## Problem

*One or two paragraphs: the problem being solved and who has it, so readers can tell whether this design concerns them.*

## Out of Scope

*What this design deliberately doesn't solve. Helps reviewers focus, and catches anything missed that does need solving.*

- *Item*

## Relevant Data

*Data that supports the design or the decision to build it. Engineering and product fill this in together.*

| # | Type | Metric | Value | What it tells us |
|---|------|--------|-------|------------------|
| 1 | *Usage* | *e.g., share of sessions that use the feature* | *…* | *…* |
| 2 | *Quality* | *e.g., open bugs in the affected area* | *…* | *…* |
| 3 | *Cost (if relevant)* | *e.g., infrastructure cost of the affected service* | *…* | *…* |

## Considered Solutions

*The approaches considered, with enough detail to show the trade-offs. Keep the deep dive for the chosen solution.*

| Option | Summary | Pros | Cons |
|--------|---------|------|------|
| A | | | |
| B | | | |

## Chosen Solution

```mermaid
flowchart LR
    A[Component] --> B[Component]
```

*Caption: how the chosen solution fits the system.*

*Why this option, drawing on the trade-offs above.*

## Implementation

*How the chosen solution will be built: the changes per layer, and the order that shapes the task breakdown and tickets.*

## Testing Strategy

*How each part is tested, from unit tests to manual checks, most critical scenarios first.*

## Deployment Plan

*Rollout steps: data migration, feature flag sequence, release coordination, and how to roll back.*

## Stakeholders

*Teams or functions that need to know or act, and what each must do.*

| # | Team / function | Point of contact | Action |
|---|-----------------|------------------|--------|
| 1 | *e.g., Customer support* | *<name>* | *e.g., brief customers on the change* |

## Non-Functional Requirements (MVP only)

| Area | What the MVP needs |
|------|--------------------|
| **Security** | *Does the security team need to review? Any change in how sensitive data is handled?* |
| **Performance** | *Could this slow the application down? Limits that matter.* |
| **Observability** | *What tells us it's working or broken, using existing logging and metrics?* |
| **Accessibility** | *How UI changes stay accessible.* |
| **Platforms** | *Does behaviour differ across web, desktop and mobile clients?* |
