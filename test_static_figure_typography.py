"""The standalone SVG image must carry its actual portfolio font and license."""
import base64
import hashlib
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

from site_typography_assets import TYPOGRAPHY_FILES


ROOT = Path(__file__).resolve().parent
SVG = '{http://www.w3.org/2000/svg}'


class StaticFigureTypographyTest(unittest.TestCase):
    def setUp(self):
        self.figure = ET.parse(ROOT / 'figures/04-evidence-to-calculation.svg').getroot()
        self.styles = '\n'.join(node.text or '' for node in self.figure.iter(SVG + 'style'))

    def test_standalone_image_embeds_the_complete_pinned_manrope_font(self):
        faces = re.findall(r'@font-face\s*\{([^}]+)\}', self.styles)
        self.assertEqual(len(faces), 1, 'An SVG image cannot inherit the page font face')
        face = faces[0]
        self.assertRegex(face, r'font-family:\s*Manrope\s*;')
        self.assertRegex(face, r'font-weight:\s*200\s+800\s*;')
        self.assertRegex(face, r'font-style:\s*normal\s*;')
        sources = re.findall(r"url\(['\"]?(data:font/ttf;base64,[A-Za-z0-9+/=]+)['\"]?\)", face)
        self.assertEqual(len(sources), 1)
        body = base64.b64decode(sources[0].split(',', 1)[1], validate=True)
        pin = TYPOGRAPHY_FILES['Manrope-Variable.ttf']
        self.assertEqual(len(body), pin['bytes'])
        self.assertEqual(hashlib.sha256(body).hexdigest(), pin['sha256'])
        self.assertEqual(body, (ROOT / 'assets/typography/Manrope-Variable.ttf').read_bytes())
        self.assertNotIn('local(', face, 'Installed fonts must not override the portable bytes')

    def test_embedded_font_carries_the_complete_unmodified_ofl_notice(self):
        notices = self.figure.findall(SVG + 'metadata')
        expected = (ROOT / 'assets/typography/Manrope-OFL.txt').read_text(encoding='utf-8')
        self.assertIn(expected, [node.text for node in notices],
                      'The copied font license must travel with the downloaded SVG')

    def test_image_has_no_external_font_or_other_resource_request(self):
        self.assertNotRegex(self.styles, r'@import\b')
        resources = re.findall(r"url\(['\"]?([^)'\"]+)['\"]?\)", self.styles)
        for node in self.figure.iter():
            for key, value in node.attrib.items():
                if key == 'href' or key.endswith('}href'):
                    resources.append(value)
                resources.extend(re.findall(r'url\(([^)]+)\)', value))
        for resource in resources:
            with self.subTest(resource=resource[:60]):
                self.assertTrue(resource.startswith(('#', 'data:font/ttf;base64,')))

    def test_all_non_osef_figures_meet_luminous_qingzhi_v2_contract(self):
        """Verify >=88 non-OSEF .drawio/.svg pairs at <=1160px on luminous #fafaf8/#ffffff ground with zero beige or 9.5px."""
        synthetic_osef = sorted(p.name for p in (ROOT / 'figures').glob('osef-*.drawio')) + sorted(
            p.name for p in (ROOT / 'figures').glob('osef-*.svg')
        )
        self.assertEqual(synthetic_osef, [], f'Synthetic OSEF drawio/svg must not exist: {synthetic_osef}')

        drawios = {p.stem for p in (ROOT / 'figures').glob('*.drawio')}
        svgs = {p.stem for p in (ROOT / 'figures').glob('*.svg')}
        self.assertGreaterEqual(len(drawios), 88, f'Expected >=88 non-OSEF .drawio diagrams, got {len(drawios)}')
        self.assertEqual(drawios, svgs, f'Mismatched .drawio/.svg stems: {drawios ^ svgs}')
        self.assertIn('two-lifecycles', svgs)

        for stem in sorted(svgs):
            svg_path = ROOT / 'figures' / f'{stem}.svg'
            raw = svg_path.read_text(encoding='utf-8')
            low = raw.lower()
            with self.subTest(svg=svg_path.name):
                self.assertNotIn('<foreignObject', raw)
                self.assertNotIn('font-size="9.5"', raw)
                self.assertNotIn('#f7f5f0', low, f'{svg_path.name}: muddy #f7f5f0 beige found')
                self.assertNotIn('#f6f5f0', low, f'{svg_path.name}: muddy #f6f5f0 beige found')
                m_vb = re.search(r'viewBox="0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)"', raw)
                self.assertIsNotNone(m_vb, f'{svg_path.name}: missing viewBox')
                vb_w = float(m_vb.group(1))
                self.assertLessEqual(vb_w, 1160.0, f'{svg_path.name}: width {vb_w} > 1160')
                self.assertTrue(
                    '#fafaf8' in low or '#ffffff' in low,
                    f'{svg_path.name}: missing luminous #fafaf8/#ffffff ground',
                )
                font_sizes = [float(x) for x in re.findall(r'font-size="(\d+(?:\.\d+)?)"', raw)]
                self.assertTrue(font_sizes, f'{svg_path.name}: no font-size attributes found')
                self.assertGreaterEqual(min(font_sizes), 12.0, f'{svg_path.name}: micro font {min(font_sizes)}px < 12px')


if __name__ == '__main__':
    unittest.main()
