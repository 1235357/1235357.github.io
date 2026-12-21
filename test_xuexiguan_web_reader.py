"""Build-time contracts for the embedded obsidian-xuexiguan-reader v1.0.0 Web Reader."""
import json
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import build
from project_paths import GITBOOK_PARTS, PROJECT_PATHS

ROOT = Path(__file__).resolve().parent
ALL_51_SLUGS = [slug for project in PROJECT_PATHS for slug, _, _, _ in project['chapters']]
PRIVACY_AND_ISOLATION_RE = re.compile(
    r'192\.168\.\d+|10\.33\.\d+|c3dgx\d*|(?<![A-Za-z0-9./-])/(?:data|home|opt)/[A-Za-z0-9._-]+'
    r'|EasyConnect|agent-delivery-handbook|wechat-lecture-agent|handbook-entry-card'
    r'|学习观重建工作区|D:\\Desktop',
    re.IGNORECASE,
)


class ScriptAndHandlerAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_script = False
        self.script_attrs = []
        self.script_bodies = []
        self.inline_handlers = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        for key in attr_map:
            if re.fullmatch(r'on[a-zA-Z]+', key):
                self.inline_handlers.append((tag, key))
        if tag == 'script':
            self.in_script = True
            self.script_attrs.append(attr_map)
            self.script_bodies.append([])

    def handle_endtag(self, tag):
        if tag == 'script':
            self.in_script = False

    def handle_data(self, data):
        if self.in_script and self.script_bodies:
            self.script_bodies[-1].append(data)


class XuexiguanWebReaderBuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        cls.dist = ROOT / 'dist'

    def test_gitbook_reader_json_schema_and_51_complete_units(self):
        manifest_path = self.dist / 'gitbook-reader.json'
        self.assertTrue(manifest_path.is_file(), 'Missing dist/gitbook-reader.json')
        raw = manifest_path.read_text(encoding='utf-8')
        self.assertNotIn('\u2197', raw)
        self.assertIsNone(PRIVACY_AND_ISOLATION_RE.search(raw), 'Privacy/isolation hit in gitbook-reader.json')

        data = json.loads(raw)
        self.assertEqual(data['schema'], 1)
        self.assertTrue(data['title'].strip())
        self.assertTrue(data['author'].strip())
        self.assertEqual(data['engine']['name'], 'obsidian-xuexiguan-reader')
        self.assertEqual(data['engine']['version'], '1.0.0')
        self.assertEqual(len(data['parts']), len(GITBOOK_PARTS))
        self.assertEqual(len(data['units']), 51)
        self.assertEqual([u['id'] for u in data['units']], ALL_51_SLUGS)

        total_unit_concepts = 0
        for unit in data['units']:
            with self.subTest(unit=unit['id']):
                self.assertTrue((self.dist / unit['href']).is_file(), unit['href'])
                self.assertTrue(unit['title'].strip())
                self.assertTrue(unit['partId'].strip())
                self.assertTrue(unit['partTitle'].strip())
                self.assertTrue(unit['projectId'].strip())

                practice = unit.get('practice')
                self.assertIsInstance(practice, dict, f'Missing 4-field practice for {unit["id"]}')
                for field in ('ask', 'check', 'retry', 'compare'):
                    val = practice.get(field)
                    self.assertIsInstance(val, str, f'{unit["id"]}.{field} not str')
                    self.assertTrue(val.strip(), f'{unit["id"]}.{field} empty')

                guide = unit.get('guide')
                self.assertIsInstance(guide, dict, f'Missing 3-lens guide for {unit["id"]}')
                for lens in ('customer', 'pm', 'engineer'):
                    val = guide.get(lens)
                    self.assertIsInstance(val, str, f'{unit["id"]}.guide.{lens} not str')
                    self.assertTrue(val.strip(), f'{unit["id"]}.guide.{lens} empty')

                concepts = unit.get('concepts')
                self.assertIsInstance(concepts, list)
                self.assertGreaterEqual(len(concepts), 1, f'Expected >=1 concept in {unit["id"]}')
                for item in concepts:
                    self.assertTrue(item.get('term', '').strip())
                    self.assertTrue(item.get('definition', '').strip())
                total_unit_concepts += len(concepts)

        self.assertEqual(len(data['concepts']), total_unit_concepts)
        self.assertGreaterEqual(len(data['concepts']), 51)

    def test_blog_and_journal_include_xgr_home_strip_above_gitbook_parts(self):
        for hub_name in ('blog.html', 'journal.html'):
            with self.subTest(page=hub_name):
                html = (self.dist / hub_name).read_text(encoding='utf-8')
                self.assertIn('class="xgr-home-strip"', html)
                self.assertIn('aria-label="Interactive note reader"', html)
                self.assertLess(html.index('class="xgr-home-strip"'), html.index('id="gitbook-parts"'))
                self.assertIn('href="01-two-lifecycles.html">Read the first article →</a>', html)
                self.assertIn('data-xgr-resume href="01-two-lifecycles.html"', html)
                self.assertIn('data-xgr-practice-entry href="01-two-lifecycles.html?practice=1"', html)
                self.assertNotIn('obsidian-xuexiguan-reader', html)
                self.assertNotIn('xgr-engine-badge', html)
                self.assertNotIn('\u2197', html)
                self.assertIsNone(PRIVACY_AND_ISOLATION_RE.search(html))

    def test_all_51_reading_pages_embed_web_bar_drawer_practice_without_inline_js(self):
        for slug in ALL_51_SLUGS:
            rel = f'{slug}.html'
            with self.subTest(page=rel):
                html = (self.dist / rel).read_text(encoding='utf-8')
                self.assertIn(f'data-xgr-unit="{slug}"', html)
                self.assertIn('class="xgr-web-bar"', html)
                self.assertIn('class="xgr-chapter-select"', html)
                self.assertEqual(html.count('<optgroup label="Part '), 6)
                self.assertEqual(html.count('data-unit-id="'), 51)
                self.assertIn('data-xgr-drawer="guide"', html)
                self.assertIn('data-xgr-drawer="concepts"', html)
                self.assertIn('data-xgr-practice-toggle', html)
                self.assertIn('data-xgr-outline-only', html)
                self.assertIn('data-xgr-clear-spotlight', html)
                for mtype, label in (
                    ('d', 'Principles'),
                    ('e', 'Examples'),
                    ('t', 'Comparisons'),
                    ('v', 'Checks'),
                    ('c', 'Limits'),
                ):
                    self.assertIn(f'data-xgr-type-filter="{mtype}"', html)
                    self.assertIn(f'>{label}</button>', html)

                self.assertIn('<aside class="xgr-web-drawer" hidden', html)
                self.assertIn('data-xgr-panel="guide"', html)
                self.assertIn('data-xgr-panel="concepts"', html)
                self.assertIn('data-xgr-concept-input', html)
                self.assertIn('Who is affected?', html)
                self.assertIn('How would we know it worked?', html)
                self.assertIn('What could break?', html)
                self.assertIn('>Try an exercise</button>', html)
                self.assertNotIn('obsidian-xuexiguan-reader', html)
                self.assertNotIn('xgr-drawer-engine', html)

                self.assertIn('<section class="xgr-web-practice" hidden data-xgr-practice', html)
                for attr in ('data-xgr-ask="', 'data-xgr-check="', 'data-xgr-retry="', 'data-xgr-compare="'):
                    self.assertIn(attr, html)
                self.assertIn('data-xgr-practice-open', html)

                self.assertNotIn('\u2197', html)
                self.assertIsNone(PRIVACY_AND_ISOLATION_RE.search(html))

                audit = ScriptAndHandlerAudit()
                audit.feed(html)
                self.assertEqual(audit.inline_handlers, [], f'Inline event handler in {rel}')
                self.assertEqual(len(audit.script_attrs), 1)
                self.assertRegex(audit.script_attrs[0].get('src', ''), r'^portfolio-demo\.mjs\?v=[0-9a-f]{16}$')
                self.assertEqual(''.join(audit.script_bodies[0]).strip(), '')

    def test_all_built_html_pages_have_balanced_div_tags_and_no_tofu_arrows(self):
        for page in sorted(self.dist.rglob('*.html')):
            if page.name.endswith('.archify.html'):
                continue
            rel = str(page.relative_to(self.dist))
            html = page.read_text(encoding='utf-8')
            with self.subTest(page=rel):
                opens = len(re.findall(r'<div(?:\s|>)', html))
                closes = len(re.findall(r'</div>', html))
                self.assertEqual(opens, closes, f'Unbalanced <div> in {rel}: {opens} open vs {closes} close')
                self.assertNotIn('\u2197', html)

    def test_no_ai_template_boilerplate_in_built_pages(self):
        banned_phrases = (
            'Scope &amp; attribution:',
            'Scope & attribution:',
            'Unseen Scenario',
            'Unseen transfer check',
            'Unseen-Case Self-Check',
            'FIRST-PRINCIPLES PATTERN',
            'NAIVE ANTI-PATTERN',
            'PROTOTYPE SHORTCUTS',
            'LENS 1',
            'Embedded 6-Part Engineering Learning Notes',
            'obsidian-xuexiguan-reader',
        )
        targets = sorted(self.dist.glob('*.html')) + sorted((self.dist / 'projects').glob('*.html'))
        self.assertGreater(len(targets), 50, 'Expected built root and project HTML pages')
        for page in targets:
            rel = str(page.relative_to(self.dist))
            html = page.read_text(encoding='utf-8')
            for phrase in banned_phrases:
                with self.subTest(page=rel, phrase=phrase):
                    self.assertNotIn(phrase, html, f'Banned template phrase {phrase!r} found in {rel}')

    def test_synthetic_isolated_build_without_unit_data_succeeds_safely(self):
        with tempfile.TemporaryDirectory(prefix='xgr-synthetic-test-') as tmp:
            root = Path(tmp)
            (root / 'articles').mkdir()
            (root / 'figures').mkdir()
            (root / 'articles' / '01-test.md').write_text('# Synthetic Test\n\n## Core\n\nBody text.\n', encoding='utf-8')
            (root / 'style.css').write_text(':root{color-scheme:light;--paper:#fafaf8;}', encoding='utf-8')
            out_plain = root / 'out-plain'
            out_plain.mkdir()
            build.render_site(root, out_plain)
            self.assertFalse((out_plain / 'gitbook-reader.json').exists())
            self.assertTrue((out_plain / '01-test.html').is_file())


if __name__ == '__main__':
    unittest.main()
