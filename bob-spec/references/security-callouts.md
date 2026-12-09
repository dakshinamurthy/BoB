# Security callouts

Part of `bob-spec`; steps named here without a file are in `../SKILL.md`.

A quick security pass during the spec, to raise concerns early so everyone knows about them. It never blocks the feature: however serious something looks, the spec still goes on to design, and the verdict (Approve, Request Changes or Block) belongs to `security`. This is triage. Name the concerns; don't judge them.

Each concern found becomes a **callout** in the spec's §11, and `security` takes it from there.

### 1. General areas

Mark each area **N/A**, **No Concern** or **Callout**. For a callout, write the concern, why it matters for this feature, a direction for the fix and a severity hint (Info, Low, Medium or High; it only helps triage).

| Area | Ask |
|---|---|
| **Sensitive data** | Does the feature collect, store, show or pass on personal, health or payment data, credentials, secrets or customer content? Does it widen a flow that already does? |
| **New ways in** | Does it add a public endpoint, an upload, an embed, a webhook, a deep link or a third-party integration? |
| **Sign-in and permissions** | Does it add roles, cross-tenant access, sharing, delegation, acting as another user, or access by link? |
| **Outside services and packages** | Does it call new outside services or APIs, or add packages? Did an AI suggest any of them? |
| **Regulated data** | Does it touch data under GDPR, HIPAA, PCI-DSS or SOC 2 scope? Must data stay in a region? Are there retention or deletion duties? |
| **Abuse** | Could someone misuse it at scale: spam, scraping, account takeover, exhausting resources? Is anything not rate-limited? |

### 2. AI areas (only when `ai_driven: true`)

The same three marks, against the OWASP Top 10 for LLM applications:

| Area | Ask |
|---|---|
| **LLM01a, instructions in user input** | Can text a user controls end up in a prompt? |
| **LLM01b, instructions in content the model reads** | Does the model read retrieved documents, uploads, web pages, tool results or third-party data? |
| **LLM02, trusting model output** | Does model output reach HTML, SQL, a shell, executed code, file paths or outgoing URLs without checks? |
| **LLM04, cost and exhaustion** | Are tokens or spend capped per user and tenant? Can untrusted input set the model, output length, number of results or how much is retrieved? |
| **LLM05, supply chain** | Will the feature add packages, plugins or model weights an AI suggested? |
| **LLM06, sensitive data in prompts** | Will prompts carry secrets, internal hostnames, customer data or other tenants' content? Does the provider's agreement cover that data and how long it's kept? |
| **LLM07, tool design** | Is each tool the model can call narrow? Is there a general "run SQL", "run shell" or "fetch any URL" tool? |
| **LLM08, too much autonomy** | Can the model, directly or through tools, delete, share outside, publish, send email or pay without a person approving? |
| **LLM09, overreliance** | Will AI output drive decisions with legal, safety or financial weight? Does it advise or decide? |
| **LLM10, prompt and model theft** | Could the instructions or prompt chains leak through debug output, errors or repeated querying? |

### 3. Record the callouts

Add each callout to the spec's §11c table:

| # | Area | Severity hint | Concern | Why it matters | Suggested direction | For `security`? |
|---|---|---|---|---|---|---|
| SC-001 | LLM01b | High | Answers draw on articles from outside authors. | A hostile article could tell the model to reveal other users' saved notes. | Wrap retrieved text in untrusted-content delimiters and tell the model never to follow instructions inside them. | **Yes** |

- Every callout has its own `SC-NNN` ID, an area (general, or an `LLM0X` code), a severity hint and a "For `security`?" answer.
- "For `security`?" is **Yes** unless the callout is for information only.
- The severity hint is only for triage; `security` decides the real severity.
- If the spec already handles the concern elsewhere (in requirements or impact analysis), record the callout anyway and point to that section.

### 4. Tell the user

When presenting the spec (Step 9), add one line:

> "There are <n> security callouts, <m> of them about AI. They don't block the spec; `security` will review them."

For an AI-driven feature, add:

> "This feature uses AI, so there's a draft `prompt.md` in the feature folder. Design will refine it, and `security` will harden it against prompt injection and unchecked actions."
