"""Reading the sources: the router (SKILL.md), the registry and the README's Install section.
Their tables are read by skills/ask-team/scripts/flow.py, which the checks share."""
import os
import re
import sys

from .config import ROLE_WORDS, ROOT

sys.path.insert(0, os.path.join(ROOT, 'skills', 'ask-team', 'scripts'))

import flow
from flow import SourceError, need


def section(text, title):
    body = flow.section(text, title)
    need(body is not None, f'SKILL.md has no "## {title}" section')
    return body.strip()


def sentences(text):
    text = ' '.join(text.split())
    return [sentence for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z`*])', text) if sentence]


def role_steps(sessions):
    """Each role Sessions names, with its steps: "architect per epic (8 to 10, with ...)" gives
    ('architect', ' per epic ', [8, 9, 10], ['with ...']). A part holding a command is not a step."""
    words = '|'.join(re.escape(word) for word in sorted(ROLE_WORDS, key=len, reverse=True))
    found = []
    for word, per, inside in re.findall(rf'\b({words})\b([^()]*)\(([^)]*)\)', ' '.join(sessions.split())):
        numbers, extra = [], []
        for part in (part.strip() for part in inside.split(',')):
            span = re.fullmatch(r'(?:steps? )?(?:and )?(\d+)(?: to (\d+))?', part)
            if span:
                numbers += range(int(span.group(1)), int(span.group(2) or span.group(1)) + 1)
            elif part and '`' not in part:
                extra.append(part)
        found.append((word, per, numbers, extra))
    return found


def read_router(paths):
    """The router's files, SKILL.md first, as one text without their frontmatter."""
    text = '\n'.join(re.sub(r'\A---\n.*?\n---\n', '', open(path, encoding='utf-8').read(), flags=re.S)
                     for path in paths)
    intro = text.split('## How to route')[0]
    never = [sentence for sentence in sentences(intro) if 'never runs' in sentence]
    need(never, 'SKILL.md no longer says the router never runs the step')

    items = re.findall(r'^\d+\. \*\*(.+?)\*\*\s*(.*)$', section(text, 'How to route'), re.M)
    need(len(items) >= 2, 'How to route should be a numbered list with bold lead-ins')
    answer = [rest for lead, rest in items if lead.lower().startswith('answer')]
    answer_with = re.match(r'with:\s*(.+?)\.(?:\s|$)', answer[0]) if answer else None
    need(answer_with, 'How to route has no "Answer with: ..." item')
    # "the step and why it is next, the exact command ..., and what ..." -> its parts.
    answer = [re.sub(r'\s*\([^)]*\)', '', part).strip()
              for part in re.split(r',\s*(?:and\s+)?', answer_with.group(1))]
    sizing = [rest for lead, rest in items if lead.lower().startswith('size')]
    need(sizing, 'How to route has no "Size the request" item')
    fork, fork_notes = [], []
    for sentence in sentences(sizing[0]):
        size = re.search(r'\*(\w+)\*', sentence)
        if size:
            fork.append((size.group(1).capitalize(), sentence))
        else:
            fork_notes.append(sentence)
    need(fork, 'Size the request names no sizes in *italics*')

    main_flow = section(text, 'Main flow')
    steps = flow.steps(text)
    need(list(steps) == list(range(1, len(steps) + 1)), 'Main flow steps should be numbered 1, 2, 3...')

    rules_text = '\n'.join(line for line in main_flow.splitlines() if not line.startswith('|'))
    epics = re.search(r'about (\d+) epics per roadmap', rules_text)
    most = re.search(r'never more than (\d+)', rules_text)
    need(epics and most, 'Main flow no longer states the epics-per-roadmap preference')

    # The rules beside the table, by paragraph: a bold lead names its own group, the rest are the gates.
    rule_groups, placeholders = {'Gates': []}, ''
    for paragraph in re.split(r'\n\s*\n|\n(?=\*\*)', rules_text.strip()):
        lead = re.match(r'\*\*([^*]+?)\.\*\*\s*', paragraph)
        if lead:
            rule_groups[lead.group(1)] = sentences(paragraph[lead.end():])
        elif paragraph.startswith('In these commands') and not placeholders:
            # The note on <epic>, <story> and the rest says what words in commands mean, not
            # a gate: the page lists it with the words.
            placeholders = ' '.join(paragraph.split())
        else:
            rule_groups['Gates'] += sentences(paragraph)

    # What each step leaves behind, from Step contracts: the card's short output line.
    contracts = flow.step_contracts(text)
    need(contracts, 'FLOW.md has no Step contracts tables')
    for key, _, makes in contracts[0]:
        if key in steps:
            steps[key]['makes'] = makes
    need(all(step.get('makes') for step in steps.values()), 'Step contracts should name what every step makes')

    sessions = section(text, 'Sessions')
    roles = {}
    for word, _, numbers, _ in role_steps(sessions):
        for number in numbers:
            roles[number] = ROLE_WORDS[word]
    need(set(roles.values()) == set(ROLE_WORDS.values()),
         f'Sessions no longer names the steps of every role: {", ".join(ROLE_WORDS)}')
    for number in steps:
        steps[number]['role'] = roles.get(number, 'you')

    per_epic = [number for number, step in steps.items() if step['qual'] == 'per epic']
    per_ticket = [number for number, step in steps.items() if step['qual'] == 'per ticket']
    need(per_epic and len(per_ticket) == 1,
         'Main flow should mark the epic steps "per epic" and the first ticket step "per ticket"')
    first, last, tick = min(per_epic), max(per_epic), per_ticket[0]
    need(last == max(steps) and first < tick < last,
         'The per-epic steps should close the flow and contain the per-ticket step')
    review = [number for number in range(tick, last) if steps[number]['role'] == 'review']
    need(review, 'No reviewer step inside the ticket loop')

    return dict(
        never=never[0], answer=answer, beats=[lead.rstrip('.') for lead, _ in items], fork=fork,
        fork_notes=fork_notes, steps=steps, epics=epics.group(1), most=most.group(1),
        project=[number for number in steps if number < first], lead=list(range(first, tick)),
        ticket=list(range(tick, last)), close=last, review=review[0],
        ways=[line[2:].strip() for line in section(text, 'Ways in').splitlines() if line.startswith('- ')],
        any_time=re.findall(r'`([^`]+)`(?: \(([^)]*)\))?', section(text, 'Any time')),
        gate_rules=sentences(rules_text), rule_groups=rule_groups, placeholders=placeholders, session_rules=sentences(sessions))


def read_registry(path, steps):
    workflow = flow.workflow_tables(open(path, encoding='utf-8').read())
    need(len(workflow) == 1, 'REGISTRY.md should have one table with a Does column')

    groups, kinds, sources = {}, {}, {}
    for row in workflow[0]:
        name, used, does = row['command'].strip('`'), row.get('used at', ''), row.get('does', '')
        need(does, f'REGISTRY.md: {name} has no Does')
        if used == 'outside the flow':
            # Registered only so the check knows it is wanted: the page is about the flow.
            continue
        key, tag = flow.used_at(row)
        if key is not None:
            need(key in steps, f'REGISTRY.md: {name} is used at step {key}, which the router does not have')
        else:
            for key, word in (('start', 'entry point'), ('in', 'way in'), ('any', 'any time')):
                if word in used:
                    tag = used.replace(word, '').strip(' ,;')
                    break
            else:
                key, tag = 'other', used
        groups.setdefault(key, []).append((name, tag, does))
        kinds[name] = row.get('visibility', '')
        sources[name] = row.get('source', '').strip('`')
    need('start' in groups, 'REGISTRY.md has no "entry point" skill')
    return groups, kinds, sources


def read_install(path):
    """The README's Install section: what it needs, the commands, and the paragraphs after them.

    Optional on purpose: when the section is missing or reshaped, the page drops the
    install commands and still builds, so rewording the README never fails the check."""
    try:
        text = open(path, encoding='utf-8').read()
    except OSError:
        return None
    install = re.search(r'^## Install\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    code = install and re.search(r'```\w*\n(.*?)```', install.group(1), re.S)
    if not code:
        return None
    prose = [' '.join(paragraph.split())
             for paragraph in re.sub(r'```.*?```', '', install.group(1), flags=re.S).split('\n\n')
             if paragraph.strip()]
    return dict(needs=prose[0] if prose else '', commands=code.group(1).strip().splitlines(),
                after=prose[1:])
