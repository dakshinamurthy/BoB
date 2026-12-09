<!--
The body of every PR bob-ship opens (Ship Step 3). Each {token} is replaced when the PR is opened:

  {pr.id}                     PR-01, PR-02, ...
  {pr.title}                  the title, including any edit the user made
  {pr.task}                   the task this PR delivers (T-NNN), or misc
  {pr.stack}                  the stack name, or "mixed"
  {pr.files_count}            number of files
  {pr.loc}                    number of changed lines
  {pr.files_list}             the files, as a bulleted list
  {pr.depends_on}             "- PR-NN (url)" lines, or "(none)"
  {pr.related_tasks}          task IDs, comma-separated
  {pr.closes}                 one "Closes #N" line per task issue; empty when no issues were created
  {feature.slug}              the feature's slug
  {feature.issue}             the feature issue, e.g. #12; may be empty
  {feature.spec_url}          relative links to the feature's documents
  {feature.design_url}
  {feature.test_plan_url}
  {feature.security_review_url}
  {feature.code_review_url}
  {feature.security_findings} security findings that touch this PR's files, as a list, or "(none)"
  {pipeline.review_minutes}   expected review time in minutes; default 30
-->

## What this is

**{pr.id}** of the **{feature.slug}** feature, which is split into small PRs that each merge on their own. It should take about {pipeline.review_minutes} minutes to review.

- **Task:** {pr.task}
- **Stack:** {pr.stack}
- **Size:** {pr.files_count} files, {pr.loc} changed lines

Part of {feature.issue}

{pr.closes}

## Tasks delivered

{pr.related_tasks}

Their acceptance criteria are in `tasks.md`.

## Merge after

{pr.depends_on}

Merge this once everything above has merged. CI here runs against the target branch, so it doesn't need those PRs to pass.

## What to review

Only the files below. The rest of the feature is in its sibling PRs, so changes you'd expect but don't see are probably there.

{pr.files_list}

## Security findings in these files

{feature.security_findings}

## Background reading (not for review)

- [Feature spec]({feature.spec_url}): what the feature is for
- [Technical design]({feature.design_url}): how it's built
- [Test plan]({feature.test_plan_url}): how it's tested
- [Security review]({feature.security_review_url}): threats and mitigations
- [Code review]({feature.code_review_url}): the independent review run before these PRs were opened

## Checklist for the reviewer

- [ ] The diff touches only the files listed above.
- [ ] The tests here cover the acceptance criteria of the tasks above.
- [ ] Each security finding listed is fixed in this PR, or deferred to a later one with a task that tracks it.
- [ ] Nothing here uses code from a sibling PR that isn't listed under "Merge after".
- [ ] For a `mixed` PR: both sides agree on the requests and responses they exchange.

---

*Opened by `bob-ship` (Ship Step 3). Edit this description on GitHub if needed; running Ship Step 3 again won't overwrite an existing PR.*
