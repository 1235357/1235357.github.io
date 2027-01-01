"""Project and lab contracts which require no build, network, browser or model."""
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from case_copy import CASE_META, revise
from project_pages import ALL_BRIEF_NAV_LINKS, PROJECT_BRIEFS, RESUME_CASE_STUDIES, render_project_brief
from publish_resume import case, reading_surface
from visual_resume import WORK


class Markup(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def elements(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]

    @property
    def destinations(self):
        return {link['href'] for link in self.elements('a') if 'href' in link}

    @property
    def ids(self):
        return [attrs['id'] for _, attrs in self.tags if 'id' in attrs]


class ProjectReaderTest(unittest.TestCase):
    def test_every_project_retains_existing_actions_and_leads_to_a_local_example(self):
        briefs = (*PROJECT_BRIEFS, *RESUME_CASE_STUDIES)
        self.assertEqual(set(CASE_META), {brief['slug'] for brief in briefs})
        featured = {work.brief: work for work in WORK}
        with TemporaryDirectory() as empty:
            for brief in briefs:
                slug = brief['slug']
                with self.subTest(project=slug):
                    raw = render_project_brief(
                        brief, output_dir=Path(empty), public_release=True,
                        has_rag_guide=True, has_agent_continue_blog=True,
                        all_briefs=ALL_BRIEF_NAV_LINKS,
                    )
                    before = case(raw, featured.get(slug))
                    hero = before.split('<div class="hero-actions">', 1)[1].split('</section>', 1)[0]
                    updated = revise(before, slug, featured.get(slug))
                    dom = Markup(updated)
                    self.assertFalse(Markup(hero).destinations - dom.destinations)
                    self.assertIn('<div class="hero-actions"><a class="primary-link" href="#sec-compare">', updated)
                    # The first example should be reachable before either full drawing.
                    order = [dom.ids.index('sec-' + part)
                             for part in ('context', 'compare', 'example', 'idea', 'verified')]
                    self.assertEqual(order, sorted(order))
                    self.assertLess(updated.index('class="case-sandbox"'), updated.index('class="sketch"'))
                    self.assertEqual(dom.ids.count('sec-compare'), 1)
                    self.assertEqual(dom.ids.count('case-demo-title'), 1)
                    for target in dom.destinations:
                        if target.startswith('#'):
                            self.assertIn(target[1:], dom.ids)
                    self.assertNotIn('Practice case', updated)
                    self.assertNotIn('Check your count', updated)
                    self.assertNotIn('Immutable local audit trail', updated)
                    if slug in featured:
                        self.assertIn(featured[slug].note_url, dom.destinations)
                    buttons = [b for b in dom.elements('button') if 'data-sb-btn' in b]
                    panels = [d for d in dom.elements('div') if 'data-sb-state' in d]
                    self.assertEqual(len(buttons), len(CASE_META[slug]['sandbox']['modes']))
                    self.assertEqual(len(buttons), len(panels))
                    for i, (button, panel) in enumerate(zip(buttons, panels)):
                        self.assertEqual(button['aria-controls'], panel['id'])
                        self.assertEqual(dom.ids.count(panel['id']), 1)
                        self.assertEqual(button['data-sb-btn'], panel['data-sb-state'])
                        self.assertEqual(button['aria-pressed'], 'true' if i == 0 else 'false')
                        self.assertEqual('hidden' in panel, i != 0)

    def test_graphs_preserve_units_and_denominators(self):
        examples = CASE_META['financial-rag']['sandbox']['modes']
        self.assertEqual([(x['col'], x['dropped'], x.get('swapped', False)) for x in examples],
                         [(0, False, False), (1, False, False), (0, True, False), (0, False, True)])
        compute, network, cloud = examples[0]['vals']
        self.assertEqual(examples[3]['vals'], (network, compute, cloud))
        for mode in examples:
            compute, network, cloud = [int(v.strip('$M').replace(',', '')) for v in mode['vals']]
            total = compute + network + (0 if mode['dropped'] else cloud)
            self.assertEqual(mode['eq'], f'${compute:,} ÷ ${total:,}')
            self.assertEqual(mode['share_pct'], f'{compute/total:.2%}')
            self.assertEqual(mode['share_w'], mode['share_pct'])
            self.assertEqual(mode['other_w'], f'{network/total:.2%}')
        for mode in CASE_META['osef-video-evidence']['sandbox']['modes']:
            for _, score, width, _ in mode['bars']:
                percentage = float(score[:-1]) if score.endswith('%') else 100 * float(score)
                self.assertAlmostEqual(float(width[:-1]), percentage)
        self.assertNotEqual(CASE_META['heterogeneous-systems']['sandbox']['kind'], 'bars')

    def test_each_lab_links_to_its_case_and_keeps_legacy_fragments(self):
        root = Path(__file__).parent / 'browser-rag'
        labs = {
            'notebook.html': ('financial-rag', ['nb-source-example', 'cell-structured', 'nb-unseen-quiz', 'h-quiz', 'nb-quiz-list']),
            'systems-lab.html': ('weflow-harness', ['sl-context-scope', 'sl-cell-osef', 'sl-cell-rbac']),
            'inspector.html': ('browser-rag-evidence-inspector', ['sample-search', 'lab-workspace', 'computation-notebook']),
        }
        for name, (project, original_ids) in labs.items():
            with self.subTest(page=name):
                raw = (root / name).read_text(encoding='utf8')
                rendered = reading_surface(raw, name, '../')
                if name == 'systems-lab.html':
                    for slug in ('heterogeneous-systems', 'osef-video-evidence'):
                        href = f'../projects/{slug}.html'
                        self.assertIn(href, Markup(raw).destinations)
                        self.assertNotIn(href + '#sec-compare', Markup(raw).destinations)
                        self.assertIn(href + '#sec-compare', Markup(rendered).destinations)
                dom = Markup(rendered)
                # Embedded labs hide the masthead. A return link in that header alone is insufficient.
                links = rendered.split('<main', 1)[1].split('</nav>', 1)[0]
                self.assertIn('class="lab-navigation lab-return"', links)
                returned = Markup(links.split('>', 1)[1])
                self.assertIn('../index.html', returned.destinations)
                self.assertIn(f'../projects/{project}.html', returned.destinations)
                self.assertTrue(all(a.get('target') == '_top' for a in returned.elements('a')))
                self.assertIn('../index.html', dom.destinations)
                self.assertIn(f'../projects/{project}.html', dom.destinations)
                self.assertTrue(any(href.startswith('../index.html#sky-') for href in dom.destinations))
                for anchor in original_ids:
                    self.assertEqual(dom.ids.count(anchor), 1)
                for target in dom.destinations:
                    if target.startswith('#'):
                        self.assertIn(target[1:], dom.ids)
                self.assertNotIn('Pattern Transfer Drill', rendered)
        self.assertNotIn('Verify Prediction', (root / 'notebook-app.mjs').read_text(encoding='utf8'))


if __name__ == '__main__':
    unittest.main()
