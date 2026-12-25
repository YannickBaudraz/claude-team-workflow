# Ask team: the flow

The steps, what each needs and leaves behind, and who works them. Both readings use it: the full one in [ROUTER.md](ROUTER.md), and the light one in [SKILL.md](SKILL.md).

## Main flow

| # | Step | Command | Output, and the gate before moving on |
|---|---|---|---|
| 1 | Discovery | `/grill-with-docs <idea>` (before any project folder exists: `/grill-me`) | Shared understanding; glossary terms and ADRs in the repo. Reads the domain doc first when one exists. |
| 2 | Setup | `/project-setup`, then `/setup-matt-pocock-skills` | Project map with the project's facts and its workflow commit, tracker doc, conventions. |
| 3 | Fog (only when the way is unclear) | `/wayfinder <map>` to continue a map, `/wayfinder` alone to chart one; then `/change-request <map>` once it clears | Decisions on the tracker, and the effort sized: more than one epic continues at step 4. |
| 4 | Problem and brief | `/define-problem-statement`, then `/develop-solution-brief` | Both approved by the user. |
| 5 | Roadmap | `/user-story-mapping-workshop` | Story map cut into release slices; each slice is an epic. Approved. |
| 6 | PRD, per epic | `/deliver-prd <epic>` | PRD where the project map puts PRDs, saying which screens the epic adds or changes, if any, and their design tier; each story in the tracker with the outcome it delivers. Approved. |
| 7 | Technical design, per epic | `/technical-writing`, then `/writing-design-docs <epic>` in the same session; ADRs through `domain-modeling`; `prototype` when a question needs running code | Design doc reviewed and approved. |
| 8 | Interface design, per epic (only when the epic's design tier is A or B) | `/ui-design <epic>` | The epic's interface design: at tier A, a layout and then a look, each chosen with the user on images; at tier B, one design, confirmed with the user. When the product has no visual direction yet, its visual direction too. Approved. |
| 9 | Refinement, per story | `/specification <story>`, then `/story-splitting` when it is too big, then `/find-gaps` | Story ready: rules, examples and acceptance criteria agreed. |
| 10 | Tickets | `/to-tickets <epic, story or sized issue>` | Tickets with blocking edges, each with its Screens and states line when its epic has an interface design. The breakdown, by confirmation: the user confirms it in the session that made it, with any change asked for there, then the tickets publish with no separate gate. |
| 11 | Build, per ticket | `/build-ticket <ticket>`; when pairing, `/build-ticket <ticket> pair <dials>` | PR open, with the ticket linked. |
| 12 | Review chain, fresh session | Once CI is green: `/acceptance-review <PR> against <ticket>`; then, for a user-facing change, `/design-qa <PR>`; then `/code-review-and-quality <PR>`, then `gh pr checkout <PR> --detach` and `/security-review`. When the user reviews too: `/plannotator-review <PR>` | Verdicts on the PR, in order. Does-not-satisfy, or a design QA blocker or major, sends the ticket back before the reviews after it run; indeterminate lets them run and holds the merge until its gap is closed or the user accepts the risk on the PR. Then the review: approve or request changes. |
| 13 | Merge | Once CI is green, the acceptance verdict is satisfies, or its gap is closed or accepted, and the review approves: `gh stack merge <stack>` when `gh stack view` shows the PR in a stack, else `gh pr merge <PR>` | Before merging, the user reads, in this order: the acceptance verdict, the evidence, the tests with the reasons the test guards ask for, and a UI change's screenshots; the full diff only when the PR's review guide asks for it. The user merges, in a terminal or in shell mode (!): in a project set up with the workflow, its settings make the agent refuse the merge, a push to the default branch and a branch rule change, a filter against mistakes rather than a lock. After the merge, the user closes the ticket's parent story or issue when this was its last open ticket; an epic closes at its retro. |
| 14 | Retro, per epic | `/epic-retro <epic>`, then `/retro` | Sourced findings, a verdict on the epic, action items, and the project's facts confirmed again. The epic closes once the user confirms the verdict and, for a client project, the client's written decision is in. |

**Rework.** A `VERDICT: does-not-satisfy`, a design QA blocker or major, or a review that requests changes sends the ticket back to step 11: `/build-ticket <ticket>`, in the ticket's build session, on the same branch and PR. The build answers every finding of the reviews that sent it back in one round, then the chain runs again from CI. The latest verdict of each review is the one that holds. A ticket gets at most two rounds: each verdict on the PR that sent it back is one, and when a third would send it back, it goes to the user instead, who re-specs its story with `/specification <story>` or splits the ticket with `/to-tickets <story>`.

In these commands, `<epic>`, `<story>`, `<ticket>`, `<map>` and `<issue>` stand for the item's id, written the way the tracker doc writes ids, never a file name or a title.

Approval gates are the user's: never treat a step as approved because its output exists. A document is approved when it ends with the line `Approved by <name> on <date>`, which the step's skill writes when the user approves it in the session; step 13 is approved by the merge. A document without that line is waiting for approval, however finished it looks, and the user approves it by running its step's command again: that session writes the line and does what follows the approval, such as creating the stories. Steps 4 to 8 and 13 have one, step 8 only when it runs (at design tier B, the user's confirmation in the session is the approval): later steps build on what they produce, and at 13 the gate is the merge. Step 10 has a confirmation instead: `/to-tickets` shows the breakdown in the session that made it, the user confirms it there, with any change asked for in that session, and the tickets publish with nothing waiting on an approval. A later step that finds an approved document wrong proposes the change; it holds once the user approves it in that document's step, run again on the approved document. Step 8 runs when the project's facts name a graphical interface, the project map gives interface designs a home, and the epic's PRD names screens it adds or changes at design tier A or B, or with no tier named; otherwise the epic goes from step 7 to step 9. When an epic's PRD names screens and the facts name a graphical interface but interface designs have no home yet, the map has not caught up with a changed fact: the epic's next command is the `/change-request` that gives them one, the open one or a new one, and step 8 runs after it. With no ticket, the contract is the base branch's version of the doc the PR changes, and each line the PR rewrites in it goes to the user to approve before the merge. In the other steps the user takes part, but nothing waits for a sign-off. At the gates, the user's sizing preference applies: about 7 epics per roadmap and about 7 stories per epic, never more than 9. Past that, propose a split before approval.

