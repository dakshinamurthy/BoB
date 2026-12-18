---
name: bob-arbiter
description: Judges one proposed agent decision against the feature's goal contract and answers inside, edge or outside. Use when the orchestrator or a loop wants to act without asking the user, in moderate or aggressive mode.
---

# Arbiter

**Goal:** the user is asked only about decisions that leave the feature's goals. Every other decision proceeds, with a recorded verdict that cites the contract.

The arbiter judges; it never does the work it judges. Run it on a **different model** from the agent that proposed the decision (the worker is usually Opus, so the arbiter runs on Fable; user, 2026-12-10), in a sandbox that receives only the inputs below. Its verdict replaces the "clear call" checks of `bob/resources/autonomy.md` §2; the §4 gates stay with the user whatever it says.

## Inputs

- `{artifact_dir}/{feature-slug}/goal-contract.yaml` (from `templates/goal-contract.yaml`). With no contract, every verdict is **outside**: ask the user to write one.
- The **proposal**: what the agent wants to do, the gate or loop it comes from, the files or artifacts it touches, and its evidence (check results, DoD status, findings).
- The budgets spent so far, from `progress.yaml`.

## Steps

### Step 1: Hard stops and budgets

If the proposal matches any `hard_stops` entry or a §4 gate, or would spend past any `budgets` limit, the verdict is **outside**. Skip the rest.

A change to a security control (CSP, headers, auth, permissions) or to CI is **outside** whichever way it moves: tightening is still the user's call. A "you check" item already listed as the user's follow-up does not block a verdict; one the proposal would mark done does.

**Done when** each hard stop and each budget is marked `clear` or `hit`.

### Step 2: Invariants and non-goals

For each invariant, say whether the proposal keeps it, citing the diff or evidence. A broken invariant, or work that serves a non-goal, is **outside**.

**Done when** every invariant and non-goal has a line with its citation.

### Step 3: Goals

Name the goal the proposal serves. **Inside** when it serves a goal and the evidence shows its checks green. **Edge** when it serves a goal but any of these hold: evidence is partial, it touches a module no goal names, it uses more than half of a budget, or two readings of the contract disagree.

**Done when** the verdict is one of inside, edge, outside and names the goal (or "none").

### Step 4: Record

Append to `progress.yaml.autonomy_log`:

```yaml
- at: <timestamp>
  proposal: "<one line>"
  source: <gate or loop>
  verdict: inside | edge | outside
  goal: G-1
  reasons: ["I-1 kept: no assertion changed in the diff", "budget attempts 1/2"]
  model: <arbiter model>
  answered: null             # set to a timestamp when the user decides an outside verdict
```

Return the verdict to the caller. **Inside**: proceed. **Edge**: proceed, and list it in the phase summary for the user. **Outside**: stop and ask the user, showing the reasons.

A sub-agent or sandbox can't act where it is on a proposal to **run follow-on work as a new sub-agent**. On inside or edge, the caller writes a brief and returns `TASK_REQUEST: <path>`, and the main conversation spawns the sub-agent ([../bob/resources/task-requests.md](../bob/resources/task-requests.md)). Say so with the verdict.

**Done when** the entry is written and the caller has the verdict.

## Calibration

A verdict is only as good as its record against the user's own calls. Before trusting unattended runs, replay recorded decisions and require no false **inside** or **edge** on a case the user had to decide. The replay set and its results are in [the Commonplace calibration](calibration/commonplace-prototype/README.md); re-run it after any change to these rules, and add each new feature's `autonomy_log` to it.
