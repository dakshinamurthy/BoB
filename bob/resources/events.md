# Events and the Digest

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

The loops in `loops.md` start from **events**. The orchestrator reads them from one append-only log per feature and tells the user what happened in a **digest**, so the user reads one page instead of answering a stream of questions.

## 1. The event log

`{artifact_dir}/{feature-slug}/events.jsonl`, one JSON object per line, never rewritten except for `status`:

```json
{"type": "ci_red", "ref": "e2e (preview)@a0c5636", "detail": "FAILURE", "pr": 6, "at": "<timestamp>", "status": "open"}
```

Every event has `type`, `ref` (unique with `type`: a repeat of the same pair is not written), `at` and `status`; `detail` and `pr` are optional.

| type | ref | Written by |
|------|-----|-----------|
| `ci_red`, `ci_green` | `<workflow>/<job>@<sha7>` | `scripts/bob-events.py collect`, once per check and commit |
| `verify_red` | `<gate>@<sha7>` | planned: `bob-verify`, per red gate |
| `finding` | `<review file>#<finding id>` | planned: `bob-review`, per Minor or Major finding |
| `design_change` | `<decision id>` | planned: `end-of-phase.md` Step B |
| `test_weakened`, `dependency_added`, `schema_changed`, `ci_changed`, `outside_footprint` | `<path>@<sha7>` | `scripts/bob-guard.py --feature-dir`, per flagged file (`guard.md`); written already `escalated`, since no loop may clear one |

Only the CI and guard events are written today; until the planned writers exist, the orchestrator starts those loops from the skill's report directly.

`status` moves `open` → `handled` (a loop took it, with `loop: <id>`), `escalated` (the arbiter or a broken loop sent it to the user), or `ignored` (a green event, or one the user dismissed). Change it with `python3 scripts/bob-events.py mark --feature-dir <dir> --ref <ref> --status <status> [--loop <id>]`; nothing else rewrites the file.

## 2. The runner

The runner is the orchestrator in a headless run (`autonomy.md` §5), started on a schedule (`/schedule` in Claude Code) or by the user saying "run the loops". With neither, nothing collects events:

0. Before the first run of the night, run the handoff check (`unattended.md`). Don't start until it prints `ready`.
1. Collect: `python3 scripts/bob-events.py collect --feature-dir <dir> --repo <owner/name> --pr <n>`.
2. For each `open` red event, oldest first, mark it `handled` with the loop id and start that loop (`loops.md` §1). When the loop breaks or the arbiter answers outside, mark it `escalated`. `collect` records green events as `ignored` already.
3. Write the digest: `python3 scripts/bob-events.py digest --feature-dir <dir>`.
4. On the run's last pass, write the night report: `python3 scripts/bob-night-report.py --feature-dir <dir> --repo <path>` (`night-report.md`).

`collect` reads every check on the PR, required or not, and stops adding events once the PR is merged or closed because its head commit no longer changes. One loop runs at a time per feature, so two loops never edit the same files. A run that finds no open event only writes the digest.

## 3. The digest

`{artifact_dir}/{feature-slug}/digest.md`, rewritten on every run, in this order:

- **Waiting for you:** escalated events, broken loops, loops awaiting a push, and `outside` arbiter verdicts without `answered`.
- **Edge calls the agents made:** every `edge` verdict with its reasons. The user can overturn any of them (`autonomy.md` §3).
- **Resolved by the loops:** closed loops and their hops.
- **Open events:** what the next run will pick up.

Show the digest at the start of the next session with the user, before anything else.
