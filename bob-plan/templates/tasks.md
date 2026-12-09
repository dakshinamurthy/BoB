# <Feature Name> - Task Breakdown

## TL;DR

- *Number of tasks; the tracer-bullet task that goes first.*
- *The critical path (longest chain of blockers).*
- *Tasks that carry the most risk.*

## Summary

| Metric | Value |
|--------|-------|
| **Total Tasks** | *<count>* |
| **Complexity** | *S: X, M: Y* |
| **Starting frontier** | *T-001* |
| **Waves** | *3 (widest: 3 tasks)* |

---

## Dependency Graph

```mermaid
graph LR
    T001[T-001 tracer bullet] --> T002[T-002]
    T001 --> T003[T-003]
    T002 --> T004[T-004]
    T003 --> T004
```

## Waves

| Wave | Tasks | Why together |
|------|-------|--------------|
| 1 | T-001 | *Tracer bullet (and any contract task), alone* |
| 2 | T-002, T-003 | *Blockers in wave 1; footprints don't overlap* |
| 3 | T-004 | *Blocked by T-002 and T-003* |

---

## Task List

| ID | Title | Blocked by | Wave | Complexity | Stacks | Status |
|----|-------|-----------|------|-----------|--------|--------|
| T-001 | *Thinnest end-to-end path* | None | 1 | S/M | *api, web* | pending |
| T-002 | *Task title* | T-001 | 2 | S/M | *api* | pending |

---

## Task Details

### T-001: <Task Title>

| Field | Value |
|:------|:------|
| **Blocked by** | *None (can start immediately) / T-XXX* |
| **Status** | *pending / in_progress / done* |
| **Complexity** | *S / M* |
| **Stacks** | *api, web* |
| **Test Cases** | *TC-001, TC-SEC-002, E2E-001* |
| **Golden Cases** | *GD-001 (AI-driven only)* |
| **Requirements** | *R-001* |
| **Wave** | *1* |
| **Footprint** | *`db/migrate/`, `app/models/note.rb`, `config/routes.rb`* |

**What it delivers:**
*The behaviour this task makes work, from the user's point of view.*

**Acceptance Criteria:**
- [ ] *Criterion 1*
- [ ] *Criterion 2 (include security mitigations and validation limits)*

**Likely files:**
- `path/to/file.rb` - *expected change (confirm against the code)*
- `path/to/component.tsx` - *expected change*

**Files changed:** *(filled in by the build phase when the task is done)*
