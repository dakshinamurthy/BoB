# Definition of Done Protocol

Every BoB phase has a **definition of done (DoD)**: the conditions under which the *user* will accept the phase's output. The user writes it. The agent's own checklists (each skill's self-review and quality gates) are the agent's minimum bar; they never stand in for the user's DoD and never count toward it.

Every phase skill and the orchestrator follow this protocol. In the spike lane (`bob/resources/spike.md`) there is one DoD per feature instead of one per phase: set once at the start, checked once at the end, its evidence one line. It has three moments: **set** before the work starts, **carry** into the work, **check** before approval.

## 1. Set: get the user's DoD before the work starts

Before a phase does any work, it needs a DoD the user stated. Look in this order:

1. **Already recorded for this feature**: `progress.yaml.phases.<phase>.definition_of_done`, set earlier in this run (for example at the orchestrator's plan checkpoint). Show it and ask the user to confirm or change it.
2. **Team default**: `definition_of_done.<phase>` in `.sdlc/config.yaml`, written by the team. Show it and ask the user whether it applies as is, needs additions, or needs removals for this feature.
3. **Nothing recorded**: ask the user directly:

   ```
   Definition of done for <phase>: what has to be true for you to accept this phase's output?
   List the conditions; I'll make each one checkable and confirm it with you.
   ```

What the agent may and may not do while setting it:

- **May** ask questions that make an item checkable ("'fast' — under what latency, measured how?"), point out an item it can't verify itself so the user knows they'll check it, and flag two items that contradict each other.
- **May not** propose, draft or pre-fill DoD items, or treat the skill's own checklist as the DoD. If the user asks "what would you suggest?", say the DoD is theirs to set, and offer the team default from config if one exists.
- **May not** start the phase's work until the user has confirmed the DoD, or has explicitly said there is none for this phase. Record a "none" as `waived: true`; it's the user's call, never the agent's.

Record the confirmed DoD, numbered, with how each item will be checked:

```yaml
definition_of_done:
  set_by: user                      # always user
  set_at: 2026-05-05T08:20:00Z
  waived: false
  items:
    - id: DoD-1
      item: "Every P0 requirement has a Given/When/Then acceptance criterion"
      check: agent                  # agent can verify from the artifact or a command
    - id: DoD-2
      item: "Product owner has read the spec and agrees with the out-of-scope list"
      check: human                  # only a person can confirm
```

When conversation capture is enabled, also append a `definition_of_done` entry to `conversation-<phase>.md` with the items verbatim.

## 2. Carry: the DoD shapes the work

Pass the DoD into the phase's work (the orchestrator includes it in the sandbox prompt). The phase works toward it alongside its own steps. If an item can't be met (missing input, contradicts an upstream decision), raise it with the user during the phase instead of discovering it at the end.

## 3. Check: report every item before asking for approval

Before presenting the phase for approval, report each item:

```
Definition of done — <phase>
  [met]      DoD-1  Every P0 requirement has a G/W/T criterion — feature-spec.md §4, R-001..R-007
  [not met]  DoD-3  Load estimate for the export job — design has no number yet
  [you check] DoD-2 Product owner agrees with out-of-scope list
```

- `met` needs evidence: a file and section, a command and its result, or a test ID. "Looks done" is not evidence.
- `not met` items go to the user before the approval question, with what it would take to meet them.
- `you check` items are the user's to confirm. Ask for each one.

The phase can be approved only when every item is `met` or confirmed by the user, or the user explicitly waives an unmet item. Record the outcome:

```yaml
definition_of_done:
  ...
  result:
    checked_at: 2026-05-05T09:10:00Z
    items:
      DoD-1: met
      DoD-2: confirmed_by_user
      DoD-3: waived_by_user        # with the user's reason, verbatim
```

When conversation capture is enabled, append a `dod_check` entry with the report and the user's decisions.

## Running without a user

The orchestrator's autonomy mode (`bob/resources/autonomy.md`) never sets or waives a DoD; in moderate and aggressive modes it may only check one the user already set.

In a headless run (CI, a background agent), use the DoD already recorded in `progress.yaml` or the team default from config, and check it as above. If neither exists, don't invent one: finish the work, report "No user-defined DoD for <phase>", and leave the phase awaiting the user's DoD and check instead of marking it `completed`.
