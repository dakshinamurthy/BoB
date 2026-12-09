# Grill Seeds

Part of `bob-design`; steps named here without a file are in `../SKILL.md`.

Seed `bob-grill`'s design tree (Step 4) with every decision the implementation depends on and every gap the spec leaves open. Look up anything the code or artifacts already answer; only decisions go to the user.

**Decisions the design must make**
- Data: shape, where it lives, who owns it, retention, migration of existing records, what happens to in-flight data on rollout
- API: endpoints, request and response shapes, versioning, error codes and what the UI shows for each
- Components and state: structure, where state lives, loading / empty / error states
- Validation, defaults and limits (with units: sizes, timeouts, page sizes)
- Naming (endpoints, tables, events, flags)
- Reuse versus build, and which existing pattern to follow
- Rollout: feature flag, who sees it first, how to turn it off

**Spec gaps to close**
- Requirements without a checkable acceptance criterion; numbers without units or targets
- Error, empty, permission-denied and partial-failure behaviour for every flow
- Contracts between stacks the spec assumes but doesn't state
- AI features: what the model may and may not do, and what happens when it's wrong or unavailable
- Anything Step 3 left as an open question
