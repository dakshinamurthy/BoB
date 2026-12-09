# The Eval Harness

Part of `bob-eval`; steps named here without a file are in `../SKILL.md`.

The harness is code in the **target project** that runs the feature on golden cases and records the results. The build phase builds it as the first AI task (before any prompt tuning), in the project's own language and test tooling, next to the feature's tests.

## What it must do

1. **Load** `golden-data.json` and select cases by split (`dev`, `holdout`, or IDs).
2. **Run the real feature path** for each case: the same prompt assembly, retrieval and post-processing production uses, called through the project's LLM gateway. Only the model call may be swapped (for recorded responses in CI).
3. **Apply the deterministic checks** from the eval plan.
4. **Call the judge** with the judge prompt and rubric for each judged criterion, and parse its JSON verdict; a verdict that doesn't parse is a judge failure, recorded as such, never a pass.
5. **Write one JSON line per case** to `evals/runs/<run-id>.jsonl`:

   ```json
   {"run_id": "2026-05-05T10-00Z-a1b2c3", "case": "GD-004", "split": "dev",
    "prompt_version": "prompt.md@a1b2c3", "model": "<generation model>", "judge": "<judge model>@judge-prompt-v2",
    "output": "...", "deterministic": {"schema_valid": true, "refusal_flag": false},
    "judged": {"faithfulness": {"score": 4, "confidence": "high", "reasoning": "..."}},
    "latency_ms": 1830}
   ```

6. **Summarise** to stdout: pass rate and mean score per criterion, per split, with the exit code non-zero when a threshold is missed (so CI can gate on it).

## Two ways to run

| Mode | Model calls | Use |
|------|-------------|-----|
| **Live** | Real generation and judge calls | Iterating on prompts; release decisions |
| **Recorded** | Replays stored generation responses; judge still live or replayed | CI regression checks without cost or flakiness |

Secrets come from the environment the project already uses; the harness never writes keys to files or logs.
