# <Feature Name> — Technical Design

> Written for the engineer who will build it, readable in 15–20 minutes (see `templates/doc-standard.md` in BoB). Spec: [`feature-spec.md`](./feature-spec.md).

| Field | Value |
|:------|:------|
| **Author / Reviewers** | *<author> / <reviewers>* |
| **Issue** | *<GitHub issue, if any>* |
| **Status** | *Draft / In review / Approved* |
| **Feature flag** | *<flag name, or "None">* |

## TL;DR

- *What we're building, in one line.*
- *MVP boundary: the one flow that must work end to end.*
- *The 2–3 decisions that shape the code most.*
- *What's deferred.*
- *Open questions that block building, if any.*

## MVP Scope

| In the MVP | Deferred (not in MVP) |
|------------|-----------------------|
| *Behaviour the core flow needs* | *Nice-to-have, with one-line reason* |

New integrations, services, dependencies, analytics events, dashboards and alerts are **deferred** unless the spec requires them for the MVP. List any that are in, with the requirement that needs them.

## Decision Log

Every decision that affects how the code is written, including defaults, limits, naming, error behaviour, data ownership and reuse-versus-build. One row each.

| # | Decision | Chosen | Rejected alternative | Why |
|---|----------|--------|----------------------|-----|
| D-1 | *e.g., Where drafts are stored* | *New `draft_reminders` table* | *Column on `documents`* | *Keeps reminder state out of a hot table; see `app/models/document.rb`* |
| D-2 | *e.g., Default reminder age* | *14 days, configurable per org* | *Fixed 14 days* | *Spec R-003* |

**Open questions** (must be answered before building the affected task):

| # | Question | Owner | Blocks |
|---|----------|-------|--------|
| Q-1 | *…* | *…* | *T-00X* |

## How It Works

*One short paragraph, then the system context and the primary flow.*

```mermaid
flowchart LR
    UI[Frontend component] --> API[New or changed endpoint]
    API --> SVC[Service]
    SVC --> DB[(Table)]
```

*Caption: where the feature sits; new pieces marked "new".*

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Database
```

## Changes by Layer

Cite real files the change touches or copies from.

### Data model

```mermaid
erDiagram
    EXISTING_TABLE ||--o{ NEW_TABLE : has
    NEW_TABLE {
        uuid id PK
        string field "meaning, default"
    }
```

*Caption: new and changed entities only.* Add a `stateDiagram-v2` when a record moves through states.

Migration of existing data: *what happens to current records, or "None".*

### API contracts

**`METHOD /path`** — *purpose*. Auth: *who may call it*.

Request / response:
```json
{}
```

Errors: *status → when → what the UI shows.*

### Backend

*Modules to add or change, and the pattern each follows (file path).*

### Frontend

*Components and state to add or change, and the pattern each follows (file path). Loading, empty and error states.*

## Architecture Changes

*The change this feature makes to `docs/architecture.md` (modules, allowed dependencies, data stores, boundaries), as a diff, and the ADRs it adds or supersedes. "None" is a valid answer. Rules: `templates/architecture-records.md` in BoB.*

| ADR | Decision | From Decision Log | Supersedes |
|-----|----------|-------------------|------------|

## Security, Reliability, Performance (MVP only)

| Area | What the MVP does |
|------|-------------------|
| **Auth & input** | *Every new input and its validation; every authorisation check and where it runs* |
| **Failure behaviour** | *What happens when each dependency fails* |
| **Limits** | *Concrete limits that matter for the MVP (sizes, timeouts, page sizes)* |
| **Logging** | *What is logged with the project's existing logger* |

## Testing Approach

| Seam | Type | What it proves |
|------|------|----------------|
| *e.g., `POST /drafts/:id/remind`* | *Request spec* | *Happy path and permission errors* |

## Rollout

*Flag, who gets it first, how to turn it off. "Ship behind flag X, enable for internal org, then all."*

## Source Control

*Populated by the orchestrator (see `bob/resources/source-control.md`). Implement and Code Review work on this branch in every listed repository.*

| Field | Value |
|:------|:------|
| **Feature Branch** | *`feature/<issue-number>-<feature-slug>` or `feature/<feature-slug>`* |
| **Base Branch** | *`main` (or `conventions.base_branch`)* |
| **Created At (`build` pre-flight)** | `pending — set by orchestrator` |

### Repositories Touched

| # | Repository Root | Reason in scope | Pre-Implement Action |
|---|-----------------|-----------------|----------------------|
| 1 | *`/path/to/repo`* | *e.g., backend source + tests* | `pending` |

### Stacks in Scope

Names must match the `name:` of each stack in `progress.yaml.stacks` exactly; Test Plan, Implement and Code Review iterate over these.

| Stack Name | Role | Language / Framework | Why in scope |
|------------|------|----------------------|--------------|
| *`api`* | *backend* | *ruby / rails* | *New reminder endpoint* |

Out of scope: *other configured stacks, one-line reason each.*
