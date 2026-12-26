"""Unit tests for Wave 9 Knowledge Universe data graph and static orbit illustrations."""
from __future__ import annotations

import json
import math
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import build_universe_graph as bug


ROOT = Path(__file__).resolve().parent
SHOWCASE = ROOT / 'showcase'
UNIVERSE_JS = SHOWCASE / 'universe-graph.js'
ORBIT_EXCALIDRAW = SHOWCASE / 'orbit.excalidraw'
ORBIT_SVG = SHOWCASE / 'orbit.svg'
EM_DASH = '\u2014'


def _circular_angle_diff(a: float, b: float) -> float:
    tau = 2.0 * math.pi
    diff = abs((a - b) % tau)
    return min(diff, tau - diff)


class UniverseGraphTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notes = bug.load_sky_index()
        cls.universe = bug.build_universe(cls.notes)
        cls.js_text = UNIVERSE_JS.read_text(encoding='utf8')
        cls.exported = json.loads(cls.js_text.split(' = ', 1)[1].strip().rstrip(';'))

    def test_case_study_artwork_matches_editable_labels(self):
        # The decorative orbit has a separate layout. Case diagrams preserve text order.
        for path in sorted([*SHOWCASE.glob("*.excalidraw"), *(ROOT / "figures").glob("*.excalidraw")]):
            if path == ORBIT_EXCALIDRAW:
                continue
            with self.subTest(figure=path.name):
                scene = json.loads(path.read_text(encoding="utf8"))
                labels = [e["text"] for e in scene["elements"]
                          if e["type"] == "text" and not e.get("isDeleted")]
                exported = ET.parse(path.with_suffix(".svg")).findall(".//{*}text")
                self.assertTrue(labels)
                self.assertEqual(labels, ["".join(node.itertext()) for node in exported])

    def test_universe_js_matches_builder_output(self):
        expected_js = bug.render_js(self.universe)
        self.assertEqual(self.js_text, expected_js, 'Regenerate showcase/universe-graph.js via build_universe_graph.py')
        self.assertEqual(self.exported['version'], 2)

    def test_sun_barycenter_and_counts(self):
        sun = self.exported['sun']
        self.assertEqual(sun['id'], 'sun')
        self.assertEqual(sun['key'], 'sun')
        self.assertEqual(sun['slug'], 'sun')
        self.assertEqual(sun['kind'], 'sun')
        self.assertEqual(sun['subject'], 'Trinary Core Barycenter · Applied AI & Frontend')
        self.assertIn('α', sun['summary'])
        self.assertIn('β', sun['summary'])
        self.assertIn('γ', sun['summary'])
        for key in ('c', 'e', 'd', 'v'):
            self.assertTrue(sun['cues'].get(key), f'Missing sun cue {key!r}')

        counts = self.exported['counts']
        self.assertEqual(counts['trinaryStars'], 3)
        self.assertEqual(counts['storylines'], 4)
        self.assertEqual(counts['planets'], 6)
        self.assertEqual(counts['satellites'], 14)
        self.assertEqual(counts['activeProjects'], 15)
        self.assertEqual(counts['totalProjects'], 16)
        self.assertEqual(counts['labs'], 3)
        self.assertEqual(counts['education'], 2)
        self.assertEqual(counts['notes'], 51)
        self.assertEqual(counts['edges'], len(self.exported['edges']))

    def test_trinary_stars_contract(self):
        stars = self.exported['trinaryStars']
        self.assertEqual(len(stars), 3)
        self.assertEqual([s['id'] for s in stars], ['star-agents', 'star-frontend', 'star-evidence'])
        self.assertEqual([s['symbol'] for s in stars], ['α', 'β', 'γ'])
        self.assertEqual([s['orbitRole'] for s in stars], ['inner-a', 'inner-b', 'outer-c'])
        self.assertAlmostEqual(sum(s['mass'] for s in stars), 1.0, places=6)

        by_id = {s['id']: s for s in stars}
        for sid, st in by_id.items():
            self.assertEqual(st['key'], sid)
            self.assertEqual(st['slug'], sid)
            self.assertEqual(st['kind'], 'star')
            for cue in ('c', 'e', 'd', 'v'):
                self.assertTrue(st['cues'].get(cue), f'{sid} missing cue {cue}')
            for n in st['notes']:
                self.assertGreaterEqual(n, 1)
                self.assertLessEqual(n, len(self.notes))

        agents_cues = ' '.join(by_id['star-agents']['cues'].values())
        for token in ('Agent Continue v6.7.0', 'WeFlow-Harness', '125B MoE', 'Qwen Controller'):
            self.assertIn(token, agents_cues)

        frontend_cues = ' '.join(by_id['star-frontend']['cues'].values())
        for token in ('Spartina Studio PRs #97-#99', 'Artisk Inc.', 'CS 381 PDF Inspector'):
            self.assertIn(token, frontend_cues)

        evidence_cues = ' '.join(by_id['star-evidence']['cues'].values())
        for token in ('48-query RAG eval', 'arXiv:2607.29401v3', '57-entry Zebra register'):
            self.assertIn(token, evidence_cues)
        self.assertEqual(by_id['star-evidence'].get('secondaryClusters'), ['research'])

    def test_storylines_contract_and_step_ids(self):
        storylines = self.exported['storylines']
        self.assertEqual(len(storylines), 4)
        self.assertEqual(
            [s['id'] for s in storylines],
            ['story-cross-os', 'story-grounded-rag', 'story-3d-ui', 'story-local-models'],
        )
        valid_ids = (
            {p['key'] for p in self.exported['planets']}
            | {s['slug'] for s in self.exported['satellites']}
            | {st['id'] for st in self.exported['trinaryStars']}
            | {'sun'}
        )
        expected_step_keys = {'id', 'badge', 'label', 'edgeLabel'}
        for story in storylines:
            with self.subTest(storyline=story['id']):
                self.assertTrue(story['shortTitle'])
                self.assertTrue(story['title'])
                self.assertTrue(story['caption'])
                steps = story['steps']
                self.assertEqual(len(steps), 5)
                self.assertEqual([st['badge'] for st in steps], ['1', '2', '3', '4', '5'])
                for st in steps:
                    self.assertEqual(set(st.keys()), expected_step_keys)
                    self.assertIn(st['id'], valid_ids)

    def test_planets_spacing_and_v6_release_note(self):
        planets = self.exported['planets']
        self.assertEqual(len(planets), 6)
        self.assertEqual(
            [p['key'] for p in planets],
            ['agent-continue', 'weflow-harness', 'spartina-studio', 'nvidia-rag', 'osef-video', 'forge-docs'],
        )
        labels = [planet['liveLabel'] for planet in planets if planet.get('liveUrl')]
        self.assertEqual(len(set(labels)), 5)
        self.assertIn('Switch chats in WeFlow', labels)
        self.assertEqual(planets[1]['liveUrl'], 'https://1235357.github.io/weflow-harness/lab/index.html?stage=chats#stage-switcher')
        self.assertIn('Read the preprint', labels)
        radii = [p['orbitR'] for p in planets]
        self.assertEqual(radii, [0.45, 0.59, 0.73, 0.87, 1.01, 1.14])
        for inner, outer in zip(radii, radii[1:]):
            self.assertGreaterEqual(outer - inner, 0.125 - 1e-9, f'Planet radial gap too narrow: {inner} -> {outer}')
        for p in planets:
            self.assertGreaterEqual(p['radius'], 0.054)
            self.assertLessEqual(p['radius'], 0.065)

        ac = planets[0]
        self.assertIn('v6.7.0', ac['cues']['v'])
        self.assertIn('v6.3.0 scheduler runs 8 chats', ac['cues']['v'])
        self.assertNotIn('v5.9.1', ac['cues']['v'])

    def test_satellites_tight_hill_spheres_and_spacing(self):
        satellites = self.exported['satellites']
        self.assertEqual(len(satellites), 14)

        planetary = [s for s in satellites if s['parent'] != 'sun']
        edu = [s for s in satellites if s['parent'] == 'sun']
        self.assertEqual(len(planetary), 12)
        self.assertEqual({s['id'] for s in edu}, {'edu-nu', 'edu-wku'})

        by_parent: dict[str, list[dict]] = {}
        for s in planetary:
            self.assertGreaterEqual(s['moonOrbitR'], 0.076)
            self.assertLessEqual(s['moonOrbitR'], 0.095)
            by_parent.setdefault(s['parent'], []).append(s)

        for parent, moons in by_parent.items():
            if len(moons) < 2:
                continue
            min_expected = (2.0 * math.pi / len(moons)) * 0.85
            for i in range(len(moons)):
                for j in range(i + 1, len(moons)):
                    sep = _circular_angle_diff(moons[i]['moonPhase'], moons[j]['moonPhase'])
                    self.assertGreaterEqual(
                        sep,
                        min_expected,
                        f'Sibling moons on {parent} too close: {moons[i]["id"]} vs {moons[j]["id"]} ({sep:.2f} rad)',
                    )

        for s in edu:
            self.assertAlmostEqual(s['moonOrbitR'], 1.21, places=6)
        self.assertGreaterEqual(_circular_angle_diff(edu[0]['moonPhase'], edu[1]['moonPhase']), 3.0)

        by_slug = {s['slug']: s for s in satellites}
        self.assertEqual(by_slug['lab-inspector']['title'], 'WebGPU PDF Lab')
        self.assertEqual(by_slug['lab-inspector']['href'], 'browser-rag/inspector.html')

        clusters = self.exported['clusters']
        self.assertEqual(clusters['agents']['label'], 'Agents & Runtime')
        self.assertEqual(clusters['frontend']['label'], 'Frontend & 3D')
        self.assertEqual(clusters['rag']['label'], 'RAG & Triage')
        self.assertEqual(clusters['research']['label'], 'Video & Research')

    def test_part_belts_and_edges_and_archive(self):
        belts = self.exported['partBelts']
        expected_belt_r = {
            'Browser and email agents': 0.520,
            'Memory and permissions': 0.660,
            'Running models locally': 0.800,
            'Reading financial reports': 0.940,
            'Video, data and writing': 1.075,
            'Support and review': 1.205,
        }
        self.assertEqual({k: v['orbitR'] for k, v in belts.items()}, expected_belt_r)

        edges = self.exported['edges']
        self.assertGreaterEqual(len(edges), 30)
        pairs = {(e['from'], e['to']) for e in edges}
        required_core_edges = {
            ('star-agents', 'agent-continue'),
            ('star-agents', 'weflow-harness'),
            ('star-frontend', 'spartina-studio'),
            ('star-frontend', 'nvidia-rag'),
            ('star-evidence', 'nvidia-rag'),
            ('star-evidence', 'osef-video'),
            ('star-evidence', 'forge-docs'),
        }
        self.assertTrue(required_core_edges.issubset(pairs), f'Missing core star edges: {required_core_edges - pairs}')

        self.assertEqual(len(self.exported['orbitOrder']), 15)
        self.assertIn('wku-ecommerce-agent', self.exported['archived'])
        self.assertNotIn('wku-ecommerce-agent', self.exported['orbitOrder'])

    def test_static_orbit_excalidraw_and_svg(self):
        scene = json.loads(ORBIT_EXCALIDRAW.read_text(encoding='utf8'))
        self.assertEqual(scene['type'], 'excalidraw')
        self.assertEqual(scene['version'], 2)
        elems = scene['elements']
        ids = [e['id'] for e in elems]
        self.assertEqual(len(ids), len(set(ids)), 'Duplicate element IDs in showcase/orbit.excalidraw')
        id_set = set(ids)
        for required_id in (
            'sun-barycenter',
            'star-agents',
            'star-frontend',
            'star-evidence',
            'orbit-agent-continue',
            'orbit-forge-docs',
            'story-hop-1',
            'story-badge-1',
            'story-badge-5',
        ):
            self.assertIn(required_id, id_set, f'Missing {required_id} in orbit.excalidraw')

        svg_raw = ORBIT_SVG.read_text(encoding='utf8')
        self.assertIn('svg-source:excalidraw', svg_raw)
        root = ET.fromstring(svg_raw)
        self.assertEqual(root.attrib.get('viewBox'), '0 0 920 560')
        for marker in ('α', 'β', 'γ', 'TRINARY CORE', 'STORYLINE', 'Agent Continue', 'Forge × Zebra'):
            self.assertIn(marker, svg_raw)

    def test_zero_em_dashes_and_forbidden_tokens_across_owned_files(self):
        owned = (
            ROOT / 'build_universe_graph.py',
            UNIVERSE_JS,
            ORBIT_EXCALIDRAW,
            ORBIT_SVG,
            ROOT / 'test_universe_graph.py',
        )
        for path in owned:
            text = path.read_text(encoding='utf8')
            with self.subTest(file=path.name):
                self.assertNotIn(EM_DASH, text, f'Em-dash found in {path.name}')
                for forbidden in bug.FORBIDDEN_SUBSTRINGS:
                    self.assertNotIn(forbidden, text, f'Forbidden token found in {path.name}')


if __name__ == '__main__':
    unittest.main()
