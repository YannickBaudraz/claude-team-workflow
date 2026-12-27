# Ask team: the full reading

Read the project's state, find the next step, and answer with the whole picture. [FLOW.md](FLOW.md) holds the main flow, the step contracts and the sessions; read it first.

Before naming any skill, look it up in [REGISTRY.md](REGISTRY.md): its exact command, whether Claude may load it on its own, what it calls, and the arguments that redirect it to this workflow's conventions. A skill missing from the registry is not part of the workflow.

## How to route

1. **Read the state.** Find the project map (the project's `CLAUDE.md` or `AGENTS.md` points to it). No map yet: the project is before setup. A new project, an idea with no working code yet (a README, at most a stub), starts at step 1 with that idea; an existing codebase, with working code or history, starts at step 2. With a map, read the tracker doc it names and check what exists and what is approved: the problem statement and brief, the roadmap, each epic's PRD, design doc, and interface design when step 8 runs for it, the product's visual direction, its stories, tickets, open PRs, and retros, the sized issues whose next step has not started, and the open incident items, whose next command FLOW.md's Incidents gives. Read each one against the step contracts in [FLOW.md](FLOW.md): an output exists when it is in its home and its maker made it. For an epic whose PRD names screens, take its design tier from the PRD's Interface line, as FLOW.md's Design tiers says: at tier C, step 8 does not run. For an epic with an interface design, also read FLOW.md's Interface design: a ticket it calls not ready gets no `/build-ticket` command, and the Next block says to add its `Screens and states:` line; a screen the PRD names and the interface design lacks sends the epic back to step 8. The **frontier** is the first step whose input exists and whose output does not. When the map's Roadmap row says the roadmap is planned at step 4 only when wanted, steps 4 and 5 are not a frontier: with nothing in flight, offer `/change-request` for a change, or step 4 to plan the product.
2. **Size the request.** A change to an existing project that is not sized yet goes to `/change-request <change>` first: it diagnoses or grills the change as needed, sizes it with the user and writes it as one issue for the next session to start from; this router only reads those issues. A *spike* (one question to answer) goes to `prototype` or `research`; its answer goes on the request's issue when it has one, and the request is sized again. A *bounded* change (one ticket's worth) goes straight to the ticket path: write the ticket, then build it. An *architectural* change, or a new product, takes the main flow. Teams don't write a PRD for a typo.
3. **Answer** with: what you found for each step up to the frontier (its home and whether it is approved), the step and why it is next, which session to run it in (see Sessions in FLOW.md), what has to be approved before the step after it, the next command with its arguments, and what comes after it. Always in this form, so the user finds each part in the same place:

   ~~~markdown
   | Step | Home | Found | Approved |
   |---|---|---|---|
   | <each step up to the frontier> | <its home> | <what is there, or **missing**> | <yes and the date, **no**, or no gate> |

   **Step <n>, <name>.** <why it is next: its input exists and its output does not>
   **Session:** <which session runs it>
   **Gate:** <what the user approves before the step after it, or none>

   **Next**
   ```
   <the command with its arguments>
   ```

   **After that:** <the steps that follow, in order, each with its command, its gate, and what it leaves when done (its outputs in the step contracts): at least the next one, and on through this session's steps>

   > **Upgrade recommended:** <only when FLOW.md's Workflow commit says so; otherwise no line, and the answer ends at After that>
   ~~~

   The table is how the user catches a misread state before running anything: name what you did not find as plainly as what you did. Keep the template's table headers and bold labels exactly as written, in English, whatever language the rest of the answer is in. There is one Next block, always: when a gate or a choice comes before any command can run, it says what the user does first, and never holds a command that cannot run yet; for a choice, it holds one line per option, with nothing between them. Done when the user can paste the Next block and knows where.
4. **Save the answer** when it is about the project in this folder: the one whose map you read, or the codebase you are setting up; never for an idea asked from another project's folder. Save it, exactly as printed, in `.claude/ask-team/` of the main checkout (the first path `git worktree list` prints; this folder when it is not a git repo), without opening anything already there: write it as a new file, `<yyyy-mm-dd-hhmm>-<step-n or the way in>.md`, its time taken from `date +%Y-%m-%d-%H%M` so two answers of one day never share a name, starting with the date and the commit, then in one shell command copy it over `latest.md` and write `*` into `.claude/ask-team/.gitignore`, so git ignores the folder whatever the project's own rules say. Saving ends there: list nothing afterwards to check it. These files are all this skill writes. When nothing was saved, say why in one line.

## Ways in

