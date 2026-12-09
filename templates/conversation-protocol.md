# Conversation log format

How the per-phase conversation logs (`<artifact_dir>/<feature-slug>/conversation-<phase>.md`) are written. Used only when `conversation_capture.enabled: true` (`bob/resources/conversation-capture.md`). The orchestrator follows this page, and gives each phase's agent the part it needs (Subagent-side directive, below).

## What a log is

A log is the record of one phase's conversation, oldest first: the orchestrator's gates, anything the user typed, and the questions the phase's agent asked and the answers it got. It records the run and never feeds it. No phase reads a log, and editing one doesn't make anything stale.

There's one log per phase, named for the phase key in `progress.yaml`: `conversation-spec.md`, `conversation-design.md`, `conversation-security.md`, `conversation-plan.md`, `conversation-eval-plan.md`, `conversation-build.md`, `conversation-verify.md`, `conversation-review.md` and `conversation-ship.md`.

## Only ever add

Entries are added at the end and never changed, moved, removed or slipped in between others; an entry's place in the file is its place in time. Timestamps never go backwards. Keep the header block at the top as it is.

To correct an earlier entry, add a new one that names the earlier entry's timestamp and says what was wrong.

## An entry

Each entry starts with a level-2 heading:

```
## <timestamp> · <speaker> · <event-type>
```

