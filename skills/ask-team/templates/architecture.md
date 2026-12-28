# Architecture description template

One short file per project that says how its system stands today: `ARCHITECTURE.md` at the root of the repo, unless the project map's Architecture description row names another file. It is written from this template, under the rules below. The skeleton starts at the second title, and the rules are not copied into the file.

## What it holds

- **The system as built.** Nothing in it is planned. A session finds in it what the code does not show, or what it would not think to look for. The ADRs and each epic's design doc keep the decisions, and the file links them.
- **Two kinds of section.** A *descriptive* section says what is there: when it disagrees with the code, the section is wrong. The *normative* one, Invariants, says what must stay true: when it disagrees with the code, the code is wrong.
- **Links, never copies**, of the ADRs, the PRD's data inventory, the test strategy's quality requirements, the runbooks and the access inventory. Link each one once it exists. A document that a section you fill asks for, and that the project does not have yet, is one line under Unknowns. A decision with no ADR links the document that holds it.
- **Nothing that changes every few weeks**, mostly outside the repo: how configuration and secrets reach each unit, how each unit deploys and rolls back, who or what reads each secret, who can reach production, and each outside dependency's status page and account. These live in the runbooks and the access inventory.
- **No open weakness.** An open threat, an unfixed finding, or a control that is missing or broken on an exposed surface stays in the project's private place: the repo when it is private, otherwise a private document or a draft security advisory. The file links that place under a neutral label, such as `Security notes`, and never copies from it. Where the answer to a section would show a weakness, the link takes the place of the answer. In a public repo, the file holds no secret value, token, internal network range or unprotected administrative URL.
- **No change log.** Its history is git.

## How long it is

- One page: about 500 words, the diagrams not counted.
- Up to two pages for the High security class, for more than three deployable units, or for the Standard class with a deploy target.
- Three lines for a Baseline system of one unit that uses no outside service and keeps no data once it stops: what it does and for whom, where it runs, and what must stay true. This form has no sections, no struck lines and no diagram.

Above its length, trim it or say why at the top. In every form but the three lines, replace an empty section and its heading by one line with the reason, as in `4. Deployment: none, no deploy target`. The other sections keep their numbers.

## The security class

It sets the depth of the Security view. It follows from the project map's Exposure and Data facts and from what the system has today, and it is the highest that applies:

- **Baseline:** local only, and no personal data.
- **Standard:** exposed to known people or to the public internet, or ordinary personal data.
- **High:** the Data fact is sensitive data, money or credentials; or the system has working authentication, payments, a public API or user data that others could reach.

## How it changes

The pull request that builds a structural change edits the descriptive sections it makes wrong. Structural means a deployable unit, an outside system or the direction of its flows, a data store, a trust boundary or a main flow. A new or changed invariant is approved with the design that asks for it, because it binds other work.

## How its views are drawn

This rule covers the context view, and the views of the deployable units and of where they run. They show structure, so they do not go through a skill made for drawing behavior, such as `diagramming-processes`.

- The source is text in the repo, in the diagram format the project already uses. Otherwise it is Mermaid, where the code host renders it.
- One diagram per file, in `docs/architecture/`, linked from its section. A Mermaid view is a Markdown file with one `mermaid` block. The project's check command renders or checks it, when the command covers diagrams.
- It changes in the same pull request as what it shows.
- Its title names the kind of view and what it covers, as in `Context view of <system>`. A key says what each shape and line means: a small group in the diagram, or a sentence under it.
- Each element shows its name, its type (person, system, container or data store) and a few words on what it does.
- Each line has a label and one direction, from the side that starts the exchange. The label says what goes each way. Between containers, the label names the protocol.
- Trust boundaries look different from every other line or box, on every view.
- **In Mermaid:** a `flowchart`, with a `subgraph` for each boundary and the type written on each element. Never Mermaid's own C4 syntax, which is experimental. Each view has an `accTitle` and an `accDescr`.
- **In PlantUML:** C4-PlantUML, from the standard library. A render placed in a Markdown page carries the view's title and description as its alt text.

# Architecture: <system>

## 1. Purpose

*Descriptive.* <One paragraph: what the system does today and for whom, with a link to the solution brief. Then its main choices, each with a link to its ADR.>

## 2. Context

*Descriptive.* Context view: [<title>](docs/architecture/<file>).

| Who or what | Kind | Flow, its direction and its protocol | Side of the trust boundary |
|---|---|---|---|
| <a kind of user> | person | <what they send and get, over what> | <outside> |
| <an outside system> | outside system | <what goes which way, over what> | <outside> |
| <a data store> | data store | <who reads and writes it, over what> | <inside> |

Trust boundaries: <each one, with what is checked when something crosses it / none, and the table then has no last column>.

## 3. Deployable units

*Descriptive.*

| Unit | Runs on | Owns | Main modules |
|---|---|---|---|
| <unit> | <where> | <what it is responsible for> | <names only, at the top level; no links and no file layout> |

## 4. Deployment

*Descriptive.* Only with a deploy target. <Where each unit runs in each environment. Link the runbooks.>

## 5. Data stores

*Descriptive.*

| Store | Holds | Can be rebuilt | Backup and restore |
|---|---|---|---|
| <store> | <what; link the data inventory> | <yes, from what / no> | <how, and when a restore was last tried / none> |

## 6. Outside dependencies

*Descriptive.*

| Dependency | When it fails or is slow | What users see |
|---|---|---|
| <service> | <what stops working, and what still works> | <the screen's state, linked to its design / the error message and exit code / the error response> |

Status pages and accounts: <links to the runbooks and the access inventory>.

## 7. Main flows

*Descriptive.* <One to three flows that cross deployable units. The main task's flow comes first. Three or four steps are a numbered list.>

## 8. Invariants and boundaries

***Normative.***

| What must stay true | Enforced by | Decided in |
|---|---|---|
| <rule> | <a row of the coding standards' *Enforced by tools* table / reviewer reads> | <ADR> |

## 9. Security view

*Descriptive.* Security class: <Baseline / Standard / High>, from <the facts that set it>.

**Every class**

- Actors: <who can act on the system>.
- Data stores: <those of section 5 that an attacker would want>.
- Secrets: <where they are kept, never their values>.

**Standard and High.** The numbers are those of OWASP ASVS 5.0. Give one line or a link for each.

- Protection level of each data store: <from the data inventory>.
- Ways to authenticate, and what limits repeated attempts (6.1.1): <each one>.
- Who may do what, on which data (8.1.1): <the rules, or a link>.
- Every place the system sends data: <outside services, error tracker, analytics, backups, model provider>.
- Time limits to fix a vulnerable dependency (15.1.1): <link to the dependency policy>.
- Who or what reads each secret, and who can reach production: <links to the access inventory and the runbooks>.

**High only**

- System data-flow diagram: <link, kept with the threat model>.
- How the ways to authenticate compare in strength (6.1.3): <one line, or a link>.
- Every place where a user can make the system connect to an address they choose (13.1.1): <each one>.
- How sensitive data is classified (14.1.1): <one line, or a link>.
- How keys are managed (11.1.1): <link>.
- What is logged, where, and for how long (16.1.1): <link>.

## 10. Unknowns

*Descriptive.* <One line each: what no check and no running code has confirmed yet, and each document that this file asks for and the project does not have. A line goes away when its answer exists. A file written from an existing codebase keeps this list.>
