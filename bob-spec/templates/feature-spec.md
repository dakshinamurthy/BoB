# <Feature Name>

> Written to `templates/doc-standard.md` in BoB: readable in 15–20 minutes, summary first.

## TL;DR

- *The problem, in a sentence.*
- *Who has it.*
- *The MVP: the least that solves it.*
- *What's left for later.*
- *Questions that must be answered before design.*

| | |
|:--|:--|
| **Author** | *<name>* |
| **Date** | *<date>* |
| **Status** | *Draft / Review / Approved* |
| **Work Type** | *New Feature / Enhancement / Bug Fix / Tech Debt / Engineering Refactoring* |
| **Issue** | *<GitHub issue, or N/A>* |
| **Feature Flag(s)** | *<flag names, or N/A>* |
| **AI-Driven** | *Yes / No* |
| **AI Surface** | *the kind from §10, or N/A* |
| **Security Callouts** | *<n> in all: <n> general, <n> AI. See §11.* |

---

## 1. Problem Statement

*What's going wrong, for whom, and why fix it now?*

### The MVP journey

```mermaid
flowchart LR
    A[User starts here] --> B{Something to decide?}
    B -- yes --> C[What the feature does]
    B -- no --> D[What the user sees when it fails]
```

*The path through the MVP, including the main way it fails.*

## 2. Business Justification

### Verdict: *Strong / Adequate / Weak*

| Question | Evidence | Score |
|---|---|---|
| **Is the problem real?** | *A specific person blocked or slowed down, and how.* | /5 |
| **Why now?** | *What makes it urgent: a customer promise, a competitor, a rule, a cost.* | /5 |
| **How many, how often?** | *How many users hit it, and how often.* | /5 |
| **What else was tried?** | *Workarounds, settings or existing features considered, and why they fall short.* | /5 |
| **How will we know it worked?** | *A metric, a target and a date.* | /5 |
| **Total** | | **/25** |

Strong is 20 or more, Adequate 13–19, Weak 12 or less. *A Weak case stops here until it's made stronger: say what evidence would do that.*

## 3. Target Users / Personas

| Who | Role | What they need | How often |
|---|---|---|---|
| *<persona>* | *<role>* | *<need>* | *<daily, weekly, ...>* |

## 4. Requirements

Each requirement has an ID and at least one Given/When/Then acceptance criterion.

### P0: needed for the MVP

| ID | Requirement | Acceptance criteria |
|---|---|---|
| R-001 | *<requirement>* | *Given ... when ... then ...* |

### P1: should have

| ID | Requirement | Acceptance criteria |
|---|---|---|
| R-100 | *<requirement>* | *Given ... when ... then ...* |

### P2: nice to have

| ID | Requirement | Acceptance criteria |
|---|---|---|
| R-200 | *<requirement>* | *Given ... when ... then ...* |

## 5. Scope

### In-Scope

- *<what's included>*

### Out-of-Scope

- *<what isn't, and where it goes instead, if anywhere>*

### Must Not

*Things the feature, and the agents building it, must never do, even though no requirement mentions them. Out-of-Scope says what isn't built; Must Not limits how the build gets there. Every task treats each rule as an acceptance criterion, and the review checks it, so state each one so a test or a look at the diff can confirm it.*

| ID | The feature must not... | Checked by |
|---|---|---|
| N-001 | *e.g. change the response of an existing endpoint* | *a contract test, TC-...* |
| N-002 | *e.g. send user text to an outside service* | *review of outbound calls* |

## 6. Success Metrics

| Metric | Target | By when | Measured how |
|---|---|---|---|
| *<metric>* | *<value>* | *<e.g. 30 days after launch>* | *<source>* |

## 7. Impact Analysis

### 7a. What changes for existing users

*List every way something that works today will work differently, however small. Cite the code it lives in.*

| # | Today | After | Intended? | What happens to existing users and data |
|---|---|---|:-:|---|
| 1 | *<behaviour, with file path>* | *<new behaviour>* | Yes / No | *<migration, or N/A>* |

*If nothing changes, say: "Purely additive; nothing that works today changes."*

### 7b. Who can do what

| Action | Who can today | Change | Roles affected |
|---|---|---|---|
| *<action>* | *<roles>* | *None / Changed / New* | *<roles>* |

- Do restricted roles need this feature? If so, only on their own records?
- Does any role-related setting or flag gate part of it?

*If nothing changes, say: "No permission changes; existing roles apply as they are."*

### 7c. APIs and data other code relies on

| Endpoint, event or table | Change | Backward compatible? | Who uses it |
|---|---|:-:|---|
| *<name>* | *New / Changed / Removed* | Yes / No | *<consumers>* |

*If nothing changes, say: "No existing API, event or data contract changes."*

### 7d. Rules and workflows already in the product

