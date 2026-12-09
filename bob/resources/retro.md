# Retro after every iteration

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

An **iteration** ends when a feature (or a spike) is merged, kept or thrown away. Before the next one starts, write `{artifact_dir}/{feature-slug}/retro.md`. It takes a few minutes and keeps the next iteration from repeating this one's mistakes.

```markdown
# Retro: <feature>, <date>

## Could have been better
- <one line each, most costly first; the dashboard shows the first three>

## Worked
- <one line each>

## Change for next time
- <a concrete change to BoB, the project's checks, or how we work; name the file it touches>

## Numbers
- prototype rounds: <n> · tasks: <done>/<planned> · reworked or removed: <what>
- tokens: <total> over <n> model calls, avg context <n> (from `scripts/bob-dashboard.py`)
```

Write "Could have been better" first and from evidence: reworked or removed work, rounds that changed direction, test churn, and the token numbers. Ask the user for one line of their own before saving. A "Change for next time" that BoB can make itself is offered as its own small change, never folded into the next feature.

## Harness updates (not optional)

Some failures must change the rules, not only the code, so the same kind of failure can't come back:

- an **escaped defect** (a bug found after sign-off or merge);
- a **Critical or High finding** from `review` or `security`;
- a **guard flag the user rejected** (`guard.md`), or the same flag approved twice for the same reason.

For each one, make a **harness update** before the next iteration starts: a change that would have caught it. Pick the nearest to where it slipped through:

| It slipped through because… | The update goes in… |
|------------------------------|---------------------|
| no test covered the case | a regression test in the project, and for an AI feature a `regression` case in the golden dataset |
| a project rule nobody wrote down | the project's knowledge base (bug-pattern index or style guide), or a lint rule when a tool can enforce it |
| a BoB step let it pass | a pull request to the BoB skill, checklist or guard that should have caught it |

The fix for the bug itself (`bob-fix`) doesn't count: its regression test proves this bug is gone, the harness update stops the next one of its kind. Record it on the entry that caused it: `harness_update: <commit or PR>` on the `escaped_defects` item (`metrics.md`), or beside the finding in the retro's "Change for next time" with `(landed: …)`. If the user decides none is worth making, record `harness_update: "none: <their reason>"`. The dashboard counts escaped defects with no `harness_update`.

**Done when** every escaped defect, Critical or High finding and rejected guard flag from this iteration has a harness update recorded or the user's reason for none.
