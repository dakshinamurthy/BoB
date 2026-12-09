# Conversation capture

Part of the orchestrator; steps named here without a file are in `../SKILL.md`.

Off unless `conversation_capture.enabled: true` in `.sdlc/config.yaml`. When it's on, every exchange with the user during a run is written to a log, one per phase, at `{artifact_dir}/{feature-slug}/conversation-<phase>.md`. The logs record the run; they don't feed it. No phase reads them, and editing one never makes a phase stale.

### One file per phase

Each is named for its phase key in `progress.yaml`:

| Phase | Log |
|---|---|
| spec | `conversation-spec.md` |
| design, including the grill | `conversation-design.md` |
| security | `conversation-security.md` |
| plan | `conversation-plan.md` |
| eval-plan (AI features only) | `conversation-eval-plan.md` |
| build, all tasks | `conversation-build.md` |
| verify | `conversation-verify.md` |
| review | `conversation-review.md` |
| ship | `conversation-ship.md` |

At Setup, create each one from `{bob.module_path}/templates/conversation.md`, filling in its placeholders (`{{bob_module_path}}` is `bob.module_path`). Skip `conversation-eval-plan.md` when the feature isn't AI-driven. Then add the user's original request (Setup step 4) to `conversation-spec.md` as a `user_input` entry.

### Entry format

`{bob.module_path}/templates/conversation-protocol.md` defines it all: how an entry looks, every event type, who writes which, the append-only rule and a full example. Read it once and follow it exactly.

### Who writes what

Two writers share the logs, never the same file at the same time. In a serial run they take turns. In a parallel build (`parallel-build.md`) each task agent writes its own `conversation-build-T-NNN.md`, and the orchestrator links it from `conversation-build.md` when the task merges or stops.

| Writer | Event types |
|---|---|
| Orchestrator | `phase_start`, `plan_mode`, `definition_of_done`, `user_input`, `grill`, `dod_check`, `approval`, `change_request`, `back_prop_decision`, `back_prop_edit`, `drift_note`, `phase_end` |
| The phase's agent, in its sandbox | `subagent_question`, `user_answer`, `subagent_summary` |

The user speaks in many entries but never writes one; every entry is added by the orchestrator or the agent.

### Telling the agent

The agent can only write its three event types if it knows where the log is and how to add to it. So, for every phase, the orchestrator puts the agent instructions from `templates/conversation-protocol.md` (§ Subagent-side directive) word for word into the sandbox prompt, with the log's absolute path filled in. They go straight after the skill's instructions and before the earlier artifacts (`sandboxes.md`, What to Pass to Each Sandbox, item 7).

### When it's off

No log files are created, no agent instructions are added to sandbox prompts, `progress.yaml` has no `conversation_artifact:` keys, and the orchestrator writes no entries. Nothing about it shows anywhere; there's no partly-on state.
