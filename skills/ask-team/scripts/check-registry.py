#!/usr/bin/env python3
"""Check REGISTRY.md against what is installed and configured.

For every skill row: the skill exists on disk (or is built in), its visibility
matches its frontmatter and ~/.claude/settings.json (for a skill denied per
project, the project settings template, and its frontmatter and the user settings
leave it loadable elsewhere), no other row lists a denied skill as callable, every
skill it calls can actually be called, and it says what it does. Every skill Claude can load on its
own has an answer: a row, or the user's own decision in ~/.claude/team-workflow-local.md. Every skill SKILL.md names is in
the registry, the step contracts close (check-contracts.py), the upgrade entries are well formed and
oldest first (upgrade.py --check), and the workflow page
can still be built from SKILL.md and the registry. Exit code 1 when anything is wrong.
"""
import glob
import json
import os
import re
import subprocess
import sys

# The page imports flow.py too, and must never run a stale cached copy of it (see build-workflow.py).
sys.dont_write_bytecode = True

import flow

HOME = os.path.expanduser("~")
REGISTRY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "REGISTRY.md")
ROUTER = [os.path.join(os.path.dirname(REGISTRY), name) for name in ("SKILL.md", "ROUTER.md", "FLOW.md")]
# The repo this skill is linked from: <repo>/skills/ask-team/scripts/check-registry.py
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))
BUILD_PAGE = os.path.join(REPO, "docs", "build-workflow.py")
CONTRACTS = os.path.join(os.path.dirname(os.path.realpath(__file__)), "check-contracts.py")
UPGRADE = os.path.join(os.path.dirname(os.path.realpath(__file__)), "upgrade.py")
SETTINGS = json.load(open(f"{HOME}/.claude/settings.json"))
def plugin_file(name, default):
    """A file in ~/.claude/plugins, or `default` before Claude Code has written it (a fresh machine)."""
    path = f"{HOME}/.claude/plugins/{name}"
    return json.load(open(path)) if os.path.exists(path) else default


PLUGINS = plugin_file("installed_plugins.json", {"plugins": {}})["plugins"]
OVERRIDES = SETTINGS.get("skillOverrides", {})
DENIED = set(SETTINGS.get("permissions", {}).get("deny", []))
# The settings /project-setup writes into each workflow project: a skill denied there is denied per project.
TEMPLATE = os.path.join(os.path.dirname(REGISTRY), "templates", "claude-settings.json")
PROJECT_DENIED = set(json.load(open(TEMPLATE)).get("permissions", {}).get("deny", [])) if os.path.exists(TEMPLATE) else set()
ENABLED = SETTINGS.get("enabledPlugins", {})
MARKETPLACES = plugin_file("known_marketplaces.json", {})
THIS_REPO = "YannickBaudraz/claude-team-workflow"


def bare(command):
    return command.lstrip("/").split(":")[-1]


def community_sources():
    """Skill name -> the repo install/community-skills.txt installs it from.
    Also records a problem for a source not pinned to a full commit."""
    sources = {}
    path = os.path.join(REPO, "install", "community-skills.txt")
    for line in open(path) if os.path.exists(path) else []:
        if line.strip() and not line.startswith("#"):
            source, *skills = line.split()
            repo, _, commit = source.partition("#")
            if not re.fullmatch(r"[0-9a-f]{40}", commit):
                problems.append(f"install/community-skills.txt: {repo} is not pinned to a full commit")
            sources.update({skill: repo for skill in skills})
    return sources


def marketplace_plugin_paths(repo, plugin=None):
    """Install paths of the enabled plugins from the marketplace hosted in `repo`, or declared in
    settings with plugin entries that point at `repo` (a marketplace pinned to a commit)."""
    for market, info in MARKETPLACES.items():
        source = info.get("source", {})
        repos = {source.get("repo")} | {entry["source"].get("repo") for entry in source.get("plugins", [])
                                        if isinstance(entry.get("source"), dict)}
        if repo not in repos:
            continue
        for plugin_id, entries in PLUGINS.items():
            name, _, plugin_market = plugin_id.partition("@")
            if plugin_market == market and ENABLED.get(plugin_id) and plugin in (None, name):
                yield entries[0]["installPath"]


