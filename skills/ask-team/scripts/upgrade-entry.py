#!/usr/bin/env python3
"""Check that a pull request which changes what setup copies into a project adds its upgrade entry.

    upgrade-entry.py --base REF --head PR [--body-env NAME | --body-file PATH]

The diff runs from the merge-base of the two, so a pull request behind its base is read alone. Two
rules, each printed as a problem:

- When the pull request changes a file setup copies (see COPIED), it adds a new `## ` entry to
  upgrades.md, or its description has a line `No upgrade entry: <reason>` with a real reason.
- It removes no entry upgrades.md held at the merge-base. An entry without a `Landed in` line keeps
  its heading, since its commit is found by that heading; one with it keeps its title or its commit.

Without a description, it prints what it found and exits 0, as test-guards.py does. Exit code 0 when
nothing is missing, 1 when a rule fails, 2 when git cannot read the diff.
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import upgrade  # noqa: E402
from test_guards.reasons import PLACEHOLDER, readable  # noqa: E402

UPGRADES = "skills/ask-team/upgrades.md"
# Where upgrades.md was before: a base from that time still has its entries.
EARLIER = ("skills/ask-team/templates/upgrades.md",)
# The workflow repo's files that setup copies into a project, or that tell setup what to write there.
COPIED = ("skills/ask-team/templates/", "skills/ask-team/hooks/", "skills/ask-team/scripts/test-guards.py",
          "skills/ask-team/scripts/test_guards/", ".github/workflows/test-guards.yml", "skills/project-setup/")
SKIP = re.compile(r"^\W*No upgrade entry\W*[:\-–—]+(.*)$", re.I)


class GitError(Exception):
    pass


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, text=True)
    if done.returncode:
        raise GitError(done.stderr.strip() or f"git {args[0]} failed")
    return done.stdout


def entries_at(commit):
    """upgrades.md's entries at a commit, from where the file was then; none before it existed."""
    for path in (UPGRADES, *EARLIER):
        done = subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True, text=True)
        if not done.returncode:
            return upgrade.entries(done.stdout)
    return []


def skip_reason(body):
    """The reason a `No upgrade entry:` line of the description gives, or None."""
    for line in readable(body):
        match = SKIP.match(line.strip().strip("*_`"))
        rest = match and match.group(1).strip().strip("*_`").strip()
        if rest and rest.rstrip(".") != PLACEHOLDER and re.search(r"[^\W_]", rest):
            return rest
    return None


def problems(base, head, body):
    """What the pull request lacks, as problem lines, and the copied files it changes."""
    start = git("merge-base", base, head).strip()
    files = git("diff", "--name-only", start, head).split()
    copied = [path for path in files if path.startswith(COPIED)]
    old, new = entries_at(start), entries_at(head)
    titles, commits = {entry["title"] for entry in new}, {entry["landed"] for entry in new if entry["landed"]}
    found = []
    for entry in old:
        if entry["title"] in titles or (entry["landed"] and entry["landed"] in commits):
            continue
        why = ("its commit is found by its heading" if not entry["landed"]
               else "neither its title nor its commit remains")
        found.append(f"the entry {entry['title']!r} is gone from upgrades.md: {why}; keep it")
    added = titles - {entry["title"] for entry in old}
    if copied and not added and not (body is not None and skip_reason(body)):
        found.append(f"it changes what setup copies into a project ({', '.join(copied)}) but adds no entry to "
                     f"{UPGRADES}; add one, or give the description a line `No upgrade entry: {PLACEHOLDER}`")
    return found, copied


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check that a pull request adds the upgrade entry it needs.")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    body = parser.add_mutually_exclusive_group()
    body.add_argument("--body-env", metavar="NAME", help="the environment variable holding the PR's description")
    body.add_argument("--body-file", metavar="PATH", help="a file holding the PR's description")
    args = parser.parse_args(argv)
    text = None
    if args.body_file is not None:
        with open(args.body_file, encoding="utf-8", errors="replace") as file:
            text = file.read()
    elif args.body_env is not None:
        text = os.environ.get(args.body_env, "")
    try:
        found, copied = problems(args.base, args.head, text)
    except GitError as error:
        print(f"upgrade-entry: cannot read the diff from {args.base}: {error}", file=sys.stderr)
        return 2
    if not found:
        print("Upgrade entry: nothing missing." if copied else "Upgrade entry: no copied file changes.")
        return 0
    print("Upgrade entry:")
    for problem in found:
        print("PROBLEM", problem)
    return 1 if text is not None else 0


if __name__ == "__main__":
    sys.exit(main())
