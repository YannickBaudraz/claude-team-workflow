---
name: ui-design
description: Designs an epic's screens in the real app, as much as its design tier asks, and records the epic's interface design. A new product or surface gets 3 reasoned directions, sketched, built, reviewed and merged with the user; new screens from existing patterns get one, reviewed and confirmed.
argument-hint: "<epic>"
disable-model-invocation: true
---

# UI design

Step 8 of the flow, for an epic whose design tier is A or B: the interface designer's part, after the PRD and the technical design. The skill carries the design thinking: it turns the product's jobs and the user's **taste rules** into **directions**, shows them early and cheaply, then builds and reviews what is still in play. A good design usually **merges** the best parts of several directions, so the skill harvests parts across variants and the user steers the merge.

Reference files in this folder:

- `REASONING.md`: how a designer gets from jobs to directions, the direction format, and pointers to `decisions/`.
- `CRAFT.md`: the **craft floor** every screen meets in every theme the product ships, whatever the style.
- `REVIEWER.md`: the brief for the **fresh eyes** review.

Sections 1 to 7 are the full run, which tier A takes. Tier B takes the shorter path of *At tier B*, the last section.

Name no model when you start a subagent, so each one runs on the session's own: the user chooses from their work.

The user decides; the skill shows. Every point the user has not decided (an open taste word, a recommendation taken while they were away, a finding set aside) stays visible as open, labelled as the skill's reading, until they decide it.

## 1. Load the jobs and the taste rules

- Read the project map, the epic, its PRD, its design doc for the technical limits the screens work within, and the glossary and ADRs it touches. When the epic's interface design, or the visual direction this epic writes, already exists, approved or not, review it with the user instead of starting over, then go to section 7 to fold in their changes and write the approval line. When the PRD names screens that the interface design lacks, design those screens alone, each at its own tier, and fold them into it at section 7; a tier C one is only listed there. When the product's visual direction is still a draft that another epic wrote, settle its approval with the user first, and write its approval line as section 7 says.
- Settle the **design tier**, as Design tiers in `~/.claude/skills/ask-team/FLOW.md` defines it, from the PRD's Interface line, the visual direction and the existing screens. When the line names no tier, or the screens call for another one, propose the tier with its reason. Once the user agrees, write it on the line; the rest of the PRD stays as approved. For an epic reopened for missing screens, the tier below is that of those screens, and the line keeps the epic's highest. Then:
  - **Tier A:** go on through section 7.
  - **Tier B:** finish this section, then follow *At tier B*.
  - **Tier C:** in a reopened epic, list the screens at section 7. Otherwise, stop here: tell the user that the screens follow the visual direction, that design QA checks them at review, and that refinement is next: `/specification <story>`.
  - **A mix:** the epic takes its highest tier. Design only the screens of tier A or B. Section 7 lists each tier C screen.
- List the screens the epic adds or changes, and write each one's job in one line: the user's situation, what they get done there, how often. Check each job line against the epic's tasks for that screen, so no task is dropped: the review later judges only the jobs written here.
- Find the product's taste rules in its visual direction, where the project map puts it; when there is none yet, ask who the screens are for, what the product must feel like, and what they want to avoid. For a client project, the client's brand guidelines and accessibility obligations, which the map's Client section links, are inputs to the taste rules and the visual direction, and every direction keeps to them.
- Give every rule, found or given, a **test**: how a reviewer would tell from a screenshot that a screen breaks it. Map every clause of the user's taste statement to a rule, so none is dropped.
- Ask about every rule without a test, and every assumption the user could correct, in one batched question. Ask what each vague word means to them. When examples help, offer readings that span the plausible range and say what each would look like; a single execution offered as a yes/no turns a choice into a confirmation. When an answer names something to avoid, ask what they want in its place.
- Write each rule in the user's words, with the skill's reading beside it, labelled as such. A word the user hands back or cannot pin down becomes an **open word**: recorded, and shown in step 2, never settled silently.
- Find which themes the product ships and which widths it targets, in the project map or by asking. Without an answer, use every theme the app has and the narrowest and widest widths its layout handles, and write them down as an assumption.

**Done when** the PRD's Interface line names the tier the user agreed to, every screen has its job, the themes and widths are known, and every taste rule has a test or is an open word the user knows about.

## 2. Write the directions

Read `REASONING.md`. Write the shared question and ranked criteria; every taste rule a screenshot can check counts among the criteria.

