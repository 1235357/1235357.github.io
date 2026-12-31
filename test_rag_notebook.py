"""Contracts for the browser RAG Notebook, reading paths, diagrams and paper theme."""
import re
import sys
import unittest
from pathlib import Path

from site_test_support import ReaderFixture
from test_build import MainNavExtractor
from project_paths import PROJECT_PATHS
from publish_resume import reading_surface
from visual_resume import home as visual_home

ROOT = Path(__file__).resolve().parent

ANYSCALE_TWENTY_FOUR_STEMS = (
    '00-rag-vs-finetuning-longcontext',
    '01-rag-anyscale-architecture',
    '01b-online-vs-offline-lifecycles',
    '01c-anyscale-quickstart-e2e',
    '02-contract-api-flow',
    '03-ranking-vs-threshold',
    '03b-query-intent-hybrid-rerank',
    '03c-query-transformation-hyde',
    '03d-biencoder-to-crossencoder-rerank',
    '04-utf16-span-chunking',
    '04b-chunking-strategies-comparison',
    '04c-metadata-enrichment-parent-child',
    '05-prompt-budget-verifier',
    '05b-lost-in-the-middle-reordering',
    '05c-grounding-citation-selfcheck',
    '06-evaluation-taxonomy',
    '06b-eval-online-vs-batch-ray',
    '06c-rag-triad-metrics',
    '07-browser-execution-lifecycle',
    '08-source-bound-startup',
    '09-structured-data-rag',
    '09b-text-to-sql-tool-loop',
    '10a-heterogeneous-ingestion-ray',
    '10b-serving-prefix-multilevel-cache',
)


class NotebookLandingTest(unittest.TestCase):
    def test_visual_resume_and_lab_headers_point_to_the_actual_workspaces(self):
        home = visual_home()
        self.assertRegex(home, r'<a href="browser-rag/notebook\.html"[^>]*data-node="lab-notebook"'
                               r'[^>]*data-title="Interactive RAG Notebook"[^>]*>Trace a search from document to draft')
        self.assertNotIn('Jupyter', home)
        labs = ('notebook.html', 'systems-lab.html', 'inspector.html')
        for name in labs:
            with self.subTest(lab=name):
                raw = (ROOT / 'browser-rag' / name).read_text(encoding='utf-8')
                rendered = reading_surface(raw, name, '../')
                nav = rendered.split('aria-label="Labs and notes">', 1)[1].split('</nav>', 1)[0]
                current = ' aria-current="page"' if name == 'notebook.html' else ''
                self.assertIn(f'<a href="notebook.html" target="_top"{current}>RAG Notebook</a>', nav)
                self.assertEqual(nav.count('aria-current="page"'), 1)
                self.assertNotIn('Jupyter', rendered)

    def test_eight_steps_have_real_controls_and_fixed_runners(self):
        folder = ROOT / 'browser-rag'
        html = (folder / 'notebook.html').read_text(encoding='utf-8')
        app = (folder / 'notebook-app.mjs').read_text(encoding='utf-8')
        expected = ['cell-corpus', 'cell-chunking', 'cell-vectors', 'cell-retrieval',
                    'cell-context', 'cell-structured', 'cell-generation', 'cell-eval']
        self.assertEqual(re.findall(r'<article class="nb-cell" id="([^"]+)"', html), expected)
        self.assertEqual(re.findall(r'data-cell-link="([^"]+)"', html), expected)
        self.assertEqual(re.findall(r'data-run-cell="(\d+)"', html), list('12345678'))
        self.assertEqual(re.findall(r'<textarea id="([^"]+)"', html), ['nb-custom-text', 'nb-query-input'])
        self.assertIn('href="#cell-structured">Check the table ↓</a>', html)
        self.assertRegex(html, r'id="nb-source-example" data-source="public-weflow-versioned-handoff"'
                               r'[^>]*>Open WeFlow</button>')
        self.assertIn('selectCollection(PROJECT_SOURCE_COLLECTION.id, handoff)', app)
        runners = app.split('const cellRunners = {', 1)[1].split('\n  };', 1)[0]
        self.assertEqual(re.findall(r'^\s*(\d+): \(\) =>', runners, re.M), list('12345678'))
        self.assertIn('cellRunners[n]?.()', app)
        self.assertIn('cellRunners[cellNum]?.()', app)

    def test_benchmark_counts_exclude_the_public_project_collection(self):
        folder = ROOT / 'browser-rag'
        source = (folder / 'notebook-corpus.mjs').read_text(encoding='utf-8')
        app = (folder / 'notebook-app.mjs').read_text(encoding='utf-8')

        def record_ids(name):
            block = source.split(f'export const {name} = Object.freeze([', 1)[1].split('\n]);', 1)[0]
            ids = re.findall(r"^    id: '([^']+)',", block, re.M)
            self.assertEqual(len(ids), len(set(ids)), name)
            return set(ids)

        sample = record_ids('DOCUMENTS')
        public = record_ids('PROJECT_SOURCE_DOCUMENTS')
        self.assertEqual(len(sample), 64)
        self.assertIn('public-weflow-versioned-handoff', public)
        self.assertTrue(sample.isdisjoint(public))
        self.assertEqual(record_ids('EVAL_BENCHMARK'), {f'eval-{n:02d}' for n in range(1, 49)})
        cell = app.split('function runCell8() {', 1)[1].split('\n}', 1)[0]
        self.assertIn('const documents = DOCUMENTS;', cell)
        self.assertIn('runEvaluationBenchmark(documents, STRUCTURED_TABLES, EVAL_BENCHMARK, config)', cell)
        self.assertIn("getElementById('nb-benchmark-scope')", cell)