- A feature, an improvement or a bug fix the user brings to an existing project: `/change-request <change>`.
- A bug report or request that arrived from outside: `/triage`. A bounded one it marks ready for an agent is already a ticket, built at step 11; anything bigger is marked ready for a human, and `/change-request <issue>` then sizes it from its brief, without a second grilling. A report that arrived through the private vulnerability intake takes the private path, below.
- Something broken that resists a first look: `diagnosing-bugs` loads on its own; for a hard one, `/diagnosing-bugs` explicitly.
- Production incident: it comes before everything else in flight. The user mitigates first, as the project's runbook says when it has one, then `/change-request <incident>` brings the fix, starting from a failing regression test. Nothing is installed or enabled first.
- A suspected security incident or vulnerability, however it arrived: the same route on the private path, from its first step. A report that arrived through the private vulnerability intake, as a draft security advisory, is triaged first with `/triage <its advisory> (private path)`, after the mitigation when it is live. Its reproduction, its fix and its record stay private until the fix is released.
- A resolved incident whose postmortem is due: `/technical-writing`, then `/writing-postmortems <incident>`, in one fresh session, once its fix is merged.
- A postmortem's actions: `/change-request <postmortem>`, one session for all of them.
- A huge, foggy effort: `/change-request <effort>`, like any change. When the way is unclear, its Next line sends the effort to `/wayfinder`; once the map clears, `/change-request <map>` sizes and places it, instead of going straight to step 4.

## Incidents

A production incident takes the workflow's own route, in this order:

1. It is expedite work: it comes before every other item in flight, a ticket being built included.
2. The user mitigates, and logs each signal and each act with its time on the incident's item when they can, with no secret and no personal data: rolls back, turns the flag off or restores, as the runbook's first-response section says when the project has one. With no deploy target, a broken published release is yanked or deprecated. An agent may diagnose, read-only, as `/change-request` allows; every act on production is the user's or the pipeline's.
3. `/change-request <incident>` opens or completes the incident's item, with its postmortem trigger, and brings the fix as expedite, with diagnosing-bugs' reproduction, starting from a failing regression test.
4. When a trigger fired, the postmortem follows the fix, in a fresh session: `/technical-writing`, then `/writing-postmortems <incident>`. Its actions come back through `/change-request <postmortem>`, all in one session.

A postmortem is due only when FLOW.md's Incidents says so, from the fixed lines of the incident's item: resolved, a trigger that fired, no postmortem link. The Next block then holds both commands, each on its own line, followed on that line by its row's Arguments in full, never shortened or left out.

The answer's Next block holds the mitigation alone, in one short line: what to roll back, turn off, restore, yank or deprecate. What to tell users, and the rest, goes above it or in After that, which starts with `/change-request <incident>`. Never tell the user to install or enable a plugin for an incident. The workflow has no incident skill yet: when one is chosen, it comes in at mitigation, step 2, with its own row in REGISTRY.md, and its plugin's other skills are denied or registered in the same change. Until then, name no skill at mitigation.

A suspected security incident or vulnerability, live or only reported, takes the private path from its first step: everything that describes the weakness (the report, the reproduction, the investigation notes, the failing regression test and the fix) stays in a private place until the fix is released, and on a public repository nothing of it is pushed there or opened there as a PR before the release. A live one is mitigated first, as above. The answer prints `/change-request <the suspected weakness> (private path)`, in its Next block or, for a live one, first in After that, so that session keeps it off any public tracker. One case is triaged first: a report that arrived through the private vulnerability intake, which opens a draft security advisory on the code host. The answer prints `/triage <its advisory> (private path)`, followed on the same line by the `/triage` row's Arguments in full, never shortened or left out, in its Next block or, for a live one, first in After that, after the mitigation. Its Arguments keep the triage on the private record and run its verification sandboxed against a local or scratch copy, and `/change-request <the report> (private path)` follows it. Any other suspected weakness, whether reported privately in another way or found live, goes straight to `/change-request`, never to `/triage`. `/change-request` and `/build-ticket` say how the path runs. When the user comes back to a security incident already recorded, its item sits on the private record, which this router cannot read on a public repository: say so, and ask the user for the item's fixed lines. When they say that it is resolved with a trigger and no postmortem yet, print the postmortem's two commands as above, with `(private path)` after the incident.

## Any time

`research` (a cited write-up of primary sources), `codebase-design` (deep-module vocabulary), `domain-modeling` (a contested term, an ADR), `wizard` (steps only the user can take), `lesson-learned`, `/handoff` (only when the work moves to another folder, tool or person).

## Maintenance

After installing, removing or updating a skill of this workflow, or changing SKILL.md, ROUTER.md or FLOW.md, update [REGISTRY.md](REGISTRY.md), its Does line included, and run `python3 ~/.claude/skills/ask-team/scripts/check-registry.py`. It checks that every skill these files name is in the registry, that each skill's visibility matches the settings, that no skill calls one Claude cannot load, that the step contracts close, through `scripts/check-contracts.py`, that the upgrade entries are well formed and in order, and that the workflow page can still be built from these files and the registry. CI runs the contract check on every pull request. The contract check proves that no hand-off is missing, not that a skill does what its row says; `tests/routing/run.py` in this repo runs this router on fixture projects and checks the command it answers. Run it after changing them, in both modes. When a real project gets a wrong answer, add its state as a scenario there before fixing the router. GitHub publishes that page on every push to `main`.
