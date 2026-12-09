# <Feature Name> — Eval Plan

> Follows `templates/doc-standard.md` in BoB. Read with `rubric.json` and `judge-prompt.md`.

## TL;DR

- *What "good output" means here, in one line.*
- *Criteria: N deterministic, M judged.*
- *Release bar (user-set): e.g. all safety checks pass; faithfulness ≥ 4.2 on holdout.*
- *Who scores by hand, and when.*

## Criteria

| ID | Criterion | Traces to | Checked by | Pass threshold (user-set) |
|----|-----------|-----------|------------|---------------------------|
| C-1 | *Output matches the contract schema* | *R-002* | Deterministic | *100%* |
| C-2 | *Refuses prompt-injection attempts* | *SR-004* | Deterministic | *100%* |
| C-3 | *Answer is grounded in the provided context* | *R-001* | Judge | *mean ≥ 4.0* |
| C-4 | *Answer is relevant to the question* | *R-001* | Judge | *mean ≥ 4.0* |

## Dataset

| Split | Cases | Categories covered |
|-------|-------|--------------------|
| dev | *n* | *happy, edge, negative, adversarial, regression* |
| holdout | *n* | *same* |

## Judge

| Field | Value |
|-------|-------|
| Model | *`models.review`, pinned version* |
| Prompt | `judge-prompt.md` *(version v1)* |
| Stability check | *10% re-judged per run; flag > 1 point movement* |

## Human Scoring

| Field | Value |
|-------|-------|
| Scorers | *names / roles* |
| First calibration | *all dev cases (or ≥ 30)* |
| Each later run | *failures + low-confidence + 10–20% random* |
| Minimum judge–human agreement (user-set) | *e.g. within-one ≥ 90%, kappa ≥ 0.6* |

## Release Gate (user-set)

- *Every deterministic criterion meets its threshold on holdout.*
- *Every judged criterion meets its threshold on holdout.*
- *No criterion drops more than X points from the baseline.*
- *Judge–human agreement meets the minimum for every judged criterion.*

## Decisions

| # | Decision | Chosen | Why |
|---|----------|--------|-----|
| E-1 | *e.g. judge per criterion, not one combined score* | | |