**Project facts.** The project map's Project facts table records what differs between projects: interface, deploy target, users (who the product is for, and whether they can be reached), model-driven features, kind, exposure and data, each with its reason and the date it was last confirmed. A step that depends on a fact runs only when the fact holds, and names its fallback when it does not: step 8 runs only for a graphical interface, and the kind's fallback is personal. A map written before the table has its Interface designs row stand for the interface fact, and its project counts as personal. In a table, each row falls back on its own: an Interface row that is missing or still holds the template's placeholder leaves the Interface designs row to stand for the interface fact, and a Kind row that is missing or unfilled makes the project count as personal. Step 14 confirms the facts again, and a fact that changed sends the work it turns on through `/change-request`.

**Design tiers.** How much interface design an epic gets follows how open its design question is. Tiers apply only when the project's interface is graphical: for any other project, step 8 does not run, whatever the PRD names. The PRD's Interface line names the epic's tier after its screens, as `Design tier: <A, B or C>, <why>`, and the user approves it with the PRD. Tier A is a new product or a new surface: a screen or pattern with no counterpart in the product's visual direction or its existing screens. A redesign the user asks for is tier A too. At tier A, step 8 shows three layouts, then two or three looks on the chosen one, and the user can mix their parts. Tier B is new screens built from existing patterns. At tier B, step 8 develops one design, and the user confirms it. Tier C is a change to existing screens within their patterns. At tier C, step 8 does not run: the build follows the visual direction, and design QA checks the screens at step 12. An epic takes the highest tier among its screens, A being the highest. Until the product has an approved visual direction, every epic with screens is tier A, and so is each of its screens, whatever its line says. An Interface line that names screens and no tier, as in a PRD from before the tiers, sends the epic to step 8, where `/ui-design` settles the tier with the user. An epic whose approved interface design has every screen its PRD names is past step 8, and its line stays as it is. When `/ui-design` settles or corrects a tier, it writes it on that line, and the PRD's approval holds.

