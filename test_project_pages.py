"""Contracts for canonical resume deep-link project pages, singular Sunlit Paper theme, and collision-free SVGs."""
import math
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

import build
from project_pages import PROJECT_BRIEFS
from resume_case_studies import RESUME_CASE_STUDIES

ROOT = Path(__file__).resolve().parent
SVG_NS = {'svg': 'http://www.w3.org/2000/svg'}
PRIVACY_LEAK_RE = re.compile(
    r'192\.168\.\d+|10\.33\.\d+|c3dgx\d*|/(?:data|home|opt)/[A-Za-z0-9._-]+|EasyConnect'
)


def _overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def _dist_pt_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _dist_pt_svg_path(px, py, d):
    pts = []
    for tok in re.findall(r'[MLQ]\s*[^MLQ]+', d or ''):
        coords = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', tok)]
        if tok[0] in ('M', 'L') and len(coords) >= 2:
            pts.append((coords[0], coords[1]))
        elif tok[0] == 'Q' and len(coords) >= 4:
            pts.extend([(coords[0], coords[1]), (coords[2], coords[3])])
    if len(pts) < 2:
        return 0.0
    return min(_dist_pt_seg(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(len(pts) - 1))


class ProjectPagesAndDiagramsTest(unittest.TestCase):
    def test_partial_site_keeps_a_visible_first_action(self):
        from project_pages import render_project_brief
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            for brief in (*PROJECT_BRIEFS, *RESUME_CASE_STUDIES):
                with self.subTest(slug=brief['slug']):
                    page = render_project_brief(brief, output_dir=Path(directory),
                                                has_rag_guide=False, has_agent_continue_blog=False,
                                                available_blog_pages=set())
                    hero = page.split('class="hero-actions">')[1].split('</section>')[0]
                    self.assertEqual(hero.split('<details')[0].count('class="primary-link"'), 1)
                    if brief['slug'] in ('financial-rag', 'osef-video-evidence'):
                        self.assertIn('href="#decisions-title"', hero)
                        self.assertIn('id="decisions-title"', page)

    def test_resume_entry_has_one_primary_route_and_keeps_other_resources(self):
        from project_pages import render_project_brief
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for brief in (*PROJECT_BRIEFS, *RESUME_CASE_STUDIES):
                for _, href, _ in brief['actions']:
                    if href.startswith('../blog-'):
                        (root / href[3:]).touch()
            (root / 'blog-weflow-02-rbac-ledger.html').touch()
            for brief in (*PROJECT_BRIEFS, *RESUME_CASE_STUDIES):
                with self.subTest(slug=brief['slug']):
                    page = render_project_brief(brief, output_dir=root, has_rag_guide=True,
                                                has_agent_continue_blog=True)
                    hero = page.split('class="hero-actions">')[1].split('</section>')[0]
                    visible = hero.split('<details')[0]
                    self.assertEqual(visible.count('<a '), 1)
                    self.assertIn('class="primary-link"', visible)
                    self.assertNotRegex(visible, r'href="[\w-]+\.html"')
                    self.assertNotIn('class="primary-link"', hero[len(visible):])
                    if brief['slug'] == 'artisk-agent-product':
                        self.assertIn('href="#decisions-title"', visible)
                        self.assertIn('href="financial-rag.html"', hero)
                    if brief['slug'] == 'heterogeneous-systems':
                        self.assertIn('blog-strata-04-request-admission.html', visible)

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
                self.assertIn('<meta name="theme-color" content="#fafaf8">', html)
                self.assertNotIn('data-theme="light"', html)
                self.assertNotIn('data-accent-pick', html)
                self.assertNotIn('data-theme-toggle', html)
                self.assertNotIn('\u2197', html)
                self.assertIsNone(PRIVACY_LEAK_RE.search(html), f'Privacy leak in {rel}')
                png_name = brief['figure'].get('png')
                if png_name and (dist / 'figures' / png_name).is_file():
                    self.assertIn(f'src="../figures/{png_name}"', html)
                else:
                    self.assertIn(f'src="../figures/{brief["figure"]["stem"]}.svg"', html)
                    self.assertIn(f'href="../figures/{brief["figure"]["stem"]}.drawio"', html)
                self.assertIn('class="gz-brand-mark"', html)
                self.assertIn('class="gz-stats"', html)
                self.assertIn('class="subsystem-table"', html)
                self.assertIn('class="contract-snippet"', html)
                self.assertGreaterEqual(len(brief['subsystems']), 5)

        osef = dist / 'projects' / 'osef-video-evidence.html'
        head = osef.read_text(encoding='utf-8').split('</head>', 1)[0]
        url = 'https://1235357.github.io/projects/osef-video-evidence.html'
        image_url = 'https://1235357.github.io/figures/osef-social-preview.png'
        self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)"', head), [url])
        for attribute, name, value in (
            ('property', 'og:url', url),
            ('property', 'og:title', 'OSEF v3: Video Evidence for Procedure Planning'),
            ('property', 'og:image', image_url),
            ('property', 'og:image:type', 'image/png'),
            ('property', 'og:image:width', '1200'),
            ('property', 'og:image:height', '630'),
            ('name', 'twitter:card', 'summary_large_image'),
            ('name', 'twitter:image', image_url),
        ):
            with self.subTest(social_tag=name):
                self.assertIn(f'<meta {attribute}="{name}" content="{value}">', head)
        image_bytes = (dist / 'figures' / 'osef-social-preview.png').read_bytes()
        self.assertEqual(image_bytes[:8], bytes.fromhex('89504e470d0a1a0a'))
        self.assertEqual(int.from_bytes(image_bytes[16:20], 'big'), 1200)
        self.assertEqual(int.from_bytes(image_bytes[20:24], 'big'), 630)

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

        case_paths = {
            'weflow-harness': 'blog-weflow-harness.html',
            'osef-video-evidence': 'blog-osef-video-evidence.html',
            'cs496-support-evidence-gate': 'blog-cs496-evidence-agent.html',
            'agent-continue': 'agent-continue-blog.html',
            'financial-rag': '01-two-lifecycles.html',
            'browser-rag-evidence-inspector': '01-two-lifecycles.html',
            'wku-ecommerce-agent': 'blog.html',
        }
        for slug, reading_entry in case_paths.items():
            with self.subTest(case_reading=slug):
                html = (dist / 'projects' / f'{slug}.html').read_text(encoding='utf-8')
                self.assertEqual(re.findall(r'data-case-reading-entry href="([^"]+)"', html), ['../' + reading_entry])
                self.assertTrue((dist / reading_entry).is_file())
                nav = re.search(r'<nav class="case-reading-nav"[^>]*>(.*?)</nav>', html)
                anchors = re.findall(r'href="#([^"]+)"', nav.group(1))
                self.assertEqual(anchors[0], 'project-summary')
                self.assertEqual(anchors[-1], 'project-scope')
                section_offsets = [html.index(f'id="{anchor}"') for anchor in anchors]
                self.assertEqual(section_offsets, sorted(set(section_offsets)))

        zebra_html = (dist / 'projects' / 'zebra-techdocs.html').read_text(encoding='utf-8')
        self.assertIn('id="cs496-precondition-gate"', zebra_html)
        debate_html = (dist / 'projects' / 'debate-engine.html').read_text(encoding='utf-8')
        self.assertIn('id="reviewreceipt-blind"', debate_html)
        home_html = (dist / 'index.html').read_text(encoding='utf-8')
        self.assertIn('class="gz-brand-mark"', home_html)
        self.assertNotIn('class="gz-stats"', home_html)
        self.assertIn('class="gz-art-banner"', home_html)
        self.assertIn('class="gz-art-badge"', home_html)
        self.assertIn('class="gz-metaball-canvas"', home_html)
        self.assertNotIn('data-accent-pick', home_html)
        self.assertNotIn('appearance-controls', home_html)

    def test_project_and_showcase_svgs_have_zero_pill_overlaps(self):
        stems = (
            'weflow-harness-architecture',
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

                boxes = []
                pills = []
                container_prefixes = ('lane', 'zone', 'pool', 'hdr', 'ftr')
                container_exact = {'panel', 'tiers', 'legend', 'title', 'sub', 'hdr_title', 'hdr_sub', 'ftr_legend'}
                for g in root.findall('svg:g', SVG_NS):
                    dv = g.attrib.get('data-vertex', '')
                    de = g.attrib.get('data-edge', '')
                    bbox_raw = g.attrib.get('data-bbox', '')
                    if dv and not dv.startswith(container_prefixes) and dv not in container_exact:
                        if bbox_raw:
                            bx, by, bw, bh = (float(v) for v in bbox_raw.split(','))
                            boxes.append((dv, (bx, by, bx + bw, by + bh)))
                        else:
                            rect = g.find('svg:rect', SVG_NS)
                            if rect is not None and rect.attrib.get('fill') != 'none':
                                x, y = float(rect.attrib['x']), float(rect.attrib['y'])
                                w, h = float(rect.attrib['width']), float(rect.attrib['height'])
                                boxes.append((dv, (x, y, x + w, y + h)))
                            else:
                                poly = g.find('svg:polygon', SVG_NS)
                                if poly is not None and poly.attrib.get('fill') != 'none':
                                    pts = [tuple(float(v) for v in pair.split(','))
                                           for pair in poly.attrib.get('points', '').split()]
                                    if pts:
                                        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                                        boxes.append((dv, (min(xs), min(ys), max(xs), max(ys))))
                    if de:
                        pill_box = None
                        pb_raw = g.attrib.get('data-pill-bbox', '')
                        if pb_raw:
                            px, py, pw, ph = (float(v) for v in pb_raw.split(','))
                            pill_box = (px, py, px + pw, py + ph)
                        else:
                            rect = g.find('svg:rect', SVG_NS)
                            if rect is not None:
                                x, y = float(rect.attrib['x']), float(rect.attrib['y'])
                                w, h = float(rect.attrib['width']), float(rect.attrib['height'])
                                pill_box = (x, y, x + w, y + h)
                        if pill_box is not None:
                            pills.append((de, pill_box))
                            path_el = g.find('svg:path', SVG_NS)
                            if path_el is not None:
                                cx = (pill_box[0] + pill_box[2]) / 2.0
                                cy = (pill_box[1] + pill_box[3]) / 2.0
                                dmin = _dist_pt_svg_path(cx, cy, path_el.attrib.get('d', ''))
                                self.assertLessEqual(dmin, 24.0, f'{stem}: detached pill {de} ({dmin:.1f}px from path)')

                for i in range(len(boxes)):
                    for j in range(i + 1, len(boxes)):
                        self.assertFalse(_overlap(boxes[i][1], boxes[j][1]), f'{stem}: node {boxes[i][0]} overlaps {boxes[j][0]}')
                for p_name, p_box in pills:
                    for b_name, b_box in boxes:
                        self.assertFalse(_overlap(p_box, b_box), f'{stem}: pill {p_name} overlaps node {b_name}')
                for i in range(len(pills)):
                    for j in range(i + 1, len(pills)):
                        self.assertFalse(_overlap(pills[i][1], pills[j][1]), f'{stem}: pill {pills[i][0]} overlaps {pills[j][0]}')

        ac_blog = (build.ROOT / 'dist' / 'agent-continue-blog.html')
        if not ac_blog.is_file():
            build.build()
        blog_html = ac_blog.read_text(encoding='utf-8')
        self.assertEqual(blog_html.count('class="subsystem-table"'), 2)


if __name__ == '__main__':
    unittest.main()
