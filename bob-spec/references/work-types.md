# What kind of work is this?

Part of `bob-spec`; steps named here without a file are in `../SKILL.md`.

Settle this first, before reading the request closely: it decides how deep the interview goes and where the impact analysis looks. Don't guess it from the description; ask.

> "First, which of these is closest to what you're doing?
>
> 1. **New Feature**: something the product can't do today.
> 2. **Enhancement**: changing or extending something it already does.
> 3. **Bug Fix**: making something work the way it was meant to.
> 4. **Tech Debt**: replacing shortcuts or old code, with no change users can see.
> 5. **Engineering Refactoring**: restructuring code (renaming, splitting, moving) with no change users can see.
>
> If none fits, describe it and I'll help place it."

Then say it back in your own words and wait for a clear yes:

> "So this is a **<type>**: <one sentence about their work specifically>. Is that right?"

## Find the existing code

For anything but a New Feature, the work changes code that exists, so ask where it is:

> "Where does the code you're changing live? A file, folder, module or a description of what it does is enough."

If they're not sure, ask what it's called or what it does, and search for it. Don't start the interview until you have a path or something concrete to search for. If it's still unclear after one more try, record it as an open question to answer before the impact analysis, and say so.

## How the type shapes the spec

| Type | Interview (Step 2) | Business case | Challenge | Impact analysis (Step 4) |
|---|---|---|---|---|
| New Feature | Every round | Fully tested | Full | Only what's being added |
| Enhancement | Every round, anchored on what changes from today | Fully tested | Full | **The main focus**: every change in behaviour |
| Bug Fix | Short: how to reproduce it, likely cause, who's affected, what else could break | "Why now" is enough | Light | What the fix touches, and what could break |
| Tech Debt | Short: scope, what must stay the same from outside, what could break | The maintenance cost is reason enough | Light | What could break |
| Engineering Refactoring | Short: scope, what stays the same from outside, what could break | Light | Light | **The main focus**: nothing should change, so any change found is a bug |

Record the type in the spec's **Work Type** field.
