---
name: ui-design
description: Designs an epic's screens as much as its design tier asks, and records the epic's interface design. A new product or surface gets references for the look, 3 grey layouts to choose from, then 2 or 3 looks on the chosen layout, all judged on images; the chosen design is completed in the same clickable pages, without app code, and reviewed. New screens from existing patterns get one design, reviewed and confirmed.
argument-hint: "<epic>"
disable-model-invocation: true
---

# UI design

Step 8 of the flow, for an epic whose design tier is A or B: the interface designer's part, after the PRD and the technical design. The skill carries the design thinking: it turns the product's jobs into **layouts**, the user's taste into **looks**, and shows each as images before it asks for a choice. The layout is settled first, in grey, so that no colour or typeface decides it. The user can take parts of several layouts, and of several looks.

Reference files in this folder:

- `REASONING.md`: how a designer gets from jobs to directions, the direction format, and pointers to `decisions/`.
- `CRAFT.md`: the **craft floor** every screen meets in every theme the product ships, whatever the style.
- `REVIEWER.md`: the brief for the **fresh eyes** review.
- `comparison/`: the **comparison** for every stop. Each design opens as its own full page, live, with a floating bar at the bottom centre that moves between designs and leads to the page that shows them side by side with the references. Write the `designs.json` that the first comment of `compare.html` describes into the prototype folder, then run `serve.py`, whose `--help` says how. It checks that the user can compare the designs, and only then serves them and prints the URLs. Fix what it names and run it again. **The user gets no URL that it did not print**, and no design that changed since its last check.

Sections 1 to 7 are the full run, which tier A takes. Tier B takes the shorter path of *At tier B*, the last section.

Name no model when you start a subagent, so each one runs on the session's own: the user chooses from their work.

The user decides; the skill shows. **Never ask the user to judge a look, a layout or a change to one from words**: show it first, then ask. In words, ask only what words can settle, such as a fact, a format, a term or something to avoid. Ask every question with the question tool (AskUserQuestion), never as a list in a message: offer the likely answers as options, and the user can always type their own. What they need to know first, such as the page to open, goes in the message before it. Every point the user has not decided (an open taste word, a recommendation taken while they were away, a finding set aside) stays visible as open, labelled as the skill's reading, until they decide it.

## 1. Load the jobs and the taste rules

- Find how the project renders and is shot, as section 4 says, before anything else: every stop shows images. When no browser tool is installed, stop and tell the user.
- Read the project map, the epic, its PRD, its design doc for the technical limits the screens work within, and the glossary and ADRs it touches. When the epic's interface design, or the visual direction this epic writes, already exists, approved or not, review it with the user instead of starting over, then go to section 7 to fold in their changes and write the approval line. When the PRD names screens that the interface design lacks, design those screens alone, each at its own tier, and fold them into it at section 7; a tier C one is only listed there. When the product's visual direction is still a draft that another epic wrote, settle its approval with the user first, and write its approval line as section 7 says.
- Settle the **design tier**, as Design tiers in `~/.claude/skills/ask-team/FLOW.md` defines it, from the PRD's Interface line, the visual direction and the existing screens. When the line names no tier, or the screens call for another one, propose the tier with its reason. Once the user agrees, write it on the line; the rest of the PRD stays as approved. For an epic reopened for missing screens, the tier below is that of those screens, and the line keeps the epic's highest. Then:
  - **Tier A:** go on through section 7.
  - **Tier B:** finish this section, then follow *At tier B*.
  - **Tier C:** in a reopened epic, list the screens at section 7. Otherwise, stop here: tell the user that the screens follow the visual direction, that design QA checks them at review, and that refinement is next: `/specification <story>`.
  - **A mix:** the epic takes its highest tier. Design only the screens of tier A or B. Section 7 lists each tier C screen.
