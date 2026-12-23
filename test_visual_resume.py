"""Exercise the final distribution layer separately from the source compiler."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import build
from publish_resume import compose
from visual_resume import WORK, BOOK, neighbours


class Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory(prefix='.dist-stage-folio-',dir=build.ROOT)
        cls.addClassCleanup(temp.cleanup)
        cls.stage = Path(temp.name)
        def laboratory_fixture(root,output,**kwargs):
            lab=output/'browser-rag'
            lab.mkdir()
            for name in ('inspector','notebook','systems-lab'):
                (lab/(name+'.html')).write_text(
                    '<html><head><title>Example lab</title></head><body></body></html>', encoding='utf8')
        with patch.object(build, 'copy_browser_assets', laboratory_fixture):
            build.render_site(build.ROOT,cls.stage,public_release=True)
        compose(build.ROOT,cls.stage,build.guard_path)

    def read(self,name):
        return (self.stage/name).read_text(encoding='utf8')

    def test_editable_cases(self):
        from case_copy import CASES
        projects = list((self.stage / 'projects').glob('*.html'))
        self.assertEqual({p.stem for p in projects}, set(CASES))
        for path in projects:
            content = path.read_text(encoding='utf8')
            self.assertEqual(content.count('class="sketch"'), 1)
            self.assertIn(path.stem+'.excalidraw?v=', content)
            self.assertIn('svg-source:excalidraw', self.read(path.stem+'.svg'))
            self.assertTrue(json.loads(self.read(path.stem+'.excalidraw'))['elements'])
            self.assertLess(content.index('class="sketch"'),content.index('id="project-summary"'))
        zebra = self.read('projects/zebra-techdocs.html')
        self.assertIn('CS 496 prototype author', zebra)
        self.assertIn('Dec 2026', zebra)
        self.assertIn('My teammates and I wrote 41 checks',self.read('projects/artisk-agent-product.html'))
        self.assertIn(BOOK+'blog-strata-01-moe-offload.html',self.read('projects/heterogeneous-systems.html'))
        spartina = self.read('projects/spartina-studio.html')
        self.assertIn('https://studio.spartina.tech/customize', spartina)
        self.assertIn('Yingda Yu', spartina)
        self.assertIn('Spartina Technology', spartina)
        self.assertIn('PRs #97', spartina)
        leads = self.read('projects/wku-overseas-lead-qualification.html')
        self.assertIn('href="spartina-studio.html"', leads)
        self.assertIn('3D product customization', leads)
        self.assertNotIn('wku-ecommerce-agent.html', leads)
        self.assertTrue((self.stage / 'projects' / 'wku-ecommerce-agent.html').is_file())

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
                self.assertTrue(any(e['type'] == 'arrow' for e in parts))
        explorer = self.read('figures/agent-continue-architecture.html')
        for text in (explorer, self.read('agent-continue.html')):
            self.assertIn('agent-continue-architecture.excalidraw', text)
            self.assertIn('18 core', text)
            self.assertNotIn('19 core', text)
        self.assertIn('forge-docs-workflow.excalidraw', self.read('figures/forge-docs-workflow.html'))

    def test_work(self):
        page=self.read('index.html')
        self.assertIn('Key rejected',page)
        self.assertNotIn('expired key',(page+self.read('projects/agent-continue.html')).lower().split('id="project-summary"')[0])
        self.assertEqual(page.count('data-pick='),4)
        self.assertEqual(page.count('data-state='),8)
        self.assertEqual(page.count('data-sketch='),8)
        self.assertIn('resume.js?v=',page)
        for w in WORK:
            case=self.read('projects/'+w.brief+'.html')
            self.assertIn(w.brief+'.excalidraw',case)
            self.assertIn(w.brief+'.svg?v=',case)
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
        self.assertIn('3D WebGL', home)
        self.assertNotIn('\u2014', home)
        self.assertIn('plans&nbsp;↗', home)
        for suffix in ('normal', 'italic'):
            self.assertTrue((self.stage / f'newsreader-{suffix}.woff2').read_bytes().startswith(b'wOF2'))
        self.assertIn('SIL OPEN FONT LICENSE', self.read('Newsreader-OFL.txt'))
        for page in (self.stage / 'projects').glob('*.html'):
            html = page.read_text(encoding='utf8')
            self.assertIn('../paper.css?v=', html)
            self.assertEqual(html.count('class="masthead"'), 1)
            self.assertEqual(html.count('class="sketch-scroll"'), 1)
            self.assertIn('href="../index.html#labs"', html)
        for lab in ('systems-lab', 'notebook', 'inspector'):
            self.assertIn('href="browser-rag/'+lab+'.html"', home)
            html = self.read('browser-rag/'+lab+'.html')
            self.assertLess(html.index('../paper.css?v='), html.index('../lab.css?v='))
            self.assertLess(html.index('../lab.css?v='), html.index('</head>'))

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
        self.assertEqual(len(list((self.stage/'projects').glob('*.html'))),16)

    def test_drawing_sources(self):
        for stem in ['orbit']+[w.brief for w in WORK]:
            data=json.loads(self.read(stem+'.excalidraw'))
            self.assertEqual(data['type'],'excalidraw')
            self.assertTrue(data['elements'])
            self.assertIn('svg-source:excalidraw',self.read(stem+'.svg'))

    def test_orbits(self):
        page = self.read('index.html')
        for asset in ('sky-index.js','sky.js','sky.css'):
            self.assertIn(asset+'?v=',page)
        data = json.loads(self.read('sky-index.js').split(' = ',1)[1].strip().rstrip(';'))
        chapters = json.loads(self.read('gitbook-reader.json'))['urls']
        self.assertEqual({n['url'] for n in data},set(chapters))
        self.assertEqual(len({n['part'] for n in data}),6)
        self.assertEqual({v for item in data for v in item['next']},set(range(1,52)))
        for n,item in enumerate(data,1):
            self.assertTrue(item['next'])
            self.assertNotIn(n,item['next'])
        self.assertIn('id="sky"',page)
        self.assertIn('Comet shortcut',self.read('sky.js'))
        self.assertIn('Zoom in',page)
        self.assertIn('Reset zoom',page)
