# Reviewing the review

Part of `bob-review`; steps named here without a file are in `../SKILL.md`.

When the first review is done, check it for blind spots:

1. **The prompt the reviewer got.** Read it again. Did it give enough context? Were the checklist items specific enough? Could anything have been missed because it was vague?
2. **Passes that might be wrong.** For each item marked as passing, ask how it could still be wrong. Common ones:
   - security checked against one kind of attack only, such as SQL injection but not NoSQL, GraphQL, search-query or template injection;
   - permissions checked by role but not per record, per group or per account (IDOR through a guessed ID);
   - performance judged at typical load, not at peaks;
   - prompt injection tested directly but not through every untrusted source the model reads (retrieved documents, files, tool output, webhooks);
   - model output checked for safe rendering, but not for tool arguments that break the schema or URLs that should be blocked (SSRF, open redirect);
   - a human-approval step that exists, without checking that every destructive tool call goes through it (delete, share outside, send, publish, pay);
   - dependency names that exist, without checking how widely they're used or whether they look like a near-miss of a popular one, or whether the functions the code imports really exist in the pinned version.
3. **Findings that might not be problems.** For each finding, is it real, or over-cautious? Does the project's own convention back the suggestion?
4. **What wasn't looked at.** Compare the files reviewed with everything that changed. Was any file or path skipped? Any interaction between files missed?

Add anything new to the report, marked `[META]` at the start of the finding.
