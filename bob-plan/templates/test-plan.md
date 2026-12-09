# <Feature Name>: test plan

> Written to `templates/doc-standard.md` in BoB: readable in 15–20 minutes, summary first.

## TL;DR

- *What the MVP's tests prove, in one sentence.*
- *How many cases at each priority, and how many are E2E, API, unit or manual.*
- *The riskiest areas and how they're covered, security first.*
- *What's deliberately left untested, and why (deferred scope).*

| | |
|:--|:--|
| **Feature** | *<name>* |
| **Date** | *<date>* |
| **Test frameworks** | *<from config, e.g. pytest (api), Vitest (web), Playwright (E2E)>* |
| **Cases** | *<n>* |
| **Stored records** | *Creates / Changes / Reads / None* (Step 2) |

---

## Test Summary

| Priority | Unit | Integration | E2E | Manual | Total |
|---|---|---|---|---|---|
| P0: smoke | 0 | 0 | 0 | 0 | 0 |
| P1: regression | 0 | 0 | 0 | 0 | 0 |
| P2: edge case | 0 | 0 | 0 | 0 | 0 |
| **Total** | **0** | **0** | **0** | **0** | **0** |

### Automation Summary

```mermaid
pie title Cases by how they run
    "E2E (Playwright)" : 0
    "API / integration" : 0
    "Unit" : 0
    "Manual" : 0
```

Levels as defined in `references/automation-classification.md`:

| Level | Cases | Share | Tool |
|---|---|---|---|
| Automated — Playwright | 0 | 0% | *Playwright* |
| Automated — API | 0 | 0% | *<the project's API test tool>* |
| Automated — Unit | 0 | 0% | *<the project's unit test tool>* |
| Automated — Performance | 0 | 0% | *<e.g. k6>* |
| Automated — Accessibility | 0 | 0% | *<e.g. axe-core>* |
| Semi-automated | 0 | 0% | |
| Manual — Visual/UX | 0 | 0% | |
| Manual — Exploratory | 0 | 0% | |
| Manual — Cross-browser | 0 | 0% | |
| Manual — External dependency | 0 | 0% | |
| **Total** | **0** | **100%** | |
| **Automated share** | | **0%** | *(automated + semi-automated) / total* |

---

## Permissions and States

*Only when the feature touches stored records. Roles, rules and states come from the project, following `references/permissions-and-states.md`. Keep only the rows the MVP touches.*

### Who can do what

| TC | Role | Action | Whose record | Expected |
|---|---|---|---|---|
| TC-P01 | *Owner or admin* | *<action>* | | allowed |
| TC-P02 | *Member limited to own records* | *<action>* | their own | allowed |
| TC-P03 | *Member limited to own records* | *<action>* | someone else's | refused (403) |
| TC-P04 | *Read-only member* | *<action>* | | refused (403) |
| TC-P05 | *Not a member* | *<action>* | | refused (403) |

### Rules on records

| TC | Rule | Record | Expected |
|---|---|---|---|
| TC-R01 | *<rule>* | *meets it* | accepted |
| TC-R02 | *<rule>* | *breaks it* | *<exact error, or warning recorded>* |

### Record and group states

| TC | State | Action | Expected |
|---|---|---|---|
| TC-S01 | *Record archived* | *change* | *refused, with message* |
| TC-S02 | *Record deleted* | *any* | 404 |
| TC-S03 | *Owning group deleted* | *any* | *410, or the product's "gone" message* |

## Failure Test Cases

*From `references/failure-cases.md`: one table per category the feature can fail in, with rows only for real risks. The rows below show the shape.*

### Not allowed

| TC | Scenario | Expected | Automation |
|---|---|---|---|
| TC-F01 | Not signed in | 401 | Automated — API |
| TC-F02 | Signed in, not a member of the owning group | 403, or 404 if the product hides existence | Automated — API |
| TC-F03 | Read-only member tries to change it | 403 | Automated — API |
| TC-F04 | Feature flag off for this user | hidden, or 403, as the design says | Automated — API |

### Not there

| TC | Scenario | Expected | Automation |
|---|---|---|---|
| TC-F10 | Unknown ID | 404 | Automated — API |
| TC-F11 | Deleted record | 404, and absent from lists | Automated — API |

### Bad input

| TC | Scenario | Expected | Automation |
|---|---|---|---|
| TC-F20 | Required field missing | 400 naming the field | Automated — API |
| TC-F21 | Value out of range | 400 naming the field and range | Automated — API |
| TC-F22 | Reference to another tenant's record | 400 or 404 | Automated — API |

### Something it depends on fails

