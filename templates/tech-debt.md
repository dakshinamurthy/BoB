# Tech debt

The project's debt register. `bob-review` adds every debt item it doesn't fix now: Low ones as `low`, Medium ones the user sends to the tracker as `open`, and items no one has decided yet as `pending`. It and closes the items a later change pays off. Anyone may add one by hand.

Debt is code that works and passes its tests but will cost the next change: logic written twice, code bent around a limit, a test that reads source text, a missing browser test, a file at its size limit. A bug is not debt: it goes to the issue tracker.

## Open

| ID | Since | Feature | Kind | Where | Cost | Fix size | Why it will cost later | What retires it | Found by | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| TD-1 | *YYYY-MM-DD* | *chart-output* | *written again* | *`harness/x.py:40`* | *Medium (1/1/1)* | *~12 lines* | *<what breaks or slows down>* | *<the change that removes it>* | *review-code.md TD-1* | *low / open / pending* |

`low` was ignored by policy (`bob-review/references/debt-cost.md`); `open` was sent here by the user; `pending` waits for the user (an unattended run found it, or the arbiter judged its fix outside the contract). A later review re-scores an item it makes worse, and a Low item that rises is routed again.

## Closed

| ID | Closed | By | How |
|---|---|---|---|
| *TD-1* | *YYYY-MM-DD* | *<feature or commit>* | *<what retired it>* |