*Does the feature change how existing rules apply (required fields, validation, retention, review or approval steps), or how copies of data elsewhere (syncs, exports, shared copies) behave?*

| Rule or workflow | Today | Change | Action needed |
|---|---|---|---|
| *<rule>* | *<how it works>* | *None / Changed / New* | *<what to do>* |

*If nothing changes, say: "No existing rules or workflows are affected."*

### 7e. Feature flags

| This feature's flag | Interacts with | When the other flag is off |
|---|---|---|
| *<flag>* | *<other flag>* | *<what happens>* |

*If none, say: "This feature's flag doesn't depend on any other."*

## 8. Dependencies

| Dependency | Kind | Owner | Risk |
|---|---|---|---|
| *<what>* | *Technical / Team / External* | *<who>* | *Low / Medium / High* |

## 9. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| *<risk>* | *Low / Medium / High* | *Low / Medium / High* | *<plan>* |

## 10. AI-Driven Feature Profile

### Verdict: *Yes / No*

*If No, write "No model, agent, retrieval or AI-generated content in this feature." and skip the rest of §10.*

### AI Surface Profile

Filled in as `bob-spec/references/ai-detection.md` describes.

| Field | Value |
|---|---|
| **AI Surface Kind** | *chat-assistant, RAG, agent, classification, summarization, generation, embeddings, fine-tune, multi-modal, or consumer-of-AI-output* |
| **Provider** | *<provider or gateway, or unknown>* |
| **Model (planned)** | *<model, or `TBD — design phase`>* |
| **Mode** | *streaming / single-shot / batch* |
| **Token / cost class** | *<rough size per call>* |
| **Untrusted-content sources** | *<what the model reads that the user didn't type, or none>* |
| **Tool calling** | *No, or the tools* |
| **Destructive actions** | *None, or the actions and who approves them* |
| **Data classification in prompts** | *public / internal / confidential / restricted* |

The draft prompt is in `<artifact_dir>/<feature-slug>/prompt.md`, refined in `design` and hardened in `security`.

## 11. Security Challenge & Callouts

> **This doesn't block anything.** It raises concerns early so `security` starts with them; the verdict (Approve, Request Changes or Block) is `security`'s.

### 11a. General

| Area | Status | Note |
|---|---|---|
| Sensitive data (personal, health, payment, secrets) | *N/A / No Concern / Callout* | |
| New ways in for an attacker | *N/A / No Concern / Callout* | |
| Sign-in and permissions | *N/A / No Concern / Callout* | |
| Outside services and packages | *N/A / No Concern / Callout* | |
| Regulated data or compliance | *N/A / No Concern / Callout* | |
| Abuse and operations | *N/A / No Concern / Callout* | |

### 11b. AI *(only when §10 says Yes)*

| Risk | Status | Note |
|---|---|---|
| LLM01a: instructions in user input | *N/A / No Concern / Callout* | |
| LLM01b: instructions in content the model reads | *N/A / No Concern / Callout* | |
| LLM02: trusting model output | *N/A / No Concern / Callout* | |
| LLM04: cost and exhaustion | *N/A / No Concern / Callout* | |
| LLM05: supply chain and invented packages | *N/A / No Concern / Callout* | |
| LLM06: sensitive data in prompts | *N/A / No Concern / Callout* | |
| LLM07: tool design | *N/A / No Concern / Callout* | |
| LLM08: too much autonomy | *N/A / No Concern / Callout* | |
| LLM09: overreliance | *N/A / No Concern / Callout* | |
| LLM10: prompt and model theft | *N/A / No Concern / Callout* | |

### 11c. Callouts

*Every Callout above gets a row. If there are none: "No callouts from the spec; `security` still runs its review."*

| # | Area | Severity hint | Concern | Why it matters | Suggested direction | For `security`? |
|---|---|---|---|---|---|:-:|
| SC-001 | *e.g. LLM01b* | *Info / Low / Med / High* | *<one line>* | *<one line>* | *<one line>* | *Yes / No (info only)* |

## 12. Open Questions

### Must be answered before design

- [ ] *<e.g. is this change to existing behaviour intended?>*

### Can wait until build

- [ ] *<question>*

---

## Completeness Scorecard

| Section | Score | Note |
|---|---|---|
| Problem and context | /10 | |
| Business justification | /10 | |
| Users | /10 | |
| Requirements | /10 | |
| Scope | /10 | |
| Success metrics | /10 | |
| Impact analysis | /10 | |
| Dependencies | /10 | |
| Risks | /10 | |
| AI profile | /10 | *10 when §10 has a verdict: Yes with the profile filled in, or an explicit No. 0 when missing.* |
| Security callouts | /10 | *10 when every area in §11 has a status and every callout has an ID, area, severity hint and "for security" answer. This scores the triage, not how few callouts there are.* |
| **Overall** | **/110** | |