**Explore.** Start one `general-purpose` subagent with the paths of `REASONING.md` and `CRAFT.md`, the screens' jobs, the taste rules, the question and the criteria. Ask it for 8 to 10 ideas, one line each, each a different answer to the question on the structural axes, with visual language at most a mood word: typefaces, colour roles and action style are decided later, by agents that read `decisions/` first. In one list it sees its earlier ideas, so it can move each new one away from them.

**Pick.** Rank the ideas against the criteria and record the ranking in `directions.md`, one reason per idea. Pick 3 that rank well and are distinct as `REASONING.md` defines it, judged on the screen that carries the first criterion; between two that fit about equally, take the one that differs more.

**Develop.** Develop each picked idea with its own `general-purpose` subagent, all started in parallel. Give each one the paths of `REASONING.md` and `CRAFT.md`, the jobs, the taste rules with their tests, the open words, the question and criteria, and its one idea, and ask for one direction with every field of the direction format and every item each `decisions/` file asks to write down. Each direction also names the taste rule its bet strains most, with a measure, or says it strains none. Give it nothing else: the other ideas, or this conversation, would pull it towards them. Send back a direction that misses a field or a write-down item.

**Compare surfaces.** Put the three directions' surface decisions side by side: typeface roles, colour roles, how actions are treated, theme surfaces. For each choice all three share, quote the taste rule, job or existing-product constraint that forces it, or mark it open. For an open shared choice, develop one direction with it answered differently, or put it to the user below.

Save the directions in `directions.md` where the prototype will live, with the ranking, the surface table and your recommendation.

**Headline stop.** Show the user, in a few lines: the question; each direction's name, headline and the taste rule it strains, if any; the surface table, with its open choices; the top unpicked idea and why it was not picked; your recommendation. Sketch once they confirm or adjust.

**Done when** every direction has all its fields, every pair is distinct or the user knows why not, and the user has seen the headlines and the surface table.

## 3. Sketch, then build what is still in play

Use the `prototype` skill's UI branch, on the real route with the real data, one variant per direction, switchable with `?variant=`.

**Shared base.** After the directions are settled, build only what every direction agrees on (data access, formats, validation, the switcher), and settle once the conventions that are not design choices: locale, date and number formats. A builder that finds a conflict with the base reports it; reconcile reports before shooting.

**Serve.** Start the dev server so it fails rather than moving to another port, and confirm the URL serves this project before handing it on.

**Sketch.** Render first the one or two screens where each direction's bet shows, in every theme at one width, finished far enough that the look can be judged. Shoot them (step 4's rules) and show them to the user next to the headlines. This is the cheap moment to steer: drop a direction, swap a part, mix, or answer an open word.

**Build.** Build the directions still in play, scoped to the decision: the screens and states where they differ and where each bet shows, plus the states the jobs and taste rules depend on. Write down per variant what stays out for the real build. Builders look at their first screen as soon as it exists, check the facts the jobs depend on at real window heights, and work to the same self-check scope.

**Done when** every variant still in play renders on the real route in every theme the product ships, and the user has seen the sketches.

## 4. Take the screenshots

Find how the project renders, taking the first that exists: a project skill that screenshots or runs the app, the run command in the project map or README, the `run` skill. When no browser tool is installed, stop and tell the user: installing one is their call.

- **Shot list:** to compare variants, only the screens and states the choice turns on, in every theme and width. For the final design, or any screens with no variant to compare, every screen in every theme and width, and every state the jobs and the epic name. Script the clicks each state needs.
- **Settings:** shoot in the target users' locale and time zone; capture window-height frames (top and scrolled) where layers are sticky or fixed; capture time-dependent states at the times `CRAFT.md` names; hide prototype-only controls.
- **Check:** open every shot and confirm it shows the state its name says, at a size where that can be seen; retake any that does not.
- Keep shots and helper scripts in a folder unique to this project and run.

**Done when** every planned shot exists and shows its state.

## 5. Review with fresh eyes

For each variant, start a `general-purpose` subagent, all in parallel. Give it the path of `REVIEWER.md`, the shots' paths with the capture settings as facts, the taste rules with their tests, each screen's job, and the points the user has dismissed. Give it nothing else: the directions and this conversation would bias it towards the work.

