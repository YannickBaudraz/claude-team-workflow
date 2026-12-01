#!/usr/bin/env python3
"""List the workflow changes a project set up earlier still needs, from templates/upgrades.md.

    python3 upgrade.py [commit]   the workflow commit the project's map records; none when it records none
    python3 upgrade.py --check    check upgrades.md itself; check-registry.py runs it

An entry is pending when the project's commit does not hold its change: when the map records no
commit, or when the entry's commit is not an ancestor of the project's in the workflow's checkout,
the git repo this file really lives in (~/.claude/skills links to it). An entry's commit is its
`Landed in` line or, without one, the commit that added its heading to upgrades.md. An entry no
commit holds yet is pending only for a map with no commit. A commit the checkout does not hold
decides nothing, since the checkout may be older than the project: the script says so and lists
nothing. Exit code 0 when it lists the pending entries, 2 when it cannot, 1 when --check finds a problem.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
UPGRADES = os.path.join(HERE, "..", "templates", "upgrades.md")
KINDS = ("file edit", "tracker ticket", "reading rule")


def git(*args):
    return subprocess.run(["git", "-C", HERE, *args], capture_output=True, text=True)


def entries(text):
    """Each `## ` entry of upgrades.md, oldest first: its title, Landed in, Kind, Changes and numbered steps."""
    found = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        title, _, body = block.partition("\n")
        field = lambda name: (re.search(rf"^{name}: *(.+?)\s*$", body, re.M) or [None, None])[1]
        found.append(dict(title=title.strip(), landed=(field("Landed in") or "").strip("`") or None,
                          kind=field("Kind"), changes=field("Changes"), steps=re.findall(r"^\d+\. ", body, re.M)))
    return found


def commit_of(entry):
    """The commit an entry's change landed in, or None while no commit holds the entry."""
    if entry["landed"]:
        return entry["landed"]
    added = git("log", "--format=%H", "--reverse", "-S", f"## {entry['title']}\n", "--",
                os.path.relpath(UPGRADES, HERE)).stdout.split()
    return added[0] if added else None


def pending(project, found):
    """The entries a project at commit `project` (None: no commit recorded) still needs. Raises
    LookupError when the checkout cannot decide."""
    if not project:
        return found
    if git("cat-file", "-e", f"{project}^{{commit}}").returncode:
        raise LookupError(f"the workflow's checkout ({git('rev-parse', '--show-toplevel').stdout.strip() or HERE}) "
                          f"does not hold commit {project}: update the checkout, then run this again")
    late = []
    for entry in found:
        commit = commit_of(entry)
        if not commit:
            continue
        code = git("merge-base", "--is-ancestor", commit, project).returncode
        if code not in (0, 1):
            raise LookupError(f"git cannot compare {commit} with {project} in the workflow's checkout")
        if code == 1:
            late.append(entry)
    return late


def form(found):
    """What is wrong with the form of upgrades.md's entries, as problem lines; needs no git history."""
    titles = [entry["title"] for entry in found]
    problems = [f"two entries are titled {title!r}" for title in sorted(set(titles)) if titles.count(title) > 1]
    for entry in found:
        name = f"upgrades.md's entry {entry['title']!r}"
        if entry["kind"] not in KINDS:
            problems.append(f"{name} has kind {entry['kind']!r}, not one of {', '.join(KINDS)}")
        if not entry["changes"] and entry["kind"] == "file edit":
            problems.append(f"{name} names no Changes")
        if not entry["steps"]:
            problems.append(f"{name} has no numbered steps")
        if entry["landed"] and not re.fullmatch(r"[0-9a-f]{40}", entry["landed"]):
            problems.append(f"{name} landed in {entry['landed']}, which is not a full commit")
    return problems


def check(found):
    """What is wrong with upgrades.md's entries, their form and their commits, as problem lines."""
    problems, previous = form(found), None
    for entry in found:
        name = f"upgrades.md's entry {entry['title']!r}"
        landed = entry["landed"]
        if landed and not re.fullmatch(r"[0-9a-f]{40}", landed):
            continue
        if landed and git("cat-file", "-e", f"{landed}^{{commit}}").returncode:
            problems.append(f"{name} landed in {landed}, which is not a commit of this repo")
            continue
        commit = commit_of(entry)
        if commit and git("merge-base", "--is-ancestor", commit, "HEAD").returncode:
            problems.append(f"{name} landed in {commit}, which is not in this branch's history")
        elif commit and previous and git("merge-base", "--is-ancestor", previous, commit).returncode:
            problems.append(f"{name} comes after an entry that landed later: keep the entries oldest first")
        previous = commit or previous
    return problems


def main(argv):
    with open(UPGRADES, encoding="utf-8") as file:
        found = entries(file.read())
    if argv[:1] == ["--check"]:
        problems = check(found)
        print(f"{len(found)} upgrade entries checked")
        for problem in problems:
            print("PROBLEM", problem)
        return 1 if problems else 0
    if argv[:1] and argv[0].startswith("-"):
        # --help or an unknown option: never read it as "no commit", which lists every entry as pending.
        print(__doc__.strip())
        return 0 if argv[0] in ("-h", "--help") else 2
    # The template's placeholder, or anything else that is not a commit, is no commit recorded.
    project = argv[0] if argv and re.fullmatch(r"[0-9a-f]{7,40}", argv[0]) else None
    head = git("rev-parse", "HEAD")
    if head.returncode:
        print(f"Cannot decide: {HERE} is not in a git checkout of the workflow, so no commit can be compared.")
        return 2
    try:
        late = pending(project, found)
    except LookupError as error:
        print(f"Cannot decide: {error}.")
        return 2
    print(f"Workflow commit: {head.stdout.strip()}")
    print(f"Project commit: {project or 'none recorded'}")
    print(f"Pending: {len(late) or 'none'}")
    for entry in late:
        print(f"- {entry['title']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
