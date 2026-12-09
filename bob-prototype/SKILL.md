---
name: bob-prototype
description: Builds a clickable HTML prototype of a feature before any real code, so the user can try it and give feedback in rounds until they sign off; spec then writes requirements from the signed-off version. Use when starting a feature with a screen or flow, redesigning one, or when the user wants to see something before committing to code.
---

# Prototype

**Goal:** the user has clicked through the feature and signed off on how it behaves before spec, design or build spend any effort. Feedback that would otherwise arrive after a full phase run arrives in minutes.

A prototype is a **throwaway HTML file**, never the start of the real code. It lives in the feature folder, not in the project's source, and nothing in it is reused by `build`. What carries forward is the user's sign-off and their feedback, as inputs to `spec`.

## Inputs

- The user's request, verbatim.
- The project's look, when there is one: its design tokens or stylesheet (e.g. `tokens.css`, `DESIGN.md`), and a screenshot or the markup of the screens the feature sits beside. Read only.
- For a change to an existing feature: the current screen, so the prototype shows the change in place.

## Steps

### Step 1: Frame the questions

Write down the one to three questions this prototype must answer ("Is a per-URL verdict clearer than one per note?", "Which of these layouts reads fastest?") and the screens and flows it covers. Agree them with the user in one round.

**Done when** each question is one sentence, the screens and flows are listed, and the user said yes.

### Step 2: Build version N

Write `<artifact_dir>/<feature-slug>/prototype/v<N>/index.html`, one self-contained file:
- **Looks like the product.** Inline the project's design tokens and match its existing screens, so feedback is about the feature, not the styling.
- **Works by clicking.** Every button in the flows does something. Data is realistic fake data held in memory; nothing is fetched, stored or sent, and no external script or font is loaded.
- **Shows variants side by side** when a question is about the look: two or three genuinely different options behind tabs, each labelled.
- **Says what it is.** A thin banner: "Prototype v<N>: not the real app". A collapsible panel shows the current state after each action, so behaviour is visible.
- **Is short.** Plain HTML, CSS and a little script. No build step, no framework, no tests: it answers questions, it doesn't ship.

**Done when** the file opens straight from disk with no console errors, every listed flow can be clicked end to end, and each Step 1 question has a screen that answers it.

### Step 3: Show it [CHECKPOINT]

Open it for the user: the platform's browser preview, or the file path to open themselves (`bob/resources/platforms.md`). Name what to try, one line per question, and ask for feedback. Silence isn't approval.

**Done when** the user has the prototype open and the list of things to try.

### Step 4: Take feedback, revise

Record each piece of feedback verbatim in `prototype/feedback.md` under its version, and mark it:
- **change**: revise the prototype;
- **requirement**: true of the real feature but not worth prototyping (a limit, an error case); it goes to `spec`;
- **out of scope**: recorded, not built.

Apply every **change** in a new `v<N+1>`, leaving earlier versions untouched so the user can compare, and go back to Step 3. After three rounds, ask whether to keep iterating or to spec what is agreed and leave the rest as open questions.

**Done when** every piece of feedback is marked and every **change** is in the newest version, or the user chose to stop iterating.

### Step 5: Sign-off

Ask the user to sign off on one version. Record it:

```yaml
phases:
  prototype:
    status: completed
    signed_off: v3
    sha: <sha256 of prototype/v3/index.html>
    questions_answered: ["per-URL verdict: yes", "layout: variant B"]
    open_questions: ["what counts as a home page"]
```

**Done when** the user named the version, and `progress.yaml` holds its version, hash and the answers.

## Hand-off to spec

`bob-spec` reads the signed-off `index.html` and `feedback.md` as inputs. Each P0 requirement that has a screen cites it (`prototype v3, Inbox → Remove link`), every **requirement** item becomes a requirement or an open question, and the prototype's flows become the MVP user journey. `bob-design` must keep those flows; a design that changes one says so and asks the user. A later change to the prototype marks `spec` stale, like any upstream edit.

## Rules

- **No project code.** The prototype never touches the project's source, tests or config, and creates no branch or commit beyond the feature folder.
- **Fake data only.** Never paste the user's real data or secrets into a prototype; it may be shared.
- **The user decides.** Recommend a variant when asked, but the sign-off is always the user's, in every autonomy mode (`bob/resources/autonomy.md` §4).
