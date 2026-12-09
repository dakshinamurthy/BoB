# Project dashboard

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

`scripts/bob-dashboard.py` writes one self-contained HTML page for managers: how each feature's stages are progressing, its latest retro, and where tokens went.

```bash
python3 scripts/bob-dashboard.py --project ~/Commonplace --session-cwd <folder Claude ran in> --out dashboard.html
```

- **Summary** (for leadership): features shipped, thrown away and in progress; median lead time; tokens per shipped feature; escaped defects, and how many of them have no harness update yet (`retro.md`); bypass and drift flags from the guard (`guard.md`); days the work waited on people; agent calls the user reversed; retro actions not yet landed.
- **Flow and leaks** (for managers): one row per feature with a bar of its phases (sized by duration when `started_at` and `completed_at` are recorded), lead time, waiting on people, and five leak counts (the fifth is guard flags, highlighted from 1), highlighted past a threshold. A parallel build adds one line per wave under the bar, with a chip per task (hover for attempts, PR and why it stopped) and any footprint clash highlighted. Leaks are rework (prototype versions after the first, plus back-propagations) from 3, DoD waivers from 2, any reversed agent call, any escaped defect. Repeated rework means the idea wasn't settled before building; repeated waivers mean a gate is ceremony; reversals mean autonomy is set too wide.
- **Feature scorecards:** one card per feature with the numbers below. Pass `--feature <slug>` to show one feature only.
- **Retros:** each feature's first three findings and its open actions.
- **Tokens:** per Claude Code session, and charged to the feature whose `.sdlc/<feature>/` files it touched most (or the one whose `feature.sessions` names it). A session's total includes the sub-agents it started, shown in their own column. A session that spans features is charged to one, which is the cost of not keeping one feature per session. The Compactions column counts how often a session's context filled up and was summarised; anything above 0 is highlighted, because the session should have handed off there (`economy.md` §4).

The numbers are only as good as the records: `metrics.md` lists the fields to write. A value that isn't recorded shows as "—". A `progress.yaml` that isn't valid YAML shows as a red row: fix the record, never hide it. Use these as process signals, not scores for people.

Run it at the end of each iteration, before the retro (`retro.md`), and share the page.

## Refreshing the page

The page is a snapshot: it shows the records as they were when the script ran, and says when that was under its title. To follow a feature while it's being built, add `--watch <seconds>`:

```bash
python3 scripts/bob-dashboard.py --project ~/Commonplace --feature url-notes --watch 60 --out dashboard.html
```

The script then keeps running, rewrites the page at that interval, and the open page reloads itself. Stop it with Ctrl-C; the last page stays, and stops reloading into anything new. The shortest interval is 5 seconds, because each rewrite re-reads every session log. Use the snapshot, not a watched page, for the copy you share.

## Feature scorecard

One card per feature, built by `scripts/bob_scorecard.py` from that feature's `progress.yaml` and `events.jsonl` on this machine. Nothing is shared between machines: a feature worked on from two computers shows only what each one recorded. A highlighted row has passed the threshold given here.

| Group | Number | Read from | Highlighted when |
|-------|--------|-----------|------------------|
| Before the build | Phases done | `phases.*.status` | — |
| | Time spent before the build: the share of phase time in prototype, spec, design, security, plan and eval-plan | phase `started_at` / `completed_at` | under 30% once build onward has an end time: decisions were left to the build |
| | Prototype rounds | `phases.prototype.versions` | more than 3 |
| | Earlier documents changed later | `back_propagation_log` | 3 or more |
| | Definition of done waived; phases skipped or deferred; review not independent | `definition_of_done.waived`, phase status, `review_model_waiver` | any |
| While agents built | Tasks done | `phases.build.tasks` | — |
| | Fix loops, their attempts, and broken loops | `loops` (`loops.md` §4) | any broken loop |
| | Parallel tasks retried and escalated | `phases.build.parallel.waves[].agents` | any escalated |
| | Red CI checks | `ci_red` events | 3 or more |
| | Bypass and drift flags, by kind | guard events (`guard.md`) | any |
| | Verification; eval release gate | `verify`, `evals.release_decision` | red, a red gate accepted, or an accepted eval gap |
| Decisions | Gates answered by the user and by the agent; agent calls reversed; edge and outside calls | `autonomy_log` | any reversal |
| | Work waited on a person; longest wait; oldest open question | `asked_at` to `at`, and unanswered entries | longer than 2 hours |
| | Waiting on you now | unanswered `ask` or `outside` entries, and phases marked waiting | any |
| Cost and after | Lead time, tokens, tokens per finished task | `feature.*`, session logs | — |
| | Sessions | `feature.sessions` | — |
| | Escaped defects; escaped with no harness update | `escaped_defects` | any |

The 2-hour threshold is the response time to aim for on a decision an agent is waiting on: the longer a question stays open, the more work is built on a guess.
