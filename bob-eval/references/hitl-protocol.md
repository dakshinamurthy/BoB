# Human-in-the-Loop Scoring

Part of `bob-eval`; steps named here without a file are in `../SKILL.md`.

People score a sample of outputs with the same rubric the judge uses. Their scores do two jobs: they **calibrate the judge** (does it agree with us?) and they **outrank it** wherever the two disagree.

## Who and how many

The eval plan names the scorers (usually the feature's product owner plus one engineer) and the sample:

| Moment | Sample |
|--------|--------|
| First calibration, after the baseline run | Every dev case, or at least 30 |
| Each later run | Every failing case, every judge score with `confidence: low`, and a random 10–20% of the rest |
| Release decision | A random sample of the holdout split, plus every holdout failure |

## Blind scoring

- Scorers see the inputs, the output, the reference output and the rubric, and **never** the judge's score or reasoning.
- Present cases in random order, and don't reveal which prompt version produced them.
- Each judged criterion gets a 1–5 score and an optional one-line comment. "Can't tell" is allowed and recorded as such.

In chat, present one case at a time and wait for the scores before showing the next. Or hand over `evals/hitl/<run-id>.md` for the scorer to fill in and read it back.

## Agreement

Per criterion, over the cases both scored:

- **Exact agreement**: share of cases with the same score.
- **Within-one agreement**: share of cases at most one point apart.
- **Cohen's kappa** (weighted), when 30 or more cases are scored: agreement corrected for chance.

The eval plan holds the user's minimum agreement. Below it, the judge isn't trusted for that criterion: show the disagreeing cases side by side, propose a rubric or judge-prompt fix, re-judge, and re-check. Until it passes, that criterion is scored by people only.

With two or more human scorers, report their agreement with each other too; if people don't agree, the rubric is the problem, not the judge.

## What the scores feed

- Human scores replace judge scores in the eval report for the cases they cover.
- A case where people and the judge disagree, once the user settles it, gets a reference output or becomes a new golden case.
- Every score is stored with scorer, time, run ID and rubric version, so the result can be audited later.
