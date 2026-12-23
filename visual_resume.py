"""Compose the curated résumé and the separate, linked book in a guarded staging tree."""
from dataclasses import dataclass
from html import escape

BOOK = 'https://1235357.github.io/agent-delivery-handbook/notes/'


@dataclass(frozen=True)
class Work:
    key: str
    title: str
    subject: str
    brief: str
    chapter: str
    role: str
    question: str
    toggle: tuple[str, str]
    states: tuple[tuple[str, str], tuple[str, str]]
    link: tuple[str, str]


WORK = (
    Work('agent-continue', 'Agent Continue', 'Browser automation', 'agent-continue',
         'blog-ac-03-l1-l6-recovery',
         'I built a browser extension and a Windows bridge that send commands to Linux. Six checks pinpoint where a command stopped.',
         'Why did the command stop?',
         ('Key rejected', 'Paused by user'),
         (('Windows rejected the browser’s key.', 'Linux never saw the command.'),
          ('The key worked.', 'Windows stopped the command because the bridge was paused.')),
         ('Releases', 'https://github.com/Spartina-Technology/agent-continue/releases')),
    Work('weflow-harness', 'WeFlow', 'Agent permissions', 'weflow-harness',
         'blog-weflow-09-project-hint-and-scope',
         'I built a test harness for WeFlow, a chat app by Yingda Yu and contributors, to check which messages an assistant can read.',
         'When will the package ship?',
         ('Packaging only', 'Both rooms'),
         (('Thursday is tentative.', 'Only the packaging team’s proposal is visible.'),
          ('Two dates, two events.', 'Tuesday is a training session. Thursday is the proposed shipping date.')),
         ('Source', 'https://github.com/1235357/weflow-harness')),
    Work('nvidia-rag', 'Financial RAG', 'Document search', 'financial-rag',
         '03-ranking-is-not-confidence',
         'I built a Python search service and a PDF viewer that highlights the passage behind an answer.',
         'How much did the company earn?',
         ('Jan 2025', 'Jan 2024'),
         (('$240 million', 'The unit comes from the table heading.'),
          ('$180 million', 'The same row gives a different answer one year earlier.')),
         ('Open a PDF', 'browser-rag/inspector.html')),
    Work('forge-docs', 'Zebra TechDocs', 'Developer support', 'zebra-techdocs',
         'blog-zebra-02-versioned-triage',
         'At Northwestern, I helped our Forge team review 54 developer questions. We checked nine findings against Zebra’s manuals.',
         'Can this scanner read text?',
         ('Guide 11.2', 'Guide 15.0'),
         (('The guide lists photo capture.', 'That leaves text recognition unconfirmed.'),
          ('Text recognition has its own setting.', 'Check that the device supports this version.')),
         ('Team portal', 'https://zebra-techdocs-practicum.vercel.app/')),
)
# Store each relationship once. A case and its neighbours share the same question.
EDGES = (
    ('agent-continue', 'weflow-harness', 'Access control'),
    ('weflow-harness', 'nvidia-rag', 'Search ranking'),
    ('nvidia-rag', 'forge-docs', 'Source selection'),
    ('forge-docs', 'agent-continue', 'Device checks'),
)
PROFILE = 'https://www.linkedin.com/in/tony-zhentong-ye/'
SOURCE = 'https://github.com/1235357'
def neighbours(w):
    return [(v, label) for a, b, label in EDGES if w.key in (a, b)
            for v in WORK if v.key in (a, b) and v != w]


def related(w, prefix=''):
    return '<nav class="pair" aria-label="Related projects">' + ''.join(
        f'<a href="{prefix}index.html#{v.key}" data-peer="{v.key}" data-sketch="{prefix}{v.brief}.svg" '
        f'data-caption="{escape(v.question)}">{label} <strong>{v.title} ↗</strong></a>'
        for v, label in neighbours(w)) + '</nav>'


def masthead(prefix=''):
    return f"""<header class="masthead"><div class="wrap">
    <a class="signature" href="{prefix}index.html">
      <img src="{prefix}assets/portrait/zhentong-ye.jpg" width="48" height="48" alt="">
      <span>Zhentong <i>(Tony)</i> Ye</span></a>
    <nav aria-label="Main navigation"><a href="{prefix}index.html#projects">Work</a>
      <a href="{prefix}index.html#background">Experience</a>
      <a href="{prefix}index.html#labs">Labs</a>
      <a href="{BOOK}">Engineering notes ↗</a></nav>
    </div></header>"""


