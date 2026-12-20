# Review Phases (`security` and `review`)

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

These use `models.review` to provide an independent review perspective. It must be a different model from `models.generation` (and from the session's own model when `generation` is unset): a model reviewing its own output tends to agree with it. If `models.review` names the same model, stop and ask the user for another before launching the reviewer. The user may accept the same model in words, for example when only one is available; record that under `phases.<phase>.review_model_waiver` with their reason, and say in the review's TL;DR that the review was not independent.

**`security` — Security Review (after Technical Design):**
1. Read `models.review` from config (default `claude-opus-5-5`). Apply the different-model rule above.
2. Gather `feature-spec.md` (including the §11 **Security Challenge & Callouts** from spec), `technical-design.md`, and `prompt.md` (if `ai_driven: true`).
3. Launch a sandboxed subagent with `bob-security` SKILL.md and all context. The subagent runs **read-only** (see `platforms.md`) using the review model.
4. The subagent MUST **resolve or explicitly waive every `SC-NNN` spec callout** in its findings table (concern → finding ID → resolution).
5. Present the verdict (Approve / Request Changes / Block), top findings, the resolution status of each spec callout, and the explicit hand-off notes for downstream phases (user flows, test plan, implementation, code review).
6. If **Block** or **Request Changes** with high-severity findings, the user may re-run `design` with the security feedback before proceeding. For AI-driven features, this typically includes refining `prompt.md` (system prompt, untrusted-content wrapping, tool definitions, refusal rules).
7. Once approved, the orchestrator passes `security-review.md` (especially the **Hand-Off Notes** section) and the *hardened* `prompt.md` into every subsequent phase.

**`review`:**
1. Read `models.review` from config (default `claude-opus-5-5`). Apply the different-model rule above.
2. Gather all prior artifacts plus the feature's changed source and test files (the feature-branch diff in each non-skipped repo). Run the guard on that diff (`guard.md` §2) and pass its flags to the reviewer.
3. Launch a sandboxed subagent with `bob-review` SKILL.md and all context.
4. The subagent runs **read-only** (see `platforms.md`) using the review model. The reviewer MUST consult `security-review.md` and explicitly call out security findings (traditional + AI / LLM) in its report (see `bob-review` Step 4 / Step 6).
5. Present the verdict and findings. If "Request Changes" or "Block", the user may re-run `build` for the affected tasks.
