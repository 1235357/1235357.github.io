"""Contract tests for the Agent Continue showcase routes, diagrams, and dark/light CSS."""
import base64
import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import build
from site_typography_assets import TYPOGRAPHY_FILES

ROOT = Path(__file__).resolve().parent


class AgentContinueShowcaseTest(unittest.TestCase):
    def test_dist_builds_showcase_portal_privacy_and_interactive_figures(self):
        build.build()
        dist = ROOT / 'dist'
        for rel in (
            'agent-continue.html',
            'agent-continue/index.html',
            'agent-continue/privacy.html',
            'figures/agent-continue-architecture.drawio',
            'figures/agent-continue-architecture.svg',
            'figures/agent-continue-architecture.html',
            'figures/forge-docs-workflow.drawio',
            'figures/forge-docs-workflow.svg',
            'figures/forge-docs-workflow.html',
        ):
            self.assertTrue((dist / rel).is_file(), f'Missing built deliverable: {rel}')

        showcase = (dist / 'agent-continue.html').read_text(encoding='utf-8')
        portal = (dist / 'agent-continue' / 'index.html').read_text(encoding='utf-8')
        privacy = (dist / 'agent-continue' / 'privacy.html').read_text(encoding='utf-8')
        home = (dist / 'index.html').read_text(encoding='utf-8')

        for page_name, html in (('showcase', showcase), ('portal', portal), ('privacy', privacy), ('index', home)):
            with self.subTest(page=page_name):
                self.assertNotIn('\u2197', html, 'Manrope lacks U+2197 northeast arrow')
                self.assertIn('data-theme-toggle', html)
                self.assertIn('data-accent-pick="cobalt"', html)

        self.assertIn('id="agent-continue"', home)
        self.assertIn('data-demo-src="figures/agent-continue-architecture.html?theme=light&amp;embed=1"', home)
        self.assertIn('data-demo-src="figures/forge-docs-workflow.html?theme=light&amp;embed=1"', home)
        self.assertIn('href="agent-continue/privacy.html"', home)
        self.assertIn('href="https://github.com/Spartina-Technology/agent-continue/releases/latest"', showcase)
        self.assertIn('src="figures/agent-continue-architecture.html?theme=light&amp;embed=1"', showcase)
        self.assertIn('href="../agent-continue.html"', portal)
        self.assertIn('href="privacy.html"', portal)
        self.assertIn('127.0.0.1:39140', privacy)

    def test_new_static_svgs_embed_pinned_manrope_font_and_valid_drawio_xml(self):
        expected_font = (ROOT / 'assets/typography/Manrope-Variable.ttf').read_bytes()
        expected_ofl = (ROOT / 'assets/typography/Manrope-OFL.txt').read_text(encoding='utf-8')
        pin = TYPOGRAPHY_FILES['Manrope-Variable.ttf']
        for name in ('agent-continue-architecture', 'forge-docs-workflow'):
            drawio_xml = (ROOT / 'figures' / f'{name}.drawio').read_text(encoding='utf-8')
            ET.fromstring(drawio_xml)
            svg_text = (ROOT / 'figures' / f'{name}.svg').read_text(encoding='utf-8')
            root = ET.fromstring(svg_text)
            self.assertIn('data:font/ttf;base64,', svg_text)
            b64_part = svg_text.split('data:font/ttf;base64,', 1)[1].split('"', 1)[0]
            font_bytes = base64.b64decode(b64_part)
            self.assertEqual(len(font_bytes), pin['bytes'])
            self.assertEqual(font_bytes, expected_font)
            meta = root.find('{http://www.w3.org/2000/svg}metadata[@id="manrope-font-license"]')
            self.assertIsNotNone(meta)
            self.assertEqual(''.join(meta.itertext()), expected_ofl)

    def test_stylesheets_support_light_dark_and_vibrant_accents(self):
        style = (ROOT / 'style.css').read_text(encoding='utf-8')
        inspector = (ROOT / 'browser-rag' / 'inspector.css').read_text(encoding='utf-8')
        for css in (style, inspector):
            self.assertIn('html[data-theme="dark"]', css)
            self.assertIn('html[data-accent="emerald"]', css)
            self.assertIn('html[data-accent="coral"]', css)
            self.assertIn('html[data-accent="violet"]', css)


if __name__ == '__main__':
    unittest.main()
