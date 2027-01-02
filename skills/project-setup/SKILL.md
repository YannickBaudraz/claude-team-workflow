---
name: project-setup
description: "Set up a project for the team workflow, new or existing: record its facts, decide its tools and where each kind of document lives, write the project map, and place the conventions. With upgrade, bring a project set up earlier up to date."
argument-hint: "[upgrade]"
disable-model-invocation: true
---

# Project setup

Runs before any planning: after discovery (`/grill-with-docs`) for a new project, or when an **existing codebase** joins the workflow, where the repo itself is the context. Its output is the **project map**: the facts about the project that decide which steps run, which tools it uses and where each kind of document lives, read by agents and people alike. Templates live in `~/.claude/skills/ask-team/templates/`.

With the argument **upgrade**, skip to [Upgrade](#upgrade).

Placement is decided from this project's context, never from a default list. Some answers are obvious; many depend on the situation (a database shared by several apps, a domain owned by non-developers, a project small enough to keep everything in the repo). What the repo already has outranks the templates: they fill gaps, they replace nothing.

## 1. Explore the repo

Read what exists before asking anything:

- the git history and the source tree: is this a new project or an existing codebase?
- `CLAUDE.md`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, and any definition of done or coding standards under another name;
- the PR or merge request template at the code host's path;
- lint, format, type-check, test and build commands: `package.json` scripts, a `Makefile`, the CI workflow files;
- where documents already live: `docs/`, `docs/adr/`, `GLOSSARY.md`, a wiki the README links;
- the tracker: open issues, and the labels in use.

Decide from these whether the project is new or an existing codebase, and ask the user only when the signs conflict (history but no source, discovery in the conversation for a repo with years of commits).

Done when every item above is found or known to be absent.

## 2. Understand the context

For a new project, read what discovery produced: the conversation, the repo's `GLOSSARY.md` and ADRs if any. For an existing codebase, the exploration is the context. Then settle, in rounds of numbered questions each with your recommended answer, whatever is still open:

- How big is the project, and who works on it besides the user?
- Which issue tracker, documentation tool, code host and CI does it use, if any?
- Once the Deploy target fact below names a target, how do agents read production's errors, logs and metrics, for the map's Production signals row: from redacted excerpts the user exports, or through a read-only connector the user has chosen? Setup offers no connector. A chosen connector is read-only on the provider's side, through a read-only scope or viewer role and the server's own read-only mode where it has one, and the row records which. The data it reaches holds no secrets, and no personal data beyond what `/change-request` lets reach a session.
- Is the domain shared with other systems or repos, and does a domain doc already exist? Who owns it?
- Who reads which documents: developers only, or also people who never open the repo?
- The **project facts**, for the map's Project facts table, each with its reason. For an existing codebase, propose each from what the code shows (a UI framework, a deploy workflow, calls to a model's API, a login), and ask only what it cannot show:
  - Interface: graphical, command line or API only, or none.
  - Deploy target: its name, or none.
  - Users: none yet, the developer only, or others. Name who the product is for and whether those people can be reached for research, even while it has no users yet.
  - Model-driven features: yes, or none.
  - Kind: personal, client or sold. Personal is the fallback: a project whose kind is not set runs as a personal one, and every step the kind turns on names it.
  - Exposure: local only, known people (such as a client's staff), or public internet.
  - Data: no personal data, ordinary personal data, or sensitive data, money or credentials.
- For a client project, the client's part of the map: the client's approver; where the client reads, published copies of the repo's documents or a shared documentation tool, with internal notes kept apart; the client's brand guidelines and accessibility obligations; the contract's acceptance terms (the window, the criteria, who signs); the client's security and privacy obligations; who owns each account and secret, using the client's own accounts where possible, for monitoring and backups too; the client's incident contact and the contract's notification window, so the contact is known before an incident; the contract's support and response terms (the support hours, the response time, who answers), checking that one person can keep that response and, if one person cannot, telling the user before the terms are recorded; and, at handover, which documents the client keeps and where, among them the architecture description, the runbooks, the postmortems, the last restore drill's record and the access inventory once each exists, who operates the product afterwards, and the removal of every access to the client's accounts and data.

Done when every tool is named (or explicitly "none"), every project fact has a value, for a client project every row of the Client section has an answer (or an explicit "none"), and the user has confirmed the answers.

## 3. Decide where each kind of document lives

Fill the table in `templates/project-map.md` for every kind of document this project will produce, with a reason per row. Recommend the place, and let the user decide.

- Where the repo already keeps a kind of document, propose that place. The template's suggestion only fills a kind the repo has nowhere for.
- For a kind the repo has nowhere for, propose the project's own tool for it first: its documentation tool, project management tool or tracker. The repo is the place when the project has no such tool, or for what agents read with the code, such as the glossary, the coding standards, the architecture description, and the postmortems, whose approval is the merge of their pull request.
- The Architecture description row points to the file the repo already keeps for it, under any name; otherwise to `ARCHITECTURE.md`. Setup writes no such file: the row says where it goes once there is a running system to describe.
- The Interface designs and Visual direction rows are for a product whose Interface fact is graphical; for any other, they read "none: no user interface".
- The map itself goes in the **highest source of truth**: the documentation tool when the project has one above its repos, otherwise the repo.
- Every repo keeps its own `GLOSSARY.md`, limited to the domain knowledge its code uses. When a domain doc exists, it wins on meaning, and agents only read it. A new glossary starts empty: `domain-modeling` fills it as terms come up.
- For an existing codebase with no problem statement or roadmap, the Roadmap row reads "none; planned at step 4 when wanted". The router reads that row, so planning stays a choice rather than the next step.

Done when every row has a place and a reason, and the user has approved the table.

## 4. Write the map and the pointer

Write the map where step 3 put it, with its Project facts table dated today and, for a client project, its Client section; delete that section for any other kind. Its Workflow commit section holds the commit `git -C ~/.claude/skills/ask-team rev-parse HEAD` prints. Wherever the map lives, add the pointer from the template to the repo's `CLAUDE.md` or `AGENTS.md`, whichever exists; ask which to create when neither does. The pointer names the file of the Architecture description row. Add the template's writing line to the same file in every project, so each session loads `technical-writing` before it writes a document. The pointer and the writing line are the only lines this step adds to that file.

Move anything discovery already wrote (glossary terms, ADRs) when the map puts it elsewhere.

## 5. Place the conventions

For each convention, the repo's own file wins when it has one: the map points at it, and you add only what the workflow needs from the template, showing each added line to the user for approval. When the repo has none, copy the template where the map says, adapted to the project's stack and tools:

- the definition of done, from `definition-of-done.md`;
- the coding standards, from `coding-standards.md`. The *Enforced by tools* table comes from the commands step 1 found. Keep its test guards row only when the project's CI already runs `test-guards.py` on every pull request, with the command that runs them locally; otherwise drop it, since a row there claims a tool enforces it: `/ci-cd-and-automation` adds it once CI runs them. The judgement calls come from the repo's own guide when it has one; otherwise the section holds only the template's logging line, for retros to grow. A repo's own coding standards gain that logging line when they lack one.

- the postmortem template, from `postmortem.md`, as `TEMPLATE.md` where the map's Postmortems row puts postmortems. Read its triggers with the user against the project's facts. Keep every trigger, and add under *Added for this project* those the project's kind, its data or a client's contract asks for, or write none.

Setup adds no PR template: `write-pr-description` writes each PR body. A template the repo already has stays, and that skill follows it.

For a client project, add the contract's acceptance terms and its support and response terms to the definition of done as items, whether it is the repo's own file or the template's copy: the acceptance window, the criteria, and who signs; the support hours, the response time, and who answers. In a public repo, who signs and who answers are named by role only, and anything the contract keeps confidential stays where the map's Client section links. Show each added line to the user for approval.

Done when each convention exists where the map says, for a client project the definition of done holds the acceptance terms and the support and response terms, every added line was approved, and the user has seen the list.

## 6. Guard the merge

In this project the merge is the user's act. The settings keep the agent from merging a PR, pushing to the default branch or changing a branch rule: a filter against mistakes, not a lock, since the agent works under the user's own login. The same settings deny the skills the workflow's registry (`~/.claude/skills/ask-team/REGISTRY.md`) lists as denied in project settings: each brings a second set of rules for work a workflow step already does, so Claude follows the step's own. The user can still type them, and outside workflow projects they load as before.

No agent session holds a credential or a connector that can change production or read its databases, storage or backups; a connector to cloud, database, deploy or observability tools that can write counts as one. Every act on production, mitigation included, is done by the user or by the pipeline, and a production check that needs a credential runs in the pipeline under a short-lived identity of its own. A credential that reaches a session is treated as exposed and rotated. These rules hold in every session and add no step or gate: an incident makes its work expedite, and lifts no limit on what a session may hold or reach.

- Merge `templates/claude-settings.json` into the repo's `.claude/settings.json`, creating it when absent: keep its other keys, add each deny rule it lacks, and add the hook entry once. Copy `~/.claude/skills/ask-team/hooks/merge-guard.py` to `.claude/hooks/merge-guard.py`. Show the user the diff before writing. A global gitignore may ignore `.claude`: run `git check-ignore -v` on both files, add them with `git add -f` when ignored, and tell the user. Both are committed, so every local session and every single-repository cloud session on this repo carries them; a cloud thread of a Claude project or a cloud session on several repositories does not (FLOW.md, Sessions).
- When `~/.claude/team-workflow-local.md` has `deny` rows, the user's own decisions about skills from their other plugins, add `Skill(<name>)` for each to the deny rules of the repo's `.claude/settings.local.json`, creating it when absent. That file stays on this machine: make sure git ignores it, and add it to `.gitignore` when it does not. Show the user these lines with the diff.
- When the map's Production signals row names a connector, add to the same settings a deny rule for each of its write tools by name, and a glob for each write verb those tools share, so a write tool the server adds later under one of those verbs is denied too. The connector runs only in a project subagent in `.claude/agents/` that defines the connector inline under `mcpServers`, never in `.mcp.json`, so the main session never lists its tools, and whose `tools` list holds only the connector's read tools and file reading. Claude Code loads that inline server only once the user has trusted the folder. The committed subagent holds no credential: the connector's read-only credential stays out of the repo. When the repo's `.mcp.json` already defines that connector, move it into the subagent, with the user's approval in the same diff. Show the user these lines with the diff, and commit the subagent with the settings.
- Write the commands the user runs themselves, in a terminal or in shell mode (`!`); the guard refuses them to the agent:
  1. for a new repository whose default branch is not on the remote yet, its first push: `git push -u origin <default branch>`, with setup's files committed on that branch. It comes before any other push, or the code host may take the first branch pushed as the default. The agent may create the remote, without `--push`;
  2. where the code host offers one, the branch rule on the default branch: changes only through a pull request, with no approval required, no force push, no deletion, and no one allowed to bypass it. On GitHub:

     ```bash
     gh api -X POST repos/<owner>/<repo>/rulesets --input - <<'EOF'
     {"name": "Default branch", "target": "branch", "enforcement": "active", "bypass_actors": [],
      "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
      "rules": [{"type": "deletion"}, {"type": "non_fast_forward"},
                {"type": "pull_request", "parameters": {"required_approving_review_count": 0,
                 "dismiss_stale_reviews_on_push": false, "require_code_owner_review": false,
                 "require_last_push_approval": false, "required_review_thread_resolution": false}}]}
     EOF
     ```

     On another host, name its equivalent setting. The rule requires no CI status yet. When the project's CI check later becomes required on it, that check runs on every PR, with no path filter, and holds the project's other checks inside it, so a PR it never reports on is never blocked.

In an existing codebase, whose default branch is already on the remote, setup's files reach it like any change: committed on a setup branch and opened as one PR, which the user merges. The branch rule can be set before or after that merge.

Once the default branch is on the remote, run `git remote set-head origin --auto`, so the guard knows it. When it is named neither main nor master, add to the deny rules the four `git push` rules of main with its name.

Done when `git ls-files` lists both files (and the connector's subagent when the map names one), the user approved them, and the user has the commands.

## 7. Hand over

Tell the user to type `/setup-matt-pocock-skills` next, with the tracker and the labels from the map; when the tracker already has open issues, add one line to the tracker doc it writes: issues opened before today's date have not been triaged. Add two more lines to it: a document is approved when it ends with `Approved by <name> on <date>`, written when the user approves it; and, because a typed `/triage` gets no Arguments, the rule for a private vulnerability report: "A report from the private vulnerability intake is triaged on its private record, its draft advisory, never on the tracker, until the fix is released: no comment, label, brief or `.out-of-scope/` entry about it goes here. It is verified against a local or scratch copy, never the production host, in a session whose sandbox is on and cannot be bypassed; when the sandbox or its Unix-socket filter is missing, nothing from the report runs. `/change-request <the report> (private path)` then sizes it." Name `/ci-cd-and-automation` only when the repo has no CI and has code to build.

When `/change-request` sent the user here, the change continues in this session. Otherwise point them to `/ask-team` for the next step.

## Upgrade

`/project-setup upgrade` brings a project set up earlier up to date with the workflow. It applies the entries of `~/.claude/skills/ask-team/upgrades.md` whose change came after the project's workflow commit, and opens them as one pull request. It is safe to run twice.

1. **Find what is pending.** If the pull request of an earlier upgrade, from its `workflow-upgrade` branch, is still open, name it and stop. Otherwise switch to the default branch and bring it up to date from the remote, so the run reads the map and files as merged. Read the commit in the project map's Workflow commit section, and run `python3 ~/.claude/skills/ask-team/scripts/upgrade.py <that commit>`, with no commit when the map records none. If it lists nothing pending, say the project is up to date and stop. If it cannot decide, tell the user what it printed and stop.
2. **Apply each pending entry**, oldest first, as its steps say. Each step checks first and changes only what differs. Before you change a line the repo wrote in its own words, show the change to the user. If a step applies only to some projects, skip it in the others and keep the reason for the pull request. If a step needs the user's answers, ask them as step 2 does. For a step that changes `.claude/`, run step 6's ignore check.
3. **Record the commit.** Write the commit `git -C ~/.claude/skills/ask-team rev-parse HEAD` prints in the map's Workflow commit section, and add the section from the template when the map has none. If the map lives in a documentation tool, the pull request cannot carry this change: give the user the line to write there once the pull request is merged.
4. **Open one pull request.** Commit the changes on a new `workflow-upgrade` branch from the default branch, replacing one left by an earlier upgrade, and open one pull request with its body written by `write-pr-description`: what each applied entry changed, and each skipped step with its reason. The user merges it.

Done when the pull request is open, or the run said why nothing changes.

Each later change to what a project holds adds its entry to `~/.claude/skills/ask-team/upgrades.md`, and this run applies it unchanged.
