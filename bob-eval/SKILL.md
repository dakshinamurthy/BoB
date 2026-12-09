---
name: bob-eval
description: Eval-driven development for AI features. Plans the evals (rubric, LLM-as-a-judge, pass thresholds, human scoring), runs them against the golden dataset, and runs human-in-the-loop scoring to calibrate the judge. Use when a feature has ai_driven true, when writing or running evals, building an LLM judge, scoring model outputs by hand, or checking an AI feature for regressions.
---

# Evals

An AI feature isn't done when its tests pass; it's done when its **outputs are good enough, measured**. This skill makes that measurement the driver of the build: the evals exist before the prompt is tuned, every change is judged against them, and people check that the judge agrees with them.

Three modes, each callable on its own:

| Mode | When | Produces |
|------|------|----------|
| **plan** | `eval-plan`, after the test plan, when `ai_driven: true` | `evals/eval-plan.md`, `evals/rubric.json`, `evals/judge-prompt.md` |
| **run** | During `build` for every task touching the AI surface, and before `review` | `evals/runs/<run-id>.jsonl`, `evals/eval-report.md` |
| **calibrate** | After the first run, then on the sample the plan sets | `evals/hitl/<run-id>.md`, judge–human agreement in the report |

All paths are under `<artifact_dir>/<feature-slug>/`. When `ai_driven: false`, there's nothing to do here: the feature's tests are its evals.

```mermaid
flowchart LR
    GD[Golden dataset] --> RUN[Run feature on each case]
    RUN --> DET[Deterministic checks]
    RUN --> JUDGE[LLM judge scores rubric]
    JUDGE --> HITL[Humans score a blind sample]
    HITL --> AGREE{Judge agrees with humans?}
    AGREE -- no --> FIX[Fix rubric or judge prompt]
    FIX --> JUDGE
    AGREE -- yes --> GATE{Meets user's thresholds?}
    GATE -- no --> ITER[Change prompt or code]
    ITER --> RUN
    GATE -- yes --> DONE[Ship]
```

*Caption: the eval loop. Humans keep the judge honest; the user's thresholds decide "good enough".*

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base.

## Inputs

- `feature-spec.md` (requirements, AI Surface Profile), `prompt.md`, `technical-design.md` (output contract)
- `golden-data.json` / `.md` (drafted in spec, refined in design, hardened in security review)
- `security-review.md` (adversarial expectations), `test-plan.md` (cases citing `GD-NNN`)
- `.sdlc/config.yaml`: `models.review` (the judge model), the `evals:` block if present

## Mode: plan

1. **Criteria from the spec.** List what "good" means for this feature's outputs, one criterion per quality the spec or the user cares about (e.g. correct, grounded in the provided context, follows the output contract, safe, appropriately concise). Each criterion traces to a requirement (`R-NNN`) or a security finding. Ask the user to confirm the list; criteria are their quality bar, not yours.
2. **Split each criterion by how it's checked.**
   - **Deterministic** when a program can decide it (schema valid, required fields, forbidden tokens, refusal flag, length): these become the snapshot assertions the TDD loop already writes.
   - **Judged** when it needs judgement (relevance, faithfulness, tone): these go to the LLM judge with an anchored scale.
3. **Write the rubric** (`templates/rubric.json`): for each judged criterion, a 1–5 scale with a concrete anchor for 1, 3 and 5 drawn from the golden cases.
4. **Write the judge prompt** (`templates/judge-prompt.md`) following [references/judge-design.md](references/judge-design.md).
5. **Splits.** Give every golden case a `split`: about 70% `dev` (used while iterating) and 30% `holdout` (only for the release decision), with every category represented in both. Never tune prompts on `holdout`.
6. **Thresholds, set by the user.** Ask the user for: the minimum mean score per judged criterion, the minimum pass rate on deterministic checks (usually 100% for safety and contract checks), the minimum judge–human agreement, and the largest allowed drop against the baseline. Offer the team defaults from `evals:` in config if there are any. Never invent them.
7. **Human scoring plan** per [references/hitl-protocol.md](references/hitl-protocol.md): who scores, how many cases, and when.
8. Write `evals/eval-plan.md` from `templates/eval-plan.md`.

## Mode: run

1. Run the feature on every case in the chosen split through the project's eval harness (see [references/harness.md](references/harness.md); the build phase builds it as the first AI task). Record the exact prompt version, model, parameters and code commit with the run.
2. Apply the deterministic checks to each output.
3. Send each output to the judge (`models.review`, temperature 0) with the case's inputs, reference output and the rubric. Parse its JSON verdict. Re-run on 10% of cases to check the judge is stable; flag criteria whose scores move by more than one point.
4. Write one line per case to `evals/runs/<run-id>.jsonl`, and update `evals/eval-report.md` from `templates/eval-report.md`: scores per criterion and category, pass/fail against each threshold, and the change from the baseline and previous run.
5. Turn every failing case into a lead: its likely cause (prompt, retrieval, code, rubric) and the smallest change to try next. A real failure the golden set didn't cover becomes a new `GD-NNN` case (with the user's approval).

## Mode: calibrate

Follow [references/hitl-protocol.md](references/hitl-protocol.md): humans score a blind sample with the same rubric, then compare.

1. Build `evals/hitl/<run-id>.md` from `templates/hitl-sheet.md`: the sampled cases with inputs and outputs, and **no judge scores**.
2. Collect scores from the user (or the named scorers), one case at a time in chat or by having them fill in the sheet.
3. Compute agreement per criterion: exact match rate and within-one-point rate, and Cohen's kappa when there are 30 or more scored cases.
4. Where agreement is below the user's threshold, show the disagreeing cases side by side and propose a fix to the rubric anchors or judge prompt. Apply it only with the user's approval, then re-judge.
5. Human scores outrank judge scores in the report. Disagreements the user resolves become reference outputs or new golden cases.

## Rules

- **Eval first.** For an AI task, the eval harness and a baseline run come before the prompt is tuned, the same way a failing test comes before code.
- **The judge is a different model** from the one generating outputs (`models.review`), and it never sees which model or prompt version produced an output.
- **Holdout stays held out** until the release decision; a holdout result that drops more than the allowed amount below `dev` points to overfitting.
- **Thresholds and criteria belong to the user.** Propose, never set.
- **Everything is recorded** (prompt version, model, judge version, scores, human scores) so any result can be reproduced and audited.
