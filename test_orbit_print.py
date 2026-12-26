"""Offline checks for the home map. Do not invoke the full site build."""
import ast
import itertools
import json
from pathlib import Path
import runpy
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
FILES = ROOT / 'showcase'
ORBIT = runpy.run_path(str(ROOT / 'scripts' / 'refresh-orbit.py'))
NS = '{http://www.w3.org/2000/svg}'


def home_projects():
    """Read only the literal identity fields in the six homepage entries."""
    tree = ast.parse((ROOT / 'visual_resume.py').read_text(encoding='utf8'))
    work = next(stmt.value for stmt in tree.body if isinstance(stmt, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'WORK' for t in stmt.targets))
    result = {}
    for item in work.elts:
        fields = {kw.arg: ast.literal_eval(kw.value) for kw in item.keywords
                  if kw.arg in {'key', 'brief', 'title'}}
        result[fields['key']] = (fields['title'], 'projects/' + fields['brief'] + '.html')
    return result


class OrbitPrintTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = ORBIT['source']()
        cls.svg = ET.parse(FILES / 'orbit.svg').getroot()
        cls.scene = json.loads((FILES / 'orbit.excalidraw').read_text(encoding='utf8'))
        cls.items = {item['id']: item for item in cls.scene['elements']}

    def test_rebuild_matches_both_files(self):
        for path, result in ORBIT['outputs']().items():
            self.assertEqual(result, path.read_text(encoding='utf8'), path.name)
        self.assertEqual(self.svg.get('viewBox'), '0 0 920 560')
        self.assertEqual(len(self.items), len(self.scene['elements']))
        positions = [item['index'] for item in self.items.values()]
        self.assertEqual(positions, sorted(set(positions)))

    def test_every_primary_project_has_a_case_link_and_one_true_skill_edge(self):
        projects = home_projects()
        self.assertEqual(len(projects), 6)
        self.assertEqual(projects, {p['id']: (p['title'], p['href']) for p in self.graph['planets']})
        self.assertEqual(len(self.svg.findall(NS+'a')), 6)
        self.assertEqual(len(self.svg.findall(NS+'g')), 3)
        for key, (name, route) in projects.items():
            link = self.svg.find(f"{NS}a[@href='{route}']")
            self.assertIsNotNone(link, key)
            self.assertEqual(link.find(f"{NS}text[@id='lbl-{key}']").text, name)
            item = self.items['lbl-'+key]
            self.assertEqual(item['link'], 'https://1235357.github.io/' + route)
            row = self.items['orbit-'+key]['y']
            stars = [s['id'] for s in self.graph['trinaryStars']
                     if abs(self.items[s['id']]['y'] - row) < 15]
            self.assertEqual(len(stars), 1)
            self.assertIn((stars[0], key), {(e['from'], e['to']) for e in self.graph['edges']})
        self.assertEqual(self.items['action-qwen-tool-call-controller']['text'], 'Check the calculation')

    def test_editable_text_matches_svg_and_stays_in_frame(self):
        labels = [item for item in self.items.values() if item['type'] == 'text']
        rendered = {node.get('id'): node.text for node in self.svg.iter(NS+'text')}
        self.assertEqual(rendered, {item['id']: item['text'] for item in labels})
        for item in labels:
            self.assertGreaterEqual(item['fontSize'], 28)
            for dimension, size, limit in [('x', 'width', 920), ('y', 'height', 560)]:
                self.assertGreaterEqual(item[dimension], 10, item['id'])
                self.assertLessEqual(item[dimension]+item[size], limit-10, item['id'])
        for a, b in itertools.combinations(labels, 2):
            self.assertTrue(a['x']+a['width'] <= b['x'] or b['x']+b['width'] <= a['x']
                            or a['y']+a['height'] <= b['y'] or b['y']+b['height'] <= a['y'],
                            (a['id'], b['id']))

    def test_no_runtime_or_remote_assets(self):
        ids = [node.get('id') for node in self.svg.iter() if node.get('id')]
        self.assertEqual(len(ids), len(set(ids)))
        for node in self.svg.iter():
            self.assertIn(node.tag.removeprefix(NS),
                          {'svg', 'title', 'desc', 'style', 'rect', 'ellipse', 'polyline', 'g', 'a', 'text'})
            if node.get('href'):
                self.assertRegex(node.get('href'), r'^projects/[a-z0-9-]+\.html$')
        self.assertNotRegex(self.svg.find(NS+'style').text, r'url\(|@import|animation|transition')
        self.assertEqual(self.scene['files'], {})


if __name__ == '__main__':
    unittest.main()
