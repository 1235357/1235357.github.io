"""Publish a small résumé alongside stable case links. The book ships independently."""
import json
import hashlib
import re
from html import escape
from visual_resume import WORK, BOOK, home, related

ALIASES = {
    'osef': 'projects/osef-video-evidence.html',
    'llava-gi': 'projects/llava-gi.html',
    'cs496-evidence-agent': 'projects/cs496-support-evidence-gate.html',
    'debate-engine': 'projects/debate-engine.html',
    'reviewreceipt-deepspace': 'projects/debate-engine.html#reviewreceipt-blind',
    'newspulse-cs310-demo': 'projects/newspulse-cs310.html',
    'universal-email-mcp': BOOK+'#part-3',
    'research-english-academic-paper-writing-guide': BOOK+'#part-6',
    'methodology': BOOK, 'methodology-title': BOOK,
    'project-demo': 'browser-rag/notebook.html',
    **{k: 'index.html#projects' for k in ('system-atlas','atlas-stage-title','atlas-relationships',
                                           'demo-title','projects-title','personal-title')},
    'background-title': 'index.html#background',
}


def bridge(dest, title):
    suffix = '' if '#' in dest else '+location.search+location.hash'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="robots" content="noindex">
<link rel="canonical" href="{dest}">
<script>location.replace({json.dumps(dest)}{suffix})</script>
<noscript><meta http-equiv="refresh" content="0; url={dest}"></noscript>
</head><body><main><a href="{dest}">{title} →</a></main></body></html>'''


def case(text, work):
    text = text.replace('</head>', '<link rel="stylesheet" href="../case.css"></head>', 1)
    text = re.sub(r'<nav aria-label="Main navigation">.*?</nav>',
                  f'<nav aria-label="Main navigation"><a href="../index.html#projects">Work</a>'
                  f'<a href="../index.html#background">Experience</a><a href="{BOOK}">Engineering notes ↗</a></nav>',
                  text, flags=re.S)
    scope = re.search(r'<section [^>]*id="project-scope".*?</section>', text, re.S)
    if scope and '<div class="hero-actions">' in text:
        text = text.replace(scope[0], '').replace('<div class="hero-actions">',
            scope[0] + '\n<div class="hero-actions">', 1)
    siblings = related(work,'../') if work else '<a class="return" href="../index.html#projects">← Selected work</a>'
    text = re.sub(r'<section class="portfolio-section project-brief-nav".*?</section>',
                  lambda _:siblings,text,flags=re.S)
    if work:
        text = text.replace('</head>', '<link rel="stylesheet" href="../peek.css"><script src="../resume.js" defer></script></head>', 1)
        text = re.sub(r'<p class="case-path-link">.*?</p>', '', text, count=1, flags=re.S)
        if work.key == "weflow-harness":
            text = text.replace('>WeFlow-Harness</h1>', '>WeFlow · Who can search a chat?</h1>')
        # The short drawing and the full technical reference answer different questions.
        drawing = f'''<figure class="sketch">
        <a href="../{work.brief}.svg"><img width="906" height="263" src="../{work.brief}.svg" alt="{work.question}. {work.states[0][1]}"></a>
        <figcaption>{work.question} · <a download href="../{work.brief}.excalidraw">Edit in Excalidraw ↓</a></figcaption>
        </figure>'''
        text = re.sub(r'<nav class="case-reading-nav".*?</nav>',lambda _:drawing,text,count=1,flags=re.S)
        text = re.sub(r'(<section class="portfolio-section project-figure-section" id="project-figure">)(.*?)(</section>)',
                      lambda m:m[1]+'<details><summary>Full architecture</summary>'+m[2]+'</details>'+m[3],text,count=1,flags=re.S)
        actions = (f'<div class="hero-actions"><a class="primary-link" href="../index.html#{work.key}">Interactive example →</a>'
                   f'<a href="{BOOK}{work.chapter}.html">Read my notes ↗</a>'
                   f'<details><summary>All links</summary><div>')
        text = re.sub(r'<div class="hero-actions">(.*?)</div>',lambda m:actions+m[1]+'</div></details></div>',text,count=1,flags=re.S)
        text = re.sub(r'<p class="hero-intro">.*?</p>', '', text, count=1, flags=re.S)
        text = re.sub(r'<p class="course-bridge showcase-boundary">.*?</p>',
                      lambda _:f'<p class="course-bridge showcase-boundary">{escape(work.role)}</p>', text,count=1,flags=re.S)
    return text.replace('<span>Engineering notes.</span>', '')


def compose(root, stage, guard_path):
    def install(source, name):
        guard_path(stage / name, root).write_bytes(guard_path(root / source, root).read_bytes())
    for name in ('inter.woff2','Inter-OFL.txt','resume.css','resume.js','case.css','peek.css',
                 'sky.js','sky.css','sky-index.js'):
        install('showcase/'+name,name)
    for stem in ['orbit']+[w.brief for w in WORK]:
        for ext in ('.svg','.excalidraw'):
            install('showcase/'+stem+ext,stem+ext)
    install('LICENSE','SITE-LICENSE.txt')
    index = guard_path(stage / 'index.html',root)
    extra = ''.join(f'<a hidden id="{k}" data-legacy href="{dest}">{k}</a>' for k,dest in ALIASES.items())
    index.write_text(home().replace('</main>',extra+'</main>'),encoding='utf8')
    registry = guard_path(stage/'gitbook-reader.json',root)
    units = json.loads(registry.read_text(encoding='utf8'))['units']
    redirects = {u['href']: BOOK+u['href'] for u in units}
    if not all(w.chapter+'.html' in redirects for w in WORK):
        raise ValueError('Each selection needs a chapter')
    registry.write_text(json.dumps({'moved':BOOK,'urls':redirects},indent=2),encoding='utf8')
    redirects.update({'blog.html':BOOK,'journal.html':BOOK,'atlas.html':'index.html#projects'})
    by_file = {w.brief+'.html':w for w in WORK}
    versions = {p.name: hashlib.sha256(guard_path(p,root).read_bytes()).hexdigest()[:12]
                for p in (root/'showcase').iterdir() if p.suffix in {'.svg','.css','.js','.excalidraw'}}
    def version(m):
        name = m[2]
        return m[0] if name not in versions else m[1] + name + '?v=' + versions[name] + '"'
    for filename,dest in redirects.items():
        if not re.fullmatch(r'[\w-]+\.html',filename) or not (stage/filename).is_file():
            raise ValueError(filename)
        guard_path(stage/filename,root).write_text(bridge(dest,'Selected work' if '#' in dest else 'Engineering notes'),encoding='utf8')
    def new_link(m):
        previous,filename,extra = m.groups('')
        if filename not in redirects:
            return m[0]
        dest=redirects[filename]
        return 'href="'+(previous+dest if '#' in dest else dest+extra)+'"'
    for path in stage.rglob('*.html'):
        if path.parent == stage and path.name in redirects:
            continue
        s = guard_path(path,root).read_text(encoding='utf8')
        if path.parent == stage/'projects':
            s = case(s,by_file.get(path.name))
        if path == index or path.parent == stage/'projects':
            s = re.sub(r'((?:data-sketch|src|href)="(?:\.\./)?)([\w.-]+)"', version, s)
        s = re.sub(r'href="((?:\.\./)*)([\w-]+\.html)([?#][^"]*)?"',new_link,s)
        path.write_text(s.replace('>Blog</a>', '>Engineering notes ↗</a>'),encoding='utf8')
