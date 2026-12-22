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
         'I built a browser extension that connects to Linux via Windows. Six checks isolate a failure.',
         'Tracing a stalled command',
         ('Browser key expired', 'Commands paused'),
         (('Pairing failed.', 'The bridge rejected the browser’s key before the command reached Linux.'),
          ('Paused by the operator.', 'The same key passed. The bridge stopped the command by design.')),
         ('Releases', 'https://github.com/Spartina-Technology/agent-continue/releases')),
    Work('weflow-harness', 'WeFlow', 'Agent permissions', 'weflow-harness',
         'blog-weflow-09-project-hint-and-scope',
         'I built a lab and tests for WeFlow to check which messages an agent can search. Yingda Yu and contributors built the chat app.',
         'One search, two chat rooms',
         ('Packaging only', 'Both rooms'),
         (('One result · Thursday', 'The training room is off limits. Its message drops out before either result gets a score.'),
          ('Two results · Tuesday and Thursday', 'Both rooms are visible. Tuesday is a training date. Only the packaging team mentioned shipping.')),
         ('Source', 'https://github.com/1235357/weflow-harness')),
    Work('nvidia-rag', 'Financial RAG', 'Document search', 'financial-rag',
         '03-ranking-is-not-confidence',
         'I built a Python search service and a PDF viewer that highlights the passage behind an answer.',
         'From an answer to a table cell',
         ('Jan 2025', 'Jan 2024'),
         (('$240 million', 'The heading picks the column. The table supplies the unit.'),
          ('$180 million', 'The passage stays the same. The answer moves one column to the right.')),
         ('PDF lab', 'browser-rag/inspector.html')),
    Work('forge-docs', 'Zebra TechDocs', 'Developer support', 'zebra-techdocs',
         'blog-zebra-02-versioned-triage',
         'I helped Northwestern’s Forge team review 54 forum cases and check nine findings against Zebra’s developer guides.',
         'A scanner setting across two editions',
         ('Guide 11.2', 'Guide 15.0'),
         (('Ask for the installed version.', 'The older table lists photo capture alone. An omitted setting tells us little about the scanner itself.'),
          ('The guide lists text recognition.', 'The newer table has a separate OCR setting. Check the installed version before recommending it.')),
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
ICONS = (
    'M4 5h24v19H4z M4 10h24 M9 14l4 3-4 3 M16 20h6',
    'M6 14h20v14H6z M10 14V9a6 6 0 0 1 12 0v5 M16 19v4',
    'M5 5h22v22H5z M5 12h22 M5 20h22 M18 12v15',
    'M5 5h16l6 6v16H5z M20 5v7h7 M10 19l4 4 8-8',
)


def neighbours(w):
    return [(v, label) for a, b, label in EDGES if w.key in (a, b)
            for v in WORK if v.key in (a, b) and v != w]


def related(w, prefix=''):
    return '<nav class="pair" aria-label="Related projects">' + ''.join(
        f'<a href="{prefix}index.html#{v.key}" data-peer="{v.key}" data-sketch="{prefix}{v.brief}.svg" '
        f'data-caption="{escape(v.question)}">{label} <strong>{v.title} ↗</strong></a>'
        for v, label in neighbours(w)) + '</nav>'


def page(title, body, prefix='', book=False):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="theme-color" content="#f2f2ef">
<meta name="description" content="{"Hands-on chapters about building AI tools." if book else "Zhentong Ye, Northwestern MSCS. Try four small examples from my work on AI agents, document search and developer tools."}">
<link rel="stylesheet" href="{prefix}resume.css"><link rel="stylesheet" href="{prefix}peek.css">
<noscript><style>.toggle{{display:none}}</style></noscript><script defer src="{prefix}resume.js"></script>
<link rel="stylesheet" href="sky.css"><script defer src="sky-index.js"></script><script defer src="sky.js"></script></head>
<body class="folio"><a class="skip" href="#main-content">Skip to content</a>
<header class="bar"><div class="wrap"><a aria-current="page" class="brand" href="{prefix}index.html"><i></i>Zhentong Ye</a>
<nav><a href="{prefix}index.html#projects">Work</a><a href="{prefix}index.html#background">Experience</a>
<a href="{BOOK}" {"aria-current='page'" if book else ""}>Engineering notes ↗</a></nav></div></header>
<main class="wrap" id="main-content">{body}</main>
<footer class="wrap colophon"><span>Zhentong Ye · Evanston, IL</span><a href="{SOURCE}">GitHub ↗</a><a href="{PROFILE}">LinkedIn ↗</a><a href="{prefix}orbit.excalidraw" download>Orbit drawing</a><a href="{prefix}SITE-LICENSE.txt">License</a></footer></body></html>"""


def orbit():
    nodes = ''.join(f'''<a href="#{w.key}" class="planet p{i}" data-pick="{w.key}">
        <svg aria-hidden="true" viewBox="0 0 32 32"><path d="{ICONS[i]}"/></svg>
        <span><b>{w.title}</b><small>{w.subject}</small></span></a>''' for i,w in enumerate(WORK))
    return f'''<div class="system-slot"><div class="system">
    <div class="sky-tools" role="group" aria-label="Map controls" hidden>
      <button type="button" class="motion">Pause</button>
      <button type="button" class="out" aria-label="Zoom out">−</button>
      <button type="button" class="fit" aria-label="Reset zoom and position" title="Fit all orbits">100%</button>
      <button type="button" class="in" aria-label="Zoom in">+</button>
      <button type="button" class="expand" aria-haspopup="dialog">Expand ↗</button>
    </div>
    <div class="sky-window" hidden>
      <canvas tabindex="0" aria-label="Project orbits. Arrow keys pan, plus and minus zoom, zero resets, space pauses. Choose a project below or expand for chapters."></canvas>
      <div class="sky-hint" hidden></div>
    </div>
    <nav class="orbit" aria-label="Choose a project">
    <img class="orbits" src="orbit.svg" alt=""/>{nodes}</nav>
    </div></div>
    <dialog id="sky" aria-label="Knowledge orbits">
      <div class="sky-layout"><div class="sky-wide"></div>
      <aside class="sky-aside">
        <header><h2>Knowledge orbits</h2><small>4 projects · 51 notes</small></header>
        <select aria-label="Choose a project or chapter"></select>
        <div class="sky-details" aria-live="polite"></div>
        <p class="sky-guide">Zoom, then drag to pan. Each rock opens a note. The comet follows a link from the current chapter.</p>
      </aside></div>
    </dialog>'''


def diagram(i, state):
    if i == 0:
        steps = (('Bridge','200 · Ready'), ('Pairing','OK' if state else '403 · Rejected'),
                 ('Command','423 · Paused' if state else 'Not tested'))
        return '<ol class="route">' + ''.join(
            f'<li class="{"stop" if n == 1+state else "idle" if n>1+state else "pass"}"><small>{a}</small><b>{b}</b></li>'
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
    <div class="tagline"><span>0{i+1} / {w.title}</span><small>Local simulation</small></div>
    <h2 id="title-{i}" tabindex="-1">{w.question}</h2><p class="built">{w.role}</p>
    <div class="toggle" role="group" aria-label="Change the example">{buttons}</div>
    <div aria-live="polite" aria-atomic="true">{snapshots}</div>
    <div class="links"><a class="primary" href="projects/{w.brief}.html">Case study →</a>
    <a href="{w.link[1]}">{w.link[0]} ↗</a><a href="{BOOK}{w.chapter}.html">Notes ↗</a></div>
    {related(w)}</section>'''


def home():
    panels = ''.join(panel(i,w) for i,w in enumerate(WORK))
    return page('Zhentong (Tony) Ye · Applied AI engineering', f'''
    <section class="profile">
    <img width="88" height="94" src="assets/portrait/zhentong-ye.jpg" alt=""/>
    <div><p class="mono">Northwestern University · MS in Computer Science</p>
    <h1>Zhentong <span>(Tony)</span> Ye</h1>
    <p>I build tools that help people see what an AI agent did and where it went wrong.</p></div>
    <div class="contact"><b>Seeking a Summer 2027 internship</b>Applied AI &amp; software engineering
    <div><a href="{PROFILE}">LinkedIn ↗</a><a href="{SOURCE}">GitHub ↗</a></div></div></section>
    <div class="rule" id="projects"><h2>Selected work</h2><span>Choose a project ↓</span></div>
    <div class="stage" id="demo">{orbit()}<div>{panels}</div></div>
    <div class="rule" id="background"><h2>Experience &amp; education</h2></div>
    <section class="timeline" aria-label="Selected experience">
    <a href="projects/artisk-agent-product.html"><small>Summer 2026 · Engineering intern</small>
    <b>Artisk Inc. ↗</b><span>I built four React views so specialists could pass a case along without asking the customer to start over.</span></a>
    <a href="projects/osef-video-evidence.html"><small>Research · First-author preprint</small>
    <b>Video evidence for action plans ↗</b><span>I tested how changing the reference times affects the score for the same predicted video clips.</span></a>
    <div><small>Education</small><b>Northwestern University</b><span>MS in Computer Science · Expected 2028<br>BA in Mathematical Sciences · Wenzhou-Kean University, 2026</span></div></section>''')
