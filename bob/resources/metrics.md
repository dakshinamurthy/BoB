# Metrics records

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

The dashboard (`dashboard.md`) can only measure what `progress.yaml` records. Write these fields as the work happens; never back-fill a guess. A missing value shows as "—" on the dashboard, which is better than a wrong one.

## What to record

```yaml
feature:
  slug: url-notes
  lane: spike                      # spike | full
  started_at: 2026-12-02T09:10:00Z # first request
  outcome: in_progress             # in_progress | shipped | thrown_away
  merged_at: null                  # when the feature reached main (shipped)
  ended_at: null                   # when it was thrown away
  sessions: [254deb44]             # first 8 characters of each Claude Code session id that worked on it
phases:
  spec:
    started_at: 2026-12-02T10:00:00Z
    completed_at: 2026-12-02T11:30:00Z
autonomy_log:                      # one entry per gate, the user's as well as the agent's
  - {gate: "spec approval", by: user, decision: approve, asked_at: 2026-12-02T11:00:00Z, at: 2026-12-02T11:30:00Z}
  - {gate: "T-001 approval", by: agent, decision: approve, at: …, overridden: true, override: "user reverted: icon was wrong"}
escaped_defects:                   # bugs found after the feature was signed off or merged
  - {found_at: 2026-12-04, ref: "issue #12", summary: "wrapped slugs not joined", harness_update: "PR #31: slug join added to the golden set"}
```

- **Timestamps** are ISO date-times in UTC. A date alone is accepted but makes durations coarse.
- **Gates**: log every gate, including the ones the user answers. `asked_at` is when BoB stopped and asked; `at` is the answer. Their difference is time the work waited on a person.
- **Overrides**: when the user reverses a call the agent made, set `overridden: true` on that entry and say what changed. The override rate is how far autonomy can be trusted.
- **Sessions**: one feature per session, and usually several sessions per feature (`economy.md` §4). Add the session id when a session starts work on the feature. Without it, the dashboard guesses from which `.sdlc/<feature>/` files a session touched.
- **Harness updates**: every escaped defect gets a `harness_update` (the commit or PR that would have caught it, or `"none: <reason>"` from the user); see `retro.md`. One without the field counts as open on the dashboard.
- **Rework** needs no new field: it is counted from `prototype.versions` and `back_propagation_log`.

## Retro actions

In `retro.md`, the "Change for next time" items are actions. When one lands, end its line with `(landed: <commit or PR>)`. The dashboard counts the ones that have not landed.

**Done when** every phase that ran has both timestamps, every gate has an entry, and the feature's outcome is set when the iteration ends.
