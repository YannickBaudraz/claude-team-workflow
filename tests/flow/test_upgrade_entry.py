"""Unit tests for skills/ask-team/scripts/upgrade-entry.py: a pull request that changes what setup
copies adds its upgrade entry, and removes none.

Each test builds a small git repo with a main branch and a pull request branch, and runs the real
script in it.

Run: python3 -m unittest discover tests/flow
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "..", "skills", "ask-team", "scripts", "upgrade-entry.py")
GIT = {**os.environ, "GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.com"}
UPGRADES = "skills/ask-team/upgrades.md"
TEMPLATE = "skills/ask-team/templates/project-map.md"
OTHER = "skills/ask-team/ROUTER.md"


def entry(title, landed=None):
    return (f"## {title}\n\n" + (f"Landed in: {landed}\n" if landed else "")
            + "Kind: file edit\nChanges: `a.md`\n\n1. Change `a.md`.\n\n")


class Repo:
    def __init__(self):
        self.root = tempfile.mkdtemp()
        self.git("init", "-q", "-b", "main")
        self.write(UPGRADES, "# Upgrade steps\n\n" + entry("A", landed="a" * 40) + entry("B"))
        self.write(TEMPLATE, "map\n")
        self.write(OTHER, "router\n")
        self.commit()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, env=GIT, capture_output=True, text=True,
                              check=True).stdout.strip()

    def write(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as out:
            out.write(text)

    def read(self, path):
        with open(os.path.join(self.root, path)) as file:
            return file.read()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")

    def branch(self):
        self.git("checkout", "-q", "-b", "pr")

    def run(self, body="Part of #1.\n"):
        args = [sys.executable, SCRIPT, "--base", "main", "--head", "pr"]
        if body is not None:
            path = os.path.join(self.root, ".body")
            with open(path, "w") as out:
                out.write(body)
            args += ["--body-file", path]
        done = subprocess.run(args, cwd=self.root, capture_output=True, text=True)
        return done.returncode, done.stdout


class UpgradeEntry(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.addCleanup(shutil.rmtree, self.repo.root, ignore_errors=True)
        self.repo.branch()

    def change_template(self):
        self.repo.write(TEMPLATE, "map with a new row\n")

    def test_a_change_to_a_copied_file_needs_an_entry(self):
        self.change_template()
        self.repo.commit()
        code, out = self.repo.run()
        self.assertEqual(code, 1)
        self.assertIn(TEMPLATE, out)

    def test_a_new_entry_meets_it(self):
        self.change_template()
        self.repo.write(UPGRADES, self.repo.read(UPGRADES) + entry("C"))
        self.repo.commit()
        self.assertEqual(self.repo.run()[0], 0)

    def test_a_reason_line_meets_it_and_the_placeholder_does_not(self):
        self.change_template()
        self.repo.commit()
        self.assertEqual(self.repo.run("No upgrade entry: a typo in a comment no project reads.\n")[0], 0)
        self.assertEqual(self.repo.run("No upgrade entry: <one-line reason>\n")[0], 1)
        self.assertEqual(self.repo.run("```\nNo upgrade entry: hidden in a code block.\n```\n")[0], 1)

    def test_a_change_to_other_files_needs_nothing(self):
        self.repo.write(OTHER, "router, changed\n")
        self.repo.commit()
        self.assertEqual(self.repo.run()[0], 0)

    def test_a_renamed_heading_without_landed_in_fails(self):
        self.repo.write(UPGRADES, self.repo.read(UPGRADES).replace("## B\n", "## B renamed\n"))
        self.repo.commit()
        code, out = self.repo.run()
        self.assertEqual(code, 1)
        self.assertIn("'B' is gone", out)

    def test_an_entry_with_landed_in_may_be_renamed_but_not_removed(self):
        self.repo.write(UPGRADES, self.repo.read(UPGRADES).replace("## A\n", "## A renamed\n"))
        self.repo.commit()
        self.assertEqual(self.repo.run()[0], 0)
        self.repo.write(UPGRADES, "# Upgrade steps\n\n" + entry("B"))
        self.repo.commit()
        self.assertEqual(self.repo.run()[0], 1)

    def test_a_pull_request_behind_main_is_read_alone(self):
        """Main gains an entry and a template change after the branch: neither is the PR's."""
        self.repo.write(OTHER, "router, changed\n")
        self.repo.commit()
        self.repo.git("checkout", "-q", "main")
        self.change_template()
        self.repo.write(UPGRADES, self.repo.read(UPGRADES) + entry("C"))
        self.repo.commit()
        self.assertEqual(self.repo.run()[0], 0)

    def test_a_base_from_before_the_move_keeps_its_entries(self):
        self.repo.git("checkout", "-q", "main")
        self.repo.git("mv", UPGRADES, "skills/ask-team/templates/upgrades.md")
        self.repo.commit()
        self.repo.git("checkout", "-q", "-B", "pr")
        self.repo.git("mv", "skills/ask-team/templates/upgrades.md", UPGRADES)
        self.repo.commit()
        self.assertEqual(self.repo.run()[0], 0)

    def test_without_a_description_it_lists_and_passes(self):
        self.change_template()
        self.repo.commit()
        code, out = self.repo.run(body=None)
        self.assertEqual(code, 0)
        self.assertIn("PROBLEM", out)


if __name__ == "__main__":
    unittest.main()
