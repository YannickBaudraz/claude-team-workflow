# Coding standards

The rules a reviewer checks a diff against. They hold judgement calls only: anything a linter, formatter, type checker or test can enforce belongs in that tool, and is listed under *Enforced by tools* so reviewers skip it.

## Enforced by tools

| Rule | Tool | Command |
|---|---|---|
| <formatting> | <formatter> | <command> |
| <lint rules> | <linter> | <command> |
| <types> | <type checker> | <command> |
| Every test a pull request deletes or newly skips has a one-line reason in its description | test guards, in CI on every PR | <command> |

## Judgement calls

<Each rule: one line stating it, one line on why, and an example when the rule is not obvious. Grown by retros: a mistake a reviewer missed becomes a rule here, or a check above when a tool can catch it.>

- Logs carry no secrets, and no personal data beyond need. Why: people and agents read logs to diagnose production, and whatever a log holds reaches whoever reads it.

## Reviews

- A review ends with a verdict: approve, or request changes.
- Each comment carries its weight: no prefix for a required change, `Critical:` for a merge blocker, `Nit:` or `Optional:` for the author's choice, `FYI` for information.
- Approve a change that improves the code's health, even when it isn't how the reviewer would have written it.
