# Reviewing the code

Part of `bob-review`; steps named here without a file are in `../SKILL.md`.

The reviewer reads the changed source against the design, the security review and the tasks, and works through every section below. Every finding names its file and line. Security findings cite their CWE, OWASP or `LLM0X` reference.

### 5a: Does it do what was designed?

- Is the behaviour the one `technical-design.md` describes?
- With the feature flag off, does nothing change?
- Is every branch of every dispatcher or router reachable, and right?
- Do function signatures, return types and data shapes match the tests and the design's contracts?
- Is it finished? No stubs, no values hardcoded just to pass a test, no `TODO: implement`; every acceptance criterion in `tasks.md` for the stacks in scope is met. The only TODOs left are for things that couldn't be checked (a dependency, an API, a secret), and the task report lists them.

### 5b: Security

Every Critical, High and Medium finding in `security-review.md` must be dealt with in the code.

#### 5b.1: General

- Every new endpoint, and every background job that handles user data, requires sign-in. (CWE-306)
- Every read and change of a record checks this caller's permission on this record, using the caller's identity; no tenant can reach another's data by guessing an ID. (CWE-639, CWE-862)
- No query is built from strings, whatever the query language. (CWE-89, CWE-78, CWE-90, CWE-643, CWE-1336)
- Output is escaped for where it lands; no user- or model-derived text is inserted as raw HTML or evaluated. (CWE-79, CWE-95)
- CSRF, CORS, CSP, cookie flags and TLS verification are unchanged or tighter. (CWE-352, CWE-942, CWE-1021, CWE-295)
- Outside URLs go through the safe-fetch helper, with private, local, metadata and `file:` addresses blocked; redirects only go to allowed places. (CWE-918, CWE-601)
- Uploads are checked by content type and size, and file paths are never built from user-supplied names without normalising. (CWE-434, CWE-22)
- No secrets, keys or internal hostnames in code, logs, errors or analytics. (CWE-798, CWE-532, CWE-209)
- Secrets are compared in constant time, and tokens come from a secure random source. (CWE-208, CWE-338)
- No broken cryptography (MD5, SHA-1, DES, RC4, ECB) where security depends on it. (CWE-327, CWE-328)
- New endpoints are rate-limited, and sign-in throttling doesn't reveal which accounts exist. (CWE-307, CWE-204)
- Writable fields are limited by an allow-list. (CWE-915)
- Untrusted data is never parsed with formats that build objects. (CWE-502)
- No race between a permission check and the write it guards; replayable actions use idempotency keys. (CWE-367, CWE-294)
- Turning the flag off never loosens a security check.

#### 5b.2: Code that talks to a model

Whenever code builds a prompt, calls a model or agent, or uses a retrieval store:

- **LLM01, direct**: user text is inside the untrusted-content delimiters, closing delimiters in it are escaped, and nothing user-editable reaches the system instructions.
- **LLM01, indirect**: everything the model reads that the user didn't type (documents, files, web pages, tool results) is wrapped as untrusted, including tool results going back in; tool calls don't follow retrieved text alone.
- **LLM02**: model output is shown with the same escaping as user content; tool arguments are checked against a strict schema on the server; generated URLs go through the same SSRF and redirect checks; generated code, SQL or shell runs only sandboxed, with the caller's own least privileges.
- **LLM03**: writes to retrieval stores require sign-in and permission; user content isn't used for training without consent.
- **LLM04**: token and spend caps per user and tenant; callers can't choose the model or cost settings on expensive paths; agent loops have limits and a stop switch.
- **LLM05, packages**: every new dependency passes the registry check in `bob-build/references/secure-by-default.md`. A package that can't be verified, or looks like a lookalike of a known one, is **Critical**.
- **LLM05, invented APIs**: every function, class and constant used exists in the pinned version of its library. One that can't be confirmed from the library's docs or source is **Critical**; this is among the commonest faults in generated code.
- **LLM06**: prompts hold no secrets, keys, internal hostnames, other tenants' data or personal data the provider isn't approved for; the instructions can't be recovered through errors, debug output or asking.
- **LLM07**: tools are narrow, check their own inputs on the server and act with the calling user's permissions.
- **LLM08**: destructive actions need a human-approval token, and the code raises the error the `TC-SEC-AI-` test expects without one; each tool call is logged.
- **LLM09**: AI output is labelled where the design says; decisions with legal or safety weight are made by a person or a fixed rule.
- **LLM10**: the instructions never appear in debug output, logs or errors; bulk access to stored embeddings is limited and logged.
- Every model call goes through the project's gateway.