def skill_file(row):
    """Where the skill's SKILL.md is installed from its Source, "" when missing, None when built in,
    False when its plugin is disabled.
    Also records a problem when the skill is installed from somewhere other than its Source."""
    command, source = row["command"].lstrip("/"), row["source"].strip("`")
    name, plugin = bare(command), command.split(":")[0] if ":" in command else None
    if source == "Claude Code":
        return None
    if source == "anthropics/knowledge-work-plugins":
        # A synced plugin stays on disk when the user disables it: settings then say false.
        # A denied duplicate is meant never to fire, so a disabled plugin suits it.
        if ENABLED.get(f"{plugin}@synced") is False:
            if row["visibility"] != "denied":
                problems.append(f"{row['command']}: the {plugin} plugin is disabled in settings")
            return False
        candidates = [path for path in glob.glob(f"{HOME}/.claude/plugins/synced/*/{plugin}/skills/{name}/SKILL.md")
                      if any(json.load(open(meta)).get("marketplace_name") == source.split("/")[1]
                             for meta in glob.glob(f"{path.split('/skills/')[0]}*.meta.json"))]
    elif source == "anthropics/skills":
        candidates = glob.glob(f"{HOME}/.claude/skills/synced/*/{name}/SKILL.md")
    else:
        # A plugin from the marketplace in that repo, or else a skill installed in ~/.claude/skills.
        candidates = [path for root in marketplace_plugin_paths(source, plugin)
                      for path in glob.glob(f"{root}/skills/**/{name}/SKILL.md", recursive=True)]
        if plugin or candidates:
            return candidates[0] if candidates else ""
        candidates = [f"{HOME}/.claude/skills/{name}/SKILL.md"]
        link = os.path.realpath(f"{HOME}/.claude/skills/{name}")
        if source == THIS_REPO and not link.startswith(REPO + os.sep):
            problems.append(f"{row['command']}: Source is this repo, but ~/.claude/skills/{name} is not linked to it")
        elif name in COMMUNITY and COMMUNITY[name] != source:
            problems.append(f"{row['command']}: Source says {source}, install/community-skills.txt says {COMMUNITY[name]}")
    found = [c for c in candidates if os.path.exists(c)]
    return found[0] if found else ""


def command_only(path):
    text = open(path).read()
    front = re.match(r"---\n(.*?)\n---", text, re.S)
    return bool(front and re.search(r"^disable-model-invocation:\s*true", front.group(1), re.M))


problems, table = [], {}
COMMUNITY = community_sources()
for row in flow.skill_rows(open(REGISTRY, encoding="utf-8").read()):
    # Keyed by the full name: engineering:code-review and mattpocock-skills:code-review are different skills.
    table[row["command"].lstrip("/")] = row
paths = {key: skill_file(row) for key, row in table.items()}


# Claude Code matches a deny rule against the skill a call resolves to, not the name the call uses:
# with Skill(mattpocock-skills:tdd) denied, a call to the bare name tdd is blocked too. So a rule
# that names a row denies every row that resolves to the same SKILL.md. File -> the row the rule names.
# A user-settings rule that names no row is left alone: those settings also hold the user's own rules.
def denied_files(rules):
    return {paths[key]: key for key in table if paths[key] and f"Skill({key})" in rules}