- List the screens the epic adds or changes, and write each one's job in one line: the user's situation, what they get done there, how often. Check each job line against the epic's tasks for that screen, so no task is dropped: the review later judges only the jobs written here.
- Find the product's taste rules in its visual direction, where the project map puts it; when there is none yet, take them from the PRD: who the screens are for, how the product must feel, and what to avoid. For a client project, the client's brand guidelines and accessibility obligations, which the map's Client section links, are inputs to the taste rules and the visual direction, and every design keeps to them.
- Ask for **references**, unless the visual direction already settles the look: two or three apps, sites or screenshots whose look the user likes, and what they like in each. Offer to propose some in the same question.
  - **The user has some:** look at each one, from their file, or from an image of its interface found the way the next point says. When you find none, ask for a screenshot.
  - **The user has none, or wants more:** find four to six real products that people use for similar work and that are well regarded for their design. Spread them from calm to expressive. For each, find an image of the interface itself: the screenshots a product publishes on its feature and help pages, taken as image files, show it better than a shot of a page that mostly sells. When a site refuses automated visits, take another product. Open every image. Keep it only when it is the right product and its interface fills enough of it to be judged, with no banner in front. Replace a product that has none. Put the images on the comparison's references page, with their links. Never offer a product by name alone. Ask which ones they like and what in each; when they like none, ask what is wrong with them and find others.
  - Write down, per reference, what the user likes in their words, and beside it what you see that carries it. A reference sets the qualities to reach. Its brand, its screens and its assets are not copied.
  - Save an image of every reference: sections 2 and 3 show them. An answer still missing is asked again at the layout stop, never later.
- Give every rule, found or given, a **test**: how a reviewer would tell from a screenshot that a screen breaks it. Map every clause of the user's taste statement to a rule, so none is dropped. A rule that says only what to avoid stays in the user's words: do not turn it into a longer list of banned styles. The references say what to aim for.
- Ask everything at once, the references included, and ask only what the PRD, the project map and the design doc leave open. Words can settle: the assumptions the user could correct, the formats and terms, what to avoid, and what a vague word means for the job. A word about look or layout, such as "bold" or "premium", is not asked here: it becomes an **open word**, which the images of sections 2 and 3 read in different ways. So does any choice of style.
- Write each rule in the user's words, with the skill's reading beside it, labelled as such. A word the user hands back or cannot pin down is an open word too. Record each open word: the user settles it on the images, never you silently.
- Find which themes the product ships and which widths it targets, in the PRD, the project map or by asking. Without an answer, use every theme the app has and the narrowest and widest widths its layout handles, and write them down as an assumption.

**Done when** the PRD's Interface line names the tier the user agreed to, every screen has its job, the themes and widths are known, every taste rule has a test or is an open word the user knows about, and the references are asked for when the look is open.

**At tier A, do not wait for the answers:** as soon as the screens' jobs are written, start *Explore* in the background, then send the questions. An answer that changes a job or a criterion is taken in at *Pick*.

## 2. Settle the layout, in grey

Read `REASONING.md`. Write the shared question and ranked criteria, from the jobs. The look has no part in this section.

**Explore.** Start one `general-purpose` subagent with the path of `REASONING.md`, the screens' jobs, the question and the criteria. Ask it for 8 to 10 ideas, one line each, each a different answer to the question on the structural axes, with no visual language. In one list it sees its earlier ideas, so it can move each new one away from them.

**Pick.** Rank the ideas against the criteria and record the ranking in `directions.md`, where the prototype will live, one reason per idea. Pick 3 that rank well, or fewer when the jobs leave fewer reasonable structures, and are distinct as `REASONING.md` defines it, judged on the screen that carries the first criterion. An idea that makes the everyday work slower does not rank well, however striking it is.

**Draw.** Start the drawings as soon as the ideas are picked, and write the ranking while they run. Give each picked idea to its own `general-purpose` subagent, all in parallel. All get the same brief, in one file:

