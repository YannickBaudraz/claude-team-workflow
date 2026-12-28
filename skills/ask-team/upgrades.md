# Upgrade steps

The update steps of each change to what a project set up with the workflow holds, oldest first. `/project-setup upgrade` applies the entries a project still needs, and `scripts/upgrade.py` lists them: those whose change is not in the workflow commit the project's map records, by git history in the workflow's checkout. A map that records no commit needs them all. Paths of the workflow's own files, such as `templates/` and `hooks/`, are relative to `~/.claude/skills/ask-team/`. A path named as the workflow repo's is from that repo's root. Paths under `.claude/`, and those on a Changes line, are the project's.

Each entry is a `## ` heading, then these lines:

- **Landed in:** the full commit the change was merged in. A new entry leaves this line out: it lands with its change, so the commit that adds it to this file is the change's commit. The script finds that commit by the heading, so an entry's heading never changes.
- **Kind:** one of three. A `file edit` changes files the project holds. A `tracker ticket` is a ticket the run opens in the project's tracker. A `reading rule` says how the router reads work made before the change, with nothing to edit. Only file edits exist so far.
- **Changes:** the project's files the steps touch.
- Numbered steps. Each checks first and changes only what differs, so a project already up to date is left alone. A step that applies only to some projects says when. In other projects, the run skips it and says why.

Some pull requests change what a project holds, or how the router reads a project made before them. Each such pull request adds its entry at the end, in the same pull request. `python3 scripts/upgrade.py --check` checks the entries. On every pull request, CI runs `scripts/upgrade-entry.py`. It fails when the pull request changes a file setup copies and adds no entry, unless the description has a line `No upgrade entry: <reason>`. A change that no project needs gives that line. It also fails when an entry that is already in this file is gone.

## The merge guard

Landed in: 7f18a45b9688ba53789918a6300288610f533ded
Kind: file edit
Changes: `.claude/settings.json`, `.claude/hooks/merge-guard.py`, the definition of done

1. Merge `templates/claude-settings.json` into the project's `.claude/settings.json` as setup step 6 does. Add each deny rule it lacks. When it has no hook entry, add it.
2. When the project has no copy of `hooks/merge-guard.py` or a different one, copy it to `.claude/hooks/merge-guard.py`.
3. Unless the definition of done already says the project's settings keep the agent from merging, replace its merge line with the template's.
4. Unless the default branch already has setup step 6's branch rule, give the user its command.

## The acceptance verdict's words

Landed in: e3fad35a52330c674904a1d450bfc43c72d7a8d0
Kind: file edit
Changes: the definition of done

1. Unless the definition of done already names `VERDICT: satisfies`, replace its acceptance review line with the template's.

## The merge guard reads comments, quotes and heredocs

Landed in: 761a420af8d59176f94942f7449c8ebcc1eb8693
Kind: file edit
Changes: `.claude/hooks/merge-guard.py`

1. When `.claude/hooks/merge-guard.py` differs from `hooks/merge-guard.py`, copy the second over the first.

## The merge guard refuses publishing a security advisory

Landed in: 6578481cdfa4ba53962cbabd158ed44c3bd91f85
Kind: file edit
Changes: `.claude/hooks/merge-guard.py`

1. When `.claude/hooks/merge-guard.py` differs from `hooks/merge-guard.py`, copy the second over the first.

## Pull request bodies written with write-pr-description

Landed in: 774b01742ab2676922938423487fe580114b448d
Kind: file edit
Changes: the definition of done

1. Unless the definition of done already names `write-pr-description`, replace its PR description line with the template's.
2. Leave a PR template the repo holds in place: `write-pr-description` follows it.

## The writing line

Landed in: e311e9dea22509e09562e2ab6e69cda06e0002d7
Kind: file edit
Changes: `CLAUDE.md` or `AGENTS.md`

1. Find the file that holds the map's pointer, or else the one of the two that exists. Unless it already loads `technical-writing`, add the writing line from `templates/project-map.md` to it.

## The merge guard refuses API writes to hidden endpoints

Landed in: 4f5ca08bca5ddb556f1054588db15df1a6ada2ec
Kind: file edit
Changes: `.claude/hooks/merge-guard.py`

1. When `.claude/hooks/merge-guard.py` differs from `hooks/merge-guard.py`, copy the second over the first.

## Test guards in CI

Landed in: 4b6b73b1466ee5cececf3e3678f5af3e82284ded
Kind: file edit
Changes: the definition of done, the coding standards, CI, `scripts/test-guards.py`, `scripts/test_guards/`

1. Unless the project's definition of done has the box on deleted and skipped tests, add it from the template.
2. Without CI, skip this step and the next. With CI, copy `scripts/test-guards.py` and the `scripts/test_guards/` folder into the repo when the repo's copies are missing or differ. Unless the project's CI already runs them, add a job that runs the base branch's copy on every pull request and on description edits, as the workflow repo's `.github/workflows/test-guards.yml` does. REGISTRY.md's `/ci-cd-and-automation` row says what differs on GitLab.
3. Unless the coding standards' *Enforced by tools* table already has a test guards row, add the one from `templates/coding-standards.md`, with the command that runs them locally.

## Two skills denied in workflow projects

Landed in: c9eb1276d48f70a5d3763611e9b169053df9b0a3
Kind: file edit
Changes: `.claude/settings.json`

