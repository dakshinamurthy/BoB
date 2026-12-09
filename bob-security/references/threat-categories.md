# Threat categories

Part of `bob-security`, used in Step 4 of `../SKILL.md`.

Go through all twelve categories below against `technical-design.md` and `feature-spec.md`. Give each one a status:

- **N/A**: the feature has nothing in this area. Say why in a line.
- **Pass**: the design already handles it. Cite where.
- **Gap**: the design doesn't say how it's handled.
- **Risk**: the design handles it, but not well enough for the data involved.

Every Gap and Risk cites the section of the design or spec it concerns and its CWE or OWASP Top 10 reference, and goes on to Step 6 for a mitigation. The questions under each category are prompts, not a checklist to tick: answer the ones that apply to this feature.

### 4a: Signing in

- Can anyone reach confidential data without signing in?
- Does the feature reuse the app's existing sessions and tokens, or invent its own?
- If a stronger check (a second factor, re-entering a password) guards this data elsewhere, does it guard it here too?
- Are any new credentials stored with a slow one-way hash (argon2, bcrypt, scrypt)?
- Does the feature add a recovery, reset or single-sign-on flow? If so, the design must cover it explicitly, including `state`, PKCE and `nonce` for OAuth and OIDC.

### 4b: Permissions

- Does every endpoint that reads or changes a record check that this user may touch this record, not just that they're signed in? (CWE-639, CWE-862)
- Can any query return another tenant's rows, including in search, exports, background jobs and AI retrieval?
- Do sharing links, delegated admin or "act as" features stay inside their limits?
- With the feature flag off, is access the same or stricter than before?

### 4c: Untrusted input

- Are all database queries parameterised, with no user text built into query strings? (CWE-89)
- Is user text kept out of shell commands, or passed only as separate arguments? (CWE-78)
- Are templates, regular expressions, GraphQL and search queries safe from injected syntax?
- Are writable fields limited by an allow-list, so a request can't set fields it shouldn't? (CWE-915)
- Do uploads check the real file type from its content, cap the size and keep the file away from code execution?
- Are user-supplied URLs fetched only after checking the resolved address against private and local ranges? (CWE-918)
- Can a redirect parameter send users to another site? (CWE-601)
- Is untrusted data parsed only from safe formats such as JSON, never from formats that can build objects (pickle, Marshal, unsafe YAML)? (CWE-502)

### 4d: Output

- Is everything shown in a page escaped for where it lands (HTML, attribute, URL, script)? (CWE-79)
- Does rich text or Markdown rendering strip `javascript:` links and embedded frames?
- Is the Content-Security-Policy unchanged or tighter?
- Do error messages avoid echoing what the user sent?

### 4e: Sensitive data

- Is confidential data encrypted in transit and at rest?
- Can a secret end up in the repository, a log line or an API response?
- Does the feature collect only the personal data it needs, and is each flow written down?
- Do backups, exports and caches get the same protection as the source data?
- Does data move between regions or tenants? If so, who approved it?

### 4f: Cryptography

- Is any broken algorithm (MD5, SHA-1, DES, RC4) used for security?
- Are tokens and identifiers generated with a secure random source, not a general-purpose one? (CWE-338)
- Are keys stored and rotated the way the rest of the platform does it?
- Are signatures and tokens compared in constant time? (CWE-208)

### 4g: Browser protections

- Do state-changing requests need a CSRF token or a `SameSite` cookie? (CWE-352)
- Do new cookies set `HttpOnly`, `Secure` and `SameSite` like existing ones?
- Does CORS avoid wildcard origins on requests that carry credentials?
- Are the security headers kept (CSP, HSTS, `X-Content-Type-Options`, `frame-ancestors`)?
- Can sensitive screens be framed by another site? (CWE-1021)

### 4h: Dependencies

- Is every new package real, from the expected publisher, pinned and in the lockfile? (See 5f in `llm-risks.md` for packages an AI suggested.)
- Does a vulnerability scan of the new packages come back clean, or are known issues recorded and accepted?
- Is each new package's license compatible with how the project is distributed?

### 4i: Configuration

- Can debug mode or full stack traces reach production?
- Are default passwords and admin endpoints off?
- Do new cloud roles grant only what the feature needs, with no wildcards?
- Do new feature flags start off in production?

### 4j: Logging and alerts

- Can any new log line contain personal data, a secret or a token? Read each one.
- Are security events recorded: sign-ins, permission changes, exports, shares?
- Will someone be alerted to repeated failed sign-ins, rate-limit hits, permission escalations or unusual AI spend?
- Are logs kept no longer than the data's classification allows?

### 4k: Abuse and exhaustion

- Do new endpoints have rate limits per user, tenant and IP, with tighter limits on expensive work (search, export, model calls)? (CWE-770)
- Can sign-in throttling reveal which accounts exist?
- Are parsers, regular expressions and decompression bounded against inputs built to blow up? (CWE-1333, CWE-409)
- Is model usage capped per user and per tenant?

### 4l: Business logic

- Can two requests race between a permission check and the write it guards? (CWE-367)
- Can a crafted request skip a step in a workflow, such as publishing without review?
- Can a replayed request repeat a payment, invite or share? Use idempotency keys.
- Can anyone approve their own request where a second person should?
