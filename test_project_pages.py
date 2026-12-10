"""Contracts for canonical resume deep-link project pages, singular Sunlit Paper theme, and collision-free SVGs."""
import base64
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

import build
from project_pages import PROJECT_BRIEFS
from resume_case_studies import RESUME_CASE_STUDIES
from site_typography_assets import TYPOGRAPHY_FILES

ROOT = Path(__file__).resolve().parent
SVG_NS = {'svg': 'http://www.w3.org/2000/svg'}
PRIVACY_LEAK_RE = re.compile(
    r'192\.168\.\d+|10\.33\.\d+|c3dgx\d*|/(?:data|home|opt)/[A-Za-z0-9._-]+|EasyConnect'
)


def _overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


class ProjectPagesAndDiagramsTest(unittest.TestCase):
    def test_all_seven_canonical_project_brief_pages_build_cleanly(self):
        build.build()
        dist = ROOT / 'dist'
        self.assertEqual(len(PROJECT_BRIEFS), 7)
        for brief in PROJECT_BRIEFS:
            rel = f'projects/{brief["slug"]}.html'
            path = dist / rel
            with self.subTest(page=rel):
                self.assertTrue(path.is_file(), f'Missing {rel}')
                html = path.read_text(encoding='utf-8')
                self.assertIn('<meta name="color-scheme" content="light">', html)
                self.assertIn('<meta name="theme-color" content="#f5f1e8">', html)
                self.assertNotIn('data-accent-pick', html)
                self.assertNotIn('data-theme-toggle', html)
                self.assertNotIn('\u2197', html)
                self.assertIsNone(PRIVACY_LEAK_RE.search(html), f'Privacy leak in {rel}')
                self.assertIn(f'src="../figures/{brief["figure"]["stem"]}.svg"', html)
                self.assertIn(f'href="../figures/{brief["figure"]["stem"]}.drawio"', html)
                self.assertIn('class="gz-brand-mark"', html)
                self.assertIn('class="gz-stats"', html)

        resume_routes = {
            'artisk-agent-product': '571 edges',
            'browser-rag-evidence-inspector': 'Eight new lifecycle and ownership cases',
            'cs496-support-evidence-gate': 'If a known prerequisite fails',
            'llava-gi': 'Lareina2441',
            'newspulse-cs310': 'walk-forward backtest',
            'qwen-tool-call-controller': '7 / 7',
            'wku-ecommerce-agent': 'planned forecast evaluation',
            'wku-overseas-lead-qualification': 'weighted proof-of-concept scorecard',
        }
        self.assertEqual(set(resume_routes), {case['slug'] for case in RESUME_CASE_STUDIES})
        for slug, evidence_text in resume_routes.items():
            with self.subTest(resume_page=slug):
                html = (dist / 'projects' / f'{slug}.html').read_text(encoding='utf-8')
                self.assertIn('id="brief-title"', html)
                self.assertIn(evidence_text, html)
                self.assertIn('aria-label="Scope and attribution"', html)
                self.assertIn('class="gz-brand-mark"', html)
                self.assertIsNone(PRIVACY_LEAK_RE.search(html))

        zebra_html = (dist / 'projects' / 'zebra-techdocs.html').read_text(encoding='utf-8')
        self.assertIn('id="cs496-precondition-gate"', zebra_html)
        debate_html = (dist / 'projects' / 'debate-engine.html').read_text(encoding='utf-8')
        self.assertIn('id="reviewreceipt-blind"', debate_html)
        home_html = (dist / 'index.html').read_text(encoding='utf-8')
        self.assertIn('class="gz-brand-mark"', home_html)
        self.assertIn('class="gz-stats"', home_html)
        self.assertIn('class="gz-art-banner"', home_html)
        self.assertNotIn('data-accent-pick', home_html)
        self.assertNotIn('appearance-controls', home_html)

    def test_project_and_showcase_svgs_embed_manrope_with_zero_pill_overlaps(self):
        expected_font = (ROOT / 'assets' / 'typography' / 'Manrope-Variable.ttf').read_bytes()
        expected_ofl = (ROOT / 'assets' / 'typography' / 'Manrope-OFL.txt').read_text(encoding='utf-8')
        pin = TYPOGRAPHY_FILES['Manrope-Variable.ttf']

        stems = (
            'weflow-harness-architecture',
            'osef-evidence-fusion',
            'heterogeneous-inference-control-plane',
            'debate-engine-architecture',
            'agent-continue-system-architecture',
            'agent-continue-transport-recovery',
            'forge-docs-workflow',
        )
        for stem in stems:
            with self.subTest(figure=stem):
                drawio_path = ROOT / 'figures' / f'{stem}.drawio'
                svg_path = ROOT / 'figures' / f'{stem}.svg'
                ET.fromstring(drawio_path.read_text(encoding='utf-8'))
                svg_text = svg_path.read_text(encoding='utf-8')
                self.assertNotIn('&amp;amp;', svg_text, f'Double-escaped entity in {stem}.svg')
                self.assertNotIn('\u2197', svg_text)
                self.assertIsNone(PRIVACY_LEAK_RE.search(svg_text), f'Privacy leak in {stem}.svg')
                root = ET.fromstring(svg_text)
                self.assertIn('data:font/ttf;base64,', svg_text)
                b64 = svg_text.split('data:font/ttf;base64,', 1)[1].split('"', 1)[0]
                font_bytes = base64.b64decode(b64)
                self.assertEqual(len(font_bytes), pin['bytes'])
                self.assertEqual(font_bytes, expected_font)
                meta = root.find('{http://www.w3.org/2000/svg}metadata[@id="manrope-font-license"]')
                self.assertIsNotNone(meta)
                self.assertEqual(''.join(meta.itertext()), expected_ofl)

                boxes = []
                pills = []
                for g in root.findall('svg:g', SVG_NS):
                    dv = g.attrib.get('data-vertex', '')
                    de = g.attrib.get('data-edge', '')
                    if dv and not dv.startswith(('lane', 'hdr', 'ftr')) and dv not in ('panel', 'tiers', 'legend', 'title'):
                        rect = g.find('svg:rect', SVG_NS)
                        if rect is not None and rect.attrib.get('fill') != 'none':
                            x, y = float(rect.attrib['x']), float(rect.attrib['y'])
                            w, h = float(rect.attrib['width']), float(rect.attrib['height'])
                            boxes.append((dv, (x, y, x + w, y + h)))
                    if de:
                        rect = g.find('svg:rect', SVG_NS)
                        if rect is not None:
                            x, y = float(rect.attrib['x']), float(rect.attrib['y'])
                            w, h = float(rect.attrib['width']), float(rect.attrib['height'])
                            pills.append((de, (x, y, x + w, y + h)))

                for p_name, p_box in pills:
                    for b_name, b_box in boxes:
                        self.assertFalse(_overlap(p_box, b_box), f'{stem}: pill {p_name} overlaps node {b_name}')
                for i in range(len(pills)):
                    for j in range(i + 1, len(pills)):
                        self.assertFalse(_overlap(pills[i][1], pills[j][1]), f'{stem}: pill {pills[i][0]} overlaps {pills[j][0]}')


if __name__ == '__main__':
    unittest.main()
