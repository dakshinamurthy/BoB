# Autonomy Modes

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

BoB stops at human gates. The **mode** decides who answers each gate: the user, or the orchestrator on the user's behalf. Set it in `.sdlc/config.yaml` → `autonomy.mode`, or for one run by saying "run in moderate mode"; the user can switch mode at any gate, and the switch is recorded.

| Mode | Who answers a gate |
|------|--------------------|
| **conservative** (default) | Always the user. BoB as it has always run. |
| **moderate** | The orchestrator, when the call is **clear** (§2); the user, when it's **ambiguous**. |
| **aggressive** | The orchestrator always makes a yes or no call (§3), except the gates no mode delegates (§4). |

## 1. The gates

| Gate | Where | Delegable |
|------|-------|-----------|
| Run, defer or skip a deferrable phase | `deferrable-phases.md` §1 | yes |
| Approve a phase | loop step 7 | yes |
| Approve a build task | build step 3 | yes |
| Back-propagation: upstream impact? | `end-of-phase.md` Step B | only "no impact" (§4) |
| Plan checkpoint: confirm the next phase | `end-of-phase.md` Step C | yes |
| Grill question (design) | `bob-design` Step 4 | yes, for questions with a recommended answer that cites the code, an ADR or the spec |
| Questions a sandbox raised | any report | yes, by taking its recommended answer |
| Re-run after Request changes | loop step 7 | yes, once per phase or task |

## 2. When a call is clear

When the feature has a `goal-contract.yaml`, ask `bob-arbiter` instead of running these checks yourself: **inside** is a clear yes, **edge** is a yes listed in the phase summary, **outside** goes to the user. The checks below are its fallback when no contract exists.

The orchestrator may answer **yes** (approve, run, confirm, take the recommendation) only when every check holds:

1. Every item of the user's definition of done is `met` with evidence, or was waived by the user. No `you check` item is outstanding.
2. Every **Done when** of the skill's steps is met in the sandbox's report, and the goal brief's measures are all met.
3. The checks are green: tests, lint, type check, audit; for `build`, the trace test; for `verify`, all three gates.
4. No finding is Critical or High, and no review verdict is `Block` or `Request Changes`.
5. No open question lacks a recommended answer, and no recommendation contradicts the spec, the design, an accepted ADR or an earlier user answer.
6. Nothing needs a gate from §4.

It may answer **no** (request changes, re-run) when a check fails for a reason the next run can fix, and it names that reason.

**Moderate**: if any check fails and the fix isn't obvious, or two checks point different ways, the call is **ambiguous**: ask the user, showing which check failed.
**Aggressive**: decide anyway. Approve when §2 holds; otherwise request changes once with the failing check named; if the re-run still fails, stop the phase as `blocked` and tell the user, rather than looping.

## 3. Recording every delegated call

Each answer the orchestrator gives is recorded, so the run stays auditable:

```yaml
phases:
  plan:
    approval:
      by: agent                    # or user
      mode: moderate
      decision: approve
      evidence: ["DoD-1 met: tasks.md Coverage Check", "all Done when met", "checks green"]
      at: <timestamp>
```

Also append it to `conversation-<phase>.md` as an `autonomy_decision` entry when conversation capture is on, and list every delegated call in the phase summary the user sees. The user can overturn any of them; overturning one reopens what it approved.

## 4. Gates no mode delegates

These always go to the user, in every mode:

- **Signing off a prototype.** Which version is right is the user's call; no mode picks one.
- **Setting a definition of done.** It's the user's by definition. A spike has one DoD for the whole feature, asked once at the start (`spike.md` §1). To run unattended, the user sets every phase's DoD up front (at the first plan checkpoint, or `definition_of_done.<phase>` in config). A phase with none recorded asks, even in aggressive mode.
- **Applying any upstream edit** (back-propagation `[Y]`), superseding an ADR, or changing a requirement.
- **Accepting a red verification gate or an eval gap**, or waiving a DoD item.
- **Anything that leaves the machine**: pushing, opening PRs or issues (`ship`), and shipping without `security` or `review`.
- **Destructive actions**: deleting files or data outside the task, rewriting history.
- **Security**: any Critical or High finding, and any change to a security control or to CI, whichever way it moves.

## 5. Interacting with other rules

- **Deferrable phases**: in moderate and aggressive modes, the run/defer/skip answer follows `phase_policy:` when set; otherwise moderate asks, and aggressive runs the phase.
- **Headless runs** (`definition-of-done.md`, "Running without a user"): a delegated gate is answered by the mode; a §4 gate leaves the phase waiting for the user. Before an unattended run, the handoff check (`unattended.md`) makes sure every §4 gate it can foresee is already answered.
- **Spike lane**: prototype sign-off and keep-or-throw are never delegated (`spike.md` §7).
- **Stopping**: the user can say "stop" or switch to conservative at any time; the orchestrator finishes the current step's record and waits.
