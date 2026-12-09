# AI and LLM risks

Part of `bob-security`, used in Step 5 of `../SKILL.md`.

Use this whenever the feature has any AI surface: a model call, an agent, retrieval, or content a model generated. Skip it only when there is none at all, and say so in one line ("No model, agent, retrieval or AI-generated content in this feature").

The sections follow the OWASP Top 10 for LLM applications (`LLM01`–`LLM10`), plus one for code written with AI help. Give each section the same statuses as the threat categories (N/A, Pass, Gap, Risk), with evidence. The starting assumption throughout: whatever goes into the model may be hostile, and whatever comes out of it may be wrong or hostile too. Safety has to come from the code around the model, never from asking the model to behave.

### 5a: LLM01, instructions in the user's own input

- Is user text kept apart from the instructions, inside clear delimiters, and described to the model as data?
- Can any user-editable field end up in the system instructions? It shouldn't.
- Are the most important rules (what to refuse, what never to reveal) repeated after the user's text, where models weigh them most?
- If power users can write raw prompts, is that limited to the most trusted role and rate-limited?

### 5b: LLM01, instructions hidden in content the model reads

List every source the model reads that the current user didn't type: retrieved documents, uploaded files, emails, web pages, knowledge-base entries, tool results. For each:

- Is it wrapped as untrusted content, with the model told never to follow instructions inside it?
- Where it suits the feature, are links, images and markup stripped before it reaches the prompt?
- Do tool calls follow what the user asked for, not what a retrieved document says?
- Could hidden instructions get the model to send out conversation history, another tenant's data or a secret? What stops it in code?

### 5c: LLM02, trusting what the model returns

- Is model output ever run or used as code, SQL, a shell command, a URL, a file path or HTML? Each place needs the same checks user input gets.
- Is output shown in the UI escaped exactly like user content?
- If generated code, queries or patterns are executed, do they run in a sandbox with resource limits and no production credentials?
- Are tool arguments from the model checked against a strict schema before anything runs, rejecting fields the schema doesn't know?

### 5d: LLM03, poisoned training or retrieval data

- Is user content kept out of training and fine-tuning unless users agreed?
- Can only signed-in, authorised paths write to what the model retrieves from, so no one can plant content anonymously or across tenants?
- Do training sets follow the same data-classification rules as logs and exports?

### 5e: LLM04, cost and exhaustion

- Are there token and spend caps per user and per tenant?
- Do streamed responses time out when idle and overall, and cope with slow clients?
- Can a caller choose the model, `max_tokens`, `n` or other settings that multiply cost? They shouldn't, on expensive paths.
- Is prompt size bounded, for example retrieval capped at the top few results?

### 5f: LLM05, supply chain and invented packages

- Is every package added during AI-assisted coding real, from the expected publisher and established, rather than new or lookalike? Models invent plausible package names, and attackers register them.
- Are model weights, fine-tunes and embedding models pinned to a version from a trusted source, never `latest`?
- Are tools and plugins an agent loads reviewed first, with nothing installed automatically?

### 5g: LLM06, leaking sensitive information

- Do prompts stay free of secrets, keys, internal hostnames and other tenants' data?
- Can the hidden instructions be pulled out by asking? Plan a test for it (Step 7).
- Does the provider's agreement allow this class of data: health data only under a business associate agreement, EU personal data only under a data processing agreement, and no customer data kept for training?
- If raw model output reaches users, could it repeat memorised data?

### 5h: LLM07, tools the model can call

- Does each tool do one narrow job? No general "run SQL", "run shell" or "fetch any URL" tools.
- Do tools check their own inputs on the server, whatever the model sent?
- Are tool results treated as untrusted when they go back into the prompt (5b)?
- Do tools act with the user's permissions, not a more powerful service identity, so the model can't do what the user couldn't?

### 5i: LLM08, too much autonomy

- Do destructive or outward-facing actions (delete, share outside, send, publish, pay) wait for a person to approve them?
- Do agent loops have step, time and cost limits, and a way to stop them?
- Is every tool call the agent makes recorded, with its arguments and a hash of its result?

### 5j: LLM09, overreliance

- Is AI-generated output labelled as such where users see it?
- Where a decision has legal or safety weight, does a person or a deterministic rule make it, with the model only advising?
- Are sources or confidence shown wherever the design promised them?

### 5k: LLM10, theft of prompts and models

- Can debug endpoints, logs or error messages reveal the instructions or prompt chains? They shouldn't.
- Can tenant users download stored embeddings in bulk? They shouldn't.
- Do rate limits make copying the model's behaviour by mass querying too slow and costly to be worth it?

### 5l: Code written with AI help

BoB itself uses models to write the spec, design, tests and code, so treat that as part of the attack surface too. Check the generated code for:

- packages that can't be found in the official registry;
- placeholder credentials, hardcoded keys or "secret goes here" notes;
- security defaults quietly turned off (CSRF protection, TLS verification, allow-lists);
- new outbound network calls the design doesn't mention;
- functions or APIs that look right but don't exist in the project or the library.