**Interface design.** A ticket whose epic has an interface design carries a `Screens and states:` line: the screens and states of the interface design it builds, or `none` when it touches no screen. Without that line, the ticket is not ready: no `/build-ticket` command is printed for it, and `/build-ticket` stops when it loads it. A ticket opened before the date the tracker doc gives for this line is read without it. When step 8 runs for an epic, a PRD that names a screen its interface design lacks sends the epic back to step 8, `/ui-design <epic>`, for that screen. A change is user-facing when the project's Interface fact is graphical and the pull request changes what a user sees: layout, styles, copy or a rendered page.

**Workflow commit.** The project map records the workflow commit the project was set up with or last upgraded to. Run `python3 ~/.claude/skills/ask-team/scripts/upgrade.py <that commit>`, with no commit when the map records none, as a command of its own: chained with another command, it needs the user's permission. When it lists pending changes, the answer ends with a warning of its own, a quoted line after everything else, set apart by a blank line: `> **Upgrade recommended:** this project misses <how many> workflow changes. The workflow still works meanwhile: /project-setup upgrade brings them in.` The warning is the only place the upgrade appears: After that never names it. The Next block keeps the project's own next step: outdated copies never send a project back to an earlier step, and never hold it until the upgrade.

**Client projects.** When the kind is client, the client also decides in writing at the approval of step 4, at the epic's verdict at step 14, and at step 8 when the contract says so: through the documentation tool's approval feature, or an email or ticket kept as evidence, linked beside the user's approval line, which is written only once the client's decision is in. At step 14, a retro without the client's decision linked beside the user's confirmation leaves the step unfinished, and its next command is `/epic-retro <epic>` again. In a public repo, that line names the client's approver by role only, and its link points where the map's Client section keeps the client's details, without quoting the evidence. Unless the contract says otherwise, the approvals of steps 6 and 7 stay with the user alone; every other approval, the merge included, is the user's. The map's Client section names the approver and where the client reads, and the contract's acceptance terms are in the definition of done.

**Incidents.** A production incident has its own item on the tracker, titled `Incident: <symptom>`: its log and its state, apart from the issue that fixes it. The user opens it during the response, or `/change-request <incident>` opens it, and that session writes its fixed lines: `Postmortem trigger: <the trigger that fired, or none>`, and `Resolved: <date and time>` once the incident is mitigated and its fix is filed. `Postmortem: <link>` comes with the draft. While the item is open, it is work in progress, and the answer names it. Without a `Resolved:` line, its next command is `/change-request <incident>`, once the user has mitigated it. Resolved, with a trigger and no `Postmortem:` line, its next command is `/technical-writing`, then `/writing-postmortems <incident>`, in one fresh session; no other state of the item gets that command. A postmortem is standard work: the incident's fix, while it is open, comes first, and so does a ticket already in build or review. With a `Postmortem:` line, a postmortem with an action still marked `[to file]`, or with no approval line, goes to `/change-request <postmortem>`: that session files the actions and writes the approval line when the user approves. The user's merge of its pull request then makes the approval count. The item closes once it is resolved when its trigger line says none, and otherwise once its postmortem is merged, or approved on the private record, and every action links its issue.

**Production.** No agent session, an incident's included, holds a credential or a connector that can change production or read its data, and every act on production is done by the user or by the pipeline, and a credential that reaches a session is rotated; `/project-setup` and `/change-request` hold the rest.

## Step contracts

What each step needs before it starts and what it leaves behind. A way in is a row too: what it makes is there for any step after setup. `scripts/check-contracts.py` checks that every need is made by an earlier step or a way in (a need marked *when* applies only in that case), that each maker says it makes its output, and that every home is a row of the project map.