MACHINE_DENIED_FILES, PROJECT_DENIED_FILES = denied_files(DENIED), denied_files(PROJECT_DENIED)
for key, row in table.items():
    name = bare(key)
    if row["does"] == "":
        problems.append(f"{row['command']}: no Does line")
    visibility = row["visibility"]
    # Checked before the plugin checks below, so a denied row on a disabled plugin is checked too.
    rule = f"Skill({key})"
    per_project = row["denied in"] == "project settings"
    if visibility == "denied" and row["denied in"] not in ("user settings", "project settings"):
        problems.append(f"{row['command']}: denied, but Denied in says '{row['denied in']}', "
                        "not user settings or project settings")
    elif visibility != "denied" and row["denied in"]:
        problems.append(f"{row['command']}: registry says {visibility}, but Denied in says '{row['denied in']}'")
    elif per_project and rule not in PROJECT_DENIED:
        problems.append(f"{row['command']}: denied in project settings, but templates/claude-settings.json has no {rule}")
    path = paths[key]
    if path == "":
        problems.append(f"{row['command']}: not found for source '{row['source']}'")
        continue
    if path is False:
        continue
    if visibility == "built-in":
        continue
    overridden = OVERRIDES.get(name, "on") != "on"
    actual = ("denied" if path in MACHINE_DENIED_FILES else "hidden" if OVERRIDES.get(name) == "user-invocable-only"
              else "typed" if command_only(path) else "auto")
    if per_project:
        # Denied per project only: everywhere else, Claude may still load it.
        if actual != "auto":
            problems.append(f"{row['command']}: denied in project settings only, but settings and frontmatter "
                            f"make it {actual} everywhere")
        elif overridden:
            problems.append(f"{row['command']}: denied in project settings only, but ~/.claude/settings.json "
                            f"sets skillOverrides {name} to {OVERRIDES[name]} everywhere")
    elif actual != visibility or (visibility == "auto" and overridden):
        problems.append(f"{row['command']}: registry says {visibility}, settings and frontmatter say {actual}")
    if path in PROJECT_DENIED_FILES and PROJECT_DENIED_FILES[path] != key:
        problems.append(f"{row['command']}: is the same skill as {PROJECT_DENIED_FILES[path]}, which "
                        "templates/claude-settings.json denies, so workflow projects block it too")
    for callee in filter(None, (c.strip() for c in row["calls"].split(","))):
        if callee.startswith("file:"):
            target = callee[5:]
            if not os.path.exists(f"{HOME}/.claude/skills/{target}/SKILL.md"):
                problems.append(f"{row['command']}: reads {target} from disk, but it is not installed")
        elif callee not in table:
            problems.append(f"{row['command']}: calls {callee}, which is missing from the registry")
        elif table[callee]["visibility"] not in ("auto", "built-in"):
            problems.append(f"{row['command']}: calls {callee}, which is {table[callee]['visibility']} and cannot be called")

# Every skill rule in the project settings template denies exactly one row that says it is denied in project settings.
# A rule without one skill name (Skill alone, Skill(*), a prefix) would block more than the registry says.
for rule in sorted(PROJECT_DENIED):
    if rule.split("(")[0].strip() != "Skill":
        continue
    skill = re.fullmatch(r"Skill\(([^()*\s]+)\)", rule)
    if not skill or table.get(skill.group(1), {}).get("denied in") != "project settings":
        problems.append(f"templates/claude-settings.json denies {rule}, "
                        "which is not one registry row denied in project settings")

# Every command, and every bare skill name, that the router names (Maintenance is about this repo).
named = set()
for token in re.findall(r"`([^`]+)`", "\n".join(open(path).read().split("## Maintenance")[0] for path in ROUTER)):
    first = token.split(" ")[0]
    if first.startswith("/") or re.fullmatch(r"[a-z][a-z0-9-]*(:[a-z0-9-]+)?", token):
        named.add(first)
for command in sorted(named):
    if command.lstrip("/") not in table:
        problems.append(f"the router names {command}, which is missing from the registry")

# Every skill Claude can load on its own on this machine has an answer: a registry row, used or
# denied, or the user's own decision in LOCAL. The registry decides only for skills the workflow
# installs or pins and for widely installed plugins; any other plugin is the user's own, so its
# decision stays on the machine, outside this repo. Inside a workflow project an open skill is a
# problem, since that project's sessions load it; elsewhere it is a note.
LOCAL = f"{HOME}/.claude/team-workflow-local.md"
notes = []


def local_decisions():
    """Skill -> deny or allow, from the user's table in LOCAL: | `skill` | deny or allow | why |."""
    found = {}
    for line in open(LOCAL, encoding="utf-8") if os.path.exists(LOCAL) else []:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0].startswith("`") and cells[1] in ("deny", "allow"):
            found[cells[0].strip("`")] = cells[1]
    return found


