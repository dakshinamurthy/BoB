---
name: bob-explain
description: Helps the user understand code an agent wrote by questioning them on it - traces an area with file and line citations, has the user predict behaviour, proves every answer by running something, and saves a short how-it-works note. Use when the user wants to understand, learn, or be quizzed on part of the codebase, or after a build before trusting it.
---

# Explain

Turns "the agent wrote it" into "I understand it". The user is grilled on the code, not the other way round: you ask, they answer, and the code settles who's right. Every claim either side makes cites a file and line, and anything that can be shown by running something is run.

```mermaid
flowchart LR
    S[1 Scope the area] --> M[2 Map it] --> Q[3 Question ladder] --> T[4 Teach-back] --> N[5 Save the note]
    Q -- wrong prediction --> Q
```

*Caption: the session; a wrong answer keeps you on the same rung.*

## Inputs

- The area the user names: a user action ("uploading a screenshot"), a module, a file, or a task ID from `tasks.md`
- The code, and `docs/architecture.md` and `docs/adr/` when they exist (see `templates/architecture-records.md` in BoB)
- When the area belongs to a BoB feature: its `technical-design.md` and `tasks.md`

## Steps

### Step 1: Scope the area

Ask what the user wants to understand and why (debugging, reviewing, changing it next, onboarding). Narrow it to one user action or one module; offer a split if it's bigger than one session.

**Done when** the area is one action or module, and you know what the user will do with the understanding.

### Step 2: Map it before you ask

Read the area yourself: its entry point, the path through it, the data it touches, its tests, and the design decisions or ADRs behind it. Don't show the map yet.

**Done when** you can cite file:line for every rung of [references/question-ladder.md](references/question-ladder.md) for this area, and you've noted anything the code does that the design, map or ADRs don't say (a **drift**).

### Step 3: Work the question ladder

Follow [references/question-ladder.md](references/question-ladder.md): one question at a time, outside in. When the user is right, confirm with the citation and move down. When they're wrong or unsure, give the smallest hint (a file or function to look at), not the answer. Have them predict before you run anything, then run it. Say so when you find a drift; it goes in the note.

**Done when** every rung relevant to the user's purpose was answered correctly, by the user or after a hint, with its citation; and every prediction was checked by running it.

### Step 4: Teach-back

Ask the user to explain the area in their own words. Mark what's right, correct what's wrong or missing with file:line, and re-ask each gap once.

**Done when** the user's explanation has no uncorrected error.

### Step 5: Save the note

Write `docs/explain/<area-slug>.md` in the target project (one screen): TL;DR; the path as a short Mermaid sequence diagram; the data it reads and writes; failure behaviour; the decisions and ADRs it carries out; the tests that guard it; drifts found; and the questions the user found hard. Cite file:line throughout, and the commit it describes.

**Done when** the note exists, every claim in it has a citation, and the user has seen it.

## Rules

- **Code beats memory.** Never answer from what the code probably does; read it or run it.
- **The user does the explaining.** You confirm, hint and correct; you don't lecture.
- **Read-only on the code.** Run tests and scratch experiments, but change nothing in the project except the note. A bug you find goes to the user, not into a fix.