#### 5b.3: Always Critical

Any of these is a Critical finding:

- user- or model-derived content inserted as raw HTML;
- `eval`, `new Function` or the like on anything derived from input;
- a shell command built from input;
- TLS verification turned off;
- CSRF, CORS or CSP loosened without the security review's approval;
- a provider SDK called directly, bypassing the gateway;
- a hardcoded key, secret or credential.

### 5c: Performance

- No query per row in a loop (N+1).
- No unbounded loops or result sets; limits where they're needed.
- No outside call on the request path without a timeout.
- Caching used where the design expects it.
- Query cost is bounded, for example by capping how many groups or items one request can ask for.

### 5d: Code quality

- Follows the codebase's existing conventions and patterns.
- No dead code or unreachable branches.
- Names are clear and consistent with the rest of the code.
- No needless duplication.
- Errors are handled the way the codebase already handles them.

### 5d.1: Readability (`templates/readable-code.md` in BoB)

- The linter enforces the readable-code limits and passes; every limit exceeded has a `limit:` reason (missing: **Major**).
- Each module's job fits in one sentence and matches its entry in `docs/architecture.md`.
- No wrapper, base class, factory, interface or option with only one real use (**Minor**; **Major** when it hides behaviour).
- Plain control flow: no metaprogramming, reflection or type tricks where a plain function would do.
- Comments explain why, linking the `D-N` decision or ADR, never what; no commented-out code.
- Trace test (§3): the main user action takes six hops or fewer, and every file on the way is on the map (if not: **Major**).

### 5e: Nothing else breaks

- Existing API responses keep their shape, or the change is documented.
- With the flag off, existing behaviour is exactly as before.
- No side effects on other features.
- Existing tests still pass.

### 5f: Tests match the code

- Every function and branch is covered by at least one test.
- The tests' assertions match what the code actually does.
- No code path is left without a test.

### 5g: The product's own words

- Names, comments, user-facing text and docs use the product's terms for its concepts (from `GLOSSARY.md` or the knowledge base's style guide), one term per concept.

### 5h: The knowledge base (when one is loaded)

- The code follows the style guide where tooling doesn't already enforce it (imports, naming, logging, translations).
- Each concern uses the pattern the knowledge base documents for it (validation, error responses, integrations, accessibility); cite the pattern ID for any mismatch.
- No known bug pattern reappears in the code touched.
- Hardcoded values match the constants the knowledge base documents.
- No unrelated changes the style guide rules out in feature work, such as converting files or rewriting nearby code.

### 5i: Scope

- Every event, metric and alert the design puts in the MVP is in place, with the properties it names.
- Every `N-` rule in the spec's Must Not table still holds; name the test or diff evidence for each.
- Nothing was added that the design doesn't put in the MVP: no extra integration, dependency, event, dashboard or alert.

### 5j: The debt this change adds

Each item here is also listed in the review's **Tech debt** section (Step 5). Use the list of existing names from Step 2.

- **Written again**: a function, constant or helper that already exists outside the diff (same job, another name or file). **Minor**; **Major** when the two copies can give different answers for the same input (two readers of one source, two formulas for one value).
- **Built twice in the change itself**: one rule worked out in two places, even when the results agree today.
- **Bent around a limit**: code shaped by a test, an import order or a line limit rather than by its job (a call made through a module so a test's stub won't see it; a function kept in the wrong module because of an import cycle, offered again under its old name).
- **Kept after its replacement landed**: a fallback, an old path or a flag the change made unnecessary.
- **Data in code that changes over time**: prices, limits, lists of names that belong in configuration or a data file.
- **Rules with no evidence**: thresholds or judgement rules (what to flag, what counts as risky) with no test against real cases.
- **Close to a limit**: a file within 10% of a readable-code limit, so the next change must split it (note it, with the file).
- **Settled late**: a file rewritten three or more times on the feature branch (`git log --follow` on the branch), a sign its design isn't settled.