| TC | Scenario | Expected | Automation |
|---|---|---|---|
| TC-F40 | *<service>* down or times out | clear message, logged, nothing half-saved | Automated — Unit (fake service) |
| TC-F41 | *<service>* returns something malformed | handled the same way | Automated — Unit (fake service) |

### Limits and awkward data

| TC | Scenario | Expected | Automation |
|---|---|---|---|
| TC-F60 | Over the rate limit | 429, then allowed after the window | Automated — Performance |
| TC-F70 | Longest allowed text, and one over | accepted; refused | Automated — API |
| TC-F71 | Emoji, accents, right-to-left text, HTML-like text | stored and shown exactly, no script runs | Automated — API |
| TC-F72 | Same request sent twice | one result | Automated — API |

*Security cases (`TC-SEC-`, `TC-SEC-AI-`) go here too, one per finding in `security-review.md`, each naming its finding and its CWE, OWASP or `LLM0X` reference.*

---

## E2E Test Cases

*Ready to become Playwright tests, in the format in `references/e2e-cases.md`.*

### E2E-001: <title>

| | |
|:--|:--|
| **Priority** | *P0 / P1 / P2* |
| **Preconditions** | *<the state set up before the test>* |
| **Requirement** | *R-001* |
| **User flow** | *UF-001* |
| **Test case** | *TC-001* |
| **Playwright file** | *<filled in by build>* |

**Proves:** *<one sentence>*

| # | Action | Test data | Expected |
|---|---|---|---|
| 1 | Open *<page>* | `<base_url>/<path>` | *<element>* is visible |
| 2 | Click *<control>* | `role=button, name="..."` | *<result>* |

**Ends with:** *<a state the test can check>*

---

## Test Cases

*The remaining cases: integration, unit and manual.*

### TC-001: <name>

| | |
|:--|:--|
| **Priority** | *P0 / P1 / P2* |
| **Type** | *Unit / Integration / E2E / Manual* |
| **Layer** | *Backend / Frontend / Full stack* |
| **Automation** | *a level from the Automation Summary* |
| **Why this level** | *<one sentence>* |
| **Requirement** | *R-001* |
| **User flow** | *UF-001* |

**Given** *<starting state>*
**When** *<action>*
**Then** *<expected result>*

**Test data:** *<inputs and expected values>*

---

## Traceability Matrix

### Requirements

| Requirement | Cases | Coverage |
|---|---|---|
| R-001 | TC-001, TC-002 | Full |
| R-002 | TC-003 | Partial: *<what's missing>* |

### User flows

| Flow | Cases | Coverage |
|---|---|---|
| UF-001 | TC-001, TC-002 | Full |

### Rules on records

| Rule | Meets it | Breaks it | Each enforcement mode | Coverage |
|---|---|---|---|---|
| *<rule>* | TC-R01 | TC-R02 | *<cases>* | Full |

### Failure categories

| Category | Cases | Count |
|---|---|---|
| *Not allowed* | *TC-F01 to TC-F04* | *4* |
| **Total** | | **0** |

## Automation Strategy

### Is automating the manual cases worth it?

*Only for manual levels with at least one case.*

| Manual level | Cases | Could it be automated? | How | Worth it? |
|---|---|---|---|---|
| Visual/UX | 0 | *visual regression, or no* | *screenshot comparison* | *if the screen changes often* |
| Exploratory | 0 | *later, once patterns emerge* | *turn findings into E2E tests* | *revisit after a few iterations* |
| Cross-browser | 0 | *widen the E2E browser matrix* | *Playwright projects* | *if browser bugs have been reported* |
| External dependency | 0 | *contract tests or recorded responses* | *<tool>* | *if the integration is on the critical path* |

### Order to automate in

| Order | What | When | Why |
|---|---|---|---|
| 1 | P0 E2E | in build | the riskiest user-facing paths |
| 2 | P0 API | in build | fast, reliable, no browser |
| 3 | P1 unit | in build | quick feedback on logic |
| 4 | Accessibility scans | in build | cheap to add |
| 5 | P2 performance | once stable | needs realistic data |
| 6 | Visual regression | once the design is final | needs a stable baseline |
| 7 | Contract tests | when an outside service changes | replaces manual checks |

---

## E2E Case Registry

| E2E ID | Title | Priority | User flow | Task | Playwright file | Issue |
|---|---|---|---|---|---|---|
| E2E-001 | *<title>* | P0 | UF-001 | *T-001* | *pending* | *(if issues were created)* |

---

## Coverage Gaps

*Requirements or flows with no case yet, and cases that should exist but don't.*

| Gap | Why | What to do |
|---|---|---|
| *<gap>* | *<reason>* | *<next step>* |