- **Align** findings across variants before fixing: the same problem gets the same rank and the same fix decision everywhere.
- **Fix** every blocker and major marked craft or taste, and every job major that leaves the direction itself intact. A doubtful finding gets a targeted shot before anything is built for it.
- **Verify** each fix in the state and by the measure of its finding, with the same tools as step 4. A fix that could not be verified, and every known leftover, goes to the user with the variant.
- **Only the user dismisses** a finding. A point set aside without them stays open, visible to later reviewers, and listed to the user, naming any brief line it misses.

**Done when** every variant has its review, and each blocker and major is fixed and verified, or listed to the user as open.

## 6. Merge with the user

Re-derive everything from the rendered evidence, not from the direction texts:

- **Parts worth keeping:** per variant, the parts that serve the jobs and taste rules best, from the shots and the reviews' Keep lines, each with its separable parts from the direction.
- **Strains:** per variant, every taste rule or brief line its rendered screens strain, with a measure, and every departure from an explicit brief line as "departs from: <line>".
- **Proposed merge:** the combination of parts you recommend, with the reason for each part and the conflicts between parts. Say whether this differs from your step 2 recommendation, and why. Offer one or two alternative merges.

Present the parts, strains and merges, with shots grouped so one screen and theme compares across variants, the `?variant=` URLs, every fix since the last review, what went unreviewed, and the unpicked ideas. The user adds, swaps or drops parts.

Build the merge as a variant, shoot it as the final design (section 4), and give it a fresh-eyes review of its state. A single direction taken as it is gets the same shots and review. Tell the user this review is due before they approve. Repeat until the user approves.

**Done when** the user approves a merge or a single direction, and its final state has been reviewed.

## 7. Record the direction

Write the epic's **interface design** where the project map puts interface designs, as the direction now stands: review, merge and user changes folded into the fields and tables they change, so no later text contradicts an earlier one. It holds the shared question and criteria, the taste rules with their tests, the approved direction with every field (each part says which variant it came from), what stays out for the build, the gaps left for the build, and one line per variant and unpicked idea with why it was not taken. It also names the epic's design tier, and lists each tier C screen with its job, its states and the words `follows the visual direction`.

Say at the top what the user did not decide: open words, the skill's readings, choices made while they were away, and whether the recorded state was reviewed after its last change. Capture the prototype as the `prototype` skill says, keeping every variant reachable, and point to its branch from the interface design.

When the product has no visual direction yet, also write its **visual direction** where the project map puts it: the taste rules with their tests, and the approved direction's surface decisions (typeface roles, colour roles, how actions are treated, theme surfaces), each with its reason. Later epics read it in section 1 and keep to it.

When the user approves, end each document with the line `Approved by <their name> on <date>`. For a client project whose contract has the client approve the interface design or the visual direction, write that line only once the client's decision is recorded in writing, through the documentation tool's approval feature or an email or ticket kept as evidence, and link it beside the line. In a public repo, name the client's approver by role only, and link where the map's Client section keeps the client's details, without quoting the evidence.

The build at step 11 reads the screens and states each ticket names, and compares its screenshots with the interface design. At step 12, `/design-qa` reviews the built screens with `REVIEWER.md`, the same way.

**Done when** the interface design, and the visual direction when the product had none, are written with their approval lines and the prototype pointer, and the main branch holds neither the variants nor the switcher.

## At tier B

New screens built from existing patterns: one structure and one look, which extend the visual direction. This section replaces sections 2, 3 and 6. Sections 1, 4, 5 and 7 hold, with one variant.

- **Develop one direction.** Read `REASONING.md` and `CRAFT.md`. Write the question, the ranked criteria, and one direction with every field of the direction format. Name the existing screen or pattern that each new screen builds on. Take each surface decision from the visual direction; one it does not answer is an open choice, shown at the confirmation.
- **Stop when a screen needs a pattern the product does not have.** Its tier is then A: settle it with the user as section 1 says, and take the full run.
- **Build it** with the `prototype` skill's UI branch, on the real route with the real data, as *Shared base* and *Serve* in section 3 say. The headline stop and the sketch stop do not apply.
- **Shoot and review it** as the final design, as sections 4 and 5 say: one fresh-eyes review, with its blockers and majors fixed and verified.
- **Confirm it once.** Show the user the URL, the shots, the headline, the open words and choices, the fixes made since the review and every finding still open. When they ask for a change, make it, shoot it, have its state reviewed again, and show it again. Their yes is the approval: section 7 writes the approval line from it, once the client's decision is in when the contract asks for one, and nothing else waits on a gate.

**Done when** the user confirmed the rendered screens, their final state was reviewed, and section 7's documents are written.
