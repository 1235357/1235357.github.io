"""Static Draw.io exports embed the diagram typeface and stay reproducible."""
import base64
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

from scripts import render_drawio_svg


ROOT = Path(__file__).resolve().parent
SVG = '{http://www.w3.org/2000/svg}'


class StaticFigureTypographyTest(unittest.TestCase):
    def test_standalone_images_embed_portfolio_font_and_only_needed_styles(self):
        # An SVG displayed in <img> cannot inherit the page stylesheet or fetch its font.
        assets = ROOT / 'assets' / 'typography'
        regular = (assets / 'AtkinsonHyperlegibleNext-Variable.woff2').read_bytes()
        italic = (assets / 'AtkinsonHyperlegibleNext-Italic-Variable.woff2').read_bytes()
        license_text = (assets / 'AtkinsonHyperlegibleNext-OFL.txt').read_text(encoding='utf-8')
        for path in sorted((ROOT / 'figures').glob('*.svg')):
            with self.subTest(figure=path.name):
                figure = ET.parse(path).getroot()
                styles = '\n'.join(node.text or '' for node in figure.iter(SVG + 'style'))
                family = re.search(
                    r"""text\s*,\s*tspan\s*\{\s*font-family:\s*['"]Atkinson Hyperlegible Next['"]\s*,[^;}]*\bsans-serif\s*;""",
                    styles,
                )
                self.assertIsNotNone(family, 'SVG text and spans must use Atkinson Hyperlegible Next first')
                self.assertIn(license_text, [node.text for node in figure.iter(SVG + 'metadata')])
                self.assertTrue('@import' not in styles)

                fonts = {'normal': regular}
                if any(node.get('font-style') == 'italic' for node in figure.iter()):
                    fonts['italic'] = italic
                faces = re.findall(r'@font-face\s*\{([^}]+)\}', styles)
                self.assertEqual(len(fonts), len(faces))
                font_urls = set()
                for face in faces:
                    self.assertIn("font-family:'Atkinson Hyperlegible Next'", face)
                    self.assertIn('font-weight:200 800', face)
                    variant = re.search(r'font-style:(normal|italic)\b', face)
                    self.assertIsNotNone(variant)
                    self.assertIn(variant[1], fonts)
                    font_url = re.search(r'url\("(data:font/woff2;base64,[A-Za-z0-9+/=]+)"\)', face)
                    self.assertIsNotNone(font_url)
                    font_urls.add(font_url[1])
                    data = base64.b64decode(font_url[1].split(',', 1)[1], validate=True)
                    self.assertTrue(data == fonts.pop(variant[1]), 'Embedded bytes must match the verified site font')
                self.assertEqual({}, fonts)

                resources = re.findall(r'url\(([^)]+)\)', styles)
                for node in figure.iter():
                    self.assertNotIn('font-family', node.attrib)
                    for key, value in node.attrib.items():
                        if key == 'href' or key.endswith('}href'):
                            resources.append(value)
                        resources.extend(re.findall(r'url\(([^)]+)\)', value))
                for resource in resources:
                    url = resource.strip().strip("\"'")
                    self.assertTrue(url.startswith('#') or url in font_urls, 'Unexpected SVG resource URL')

    def test_handbook_exports_keep_editable_labels(self):
        import json
        for stem in render_drawio_svg.HANDBOOK_STEMS:
            with self.subTest(figure=stem):
                source = ROOT / 'figures' / (stem + '.excalidraw')
                scene = json.loads(source.read_bytes())
                labels = [e['text'] for e in scene['elements']
                          if e['type'] == 'text' and not e.get('isDeleted')]
                self.assertTrue(labels)
                svg = ET.parse(source.with_suffix('.svg'))
                visible = ' '.join(''.join(node.itertext()) for node in svg.iter(SVG + 'text'))
                for label in labels:
                    self.assertIn(''.join(label.split()), ''.join(visible.split()))

    def test_static_svg_matches_its_drawio_source(self):
        for source in sorted((ROOT / 'figures').glob('*.drawio')):
            with self.subTest(figure=source.stem):
                actual = source.with_suffix('.svg').read_bytes()
                rendered = render_drawio_svg.render_drawio_to_svg(source).encode('utf-8')
                self.assertTrue(actual == rendered, f'{source.name}: regenerate its SVG export')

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
