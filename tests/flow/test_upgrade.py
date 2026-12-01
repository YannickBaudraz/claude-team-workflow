"""Unit tests for skills/ask-team/scripts/upgrade.py: which upgrade entries a project still needs.

Each test builds its own small git repo holding a copy of the script, since CI's shallow checkout
has no history to compare. Only the form test reads this repo's real upgrades.md.

Run: python3 -m unittest discover tests/flow
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ASK_TEAM = os.path.join(HERE, "..", "..", "skills", "ask-team")
sys.path.insert(0, os.path.join(ASK_TEAM, "scripts"))

import upgrade

GIT = {**os.environ, "GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.com"}


def entry(title, landed=None, kind="file edit"):
    return (f"## {title}\n\n" + (f"Landed in: {landed}\n" if landed else "")
            + f"Kind: {kind}\nChanges: `a.md`\n\n1. Change `a.md`.\n\n")


class Checkout:
    """A workflow checkout in a temporary folder, with upgrade.py at its real place."""

    def __init__(self):
        self.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.root, "skills", "ask-team", "scripts"))
        os.makedirs(os.path.join(self.root, "skills", "ask-team", "templates"))
        shutil.copy(os.path.join(ASK_TEAM, "scripts", "upgrade.py"),
                    os.path.join(self.root, "skills", "ask-team", "scripts"))
        self.git("init", "-q", "-b", "main")
        self.text = "# Upgrade steps\n\nHow to read it.\n\n"

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, env=GIT, capture_output=True, text=True,
                              check=True).stdout.strip()

    def add(self, text, commit=True):
        """Append to upgrades.md, and commit it unless told not to; returns the new HEAD."""
        self.text += text
        with open(os.path.join(self.root, "skills", "ask-team", "templates", "upgrades.md"), "w") as out:
            out.write(self.text)
        if commit:
            self.git("add", "-A")
            self.git("commit", "-q", "-m", "change")
        return self.git("rev-parse", "HEAD") if commit else None

    def run(self, *args):
        done = subprocess.run([sys.executable, os.path.join(self.root, "skills", "ask-team", "scripts", "upgrade.py"),
                               *args], capture_output=True, text=True)
        return done.returncode, re.findall(r"^- (.+)$", done.stdout, re.M), done.stdout


class Pending(unittest.TestCase):
    def setUp(self):
        self.repo = Checkout()
        self.addCleanup(shutil.rmtree, self.repo.root, ignore_errors=True)
        self.first = self.repo.add("")
        self.a = self.repo.add(entry("A", landed=self.first))
        self.b = self.repo.add(entry("B"))

    def test_a_map_without_a_commit_needs_every_entry(self):
        self.assertEqual(self.repo.run()[:2], (0, ["A", "B"]))

    def test_the_placeholder_counts_as_no_commit(self):
        self.assertEqual(self.repo.run("<full commit>")[:2], (0, ["A", "B"]))

    def test_an_option_prints_the_usage_and_lists_nothing(self):
        code, listed, out = self.repo.run("--help")
        self.assertEqual((code, listed), (0, []))
        self.assertIn("upgrade.py --check", out)
        self.assertEqual(self.repo.run("--all")[:2], (2, []))

    def test_an_old_commit_needs_only_the_later_entries(self):
        """A landed in the first commit; B, with no Landed in line, in the commit that added it."""
        self.assertEqual(self.repo.run(self.first)[1], ["B"])
        self.assertEqual(self.repo.run(self.a)[1], ["B"])

    def test_a_short_commit_reads_as_the_full_one(self):
        self.assertEqual(self.repo.run(self.first[:7])[1], ["B"])

    def test_a_second_run_finds_nothing(self):
        """The run records HEAD, which the script prints first; from there nothing is pending."""
        code, late, out = self.repo.run(self.first)
        head = re.search(r"^Workflow commit: (\w+)$", out, re.M).group(1)
        self.assertEqual(head, self.b)
        self.assertEqual(self.repo.run(head)[:2], (0, []))
        self.assertIn("Pending: none", self.repo.run(head)[2])

    def test_a_commit_the_checkout_lacks_decides_nothing(self):
        code, late, out = self.repo.run("0123456789abcdef0123456789abcdef01234567")
        self.assertEqual((code, late), (2, []))
        self.assertIn("does not hold commit", out)

    def test_an_entry_no_commit_holds_counts_only_without_a_commit(self):
        self.repo.add(entry("C"), commit=False)
        self.assertEqual(self.repo.run(self.b)[1], [])
        self.assertEqual(self.repo.run()[1], ["A", "B", "C"])

    def test_a_title_that_starts_another_is_its_own_entry(self):
        """The commit that added "B" is not the one that added "B and more"."""
        later = self.repo.add(entry("B and more"))
        self.assertEqual(self.repo.run(self.b)[1], ["B and more"])
        self.assertEqual(self.repo.run(later)[1], [])

    def test_outside_a_git_checkout_it_cannot_decide(self):
        shutil.rmtree(os.path.join(self.repo.root, ".git"))
        code, late, out = self.repo.run(self.first)
        self.assertEqual((code, late), (2, []))
        self.assertIn("not in a git checkout", out)


class Check(unittest.TestCase):
    def setUp(self):
        self.repo = Checkout()
        self.addCleanup(shutil.rmtree, self.repo.root, ignore_errors=True)
        self.first = self.repo.add("")

    def problems(self):
        code, _, out = self.repo.run("--check")
        return code, [line[len("PROBLEM "):] for line in out.splitlines() if line.startswith("PROBLEM ")]

    def test_well_formed_entries_pass(self):
        self.repo.add(entry("A", landed=self.first) + entry("B"))
        self.assertEqual(self.problems(), (0, []))

    def test_each_kind_of_mistake_is_named(self):
        second = self.repo.add(entry("A", landed=self.first))
        self.repo.add(entry("B", landed=second) + entry("C", landed=self.first)
                      + entry("D", landed="abc1234") + entry("E", kind="ticket")
                      + "## F\n\nKind: file edit\n\nNo steps.\n\n" + entry("A"))
        code, found = self.problems()
        self.assertEqual(code, 1)
        for part in ("two entries are titled 'A'", "'C' comes after an entry that landed later",
                     "'D' landed in abc1234, which is not a full commit", "'E' has kind 'ticket'",
                     "'F' names no Changes", "'F' has no numbered steps"):
            self.assertTrue(any(part in problem for problem in found), (part, found))


class RealFile(unittest.TestCase):
    """The form checks CI runs on this repo's upgrades.md; its commits are checked by check-registry.py, with the history."""

    def test_every_entry_is_well_formed(self):
        with open(upgrade.UPGRADES, encoding="utf-8") as file:
            found = upgrade.entries(file.read())
        self.assertTrue(found)
        self.assertEqual(upgrade.form(found), [])

    def test_only_a_file_edit_needs_changes(self):
        found = upgrade.entries("## T\n\nKind: tracker ticket\n\n1. Open a ticket.\n\n"
                                "## R\n\nKind: reading rule\n\n1. Read old work as new.\n")
        self.assertEqual(upgrade.form(found), [])


if __name__ == "__main__":
    unittest.main()
