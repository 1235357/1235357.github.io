"""Exercise the final distribution layer separately from the source compiler."""
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import build
from publish_resume import compose
from visual_resume import WORK, BOOK, neighbours


class Delivery(unittest.TestCase):
    def test_file_text_needs_one_matching_record(self):
        page = self.read('projects/agent-continue.html')
        self.assertEqual(page.count('id="read-receipt"'), 1)
        self.assertIn('agent-continue-blog.html#read-receipt', page)
        self.assertEqual(page.count('name="read-log"'), 2)
        self.assertNotIn('{_MAP_PATHS', page)
        self.assertIn('Neither result identifies the chat', page)
        self.assertIn('leaves the result unconfirmed', page)

    def test_switching_episodes_does_not_establish_playback(self):
        page = self.read('projects/spartina-studio.html')
        self.assertIn('06-evaluation-labels-before-scores.html#episode-switch', page)
        self.assertIn('B needs its own reply', page)
        self.assertIn('open PR #170 (not yet merged)', page)
        self.assertNotIn('Ep02 plays cleanly', page)

    def test_share_replays_do_not_report_the_subtotal_as_an_answer(self):
        page = self.read('projects/financial-rag.html')
        self.assertEqual(re.findall(r'Browser lookup · replay</span><strong>([^<]+)', page),
                         ['75.84%', '69.39%', 'No share · missing Cloud', '14.78%'])
        self.assertIn('Two divisions · $11,240 ÷ $13,430', page)
        swapped = page.split('data-sb-state="3"', 1)[1].split('</figure>', 1)[0]
        self.assertEqual(re.findall(r'<ins>(.*?)</ins>', swapped), ['$2,190', '$11,240'])
        self.assertIn('$2,190 ÷ $14,820', swapped)
        self.assertIn('09-structured-data-rag.html#cell-trace', swapped)

    def test_case_design_routes(self):
        for project, chapter in {
            'financial-rag': '09-structured-data-rag.html#system-design',
            'agent-continue': 'agent-continue-blog.html#system-design',
            'weflow-harness': 'blog-weflow-02-rbac-ledger.html#system-design',
            'spartina-studio': '06-evaluation-labels-before-scores.html#camera-rim',
            'browser-rag-evidence-inspector': '06-evaluation-labels-before-scores.html#system-design',
            'heterogeneous-systems': 'qwen-serving-cutover.html#system-design',
            'qwen-tool-call-controller': 'qwen-serving-cutover.html#cost-breakdown',
        }.items():
            with self.subTest(project=project):
                page = self.read(f'projects/{project}.html')
                self.assertEqual(page.count('id="system-design"'), 1)
                self.assertIn('href="#system-design"', page)
                self.assertIn(f'href="{BOOK}{chapter}"', page)
                self.assertEqual(page.count('aria-controls="component-detail"'), 4)
                self.assertIn('id="component-detail" role="status"', page)

    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory(prefix='.dist-stage-folio-',dir=build.ROOT)
        cls.addClassCleanup(temp.cleanup)
        cls.stage = Path(temp.name)
        def laboratory_fixture(root,output,**kwargs):
            lab=output/'browser-rag'
            lab.mkdir()
            for name in ('inspector','notebook','systems-lab'):
                # Read the real lab headers so the public navigation transforms are exercised.
                source = root / 'browser-rag' / (name + '.html')
                (lab / source.name).write_bytes(source.read_bytes())
        with patch.object(build, 'copy_browser_assets', laboratory_fixture):
            build.render_site(build.ROOT,cls.stage,public_release=True)
        compose(build.ROOT,cls.stage,build.guard_path)

    def read(self,name):
        return (self.stage/name).read_text(encoding='utf8')

    def test_case_dates_wrap_as_a_unit_separate_from_the_role(self):
        cases = sorted((self.stage / 'projects').glob('*.html'))
        periods = 0
        for case in cases:
            page = case.read_text(encoding='utf8')
            if '<p class="availability">' in page:
                with self.subTest(project=case.stem):
                    self.assertRegex(page, r'<p class="availability"><strong>[^<]+</strong> <span class="case-period">[^<]+</span></p>')
                    periods += 1
        self.assertGreaterEqual(periods, 15)

    def test_camera_rim_points_to_the_actual_comparison(self):
        dest = BOOK + '06-evaluation-labels-before-scores.html#camera-rim'
        self.assertIn('href="' + dest + '"', self.read('projects/spartina-studio.html'))
        self.assertNotIn(dest, self.read('index.html'))
        self.assertIn('id="sky-spartina-studio"', self.read('index.html'))

    def test_case_and_demo_open_the_same_passage(self):
        home = self.read('index.html')
        for work in WORK:
            with self.subTest(project=work.brief):
                expected = BOOK + work.chapter + '.html' + work.note_fragment
                case = self.read('projects/' + work.brief + '.html')
                actions = re.findall(r'<a href="([^"]+)">Read my notes ↗</a>', case)
                self.assertEqual(actions, [expected])
                self.assertIn('href="' + expected + '"', home)

    def test_each_illustrated_shortcut_targets_a_distinct_demo(self):
        import xml.etree.ElementTree as ET
        html = self.read("index.html")
        aside = html.split('<aside class="jump-work"', 1)[1].split('</aside>', 1)[0]
        targets = re.findall(r'<a href="#([\w-]+)"', aside)
        self.assertEqual(targets, ["weflow-harness", "agent-continue", "qwen-tool-call-controller"])
        for key in targets:
            self.assertIn(f'<section id="{key}" class="example ', html)
        sketches = re.findall(r'<svg class="task-sketch".*?</svg>', aside, re.S)
        self.assertEqual(len(set(sketches)), 3)
        for svg in sketches:
            self.assertEqual(ET.fromstring(svg).get("aria-hidden"), "true")
        self.assertIn(".jump-work a", self.read("resume.js"))

    def test_project_sketches_have_a_text_equivalent_and_keep_claims_in_scope(self):
        import xml.etree.ElementTree as ET
        home = self.read('index.html')
        sketches = re.findall(r'<figure class="work-sketch">(.*?)</figure>', home, re.S)
        self.assertEqual(len(sketches), len(WORK))
        self.assertEqual(len(set(sketches)), len(WORK))
        for sketch in sketches:
            picture = ET.fromstring('<figure>' + sketch + '</figure>')
            self.assertEqual(picture.find('svg').get('aria-hidden'), 'true')
            self.assertTrue(picture.findtext('figcaption').strip())
        for claim in ('No dup send', 'usable quorum', 'held-out split', 'never ask a customer'):
            self.assertNotIn(claim, home)
        self.assertIn('correct refusal', home)
        self.assertIn('two replies', home.lower())
        self.assertIn('coding agents', home)
        self.assertEqual(home.count('class="dir-sketch"'), 7)

    def test_lead_scorecard_is_a_prototype_across_all_entry_points(self):
        case = self.read('projects/wku-overseas-lead-qualification.html')
        for text in (case, self.read('universe-graph.js'), self.read('case-cosmos.js')):
            self.assertIn('Sales Lead Review', text)
            self.assertNotIn('Overseas Lead', text)
        self.assertIn('University–Industry Prototype', case)
        self.assertIn('Technical contributor', case)
        self.assertNotIn('Agent Engineer · WKU', case)

    def test_comparison_matches_the_demo_without_renumbering_saved_cases(self):
        html = self.read('index.html')
        for slug, targets in (
            ('qwen-tool-call-controller', (0, 1, 2)),
            ('agent-continue', (0, 1, 3)),
            ('weflow-harness', (0, 1, 2)),
        ):
            section = html.split(f'<section id="{slug}"', 1)[1].split('</section>', 1)[0]
            path = f'projects/{slug}.html'
            case = self.read(path)
            self.assertEqual(section.count('data-comparison'), 1)
            for n, i in enumerate(targets):
                self.assertIn(f'data-target-{n}="{path}#case-state-{i}"', section)
                self.assertEqual(case.count(f'id="case-state-{i}"'), 1)
        bridge = self.read('projects/agent-continue.html')
        for index, text in ((2, 'Local echo only'), (3, 'SSH timed out')):
            self.assertRegex(bridge, f'data-sb-btn="{index}"[^>]*>{text}</button>')

    def test_current_bridge_figures_and_links(self):
        content = self.read("projects/agent-continue.html")
        self.assertIn('class="technical-figures"', content)
        self.assertIn('tests/task-pool-tests.mjs', content)
        for stem in ("architecture", "system-architecture", "transport-recovery", "l1-l6-selftest"):
            for ext in ("svg", "excalidraw"):
                artifact = self.read(f"figures/agent-continue-{stem}.{ext}")
                self.assertIn("v6.8.6", artifact)
                self.assertNotIn("v6.3.0", artifact)
                self.assertNotIn("v5.9.1", artifact)
        for route in ("agent-continue.html", "figures/agent-continue-architecture.html"):
            self.assertNotIn("SSH hop, and remote Linux host", self.read(route))

    def project_cases(self):
        from case_copy import CASES
        projects = {p.stem: p for p in (self.stage / 'projects').glob('*.html')}
        self.assertEqual(len(CASES), 15)
        self.assertEqual(set(projects), set(CASES) | {'grass', 'wku-ecommerce-agent'})
        return [projects[slug] for slug in CASES]

    def test_deployment_is_an_example_within_the_public_harness(self):
        home = self.read('index.html')
        self.assertIn('WeFlow Harness · Self-hosted', home)
        self.assertNotIn('projects/grass.html', home)
        self.assertNotIn('Grass', home)
        self.assertNotIn('"grass"', self.read('universe-graph.js'))
        self.assertIn("aliasToUid.set('grass', 'weflow-harness')", self.read('sky.js'))
        old = self.read('projects/grass.html')
        dest = 'weflow-harness.html#deployment-replay'
        self.assertIn(f'location.replace("{dest}")', old)
        self.assertIn(f'<link rel="canonical" href="{dest}">', old)
        self.assertIn(f'content="0; url={dest}"', old)
        for path in self.project_cases():
            case = path.read_text(encoding='utf8')
            self.assertEqual(case.count('id="deployment-replay"'), int(path.stem == 'weflow-harness'))
            self.assertNotIn('Spartina-Technology/Grass', case)
        case = self.read('projects/weflow-harness.html')
        self.assertIn('href="#deployment-replay"', case)
        self.assertIn('Synthetic replay', case)
        self.assertIn('Private deployment', case)
        self.assertIn('weflow-harness/blob/main/DEPLOY.md', case)
        self.assertIn('weflow-harness/blob/main/examples/receipt_replay.py', case)
        deployment = case.split('id="deployment-replay"', 1)[1].split('How does this compare with a scheduled post?', 1)[0]
        self.assertEqual(deployment.count('href="https://1235357.github.io/weflow-harness/pickup.html"'), 1)
        self.assertIn('id="pickup-example"', deployment)
        self.assertIn('id="reconnect-example"', deployment)
        self.assertEqual(deployment.count('href="https://1235357.github.io/weflow-harness/reconnect.html"'), 1)
        self.assertIn('weflow-harness/blob/self-host-v1.3.9/docs/RECONNECT.md', deployment)
        for guide in ('LOCAL-INBOX.md', 'CASE-RESTART.md'):
            self.assertEqual(deployment.count(f'href="https://github.com/1235357/weflow-harness/blob/main/docs/{guide}"'), 1)
        self.assertIn('Neither action sends a chat message.', deployment)
        self.assertIn('We left the service running', deployment)
        self.assertIn('weflow/distribution/growth_registry.py#L249-L287', case)
        self.assertIn('../grass.js?v=', case)
        self.assertIn('../grass.css?v=', case)
        for state in ('lost', 'foreign', 'matched'):
            self.assertEqual(case.count(f'id="receipt-{state}"'), 1)
            self.assertEqual(case.count(f'aria-controls="receipt-{state}"'), 1)
        self.assertIn('#deployment-replay [hidden]{display:none}', self.read('grass.css'))

    def test_editable_cases(self):
        for path in self.project_cases():
            with self.subTest(project=path.name):
                content = path.read_text(encoding='utf8')
                slug = path.stem
                # 3-column Planetary Horizon desk with neighboring planet limbs
                self.assertIn('class="planet-desk"', content)
                self.assertIn('wing-prev', content)
                self.assertIn('wing-next', content)
                self.assertIn('horizon-planet is-prev', content)
                self.assertIn('horizon-planet is-next', content)
                # All 5 learning-view semantic tags present
                for role in ('c', 'e', 'd', 't', 'v'):
                    self.assertIn(f'class="passage" data-role="{role}"', content)
                # Both Figure 1 (<slug>) and Figure 2 (<slug>-flow) Excalidraw sketches
                sketch_figures = re.findall(r'<figure\s+class="[^"]*\bsketch\b[^"]*"', content)
                self.assertEqual(len(sketch_figures), 2)
                self.assertEqual(content.count('class="sketch-scroll"'), 2)
                for stem in (slug, f'{slug}-flow'):
                    self.assertIn(f'{stem}.svg?v=', content)
                    self.assertIn(f'{stem}.excalidraw?v=', content)
                    self.assertIn('svg-source:excalidraw', self.read(f'{stem}.svg'))
                    for extension in ('svg', 'excalidraw'):
                        diagram = self.read(f'{stem}.{extension}').casefold()
                        self.assertNotIn('yingda', diagram, stem)
                        self.assertNotIn('zero state loss', diagram, stem)
                        self.assertNotIn('critique implementation score', diagram, stem)
                    scene = json.loads(self.read(f'{stem}.excalidraw'))
                    self.assertEqual(scene['type'], 'excalidraw')
                    self.assertEqual(scene.get('version'), 2)
                    self.assertTrue(scene['elements'])
                    self.assertEqual(len(scene['elements']), len({e['id'] for e in scene['elements']}))
                self.assertLess(content.index('class="sketch"'), content.index('id="project-summary"'))
                self.assertLess(content.index(f'{slug}-flow.svg?v='), content.index('id="project-summary"'))
                # Inline interactive sandbox, cosmos/graph scripts, un-hidden body, zero em-dashes
                self.assertIn('class="case-sandbox"', content)
                for asset in ('../case-cosmos.js?v=', '../universe-graph.js?v=', '../sky-index.js?v=', '../resume.js?v='):
                    self.assertIn(asset, content)
                self.assertNotIn('<details class="background"', content)
                self.assertNotIn('<summary>Full architecture</summary>', content)
                self.assertNotIn('\u2014', content)
        zebra = self.read('projects/zebra-techdocs.html')
        self.assertIn('CS 496 prototype author', zebra)
        self.assertIn('Dec 2026', zebra)
        artisk = self.read('projects/artisk-agent-product.html')
        self.assertIn('My teammates and I wrote 41 checks', artisk)
        self.assertIn('I already sent the documents', artisk)
        self.assertNotIn('41 checks · PASS', artisk)
        self.assertNotIn('41 checks blocking', artisk)
        self.assertNotIn('Eliminated state loss', artisk)
        self.assertIn(BOOK+'blog-strata-01-moe-offload.html',self.read('projects/heterogeneous-systems.html'))
        spartina = self.read('projects/spartina-studio.html')
        self.assertIn('https://studio.spartina.tech/customize', spartina)
        self.assertIn('lighting and a soft contact shadow in PR #99', spartina)
        self.assertIn('page description in #97', spartina)
        self.assertIn('empty product cards in #98', spartina)
        self.assertNotIn('lighting and shadow in PR #97', spartina)
        self.assertIn('Yingda Yu', spartina)
        self.assertIn('Spartina Technology', spartina)
        self.assertIn('two serial Playwright groups', spartina)
        self.assertIn('The team reported 2,417 automated tests for V27', spartina)
        self.assertIn('519 → 451 DPI', spartina)
        self.assertIn('512 → 445 DPI', spartina)
        self.assertIn('open PR #170 (not yet merged)', spartina)
        self.assertIn('spartina-v26-cinema-curator-gate.svg', spartina)
        self.assertIn('PRs #97', spartina)
        leads = self.read('projects/wku-overseas-lead-qualification.html')
        self.assertIn('href="artisk-agent-product.html"', leads)
        self.assertNotIn('href="spartina-studio.html"', leads)
        self.assertNotIn('Related project · 3D product customization', leads)
        self.assertNotIn('wku-ecommerce-agent.html', leads)
        retired = (self.stage / 'projects' / 'wku-ecommerce-agent.html').read_text(encoding='utf8')
        self.assertIn('location.replace("../index.html#projects")', retired)
        self.assertIn('name="robots" content="noindex"', retired)
        self.assertNotIn('inventory', retired.lower())
        self.assertFalse(list(self.stage.glob('wku-ecommerce-agent*')))

    def test_architecture_sources_and_counts(self):
        sources = sorted((build.ROOT / 'figures').glob('*.excalidraw'))
        self.assertGreaterEqual(len(sources), 11)
        for source in sources:
            with self.subTest(source=source.name):
                asset = self.stage / 'figures' / source.name
                self.assertEqual(source.read_bytes(), asset.read_bytes())
                scene = json.loads(asset.read_text(encoding='utf8'))
                self.assertEqual(scene['type'], 'excalidraw')
                parts = scene['elements']
                self.assertEqual(len(parts), len({e['id'] for e in parts}))
                self.assertTrue(any(e['type'] == 'text' for e in parts))
                if source.stem == 'ac-l1-l6-reboot-ladder':
                    # Independent checks. A flow arrow would imply a prerequisite.
                    labels = [e['text'] for e in parts if e['type'] == 'text']
                    checks = ['Browser', 'Device', 'Transport', 'Identity', 'Tools', 'Pause or revoke']
                    for i, label in enumerate(checks, 1):
                        self.assertEqual(labels.count(f'L{i} / {label}'), 1)
                    self.assertIn('Preserve an active pause.', labels)
                    self.assertFalse(any(e['type'] == 'arrow' for e in parts))
                else:
                    self.assertTrue(any(e['type'] == 'arrow' for e in parts))
        explorer = self.read('figures/agent-continue-architecture.html')
        self.assertIn('agent-continue-architecture.excalidraw', explorer)
        self.assertIn('18 core', explorer)
        self.assertNotIn('19 core', explorer)
        self.assertIn('rel="canonical" href="https://spartina-technology.github.io/agent-continue/"', self.read('agent-continue.html'))
        self.assertIn('forge-docs-workflow.excalidraw', self.read('figures/forge-docs-workflow.html'))

    def test_work(self):
        page=self.read('index.html')
        self.assertIn('Key rejected',page)
        self.assertNotIn('expired key',(page+self.read('projects/agent-continue.html')).lower().split('id="project-summary"')[0])
        self.assertEqual(len(WORK), 6)
        self.assertEqual(page.count('data-pick='), 6)
        self.assertEqual(tuple(len(w.states) for w in WORK), (3, 3, 3, 3, 4, 3))
        self.assertEqual(page.count('data-state='), 19)
        self.assertEqual(page.count('data-mode='), 19)
        self.assertEqual(page.count('data-sketch='), 19)
        self.assertIn('resume.js?v=',page)
        ids = re.findall(r'\bid="([^"]+)"', page)
        self.assertEqual(len(ids), len(set(ids)), f'Duplicate IDs in index.html: {[x for x in ids if ids.count(x) > 1]}')
        self.assertIn('osef', ids)
        self.assertIn('osef-video', ids)
        for w in WORK:
            case=self.read('projects/'+w.brief+'.html')
            self.assertIn(w.brief+'.excalidraw',case)
            self.assertIn(w.brief+'.svg?v=',case)
            self.assertIn(w.brief+'-flow.excalidraw',case)
            self.assertIn(w.brief+'-flow.svg?v=',case)
            self.assertNotIn('case-path-link',case)
            self.assertEqual(case.count('data-sketch='),2)
            self.assertIn(w.chapter+'.html',case)
            self.assertIn(BOOK+w.chapter+'.html',page)
            self.assertIn('id="'+w.key+'"',page)
            for peer,_ in neighbours(w):
                self.assertIn((w.key),[x.key for x,_ in neighbours(peer)])
                self.assertIn('index.html#'+peer.key,case)

    def test_shared_typography_and_illustrations(self):
        home = self.read('index.html')
        self.assertIn('class="masthead"', home)
        self.assertIn('assets/portrait/zhentong-ye.jpg', home)
        self.assertIn('class="try-again"', home)
        self.assertIn('Untested', home)
        self.assertIn('id="labs"', home)
        self.assertIn('projects/spartina-studio.html', home)
        self.assertIn('projects/artisk-agent-product.html', home)
        self.assertIn('projects/osef-video-evidence.html', home)
        self.assertNotIn('3D WebGL', home)
        self.assertIn('AI agents.', home)
        self.assertIn('AI agent universe', home)
        self.assertIn('sky-dynamics.js?v=', home)
        self.assertIn('Spartina Studio', home)
        self.assertIn('https://studio.spartina.tech/', home)
        self.assertIn('Artisk', home)
        self.assertNotIn('OSEF', home)
        self.assertNotIn('\u2014', home)
        self.assertIn('Check message access', home)
        for suffix in ('normal', 'italic'):
            self.assertTrue((self.stage / f'newsreader-{suffix}.woff2').read_bytes().startswith(b'wOF2'))
        self.assertIn('SIL OPEN FONT LICENSE', self.read('Newsreader-OFL.txt'))
        for page in self.project_cases():
            html = page.read_text(encoding='utf8')
            self.assertIn('../paper.css?v=', html)
            self.assertIn('../case.css?v=', html)
            self.assertIn('../peek.css?v=', html)
            self.assertEqual(html.count('class="masthead"'), 1)
            self.assertEqual(html.count('class="sketch-scroll"'), 2)
            self.assertIn('href="../index.html#labs"', html)
        for lab in ('systems-lab', 'notebook', 'inspector'):
            self.assertIn('href="browser-rag/'+lab+'.html"', home)
            html = self.read('browser-rag/'+lab+'.html')
            self.assertLess(html.index('../paper.css?v='), html.index('../lab.css?v='))
            self.assertLess(html.index('../lab.css?v='), html.index('</head>'))
            node, case = {
                'systems-lab': ('lab-systems', 'weflow-harness'),
                'notebook': ('lab-notebook', 'financial-rag'),
                'inspector': ('lab-inspector', 'browser-rag-evidence-inspector'),
            }[lab]
            self.assertIn(f'href="../index.html#sky-{node}"', html)
            self.assertIn(f'id="sky-{node}"', home)
            self.assertIn(f'href="../projects/{case}.html"', html)
        for page in (home, self.read('projects/weflow-harness.html')):
            self.assertIn('href="https://1235357.github.io/weflow-harness/lab/index.html?stage=search#stage-switcher"', page)
            self.assertNotIn('weflow-harness/lab/?v=32265ef', page)
        self.assertIn('href="https://1235357.github.io/weflow-harness/lab/index.html?stage=chats#stage-switcher"', home)
        self.assertIn('href="https://1235357.github.io/debate-engine/"', home)
        self.assertIn('id="course-projects"', home)
        self.assertNotIn('href="https://1235357.github.io/Interactive-Visual-Scheduler-Simulator/"', home)
        self.assertIn('Search as a client or salesperson', self.read('projects/weflow-harness.html'))

    def test_zebra_switches_manuals_without_changing_the_scanner(self):
        home = self.read('index.html').split('<section id="forge-docs"', 1)[1].split('</section>', 1)[0]
        case = self.read('projects/zebra-techdocs.html')
        comparison = case.split('data-sandbox="zebra-techdocs"', 1)[1].split('</figure>', 1)[0]
        for block, attribute in ((home, 'data-state'), (comparison, 'data-sb-state')):
            self.assertIn('aria-live="polite"', block)
            for claim in ('15.0.90', 'UNMET', 'CITE', 'Missing OS version', 'CS 496 gate'):
                self.assertNotIn(claim, block)
            for i, edition in enumerate(('11.2', '15.0')):
                with self.subTest(page=attribute, edition=edition):
                    panel = block.split(f'{attribute}="{i}"', 1)[1].split('</p>', 1)[0]
                    self.assertIn('Same scanner', panel)
                    self.assertIn('DataWedge build unknown', panel)
                    self.assertIn(edition, panel)
                    self.assertIn('free_form_capture', panel)
                    self.assertEqual('free_form_ocr' in panel, i == 1)
                    self.assertEqual('Not listed' in panel, i == 0)
        follow_up = home.split('data-state="2"', 1)[1].split('</p>', 1)[0]
        self.assertIn('Which DataWedge build', follow_up)
        self.assertIn('release notes', follow_up)
        self.assertIn('DataWedge build unknown', follow_up)
        # A saved case-study link to the register must keep its original meaning.
        register = comparison.split('id="case-state-2"', 1)[1]
        self.assertIn('54 curated Forge cases', register)
        self.assertIn('9 verified TechDocs findings', register)
        self.assertIn('href="cs496-support-evidence-gate.html"', case)
        for version in ('11-2', '15-0'):
            self.assertIn(f'href="https://techdocs.zebra.com/datawedge/{version}/guide/api/setconfig/#workflowinputparameters"', case)

    def test_weflow_examples_show_the_same_rooms_and_separate_search_paths(self):
        import xml.etree.ElementTree as ET
        home = self.read('index.html').split('<section id="weflow-harness"', 1)[1].split('</section>', 1)[0]
        checks = self.read('case.css')
        self.assertRegex(checks, r'\.notice-check\{[^}]*display:table\b')
        self.assertRegex(checks, r'\.notice-check :is\(th,td\)\{[^}]*min-width:0\b')
        case = self.read('projects/weflow-harness.html')
        self.assertRegex(case, r'<p class="notice-sources"><a [^>]+data-peek-note="blog-weflow-02-rbac-ledger.html"')
        self.assertRegex(checks, r'\.notice-sources a\{[^}]*display:flex[^}]*min-height:44px')
        self.assertIn('.notice-sources a[data-peek-note]{flex-basis:100%', checks)
        for mode, count in enumerate((1, 2, 3)):
            with self.subTest(mode=mode):
                front = home.split(f'data-state="{mode}"', 1)[1].split('<p class="explain">', 1)[0]
                detail = case.split(f'data-sb-state="{mode}"', 1)[1].split('<p class="sb-explain">', 1)[0]
                for block in (front, detail):
                    self.assertIn(f'{count} of 3 sources visible', block)
                    self.assertIn('3 to 5 business days', block)
                    self.assertEqual('Thursday' in block, count >= 2)
                    self.assertEqual('Tuesday' in block, count == 3)
                    self.assertEqual(block.count('>Private<'), 3 - count)
        self.assertIn('id="sec-verified"', case)
        self.assertIn('projects/weflow-harness.html#sec-verified', self.read('browser-rag/systems-lab.html'))
        self.assertIn('weflow/rag/engine.py#L443-L476', case)
        self.assertIn('engines/retrieval-engine.mjs#L120-L150', case)
        self.assertIn('>39</th><td>Found</td><td>Found</td>', case)
        self.assertIn('>40</th><td class="miss">Missing</td><td>Found</td>', case)
        self.assertIn('>Old query</th>', case)
        self.assertIn('>Revised query</th>', case)
        self.assertIn('blog-weflow-02-rbac-ledger.html#system-design', case)
        self.assertIn('a69aff76b4e908637cd0858f2dc75d386489ffd5/examples/notice_cutoff.py', case)
        self.assertIn('b8645e08465a25ccce28d2b2bd1dad20eefd24dc/examples/notice_cutoff.py', case)
        for claim in ('RRF parity', 'top 40 keyword hits', 'SQL role predicate', 'ES parity modules'):
            self.assertNotIn(claim, home + case + self.read('universe-graph.js'))
        self.assertEqual(case.count('class="chat-paths"'), 2)
        for name in ('weflow-harness', 'weflow-harness-flow'):
            elements = json.loads(self.read(f'{name}.excalidraw'))['elements']
            svg = ET.fromstring(self.read(f'{name}.svg'))
            self.assertEqual([e['text'] for e in elements if e['type'] == 'text'],
                             [node.text for node in svg.iter('{http://www.w3.org/2000/svg}text')])

    def test_no_readable_critiques_differs_from_two_timeouts(self):
        home = self.read('index.html').split('<section id="agent-review"', 1)[1].split('</section>', 1)[0]
        for n, reply in enumerate(('fix', 'unreadable', 'neither', 'timeout')):
            self.assertIn(f'data-reply-{n}="https://1235357.github.io/debate-engine/?reply={reply}#replay"', home)
        self.assertIn('Compare blind votes', home)
        rows = ('2 count · 2 readable', '2 count · 1 readable', '2 count · 0 readable', '1 counts · 1 readable')
        for index, label in enumerate(rows):
            state = home.split(f'data-state="{index}"', 1)[1].split('<p class="explain">', 1)[0]
            self.assertIn(label, state)
            self.assertEqual('Judge · Skipped' in state, index >= 2)
            self.assertEqual(state.count('>Unreadable<'), (0, 1, 2, 0)[index])

    def test_context_preserved_in_current_and_retired_cases(self):
        from case_copy import CASE_META
        for slug, meta in CASE_META.items():
            page = self.read(f'projects/{slug}.html')
            if not meta['sky_key']:
                self.assertNotIn('Show on the star map', page, slug)
                self.assertIn('Explore the agent map', page, slug)
        hardware = self.read('projects/heterogeneous-systems.html')
        for label in ('24 GiB', '16.08 GiB', '163.3 GB', '136 GiB'):
            self.assertIn(label, hardware)
        self.assertNotIn('24 GB', hardware)
        self.assertNotIn('Clear pause lock', self.read('projects/agent-continue.html'))
        self.assertNotIn('Memorized frame visuals inflate', self.read('projects/llava-gi.html'))

    def test_bridge(self):
        redirects=json.loads(self.read('gitbook-reader.json'))['urls']
        self.assertEqual(len(redirects),51)
        for name,url in redirects.items():
            text=self.read(name)
            self.assertIn(BOOK+name,text)
            self.assertIn('location.search+location.hash',text)
            self.assertNotIn('practice',text)
        for name in ('blog.html','journal.html'):
            self.assertIn(BOOK,self.read(name))
        self.assertEqual(len(list((self.stage/'projects').glob('*.html'))),17)

    def test_phone_diagrams_start_with_the_explanation_and_keep_the_original(self):
        import publish_resume
        self.assertEqual(set(publish_resume.DRAWING_PATHS), set(publish_resume.READABLE_SEQUENCES))
        for slug in publish_resume.DRAWING_PATHS:
            with self.subTest(slug=slug):
                html = self.read(f'figures/{slug}.archify.html')
                pos = [html.index(marker) for marker in (
                    '<h1>', 'class="compact-route no-print"', '<summary>1 · ',
                    f'href="{slug}.archify.excalidraw"', 'aria-controls="original-scene"',
                    'id="original-scene" class="diagram-container" tabindex="0"',
                )]
                self.assertEqual(pos, sorted(pos))
                self.assertEqual(html.count('id="original-scene"'), 1)

    def test_three_comparisons_keep_their_denominators(self):
        from case_copy import CASE_META
        qwen = CASE_META['qwen-tool-call-controller']
        headline = qwen['compare_lead']
        for mode in qwen['sandbox']['modes']:
            self.assertIn(f"{mode['passed']}/{mode['total']}", headline)
        self.assertIn('direct prompt', headline)
        self.assertIn('controller', headline)
        self.assertIn('system memory', self.read('projects/heterogeneous-systems.html'))
        window = CASE_META['newspulse-cs310']['sandbox']['modes'][0]
        self.assertIn('Tuesday to Friday', window['steps'][0][1])
        self.assertIn('four days', window['text'])

    def test_printing_example_is_distinct_from_the_graded_runs(self):
        html = self.read('projects/qwen-tool-call-controller.html')
        self.assertIn('Illustration · printing a book', html)
        self.assertIn('one required refusal', html)
        self.assertEqual(html.count('id="printing-cost"'), 1)
        self.assertEqual(html.count('name="copies"'), 3)
        self.assertIn('name="copies" value="1" checked', html)
        for count, expected in ((1, [7, 7]), (2, [19, 14]), (3, [31, 21])):
            panel = html.split(f'data-copies="{count}">', 1)[1].split('<p>', 1)[0]
            self.assertEqual([int(v) for v in re.findall(r'<strong>\$(\d+)</strong>', panel)], expected)
            self.assertEqual(panel.count('class="print-copy gap"'), count - 1)
        self.assertNotIn('Eliminated syntax', html)
        self.assertNotIn('Column handles lifted', html)

    def test_clip_timing_changes_only_the_scoring_reference(self):
        html = self.read('projects/osef-video-evidence.html')
        self.assertEqual(html.count('id="clip-timing"'), 1)
        figure = html.split('id="clip-timing"', 1)[1].split('</details>', 1)[0]
        self.assertIn('Illustration', figure)
        self.assertIn('4.5 to 6.5', figure)
        self.assertIn('blog-osef-03-reference-sensitivity.html#recompute-the-reversal-by-hand', figure)
        self.assertEqual(figure.count('name="boundary"'), 3)
        self.assertIn('name="boundary" value="A" checked', figure)
        for rule, ref, scores in (
            ('A', '4 to 8', [('1/4', 'Miss'), ('1/2', 'Pass')]),
            ('B', '4.5 to 6.5', [('1/2', 'Pass'), ('1/7', 'Miss')]),
            ('D', '4 to 7', [('1/3', 'Miss'), ('1/4', 'Miss')]),
        ):
            panel = figure.split(f'data-boundary="{rule}"', 1)[1].split('</section>', 1)[0]
            self.assertIn(ref + ' s', panel)
            self.assertIn('5 to 6 s', panel)
            self.assertIn('6 to 8 s', panel)
            self.assertEqual(re.findall(r'<b>(\d+/\d+)</b> (Pass|Miss)', panel), scores)
        self.assertNotIn('id="clip-timing"', self.read('projects/qwen-tool-call-controller.html'))

    def test_room_search_keeps_both_path_limits(self):
        html = self.read('projects/weflow-harness.html')
        self.assertIn('keyword path', html)
        self.assertIn('first 40', html)
        self.assertNotIn('zero private DM leaks', html)
        self.assertNotIn('id="printing-cost"', html)

    def test_drawing_sources(self):
        from case_copy import CASES
        stems = ['orbit'] + [slug for slug in CASES] + [f'{slug}-flow' for slug in CASES]
        for stem in stems:
            with self.subTest(stem=stem):
                data=json.loads(self.read(stem+'.excalidraw'))
                self.assertEqual(data['type'],'excalidraw')
                self.assertEqual(data.get('version'), 2)
                self.assertTrue(data['elements'])
                self.assertIn('svg-source:excalidraw',self.read(stem+'.svg'))

    def test_orbits(self):
        page = self.read('index.html')
        for asset in ('universe-graph.js','sky-index.js','sky.js','sky.css'):
            self.assertIn(asset+'?v=',page)
        for marker in (
            'id="sky"',
            'class="sky-lenses"',
            'class="sky-story-bar"',
            'class="sky-tools"',
            'class="sky-zoom" role="group" aria-label="Map zoom"',
            'class="core-mode"',
            'class="sky-lod-pill"',
            'class="tilt-reset"',
            'class="theater"',
            'class="sky-inspector"',
            'class="sky-jump"',
        ):
            self.assertIn(marker, page)
        data = json.loads(self.read('sky-index.js').split(' = ',1)[1].strip().rstrip(';'))
        chapters = json.loads(self.read('gitbook-reader.json'))['urls']
        self.assertEqual({n['url'] for n in data},set(chapters))
        self.assertEqual(len({n['part'] for n in data}),6)
        self.assertEqual({v for item in data for v in item['next']},set(range(1,52)))
        for n,item in enumerate(data,1):
            self.assertTrue(item['next'])
            self.assertNotIn(n,item['next'])
        universe = json.loads(self.read('universe-graph.js').split(' = ', 1)[1].strip().rstrip(';'))
        self.assertEqual(len(universe['trinaryStars']), 3)
        self.assertEqual(len(universe['storylines']), 4)
        self.assertEqual(len(universe['planets']), 6)
        self.assertEqual([p['key'] for p in universe['planets']], [w.key for w in WORK])
        self.assertEqual(len(universe['satellites']), 10)
        self.assertEqual(len(universe['orbitOrder']), 11)
        self.assertGreaterEqual(len(universe['edges']), 20)
        self.assertNotIn('wku-ecommerce-agent', universe['archived'])
        self.assertNotIn('wku-ecommerce-agent', universe['orbitOrder'])
        self.assertIn('Comet shortcut',self.read('sky.js'))
        self.assertIn('Zoom in',page)
        self.assertIn('Reset zoom',page)
        # Every #sky-* target referenced from index.html or projects/*.html must exist in index.html.
        home_ids = set(re.findall(r'\bid="([^"]+)"', page))
        for anchor_id in ('sky-sun', 'sky-star-agents', 'sky-star-frontend', 'sky-star-evidence'):
            self.assertIn(anchor_id, home_ids)
        for src in [self.stage / 'index.html', *sorted((self.stage / 'projects').glob('*.html'))]:
            text = src.read_text(encoding='utf8')
            for frag in re.findall(r'href="(?:\.\./index\.html)?#(sky-[\w-]+)"', text):
                self.assertIn(frag, home_ids, f'Missing #{frag} anchor in index.html (linked from {src.name})')

    def test_sunlit_paper_v2_unification_and_escaped_html_gate(self):
        # 1. No literal escaped anchor tags in Spartina Studio or anywhere in composed site.
        spartina = self.read('projects/spartina-studio.html')
        expected_wiki = (
            '<a class="wiki" href="https://1235357.github.io/agent-delivery-handbook/notes/'
            '06-evaluation-labels-before-scores.html#camera-rim" '
            'data-peek-note="06-evaluation-labels-before-scores.html#camera-rim">'
            'check what the picture can tell you</a>'
        )
        self.assertIn(expected_wiki, spartina)
        self.assertNotIn('&lt;a', spartina)
        build.validate_no_escaped_html_links(self.stage)

        # Build-time gate rejects escaped links in prose, ignores pre/code/script/style.
        with TemporaryDirectory(prefix='.dist-stage-esc-', dir=build.ROOT) as tmp:
            probe = Path(tmp)
            (probe / 'ok.html').write_text(
                '<html><body><pre>&lt;a href="x"&gt;ok&lt;/a&gt;</pre>'
                '<code>&lt;a&gt;</code><script>"&lt;a&gt;"</script></body></html>',
                encoding='utf8',
            )
            build.validate_no_escaped_html_links(probe)
            (probe / 'bad.html').write_text('<p>&lt;a class="wiki"&gt;bad&lt;/a&gt;</p>', encoding='utf8')
            with self.assertRaisesRegex(ValueError, 'Escaped HTML link'):
                build.validate_no_escaped_html_links(probe)

        # 2. Zero rogue yellow-cream / dark-mode / off-palette hexes across active folio stylesheets & home.
        forbidden = (
            '#faf8ef', '#fffdf6', '#f2f0e6', '#2945a4', '#fbf8ef', '#f2efe4',
            '#4f46e5', '#ffda9d', '#ffca62', '#ffcfad', '#fffdf7', '#fff8ea',
            '#e1e9ff', '#448878', '#d77f66', '#100f0d', '#161513',
        )
        for name in ('index.html', 'paper.css', 'resume.css', 'sky.css', 'case.css', 'lab.css', 'drawing.css'):
            low = self.read(name).lower()
            for hx in forbidden:
                self.assertNotIn(hx, low, f'{name} contains forbidden hex {hx}')
            self.assertNotIn('prefers-color-scheme: dark', low, f'{name} contains dark media query')
            self.assertNotIn('html[data-theme="dark"]', low, f'{name} contains dark theme selector')

        # 3. Source Serif 4 fonts copied & declared, unified masthead on figures/sources.html,
        # calligraphic H1 underlines, terracotta asterisk, Forest Ink toggle, and light-locked meta.
        for font_name in ('source-serif-4-latin-wght-normal.woff2', 'source-serif-4-latin-wght-italic.woff2'):
            self.assertTrue((self.stage / 'assets' / 'typography' / font_name).read_bytes().startswith(b'wOF2'))
        paper_css = self.read('paper.css')
        self.assertIn('Source Serif 4', paper_css)
        self.assertIn('color-scheme:light', paper_css)
        self.assertIn('html[data-paper="forest"]', paper_css)
        self.assertIn('#f8f9f5', paper_css)
        self.assertIn('#1d3b2a', paper_css)

        home_html = self.read('index.html')
        self.assertIn('<meta name="color-scheme" content="light">', home_html)
        self.assertIn('M2 14 28 16M15 2l-.5 26M5 5l19 20M5 24 24 5', home_html)
        self.assertIn('class="brush-accent"', home_html)
        self.assertIn('class="brush-underline"', home_html)
        self.assertIn('class="paper-variant-btn"', home_html)
        self.assertIn("sunlit-paper-variant", home_html)

        sources = self.read('figures/sources.html')
        self.assertIn('class="masthead"', sources)
        self.assertIn('../paper.css?v=', sources)
        self.assertIn('../paper-variant.js?v=', sources)
        self.assertIn('<meta name="color-scheme" content="light">', sources)
        self.assertIn('class="brush-accent"', sources)
        self.assertIn('class="paper-variant-btn"', sources)

        for legacy in ('agent-continue.html', 'agent-continue/index.html', 'agent-continue/privacy.html'):
            bridge = self.read(legacy)
            self.assertIn('name="referrer" content="no-referrer"', bridge)
            self.assertIn('name="robots" content="noindex"', bridge)
            self.assertIn('location.replace(', bridge)
            self.assertNotIn('paper-variant.js', bridge)
        for extra_page in ('browser-rag/index.html',):
            eh = self.read(extra_page)
            self.assertIn('class="brush-accent"', eh, extra_page)
            self.assertIn('class="brush-underline"', eh, extra_page)
            self.assertIn('class="paper-variant-btn"', eh, extra_page)

        for path in self.project_cases():
            html = path.read_text(encoding='utf8')
            self.assertNotIn('tag-spotlight', html)
            self.assertNotIn('horizon-pill', html)
            self.assertIn('class="brush-accent"', html, path.name)
            self.assertIn('class="brush-underline"', html, path.name)
            self.assertIn('class="paper-variant-btn"', html, path.name)

        tokens_data = json.loads((build.ROOT / 'tokens' / 'sunlit-paper.json').read_text(encoding='utf8'))
        self.assertNotIn('dark', tokens_data['theme'])
        self.assertEqual(tokens_data['theme']['forest']['sheet']['$value'], '#f8f9f5')
        self.assertEqual(tokens_data['theme']['forest']['accent']['$value'], '#1d3b2a')
