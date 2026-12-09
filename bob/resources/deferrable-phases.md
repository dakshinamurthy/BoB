# Deferrable Phases

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

While prototyping, the user may want the core loop working before paying for hardening. So only the phases that produce the thing run unconditionally; the phases that harden it are offered, and can be **deferred** until the basics are locked in.

| Kind | Phases | Behaviour |
|------|--------|-----------|
| **Core** | `spec`, `design`, `plan`, `build` | Always run; nothing later works without them |
| **Deferrable** | `security`, `eval-plan` (AI only), `verify`, `review` | Offered each time; run now, defer, or skip |
| **Optional** | `ship` | Run only when the user asks |

A skill's `manifest.json` marks this with `"is-required": true` (core) or `false`.

## 1. Ask before each deferrable phase

In moderate or aggressive mode this question follows `autonomy.md` §5. With `exposure: personal` in config, `security` is skipped without asking unless the user asks for it (`config-schema.md`).

At the plan checkpoint (`end-of-phase.md` Step C), before collecting the definition of done, ask:

```
Next is <phase>: <one line on what it protects against>.
  [R] Run it now
  [D] Defer it: carry on, and I'll offer it again once the basics are locked in
  [S] Skip it for this feature
```

Use `phase_policy.<phase>` from `.sdlc/config.yaml` when set (`run`, `defer`, `ask`; default `ask`) and say which policy applied. Record the answer verbatim:

```yaml
phases:
  security:
    status: deferred              # or skipped, or in_progress on Run
    decision: { choice: defer, said: "<user's words>", at: <timestamp> }
```

A deferred phase gets no definition of done yet; it's collected when the phase actually runs.

## 2. What deferring changes downstream

- **Inputs that don't exist yet.** A phase whose manifest lists a deferred phase's output (for example `plan` reading `security-review.md`) runs without it and says so in its report: "No security review yet; security test cases will be added when it runs."
- **`verify` deferred.** `build` completes when its tasks are done; the report says the app has not been verified.
- **`review` deferred.** The pipeline is not complete; the summary lists the feature as "built, not reviewed".

## 3. Catch up once the basics are locked in

Offer every deferred phase again, as a list the user picks from, when any of these happens:

1. `build` completes (the basics now work);
2. the user says the basics are locked in, or asks what's left;
3. on resume, when deferred phases exist and no core phase is pending;
4. before `ship`.

```
Basics are in place. Deferred phases:
  - security (deferred after design): reviews the design for security risks
  - review (deferred after build): independent review of the code
Run which now? [all / pick / not yet]
```

A caught-up phase reads the **current** pinned artifacts, not the ones that existed when it was deferred, and runs its normal loop: definition of done, run, approve, end of phase. Its findings flow back through back-propagation as usual; anything it changes upstream (a new security test case, a design edit) marks the phases that read the old version stale, and the user decides whether to re-run them.

## 4. Guardrail before shipping

`ship` doesn't start while `security` or `review` is `deferred` or `skipped` unless the user confirms in words that the change ships without it; record their words in `phases.ship.decision`. Code that only runs locally is the user's call; code that leaves the machine gets an explicit choice.
