# The cost of a debt item

Part of `bob-review` (Step 5) and read by `bob-arbiter`. The review scores each debt item; the arbiter routes it by its level under the goal contract's `debt` policy.

## Score

Score three things from 0 to 2, and cite the evidence for each (a file and line, a `git log` count, the list of existing names). The cost is their sum, 0 to 6.

| Factor | 0 | 1 | 2 |
|---|---|---|---|
| **Risk**: can it cause a wrong result or hide a failure? | No: it only slows the next change | It can mislead a reader or a reviewer (a stale comment, a test that passes for the wrong reason, a missing browser test) | Two copies can give different answers for one input, or a failure can go unseen (a check that can't fail, a swallowed error) |
| **Interest**: how fast does it grow? | Nothing planned touches it | The next change to these files must work around it | It grows with every change: a file within 10% of a limit, a file rewritten 3+ times on the branch, a pattern other code is already copying |
| **Reach**: how much depends on it? | One place | One module, or its own tests | Several modules, a shared helper, or the tests of other features |

| Level | Score |
|---|---|
| **Low** | 0–1 |
| **Medium** | 2–3 |
| **High** | 4–6 |

**Risk 2 makes an item at least Medium**, whatever the sum: an item that can give a wrong answer is never ignored.

## Fix size

Separately from the cost, estimate the **fix size**: the lines the fix would change, code and tests together. The cost says whether to pay; the fix size says what paying takes, and is what the contract's `debt.fix_budget_lines` is spent against.

## Worked examples (chart-output, 2026-12-19)

| Item | Risk | Interest | Reach | Cost | Fix size |
|---|---|---|---|---|---|
| The trend request worked out in two places, by two last-day methods (review CR-3) | 2 | 1 | 1 | **High** (4) | ~15 |
| `format_value` kept in the dialogs module because of an import cycle, offered again under its old name | 0 | 1 | 2 | **Medium** (3) | ~25 |
| Regular expressions over the stylesheet standing in for a browser test at phone width | 1 | 1 | 0 | **Medium** (2) | ~30, plus the browser tool |
| `MONTH_NAMES[m - 1][:3]` written three times beside `short_month_label` | 0 | 0 | 1 | **Low** (1) | ~6 |
