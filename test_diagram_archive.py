"""Read the composed portfolio, including the links that survive chapter redirects."""
from collections import Counter
import hashlib
import json
import re
import unittest
from xml.etree import ElementTree as ET

from diagram_archive import CASE_DRAWINGS
from editable_diagrams import editable_scene, interactive_scene


class DiagramArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Use the public compiler fixture without launching a lab or fetching model files.
        from test_visual_resume import Delivery
        Delivery.setUpClass()
        cls.addClassCleanup(Delivery.doClassCleanups)
        cls.stage = Delivery.stage
        cls.folder = cls.stage / 'figures'
        cls.archive = (cls.folder / 'sources.html').read_text(encoding='utf8')

    def check_drawing(self, root, source, *, interactive=False):
        data = json.loads(source.read_bytes())
        self.assertEqual((data['type'], data['version'], data['files']), ('excalidraw', 2, {}))
        items = data['elements']
        self.assertEqual(len(items), len({e['id'] for e in items}))
        self.assertFalse(any(e['type'] == 'image' or e['isDeleted'] for e in items))
        labels = [e['text'] for e in items if e['type'] == 'text']
        shown = [line.text for node in root.findall('.//{*}text')
                 for line in (list(node) or [node]) if (line.text or '').strip()]
        if interactive:
            start = labels.index(shown[0])
            self.assertEqual(labels[start:start+len(shown)], shown)
        else:
            self.assertEqual(labels, shown)
        arrows = [e for e in items if e['type'] == 'arrow']
        paths = root.findall('.//{*}path[@marker-end]')
        self.assertEqual(len(arrows), len(paths))
        for arrow, path in zip(arrows, paths):
            self.assertTrue(all(arrow['customData']['edge'].values()))
            self.assertEqual(arrow['endArrowhead'], 'arrow')
            self.assertEqual(arrow['points'][0], [0, 0])
            if path.get('data-composition-points'):
                expected = path.get('data-composition-points').split(';')
                self.assertEqual(len(expected), len(arrow['points']))
                for point, (dx, dy) in zip(expected, arrow['points']):
                    x, y = map(float, point.split(','))
                    self.assertAlmostEqual(x, arrow['x']+dx, delta=.002)
                    self.assertAlmostEqual(y, arrow['y']+dy, delta=.002)
        self.assertIn(f'href="{source.name}"', self.archive)

    def test_all_panels_are_individually_editable(self):
        total = 0
        for mapping in self.folder.glob('*-exports.json'):
            for row in json.loads(mapping.read_bytes()):
                source = self.folder / row['editable_file']
                with self.subTest(scene=source.name):
                    self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), row['editable_sha256'])
                    svg = self.folder / row['file']
                    self.assertEqual(source.stem, svg.stem)
                    self.assertIn(f'href="{svg.name}"', self.archive)
                    self.check_drawing(ET.parse(svg).getroot(), source)
                    total += 1
        self.assertEqual(total, 27)

    def test_interactive_routes_have_matching_native_sources(self):
        files = sorted(self.folder.glob('*.archify.html'))
        self.assertEqual(len(files), 10)
        for page in files:
            with self.subTest(page=page.name):
                html = page.read_text(encoding='utf8')
                spec = json.loads(page.with_suffix('.json').read_bytes())
                source = page.with_suffix('.excalidraw')
                self.assertIn(f'href="{source.name}"', html)
                self.assertEqual(source.read_bytes(),
                                 interactive_scene(html, page.name.split('.')[0], spec))
                self.check_drawing(ET.fromstring(re.search(r'<svg\b.*?</svg>', html, re.S)[0]),
                                   source, interactive=True)
                spec[next(k for k in ('connections', 'transitions', 'messages') if k in spec)][0]['to'] = 'changed'
                with self.assertRaisesRegex(ValueError, 'disagree'):
                    interactive_scene(html, 'changed', spec)

    def test_paths_from_cases_and_archive(self):
        for slug, section in CASE_DRAWINGS.items():
            page = (self.stage / 'projects' / f'{slug}.html').read_text(encoding='utf8')
            self.assertIn(f'href="../figures/sources.html#{section}"', page)
            self.assertIn(f'id="{section}"', self.archive)
        links = re.findall(r'href="([^"]+\.excalidraw)"', self.archive)
        self.assertEqual(len(links), len(set(links)))
        self.assertEqual({(self.folder / rel).resolve() for rel in links},
                         {p.resolve() for p in self.stage.rglob('*.excalidraw')})

    def test_static_exports_preserve_every_label_including_the_map(self):
        for base in (self.folder, self.stage):
            for svg in base.glob('*.svg'):
                if '-panel-' in svg.name:
                    continue
                with self.subTest(svg=svg.name):
                    scene = json.loads(svg.with_suffix('.excalidraw').read_bytes())
                    labels = Counter(e['text'] for e in scene['elements']
                                     if e['type'] == 'text' and not e['isDeleted'])
                    self.assertEqual(labels, Counter(''.join(e.itertext())
                                     for e in ET.parse(svg).findall('.//{*}text')))

    def test_unsupported_geometry_fails_instead_of_disappearing(self):
        svg = ET.fromstring('<svg viewBox="0 0 80 50"><path d="M 1 2 Q 4 3 5 4"/></svg>')
        with self.assertRaisesRegex(ValueError, 'Unsupported drawing'):
            editable_scene(svg, 'curve')
