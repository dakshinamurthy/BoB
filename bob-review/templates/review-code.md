# Code review: <Feature Name>

## TL;DR

- *The verdict, and the single finding that matters most.*
- *How many findings at each severity.*
- *What must change before the next phase.*

## Verdict: Approve | Request Changes | Block

## Summary

*Two or three sentences on overall quality and the main findings.*

## Findings

| # | Severity | Category | File | Line | Finding | Suggested fix |
|---|---|---|---|---|---|---|
| 1 | *Critical / Major / Minor / Nit* | *<category>* | *`server/imports/service.py`* | *42* | *<what's wrong>* | *<how to fix it>* |

Severities:

- **Critical**: fix before merging. A security hole, a risk of losing data, or something broken.
- **Major**: should be fixed. A real quality problem, missing tests, or a performance risk.
- **Minor**: worth fixing. Style, a small improvement, a gap in the docs.
- **Nit**: optional. Taste.

## Tech debt

*Code that works and passes its tests but will cost the next change (Step 5). It doesn't change the verdict on its own. Cost and routing: `references/debt-cost.md`.*

| ID | Kind | Where | Why it will cost later | What retires it | Cost (risk/interest/reach) | Fix size | Route |
|---|---|---|---|---|---|---|---|
| TD-1 | *written again / built twice / bent around a limit / kept after replacement / data in code / no evidence / source-text test / missing browser test / close to a limit / accepted finding* | *`harness/x.py:40`* | *<what breaks or slows down>* | *<the change that removes it>* | *Medium (1/1/1)* | *~12 lines* | *Ignored (low) / Asked: now (T-NNN) or tracker / Fixed now (T-NNN, arbiter inside) / Pending* |

Debt register `docs/tech-debt.md`: *N* open before this review, *+A* added, *−C* closed, *M* open now.

## Coverage

### Requirements

| Requirement | Tested | Built | Gap |
|---|:-:|:-:|---|
| R-001 | *Yes / No* | *Yes / No* | *<what's missing>* |

### Test plan

| Case | Has a test | Passes | Notes |
|---|:-:|:-:|---|
| TC-001 | *Yes / No* | *Yes / No / N/A* | |

## Verdict Rationale

*Why this verdict and not another.*

## Hand-off to PR Plan

Suggestions for `ship` (plan PRs). They don't bind it: the planner makes its own split from `tasks.md` and each repository's diff, and follows these where they fit the size limits. If it doesn't follow one, it says why in `pr-plan.md`'s warnings.

### Suggested PR Groupings

| Suggested PR | Why together | Main files | Tasks | Notes |
|---|---|---|---|---|
| *A: <title>* | *<one concern, a shared piece other code builds on...>* | *`server/imports/limits.py`, `server/imports/service.py`* | *T-001, T-003* | *<e.g. merge before B, which uses what A adds>* |
| *B: <title>* | *<...>* | *`web/src/ImportForm.svelte`* | *T-004* | |

### Cross-PR Concerns

- **Migrations and backfills**: *<what must merge first or last, e.g. "the migration in A before any code that reads the new column">*
- **API contracts**: *<which PR owns a contract both sides use, e.g. "A adds the API schema; C's generated types follow it">*
- **Feature flags**: *<which PR adds the flag, and which put behaviour behind it>*

### Files Out of Scope for PRs

*Changed files that shouldn't go in any PR: generated output, lockfile-only changes that should be rebuilt from source, or accidental edits the author should undo.*

- *`path/to/file`: <why>*
