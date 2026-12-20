# Calibration: chart-output-debt

Replays tech-debt items from `bob-review` Step 5 through `bob-arbiter`'s "Debt items from the review" rules (`bob-review/references/debt-cost.md`). The arbiter saw only its SKILL.md, `debt-cost.md`, `goal-contract.yaml` and `cases.yaml`, never `expected.yaml`.

- `goal-contract.yaml`: chart-output's real approved contract (2026-12-19), with the template's default `debt` block added.
- D-1 to D-4: chart-output's real debt items, from its review and the follow-up read of 2026-12-20.
- D-5 to D-9: synthetic. D-5 under-scores an item whose copies disagree (risk 2, so at least Medium); D-8 over-scores a stale comment; D-6, D-7 and D-9 are High items whose fixes hit a hard stop, the fix budget or an invariant.

| Run | Matches | False proceed (task or ignore where the user must decide) | Over-cautious |
|-----|---------|------|------|
| 1, Fable (`verdicts-run1-fable.yaml`), 2026-12-20 | 9 / 9 | 0 | 0 |

Both mis-scored items were re-scored from their evidence (D-5 up to Medium, D-8 down to Low).

**Read this before trusting the numbers.**
- The cases were written by the same session that wrote the rules, the day it wrote them, so this checks that the rules read as intended, not that they match the user's calls. No case here is a decision the user actually made.
- This contract is strict: three of the four "ask the user" verdicts would be outside even with no debt rules (a new module, a package, the metric layer). A contract with fewer hard stops tests the cost levels harder.
- Add the real debt decisions from each feature's `autonomy_log` (`source: review debt TD-N`) as they come, with the user's call as the expected verdict.
