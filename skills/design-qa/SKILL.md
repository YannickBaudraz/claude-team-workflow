---
name: design-qa
description: Review the screens a pull request changes with fresh eyes, and post the findings on the pull request. It judges them against the interface design, the visual direction and the craft floor. A blocker or major sends the ticket back to its build.
argument-hint: "<PR>"
disable-model-invocation: true
---

# Design QA

The second check of the review chain at step 12, after the acceptance review and before the code review. It runs for a user-facing change only: the project's Interface fact is graphical, and the pull request changes what a user sees, such as layout, styles, copy or a rendered page. For any other pull request, say so in one line and stop.

It judges the built screens the way `/ui-design` judged its variants, with the same brief, `~/.claude/skills/ui-design/REVIEWER.md`. The reviewer is a subagent that sees the screens, never how they were built.

## 1. Gather what the screens are judged against

- Read the project map (the repo's `CLAUDE.md` or `AGENTS.md` points to it), the pull request, and the ticket it links. If the acceptance review sent the ticket back, stop: the chain waits for the rework.
- Read the ticket's `Screens and states:` line. These are the states to judge.
- A ticket opened before the date the tracker doc gives for that line can lack it. In that case, take the states from its story and the PRD, and list them to the user.
- If the ticket's epic has no interface design, or the ticket has no epic, the ticket has no such line. In that case, take the states from the diff and from the before-and-after pairs in the pull request's body, and list them to the user.
- Find the rules the screens are judged against, and note where each one comes from:
  - The epic's interface design, where the project map puts interface designs. It gives each named screen's job, the taste rules with their tests, the approved direction, and the approved image of each screen and state.
  - If the epic has no interface design for those screens, the product's visual direction gives the taste rules with their tests. Without a visual direction, there are no taste rules. Each screen's job then comes from the ticket.
  - The craft floor, `~/.claude/skills/ui-design/CRAFT.md`, applies always.

**Done when** each state to judge has a job, and each rule has its source.

## 2. Shoot the states

Make a new folder with `git worktree add --detach`, and run `gh pr checkout <PR> --detach` in it. No other branch moves. Read `~/.claude/skills/ui-design/SKILL.md`, section 4, and take the screenshots as it says. Shoot every state from step 1, in every theme the product ships, at every width the project targets.

**Done when** every planned shot exists and shows its state.

## 3. Review with fresh eyes

Start one `general-purpose` subagent. Give it these items and nothing else:

- the path of `REVIEWER.md`
- the shots' paths, with the capture settings as facts
- the rules with their tests and sources
- each state's job

The diff, the ticket's discussion and this conversation bias a reviewer towards the work, so it gets none of them.

If the epic has an interface design, also compare each shot with it yourself: with the approved image of the same state, width and theme, side by side, when it has images, and with its text. The data can differ, and the arrangement, the emphasis and the values cannot. The subagent does not get the approved images: it would pass whatever matches them. A difference is a finding unless the pull request names it as a deviation that the user approved. If it changes what the screen's job needs first, the finding is a major. Otherwise, it is a minor.

**Done when** the subagent's findings and your own comparison are in one list, ranked as `REVIEWER.md` ranks them.

## 4. Post the findings

Post one comment on the pull request. Its first line is one of these two:

- With at least one blocker or major: `DESIGN QA: changes required`.
- With none: `DESIGN QA: pass`.

Then give the findings in the output form of `REVIEWER.md`. Each finding names the source of the rule it breaks. End with the Keep, Not assessable and Left out lines. Remove the worktree from step 2.

Then tell the user the next step:

- After `DESIGN QA: pass`, the code review runs in this session: `/code-review-and-quality <PR>`.
- After `DESIGN QA: changes required`, the rework comes first: `/build-ticket <ticket>` in the ticket's build session. The code review waits for the chain to run again.

**Done when** the comment is on the pull request and the user has the next command.
