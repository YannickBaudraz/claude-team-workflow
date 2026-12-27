# Claude team workflow

My personal workflow for new and existing projects with Claude Code, run the way an engineering team works: discovery, setup, roadmap, epics, refinement, tickets, test-first build, review, approval and a retro per epic.

`/ask-team` is the entry point. A new project starts with `/grill-with-docs`; a feature, improvement or bug fix in an existing one starts with `/change-request`. It reads where the project stands and prints the next command to run, in which session, and what has to be approved before moving on. It routes across my own skills, Matt Pocock's plugin and a set of community skills, each picked for the step it does best.

The whole workflow on one page: https://yannickbaudraz.github.io/claude-team-workflow/

## Contents

| Path | What it is |
|---|---|
| `skills/ask-team/` | The router: `SKILL.md`, `REGISTRY.md` (every skill the workflow names and how it is reached, and each added step's trigger and measure), `scripts/check-registry.py`, `scripts/flow.py` (the one parser of `FLOW.md`'s tables and `REGISTRY.md`, shared by the checks and the page), `scripts/touches.py` (the developer's touches per ticket, a measure of `docs/measures.md`), `scripts/test-guards.py` with its parts in `scripts/test_guards/` (the test guards: every test a pull request deletes or newly skips, each needing a one-line reason on the PR), `scripts/upgrade.py` (the workflow changes a project set up earlier still needs, from `upgrades.md`, read in place like `FLOW.md`), `scripts/upgrade-entry.py` (fails a pull request that changes what setup copies and adds no upgrade entry, unless its description has a line `No upgrade entry: <reason>`), `hooks/merge-guard.py` (keeps the merge, pushes to the default branch, branch rules and publishing a security advisory from the agent in a project set up with the workflow), `templates/` |
| `skills/project-setup/` | Records a project's facts, decides its tools and where each kind of document lives, writes the project map, places the conventions; with `upgrade`, brings a project set up earlier up to date |
| `skills/change-request/` | The way in for a feature, improvement or bug fix in an existing project: diagnose or grill it, size it, write it as one issue |
| `skills/build-ticket/` | One ticket: branch, test-first build, pull request |
| `skills/design-qa/` | Design QA at review: a fresh-eyes check of the screens a pull request changes, against the interface design |
| `skills/epic-retro/` | Retrospective of a finished epic from the evidence it left |
| `skills/pr-screenshots/` | Before and after screenshots of a visible change, attached to the pull request body with gh |
| `skills/suggest-title/` | A name for the current session you will recognise in /resume, with the /rename line to paste |
| `install/community-skills.txt` | The community skills the workflow installs, each pinned to a commit |
| `install/claude-code-version.txt` | The Claude Code version the workflow was last checked on |
| `install/settings-fragment.json` | The settings it needs: command-only skills, blocked duplicates, Matt Pocock's marketplace with his plugin pinned to a commit, the merge guard's hook |
| `install.sh` | Installs all of the above on a machine |
| `docs/measures.md` | What the workflow measures about its own flow and quality, and how |
| `docs/build-workflow.py` | Builds the workflow page from the router's `SKILL.md` and `REGISTRY.md` |
| `tests/end-to-end/` | One fixture ticket that touches a screen, built in one session and reviewed in a fresh one, read against the harness's own check of the page: what today's build and review chain does, so a change to it shows |
| `docs/fonts/` | The page's fonts, served with it so no visitor's browser calls a third party |
| `.github/workflows/pages.yml` | Checks the contracts, runs the merge guard's table of refused and allowed commands, the touches tests, the parser's tests, the end-to-end harness's tests, the test guards' cases and the routing scenarios' offline tests, runs the design comparison's tests and the page's script in headless Chrome, builds the page and publishes it to GitHub Pages on every push to `main` |
| `.github/workflows/test-guards.yml` | Runs the test guards, as the base branch has them, on every pull request, and again when its description is edited |
| `.github/workflows/upgrade-entry.yml` | Runs `upgrade-entry.py`, as the base branch has it, on every pull request, and again when its description is edited |

The community skills are installed from their authors' repositories, not copied here: their licences stay with them, and upgrades come from them, at the commit this repo pins.

## Install

Needs Claude Code (`claude`), Node.js for `npx`, `jq` and `python3`.

```bash
git clone https://github.com/YannickBaudraz/claude-team-workflow.git
cd claude-team-workflow
./install.sh
```

Clone it wherever you keep code. The script links this repo's skills into `~/.claude/skills`, so edits here are live. The links point at the clone: if you move it, run the script again. Before it changes `~/.claude/settings.json`, it shows the diff and asks. Start a new Claude Code session afterwards.

On a first install, or after the plugin's pin changes, Claude Code registers the pinned plugin only when a session starts. The first run says so, and a second run after that session installs Matt Pocock's plugin. Until then, the registry check reports the plugin off its pin.

## Maintenance

- After installing, removing or updating a skill the workflow uses, update `skills/ask-team/REGISTRY.md`, its Does line included (and `install/` when the list changes), then run `python3 ~/.claude/skills/ask-team/scripts/check-registry.py`.
- The workflow page follows `SKILL.md` and the registry on its own: every push to `main` rebuilds and publishes it. To preview it, run `python3 docs/build-workflow.py`, then `python3 -m http.server -d docs` and open http://localhost:8000/workflow.html (opened straight from disk, browsers block its fonts).
- Versions are pinned: each community skill to a commit in `install/community-skills.txt`, Matt Pocock's plugin to a commit in `install/settings-fragment.json` (auto-update off), and `/ask-team`'s model by its full id. An upgrade is one PR per pin, batched once a month: change the pin, rerun `install.sh` (for the plugin: start a session, then rerun it once more), and run the routing scenarios. A change to the model, or to a skill of the build and review chain, also runs the end-to-end ticket before it reaches `main`: `python3 tests/end-to-end/run.py`, rerun once if it fails, because one model run can fail by chance. Claude Code still updates itself; `install/claude-code-version.txt` records the version the workflow was last checked on, and the registry check notes a difference. Routing reports record the commit, the Claude Code version and the model.

## Credits

Built on skills from `mattpocock/skills`, `addyosmani/agent-skills`, `obra/superpowers`, `citypaul/.dotfiles`, `deanpeters/Product-Manager-Skills`, `product-on-purpose/pm-skills`, `riekelt/technical-writer`, `davidlee/doctrine` and `softaworks/agent-toolkit`. The router's shape follows Matt Pocock's `ask-matt`; the epic retro follows the structure of the BMAD Method's retrospective.

## Licence

MIT, see `LICENSE`. The fonts in `docs/fonts/` (Bricolage Grotesque, Instrument Sans and JetBrains Mono) are under the SIL Open Font License 1.1; each one's licence sits beside it.
