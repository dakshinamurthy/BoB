# Spike Lane

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

The spike lane is the default for a new feature. It builds the smallest working version straight in the app, lets the user try it, and keeps or throws it away. Only a kept feature can move into the full pipeline.

Why: on a small app the full pipeline wrote specs, designs, test plans and per-task evidence for features that were later removed. Assumptions made before anyone used the feature were mostly wrong. Building first and writing down only what survives costs less.

```mermaid
flowchart LR
    P[prototype, 1-3 rounds] --> B[thin build] --> T[user tries it]
    T -->|keep| K[kept] -.->|optional| PR[promotion: full pipeline]
    T -->|throw away| X[branch deleted]
```

*Caption: the spike lane; only the user's sign-off, the keep-or-throw call and promotion are gates.*

## 1. Start

1. Ask what to build; keep the user's words verbatim.
2. Ask for the **definition of done once**, for the whole feature: what has to be true for the user to keep it. Same rules as `templates/definition-of-done.md` §1 (the user writes it, BoB only makes items checkable). There is no per-phase or per-task DoD in this lane.
3. Create a short-lived feature branch (`source-control.md`); one feature per branch holds in both lanes. Create a `progress.yaml` with `lane: spike`. No other artifact files.

**Done when** the feature, its DoD and the branch are recorded.

## 2. Prototype

Run `bob-prototype` to make an HTML prototype of the screens or flow. Take at most three rounds of feedback, then ask the user to sign off. If they want a fourth round, the idea isn't settled: ask whether to keep going or drop it.

**Done when** the user signs off on the prototype, in words, recorded in `progress.yaml.prototype`.

## 3. Thin build

Build the signed-off prototype in the app, on the feature branch:

- **Tests**: one end-to-end smoke test per user flow the prototype shows; unit tests only where logic branches. Follow the test and scope rules in `economy.md`.
- **No documents**: no `feature-spec.md`, `technical-design.md`, ADRs, `test-plan.md`, `tasks.md` or per-task progress records.
- **Guards stay**: the project's lint limits (`templates/readable-code.md`), render-as-text for user content, and whatever else CI already enforces. These are cheap and automatic.
- **Security**: as set by `exposure` in `.sdlc/config.yaml` (see `config-schema.md`).

**Done when** the smoke tests pass and lint is clean.

## 4. Try it: keep or throw away

1. Check the DoD once, item by item; evidence follows `economy.md` §2.
2. Record the result as one line: `evidence: "DoD 1-3 met: smoke tests pass, list shows saved note; DoD 4 user to check"`.
3. Ask the user to try the feature, then: **keep** or **throw away**.
   - **Throw away**: ask before deleting the branch; record `decision: thrown_away` with their reason.
   - **Keep**: record `decision: kept` and merge the spike branch, with the user's OK for the push, PR and merge. The PR body is a few lines: what the feature does and how it was tried. Full PR write-ups (`bob-ship`) are for promoted features only.

**Done when** the user's keep-or-throw decision is recorded.

## 5. Promotion (kept features only)

After a keep, offer promotion once: "Run the full pipeline on this feature?" On yes, run `spec`, `design`, `plan`, `security` and `review` against the code that exists: each describes and checks what was built rather than planning it from scratch. `build` runs only for the gaps those phases find. On no, the feature stays a spike; the user can promote it later.

**Done when** the user has accepted or declined promotion.

## 6. What works, and stays

HTML prototypes signed off before any code, so the user reacts to something real before anything is built. Automated guards (lint limits, render-as-text, CI checks) instead of written rules that someone has to remember. One feature per branch, so a feature can be kept or thrown away whole. These came out of the retrospective that created this lane; keep them when changing it.

## 7. Autonomy

Autonomy modes (`autonomy.md`) apply to the spike lane's gates the same way, except: prototype sign-off and keep-or-throw are always the user's, because they are judgements about whether the feature is wanted.