def loadable_skills():
    """Each skill an enabled plugin or ~/.claude/skills gives this machine, as plugin:skill or a
    bare name, with its SKILL.md."""
    for plugin_id, entries in PLUGINS.items():
        if ENABLED.get(plugin_id):
            for path in glob.glob(f"{entries[0]['installPath']}/skills/**/SKILL.md", recursive=True):
                yield f"{plugin_id.split('@')[0]}:{os.path.basename(os.path.dirname(path))}", path
    for manifest in glob.glob(f"{HOME}/.claude/plugins/synced/*/manifest.json"):
        for plugin in json.load(open(manifest)).get("plugins", []):
            root = os.path.join(os.path.dirname(manifest), plugin["name"])
            # enabledPlugins keys a synced plugin by the name in its own plugin.json, which can differ
            # from its folder (vanta-mcp-plugin is vanta).
            own = os.path.join(root, ".claude-plugin", "plugin.json")
            name = json.load(open(own)).get("name", plugin["name"]) if os.path.exists(own) else plugin["name"]
            if ENABLED.get(f"{name}@synced") is False:
                continue
            for path in glob.glob(f"{root}/skills/*/SKILL.md"):
                yield f"{name}:{os.path.basename(os.path.dirname(path))}", path
            if os.path.exists(f"{root}/SKILL.md"):
                yield f"{name}:{name}", f"{root}/SKILL.md"
    for path in glob.glob(f"{HOME}/.claude/skills/synced/*/*/SKILL.md"):
        yield f"anthropic-skills:{os.path.basename(os.path.dirname(path))}", path
    for path in glob.glob(f"{HOME}/.claude/skills/*/SKILL.md"):
        name = os.path.basename(os.path.dirname(path))
        if not os.path.realpath(path).startswith(REPO + os.sep):
            yield name, path


def workflow_project():
    """The project in this folder when /project-setup set it up (its settings hold the merge rules), else None."""
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    settings = os.path.join(top, ".claude", "settings.json") if top else ""
    # The workflow's own repo, in any checkout, is not a project set up with it.
    if not top or os.path.exists(os.path.join(top, "skills", "ask-team", "REGISTRY.md")) or not os.path.exists(settings):
        return None
    try:
        return top if "Bash(gh pr merge *)" in json.load(open(settings)).get("permissions", {}).get("deny", []) else None
    except (OSError, ValueError):
        return None


LOCAL_DECISIONS, PROJECT = local_decisions(), workflow_project()
# A skill a row already answers for, by the file it resolves to: a plugin's copy of a registered
# skill under another name still needs its own answer.
answered = {os.path.realpath(path) for path in paths.values() if path}
project_local = {}
if PROJECT and os.path.exists(os.path.join(PROJECT, ".claude", "settings.local.json")):
    project_local = set(json.load(open(os.path.join(PROJECT, ".claude", "settings.local.json")))
                        .get("permissions", {}).get("deny", []))
for key, path in sorted(set(loadable_skills())):
    name = bare(key)
    if key in table or os.path.realpath(path) in answered or command_only(path) or OVERRIDES.get(name, "on") != "on":
        continue
    if f"Skill({key})" in DENIED or f"Skill({name})" in DENIED:
        continue
    decision = LOCAL_DECISIONS.get(key)
    if decision == "deny" and PROJECT and f"Skill({key})" not in project_local:
        # An upgrade applies its entries once, so it cannot bring a row added later: the user adds the rule.
        problems.append(f"{key}: denied in {LOCAL}, but this project's .claude/settings.local.json lacks it; "
                        f"add \"Skill({key})\" to the permissions.deny list of that file")
    elif decision is None:
        message = (f"{key}: Claude can load it on its own, and neither the registry nor {LOCAL} decides it; "
                   "add it there as deny or allow")
        (problems if PROJECT else notes).append(message)

contracts = subprocess.run([sys.executable, CONTRACTS], capture_output=True, text=True)
problems += [line[len("PROBLEM "):] for line in contracts.stdout.splitlines() if line.startswith("PROBLEM ")]
if contracts.returncode and not contracts.stdout.count("PROBLEM "):
    problems.append((contracts.stderr or contracts.stdout).strip())

