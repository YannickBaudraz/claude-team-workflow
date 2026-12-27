#!/usr/bin/env python3
"""Check a comparison of designs in headless Chrome, then serve it to the user.

    python3 serve.py <prototype folder>            # check, print the URLs, serve until stopped
    python3 serve.py <prototype folder> --check    # check only, after a change to the designs

The folder holds designs.json, as the first comment of compare.html describes it, and the
designs' own pages. compare.html and switcher.js are served from beside this script, and the bar
is added to every design's page on the way out, so there is nothing to copy or to load.

It serves nothing and exits 1 when the user could not compare: designs.json is incomplete, a page
does not open, a script fails, an image is missing, the bar is absent or leads to the wrong page,
a link is dead, no other page of its design leads to a page, or no control of a page responds.
It does not judge the designs. Chrome must run outside the Claude Code sandbox; CHROME sets its path."""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urljoin, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
OWN = {'/compare.html': 'text/html', '/switcher.js': 'text/javascript'}

# Put first in a page's <head> while checking, so it hears an error from any script after it. Once
# the page has loaded, it reads the bar, the links and the images, then clicks every control and
# watches for a change. Navigation is recorded and stopped, so the page stays to be read.
PROBE = """<script>
if (window.top === window) {
const errors = [], reached = new Set();
// Chrome reports a resize it carries over to the next frame as an error; nothing failed.
addEventListener('error', e => String(e.message).startsWith('ResizeObserver loop') || errors.push(e.target?.tagName ? 'cannot load ' + (e.target.src || e.target.href) : String(e.message)), true);
addEventListener('unhandledrejection', e => errors.push('unhandled rejection: ' + e.reason));
addEventListener('load', () => setTimeout(async () => {
  const settle = ms => new Promise(done => setTimeout(done, ms));
  let changes = 0;
  for (const name of ['alert', 'confirm', 'prompt', 'open', 'print']) window[name] = () => { changes++; return null; };
  navigation.addEventListener('navigate', e => {
    if (e.destination.sameDocument || !e.cancelable) return;
    e.preventDefault(); reached.add(e.destination.url);
  });
  addEventListener('submit', e => e.preventDefault());
  const report = {bar: null, next: null, links: {}, controls: 0, responding: 0};
  const bar = [...document.body.children].map(el => el.shadowRoot).find(root => root?.querySelector('[aria-label="Designs"]'));
  if (bar) {
    report.bar = bar.querySelector('span').textContent;
    bar.querySelector('[aria-label="Next design"]').click(); await settle(50);
    report.next = [...reached][0] ?? null; reached.clear();
  }
  report.images = [...document.images].filter(i => i.loading !== 'lazy' && i.complete && !i.naturalWidth).map(i => i.src);
  for (const a of document.querySelectorAll('a[href]')) {
    const url = new URL(a.href, location);
    if (url.origin !== location.origin || url.pathname + url.search === location.pathname + location.search) continue;
    url.hash = ''; report.links[url.href] ??= (await fetch(url)).status;
  }
  new MutationObserver(() => changes++).observe(document, {subtree: true, childList: true, attributes: true, characterData: true});
  const controls = [...document.querySelectorAll('button, summary, [role=button], [role=tab], a[href="#"], a:not([href])')].filter(el => !el.disabled);
  report.controls = controls.length;
  for (const el of controls.slice(0, 80)) {
    const before = changes + reached.size;
    el.click(); await settle(30);
    if (changes + reached.size > before) report.responding++;
  }
  report.reached = [...reached]; report.errors = errors;
  document.documentElement.append(Object.assign(document.createElement('pre'), {id: 'comparison-report', textContent: JSON.stringify(report)}));
}, 1000));
}
</script>"""


def chrome():
    named = os.environ.get('CHROME')
    if named:
        return named
    for name in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'):
        found = shutil.which(name)
        if found:
            return found
    return '/opt/google/chrome/chrome' if os.path.isfile('/opt/google/chrome/chrome') else None


