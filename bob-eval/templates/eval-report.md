# <Feature Name> — Eval Report

> Updated by `bob-eval` (run mode) after every run. Each run's raw results are in `runs/<run-id>.jsonl`.

## TL;DR

- *Verdict against the release gate: Pass / Not yet.*
- *The criterion furthest from its threshold, and why.*
- *Change since the baseline and the previous run.*
- *Next change to try.*

## Latest Run

| Field | Value |
|-------|-------|
| Run ID | *…* |
| Split | *dev / holdout* |
| Prompt version | *prompt.md@commit* |
| Generation model | *…* |
| Judge | *model@judge-prompt version* |

## Scores vs Thresholds

| Criterion | Threshold | Baseline | Previous | Latest | Status |
|-----------|-----------|----------|----------|--------|--------|
| C-1 Contract | *100%* | | | | *pass / fail* |
| C-3 Grounded | *≥ 4.0* | | | | |

```mermaid
xychart-beta
    title "Mean judged score per run"
    x-axis [baseline, run-2, run-3]
    y-axis "score" 1 --> 5
    line [2.8, 3.6, 4.1]
```

*Caption: progress toward the threshold across runs (replace with real values).*

## By Category

| Category | Cases | Deterministic pass | Mean judged |
|----------|-------|--------------------|-------------|
| happy | | | |
| edge | | | |
| negative | | | |
| adversarial | | | |
| regression | | | |

## Judge–Human Agreement

| Criterion | Cases scored | Exact | Within one | Kappa | Trusted? |
|-----------|--------------|-------|------------|-------|----------|
| C-3 | | | | | *yes / people only* |

## Failures and Next Steps

| Case | Criterion | What went wrong | Likely cause | Next change |
|------|-----------|-----------------|--------------|-------------|
| GD-… | | | *prompt / retrieval / code / rubric* | |

## New Golden Cases Proposed

| From | Why | Approved? |
|------|-----|-----------|
