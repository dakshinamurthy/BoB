# <Feature Name> — Prototype Verification (<run-id>)

## TL;DR

| Gate | Result | Evidence |
|------|--------|----------|
| CI on `<sha>` | *Green / Red / No CI* | *<CI run URL>* |
| App up (`<launch command>`) | *Up in Ns / Down* | `launch.log` |
| Smoke flow (`<path>`) | *N/N steps pass / failed at step N* | `smoke-output.txt`, screenshots |

**Verified:** *yes / no — <one line on what's blocking, if anything>*

## What This Run Covers

| Task | Workflow exercised by the smoke flow |
|------|--------------------------------------|
| T-001 | *e.g. user saves a draft and sees it in the list* |

## CI

- Branch / commit: *`feature/...` @ `<sha>`*
- Checks: *name — pass/fail* (one line each)
- First error (if red): *quoted line, job, likely cause*

## Launch

- Command: `*<exactly as supplied>*`
- Ready check: *`GET http://localhost:3000/health` → 200 after 12s*
- Stopped cleanly: *yes / no*

## Smoke Flow

| # | Step (user action) | Check | Result | Evidence |
|---|--------------------|-------|--------|----------|
| 1 | *Open /drafts* | *Drafts list visible* | *pass* | `step-1.png` |
| 2 | *Create a draft titled "Q3 plan"* | *Appears in the list* | *pass* | `step-2.png` |

## Next Fix (if not verified)

*Smallest change, and where it belongs (re-open task T-00N, CI config, environment).*
