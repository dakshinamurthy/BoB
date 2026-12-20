# Night Report

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

An unattended run (`unattended.md`) can produce more work in a night than a person can read before lunch. The digest (`events.md` §3) says what happened to the loops. It doesn't say what was built, what now needs a decision, or which parts to trust. The night report does. A script puts it together from the records and git, so an agent can't word it more kindly than the evidence allows.

```bash
python3 scripts/bob-night-report.py --feature-dir <artifact_dir>/<feature-slug> [--repo <path>] [--since <iso time>] [--run-id <id>] [--out <file>]
```

The run's window is `progress.yaml.unattended.started_at` to `ended_at`, and its id `unattended.run_id` (`unattended.md`); without an id, it is the start time as `YYYYMMDD-HHMM`. Work done with the user after `ended_at` isn't the run's, so it is left out. A time written with no zone is the machine's local time.

## 1. Two pages, two readers

The user reads the morning after as a director first and an engineer second. A director wants to know where the feature stands and what only they can settle. An engineer wants the evidence. One page for both buries the first under the second, so there are two files in `<artifact_dir>/<feature-slug>/runs/<run-id>/`:

| File | Reader | Holds | Length |
|---|---|---|---|
| `report.md`, the **brief** | Director | The status line, where the mission stands (§2), what to decide (§2), what to hand an engineer (§3) | One screen, however much the night built |
| `detail.md`, the **detail** | Engineer | Every task's evidence, every call an agent made alone, every commit no task declared (§4) | Grows with the night |

With `--out`, the brief goes to that file and the detail beside it as `<name>-detail.md`.

Both pages use the same shape: a table with one short line and one class per row, and a numbered **Notes** list under it for the rows that need explaining. Text the table cuts short is whole in its note. No diff, file list or acceptance criterion appears in the brief.

## 2. The brief: see, then decide

**Status line.** `HOLD` when any decide row is **Blocking**; otherwise `GO`. It also counts the open questions and the signals for an engineer. Open questions don't hold the feature: the agent asked and carried on.

**Where the mission stands** is a table read straight from the records:

| Row | From |
|---|---|
| Run, Stopped because | `unattended.started_at`, `ended_at`, `ended_because` |
| Pipeline | each phase's `status` in `progress.yaml`, in pipeline order |
| Tasks | tasks that landed in the run, out of the tasks in `tasks.md` |
| Verify | the feature's latest verify run, else the last wave's |
| Review | the review's `verdict` and `findings` counts |
| Time | hours against `budgets.wall_clock_hours` |
| Cost | dollars measured from the Claude Code session logs: every model call made in the repo or its worktrees during the run, deduplicated by message id and priced at list prices (`scripts/bob_run_cost.py`), against `budgets.dollars_per_run` when set. Falls back to the phases' token estimates only when no call is found |
| Undeclared work | commits in the run that name no task |

**Decide** lists what only the user can settle, most pressing class first:

| Class | Rows | Why this class |
|---|---|---|
| **Blocking** | an escalated event (`events.md` §1), an unanswered **outside** verdict, a task agent that stopped, a phase `awaiting_user` | These are the gates `autonomy.md` §4 never delegates. The feature can't move until each is answered. |
| **Open question** | a question an agent held for the user (`held_for_user` in `autonomy_log`); a tech-debt item the review left for the user (an **outside** verdict with `source: review debt TD-N`: a Medium item, or a High one whose fix the arbiter couldn't allow) | The agent carried on, so something is provisional until the answer. Debt never holds a feature: until answered it stays `pending` in `docs/tech-debt.md`. |
| **Housekeeping** | a held question whose `effect_until_answered` starts with "none" | The agent itself says nothing waits on it. Answer it last. |

Each row's note gives the full text, the detail on record, what happens if nothing is done, and the record it came from.

## 3. The brief: hand to an engineer

The director doesn't read diffs. They need to know what kinds of risk the night raised and where, so they can pass the checking on. Each signal appears once, with the tasks that raised it:

| Signal | Class | Raised when |
|---|---|---|
| `tests edited` | Check | A task changed lines in a test file that existed before the run, not just added lines |
| `outside footprint` | Check | A task changed a file outside its **Footprint** |
| `not verified` | Check | A task landed, but no verify run covers it, or the run isn't green |
| `untested` | Check | A test case the task plans is named neither in the test code its commits added nor in its report |
| `unverified claim` | Check | A criterion is ticked in `tasks.md` and the task report cites no evidence for it, or there is no report |
| `unfinished` | Check | A task in the run isn't done |
| `edge call` | Check | The arbiter ruled **edge** on a decision about the task |
| `own tests edited` | Housekeeping | A task changed lines in a test file an earlier task of the same run created |
| `no task report` | Housekeeping | A task landed with no report in `runs/<run-id>/` |
| `records disagree` | Housekeeping | `tasks.md` and `progress.yaml` give the task different statuses |

A signal is a prompt to look, as with the guard (`guard.md`), not proof of a fault. The section ends with how many calls agents made alone and a link to the detail.

## 4. The detail

| Section | From | What it's for |
|---|---|---|
| 1. Task by task | `tasks.md`, the task's report, its commits, its verify run | A table of every task (what it built, its size, its class), riskiest first, then each task's flags, requirements, criteria count, tests, commits, files and evidence. |
| 2. Calls made on your behalf | `autonomy_log` entries since the start, **edge** first | The audit trail. Reasons are in the notes; the user can overturn any call (`autonomy.md` §3). |
| 3. Work no task declared | `git log` on the feature branch | Commits that name no task in `tasks.md`. Merges from the base branch are expected and left out. |

A task's class is **Unfinished** when it isn't done, else **Clean**, **Flagged**, or **Flagged (high)** at a score of 8 or more. The score orders the table and nothing else: size (80 or more lines changed), touching a migration, schema, auth, security, CI or lock file, each signal, more than one attempt, and an edge call all raise it. Files under `.sdlc/` are the features' own records; they are counted apart and never raise it.

Criteria are listed one by one only when some are ticked and some aren't. The only words from an agent are the open TODOs in its task report, quoted as **Agent says**. Everything else is a fact the script read.

## 5. What it needs

- **A task report per task**, saved by `bob-build` (Step 7) to `runs/<run-id>/T-NNN.md` in a headless run. Without it, every ticked criterion shows as an unverified claim.
- **Task ids in commit subjects.** Parallel build's merges name the task branch already (`parallel-build.md` §6). In a serial build, name the task in the message.
- **`ended_at` on the run** (`unattended.md`), so later work with the user isn't counted as the night's.

## 6. When it runs

At the end of the run, after the last digest (`events.md` §2), and again whenever the user asks. At the start of the next session, show the brief right after the digest, and offer the detail only when the user asks for it or picks up a signal. It reads the branch as it is now, so a report run later still covers the whole window.

**Done when** `report.md` and `detail.md` exist in `runs/<run-id>/` and the user has seen the brief.
