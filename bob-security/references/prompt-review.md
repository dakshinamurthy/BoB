# Reviewing `prompt.md`

Part of `bob-security`; steps named here without a file are in `../SKILL.md`. AI features only.

The system prompt, the user prompt template, how untrusted content is wrapped, and the tool definitions are the main AI attack surface. Read them for:

- **The prompts**: instructions that could leak or be talked out of the model, roles that blur, untrusted content without clear delimiters, unclear rules on when to refuse, no fixed output format, and any secrets or customer data written into them.
- **The tools**: each has the narrowest permissions that work, its arguments are checked against a schema on the server, and destructive ones need a person's approval.

Each problem goes in Step 5 (LLM01a–LLM10) and again in the Step 7 hand-off notes, as a specific change to make to `prompt.md`.