def server(folder, port=0, probe=False):
    """The folder over HTTP, with the bar in every page and, for the check, the probe."""
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=folder, **kwargs)

        def log_message(self, *args):
            pass

        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()

        def do_GET(self):
            path = unquote(urlsplit(self.path).path)
            if path == '/':
                self.send_response(302)
                self.send_header('Location', '/compare.html')
                return self.end_headers()
            file = os.path.join(HERE, path[1:]) if path in OWN else self.translate_path(self.path)
            if os.path.isdir(file) and path.endswith('/'):
                file = os.path.join(file, 'index.html')
            if path not in OWN and not (file.endswith(('.html', '.htm')) and os.path.isfile(file)):
                return super().do_GET()
            with open(file, encoding='utf-8') as source:
                text = source.read()
            if path not in OWN and 'switcher.js"' not in text:
                text += '\n<script src="/switcher.js"></script>\n'
            if probe and path != '/switcher.js':
                head = re.search(r'<head[^>]*>|<html[^>]*>|<!doctype[^>]*>', text, re.I)
                at = head.end() if head else 0
                text = text[:at] + PROBE + text[at:]
            body = text.encode()
            self.send_response(200)
            self.send_header('Content-Type', OWN.get(path, 'text/html') + '; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


def incomplete(data):
    """What designs.json lacks, before any page is opened."""
    problems = [] if data.get('title') else ['designs.json has no title']
    designs, references = data.get('designs', []), data.get('references', [])
    if not designs and not references:
        problems.append('designs.json lists neither designs nor references')
    for at, design in enumerate(designs, 1):
        name = design.get('name') or f'design {at}'
        problems += [f'{name}: no {key} in designs.json' for key in ('name', 'idea', 'screens') if not design.get(key)]
        problems += [f'{name}: a screen lacks its name or url in designs.json'
                     for screen in design.get('screens', []) if not (screen.get('name') and screen.get('url'))]
    if not problems:
        screens = [[screen['name'] for screen in design['screens']] for design in designs]
        if any(names != screens[0] for names in screens):
            problems.append('the designs do not list the same screens in the same order')
        names = [design['name'] for design in designs]
        if len(set(names)) < len(names):
            problems.append('two designs have the same name')
    problems += [f'reference {at}: no {key} in designs.json' for at, reference in enumerate(references, 1)
                 for key in ('name', 'image') if not reference.get(key)]
    return problems


def look(browser, url):
    """What the probe saw on one page, or None when the page never finished."""
    profile = tempfile.mkdtemp(prefix='comparison-')
    try:
        dom = subprocess.run([browser, '--headless=new', '--no-sandbox', '--disable-gpu', f'--user-data-dir={profile}',
                              '--window-size=1440,900', '--virtual-time-budget=20000', '--dump-dom', url],
                             capture_output=True, text=True, timeout=90).stdout
    except subprocess.TimeoutExpired:
        return None
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    found = re.search(r'<pre id="comparison-report">(.*?)</pre>', dom, re.S)
    return json.loads(html.unescape(found.group(1))) if found else None


def check(folder, browser):
    """Every reason the user could not compare the designs, one line each."""
    try:
        with open(os.path.join(folder, 'designs.json'), encoding='utf-8') as source:
            data = json.load(source)
    except (OSError, ValueError) as error:
        return [f'designs.json cannot be read: {error}']
    problems = incomplete(data)
    if problems:
        return problems
    designs = data.get('designs', [])
    checked = server(folder, probe=True)
    threading.Thread(target=checked.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{checked.server_port}/'
    pages = [(design, n, urljoin(base, screen['url'])) for design in designs for n, screen in enumerate(design['screens'])]
    views = [base + 'compare.html#view=' + view for view, shown in (('compare', designs), ('references', data.get('references'))) if shown]
    try:
        with ThreadPoolExecutor(4) as pool:
            seen = dict(zip([page[2] for page in pages] + views,
                            pool.map(lambda url: look(browser, url), [page[2] for page in pages] + views)))
    finally:
        checked.shutdown()
        checked.server_close()

    for view in views:
        if not seen[view]:
            problems.append('the comparison page does not open')
        else:
            problems += [f'the comparison page: {what}' for what in seen[view]['errors']]
    for at, design in enumerate(designs):
        urls = [urljoin(base, screen['url']) for screen in design['screens']]
        leads = {url: set(seen[url]['links']) | set(seen[url]['reached']) if seen[url] else set() for url in urls}
        for n, url in enumerate(urls):
            name, page = f'{design["name"]}, {design["screens"][n]["name"]}', seen[url]
            if not page:
                problems.append(f'{name}: {design["screens"][n]["url"]} does not open')
                continue
            problems += [f'{name}: {what}' for what in page['errors']]
            problems += [f'{name}: cannot show {image}' for image in page['images'] if 'cannot load ' + image not in page['errors']]
            problems += [f'{name}: dead link to {urlsplit(link).path}' for link, status in page['links'].items() if status != 200]
            alone, after = len(designs) == 1, design['screens'][(n + 1) % len(urls)]
            following = urljoin(base, after['url'] if alone else designs[(at + 1) % len(designs)]['screens'][n]['url'])
            if page['bar'] != (design['screens'][n]['name'] if alone else design['name']):
                problems.append(f'{name}: the bar is missing or names another design')
            elif following != url and page['next'] != following:
                problems.append(f'{name}: the bar does not lead to {urlsplit(following).path}')
            if page['controls'] and not page['responding']:
                problems.append(f'{name}: none of its {page["controls"]} buttons and controls responds')
            # A state is its page with another query: the page needs a way in, each state does not.
            others = [other for other in urls if urlsplit(other).path != urlsplit(url).path]
            if others and not any(urlsplit(link).path == urlsplit(url).path for other in others for link in leads[other]):
                problems.append(f'{name}: no other page of this design leads to it')
    return list(dict.fromkeys(problems))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('folder', help='the prototype folder that holds designs.json')
    ap.add_argument('--check', action='store_true', help='check only, and serve nothing')
    ap.add_argument('--port', type=int, default=0, help='the port to serve on (any free one)')
    a = ap.parse_args()
    browser = chrome()
    if not browser:
        print('comparison: no Chrome found, so nothing was checked. CHROME sets its path.')
        return 2
    folder = os.path.abspath(a.folder)
    problems = check(folder, browser)
    if problems:
        print('comparison: not ready to show')
        print('\n'.join('- ' + problem for problem in problems))
        return 1
    print('comparison: ready to show', flush=True)
    if a.check:
        return 0
    with open(os.path.join(folder, 'designs.json'), encoding='utf-8') as source:
        designs = json.load(source).get('designs', [])
    shown = server(folder, a.port)
    base = f'http://localhost:{shown.server_port}/'
    if designs:
        print('live, with the bar: ' + urljoin(base, designs[0]['screens'][0]['url']))
    print(('side by side: ' if len(designs) > 1 else 'all screens: ' if designs else 'references: ') + base + 'compare.html', flush=True)
    try:
        shown.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == '__main__':
    sys.exit(main())