1. Add each `Skill(...)` deny rule of `templates/claude-settings.json` that the project's `permissions.deny` lacks.

## Project facts and the Client section

Landed in: 6c470765ee1df97d80c10c5e84bc1c0e2415b9a6
Kind: file edit
Changes: the project map, and for a client project the definition of done

1. When the map has no Project facts section, add it from `templates/project-map.md`. Fill each row with its value, its reason and today's date, and ask the user as setup step 2 does. When the user prefers to wait, leave the table to the next `/epic-retro`, and say so in the pull request.
2. Only for a client project: unless the map already has a Client section, add it, and unless the definition of done already holds the contract's acceptance terms, add them, as setup steps 2 and 5 do.

## The client's incident contact and response terms

Landed in: b1d13f805ec9bda2bb4d4612b96a08bcac00c170
Kind: file edit
Changes: the project map, the definition of done

1. Only for a client project: unless the map's Client section already has them, add the Incident contact and Support and response terms rows from `templates/project-map.md`, and ask the user for their values as setup step 2 does. In a public repo, keep the contact's name where the section links.
2. Only for a client project: unless the definition of done already holds the contract's support and response terms, add them beside the acceptance terms, as setup step 5 does, and show each added line to the user for approval.

## What an agent can see and do in production

Landed in: efc8d9f79321a4429b756ed5fafe5dfe7c45fe7c
Kind: file edit
Changes: the coding standards, the project map, `.claude/settings.json`, `.claude/agents/`, `.mcp.json`

1. Unless the project's coding standards already have it, add the logging line from `templates/coding-standards.md`.
2. Only for a project with a deploy target: unless the map already has a Production signals row, add it from `templates/project-map.md`, and ask the user how agents read production, as setup step 2 does.
3. Only for a project whose Production signals row names a connector: unless they are there, add the connector's deny rules to `.claude/settings.json` and its subagent to `.claude/agents/`, as setup step 6 does. When `.mcp.json` defines the connector, move it into the subagent, with the user's approval.

## A private vulnerability report triaged on its private record

Landed in: ed5876de29390bd4425d70e1c1c163eb17ef801a
Kind: file edit
Changes: the tracker doc

1. Unless the tracker doc already holds it, add the line on a report from the private vulnerability intake, the third line of setup step 7.

## Workflow denials in project settings, and your own skills' denials

Kind: file edit
Changes: `.claude/settings.json`, `.claude/settings.local.json`, `.gitignore`

1. Merge `templates/claude-settings.json` into the project's `.claude/settings.json` as setup step 6 does. Add each deny rule it lacks.
2. When `~/.claude/team-workflow-local.md` has `deny` rows, write them into `.claude/settings.local.json` as setup step 6 does, and make sure git ignores that file.
3. Once this pull request is merged, tell the user to run the workflow repo's `install.sh` again on each machine. It removes from the user settings six deny rules that the project settings now hold. If the user runs it before every active project merged this upgrade, Claude can load those six skills in the projects not upgraded yet.

## Design QA in the definition of done

Kind: file edit
Changes: the definition of done

1. Unless the definition of done already has a line on matching the interface design, add the design line from `templates/definition-of-done.md`, before the glossary line.

## Screens and states on tickets

Kind: file edit
Changes: the tracker doc

1. Only for a project whose map gives interface designs a home: unless the tracker doc already gives a date for the Screens and states line, add this line, with today's date: `Tickets opened before <yyyy-mm-dd> have no Screens and states line: /build-ticket and /design-qa take their screens from the story and the PRD.`

## The postmortem template and its home

Kind: file edit
Changes: the project map, the postmortem template

1. Unless the map already has a Postmortems row, add it from `templates/project-map.md`, and ask the user to confirm the place, as setup step 3 does.
2. Unless the place that row names already holds one, copy `templates/postmortem.md` there as `TEMPLATE.md`, and read its triggers with the user as setup step 5 does.

## The test guards on pull_request

Kind: file edit
Changes: the CI file that runs the test guards

1. Only for a project on GitHub whose CI file runs `test-guards.py` on `pull_request_target`: change that event to `pull_request`, with the same types, and make the job's checkout take the base branch, with `ref: ${{ github.event.pull_request.base.ref }}`, as the workflow repo's `.github/workflows/test-guards.yml` does. GitHub blocks the old event on public repositories by default, so the check never starts there. If the file runs other jobs on `pull_request_target`, move only the test guards' job, into a file of its own.

## Design tiers

Kind: file edit
Changes: the definition of done

1. When the definition of done has a line on matching the interface design that does not name the visual direction, replace it with the template's.
2. Edit no PRD. The router sends an epic whose Interface line names screens and no design tier to `/ui-design`, which settles the tier with the user, unless the epic's interface design is already approved.

## The architecture description's place

Kind: file edit
Changes: the project map, `CLAUDE.md` or `AGENTS.md`

1. Unless the map already has an Architecture description row, add it from `templates/project-map.md`. When the repo already keeps a file as its architecture description, under any name, the row points to that file. Ask the user to confirm the place, as setup step 3 does. Write no `ARCHITECTURE.md`.
2. Unless the repo's `CLAUDE.md` or `AGENTS.md` already points to the project map, add the pointer from the template as setup step 4 does.
3. Unless that file already names the architecture description's file, add the pointer's line on it under the pointer to the map.