- the jobs, the question and the criteria;
- the one or two screens to draw, the same for all, with what the PRD puts on each;
- one sample of the real data, and the design doc's limits, so that no layout shows a figure the product cannot give;
- the taste rules that concern structure;
- for a product that has screens, images of its shell and nearest screens, and `decisions/existing-product.md`;
- the paths of the `decisions/` files on layout, navigation, collections, records and actions.

Each one gets its own idea beside it, and neither the other ideas nor this conversation, which would pull it towards them. It draws at once, with no written outline: static HTML at a desktop width, and at a phone width when the product targets phones, in greys, with one plain typeface and no icon set or decoration. The user will click through it: the screens lead to each other by links, and the main controls of its idea respond, as *What responds* says. Nothing is saved, and any other control can stay still. It shoots its pages, and hands back the images and the file.

**What responds.** Pages drawn for the user need no framework and no build step. HTML and CSS open a menu, a dialog or a details block without a script. When a click changes what several parts of a page show, such as a filter, a sort or a selection, use Alpine.js over the sample data. Save its one file once in the prototype folder, at a named version, and load it from there in every page, so that the pages work without a network. Do not use React, the app's own framework, or scripts that write HTML by hand.

Open every image. Have what is broken fixed before the user sees it.

**Layout stop.** Give the user the comparison: the URL of the first layout, live, the side-by-side page with the references, and one plain sentence per layout that says how it arranges the work. Say that colour and type come next. Ask which one they would use, with one option per layout and one for none, and which parts of the others they want in it. Give your recommendation and its reason. When they mix or change something, draw the result and show it. When none is right, ask what is missing and go back to *Explore* with it.

**Done when** `serve.py` passed on what the user saw, and they chose a layout from it, in its final arrangement.

## 3. Settle the look, then complete it

**Looks.** Give the chosen layout to two or three `general-purpose` subagents, all started in parallel. Each gets the images and the file of the layout, the references with what the user likes in each, the taste rules with their tests, the open words, the path of `CRAFT.md` and of the `decisions/` files on character, register, colour, type, density, form and icons, and the reference that leads it: one reference each, or a blend of what the user likes in several. All stay within the range the references span, and the user sees them from the calmest to the most expressive. Do not give it the name of the layout's idea: a look comes from the references and the job, never from acting out an idea. It keeps the layout, and what responds in it, and hands back the same screens with a finished look, in every theme, following `prefers-color-scheme`, with a few lines on its typeface roles, colour roles, how actions are treated and theme surfaces, each with its reason.

When the visual direction already settles the look, one look that extends it is enough, and images of the existing screens take the place of the references.

Looks can resemble each other. When two are nearly the same, show one. Never push one away from another by banning colours or styles: the references decide, not the difference.

**Quality check.** Before the user sees the looks, start one fresh `general-purpose` subagent. Give it the images, the references, the jobs, how often the screens are used and the taste rules, and nothing on how the looks were made. Ask it, for each look:

- Does it have the qualities the user likes in the references?
- Would the product's users want to work with this screen as often as the job asks? What would tire, distract or embarrass them?
- What looks unfinished beside the references?

It answers `show` or `redo`, with what to change. Redo a look once. A look that still fails is dropped and the user is told. When none passes, say so, show the best one as not good enough, and ask what is missing.

**Look stop.** Give the user the comparison: the URL of the first look, live, the side-by-side page with the references, and one plain sentence per look. Leave out typeface names, colour values and measures, unless they ask. Ask which look comes closest, with one option per look and one for none, and what they like and dislike in each, then settle the open words by pointing at what the images show. When their answer changes a look, edit that look in place, once, check it as *Changes* in section 6 says, and show it again. Draw a second version only when the answer can be read in two ways that an image must settle, and only of the part in question. Go on once they say that one look is right.

**Complete the design.** Once the look is settled, draw what the user has not seen yet, in the same pages as the look:

- every other screen the epic adds or changes;
- the states that need a design decision of their own, such as an empty list or a page that can only be read. A state is its screen opened with `?state=<name>`. One that only changes a few words, or repeats a pattern already drawn, is described in the interface design, not drawn.

