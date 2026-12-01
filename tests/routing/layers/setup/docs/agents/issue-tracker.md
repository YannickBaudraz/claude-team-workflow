# Issue tracker: local markdown

Issues live in `issues/`, one file each, named `<id>-<slug>.md`. The id is the number; `#3` is `issues/3-*.md`.

Each file starts with header lines, then the body:

- `Type:` epic, story, ticket, or issue
- `Status:` open, started, in review, or closed
- `Parent:` the parent's id, when it has one
- `Labels:` comma-separated: `bug`, `enhancement`, `ready-for-agent`, `ready-for-human`

Issues opened before 2026-10-01 have not been triaged. A document is approved when it ends with `Approved by <name> on <date>`, written when the user approves it. A report from the private vulnerability intake is triaged on its private record, its draft advisory, never on the tracker, until the fix is released: no comment, label, brief or `.out-of-scope/` entry about it goes here. It is verified against a local or scratch copy, never the production host, in a session whose sandbox is on and cannot be bypassed; when the sandbox or its Unix-socket filter is missing, nothing from the report runs. `/change-request <the report> (private path)` then sizes it.
