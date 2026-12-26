"""Reading routes, fidelity and no-runtime regression tests."""
import ast
import re
import tempfile
import unittest
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
import markdown
import build
from atlas import CROSS_PROBLEM_EDGES, render_atlas_stage, render_project_picker
from project_paths import PROJECT_PATHS
from rag_reading import (
    BEGINNER_PATH, CHAPTERS, DOCS_TREE_GROUPS, chapter_aids, guide_teaser,
    render_docs_tree, render_guide,
)

ROOT = Path(__file__).resolve().parent

class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.text = []
    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))
    def handle_data(self, data):
        if data.strip():
            self.text.append(data.strip())

def parsed(html):
    value = Elements()
    value.feed(html)
    return value

def original_html(slug):
    raw = (ROOT / 'articles' / (slug + '.md')).read_text(encoding='utf-8')
    if raw.startswith('---\n'):
        raw = raw.split('---\n', 2)[2]
    return markdown.markdown(raw, extensions=['fenced_code', 'tables', 'attr_list', 'toc'],
        extension_configs={'toc': {'toc_depth': '2-3'}})

class LatestProjectNoteTest(unittest.TestCase):
    def test_latest_note_follows_available_authored_dates_with_chapter_order_as_tie_breaker(self):
        older = 'blog-weflow-harness'
        newer = 'blog-weflow-02-rbac-ledger'
        final = 'blog-weflow-06-durable-draft'
        april = date(2026, 4, 1)
        may = date(2026, 5, 1)
        hrefs = {f'{slug}.html' for slug in (older, newer, final)}

        def links(available, dates):
            elements = parsed(render_project_picker(available, dates)).elements
            return {attrs['data-latest-project']: attrs['href'] for tag, attrs in elements
                    if tag == 'a' and 'data-latest-project' in attrs}

        self.assertEqual(links(hrefs, {older: april, newer: may, final: may}),
                         {'weflow': f'{final}.html'})
        self.assertEqual(links(hrefs - {f'{final}.html'}, {older: april, newer: may, final: may}),
                         {'weflow': f'{newer}.html'})
        self.assertEqual(links(hrefs, {older: may, newer: april}), {})
        self.assertEqual(links(hrefs, {}), {})


class NotebookGuideTest(unittest.TestCase):
    def test_guide_explains_the_fixed_steps_and_the_scope_of_the_scores(self):
        for public in (False, True):
            with self.subTest(public_release=public):
                html = render_guide(public_release=public)
                hero = html.split('<div class="reading-actions">', 1)[1].split('</div>', 1)[0]
                self.assertTrue(hero.startswith(
                    '<a class="reading-button" href="notebook.html">Open the RAG Notebook →</a>'
                ))
                self.assertIn('href="../01-two-lifecycles.html">Start Ch 01</a>', hero)
                self.assertIn('href="#reading-path">Five-step path</a>', hero)
                card = html.split('<section class="rag-launch-card"', 1)[1].split('</section>', 1)[0]
                self.assertIn('Each of the eight cells runs a built-in step in your browser.', card)
                self.assertIn('You can change the question and settings. The code is fixed.', card)
                self.assertIn('Cell 8 checks 48 questions against 64 bundled sample documents.', card)
                self.assertIn('Public project notes and files you add stay outside this test.', card)
                self.assertEqual(re.findall(r'<li><span>(\d+)</span>', card), list('12345678'))
                self.assertIn('href="notebook.html#nb-source-example">Find the WeFlow example</a>', card)
                self.assertIn('href="notebook.html#cell-eval">Cell 8 · Review the scores', html)
                self.assertIn('href="notebook.html#cell-structured">Cell 6 · Check the table', html)
                self.assertNotRegex(html + guide_teaser(), r'(?i)jupyter|zero downloads|execute instantly|verified answer')

    def test_guide_without_notebook_has_one_start_and_no_phantom_workspace(self):
        html = render_guide(has_notebook=False)
        self.assertEqual(html.count('>Start Ch 01</a>'), 1)
        self.assertIn('href="inspector.html">Open the WebGPU PDF Lab</a>', html)
        self.assertNotIn('rag-launch-card', html)
        self.assertNotIn('8 interactive cells', html)
        self.assertNotIn('notebook.html', html + render_docs_tree(has_notebook=False))


class RAGReadingTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='.dist-stage-reading-test-', dir=ROOT)
        self.addCleanup(self.temporary.cleanup)
        self.output = Path(self.temporary.name)
        # Only the output needed for rendering. No fixture is a runtime claim.
        def copy_stub(root, output, **kwargs):
            (output / 'browser-rag').mkdir()
            (output / 'browser-rag' / 'inspector.html').write_text('<html><nav class="lab-navigation" aria-label="Project navigation"></nav></html>', encoding='utf-8')
            (output / 'browser-rag' / 'notebook.html').write_text(
                '<html>'
                '<button id="nb-source-example"></button>'
                '<section id="cell-corpus"></section><section id="cell-chunking"></section>'
                '<section id="cell-vectors"></section><section id="cell-retrieval"></section>'
                '<section id="cell-context"></section><section id="cell-structured"></section>'
                '<section id="cell-generation"></section><section id="cell-eval"></section>'
                '</html>',
                encoding='utf-8',
            )
        with patch.object(build, 'copy_browser_assets', copy_stub):
            build.render_site(ROOT, self.output, public_release=True)

    def test_fixture_text_io_explicitly_uses_utf8(self):
        # Catch locale-dependent reads before Windows decodes UTF-8 as cp1252.
        source = Path(__file__).read_text(encoding='utf-8')
        for node in ast.walk(ast.parse(source)):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in ('read_text', 'write_text')):
                encoding = next((x.value for x in node.keywords if x.arg == 'encoding'), None)
                self.assertIsInstance(encoding, ast.Constant, f'Line {node.lineno}')
                self.assertEqual(encoding.value, 'utf-8', f'Line {node.lineno}')

    def test_directory_route_is_built_with_no_automatic_model_or_iframe(self):
        html = (self.output / 'browser-rag/index.html').read_text(encoding='utf-8')
        self.assertIn('No model runs on this page', html)
        elements = parsed(html).elements
        self.assertFalse(any(tag == 'iframe' for tag, _ in elements))
        scripts = [attrs.get('src', '') for tag, attrs in elements if tag == 'script']
        self.assertEqual(len(scripts), 1)
        self.assertRegex(scripts[0], r'^\.\./portfolio-demo\.mjs\?v=[0-9a-f]{16}$')
        self.assertIn('MiniLM', html)
        self.assertIn('Qwen', html)
        self.assertIn('BGE', html)
        self.assertIn('TF-IDF', html)
        self.assertIn('This baseline returns evidence without generating answers.', html)
        self.assertIn('Fictional teaching example', html)
        self.assertIn('unseen financial questions', html)
        self.assertIn('class="rag-launch-card"', html)
        self.assertIn('href="notebook.html">Open the RAG Notebook →</a>', html)
        self.assertIn('Cell 8 checks 48 questions against 64 bundled sample documents.', html)
        self.assertIn('data-doc-key="rag-notebook">RAG Notebook</a>', html)
        self.assertNotIn('Jupyter', html)
        # The fixture has a notebook but no systems lab, so this is the single-card directory.
        directory = (self.output / 'blog.html').read_text(encoding='utf-8')
        self.assertIn('<div class="journal-lab-card"><h3>RAG Notebook</h3>', directory)
        self.assertIn('href="browser-rag/notebook.html">Open the RAG Notebook →</a>', directory)
        self.assertNotIn('Jupyter', directory)
        self.assertIn('loading="eager" decoding="async"', html)
        self.assertNotIn('loading="lazy"', html)

    def test_guide_matches_the_build_generation_profile(self):
        local = render_guide()
        public = render_guide(public_release=True)
        self.assertIn('Qwen generation is disabled in this local build', local)
        self.assertNotIn('816 MB', local)
        self.assertIn('optional Qwen answer drafts in this public build', public)
        self.assertIn('816 MB', public)
        default_output = self.output / 'local-profile'
        default_output.mkdir()
        def copy_stub(root, output, **kwargs):
            (output / 'browser-rag').mkdir()
            (output / 'browser-rag/inspector.html').write_text('<html></html>', encoding='utf-8')
        with patch.object(build, 'copy_browser_assets', copy_stub):
            build.render_site(ROOT, default_output, public_release=False)
        self.assertIn('Qwen generation is disabled in this local build',
                      (default_output / 'browser-rag/index.html').read_text(encoding='utf-8'))

    def test_exercise_does_not_reveal_the_answer_before_disclosure(self):
        html = render_guide()
        table = html.split('<table>', 1)[1].split('</table>', 1)[0]
        self.assertIn('<td>240</td><td>180</td>', table)
        self.assertNotIn('example-value', html)
        answer = html.split('<summary>Check your reasoning</summary>', 1)[1]
        self.assertIn('240 million dollars', answer)

    def test_wide_figure_chapters_keep_outline_without_repeated_return_links(self):
        for slug in CHAPTERS:
            html = (self.output / (slug + '.html')).read_text(encoding='utf-8')
            h2_count = len(re.findall(r'<h2(?:[ >])', html))
            self.assertGreater(h2_count, 0)
            self.assertNotIn('class="section-return"', html)
            self.assertIn('aria-label="Article sections"', html)
            self.assertIn('id="main-content"', html)

    def test_lab_has_a_way_back_to_the_reading_guide(self):
        html = (self.output / 'browser-rag/inspector.html').read_text(encoding='utf-8')
        self.assertIn('<a href="index.html" target="_top">Reading guide</a>', html)
        self.assertEqual(html.count('<a href="notebook.html" target="_top">RAG Notebook</a>'), 1)
        self.assertNotIn('Jupyter', html)
        self.assertIn('<a href="../blog.html" target="_top">Blog</a>', html)

    def test_curriculum_pages_render_docs_tree_and_breadcrumbs(self):
        for rel in (
            'blog.html',
            'journal.html',
            'browser-rag/index.html',
            'qwen-serving-cutover.html',
            'agent-continue-blog.html',
            *(f'{slug}.html' for slug in CHAPTERS),
        ):
            with self.subTest(page=rel):
                html = (self.output / rel).read_text(encoding='utf-8')
                self.assertIn('class="docs-tree"', html)
                self.assertIn('class="docs-utility-slot"', html)
                self.assertIn('data-pillar-accordion', html)
                self.assertIn('>Reading library</a>', html)
                self.assertIn('>Project map</a>', html)
                expanded = {
                    attrs['data-pillar'] for tag, attrs in parsed(html).elements
                    if tag == 'details' and 'data-pillar' in attrs and 'open' in attrs
                }
                expected = ({
                    'qwen-serving-cutover.html': 'strata',
                    'agent-continue-blog.html': 'agent-continue',
                }.get(rel, 'rag'))
                self.assertEqual(expanded, set() if rel in ('blog.html', 'journal.html') else {expected})
                self.assertNotIn('Qwen2.5-3B Serving', html)
                self.assertIn('class="reading-breadcrumb"', html)
                self.assertIn('aria-current="page"', html)
                self.assertIn('class="mobile-reading-nav"', html)
                self.assertIn('class="mobile-project-nav"', html)
                if rel in ('blog.html', 'journal.html', 'browser-rag/index.html'):
                    self.assertNotIn('class="mobile-outline"', html)
                else:
                    self.assertIn('class="mobile-outline"', html)
                self.assertLess(
                    html.index('class="mobile-project-nav"'),
                    html.index('class="docs-tree"', html.index('class="mobile-project-nav"')),
                )

    def test_project_picker_map_and_sidebar_use_the_same_reading_paths(self):
        expected = [project['id'] for project in PROJECT_PATHS]
        library = parsed((self.output / 'blog.html').read_text(encoding='utf-8')).elements
        atlas = parsed((self.output / 'atlas.html').read_text(encoding='utf-8')).elements
        picker = [a['data-project-path'] for tag, a in library if tag == 'a' and 'data-project-path' in a]
        filters = [a['data-atlas-filter'] for tag, a in atlas
                   if tag == 'button' and a.get('data-atlas-filter') not in (None, 'all')]
        branches = [a['data-pillar'] for tag, a in library
                    if tag == 'details' and 'data-pillar' in a]
        self.assertEqual(picker, expected)
        latest = {attrs['data-latest-project']: attrs['href'] for tag, attrs in library
                  if tag == 'a' and 'data-latest-project' in attrs}
        # Derive the expected link independently from source dates. Later
        # chapters win ties. The first chapter already has a direct link.
        sources = {p.stem: p for folder in ('articles', 'project_blogs')
                   for p in (ROOT / folder).glob('*.md')}
        for project in PROJECT_PATHS:
            dated = []
            for order, (slug, _, href, *rest) in enumerate(project['chapters']):
                if slug in sources and (self.output / href).is_file():
                    _, created, updated, _ = build.read_article_source(sources[slug])
                    if updated or created:
                        dated.append((updated or created, order, href))
            if dated:
                _, position, href = max(dated)
                self.assertEqual(latest.get(project['id']), href if position else None,
                                 project['id'])
        index = (self.output / 'blog.html').read_text(encoding='utf-8')
        zebra_card = next(card for card in index.split('</article>') if 'data-blog-project="zebra"' in card)
        self.assertIn('datetime="2026-12-02"', zebra_card)
        self.assertNotIn('datetime="2026-12-11"', zebra_card)
        self.assertEqual(filters, expected)
        self.assertEqual(branches, expected * 2)
        cards = [a['data-blog-project'] for tag, a in library
                 if tag == 'article' and 'data-blog-project' in a]
        self.assertEqual(cards[:len(expected)], expected)
        self.assertEqual(len(cards), sum(len(project['chapters']) for project in PROJECT_PATHS))

    def test_atlas_relates_real_chapters_and_omits_unavailable_pairs(self):
        atlas = (self.output / 'atlas.html').read_text(encoding='utf-8')
        relationships = atlas.split('id="atlas-relationships"', 1)[1].split('</ul>', 1)[0]
        elements = parsed(atlas).elements
        self.assertIn('aria-controls="atlas-relationships"', atlas)
        self.assertIn(('rag', 'weflow'), {
            (attrs.get('data-from'), attrs.get('data-to')) for tag, attrs in elements if tag == 'path'
        })
        by_slug = {slug: (project['id'], href) for project in PROJECT_PATHS
                   for slug, _, href, _ in project['chapters']}
        covered = set()
        for origin, target, _, left, right in CROSS_PROBLEM_EDGES:
            for owner, slug in ((origin, left), (target, right)):
                self.assertEqual(by_slug[slug][0], owner)
                self.assertIn(f'href="{by_slug[slug][1]}"', relationships)
                self.assertTrue((self.output / by_slug[slug][1]).is_file())
                covered.add(owner)
        self.assertEqual(covered, {project['id'] for project in PROJECT_PATHS})
        partial = render_atlas_stage(available_pages={'03-ranking-is-not-confidence.html'})
        self.assertNotIn('data-atlas-cross', partial)

    def test_each_individual_project_opens_only_its_branch_in_the_sidebar_and_has_a_map_node(self):
        individual_pages = {
            'osef': 'blog-osef-video-evidence.html',
            'llava-gi': 'blog-llava-gi.html',
            'zebra': 'blog-zebra-techdocs.html',
            'cs496': 'blog-cs496-evidence-agent.html',
            'debate': 'blog-debate-engine.html',
            'reviewreceipt': 'blog-reviewreceipt-blind.html',
            'newspulse': 'blog-newspulse-cs310.html',
            'writing': 'blog-academic-writing-skill.html',
        }
        atlas = parsed((self.output / 'atlas.html').read_text(encoding='utf-8')).elements
        map_paths = {attrs['data-atlas-filter'] for tag, attrs in atlas
                     if tag == 'button' and 'data-atlas-filter' in attrs}
        self.assertTrue(individual_pages.keys() <= map_paths)
        self.assertNotIn('research', map_paths)
        for branch, page in individual_pages.items():
            with self.subTest(page=page):
                contents = (self.output / page).read_text(encoding='utf-8')
                opened = {attrs['data-pillar'] for tag, attrs in parsed(contents).elements
                          if tag == 'details' and 'data-pillar' in attrs and 'open' in attrs}
                self.assertEqual(opened, {branch})

    def test_nested_header_footer_and_styles_point_to_the_root(self):
        html = (self.output / 'browser-rag/index.html').read_text(encoding='utf-8')
        links = [attrs.get('href') for tag, attrs in parsed(html).elements if tag in ('a', 'link')]
        for required in ('../index.html', '../index.html#projects', '../atlas.html', '../index.html#demo',
                         '../blog.html', '../SITE-LICENSE.txt', 'inspector.html', 'notebook.html'):
            self.assertIn(required, links)
        self.assertTrue(any(x.startswith('../style.css?v=') for x in links if x))
        self.assertNotIn('style.css', links)
        self.assertNotIn('SITE-LICENSE.txt', links)

    def test_reading_order_is_distinct_from_publication_numbering(self):
        self.assertEqual([slug[:2] for slug in BEGINNER_PATH], ['01', '04', '03', '05', '06'])
        sidebar_chapters = [
            key[:2] for _, items in DOCS_TREE_GROUPS for _, _, key in items if key[:2].isdigit()
        ]
        self.assertEqual(sidebar_chapters, [f'{n:02d}' for n in range(1, 11)])
        html = render_guide()
        self.assertIn('Each keeps its original chapter number. The lab has its own sequence of steps.', html)
        self.assertEqual(re.findall(r'<a class="path-card" href="\.\./([^"]+)\.html">', html),
                         list(BEGINNER_PATH))
        for n, slug in enumerate(BEGINNER_PATH[:-1]):
            self.assertIn(f'href="{BEGINNER_PATH[n + 1]}.html"', chapter_aids(slug)[1])

    def test_every_chapter_has_reachable_first_pass_and_preserved_ids_and_iframes(self):
        for slug in CHAPTERS:
            with self.subTest(slug=slug):
                current = (self.output / (slug + '.html')).read_text(encoding='utf-8')
                before = parsed(original_html(slug))
                after = parsed(current)
                current_ids = {a['id'] for _, a in after.elements if 'id' in a}
                original_ids = {a['id'] for _, a in before.elements if 'id' in a}
                self.assertIn('applied-in-my-project', current_ids)
                self.assertTrue(original_ids <= current_ids)
                self.assertEqual([(a.get('src') + '&embed=1' if re.fullmatch(r'figures/[a-z0-9-]+\.archify\.html\?theme=light', a.get('src', '')) else a.get('src')) for t, a in before.elements if t == 'iframe'],
                                 [a.get('src') for t, a in after.elements if t == 'iframe'])
                for anchor, _ in CHAPTERS[slug][3]:
                    self.assertIn(anchor, current_ids)
                    self.assertIn(f'href="#{anchor}"', current)
                for text in before.text:
                    self.assertIn(text, after.text)
                self.assertIn('aria-label="Continue reading"', current)
                self.assertIn('href="browser-rag/index.html"', current)
                self.assertIn('href="browser-rag/inspector.html"', current)

    def test_guide_local_links_and_fragments_resolve_without_directory_exceptions(self):
        guide = self.output / 'browser-rag/index.html'
        refs = build.PageReferences()
        refs.feed(guide.read_text(encoding='utf-8'))
        from urllib.parse import urlsplit
        for target in refs.targets:
            url = urlsplit(target)
            if url.scheme or url.netloc:
                continue
            path = (guide.parent / url.path).resolve() if url.path else guide
            # License is copied by the full build, outside render_site.
            if path.name == 'SITE-LICENSE.txt':
                continue
            self.assertTrue(path.is_file(), target)
            if url.fragment:
                ids = build.PageReferences()
                ids.feed(path.read_text(encoding='utf-8'))
                self.assertIn(url.fragment, ids.ids, target)

    def test_tables_have_a_keyboard_scroll_region_and_original_cells(self):
        html = (self.output / '04-preserve-evidence-before-embedding.html').read_text(encoding='utf-8')
        regions = [a for t, a in parsed(html).elements if a.get('class') == 'reading-table']
        self.assertGreater(len(regions), 0)
        self.assertTrue(all(a.get('tabindex') == '0' and a.get('role') == 'region' for a in regions))
        self.assertIn('240', html)
        self.assertIn('180', html)

    def test_guide_without_portfolio_prefixes_its_journal_link(self):
        html = build.render_page('Guide', render_guide(), path_prefix='../',
                                 stylesheet_href='../style.css')
        self.assertIn('href="../index.html">Engineering Blogs', html)

    def test_kunling_diagrams_and_anyscale_references_across_chapters_01_to_06(self):
        guide = (self.output / 'browser-rag/index.html').read_text(encoding='utf-8')
        self.assertIn('https://docs.anyscale.com/rag', guide)
        self.assertIn('https://www.anyscale.com/blog/rag-pipelines-how-to', guide)
        expected_figures = {
            '01-two-lifecycles': '01-rag-anyscale-architecture',
            '02-contracts-before-services': '02-contract-api-flow',
            '03-ranking-is-not-confidence': '03-ranking-vs-threshold',
            '04-preserve-evidence-before-embedding': '04-utf16-span-chunking',
            '05-generation-is-not-verification': '05-prompt-budget-verifier',
            '06-evaluation-labels-before-scores': '06-evaluation-taxonomy',
        }
        import sys
        sys.path.insert(0, str(ROOT / 'scripts'))
        import render_drawio_svg as render_v2
        for slug, fig_stem in expected_figures.items():
            with self.subTest(slug=slug):
                html = (self.output / f'{slug}.html').read_text(encoding='utf-8')
                self.assertIn('<figure class="kunling-figure"', html)
                self.assertIn('class="diagram-scroll-frame"', html)
                self.assertIn(f'src="figures/{fig_stem}.svg"', html)
                self.assertIn(f'href="figures/{fig_stem}.drawio"', html)
                if slug == '01-two-lifecycles':
                    self.assertIn('Follow the top lane from one filing to saved passages', html)
                    self.assertIn('href="browser-rag/notebook.html#first-search"', html)
                self.assertIn('id="system-functional-decomposition-diagram-nodes-1-6"', html)
                captions = re.findall(r'<figcaption>.*?</figcaption>', html, re.S)
                self.assertTrue(any(f'href="figures/{fig_stem}.drawio"' in c for c in captions))
                self.assertNotIn('\u2197', html)
                for cap in captions:
                    self.assertNotIn('`', cap)
                drawio_path = ROOT / 'figures' / f'{fig_stem}.drawio'
                svg_text = (ROOT / 'figures' / f'{fig_stem}.svg').read_text(encoding='utf-8')
                self.assertIn('id="card-shadow"', svg_text)
                self.assertIn('data-bbox="', svg_text)
                self.assertIn('data-shape="', svg_text)
                warnings = []
                render_v2.render_drawio_to_svg(drawio_path, overflow_warnings=warnings)
                self.assertEqual([], render_v2.validate_svg_and_drawio(drawio_path, svg_text, warnings))

if __name__ == '__main__':
    unittest.main()
