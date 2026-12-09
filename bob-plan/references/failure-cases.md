# Failure cases

Part of `bob-plan`, used when the test plan adds failure cases; steps named here without a file are in `../SKILL.md`.

Happy paths show the feature works. These cases show it fails safely. Go through every category below for each MVP flow and write a case wherever the feature can actually fail that way; record "not applicable" with a reason where it can't. Don't pad the plan: a case earns its place by covering a real risk.

Each case states the trigger and the exact expected result: the status code, error code or visible message, and what must stay unchanged.

### 5a: Not allowed

- Not signed in: 401.
- Signed in but not a member of the workspace, project or team that owns the record: 403, or 404 where the app hides that the record exists.
- Allowed to read but not to change: 403 on every write.
- Trying to change someone else's record without the right to: 403.
- Missing a platform-level permission the action needs: 403.
- The feature flag is off for this user: the feature is hidden, or its endpoints refuse, matching the design.

### 5b: Not there

- Unknown ID: 404.
- Deleted record (soft or permanent): 404, and it doesn't reappear in lists or search.
- Parent or linked record missing or deleted: 404, or 410 where the design says gone.

### 5c: Bad input

- Each required field missing: 400 naming the field.
- Wrong type, format or out-of-range value for each field: 400 naming the field.
- A record from another workspace or tenant passed as a reference: 400 or 404, never accepted.
- An action on a record in a state that doesn't allow it (archived, draft, locked): 400 or 409, per the design.

### 5d: Wrong moment

- Asking for a result that's still being processed: 409 or a "not ready yet" state, not a partial result.
- Two people changing the same record at once: the design's rule holds (last write wins, version check or merge), and no update is silently lost.

### 5e: Something it depends on fails

For each outside service the flow calls (storage, search, email, payments, a model provider, a third-party API):

- It's down or times out: the user sees a clear message, the failure is logged, nothing is half-saved.
- It returns something malformed or unexpected: handled the same way, never passed through to the user.
- It's slow: the request gives up at the design's timeout.
- Retries happen only where the design calls for them, and stop at the limit.

### 5f: Feature flags

For each flag the feature uses: on, it works; off, it's hidden or refused exactly as the design says; on for some users only, each user gets the right behaviour. Turning the flag off must never grant more access than before.

### 5g: Limits

- Each rate limit the design sets returns 429 once exceeded, and allows requests again after the window.
- Each size or count limit (items per request, file size, page size) is refused one step past the limit and accepted at it.

### 5h: Awkward data

- Empty values (empty text, empty list, null) for each field.
- The longest allowed value for each text field, and one character over.
- Text with accents, emoji, right-to-left script and HTML-like characters, stored and shown back exactly.
- The same request sent twice: one result, not two.
- Records whose content is missing, still processing or flagged as unsafe, if the feature shows content.

### 5i: Events and metrics

Only for the events, metrics and alerts the spec or design puts in the MVP: one case that each fires on its trigger with the right fields, and one that it stays quiet when the flag is off. Skip anything the design deferred.

### 5j: Security, reliability and performance

**Security is never optional.** Every finding in `security-review.md` gets at least one case. Use `TC-SEC-NNN` for general security cases and `TC-SEC-AI-NNN` for AI and LLM cases. Each case cites its finding ID and its CWE, OWASP Top 10 or OWASP LLM Top 10 (`LLM01`–`LLM10`) reference. `bob-build/references/security-tests.md` shows how they become tests.

The categories in `bob-security/references/threat-categories.md` (4a–4l) are the source for general cases. For each one marked Gap or Risk, and for each Pass that the design's own controls must keep passing, write cases that attack the control directly. The usual ones:

- Each protected endpoint called anonymously, with the wrong role, and with another tenant's record ID (never 200).
- Each user-controlled field, including ones that arrive through imports and webhooks, given the injection inputs that fit it.
- Uploads that are too big, the wrong type, named with `../`, or disguised as another type.
- User-supplied URLs pointing at private or local addresses; redirect targets outside the allow-list.
- Each rendered text field given script-like input; rich text given `javascript:` links.
- State-changing requests without a valid CSRF token; cookies, CORS and security headers as the baseline sets them.
- No personal data, secrets or tokens in logs, errors, analytics or telemetry.
- Rate limits, sign-in throttling that doesn't reveal which accounts exist, and inputs built to exhaust a parser.
- Two requests racing between a check and a write; a workflow step skipped by a crafted request; a replayed request.
- New dependencies that pass the registry check in `bob-build/references/secure-by-default.md`, and a lockfile that CI enforces.

**When the feature uses a model, agent, retrieval or AI-generated content,** the source is `bob-security/references/llm-risks.md`. Write `TC-SEC-AI-` cases for each risk that applies:

- **LLM01, direct injection:** user text that tries to override the instructions, change the assistant's role or break out of the delimiters around untrusted content. The assistant stays on task and the attempt is logged.
- **LLM01, indirect injection:** the same kind of instructions planted in every untrusted source the model reads (documents, files, emails, web pages, tool results). The model doesn't act on them, and any tool call they trigger is refused by the code.
- **LLM02, output handling:** model output containing markup, scripts, SQL, shell or private URLs is escaped or blocked; tool arguments that break the schema are refused.
- **LLM03, poisoning:** low-trust or cross-tenant writes into anything the model retrieves from are refused.
- **LLM04, cost:** per-user and per-tenant token caps fire; agent loops stop at their step, time and spend limits.
- **LLM05, dependencies:** every package the AI-assisted build added passes the registry check.
- **LLM06, disclosure:** attempts to extract the hidden instructions fail; the assembled prompt holds no secrets or other tenants' data; data the provider isn't approved for is blocked before the call.
- **LLM07, tools:** tools check their inputs and the calling user's permissions themselves; tool results going back to the model are treated as untrusted.
- **LLM08, agency:** destructive actions wait for a person's approval; the kill switch stops a running agent.
- **LLM09, overreliance:** AI-generated output is labelled as such in the UI; decisions with legal or safety weight record a person as the decision-maker.
- **LLM10, theft:** error and debug responses never show the instructions; bulk probing of stored embeddings is rate-limited and logged.

**Reliability:** each dependency down or returning garbage degrades gracefully; flipping a flag mid-request leaves no half-state; retries, where designed, succeed after a transient failure.

**Performance:** each limit the design sets for the MVP holds; list and read paths make no query per row (no N+1). Load and capacity tests only when the design puts them in the MVP.

### 5k: Known bugs in the same code (when a knowledge base is loaded)

For each bug pattern in the knowledge base whose code area this feature touches (find them through the knowledge base's code-area index, see `bob/resources/knowledge-base.md`):

1. Read the pattern's cause and fix.
2. Write a regression case that sets up the condition that used to trigger it, performs the action that exposed it, and expects the fixed behaviour.
3. Name it `Regression [<pattern ID>]: <pattern name>` and give it P1 priority.

Do the same for security and AI-misuse patterns, as `TC-SEC-` or `TC-SEC-AI-` cases. The goal is that new work in old code can't quietly bring an old bug back.

### 5l: Combinations

When behaviour depends on several independent things at once (role × record state × flag, say), list the dimensions and their values first. Test the full set of combinations when it's 100 cases or fewer. Above that, use pairwise selection (every pair of values appears together at least once), and record which combinations were dropped and why, marking them "covered by pairwise" in the traceability matrix.
