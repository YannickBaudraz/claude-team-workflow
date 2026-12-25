"""The comparison /ui-design shows the user: its check, and the bar it adds to every design.

Each case writes a small prototype folder, breaks one thing in it, and reads what the check says.

Run: python3 -m unittest discover tests/comparison
Chrome must run outside the Claude Code sandbox; CHROME sets its path. With no Chrome found,
the tests are skipped, unless REQUIRE_BROWSER is set, as CI sets it.
"""
import importlib.util
import json
import os
import shutil
import tempfile
import threading
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPEC = importlib.util.spec_from_file_location('serve', os.path.join(ROOT, 'skills/ui-design/comparison/serve.py'))
serve = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(serve)

LIST = """<!doctype html><html lang="en"><title>List</title><a href="item.html">Item</a>
<button onclick="this.textContent = 'Sorted'">Sort</button><button>Still</button></html>"""
ITEM = '<!doctype html><html lang="en"><title>Item</title><a href="list.html">Back</a></html>'
PIXEL = '<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"><rect width="8" height="8"/></svg>'


class Comparison(unittest.TestCase):
    def setUp(self):
        self.browser = serve.chrome()
        if not self.browser:
            if os.environ.get('REQUIRE_BROWSER'):
                self.fail('No Chrome found: set CHROME to its path')
            self.skipTest('No Chrome found: set CHROME to run this test')
        self.folder = tempfile.mkdtemp(prefix='comparison-test-')
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.data = {'title': 'Two layouts', 'references': [{'name': 'One', 'image': 'one.svg'}], 'designs': [
            {'name': name, 'idea': 'An idea.', 'screens': [{'name': 'List', 'url': f'{key}/list.html'}, {'name': 'Item', 'url': f'{key}/item.html'}]}
            for key, name in (('a', 'A. First'), ('b', 'B. Second'))]}
        self.write('one.svg', PIXEL)
        for key in 'ab':
            self.write(f'{key}/list.html', LIST)
            self.write(f'{key}/item.html', ITEM)

    def write(self, path, text):
        path = os.path.join(self.folder, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as file:
            file.write(text)

    def check(self):
        self.write('designs.json', json.dumps(self.data))
        return serve.check(self.folder, self.browser)

    def test_a_whole_comparison_passes(self):
        self.assertEqual(self.check(), [])

    def test_references_alone_pass(self):
        del self.data['designs']
        self.assertEqual(self.check(), [])

    def test_a_missing_page_is_named(self):
        os.remove(os.path.join(self.folder, 'b/item.html'))
        problems = self.check()
        self.assertIn('B. Second, Item: b/item.html does not open', problems)
        self.assertIn('B. Second, List: dead link to /b/item.html', problems)

    def test_screens_that_no_link_joins_are_named(self):
        self.write('a/list.html', LIST.replace('href="item.html"', 'href="#"'))
        self.assertEqual(self.check(), ['A. First, Item: no other page of this design leads to it'])

    def test_a_script_that_navigates_counts_as_a_link(self):
        self.write('a/list.html', LIST.replace('<a href="item.html">Item</a>', '<button onclick="location.href=\'item.html\'">Item</button>'))
        self.assertEqual(self.check(), [])

    def test_a_page_where_nothing_responds_is_named(self):
        self.write('a/list.html', LIST.replace(' onclick="this.textContent = \'Sorted\'"', ''))
        self.assertEqual(self.check(), ['A. First, List: none of its 2 buttons and controls responds'])

    def test_a_script_error_is_named(self):
        self.write('a/item.html', ITEM.replace('<title>', '<script>missing()</script><title>'))
        problems = self.check()
        self.assertEqual(len(problems), 1, problems)
        self.assertIn('missing is not defined', problems[0])

    def test_a_missing_reference_image_is_named(self):
        os.remove(os.path.join(self.folder, 'one.svg'))
        problems = self.check()
        self.assertEqual(len(problems), 1, problems)
        self.assertTrue(problems[0].startswith('the comparison page: cannot load'))

    def test_a_page_that_removes_the_bar_is_named(self):
        self.write('a/item.html', ITEM.replace('</html>', "<script>setInterval(() => document.querySelectorAll('body > div').forEach(el => el.remove()), 5)</script></html>"))
        self.assertEqual(self.check(), ['A. First, Item: the bar is missing or names another design'])

    def test_a_finished_design_passes_with_its_states(self):
        self.data['designs'].pop()
        self.data['designs'][0]['screens'].insert(1, {'name': 'List, empty', 'url': 'a/list.html?state=empty'})
        self.assertEqual(self.check(), [])

    def test_designs_with_different_screens_are_refused(self):
        self.data['designs'][1]['screens'].pop()
        self.assertEqual(self.check(), ['the designs do not list the same screens in the same order'])

    def test_the_served_page_has_the_bar_and_not_the_probe(self):
        self.write('designs.json', json.dumps(self.data))
        shown = serve.server(self.folder)
        self.addCleanup(shown.server_close)
        self.addCleanup(shown.shutdown)
        threading.Thread(target=shown.serve_forever, daemon=True).start()
        with urllib.request.urlopen(f'http://127.0.0.1:{shown.server_port}/a/list.html') as page:
            text = page.read().decode()
        self.assertIn('/switcher.js', text)
        self.assertNotIn('comparison-report', text)


if __name__ == '__main__':
    unittest.main()
