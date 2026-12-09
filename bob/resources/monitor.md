# Live monitor

`scripts/bob-monitor.py` is a small local web page for watching BoB features while they run and sending actions back to Claude Code. The dashboard (`dashboard.md`) is the after-the-fact report; the monitor is the live view.

```bash
python3 scripts/bob-monitor.py --project ~/Commonplace [--project …] [--port 4191] [--permission-mode acceptEdits]
```

Open the URL it prints. The token is in the URL fragment, so it never reaches the server's logs.

## What it shows

One card per project, refreshed every 4 seconds from `.sdlc/*/progress.yaml`:

- each feature's lane, outcome, autonomy mode and build tasks done
- one chip per phase, with **waiting** phases highlighted
- in a parallel build, one line per wave with a chip per task agent (merged, running, or stopped with its attempt count) and any footprint clash (`parallel-build.md` §9)
- what the feature is waiting on you for: a phase whose status contains `wait`, `blocked`, `asked` or `needs_user`, an `autonomy_log` entry with `decision: ask` or `outside` and no `answered`, or a parallel-build task that used up its attempts (`escalated` or `stopped`)

A Runs card lists every action started from the page, with its prompt and live output.

## Actions

Each button starts one headless `claude -p` in the project folder (`scripts/bob_actions.py` holds the prompts). Every prompt starts with `/bob`, so the run loads BoB's orchestrator skill rather than improvising from the record. The skills must be installed where Claude Code finds them (`~/.claude/skills/bob*` or the project's `.claude/skills/`); until they are, the page shows an error and the server refuses runs.

| Action | Prompt |
| --- | --- |
| Approve / Reject | Answers the decision the feature is waiting on, records it in `progress.yaml`. Reject needs a reason. |
| Resume phase | Resumes the feature at the chosen phase from its record. |
| Build with BoB loop | Carries a feature from its signed-off prototype through spec → review, headless, with `bob-arbiter` answering gates (`loops.md`). Shown only when the prototype is signed off, the mode is moderate or aggressive and `goal-contract.yaml` exists; otherwise the page says which is missing. |
| Draft goal contract | Drafts `goal-contract.yaml` from the template for you to review; it approves nothing. |
| Send | Any instruction, prefixed with the feature name. |
| Start feature | Starts a new BoB feature from a one-line idea. |

## Safety

- Listens on 127.0.0.1 only. Every API call needs the token and a same-origin request, so another site open in the browser can't start runs.
- Runs only in the project folders given on the command line, and only for feature names that are plain slugs.
- Each run gets `--add-dir` for BoB's own folders (the checkout the installed skills link to, and the project's `bob.module_path`), so it can read BoB's rules outside the project.
- `--permission-mode` is passed to each run (default `acceptEdits`). In that mode a run can edit files but not run shell commands, so phases that need git or the test suite (a build) stop and say so; run those in an interactive session. A run in that mode stops at any tool call that needs approval; BoB's own gates still apply, so an **outside** decision comes back to the page as waiting instead of going ahead.
- Runs live in memory: restarting the monitor forgets the list, not the work.