def page(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="theme-color" content="#fbf8ef">
<meta name="description" content="Zhentong (Tony) Ye, Northwestern MSCS. I build AI agent applications and forward-deployed workflows end to end, from retrieval, permissions, and runtime diagnostics to React, TypeScript, and 3D WebGL interfaces.">
<link rel="preload" href="newsreader-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="paper.css"><link rel="stylesheet" href="resume.css"><link rel="stylesheet" href="peek.css">
<noscript><style>.toggle,.switches{{display:none}}</style></noscript><script defer src="resume.js"></script>
<link rel="stylesheet" href="sky.css"><script defer src="sky-index.js"></script><script defer src="rough.js"></script><script defer src="sky.js"></script></head>
<body class="folio"><a class="skip" href="#main-content">Skip to content</a>
{masthead()}
<main class="wrap" id="main-content">{body}</main>
<footer class="wrap colophon"><span>Zhentong Ye · Evanston, IL</span><a href="{SOURCE}">GitHub ↗</a><a href="{PROFILE}">LinkedIn ↗</a><a href="orbit.excalidraw" download>Excalidraw source ↓</a><a href="SITE-LICENSE.txt">License</a></footer></body></html>"""


def index_links():
    nodes = ''.join(f'''<a href="#{w.key}" class="planet p{i}" data-pick="{w.key}">
        <span class="planet-symbol" aria-hidden="true"></span>
        <b>{w.title}</b><small>{w.subject}</small></a>''' for i,w in enumerate(WORK))
    return f'<nav class="orbit" aria-label="Choose a project">{nodes}</nav>'


def orbit():
    return '''<div class="system-slot"><div class="system">
    <img class="orbits" src="orbit.svg" alt="Illustrated project map">
    <div class="sky-window" hidden>
      <canvas tabindex="0" aria-label="Project orbits. Arrow keys pan, plus and minus zoom, zero resets, space pauses. Choose a project below or expand for chapters."></canvas>
      <div class="sky-hint" hidden></div>
    </div>
    <div class="sky-tools" role="group" aria-label="Map controls" hidden>
      <button type="button" class="motion">Pause</button>
      <button type="button" class="out" aria-label="Zoom out">−</button>
      <button type="button" class="fit" aria-label="Reset zoom and position" title="Fit all orbits">100%</button>
      <button type="button" class="in" aria-label="Zoom in">+</button>
      <button type="button" class="expand" aria-haspopup="dialog">Expand ↗</button>
    </div>
    </div></div>
    <dialog id="sky" closedby="any" aria-label="Knowledge orbits">
      <div class="sky-layout"><div class="sky-wide"></div>
      <aside class="sky-aside">
        <header><h2>Knowledge orbits</h2><small>4 projects · 51 notes</small></header>
        <div class="sky-guide"><span>Planet · Project</span><span>Asteroid · Note</span><span>Comet · Related note</span></div>
        <select aria-label="Choose a project or chapter"></select>
        <div class="sky-details" aria-live="polite"></div>
      </aside></div>
    </dialog>'''


def route_label(label):
    code, separator, description = label.partition(' · ')
    if separator:
        return f'<span>{code}<i> · </i></span>{description}'
    return label


def replay(i):
    if i != 0:
        return ''
    return '''<div class="replay" hidden aria-live="polite">
      <div class="picture">
        <ol class="route"><li class="pass"><small>Bridge</small><b><span>200<i> · </i></span>Ready</b></li>
          <li class="pass"><small>Pairing</small><b>OK</b></li>
          <li class="idle"><small>Linux</small><b>Untested</b></li></ol>
      </div>
      <p class="explain"><strong>After retry, Windows accepted the key.</strong> Linux still needs a separate check.</p>
    </div>
    <button class="try-again" type="button" hidden>Pair again in this example →</button>'''


def diagram(i, state):
    if i == 0:
        steps = (('Bridge','200 · Ready'), ('Pairing','OK' if state else '403 · Denied'),
                 ('Command','423 · Paused' if state else 'Not sent'))
        return '<ol class="route">' + ''.join(
            f'<li class="{"stop" if n == 1+state else "idle" if n>1+state else "pass"}"><small>{a}</small><b>{route_label(b)}</b></li>'
            for n,(a,b) in enumerate(steps)) + '</ol>'
    if i == 1:
        return f'''<div class="rooms"><small>Search · “release window”</small>
        <div class="{"open" if state else "blocked"}"><b>Training</b><span>{"Tuesday · Onboarding" if state else "Locked"}</span></div>
        <div class="open"><b>Packaging</b><span>Thursday · Proposed</span></div></div>'''
    if i == 2:
        return f'''<table><caption>Example annual report · $ millions</caption>
        <thead><tr><th>Year ended</th><th>Jan 2025</th><th>Jan 2024</th></tr></thead>
        <tbody><tr><th>Net income</th><td class="{"chosen" if not state else ""}">240</td>
        <td class="{"chosen" if state else ""}">180</td></tr></tbody></table>'''
    return f'''<div class="rooms"><small>DataWedge · Set Config</small>
        <div class="open"><b>Photo</b><code>free_form_capture</code></div>
        <div class="{"open" if state else "blocked"}"><b>Text</b><code>{"free_form_ocr" if state else "Not listed"}</code></div></div>'''


def panel(i,w):
    buttons = ''.join(f'<button type="button" data-mode="{n}" aria-pressed="{str(n==0).lower()}">{s}</button>'
                      for n,s in enumerate(w.toggle))
    snapshots = ''.join(f'''<div class="run" data-state="{n}" {"hidden" if n else ""}>
        <div class="picture">{diagram(i,n)}</div><p class="explain"><strong>{a}</strong> {b}</p></div>'''
        for n,(a,b) in enumerate(w.states))
    return f'''<section id="{w.key}" class="example p{i}" aria-labelledby="title-{i}">
    <div class="story">
      <p class="index-no">0{i+1} / {w.title}</p>
      <h2 id="title-{i}" tabindex="-1">{w.question}</h2>
      <p class="built">{w.role}</p>
      <div class="links"><a class="primary" href="projects/{w.brief}.html">Case study →</a>
      <a href="{w.link[1]}">{w.link[0]} ↗</a><a href="{BOOK}{w.chapter}.html">Notes ↗</a></div>
    </div>
    <div class="workbench">
      <div class="switches"><span>{"Starting condition" if i == 0 else "Try the example"}</span>
        <div class="toggle" role="group" aria-label="Change the example">{buttons}</div>
      </div>
      <div class="results" aria-live="polite" aria-atomic="true">{snapshots}</div>
      {replay(i)}
    </div>
    {related(w)}</section>'''


def home():
    panels = ''.join(panel(i,w) for i,w in enumerate(WORK))
    return page('Zhentong (Tony) Ye · Applied AI & Frontend Engineering', f'''
    <section class="profile" aria-label="About me and my work">
      <div class="profile-copy">
        <p class="status"><svg viewBox="0 0 30 30" aria-hidden="true"><path d="M2 14 28 16M15 2l-.5 26M5 5l19 20M5 24 24 5"/></svg>Seeking a Summer 2027 internship</p>
        <h1>I build tools<br>for <em>AI agents.<svg viewBox="0 0 290 20" preserveAspectRatio="none" aria-hidden="true"><path d="M3 15Q131 -4 286 7 M46 16Q185 2 264 11"/></svg></em></h1>
        <p class="intro">I’m Tony, a Northwestern MSCS student. I build AI agent applications and forward-deployed workflows end to end, from retrieval, permissions, and runtime diagnostics to the React, TypeScript, and 3D WebGL interfaces people use to inspect and trust them.</p>
        <div class="actions"><a class="cta" href="#agent-continue">Try Agent Continue ↓</a>
          <a href="{SOURCE}">GitHub ↗</a><a href="{PROFILE}">LinkedIn ↗</a></div>
      </div>
      {orbit()}
    </section>
    <section id="projects" aria-label="Selected work">
      <header class="selection"><h2>Selected work</h2>{index_links()}</header>
      <div class="stage" id="demo">{panels}</div>
    </section>
    <section id="background" class="directory" aria-labelledby="experience-title">
      <h2 id="experience-title">Experience<br> &amp; education</h2>
      <div class="timeline">
        <a href="projects/spartina-studio.html"><small>2026 · Frontend &amp; 3D WebGL contributor · Spartina Technology</small>
        <b>Spartina Studio&nbsp;↗</b><span>With Yingda Yu and the Spartina Technology team, I contributed 3D PBR lighting, soft contact shadows, parametric camera-rim mold details, smooth rotation, and regression checks for the live 3D phone-case studio.</span></a>
        <a href="projects/artisk-agent-product.html"><small>Summer 2026 · Software Engineering Intern</small>
        <b>Artisk Inc.&nbsp;↗</b><span>I built four React/TypeScript specialist views that pass structured customer case history across handoffs, plus citation and architecture tests with the team.</span></a>
        <a href="projects/osef-video-evidence.html"><small>First-author preprint · arXiv:2607.29401v3</small>
        <b>OSEF: Video evidence for action plans&nbsp;↗</b><span>I combined overlapping clips to improve joint plan-and-interval accuracy and showed how timestamp rounding alone can flip which method wins.</span></a>
        <div><small>Education</small><b>Northwestern University</b><span>MS in Computer Science · Expected June 2028<br>BA in Mathematical Sciences · Wenzhou-Kean University, 2026</span></div>
      </div>
    </section>
    <section id="labs" class="directory" aria-labelledby="labs-title">
      <h2 id="labs-title">Browser labs</h2>
      <div class="lab-list">
        <a href="browser-rag/systems-lab.html">Compare search permissions <span>Systems lab →</span></a>
        <a href="browser-rag/notebook.html">Trace a search from document to draft <span>Notebook →</span></a>
        <a href="browser-rag/inspector.html">Find a passage in a PDF <span>PDF inspector →</span></a>
      </div>
    </section>''')
