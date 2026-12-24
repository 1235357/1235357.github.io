"""Contract tests for the Agent Continue showcase, unified Porcelain Light UI, and Draw.io/SVG assets."""
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parent


class AgentContinueShowcaseTest(unittest.TestCase):
    def test_dist_builds_showcase_portal_privacy_and_interactive_figures(self):
        build.build()
        dist = ROOT / 'dist'
        for rel in (
            'agent-continue.html',
            'agent-continue-blog.html',
            'agent-continue/index.html',
            'agent-continue/privacy.html',
            'figures/agent-continue-architecture.drawio',
            'figures/agent-continue-architecture.svg',
            'figures/agent-continue-architecture.html',
            'figures/agent-continue-system-architecture.drawio',
            'figures/agent-continue-system-architecture.svg',
            'figures/agent-continue-transport-recovery.drawio',
            'figures/agent-continue-transport-recovery.svg',
            'figures/forge-docs-workflow.drawio',
            'figures/forge-docs-workflow.svg',
            'figures/forge-docs-workflow.html',
            'figures/03-ranking-vs-threshold.drawio',
            'figures/03-ranking-vs-threshold.svg',
        ):
            self.assertTrue((dist / rel).is_file(), f'Missing built deliverable: {rel}')

        showcase = (dist / 'agent-continue.html').read_text(encoding='utf-8')
        blog = (dist / 'agent-continue-blog.html').read_text(encoding='utf-8')
        portal = (dist / 'agent-continue' / 'index.html').read_text(encoding='utf-8')
        privacy = (dist / 'agent-continue' / 'privacy.html').read_text(encoding='utf-8')
        home = (dist / 'index.html').read_text(encoding='utf-8')
        blog_hub = (dist / 'blog.html').read_text(encoding='utf-8')
        journal = (dist / 'journal.html').read_text(encoding='utf-8')
        ch03 = (dist / '03-ranking-is-not-confidence.html').read_text(encoding='utf-8')

        for page_name, html in (('showcase', showcase), ('blog', blog), ('portal', portal), ('privacy', privacy),
                                ('index', home), ('blog_hub', blog_hub), ('journal', journal), ('ch03', ch03)):
            with self.subTest(page=page_name):
                self.assertNotIn('\u2197', html, 'Manrope lacks U+2197 northeast arrow')
                self.assertNotIn('data-theme-toggle', html, 'Unified light policy forbids dark-mode toggle')
                self.assertNotIn('data-accent-pick', html, 'Singular signature theme forbids color-switcher clutter')
                self.assertIn('<meta name="color-scheme" content="light">', html)
                self.assertIn('<meta name="theme-color" content="#fbfaf8">', html)
                self.assertNotIn('data-theme="light"', html)

        self.assertIn('id="agent-continue"', home)
        self.assertIn('v6.3.0', home)
        self.assertIn('18 core', showcase)
        self.assertIn('8 toggleable', showcase)
        self.assertIn('/ext/self-test', showcase)
        self.assertIn('18 core', blog)
        self.assertIn('/ext/self-test', blog)
        self.assertIn('L1–L6', blog)
        self.assertIn('href="agent-continue-blog.html"', home)
        self.assertIn('href="agent-continue-blog.html"', showcase)
        self.assertIn('href="agent-continue-blog.html"', blog_hub)
        self.assertIn('href="agent-continue-blog.html"', journal)
        self.assertIn('class="kunling-figure"', blog)
        self.assertIn('src="figures/agent-continue-system-architecture.svg"', blog)
        self.assertIn('src="figures/agent-continue-transport-recovery.svg"', blog)
        self.assertIn('href="figures/agent-continue-system-architecture.drawio"', blog)
        self.assertIn('href="figures/agent-continue-transport-recovery.drawio"', blog)
        self.assertIn('class="demo-switcher"', home)
        self.assertIn('>Financial RAG Lab</button>', home)
        self.assertIn('data-demo-src="figures/agent-continue-architecture.html?embed=1"', home)
        self.assertIn('data-demo-src="figures/forge-docs-workflow.html?embed=1"', home)
        self.assertIn('href="agent-continue/privacy.html"', home)
        self.assertIn('href="https://github.com/Spartina-Technology/agent-continue/releases/latest"', showcase)
        self.assertIn('src="figures/agent-continue-architecture.html?embed=1"', showcase)
        self.assertIn('href="../agent-continue.html"', portal)
        self.assertIn('href="privacy.html"', portal)
        self.assertIn('127.0.0.1:39140', privacy)
        self.assertIn('href="../index.html#demo">Browser labs</a>', privacy)
        for page_name, html in (('showcase', showcase), ('portal', portal), ('privacy', privacy)):
            with self.subTest(nav=page_name):
                self.assertIn('>Browser labs</a>', html)
                self.assertIn('>Engineering notes</a>', html)
        self.assertIn('src="figures/03-ranking-vs-threshold.svg"', ch03)
        self.assertIn('href="figures/03-ranking-vs-threshold.drawio"', ch03)

    def test_showcase_static_svg_and_drawio_files_parse(self):
        for stem in ('agent-continue-architecture', 'forge-docs-workflow', '03-ranking-vs-threshold'):
            with self.subTest(figure=stem):
                ET.parse(ROOT / 'figures' / f'{stem}.drawio')
                root = ET.parse(ROOT / 'figures' / f'{stem}.svg').getroot()
                self.assertEqual(root.tag, '{http://www.w3.org/2000/svg}svg')

    def test_stylesheets_enforce_light_only_accents_and_print_rules(self):
        style = (ROOT / 'style.css').read_text(encoding='utf-8')
        inspector = (ROOT / 'browser-rag' / 'inspector.css').read_text(encoding='utf-8')
        for css in (style, inspector):
            self.assertNotIn('html[data-theme="dark"]', css)
            self.assertNotIn('html[data-accent=', css)
            self.assertNotIn('prefers-color-scheme: dark', css)
            self.assertIn('@media print', css)
        for rel in (
            'showcase/paper.css',
            'showcase/resume.css',
            'showcase/case.css',
            'showcase/drawing.css',
            'browser-rag/notebook.css',
            'browser-rag/systems-lab.css',
        ):
            css = (ROOT / rel).read_text(encoding='utf-8')
            self.assertNotIn('html[data-theme="dark"]', css, rel)
            self.assertNotIn('prefers-color-scheme: dark', css, rel)
        self.assertIn('#fbfaf8', style)
        self.assertIn('#ffffff', style)
        self.assertIn('#002fa7', style)
        for fig_name in ('agent-continue-architecture.html', 'forge-docs-workflow.html'):
            fig_html = (ROOT / 'figures' / fig_name).read_text(encoding='utf-8')
            self.assertNotIn('[data-theme="dark"]', fig_html)
            self.assertNotIn('data-theme', fig_html)
            self.assertNotIn('prefers-color-scheme: dark', fig_html)
            self.assertIn('#fbfaf8', fig_html)
            self.assertIn('#002fa7', fig_html)
            self.assertNotIn('[data-accent=', fig_html)
            self.assertIn('color-scheme: light', fig_html)
        for archify in sorted((ROOT / 'figures').glob('*.archify.html')):
            fig_html = archify.read_text(encoding='utf-8')
            self.assertIn('data-theme="light"', fig_html, archify.name)
            self.assertIn('<meta name="color-scheme" content="light">', fig_html, archify.name)
            self.assertIn('color-scheme: light', fig_html, archify.name)
            self.assertIn('.toolbar #btn-theme { display: none !important; }', fig_html, archify.name)
            self.assertNotIn('prefers-color-scheme: dark', fig_html, archify.name)


if __name__ == '__main__':
    unittest.main()
