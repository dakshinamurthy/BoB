# <Feature Name>: user flows

> Written to `templates/doc-standard.md` in BoB: readable in 15–20 minutes, summary first.

## TL;DR

- *The main flow, in a sentence.*
- *How many flows of each type: primary, alternative, error, edge case.*
- *Flows still waiting on a decision.*

## Flows

| ID | Name | Type | Requirements |
|---|---|---|---|
| UF-001 | *<name>* | *Primary / Alternative / Error / Edge Case* | *R-001, R-002* |

---

## UF-001: <name>

**Type:** Primary
**Starts when:** *<what the user does to begin>*
**Before it starts:** *<what must already be true>*
**Requirements:** R-001, R-002

### Steps

| # | Who | Does | The system responds | What changes |
|---|---|---|---|---|
| 1 | User | *<action>* | *<response>* | *<state before → after>* |
| 2 | System | *<action>* | *<response>* | *<state before → after>* |

### Diagram

```mermaid
flowchart TD
    Start([User starts]) --> A[First step]
    A --> D{A choice?}
    D -->|yes| B[Next step]
    D -->|no| Alt[Other path]
    B --> Done([Finished])
```

### Choices along the way

| # | Choice | Options | Decided by |
|---|---|---|---|
| 1 | *<choice>* | *<A / B>* | *<what decides it>* |

### Ways it ends

| End | When | The user sees |
|---|---|---|
| Success | *<condition>* | *<result>* |
| Cancelled | *<condition>* | *<result>* |
| Failed | *<condition>* | *<message and what they can do>* |

---

## Requirements covered

| Requirement | Flows | Coverage |
|---|---|---|
| R-001 | UF-001, UF-003 | Full |
| R-002 | UF-001 | Partial: *<what's missing>* |

## Requirements without a flow

*Gaps to resolve.*

- *R-NNN: <why it has no flow>*
