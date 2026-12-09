# Loops

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

A **loop** hands work from one skill to the next without the user in between. Loops run only in moderate or aggressive mode and only when the feature has a `goal-contract.yaml`; otherwise each trigger below is reported to the user as a suggestion.

## 1. The loops

| Trigger | Runs | Then |
|---------|------|------|
| Any CI check on the feature's PR finishes red | `bob-fix` on the failing check | delta review |
| `bob-verify` reports a red gate | `bob-fix` on each failing test | `bob-verify` again |
| A review finding is Minor or Major | a `docs/issues/` entry, then `bob-fix` | delta review |
| A design decision changed after `security` ran, and the user applied that edit | `bob-security` on that decision only | back to the phase that changed it |

**Delta review** is `bob-review` in PR mode, scope "delta since `reviewed_sha`"; the loop closes when it approves.

**Pushing ends the unattended part.** A fix is committed locally; pushing it so CI can re-run leaves the machine, so the loop pauses as `awaiting_push` and the digest asks the user. After the push, the next CI result continues the same loop.

A red gate goes to the user only when its loop breaks (§3): the loop gets the first attempts, and accepting the gate red stays the user's call. A Critical or High finding and opening a GitHub issue never start a loop (`autonomy.md` §4).

## 2. Every hop asks the arbiter

Before each hop, send `bob-arbiter` the proposal: the trigger, the skill about to run, the files it may touch and the evidence so far. **Inside** runs the hop. **Edge** runs it and lists it in the digest. **Outside** stops the loop and asks the user with the arbiter's reasons.

## 3. Budgets and the circuit breaker

Each loop instance has an id (`loop-<trigger>-<n>`) and counts its attempts against `budgets.attempts_per_loop` in the contract (default 2). The loop **breaks** and escalates to the user when any of these hold:

- the attempts are used up and the trigger still fires;
- a hop creates a new failure that was green at the loop's start (the `bob-fix` before-and-after table shows it);
- the same file is changed back and forth by two hops;
- the arbiter answers outside.

A broken loop leaves its last commit in place, uncommitted work in a WIP commit on the loop's branch (`source-control.md`, Safe git work), and the reason recorded.

## 4. Record

In `progress.yaml`, beside `autonomy_log` (`progress-and-costs.md`):

```yaml
loops:
  loop-ci-1:
    trigger: "CI check 'e2e (preview)' red at a0c5636"
    hops:
      - {skill: bob-fix, fix: gh-12, verdict: inside, result: green, at: <timestamp>}
      - {skill: bob-review, mode: pr-delta, verdict: inside, result: approve, at: <timestamp>}
    attempts: 1
    status: closed            # open | awaiting_push | closed | broken
    broken_reason: null
```

Every closed and broken loop appears in the phase summary the user sees.

Loops start from events in `events.jsonl`, and every result reaches the user through the digest (`events.md`).
