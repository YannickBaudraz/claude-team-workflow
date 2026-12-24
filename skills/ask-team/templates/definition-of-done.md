# Definition of done

The standing bar every ticket clears before it counts as done. A ticket's acceptance criteria say *what* it delivers; this list says *how well*, for every ticket.

- [ ] Every acceptance criterion of the ticket is met, each with its evidence: a test, an output, or a screenshot.
- [ ] The project's full test suite passes, and so do its type check, lint and build, run with the project's own commands.
- [ ] CI is green on the PR.
- [ ] Every test the PR deletes or newly skips has its one-line reason in the PR's Tests section.
- [ ] A reviewer in a fresh session reviewed the PR, and every required change is resolved or deferred to a new ticket with a reason.
- [ ] The acceptance review against the ticket returned `VERDICT: satisfies`. A `VERDICT: indeterminate` passes only once the gap it names is closed, or the user has recorded on the PR that they accept that risk.
- [ ] A user-facing change matches the interface design, or follows the visual direction when it has none, or the user approved each deviation on the PR. Design QA found no blocker or major.
- [ ] New or changed domain terms are in the glossary; any hard-to-reverse decision is an ADR.
- [ ] Documents affected by the change are updated where the project map puts them.
- [ ] The PR description links the ticket and is written with `write-pr-description`.
- [ ] The user merged it, in a terminal or in shell mode (!); the project's settings keep the agent from merging.