The pages stay drawings that respond, as *What responds* in section 2 says, with the sample data in them. **Write no code of the app:** no call to its backend, no validation, no saving, nothing in its source folders. The tickets of step 11 build all of that, so building it here is doing it twice. Give each screen to its own subagent, all in parallel, or do it with one when little is left. They share the look's style files and extend them, without copying them. Then list the finished design alone in `designs.json`, with every screen and state, and run `serve.py`.

**Done when** `serve.py` passed on what the user saw, they chose a look from it, and it passes on the finished design, which holds every screen of the epic in every theme the product ships.

## 4. Take the screenshots

For a design drawn at tier A, shoot the pages `serve.py` serves, with `?bare=1` or `&bare=1` to hide the bar. For screens in the app, find how the project renders, taking the first that exists: a project skill that screenshots or runs the app, the run command in the project map or README, the `run` skill. When no browser tool is installed, stop and tell the user: installing one is their call.

- **Shot list:** to compare layouts, looks or variants, only the screens and states the choice turns on. For the final design, or any screens with no variant to compare, every screen in every theme and width, and every state drawn; for screens in the app, every state the jobs and the epic name. Script the clicks each state needs.
- **Settings:** shoot in the target users' locale and time zone; capture window-height frames (top and scrolled) where layers are sticky or fixed; capture time-dependent states at the times `CRAFT.md` names; hide prototype-only controls.
- **Check:** open every shot and confirm it shows the state its name says, at a size where that can be seen; retake any that does not.
- Keep shots and helper scripts in a folder unique to this project and run.

**Done when** every planned shot exists and shows its state.

## 5. Review with fresh eyes

Start a fresh `general-purpose` subagent. Give it the path of `REVIEWER.md`, the shots' paths with the capture settings as facts, the taste rules with their tests, each screen's job, and the points the user has dismissed. Give it nothing else: the directions and this conversation would bias it towards the work.

- **Fix** every blocker and major marked craft or taste, and every job major that leaves the chosen layout and look intact; one that does not goes to the user. A doubtful finding gets a targeted shot before anything is built for it.
- **Verify** each fix in the state and by the measure of its finding, with the same tools as step 4. A fix that could not be verified, and every known leftover, goes to the user.
- **Only the user dismisses** a finding. A point set aside without them stays open, visible to later reviewers, and listed to the user, naming any brief line it misses.

**Done when** the design has its review, and each blocker and major is fixed and verified, or listed to the user as open.

## 6. Approve with the user

Show the finished design, from the rendered evidence and not from earlier texts. Say which screens and states the user sees for the first time:

- the URLs that `serve.py` printed, and the shots grouped by screen;
- every difference from the layout and the look the user chose, with its reason;
- **strains:** every taste rule or brief line the screens strain, with a measure, and every departure from an explicit brief line as "departs from: <line>";
- every fix since the last review, what went unreviewed, and every open point.

**Changes.** The user changes, swaps or drops parts, including parts of the layouts and looks they did not choose.

- **A change you propose**, such as the fix of a minor finding, is drawn before you offer it. The user chooses between the image before and the image after.
- **A change of colour, weight or size** can move what stands out. On the new image, in every theme, check that what the screen's job needs first still stands out first. When it does not, show the user a version that keeps the order beside the one they asked for, and say why.

Draw each change, shoot it as the final design (section 4), and give the screens it touches a fresh-eyes review.

**Ask for the approval last**, once no change is waiting and the review has seen every one. Never put it in the same question as a change still to make. A visible change after the approval opens it again: draw it, have it reviewed, and ask again.

**Done when** the user approves the finished design as they last saw it, and that state has been reviewed.

## 7. Record the direction

