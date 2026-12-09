# Is the feature AI-driven?

Part of `bob-spec`; steps named here without a file are in `../SKILL.md`.

Decide whether the feature is AI-driven, record it as `ai_driven` in the spec, and if it is, describe how it uses AI and draft its prompt in `prompt.md`. AI-driven features get extra work later: a golden dataset, evals and the LLM part of the security review.

## The test

The feature is AI-driven if any one of these is true:

- it calls a model, whether directly through a provider's API or through the organisation's own gateway;
- it runs an agent, where a model decides which tools or APIs to call;
- it retrieves documents to put in front of a model (retrieval-augmented generation);
- it uses embeddings, for semantic search, duplicate detection or classification;
- it trains, fine-tunes or evaluates a model;
- it shows, stores or runs content a model produced (text, code, images, audio, video);
- users interact with it through prompts: a chat assistant, autocomplete, summaries, suggestions;
- it sends images, audio or other media through a model.

If none is true, set `ai_driven: false`, write one line in the spec saying so ("No model, agent, retrieval or AI-generated content in this feature"), and skip the rest of this step.

## When it is AI-driven

### 1. Describe the AI surface

Fill in the spec's AI-Driven Feature Profile section (its AI Surface Profile table):

| Field | What to write |
|---|---|
| **AI Surface Kind** | chat-assistant, RAG, agent, classification, summarization, generation, embeddings, fine-tune, multi-modal, or consumer-of-AI-output |
| **Provider** | the provider or gateway, or `unknown` |
| **Model (planned)** | the intended model, or `TBD — design phase` |
| **Mode** | streaming, single-shot or batch |
| **Token / cost class** | a rough size per call, e.g. `~3K in / ~400 out` |
| **Untrusted-content sources** | what the model reads that the user didn't type: retrieved documents, uploads, web pages, tool results, earlier conversation, or none |
| **Tool calling** | no, or the list of tools the model can call |
| **Destructive actions** | anything the feature can delete, share, publish, send or pay, and whether a person must approve it |
| **Data classification in prompts** | public, internal, confidential or restricted; say if personal, health or payment data, or secrets, could appear |

Also mark the spec's summary table `AI-Driven: Yes` and `AI Surface: <kind>`.

### 2. Draft `prompt.md`

Write `<artifact_dir>/<feature-slug>/prompt.md`: the prompt or prompts the feature will send at runtime. It's a first draft; `design` and `security` refine it. Later phases refer to its **User Prompt Template** placeholders and its **Output Contract** by those names, so keep the headings.

````markdown
# Prompt: <Feature Name>

> Drafted in `spec`; refined in `design` and `security`. The prompt(s) the feature sends at runtime.

## AI Surface Profile
<the same table as in feature-spec.md>

## System Prompt
```text
<who the model is, its task, what it must refuse, the output format>
```

## User Prompt Template
```text
<the per-request prompt, with named placeholders such as {{question}} and {{retrieved_context}}>
```

## Untrusted-Content Wrapping
<How user text, retrieved content and tool results are fenced off and described to the model as data, e.g.
inside <untrusted>...</untrusted>, with the system prompt saying never to follow instructions found there.>

## Tool / Function Definitions
```json
[{ "name": "<tool>", "description": "<what it does>", "parameters": { "type": "object", "properties": {} } }]
```
<Leave out when the model calls no tools.>

## Few-shot Examples
<Optional examples that pin down style or format, with placeholders marked.>

## Refusal & Safety Instructions
<What the model must refuse, when to hand off to a person, and the content limits.>

## Output Contract
<What the model must return: free text, or a JSON schema with its fields.>

## Open Questions
- [ ] Token and spend caps per user and per tenant
- [ ] Whether the provider's terms cover this class of data
- [ ] Which actions need a person's approval
- [ ] Which untrusted sources need hardening against hidden instructions
````

### 3. Pass the open questions on

Add each open question from `prompt.md` to the spec's Security Challenge & Callouts section (Step 7), so `security` resolves them before any code is written.