class RAGNotebookAndClearPaperTest(ReaderFixture, unittest.TestCase):

    def test_notebook_assets_csp_cells_and_zero_inline_code(self):
        nb_dir = self.dist / 'browser-rag'
        for name in (
            'notebook.html',
            'notebook.css',
            'notebook-corpus.mjs',
            'notebook-expectations.mjs',
            'notebook-engine.mjs',
            'notebook-app.mjs',
        ):
            self.assertTrue((nb_dir / name).is_file(), f'Missing built asset: browser-rag/{name}')
        self.assertFalse((nb_dir / 'tests').exists(), 'Test suite directory must not enter dist')

        html = (nb_dir / 'notebook.html').read_text(encoding='utf-8')
        self.assertIn('<meta name="theme-color" content="#fbfaf8">', html)
        self.assertNotIn('\u2197', html)
        self.assertRegex(html, r'href="notebook\.css\?v=[0-9a-f]{16}"')
        self.assertRegex(html, r'src="lab-presentation\.js\?v=[0-9a-f]{16}"')

        policy = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', html)
        self.assertIsNotNone(policy)
        csp = policy.group(1)
        self.assertNotIn("'unsafe-inline'", csp)
        self.assertNotIn("'unsafe-eval'", csp)
        self.assertIn("'wasm-unsafe-eval'", csp)
        self.assertIn("worker-src 'self'", csp)
        self.assertNotIn('https:', csp)
        self.assertIn("form-action 'none'", csp)
        self.assertNotRegex(html, r'<[^>]+\bon[a-zA-Z]+\s*=')
        self.assertNotRegex(html, r'<[^>]+\bstyle\s*=|<style\b')
        for attributes, body in re.findall(r'<script\b([^>]*)>(.*?)</script>', html, flags=re.S):
            self.assertRegex(attributes, r'\bsrc="[^"]+"')
            self.assertFalse(body.strip())

        for cell_id in (
            'cell-corpus', 'cell-chunking', 'cell-vectors', 'cell-retrieval',
            'cell-context', 'cell-structured', 'cell-generation', 'cell-eval',
            'nb-file-upload', 'nb-master-count', 'nb-doc-strip',
            'nb-contextual-headers', 'nb-rank-slopegraph', 'nb-bm25-saturation-svg',
            'nb-prefix-kv-svg', 'nb-triad-svg', 'nb-pin-baseline',
            'nb-encoder-64d', 'nb-encoder-384d', 'nb-encoder-delta',
            'nb-json-1', 'nb-json-2', 'nb-json-3', 'nb-json-4',
            'nb-json-5', 'nb-json-6', 'nb-json-7', 'nb-json-8',
        ):
            self.assertIn(f'id="{cell_id}"', html)
        self.assertIn('64 docs', html)
        self.assertIn('Shift+Enter', html)
        self.assertNotIn('学习观', html)

        corpus = (nb_dir / 'notebook-corpus.mjs').read_text(encoding='utf-8')
        self.assertIn('All Collections (64 Docs)', corpus)
        self.assertIn("id: 'systems'", corpus)
        self.assertIn("id: 'multimodal'", corpus)
        self.assertIn("id: 'policy'", corpus)
        self.assertIn("id: 'agent_mcp_ops'", corpus)
        self.assertIn('Governance, Security & SLA (6)', corpus)
        self.assertIn('Agent & MCP Operations (10)', corpus)

        nb_app = (nb_dir / 'notebook-app.mjs').read_text(encoding='utf-8')
        self.assertNotIn('#1f5b42', nb_app)
        self.assertNotIn('#1e6b4b', nb_app)
        self.assertIn('nb-cosine-dot-svg', nb_app)
        self.assertIn('nb-bm25-contrib-svg', nb_app)

        sl_src = ROOT / 'browser-rag' / 'systems-lab.html'
        self.assertTrue(sl_src.is_file(), 'Missing browser-rag/systems-lab.html')
        sl_html = (nb_dir / 'systems-lab.html').read_text(encoding='utf-8') if (nb_dir / 'systems-lab.html').is_file() else sl_src.read_text(encoding='utf-8')
        self.assertIn('<meta name="theme-color" content="#fbfaf8">', sl_html)
        self.assertNotRegex(sl_html, r'<[^>]+\bon[a-zA-Z]+\s*=')
        self.assertNotRegex(sl_html, r'<[^>]+\bstyle\s*=|<style\b')
        sl_csp = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', sl_html)
        self.assertIsNotNone(sl_csp)
        self.assertNotIn("'unsafe-inline'", sl_csp.group(1))
        self.assertIn("form-action 'none'", sl_csp.group(1))
        if (nb_dir / 'systems-lab.html').is_file():
            self.assertRegex(sl_html, r'src="systems-lab\.mjs\?v=[a-f0-9]{16}"')
        for sl_id in ('sl-cell-rbac', 'sl-cell-strata', 'sl-cell-pruner', 'sl-cell-osef', 'sl-json-1', 'sl-json-2', 'sl-json-3', 'sl-json-4'):
            self.assertIn(f'id="{sl_id}"', sl_html)

    def test_homepage_offers_both_rag_workspaces_and_starts_with_systems_lab(self):
        home = (self.dist / 'index.html').read_text(encoding='utf-8')
        self.assertIn('data-demo-id="rag-notebook"', home)
        self.assertIn('data-demo-src="browser-rag/notebook.html?embed=1"', home)
        self.assertRegex(home, r'<button [^>]*data-demo-id="rag-notebook" '
                               r'data-demo-src="browser-rag/notebook\.html\?embed=1" '
                               r'data-demo-title="Interactive RAG Notebook" [^>]*>RAG Notebook</button>')
        self.assertIn('Follow a number from a sample report to a draft answer.', home)
        self.assertNotIn('Jupyter', home)
        self.assertIn('data-demo-src="browser-rag/inspector.html"', home)
        self.assertIn('src="browser-rag/systems-lab.html?embed=1" loading="lazy"', home)
        self.assertIn('class="gz-art-badge"', home)
        self.assertNotIn('class="home-quick-nav"', home)
        self.assertIn('aria-label="Explore the portfolio"', home)
        for label in ('Project case studies', 'Engineering notes', 'Browser labs', 'Project map'):
            self.assertIn(f'>{label}</strong>', home)
        self.assertIn('v6.8.5', home)

        demo_js = (self.dist / 'portfolio-demo.mjs').read_text(encoding='utf-8')
        self.assertIn("'rag-notebook', 1680", demo_js)
        self.assertIn('reading-progress', demo_js)
        self.assertIn('diagram-lightbox', demo_js)
        self.assertIn('blog-filter-pill', demo_js)

        inspector = (self.dist / 'browser-rag' / 'inspector.html').read_text(encoding='utf-8')
        self.assertIn('<a href="index.html" target="_top">Reading guide</a>', inspector)
        self.assertEqual(inspector.count('<a href="notebook.html" target="_top">RAG Notebook</a>'), 1)
        self.assertNotIn('Jupyter', inspector)
        self.assertIn('<a href="../blog.html" target="_top">Blog</a>', inspector)
        self.assertNotIn('<a href="#computation-notebook">Notebook</a>', inspector)
        self.assertIn('class="sample-query-chip"', inspector)
        self.assertIn('id="instant-evidence-summary"', inspector)
        self.assertIn('<meta name="theme-color" content="#fbfaf8">', inspector)

    def test_chapters_09_10_docs_tree_journal_and_breadcrumbs(self):
        expected_nav = ['Projects', 'Notebook RAG Lab', 'Engineering Blogs', 'Agent Continue']
        for rel in (
            '09-structured-data-rag.html',
            '10-production-scalability.html',
            'qwen-serving-cutover.html',
            'agent-continue-blog.html',
            'blog-weflow-harness.html',
            'blog-osef-video-evidence.html',
            'blog-zebra-techdocs.html',
            'blog-cs496-evidence-agent.html',
            'blog-debate-engine.html',
            'blog-reviewreceipt-blind.html',
            'blog-llava-gi.html',
            'blog-universal-email-mcp.html',
            'blog-newspulse-cs310.html',
            'blog-academic-writing-skill.html',
            'blog.html',
            'journal.html',
            'browser-rag/index.html',
        ):
            html = (self.dist / rel).read_text(encoding='utf-8')
            with self.subTest(page=rel):
                extractor = MainNavExtractor()
                extractor.feed(html)
                self.assertTrue(len(extractor.labels) >= 4, f'Unexpected nav on {rel}: {extractor.labels}')
                self.assertIn('class="docs-tree"', html)
                self.assertIn('class="reading-breadcrumb"', html)
                self.assertIn('<meta name="theme-color" content="#fbfaf8">', html)
                self.assertNotIn('\u2197', html)

        for project_blog in (
            'agent-continue-blog.html',
            'blog-weflow-harness.html',
            'blog-osef-video-evidence.html',
            'blog-zebra-techdocs.html',
            'blog-cs496-evidence-agent.html',
            'blog-debate-engine.html',
            'blog-reviewreceipt-blind.html',
            'blog-llava-gi.html',
            'blog-universal-email-mcp.html',
            'blog-newspulse-cs310.html',
            'blog-academic-writing-skill.html',
        ):
            pb = (self.dist / project_blog).read_text(encoding='utf-8')
            with self.subTest(project_blog=project_blog):
                self.assertIn('class="reading-toc"', pb)
                self.assertIn('aria-label="Related project"', pb)
                self.assertTrue(
                    'class="compare-pair"' in pb or 'class="reading-table"' in pb,
                    f'Expected contrastive comparison or data table in {project_blog}',
                )
                self.assertTrue(
                    'class="gz-callout is-verify"' in pb or 'Transfer Test' in pb or 'Check yourself' in pb,
                    f'Expected verification callout or unseen transfer check in {project_blog}',
                )
                self.assertIn('class="kunling-figure"', pb)
                self.assertIn('loading="eager" decoding="async"', pb)
                self.assertRegex(pb, r'<h2(?:\s|>)')

        osef_blog = (self.dist / 'blog-osef-video-evidence.html').read_text(encoding='utf-8')
        for fig_png in (
            'osef-paper-fig1-cvspp-task.png',
            'osef-paper-fig2-benchmark-audit.png',
            'osef-paper-fig3-architecture-cm.png',
            'osef-paper-fig4-success-vs-failure.png',
            'osef-paper-fig5-niv-visual-banks.png',
            'osef-paper-fig6-dara-natural-orders.png',
        ):
            self.assertIn(f'src="figures/{fig_png}"', osef_blog)
        self.assertNotIn('osef-evidence-fusion.svg', osef_blog)
        llava_blog = (self.dist / 'blog-llava-gi.html').read_text(encoding='utf-8')
        self.assertIn('src="figures/llava-gi-authentic-pipeline-eval.png"', llava_blog)

        ch09 = (self.dist / '09-structured-data-rag.html').read_text(encoding='utf-8')
        self.assertIn('data-reading-section="09"', ch09)
        self.assertIn('src="figures/09-structured-data-rag.svg"', ch09)
        self.assertIn('src="figures/09b-text-to-sql-tool-loop.svg"', ch09)
        self.assertIn('href="browser-rag/notebook.html#cell-structured"', ch09)
        self.assertIn('class="reading-toc"', ch09)
        self.assertIn('class="chapter-guide-meta"', ch09)
        self.assertIn('class="compare-pair"', ch09)

        ch10 = (self.dist / '10-production-scalability.html').read_text(encoding='utf-8')
        self.assertIn('data-reading-section="10"', ch10)
        self.assertIn('src="figures/10a-heterogeneous-ingestion-ray.svg"', ch10)
        self.assertIn('src="figures/10b-serving-prefix-multilevel-cache.svg"', ch10)
        self.assertIn('href="browser-rag/notebook.html#cell-eval"', ch10)
        self.assertIn('class="reading-toc"', ch10)
        self.assertIn('class="compare-pair"', ch10)

        blog_hub = (self.dist / 'blog.html').read_text(encoding='utf-8')
        journal = (self.dist / 'journal.html').read_text(encoding='utf-8')
        self.assertIn('<link rel="canonical" href="blog.html">', journal)
        for hub in (blog_hub, journal):
            self.assertIn('<a href="browser-rag/notebook.html">RAG Notebook</a>', hub)
            self.assertIn('href="browser-rag/notebook.html?collection=project_sources#cell-retrieval">'
                          'Search public project notes</a>', hub)
            self.assertNotIn('Jupyter', hub)
            for anchor in ('id="blog-directory"', 'id="track-curriculum"', 'id="track-labs"', 'id="track-systems"'):
                self.assertIn(anchor, hub)
            for label in ('Open the lab →', 'Read the API decisions →', 'Read the execution-contract chapter →'):
                self.assertIn(label, hub)
            categories = {
                'rag-series': 'Document RAG',
                'agents-mcp': 'Agents &amp; MCP',
                'eval-systems': 'Evaluation &amp; Systems',
                'multimodal-vision': 'Multimodal &amp; Vision',
            }
            counts = {
                category: sum(len(path['chapters']) for path in PROJECT_PATHS
                              if path['catalog_category'] == category)
                for category in categories
            }
            total = sum(counts.values())
            for category, label in categories.items():
                self.assertIn(f'{label} <span class="blog-filter-count">({counts[category]})', hub)
            self.assertIn(f'All <span class="blog-filter-count">({total})', hub)
            self.assertEqual(hub.count('class="blog-post-card"'), total)
            self.assertIn('data-filter="retrieval-evidence"', hub)
            for tag in ('Scoped recall', 'Token accounting'):
                self.assertRegex(hub, rf'data-blog-retrieval="true" data-blog-search="[^"]*{tag}')
            self.assertLess(hub.index('aria-label="Find a case by problem"'), hub.index('id="track-projects"'))
            self.assertIn('href="browser-rag/index.html#rag-vs-finetuning-longcontext-figure"', hub)
            self.assertNotIn('src="figures/00-rag-vs-finetuning-longcontext.svg"', hub)

        guide = (self.dist / 'browser-rag' / 'index.html').read_text(encoding='utf-8')
        self.assertIn('src="../figures/00-rag-vs-finetuning-longcontext.svg"', guide)
        self.assertIn('href="notebook.html">Open the RAG Notebook →</a>', guide)
        self.assertNotIn('Jupyter', guide)
        atlas = (self.dist / 'atlas.html').read_text(encoding='utf-8')
        self.assertIn('browser-rag/notebook.html?collection=project_sources#cell-retrieval', atlas)
        self.assertIn('RAG Notebook', atlas)
        self.assertNotIn('Jupyter', atlas)

    def test_all_twenty_four_anyscale_diagrams_render_cleanly_and_embed_in_chapters(self):
        sys.path.insert(0, str(ROOT / 'scripts'))
        import render_drawio_svg as r4

        for stem in ANYSCALE_TWENTY_FOUR_STEMS:
            with self.subTest(stem=stem):
                drawio_path = ROOT / 'figures' / f'{stem}.drawio'
                svg_path = ROOT / 'figures' / f'{stem}.svg'
                self.assertTrue(drawio_path.is_file(), f'Missing drawio: {stem}')
                self.assertTrue(svg_path.is_file(), f'Missing svg: {stem}')
                self.assertTrue((self.dist / 'figures' / f'{stem}.svg').is_file())
                self.assertTrue((self.dist / 'figures' / f'{stem}.drawio').is_file())

                svg_text = svg_path.read_text(encoding='utf-8')
                self.assertIn('id="card-shadow"', svg_text)
                self.assertIn('data-bbox="', svg_text)
                self.assertIn('data-shape="', svg_text)
                self.assertNotIn('\u2197', svg_text)

                warnings = []
                r4.render_drawio_to_svg(drawio_path, overflow_warnings=warnings)
                self.assertEqual([], r4.validate_svg_and_drawio(drawio_path, svg_text, warnings))

        chapter_embeds = {
            '01-two-lifecycles.html': (
                '00-rag-vs-finetuning-longcontext',
                '01-rag-anyscale-architecture',
                '01b-online-vs-offline-lifecycles',
                '01c-anyscale-quickstart-e2e',
            ),
            '02-contracts-before-services.html': ('02-contract-api-flow',),
            '03-ranking-is-not-confidence.html': (
                '03-ranking-vs-threshold',
                '03b-query-intent-hybrid-rerank',
                '03c-query-transformation-hyde',
                '03d-biencoder-to-crossencoder-rerank',
            ),
            '04-preserve-evidence-before-embedding.html': (
                '04-utf16-span-chunking',
                '04b-chunking-strategies-comparison',
                '04c-metadata-enrichment-parent-child',
            ),
            '05-generation-is-not-verification.html': (
                '05-prompt-budget-verifier',
                '05b-lost-in-the-middle-reordering',
                '05c-grounding-citation-selfcheck',
            ),
            '06-evaluation-labels-before-scores.html': (
                '06-evaluation-taxonomy',
                '06b-eval-online-vs-batch-ray',
                '06c-rag-triad-metrics',
            ),
            '07-operational-receipts.html': ('07-browser-execution-lifecycle',),
            '08-source-bound-startup.html': ('08-source-bound-startup',),
            '09-structured-data-rag.html': ('09-structured-data-rag', '09b-text-to-sql-tool-loop'),
            '10-production-scalability.html': ('10a-heterogeneous-ingestion-ray', '10b-serving-prefix-multilevel-cache'),
        }
        for page_name, stems in chapter_embeds.items():
            html = (self.dist / page_name).read_text(encoding='utf-8')
            for stem in stems:
                self.assertIn(f'src="figures/{stem}.svg"', html, f'{stem} missing from {page_name}')
                self.assertIn(f'href="figures/{stem}.drawio"', html, f'{stem}.drawio missing from {page_name}')

    def test_clear_paper_theme_across_stylesheets_and_rendered_site(self):
        style = (self.dist / 'style.css').read_text(encoding='utf-8')
        inspector_css = (self.dist / 'browser-rag' / 'inspector.css').read_text(encoding='utf-8')
        notebook_css = (self.dist / 'browser-rag' / 'notebook.css').read_text(encoding='utf-8')
        systems_css = (ROOT / 'browser-rag' / 'systems-lab.css').read_text(encoding='utf-8')
        for css in (style, inspector_css, notebook_css, systems_css):
            self.assertNotIn('#f5f1e8', css)
            self.assertNotIn('#f6f5f0', css)
            self.assertNotIn('#1f5b42', css)
            self.assertNotIn('#1e6b4b', css)
            self.assertIn('#002fa7', css)
            self.assertIn('#fbfaf8', css)
        for path in self.dist.rglob('*.html'):
            if path.name.endswith('.archify.html'):
                continue
            html = path.read_text(encoding='utf-8')
            if 'name="theme-color"' in html:
                self.assertIn('<meta name="theme-color" content="#fbfaf8">', html, str(path.relative_to(self.dist)))
                self.assertNotIn('#f6f5f0', html, str(path.relative_to(self.dist)))
                self.assertNotIn('#f5f1e8', html, str(path.relative_to(self.dist)))


if __name__ == '__main__':
    unittest.main()
