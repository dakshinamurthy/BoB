# Permissions and record states

Part of `bob-plan`, used in Step 3 of the test plan (`test-plan.md`).

Use this when the feature creates, changes or reads stored records (orders, documents, tickets, notes: whatever the product keeps) that belong to someone or to a group such as a workspace, team or account. The roles, rules and states come from the project's own code and knowledge base; the tables here show the shape of the answer, not the answer. Results go in the test plan's **Permissions and States** section.

## Who can do what

List every action the feature performs on a record (create, view, edit, delete, share, archive, restore...). For each action, write one case per role in the project's permission model:

| Role (the project's own) | Change | View | Cases to add |
|---|---|---|---|
| *Owner or admin* | *allowed* | *allowed* | |
| *Member who can edit* | *allowed* | *allowed* | |
| *Member limited to their own records* | *own only?* | *allowed* | *their own record, and someone else's* |
| *Read-only member* | *refused (403)* | *allowed* | |
| *Not a member* | *refused (403)* | *refused, unless the group is public* | |
| *Platform operator* | *per policy* | *per policy* | |

Where a setting or flag changes what a role may do, add cases with it on and off.

## Rules on records

If the product enforces rules on records (required fields, retention or expiry, required review before publishing, limits per group), give each rule the feature touches:

- a case that satisfies it and one that breaks it, with the exact error or warning;
- if the rule can be enforced strictly or loosely, a case for each mode;
- a case for each combination of settings the product refuses.

If records go through a review or approval step, add a case for each transition the feature can cause (for example draft → in review → approved or rejected), and check who's notified.

## Record states

Run each action the feature performs against each state a record can be in:

| State | Change | Delete | View |
|---|---|---|---|
| *Active* | *allowed* | *allowed* | *allowed* |
| *Archived* | *refused, with a message* | *allowed* | *allowed* |
| *Deleted* | *404* | *404* | *404* |
| *Awaiting review* | *changes the pending version* | *allowed* | *depends on role* |
| *Still processing* | *depends on stage* | | *may be partial* |
| *Locked or flagged* | *refused or limited* | *allowed* | *refused or warned* |

Keep only the states the product really has.

## States of the group that owns it

- Deleted: the product's "gone" response (often 410).
- Not found: 404.
- Read-only, or shared in from elsewhere: changes refused except through the allowed path.
- Public: non-members can view.
- Restricted to part of its members: the record's own view check applies.