Write the epic's **interface design** where the project map puts interface designs, as the direction now stands: the review's and the user's changes folded into the fields and tables they change, so no later text contradicts an earlier one. It holds the shared question and criteria, the taste rules with their tests, the approved design as the screens show it: the layout, the look's typeface roles, colour roles, action treatment and theme surfaces, and why the user chose each (each part says which layout or look it came from), what stays out for the build, the gaps left for the build, and the references with what the user likes in each, and one line per layout, look and unpicked idea with why it was not taken. It also names the epic's design tier, and lists each tier C screen with its job, its states and the words `follows the visual direction`.

Say at the top what the user did not decide: open words, the skill's readings, choices made while they were away, and whether the recorded state was reviewed after its last change. Capture the prototype as the `prototype` skill says, with the images of every layout and look, and point to its branch from the interface design.

When the product has no visual direction yet, also write its **visual direction** where the project map puts it: the taste rules with their tests, and the approved direction's surface decisions (typeface roles, colour roles, how actions are treated, theme surfaces), each with its reason. Later epics read it in section 1 and keep to it.

Words alone do not keep a design, so keep it exactly, on the main branch with the documents:

- **The approved images:** every screen and state drawn, in every theme and width, in a folder named after the epic beside its interface design. Name each one `<screen or state>-<width>-<theme>`, as WebP when the screenshot tool can write it, and name its image beside each screen and state in the interface design. When a change is approved later, replace its images.
- **The exact values**, when the app does not hold them yet: colours in every theme, type styles, spacing, corners, borders and shadows, as CSS custom properties taken from the look's own style file, never typed again by hand. They go in one CSS file beside the visual direction, which links to it. Its first line says that the build turns it into the app's theme, which then replaces it.

When the project map puts these documents outside the repo, both go in the repo's `docs/interface/`, and the documents link to them.

When the user approves, end each document with the line `Approved by <their name> on <date>`. For a client project whose contract has the client approve the interface design or the visual direction, write that line only once the client's decision is recorded in writing, through the documentation tool's approval feature or an email or ticket kept as evidence, and link it beside the line. In a public repo, name the client's approver by role only, and link where the map's Client section keeps the client's details, without quoting the evidence.

The build at step 11 reads the screens and states each ticket names, starts from the exact values, and compares its screenshots with the approved images. At step 12, `/design-qa` reviews the built screens with `REVIEWER.md`, the same way, and compares them with those images.

**Done when** the interface design, and the visual direction when the product had none, are written with their approval lines and the prototype pointer, the images and the values are beside them and match the approved state, and the main branch holds none of the prototype's pages.

## At tier B

New screens built from existing patterns: one structure and one look, which extend the visual direction. This section replaces sections 2, 3 and 6. Sections 1, 4, 5 and 7 hold. An open word is settled at the confirmation.

- **Develop one direction.** Read `REASONING.md` and `CRAFT.md`. Write the question, the ranked criteria, and one direction with every field of the direction format. Name the existing screen or pattern that each new screen builds on. Take each surface decision from the visual direction; one it does not answer is an open choice, shown at the confirmation.
- **Stop when a screen needs a pattern the product does not have.** Its tier is then A: settle it with the user as section 1 says, and take the full run.
- **Render it in the app**, on a prototype branch, from the components it already has, with sample data written in the page: no call to the backend, no validation, no saving. The tickets of step 11 build those. Start the dev server so it fails rather than moving to another port, and confirm the URL serves this project. The layout and look stops do not apply: the user sees the screens at the confirmation.
- **Shoot and review it** as the final design, as sections 4 and 5 say: one fresh-eyes review, with its blockers and majors fixed and verified.
- **Confirm it once.** Show the user the URL, the shots, one plain sentence on the idea, the open words and choices, the fixes made since the review and every finding still open. When they ask for a change, make it, shoot it, have its state reviewed again, and show it again. Their yes is the approval: section 7 writes the approval line from it, once the client's decision is in when the contract asks for one, and nothing else waits on a gate.

**Done when** the user confirmed the rendered screens, their final state was reviewed, and section 7's documents are written.