| Step | Needs | Makes |
|---|---|---|
| 1 | idea (outside) | glossary terms, ADRs |
| 2 | — | project map, tracker doc, definition of done, coding standards |
| 3 | effort (outside), project map | decision tickets, sized issue |
| 4 | project map | problem statement, solution brief |
| 5 | solution brief | story map, epic |
| 6 | epic | PRD, story |
| 7 | epic, PRD | design doc, ADRs |
| 8 | epic, PRD, design doc | interface design, visual direction |
| 9 | story, interface design (when step 8 runs for the epic) | refined story |
| 10 | refined story or sized issue or epic | ticket |
| 11 | ticket, definition of done, coding standards, interface design (when step 8 runs for the epic), visual direction (when the product has one) | pull request |
| 12 | pull request, ticket, coding standards, interface design (when step 8 runs for the epic), visual direction (when the product has one) | acceptance verdict, design QA findings, review |
| 13 | pull request, acceptance verdict, review | merged pull request |
| 14 | epic, PRD, merged pull request | retro |
| `/change-request` | change (outside) or triaged issue or postmortem, project map | sized issue, story, epic, incident item |
| `/writing-postmortems` | incident item | postmortem |
| `/triage` | report (outside), tracker doc | triaged issue, ticket |

| Output | Made by | Lives in |
|---|---|---|
| glossary terms | `/grill-with-docs`, `domain-modeling` | Glossary for this repo's code |
| ADRs | `/grill-with-docs`, `domain-modeling` | ADRs |
| project map | `/project-setup` | Documentation |
| tracker doc | `/setup-matt-pocock-skills` | `docs/agents/issue-tracker.md` |
| definition of done | `/project-setup` | Definition of done |
| coding standards | `/project-setup` | Coding standards |
| decision tickets | `/wayfinder` | Issue tracker |
| sized issue | `/change-request` | Issue tracker |
| triaged issue | `/triage` | Issue tracker |
| problem statement | `/define-problem-statement` | Problem statement and solution brief |
| solution brief | `/develop-solution-brief` | Problem statement and solution brief |
| story map | `/user-story-mapping-workshop` | Roadmap |
| epic | `/user-story-mapping-workshop`, `/change-request` | Epics, stories and tickets |
| PRD | `/deliver-prd` | PRDs |
| design doc | `/writing-design-docs` | Design docs |
| interface design | `/ui-design` | Interface designs |
| visual direction | `/ui-design` | Visual direction |
| story | `/deliver-prd`, `/change-request` | Epics, stories and tickets |
| refined story | `/specification` | Epics, stories and tickets |
| ticket | `/to-tickets`, `/triage` | Epics, stories and tickets |
| pull request | `/build-ticket` | Code host |
| acceptance verdict | `/acceptance-review` | Code host |
| design QA findings | `/design-qa` | Code host |
| review | `/code-review-and-quality` | Code host |
| merged pull request | the user | Code host |
| retro | `/epic-retro` | Retros |
| incident item | `/change-request` | Issue tracker |
| postmortem | `/writing-postmortems` | Postmortems |

## Sessions

One role per session, as on a team: product owner (steps 1, 3 to 6, and `/change-request`), architect (2), architect per epic (7), interface designer per epic (8, only when it runs), architect per epic (9 to 10), developer per ticket (11, and the rework its reviews send back; also an incident's postmortem, in a fresh session), reviewer per PR (12, always a fresh session, which runs the whole chain). Rework runs in the ticket's build session when it is still there to resume; otherwise a new session starts from the ticket and its PR. At refinement, the product owner answers the specification's questions in the architect's session. The tracker item is the hand-off between roles: the next session starts from its id, not from a summary. At a boundary inside one role, continue while the next phase needs this one's reasoning; otherwise clear. Keep steps 9 and 10 of one epic in one session when they fit. When `/change-request` finds no project map, setup runs in its session. Build sessions never run in a cloud thread of a Claude project or in a cloud session on several repositories: those read none of a repository's permission rules or hooks, so nothing would keep the merge from the agent.