- **Timestamp**: UTC, to the second, with a `Z`, e.g. `2026-11-02T14:05:09Z`. No offsets, no fractions of a second.
- **Speaker**: `User` (the person running the pipeline), `Orchestrator` (a gate the orchestrator recorded) or `Subagent (<phase-key>)` (the phase's agent, with the same key as the file name, e.g. `Subagent (design)`).
- **Event type**: one from the table below.

The body below the heading is Markdown. Anything the user said goes in a `>` quote, word for word, so it can't be mistaken for anyone's summary; use a fenced block instead when indentation or formatting matters. Put paths and identifiers in backticks. Keep it short: a faithful record beats a polished one.

Entries are separated by a line holding `---`, with a blank line either side. The first entry also has one above it, separating it from the header.

## Event types

This is a fixed list. If something needs recording that doesn't fit, add a type here and to the orchestrator in the same change; never make one up during a run.

| Event type | Speaker | Written by | When |
|---|---|---|---|
| `phase_start` | Orchestrator | Orchestrator | The phase begins (phase loop step 1). |
| `plan_mode` | Orchestrator | Orchestrator | The plan checkpoint before this phase (`bob/resources/end-of-phase.md` Step C). It goes in this phase's log, not the previous one's. |
| `definition_of_done` | User | Orchestrator | The definition of done the user set or confirmed, item by item, word for word (`templates/definition-of-done.md`). Usually just after `plan_mode`. |
| `user_input` | User | Orchestrator | The original request at Setup, and anything else the user types between gates that steers the run. |
| `subagent_question` | Subagent | Subagent | The agent asks the user something. |
| `user_answer` | User | Subagent | The user's reply, word for word. |
| `subagent_summary` | Subagent | Subagent | The agent's summary as it hands back; exactly one per run of the phase. |
| `grill` | User | Orchestrator | One per `bob-grill` round in design: the questions and the user's answers, word for word. |
| `dod_check` | User | Orchestrator | The result for each definition-of-done item, and what the user confirmed or waived (phase loop step 6). Always before `approval`. |
| `approval` | User | Orchestrator | The user's choice: Approve, Request Changes, Skip or Stop (phase loop step 7). |
| `change_request` | User | Orchestrator | What the user asked to change. Always straight after an `approval` that says `Decision: Request Changes`. |
| `back_prop_decision` | User | Orchestrator | The N, Y, D or V answer in `bob/resources/end-of-phase.md` Step B. |
| `back_prop_edit` | User | Orchestrator | One per earlier document changed after a Y: the file, what changed, and any phases marked stale. |
| `drift_note` | User | Orchestrator | One per D: the user's note about what was left. |
| `phase_end` | Orchestrator | Orchestrator | The last entry of the run, after Step A: status, artefact and tokens. |

So the orchestrator writes `phase_start`, `plan_mode`, `definition_of_done`, `user_input`, `grill`, `dod_check`, `approval`, `change_request`, `back_prop_decision`, `back_prop_edit`, `drift_note` and `phase_end`; the agent writes `subagent_question`, `user_answer` and `subagent_summary`. The user speaks in many entries but writes none.

## Taking turns

Only one writer has a log at a time. In a parallel build each task agent has its own log (`bob/resources/conversation-capture.md`); otherwise it goes in order:

1. The orchestrator creates the log and adds `phase_start`, and `plan_mode` or `user_input` if there are any.
2. It starts the phase's sandbox, giving it the log's path and the directive below, and waits.
3. The agent adds its questions, the answers and its summary as it works.
4. The agent hands back.
5. The orchestrator adds `dod_check`, `approval`, any `change_request`, then `back_prop_decision` with its `back_prop_edit` or `drift_note` entries, and finally `phase_end`.

## Subagent-side directive

With capture on, the orchestrator puts this, word for word, into every phase's sandbox prompt, with the real path filled in:

> ## Conversation capture
>
> This phase's conversation log is at `<absolute path to conversation-<phase>.md>`. Only ever add to the end of it.
>
> 1. Each time you ask the user something, first add a `subagent_question` entry with the question, so it's recorded even if no answer comes.
> 2. As soon as the user answers, and before acting on it, add a `user_answer` entry with their reply, word for word, in a `>` quote.
> 3. As the last thing before handing back, add one `subagent_summary` entry: what you produced, how long it is, the main decisions, and anything left open for the next phase.
>
> Each entry starts `## <UTC timestamp> · Subagent (<phase-key>) · <event-type>` and is separated from the one before by `---` (see `templates/conversation-protocol.md`). Use the phase key exactly, e.g. `Subagent (design)`.
>
> Never change an earlier entry, and never touch entries whose speaker is `User` or `Orchestrator` that you didn't write.

`ship` has no agent; the orchestrator writes all of `conversation-ship.md`.

## Example: a finished design log

```markdown
# Conversation log: Technical design (phase 2)

> Feature: bulk-recipe-import
> Phase: design
> Skill: bob-design
> Artefact: technical-design.md
> Started: 2026-11-02T14:05:00Z
>
> Everything said in this phase between the user, the orchestrator and the phase's agent, oldest first. Entries are only ever added, never changed. The entry format is in `<bob-module>/templates/conversation-protocol.md`.

---

## 2026-11-02T14:05:09Z · Orchestrator · phase_start

`design` starting. Skill: bob-design. Inputs: feature-spec.md, prompt.md.

---

## 2026-11-02T14:05:20Z · Orchestrator · plan_mode

The user reviewed and confirmed the plan as shown: inputs feature-spec.md and prompt.md, output technical-design.md, the thinking model.

---

## 2026-11-02T14:05:41Z · User · user_input

> Reuse the existing `RecipeStore` for writes; don't add a second persistence path.

---

## 2026-11-02T14:07:02Z · Subagent (design) · subagent_question

The spec caps an import at 50 recipes. Two ways to enforce it:

(a) reject the whole import over 50, before any work starts
(b) import the first 50 and report the rest as skipped

Which one?

---

## 2026-11-02T14:07:30Z · User · user_answer

> (a). Partial imports confuse people.

---

## 2026-11-02T14:15:48Z · Subagent (design) · subagent_summary

Wrote `technical-design.md` (410 lines).
- Writes go through `RecipeStore`, per the user at 14:05:41Z.
- Imports over 50 are rejected before any work, per the user at 14:07:30Z.
- Cites `app/imports/limits.py:42` for `MAX_RECIPES_PER_IMPORT = 50`.
- Three options for parsing; the choice is left open as ADR-007.

Open for later phases: ADR-007.

---

## 2026-11-02T14:18:10Z · User · approval

Decision: Approve

---

## 2026-11-02T14:18:22Z · User · back_prop_decision

Decision: N

---

## 2026-11-02T14:18:25Z · Orchestrator · phase_end

Status: completed.
Artefact: technical-design.md (410 lines).
Tokens: input 11,800, output 9,400. Model: <model id>. Est cost: $0.24.
```

## When capture is off

The orchestrator creates no logs, adds nothing to sandbox prompts, leaves every `conversation_artifact:` key out of `progress.yaml` and writes no entries. There's no partly-on state.

## What a log isn't

- **Not where decisions live.** A decision a later phase depends on goes in that phase's artifact (`feature-spec.md`, `technical-design.md` and so on). The log shows it was discussed; the artifact holds it.
- **Not a place for secrets.** If the user pastes a key or password, don't copy it in. Treat every log as if it will be committed, because it usually is.
- **Not something to cite.** Entries have timestamps, not stable IDs, so other artifacts shouldn't refer to them.
