# Security review: <Feature Name>

## TL;DR

- *The verdict, and the single finding that matters most.*
- *How many findings at each severity.*
- *What must change before the next phase.*

## Verdict: Approve | Request Changes | Block

## Executive Summary

*Two to four sentences: what was reviewed, whether the feature uses AI, the biggest risks and the main mitigations.*

## Attack Surface

| Surface | Entry point | Who can reach it | What it can affect |
|---|---|---|---|
| *<UI, API, job, webhook...>* | *<route or handler>* | *<anonymous, member, admin...>* | *<data or action>* |

## Asset & Trust-Boundary Inventory

```mermaid
flowchart LR
    subgraph Outside
        U[User input and outside content]
    end
    subgraph App
        API[Endpoint] --> SVC[Service] --> DB[(Database)]
    end
    U --> API
```

*Each box is a trust zone. Every arrow that crosses a zone has a finding or a mitigation.*

| Data | Classification | Crosses a boundary | Stored | Logged | Sent to a model or used for training |
|---|---|---|---|---|---|
| *<data>* | *public / internal / confidential / restricted* | *<which>* | *<where, how long>* | *Yes / No* | *Yes / No* |

## Findings

| # | Severity | Category | Reference | Where | Finding | Mitigation |
|---|---|---|---|---|---|---|
| F-1 | *Critical / High / Medium / Low / Info* | *e.g. Permissions, Injection, LLM01* | *CWE-..., OWASP A0..., or LLM0..* | *e.g. `technical-design.md` §4.1* | *<what's wrong>* | *<the fix>* |

## Spec Callout Resolution

*Every `SC-NNN` callout from `feature-spec.md` §11c appears here as **Resolved** (with the finding that handles it), **Waived** (with the reason) or **Carried Forward** (to a named later phase, with the reason).*

| Callout | Area | Severity hint (spec) | Resolution | Finding | Reason |
|---|---|---|:-:|:-:|---|
| SC-001 | *e.g. LLM01b* | *High* | *Resolved* | *F-3* | *<one line>* |

## AI / LLM Risk Assessment

*From Step 5: each of LLM01–LLM10 marked N/A, Pass, Gap or Risk, with a one-line reason. Or "No AI surface", with why.*

## Mitigation Plan

*A numbered list. Each item says where in the design it applies, what changes, and which test will prove it.*

## Hand-Off Notes

- **User Flows**: *abuse and failure flows the plan should draw.*
- **Test Plan (TC-SEC-...)**: *the security test cases to write, each with its finding.*
- **TDD fixtures**: *attack inputs and fake services the tests need.*
- **Implementation constraints**: *rules every build task must follow.*
- **Code Review additions**: *what the code review should check beyond its usual list.*
- **Prompt edits (`prompt.md`)** *(AI features only)*: *exact changes the design or build must make, e.g. "wrap `{{retrieved_context}}` in the untrusted-content delimiters", "replace the `run_sql` tool with a `find_orders(filters)` tool that validates its input", "cap tokens per tenant per day in the gateway".*
- **Golden Dataset (`golden-data.{md,json}`)** *(AI features only)*: *the cases added or changed in Step 6b, one per line as `GD-NNN | category | finding | what it checks`. Say so plainly if the dataset was missing.*

## Verdict Rationale

*Why this verdict and not another.*