# Its commits need the full history, which CI's shallow checkout lacks: it runs here, not in CI.
if os.path.exists(UPGRADE):
    upgrades = subprocess.run([sys.executable, UPGRADE, "--check"], capture_output=True, text=True)
    problems += [line[len("PROBLEM "):] for line in upgrades.stdout.splitlines() if line.startswith("PROBLEM ")]
    if upgrades.returncode and not upgrades.stdout.count("PROBLEM "):
        problems.append((upgrades.stderr or upgrades.stdout).strip())

if os.path.exists(BUILD_PAGE):
    page = subprocess.run([sys.executable, BUILD_PAGE, "--check"], capture_output=True, text=True)
    if page.returncode:
        problems.append((page.stdout or page.stderr).strip())

# Plugins the settings fragment pins to a commit must be installed at that commit.
fragment = os.path.join(REPO, "install", "settings-fragment.json")
for market, info in (json.load(open(fragment)).get("extraKnownMarketplaces", {}) if os.path.exists(fragment) else {}).items():
    for plugin in info["source"].get("plugins", []):
        sha, plugin_id = plugin["source"].get("sha"), f"{plugin['name']}@{market}"
        installed = PLUGINS.get(plugin_id, [{}])[0].get("gitCommitSha")
        if sha and installed != sha:
            problems.append(f"{plugin_id}: installed at {(installed or 'nothing')[:7]}, "
                            f"install/settings-fragment.json pins {sha[:7]}; run install.sh")

# The merge guard, which keeps the merge the developer's act: its hook is in the user settings for Bash, Monitor and MCP tools, refuses
# when it fails, and runs the copy install.sh made of this repo's version.
GUARD = os.path.join(REPO, "skills", "ask-team", "hooks", "merge-guard.py")
INSTALLED_GUARD = f"{HOME}/.claude/hooks/merge-guard.py"
guard_entries = [(entry.get("matcher") or "", hook) for entry in SETTINGS.get("hooks", {}).get("PreToolUse", [])
                 for hook in entry.get("hooks", []) if "merge-guard.py" in hook.get("command", "")]
if not guard_entries:
    problems.append("the merge guard's PreToolUse hook is missing from ~/.claude/settings.json; run install.sh")
def matches(matcher, tool):
    """Whether a hook matcher covers the tool, as Claude Code reads it: empty or * is every tool,
    a plain list is exact names, anything else an unanchored regular expression."""
    if matcher in ("", "*"):
        return True
    if not re.search(r"[^A-Za-z0-9_|, -]", matcher):
        return tool in {name.strip() for name in re.split(r"[|,]", matcher)}
    try:
        return bool(re.search(matcher, tool))
    except re.error:
        return False


for matcher, hook in guard_entries:
    missed = [tool for tool in ("Bash", "Monitor", "mcp__github__merge_pull_request") if not matches(matcher, tool)]
    if missed:
        problems.append(f"the merge guard's hook matcher {matcher!r} misses {', '.join(missed)}")
    if hook.get("onFailure") != "block":
        problems.append("the merge guard's hook lets a call through when it fails: set \"onFailure\": \"block\"")
if os.path.exists(GUARD) and (not os.path.exists(INSTALLED_GUARD)
                              or open(GUARD, "rb").read() != open(INSTALLED_GUARD, "rb").read()):
    problems.append("~/.claude/hooks/merge-guard.py is missing or differs from this repo's; run install.sh")

# The Claude Code version the workflow was last checked on. A difference is a note, not a problem:
# Claude Code still updates itself.
checked_version = os.path.join(REPO, "install", "claude-code-version.txt")
if os.path.exists(checked_version):
    wanted = open(checked_version).read().strip()
    try:
        running = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.split(" ")[0].strip()
    except OSError:
        running = ""
    if running != wanted:
        notes.append(f"Claude Code is {running or 'not found'}, the workflow was last checked on {wanted} "
                     "(install/claude-code-version.txt)")

print(f"{len(table)} skills checked")
for note in notes:
    print("NOTE", note)
for problem in problems:
    print("PROBLEM", problem)
sys.exit(1 if problems else 0)
