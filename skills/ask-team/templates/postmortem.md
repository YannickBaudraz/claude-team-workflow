# Postmortem template

`/writing-postmortems` fills the skeleton below for each incident that needs one, whichever skill helped during the incident. Each project keeps its own copy, `TEMPLATE.md`, beside its postmortems.

## When one is written

These triggers are set before any incident. Setup reads them against the project's facts. It can add triggers in the project's copy, for example from a client's contract, and it removes none.

- **In every project:**
  - data was lost, corrupted or exposed;
  - a breach of personal data is suspected. It is written up even when it is ruled out.
- **When the Exposure fact is known people or the public internet, or the Data fact is anything but no personal data:** any security incident.
- **When the Users fact is others:**
  - an outage or degradation of the main task that users can see, past the duration the project's runbook sets, or of any length while no runbook sets one. One that only users of assistive technology meet counts, such as a keyboard trap on the main task;
  - a rollback, a flag turned off or a release yanked in production;
  - a monitoring failure: users found the problem before an alert did.
- **When the project has backups with a restore drill or a heartbeat:** a failed drill or a missed heartbeat, as a short postmortem.
- **When the Data fact is sensitive data, money or credentials:** a near miss, which a check caught before users met it. Its Impact says what would have happened.
- **When the Kind fact is client:** whatever the contract asks for.
- **When the Kind fact is sold:** a payment or entitlement failure.
- **Added for this project:** <none, or each trigger with its reason>

**The short postmortem** holds the header table, Summary, Timeline, Root cause and contributing factors, Action items and Sign-off. A rollback or a flag turned off takes it instead of the full one when all of these are true:

- the post-deploy smoke test or an alert set it off;
- the logs and the error tracker show that no real user loaded the failing screen or called the failing path while the change was deployed;
- no data was lost, changed or exposed;
- no security incident was suspected.

**Any near miss** is also one line for the next epic retro, naming the check that caught it. In a project whose Data fact is anything else, that line is all it gets.

## Rules

- **Redaction.** The timeline, the excerpts and the impact hold no secret, token, session id, connection string or personal data. In a public repo, nothing identifies a customer either.
- **Evidence.** Every timeline entry cites its source. What nobody recorded is written as a gap, and what comes from memory alone says so.
- **Citations.** Other documents are cited by a permalink pinned to a commit or, without a code host, by path with the commit id. A link that breaks later never fails a change.
- **Immutable once approved.** A correction is a dated addendum, in a new pull request.
- **The private place.** A postmortem that holds customer or personal data lives in the project's private place: the repo when it is private, otherwise a private document or a draft security advisory. So does one whose cause is a weakness not yet fixed, until the fix is released and everyone who must be told has been.
- **A client's copy.** The client gets a copy when the contract says so.

## Skeleton

```markdown
# <system>: <the failure, as its symptom, in one line>

| | |
|---|---|
| **Incident** | <the incident item's id> |
| **Incident date** | <yyyy-mm-dd> |
| **Duration** | <first signal to mitigation> |
| **Severity** | <the trigger that fired>; <the impact on the main task>; <the contract's level, when a client's contract sets a scale> |
| **Detected** | <by an alert, a user, or the developer by chance>, <how long after it started> |
| **Traces to** | <the pull request, or "no change: environment or dependency"> |
| **Status** | Draft / Approved |

## Summary

<What users met, with numbers; the root cause in one sentence; the state now.>

## Impact

- **Who, and what they could not do:** <the users affected, how many, the task, for how long>
- **Any group that met it differently:** <such as users of assistive technology, or none>
- **What users were told, and when:** <each message with its time, or nothing>
- **Data and money:** <what was lost or changed. "No evidence of data loss" says what was checked.>

<Label each estimate as an estimate.>

## Security and personal data

<Only when the incident involves security or personal data, in a project whose Exposure fact is known people or the public internet, or whose Data fact is anything but no personal data; delete it otherwise. This is the record GDPR Article 33(5) asks for of every breach of personal data, notified or not.>

- **Data affected:** <the categories, the number of records, whose>
- **Detected, and known to the developer:** <both times; the second one starts the legal deadlines>
- **Credentials rotated:** <by name only>
- **Backups restored:** <each with its integrity check, or none>
- **Evidence kept:** <where, and until when>
- **Notification decisions:** <each dated, made by the developer, to be confirmed with legal advice>
- **Threat model entry it broke:** <the entry, or "none: missing from it", or "no threat model">

<When a client's data is involved and the Data fact is sensitive data, money or credentials, copy this section's risk lines to the client.>

## Timeline

| Time | What happened | Evidence |
|---|---|---|
| <from the systems, with its time zone> | <a fact; no interpretation> | <the alert, log line, commit or message> |

## Root cause and contributing factors

<The mechanism, grounded in code and commits. There can be several causes, and one can sit between parts that were each correct. No chain of whys.>

- **What missed it:** <the check or stage, and the test level that should have caught it>
- **What caught it:** <the check, alert or person's role>
- **Runbook:** <used, missing, wrong, or the project has none; its change is in the fix's pull request, or is an action below>
- **Contributing factors:** <each names the layer that missed the problem: the missing example, check, test level, instruction or context. Never "the agent", never a person.>

## Wrong turns during the response

<The first fix that did not work, the misleading signal, and why each looked right.>

## Action items

| Action | Owner, by role | What proves it done | Issue |
|---|---|---|---|
| <the outcome> | <role> | <a failing regression test, or an executed check: an alert fired on purpose, a drill, a runbook run> | <[to file], then the issue's id> |

## Sign-off

<`Approved by <name> on <date>`, written when the user approves it. It counts once the user merges the pull request, or at once for a postmortem on the private record.>
```
