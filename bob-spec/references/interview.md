# Interview questions

Part of `bob-spec`; steps named here without a file are in `../SKILL.md`.

Draw on these to build the interview rounds in Step 2. How deep to go depends on the work type (`work-types.md`). Each round asks only questions whose groundwork is already settled, and each question comes with a recommended answer the user can accept or change.

## Rounds

**1. The problem and why it matters**
- What problem does this solve, and for whom? What are their roles?
- Why now? What's driving it: a customer, revenue, a competitor, a deadline, a cost?

**2. What's needed and what isn't**
- What must the first version do (P0)?
- What's explicitly not part of it?
- What must it never do or never change along the way: existing behaviour, data, contracts, extras an eager builder might add? Get at least two. You can suggest some from the impact analysis, but the user confirms each one.

**3. Success and limits**
- How will we know it worked? Which number moves?
- Any technical limits, dependencies or deadlines?
- Any risks already known?

**4. Where the MVP ends**
- What's the smallest version that solves the problem for the first users? What can wait?
- Does the MVP need anything new to be wired up (analytics events, dashboards, alerts, a new service or vendor)? Which requirement needs it?
- List what the user doesn't need yet under Deferred. Don't suggest instrumentation or integrations they didn't ask for.

## Testing the business case

Work through these; push back where the answer is thin.

1. **Is the problem real?** A vague goal like "make it better" isn't a problem. Ask for a specific moment when someone was blocked or slowed down.
2. **Why now?** Look for what changed: a commitment, a gap, a rule, a cost that's growing.
3. **How many, how often?** How many users hit it, and is it a common ask or a rare one?
4. **What else was tried?** A workaround, a setting, an existing feature?
5. **Can we tell it worked?** Which number, by how much, by when?
6. **Is today's behaviour actually wrong,** or is this a preference? Ask what evidence there is (support tickets, usage data, customer quotes) and don't accept anecdotes alone.
7. **Security, reliability and performance.** What load is expected? What happens if the feature is down? Does it open new ways in: user input, outside integrations, extra permissions?

If fewer than three of the first five are solid, the case is **Weak**. Say so in the spec, with what would strengthen it.

## Challenging the request

- **Ask for proof** behind each claim ("users are frustrated", "this will raise engagement"): a number, a ticket count, a quote, an experiment.
- **Ask what happens if nothing is built.** What breaks, who complains, what does waiting cost?
- **Name hidden assumptions.** "You seem to assume <X>. Is that checked? What if it's wrong?"
- **Watch for creep.** If a requirement goes beyond the stated problem, ask whether it's really P0.

## Scoring a spec that already exists

| Area | Weight | Look for |
|---|---|---|
| Problem and context | 10% | A clear problem and a reason for now |
| Business case | 10% | A measurable driver, with evidence |
| Users | 10% | Who they are, what they need, how often |
| Requirements | 15% | Prioritised, each with acceptance criteria |
| Scope | 10% | In and out of scope both stated |
| Success | 10% | Metrics with targets and a way to measure |
| Technical detail | 10% | Data model, API contracts or architecture |
| Errors and edge cases | 10% | Failure states written down |
| Effect on what exists | 10% | Changes to current workflows, rules and data |
| Running it | 5% | Flags, rollout, monitoring |
| MVP boundary | 5% | The MVP stated, deferred items listed |
| Non-functional | 5% | Security, reliability, performance |

Score each 0–10 and report the gaps, most important first.
