---
name: build-ticket
description: Build one ticket test-first on its own branch and open a pull request for review.
argument-hint: "<ticket id> [pair <dials>]"
disable-model-invocation: true
---

# Build ticket

One ticket, one branch, one pull request: the developer's role on a team. Reviewing it belongs to another session. When the reviews send the ticket back, the rework is this skill's too: when the ticket's pull request is already open, or on the private path its branch has review verdicts on the private record, go to step 6 once step 1 is done.

## 1. Load the ticket and its context

- Read the project map (the repo's `CLAUDE.md` or `AGENTS.md` points to it) and the tracker doc, `docs/agents/issue-tracker.md`.
- Fetch the ticket: its body, acceptance criteria, comments, parent story or epic, and blockers. State its title to the user. When a blocker is still open, stop and say which.
- Read `GLOSSARY.md`, the ADRs touching this area, and the coding standards and definition of done where the project map puts them.
- **Screens and states.** If the ticket's epic has an interface design, read the ticket's `Screens and states:` line. Then read only those screens and states in the epic's interface design, and the product's visual direction when it has one, both where the project map puts them. If the line reads `none`, the ticket touches no screen.
  - **Without that line, stop.** The ticket is not ready. Tell the user to add the line, with the screens and states of the interface design that the ticket builds, or `none`.
  - The exception is a ticket opened before the date the tracker doc gives for that line. Take its screens from its story and the PRD, and name them in the pull request's body.
  - **The approved design is what you build.** Open the approved image of each named screen and state, which the interface design names. Take colours, type and spacing from the app's theme, never from an image by eye. When the visual direction still links to a file of exact values, the app's theme does not hold them yet: this ticket turns that file into the theme, deletes it, and points the visual direction to the theme. An interface design without images is read as it is.
- **A screen with no interface design.** If the ticket's epic has no interface design, or the ticket has no epic, a user-facing change, as FLOW.md defines it, follows the product's visual direction. Read it where the project map puts it, when the product has one.
- **A ticket on the private path.** When the ticket, or the issue it belongs to, has a `Private record: <link>` line, it fixes a weakness not yet disclosed (`/change-request`, The private path). Check the visibility of the ticket's repository, the one the project map names (for a GitHub issue, the one in its URL), with `gh repo view <owner>/<repo> --json visibility`. On a private repository, the ticket builds as any other. On a public repository, it is on **the private path**, which steps 4 to 6 follow, because a branch of a public repository is public: it is built only in a clone of a draft advisory's temporary private fork.
  - **This folder is that clone** when `git remote -v` lists one remote, and `gh repo view --json visibility` here says private while the ticket's repository says public. Go on, and read the acceptance criteria from the private record.
  - **Otherwise, stop.** Only a draft advisory can start the fork: when the private record is a private document with no draft advisory beside it, ask the user to open one on the repository (on GitHub: the Security tab, then Advisories, then New draft security advisory), linked from the document. Ask the user to start the fork from the advisory when it has none (on GitHub: Start a temporary private fork), clone it into a new folder, and run this skill again there.

Done when you can list every acceptance criterion and the files and seams it touches.

## 2. Claim and branch

Two tracker states come before the build (in Linear: Backlog and Todo):

- **Waiting** holds what no one can build yet: specs, stories, untriaged issues, issues still waiting for their next command, and tickets with an open blocker.
- **Ready** holds the tickets this skill could start now: made by `/to-tickets` or marked `ready-for-agent` by triage, every blocker closed, no one assigned.

Before creating the branch, update the tracker, unless the tracker doc says otherwise:

- **Promote.** Move each waiting ticket that is now ready to the ready state, for the whole project; specs, stories and other issues never move. A merge closes a blocker with no session there to promote what it unblocked, so every build start does it. Tell the user which tickets moved.
- **Claim.** Assign this ticket to the user and move it to the tracker's started state (in Linear: In Progress).

Use the state names the tracker doc gives. When the tracker has no such states, only assign the ticket.

The claim lasts until the pull request moves the ticket to review. When the build stops before that, tell the user the ticket is still claimed, and unassign it and move it back to the ready state unless they keep it.

Create one branch for the ticket, named as the tracker doc says; without a convention, use `<ticket-id>-<short-slug>`. When other tickets are being built in parallel, work in a worktree.

## 3. Build test-first

Read both files fully and follow them:

- `~/.claude/skills/incremental-implementation/SKILL.md`
- `~/.claude/skills/test-driven-development/SKILL.md`

Each acceptance criterion is a slice: red, green, refactor, using the project's own test commands. Commit each slice once its tests pass, without stopping for the user's approval: the pull request is where the user reads the work, and the test guards list every test the branch deletes or newly skips, each with its reason (step 5). Messages are written as the user would write them, with no attribution to any tool or assistant.

When the arguments include `pair <dials>`, also read `~/.claude/skills/pair/SKILL.md` fully and work every slice under those dials. Pairing changes how this step is worked with the user, not the steps around it: the ticket is still claimed, verified and opened as a pull request as below. When pairing, before each commit, show the user the change and the message, then commit once they approve. No dial lifts that approval, `autonomy=weapons-free` included.

**A small change in an existing codebase whose CI does not run its check command yet** still goes through this skill, without waiting for the missing CI. It takes this path when all three hold:

- the project is an existing codebase: its git history shows code from before it was set up with the workflow;
- the change is trivial or bounded: the ticket sits under no story or epic, so it has no parent, or its parent reads `Size: Bounded`. That covers an issue `/change-request` sized as bounded, built as it is or through the ticket written from it, and a request `/triage` marked `ready-for-agent`. The workflow sizes nothing as trivial yet, so a trivial change comes the same ways;
- the project's CI does not yet run its check command on every pull request. That command is the full test suite, type check, lint and build, and the test guards with their reasons checked; the dependency and secret scan and the accessibility check join it in later changes to the workflow. Read it from the project map's CI row and the pipeline files: the path applies when the row reads none, or the pipeline leaves out any of these that the project has, as its own commands show (the coding standards' *Enforced by tools*, its package scripts or Makefile). A project with no type checker or no build step needs none in CI.

On this path, run that command in this session: step 4 runs the suite, type check, lint and build, and step 5 the test guards. Also add a characterization test around any existing code the ticket changes that no test covers yet, one that pins what the code does today, and ask for a full-diff read at the merge (step 5). That read stands in for CI's guards and for the approval of each commit.

Done when every acceptance criterion has a test that failed before its slice and passes now.

## 4. Verify

Run the full test suite, type check, lint and build with the project's commands. For a user-facing change, as FLOW.md defines it, take screenshots of each named state, or of each state it changes when the ticket has no `Screens and states:` line, as `~/.claude/skills/ui-design/SKILL.md` section 4 says. Compare each one with the approved image of the same state, width and theme, side by side, and with what the interface design says of it. The data can differ, and the arrangement, the emphasis and the values cannot. Compare a screen with no interface design with the visual direction, when the product has one. Fix each difference, or name it in the pull request as a deviation for the user to approve. Check every item of the definition of done that applies before review. On the private path, no CI reaches the fork: these checks, run here, stand in for it. Done when everything is green and each criterion has its evidence.

## 5. Open the pull request

Except on the private path, below: read `~/.claude/skills/finishing-a-development-branch/SKILL.md` and follow it, recommending *push and create a pull request*. Write the body with `write-pr-description` (read `~/.claude/skills/write-pr-description/SKILL.md`). Every reason, decision and review pointer comes from the ticket, the commits, the code or this session's own work. Leave out what none of them states. Link the ticket, and move the ticket to the review state the tracker doc names.

Give the body a Tests section, which the user reads before merging, after the acceptance verdict and the evidence. In it:

- list the tests the branch adds or edits;
- run the test guards on the branch, `python3 ~/.claude/skills/ask-team/scripts/test-guards.py --base origin/<default branch>`, and copy each line they print as it is printed, with a one-line reason in place of the placeholder: why the test goes or is skipped. A test the branch deletes or skips goes there only, on its line, never as a bare entry of the list. When CI runs the guards, it fails until every line has its reason, and it reads none written in an HTML comment or a code block.

In the body's review guide, ask the user to read the full diff when the door is one-way, the blast radius is wide, or the change took step 3's path for a small change in an existing codebase whose CI does not run its check command yet.

Then, except on the private path, tell the user the next step: once CI is green, the review chain in a **fresh session**, starting with `/acceptance-review <PR> against <ticket>`. For a user-facing change, `/design-qa <PR>` follows it. The code review and the security review follow in that same session, unless a verdict before them sends the ticket back.

**On the private path**, push the branch to the fork and nowhere else: from this session when its code-host token reaches the fork, otherwise the user pushes it. Open no pull request, and comment nothing about the fix on the public issue: run the test guards as above and put each line they print, with its reason, on the private record; move the ticket to the review state the tracker doc names, without a comment. Then tell the user the next step: the review chain in a **fresh session** opened in the fork's clone, against this branch, starting with `/acceptance-review <branch> against <ticket>`, which reads the criteria from the private record; the code review and the security review follow in that same session. Its verdicts and findings stay in that session and on the private record, never on the public issue. On GitHub, a temporary private fork's pull requests are opened and merged only from the advisory: Compare & pull request, then Merge pull request(s). Tell the user that this merge is theirs, in the web interface, and that GitHub enforces no branch rule there and runs no CI, so the checks this session ran and the user's read of the full diff at that merge stand in for CI and the branch rule at that merge. The fix lands with the release, and publishing the advisory is the user's act too.

## 6. Rework

Except on the private path, below: the ticket's pull request is open and its reviews sent it back: a comment starting `VERDICT: does-not-satisfy` or `DESIGN QA: changes required`, or a review that requests changes. The latest verdict of each review is the one that holds; when none of them sends the ticket back, tell the user what the pull request waits for instead and stop.

- **Count the rounds.** Each verdict on the pull request that sent the ticket back is one. A ticket gets at most two: with a third, stop, tell the user it has used both, and that they re-spec its story with `/specification <story>` or split the ticket with `/to-tickets <story>`.
- **Take in the findings** of the reviews that sent it back, all of them, on the pull request's branch (in its worktree when it has one). Check each one before changing code; a finding you decline gets its reason.
- **Answer them in this one round**, as in step 3: a finding about behaviour gets its failing test first, and each slice is committed as it passes; when pairing, each commit waits for the user's approval.
- **Verify** as in step 4, run the test guards again and give any new line its reason in the pull request's Tests section, and push. Comment on the pull request what each finding got: the commit that answers it, or why it was declined. The ticket stays in review.

Then tell the user the next step: the whole chain again once CI is green, in a **fresh session**, starting with `/acceptance-review <PR> against <ticket>`.

**On the private path** there is no pull request until the user's merge from the advisory, and no CI: the verdicts that send the ticket back are those the review session put on the private record, against the branch. Count the rounds from them, with the same cap. Take in and answer the findings as above, on the branch in the fork's clone, verify as in step 4, run the test guards again and give any new line its reason on the private record, and push to the fork alone. Record what each finding got on the private record, never on the pull request or the public issue. Then tell the user the next step: the whole chain again in a **fresh session** in the fork's clone, starting with `/acceptance-review <branch> against <ticket>`.
