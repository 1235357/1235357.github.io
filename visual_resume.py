"""Compose the curated résumé and the separate, linked book in a guarded staging tree."""
from dataclasses import dataclass
from html import escape

from project_paths import WEFLOW_CHATS_URL, WEFLOW_SEARCH_URL

BOOK = 'https://1235357.github.io/agent-delivery-handbook/notes/'

BRUSH_UNDERLINE_SVG = (
    '<svg class="brush-underline" viewBox="0 0 290 20" preserveAspectRatio="none" aria-hidden="true">'
    '<path d="M3 15Q131 -4 286 7 M46 16Q185 2 264 11"/></svg>'
)

PAPER_BOOT_SCRIPT = (
    "<script>(function(){try{if(localStorage.getItem('sunlit-paper-variant')==='forest'){"
    "document.documentElement.dataset.paper='forest';"
    "var m=document.querySelector('meta[name=\"theme-color\"]');"
    "if(m)m.setAttribute('content','#f8f9f5');"
    "}}catch(e){}})();</script>"
)

PAPER_VARIANT_BUTTON = (
    '<button type="button" class="paper-variant-btn" data-paper-toggle aria-pressed="false" '
    'title="Switch paper ink: Sunlit Klein / Forest Ink">'
    '<span class="paper-swatch" aria-hidden="true"></span>'
    '<span class="paper-label">Forest ink</span></button>'
)


@dataclass(frozen=True)
class Work:
    key: str
    title: str
    subject: str
    brief: str
    chapter: str
    role: str
    question: str
    toggle: tuple[str, ...]
    states: tuple[tuple[str, str], ...]
    link: tuple[str, str]
    cluster: str = 'agents'
    color: str = '#002fa7'
    pigment: str = '#dce6fa'
    tag_context: str = ''
    tag_example: str = ''
    tag_idea: str = ''
    tag_verified: str = ''
    live_demo: tuple[str, str] | None = None
    note_n: int = 1
    note_title: str = ''
    note_fragment: str = ''
    note_preview: str = ''

    @property
    def note_url(self) -> str:
        return f'{BOOK}{self.chapter}.html{self.note_fragment}'


CLUSTER_LABELS = {
    'agents': 'Agents',
    'frontend': 'Frontend & 3D',
    'rag': 'RAG & Triage',
    'research': 'Research',
}


# Illustrative readers, shared by the home comparison and the résumé deep link.
# The Python role identifiers are documented separately on the case page.
WEFLOW_SEARCH = 'When will my order ship?'
WEFLOW_READERS = (
    ('Customer', 1, 'The FAQ gives a range.', 'The customer still needs a confirmed shipping date.'),
    ('Packaging', 2, 'Thursday is tentative.', 'The team can see the proposal. It still needs approval.'),
    ('Both teams', 3, 'Tuesday is for training.', 'Opening one more chat adds a date that has nothing to do with shipping.'),
)
WEFLOW_MESSAGES = (
    ('Public FAQ', 'Usually 3 to 5 business days'),
    ('Packaging', 'Thursday · Proposed shipment'),
    ('Training', 'Tuesday · Staff onboarding'),
)


def weflow_rooms(state):
    visible = WEFLOW_READERS[state][1]
    return tuple(
        (name, message, 'open') if index < visible else (name, 'Private', 'blocked')
        for index, (name, message) in enumerate(WEFLOW_MESSAGES)
    )


# The forum post names a guide, but never reports the scanner's installed build.
# Both pages compare the selected_workflow_name rows in the Set Config tables.
ZEBRA_SCANNER = 'Same scanner · DataWedge build unknown'
ZEBRA_GUIDES = (
    {
        'label': 'Guide 11.2',
        'query': ZEBRA_SCANNER,
        'rows': (
            ('Photo capture', 'free_form_capture', 'open'),
            ('Text recognition', 'Not listed in this table', 'blocked'),
        ),
        'strong': 'The 11.2 table lists a way to take a photo.',
        'text': 'Did the writer leave out the text setting, or does the software lack it? This table alone can’t tell us.',
    },
    {
        'label': 'Guide 15.0',
        'query': ZEBRA_SCANNER,
        'rows': (
            ('Photo capture', 'free_form_capture', 'open'),
            ('Text recognition', 'free_form_ocr', 'open'),
        ),
        'strong': 'The 15.0 table lists both settings.',
        'text': 'Optical character recognition (OCR) turns a photo into text. We still need the scanner’s full software version to check whether it supports OCR.',
    },
)
ZEBRA_DEMO = (*ZEBRA_GUIDES, {
    'label': 'Ask for the build',
    'query': ZEBRA_SCANNER,
    'rows': (
        ('Guide the developer cited', '11.2', 'open'),
        ('Text recognition on this scanner', 'Unconfirmed', 'blocked'),
    ),
    'strong': 'Which DataWedge build does the scanner show?',
    'text': 'I’d check the full version number against the matching manual and release notes before suggesting a setting.',
})


WORK = (
    Work(
        key='agent-continue',
        title='Agent Continue',
        subject='Cross-OS agent runtime',
        brief='agent-continue',
        chapter='blog-ac-03-l1-l6-recovery',
        role='I started Agent Continue and worked with coding agents on its Windows bridge. I wanted to see exactly where a command stopped on its way from the browser to Linux. Yingda Yu built the multi-chat scheduler.',
        question='Why did the command stop?',
        toggle=('Key rejected (403)', 'Paused lock (423)', 'SSH check'),
        states=(
            ('Windows rejected the browser key.', 'Windows answered the health check. The next request failed at the key check, before Linux received a command.'),
            ('The key worked, then policy paused it.', 'A paused bridge blocks the tool call with 423. The diagnostic report can still arrive with HTTP 200.'),
            ('Local hops passed; OpenSSH timed out.', 'Browser, relay, and Windows Bridge cleared their checks. The stall sits in the OpenSSH tunnel to Linux.'),
        ),
        link=('v6.7.0 Releases', 'https://github.com/Spartina-Technology/agent-continue/releases'),
        cluster='agents',
        color='#002fa7',
        pigment='#dce6fa',
        tag_context='Green browser badges hide which cross-OS hop failed.',
        tag_example='A health check can pass while a tool call is blocked.',
        tag_idea='Check identity and pause state before retrying.',
        tag_verified='In v6.7.0, browsers share memory pressure signals so they can stagger retries. The bridge still offers 18 core and eight optional desktop tools.',
        live_demo=('Bridge guide', 'https://spartina-technology.github.io/agent-continue/'),
        note_n=23,
        note_title='A running bridge and a rejected key',
    ),
    Work(
        key='weflow-harness',
        title='WeFlow-Harness',
        subject='Chat permissions',
        brief='weflow-harness',
        chapter='blog-weflow-09-project-hint-and-scope',
        role='I worked on search permissions and built a browser lab for WeFlow, a team assistant by Yingda Yu and the Spartina contributors.',
        question='Who can see the shipping date?',
        toggle=tuple(reader[0] for reader in WEFLOW_READERS),
        states=tuple(reader[2:] for reader in WEFLOW_READERS),
        link=('Switch chats in WeFlow', WEFLOW_CHATS_URL),
        cluster='agents',
        color='#9e3b28',
        pigment='#f3ded9',
        tag_context='A customer asks when an order will ship.',
        tag_example='Two chats mention different dates.',
        tag_idea='Check who can read each message before using it.',
        tag_verified='The lab uses sample chats. The case traces a search in Python.',
        live_demo=('Compare permissions', 'browser-rag/systems-lab.html'),
        note_n=19,
        note_title='Two teams, two release dates',
        note_preview='A search can put the right chat first and still show a private message underneath.',
    ),
    Work(
        key='spartina-studio',
        title='Spartina Studio',
        subject='3D WebGL & React UI',
        brief='spartina-studio',
        chapter='06-evaluation-labels-before-scores',
        role='I worked on lighting, shadows and the shape of the camera rim in Spartina’s Three.js viewer. Rotate the case and watch the highlight move along its edge.',
        question='How high is the rim around the camera?',
        toggle=('Flat 2D mockup', 'Light and shadow', 'Rim shape'),
        states=(
            ('A flat back view hides edge depth and glare.', 'Without directional lighting or contact shadows, curved case edges and raised camera lips look flat.'),
            ('The reflection moves as you turn the case.', 'Watch the light slide along the edge. The shape stays fixed.'),
            ('Check the raised edge around the opening.', 'A change to the lighting should leave these dimensions alone.'),
        ),
        link=('Open live 3D studio', 'https://studio.spartina.tech/customize'),
        cluster='frontend',
        color='#155e4a',
        pigment='#d7ebe4',
        tag_context='A flat photo hides the height of the camera rim.',
        tag_example='A longer shadow can make the same rim look taller.',
        tag_idea='Check the shape separately from how the light hits it.',
        tag_verified='Our team merged the viewer and rim changes in PRs #97–99.',
        live_demo=('Live 3D studio', 'https://studio.spartina.tech/customize'),
        note_n=6,
        note_title='Can a shadow tell you how high the rim is?',
        note_fragment='#camera-rim',
        note_preview='Move the light. The shadow changes length, even though the edge around the camera stays the same height.',
    ),
    Work(
        key='nvidia-rag',
        title='Financial RAG',
        subject='Citation & table search',
        brief='financial-rag',
        chapter='09-structured-data-rag',
        role='A search can find the right table and still quote last year’s figure. I built a search service and a PDF viewer so readers can check the number against its column heading.',
        question='How much of each dollar came from Compute?',
        toggle=('FY2025', 'FY2024', 'Omit Cloud'),
        states=(
            ('Compute brought in about 76 cents of every dollar.', 'In 2025, Compute earned $11,240 million. Add all three divisions in the same column to get $14,820 million.'),
            ('A year earlier, Compute brought in 69 cents per dollar.', 'Move one column to the right. Both figures change. Compute earned $6,530 million out of $9,410 million.'),
            ('Leave out Cloud and Compute suddenly looks bigger.', 'Compute earned the same amount. We left $1,390 million out of the total, so 83.69% describes just two divisions.'),
        ),
        link=('Open PDF lab', 'browser-rag/inspector.html'),
        cluster='rag',
        color='#1d4996',
        pigment='#dde7f7',
        tag_context='Financial tables place multiple years and divisions in one grid.',
        tag_example='Dropping one row shifts revenue share from 75.84% to 83.69%.',
        tag_idea='Keep column headers, unit lines, and exact PDF spans intact.',
        tag_verified='64-document, 48-query notebook eval and live PDF inspector.',
        live_demo=('RAG notebook', 'browser-rag/notebook.html'),
        note_n=9,
        note_title='Arithmetic on the wrong rows',
    ),
    Work(
        key='osef-video',
        title='OSEF · arXiv v3',
        subject='Video evidence research',
        brief='osef-video-evidence',
        chapter='blog-osef-video-evidence',
        role='A step in a video can span two clips. In my first-author study, I combined evidence from overlapping clips and checked how rounding the start and end times changed the result.',
        question='Which video clip actually proves the plan?',
        toggle=('Whole-video summary', 'Compatible-Mass pooling', '16-bin vs raw timestamps'),
        states=(
            ('Single-peak scoring picks Video 2 (0.31) and misses consensus.', 'Scoring each clip alone ignores two overlapping Video 1 clips that support the same action plan.'),
            ('Overlapping Video 1 clips pool to 0.59 and beat 0.31.', 'Without retraining, Compatible-Mass raises joint plan-and-interval accuracy by +2.40 to +6.79 percentage points across four cohorts.'),
            ('Fixed predictions flip winner when timestamps are unsnapped.', 'On Narrated Instructional Videos (NIV) at 0.5 overlap ratio (IoU), 16-bin rounding gives +2.40 percentage points (29.33% vs 26.93%). Raw timestamps reverse that to −3.10 points (16.32% vs 19.42%).'),
        ),
        link=('arXiv v3', 'https://arxiv.org/abs/2607.29401v3'),
        cluster='research',
        color='#7d5612',
        pigment='#efe3ca',
        tag_context='Planners guess steps from text while missing the proving clip.',
        tag_example='A 0.31 peak clip beats two overlapping Video 1 clips (0.30 + 0.29).',
        tag_idea='Pool overlapping clips (overlap ratio IoU >= 0.5) for one plan.',
        tag_verified='+2.40 to +6.79 percentage points; 16-bin vs raw reversal audited.',
        live_demo=('Reference audit note', BOOK + 'blog-osef-03-reference-sensitivity.html'),
        note_n=43,
        note_title='Finding the clip behind a plan',
    ),
    Work(
        key='forge-docs',
        title='Forge × Zebra',
        subject='Forward-deployed triage',
        brief='zebra-techdocs',
        chapter='blog-zebra-02-versioned-triage',
        role='I helped our Northwestern Forge team trace support questions to the manuals developers used. In a separate CS 496 project, I built a prototype that checks device requirements before drafting advice.',
        question='Can this scanner read the words on a label?',
        toggle=tuple(mode['label'] for mode in ZEBRA_DEMO),
        states=tuple((mode['strong'], mode['text']) for mode in ZEBRA_DEMO),
        link=('v1.0.1 Archive · 682-thread census & 54 cases', 'https://1235357.github.io/zebra-public-site-archive/'),
        cluster='rag',
        color='#334268',
        pigment='#e1e5f0',
        tag_context='An app needs to copy the words from a shipping label.',
        tag_example='The developer cited the 11.2 guide but left out the installed software version.',
        tag_idea='Compare the manuals, then ask which version runs on the scanner.',
        tag_verified='Our team reviewed 54 forum cases and verified nine documentation issues by hand.',
        live_demo=('CS 496 evidence gate', 'projects/cs496-support-evidence-gate.html'),
        note_n=35,
        note_title='One scanner, two manuals',
        note_preview='The developer needs text. One manual lists a photo setting, and the other lists a separate way to read the letters.',
    ),
)

# Store each flagship relationship once so every case study has symmetric neighbours.
EDGES = (
    ('agent-continue', 'weflow-harness', 'Access control'),
    ('weflow-harness', 'spartina-studio', 'Live product craft'),
    ('spartina-studio', 'nvidia-rag', 'Visual inspection'),
    ('nvidia-rag', 'osef-video', 'Citation grounding'),
    ('osef-video', 'forge-docs', 'Benchmark & doc triage'),
    ('forge-docs', 'agent-continue', 'Device checks'),
)

SATELLITES = (
    ('debate-engine', 'DebateEngine & ReviewReceipt', 'projects/debate-engine.html', 'debate-engine.svg',
     'Multi-agent typed critique (PyPI v0.2.0 with JerryshuaiwuDong) plus independent order-masked blind voting in React and Hono.'),
    ('cs496-support-evidence-gate', 'CS 496 Evidence Gate', 'projects/cs496-support-evidence-gate.html', 'cs496-support-evidence-gate.svg',
     'Independent Python three-valued precondition gate that halts drafting on missing or unmet scanner versions with offline receipts.'),
    ('browser-rag-evidence-inspector', 'CS 381 PDF Inspector', 'projects/browser-rag-evidence-inspector.html', 'browser-rag-evidence-inspector.svg',
     'Northwestern CS 381 browser architecture isolating document and request IDs so stale async replies never highlight the wrong PDF.'),
    ('qwen-tool-call-controller', 'CS 461 Qwen Controller', 'projects/qwen-tool-call-controller.html', 'qwen-tool-call-controller.svg',
     'Solo Python tool-call controller around frozen Qwen2.5-3B-Instruct that lifted fixed-suite accuracy from 0/7 to 7/7.'),
    ('newspulse-cs310', 'NewsPulse', 'projects/newspulse-cs310.html', 'newspulse-cs310.svg',
     'Northwestern CS 310 walk-forward news sentiment backtest with strict temporal cutoffs and a standalone static replay demo.'),
    ('llava-gi', 'LLaVA-GI', 'projects/llava-gi.html', 'llava-gi.svg',
     'Wenzhou-Kean research collaboration auditing duplicate endoscopy frames in Kvasir-VQA and running LLaVA-13B adapter evaluations.'),
    ('wku-overseas-lead-qualification', 'Overseas Lead Scorecard', 'projects/wku-overseas-lead-qualification.html', 'wku-overseas-lead-qualification.svg',
     'Weighted proof-of-concept buyer scorecard and review dashboard separating product fit from stale contact quality.'),
)

PROFILE = 'https://www.linkedin.com/in/tony-zhentong-ye/'
SOURCE = 'https://github.com/1235357'

SKY_ANCHORS = (
    'sun',
    'star-agents',
    'star-frontend',
    'star-evidence',
    'lab-systems',
    'lab-inspector',
    'lab-notebook',
    'agent-continue',
    'weflow-harness',
    'spartina-studio',
    'nvidia-rag',
    'osef-video',
    'forge-docs',
    'artisk-agent-product',
    'browser-rag-evidence-inspector',
    'cs496-support-evidence-gate',
    'debate-engine',
    'heterogeneous-systems',
    'llava-gi',
    'newspulse-cs310',
    'qwen-tool-call-controller',
    'wku-overseas-lead-qualification',
)


def neighbours(w):
    return [(v, label) for a, b, label in EDGES if w.key in (a, b)
            for v in WORK if v.key in (a, b) and v != w]


def related(w, prefix=''):
    return '<nav class="pair" aria-label="Related projects">' + ''.join(
        f'<a href="{prefix}index.html#{v.key}" data-peer="{v.key}" data-node="{v.key}" '
        f'data-kind="Planet" data-role="planet" data-title="{escape(v.title)}" '
        f'data-sketch="{prefix}{v.brief}.svg" data-caption="{escape(v.question)}" '
        f'data-summary="{escape(v.role)}">{label} <strong>{v.title} ↗</strong></a>'
        for v, label in neighbours(w)) + '</nav>'


def masthead(prefix=''):
    return f"""<header class="masthead"><div class="wrap">
    <a class="signature" href="{prefix}index.html">
      <img src="{prefix}assets/portrait/zhentong-ye.jpg" width="32" height="32" alt="">
      <span>Zhentong <i>(Tony)</i> Ye</span></a>
    <nav aria-label="Main navigation">
      <a href="{prefix}index.html#universe">Universe</a>
      <a href="{prefix}index.html#projects">Work</a>
      <a href="{prefix}index.html#background">Experience</a>
      <a href="{prefix}index.html#labs">Labs</a>
      <a href="{BOOK}">Engineering notes ↗</a>
      {PAPER_VARIANT_BUTTON}</nav>
    </div></header>"""


def page(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{escape(title)}</title><meta name="theme-color" content="#fbfaf8">
<meta name="description" content="Zhentong (Tony) Ye, Northwestern MSCS. Explore my AI and frontend work. Trace a stalled command, check a figure against its source, or turn a 3D phone case in the light.">
{PAPER_BOOT_SCRIPT}
<link rel="preload" href="newsreader-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="paper.css"><link rel="stylesheet" href="resume.css"><link rel="stylesheet" href="peek.css"><link rel="stylesheet" href="sky.css">
<noscript><style>.toggle,.switches,.studio-controls{{display:none}}</style></noscript>
<script defer src="sky-index.js"></script><script defer src="universe-graph.js"></script><script defer src="rough.js"></script><script defer src="resume.js"></script><script defer src="sky.js"></script></head>
<body class="folio"><a class="skip" href="#main-content">Skip to content</a>
{masthead()}
<main class="wrap" id="main-content">{body}</main>
<footer class="wrap colophon"><span>Zhentong Ye · Evanston, IL</span><a href="{SOURCE}">GitHub ↗</a><a href="{PROFILE}">LinkedIn ↗</a><a href="orbit.excalidraw" download>Excalidraw source ↓</a><a href="SITE-LICENSE.txt">License</a></footer></body></html>"""


def index_links():
    nodes = ''.join(f'''<a href="#{w.key}" class="planet p{i}" data-pick="{w.key}">
        <span class="planet-symbol" aria-hidden="true"></span>
        <span class="planet-copy"><b>{w.title}</b><small>{w.subject}</small></span></a>''' for i, w in enumerate(WORK))
    return f'<nav class="orbit" aria-label="Choose a flagship project">{nodes}</nav>'


def observatory():
    anchors = ''.join(f'<span id="sky-{k}"></span>' for k in SKY_ANCHORS)
    return f'''<section id="sky" class="universe-observatory" aria-label="Interactive 3D knowledge universe">
      <span id="universe" class="universe-anchor" aria-hidden="true"></span>
      <span id="sky-local-models" class="universe-anchor" aria-hidden="true"></span>
      <div class="sky-anchors" hidden aria-hidden="true">{anchors}</div>
      <div class="sky-head">
        <div class="sky-head-copy">
          <h2>Knowledge universe</h2>
          <span class="sky-count">6 projects · 51 notes</span>
        </div>
        <div class="sky-lenses" role="group" aria-label="Focus the map on a skill or see all projects">
          <button type="button" data-lens="all" aria-pressed="true">All</button>
          <div class="sky-story-pills" role="group" aria-label="Choose a project path"></div>
          <button type="button" data-lens="research" aria-pressed="false">Research</button>
        </div>
      </div>
      <div class="sky-shell">
        <div class="sky-stage">
          <div class="system-slot">
            <div class="system">
              <img class="orbits" src="orbit.svg" alt="Illustrated 3D knowledge universe">
              <div class="sky-story-bar" role="region" aria-label="Career storylines" hidden>
                <div class="sky-story-controls">
                  <div class="sky-story-nav" role="group" aria-label="Step through storyline" hidden>
                    <button type="button" class="sky-story-prev" aria-label="Previous storyline step" title="Previous step">←</button>
                    <button type="button" class="sky-story-next" aria-label="Next storyline step" title="Next step">→</button>
                  </div>
                  <span class="sky-position" aria-live="polite"></span>
                  <div class="sky-story-steps" aria-label="Storyline steps"></div>
                </div>
                <button type="button" class="sky-story-auto" aria-pressed="false" title="Cycle through the four project paths">Auto-tour</button>
                <div class="sky-story-caption-row">
                  <p class="sky-story-caption" aria-live="polite"></p>
                </div>
              </div>
              <div class="sky-window" hidden>
                <canvas tabindex="0" aria-label="Project map. Enter opens the selection. Scroll to zoom, drag to rotate. Use arrow keys to rotate, Shift and arrows to pan, plus and minus to zoom, zero to fit, R to reset and Space to pause. All entries are in the menu after the controls." aria-controls="sky-selection"></canvas>
                <div class="sky-hint" hidden></div>
                <div class="sky-scale" aria-hidden="true"><span></span></div>
                <div class="sky-3d-badge" aria-hidden="true">Scroll inside map to zoom · Drag to tilt 3D</div>
              </div>
              <button class="sky-open-selection" type="button" aria-controls="sky-selection"><span></span> <b>Details ↓</b></button>
              <div class="sky-tools" role="group" aria-label="Universe controls" hidden>
                <button type="button" class="motion">Pause</button>
                <button type="button" class="core-mode" aria-pressed="false" title="Switch central three-body star choreography">Core: Trinary</button>
                <div class="sky-zoom" role="group" aria-label="Map zoom">
                  <button type="button" class="out" aria-label="Zoom out">−</button>
                  <button type="button" class="fit" aria-label="Reset zoom and position" title="Fit all orbits">100%</button>
                  <button type="button" class="in" aria-label="Zoom in">+</button>
                </div>
                <span class="sky-lod-pill" aria-live="polite">System view</span>
                <button type="button" class="tilt-reset" aria-label="Reset 3D tilt">Reset 3D</button>
                <button type="button" class="theater" aria-pressed="false">Full view</button>
              </div>
            </div>
          </div>
        </div>
        <aside class="sky-inspector" id="sky-selection" aria-label="Selected map entry">
          <header><h2>Selection</h2></header>
          <button type="button" class="sky-back-map">↑ Back to map</button>
          <details class="map-key"><summary>Map key</summary><div class="sky-guide">
            <span>Star · Engineering skill</span>
            <span>Planet · Featured project</span>
            <span>Moon · Project or lab</span>
            <span>Asteroid · Note</span>
            <span>Beacon · Education</span>
            <span>Comet · Bridge</span>
          </div></details>
          <nav class="static-choices" aria-label="Direct project links"><a href="#agent-continue">Trace a stalled command →</a><a href="#nvidia-rag">Check a financial figure →</a><a href="#spartina-studio">Try a 3D preview →</a><a href="https://1235357.github.io/agent-delivery-handbook/notes/">Read the engineering notes ↗</a></nav>
          <select class="sky-jump" aria-label="Jump to any project, lab, or chapter"></select>
          <div class="sky-details" aria-live="polite"></div>
        </aside>
      </div>
    </section>'''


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
        <ol class="route route-5">
          <li class="pass"><small>Browser</small><b><span>Ext<i> · </i></span>Sent</b></li>
          <li class="pass"><small>Relay</small><b><span>200<i> · </i></span>Key OK</b></li>
          <li class="pass" data-replay-bridge><small>Windows Bridge</small><b><span>200<i> · </i></span>Paired</b></li>
          <li class="idle" data-replay-ssh><small>OpenSSH</small><b>Untested</b></li>
          <li class="idle" data-replay-linux><small>Linux</small><b>Untested</b></li>
        </ol>
      </div>
      <p class="explain"><strong>Windows accepted the re-paired browser key.</strong> <span>Run the SSH probe next to verify Linux reachability.</span></p>
    </div>
    <button class="try-again" type="button" hidden>Re-pair browser key →</button>'''


def diagram(i, state):
    if i == 0:
        if state == 0:
            steps = (
                ('Browser', 'Ext · Sent', 'pass'),
                ('Relay', '200 · Routed', 'pass'),
                ('Windows Bridge', '403 · Denied', 'stop'),
                ('OpenSSH', 'Skipped', 'idle'),
                ('Linux', 'Untested', 'idle'),
            )
        elif state == 1:
            steps = (
                ('Browser', 'Ext · Sent', 'pass'),
                ('Relay', '200 · Key OK', 'pass'),
                ('Windows Bridge', '423 · Paused', 'stop'),
                ('OpenSSH', 'Skipped', 'idle'),
                ('Linux', 'Untested', 'idle'),
            )
        else:
            steps = (
                ('Browser', 'Ext · Sent', 'pass'),
                ('Relay', '200 · Key OK', 'pass'),
                ('Windows Bridge', '200 · Active', 'pass'),
                ('OpenSSH', 'SSH · Timeout', 'stop'),
                ('Linux', 'Untested', 'idle'),
            )
        return '<ol class="route route-5">' + ''.join(
            f'<li class="{cls}"><small>{a}</small><b>{route_label(b)}</b></li>'
            for a, b, cls in steps
        ) + '</ol>'

    if i == 1:
        rows = ''.join(
            f'<div class="{status}"><b>{escape(room)}</b><span>{escape(message)}</span></div>'
            for room, message, status in weflow_rooms(state)
        )
        visible = WEFLOW_READERS[state][1]
        return f'''<div class="rooms">
        <div class="room-prompt"><small>Sample search · {visible} of {len(WEFLOW_MESSAGES)} sources visible</small>
        <strong>{escape(WEFLOW_SEARCH)}</strong></div>{rows}
        </div>'''

    if i == 2:
        mode_meta = (
            ('mode-2d', 0, 0, 'Flat 2D back print', 'No glare · No contact shadow', 'Unchecked'),
            ('mode-pbr', -22, 10, '3D PBR + soft contact shadow', 'Specular glare + smooth rotation', 'Viewer checks PASS'),
            ('mode-mold', 26, 13, 'Parametric camera-rim mold', 'Raised rim lip + camera opening', 'Viewer & mold split PASS'),
        )
        cls, yaw, pitch, mode_title, detail_note, check_note = mode_meta[state]
        controls = '' if state == 0 else f'''<div class="studio-controls">
            <label><span>Tilt angle</span>
              <input type="range" class="studio-angle" min="-36" max="36" value="{yaw}" aria-label="Adjust 3D phone case angle">
              <output class="studio-deg">{yaw}°</output>
            </label>
            <div class="studio-presets" role="group" aria-label="Angle presets">
              <button type="button" class="studio-preset" data-yaw="-28" data-pitch="10">Left edge</button>
              <button type="button" class="studio-preset" data-yaw="0" data-pitch="4">Front</button>
              <button type="button" class="studio-preset" data-yaw="28" data-pitch="13">Camera rim</button>
            </div>
          </div>'''
        return f'''<div class="studio-3d {cls}" style="--yaw:{yaw}deg;--pitch:{pitch}deg;--glare-x:{50 + yaw * 1.1:.1f}%;--shadow-x:{-yaw * 0.45:.1f}px">
          <div class="studio-stage" data-interactive="{str(state != 0).lower()}">
            <div class="phone-case" aria-hidden="true">
              <div class="case-edge"></div>
              <div class="case-face">
                <div class="case-glare"></div>
                <div class="camera-island">
                  <div class="camera-rim"></div>
                  <span class="lens l1"></span>
                  <span class="lens l2"></span>
                  <span class="flash"></span>
                </div>
                <div class="case-art"><span>SPARTINA</span><small>{escape(mode_title)}</small></div>
              </div>
            </div>
            <div class="contact-shadow" aria-hidden="true"></div>
          </div>
          <div class="studio-readout">
            <div class="studio-badges">
              <span class="studio-pill">{escape(detail_note)}</span>
              <span class="studio-pill is-check">{escape(check_note)}</span>
            </div>
            {controls}
          </div>
        </div>'''

    if i == 3:
        if state == 0:
            share_pct, other_pct, cloud_pct = 75.84, 14.78, 9.38
            eq = '$11,240 ÷ $14,820 = 75.84%'
            cloud_cls = ''
            col25_cls, col24_cls = 'chosen', ''
        elif state == 1:
            share_pct, other_pct, cloud_pct = 69.39, 19.23, 11.37
            eq = '$6,530 ÷ $9,410 = 69.39%'
            cloud_cls = ''
            col25_cls, col24_cls = '', 'chosen'
        else:
            share_pct, other_pct, cloud_pct = 83.69, 16.31, 0.0
            eq = '$11,240 ÷ $13,430 = 83.69% (missing Cloud)'
            cloud_cls = 'omitted'
            col25_cls, col24_cls = 'chosen', ''
        return f'''<div class="fin-demo">
          <table><caption>Horizon Photonics · sample figures in $ millions</caption>
          <thead><tr><th scope="col">Division</th><th scope="col" class="{col25_cls}">FY2025</th><th scope="col" class="{col24_cls}">FY2024</th></tr></thead>
          <tbody>
            <tr><th scope="row">Data Center Compute</th><td class="{col25_cls}">11,240</td><td class="{col24_cls}">6,530</td></tr>
            <tr><th scope="row">Networking</th><td class="{col25_cls}">2,190</td><td class="{col24_cls}">1,810</td></tr>
            <tr class="{cloud_cls}"><th scope="row">Sovereign Cloud</th><td class="{col25_cls if not cloud_cls else ""}">1,390</td><td class="{col24_cls}">1,070</td></tr>
          </tbody></table>
          <div class="share-wrap">
            <div class="share-bar" aria-hidden="true">
              <span class="seg-compute" style="width:{share_pct:.2f}%"></span>
              <span class="seg-net" style="width:{other_pct:.2f}%"></span>
              <span class="seg-cloud" style="width:{cloud_pct:.2f}%"></span>
            </div>
            <div class="share-eq"><strong>{escape(eq)}</strong><span>Compute · Networking · {"Cloud dropped" if state == 2 else "Cloud"}</span></div>
          </div>
        </div>'''

    if i == 4:
        if state == 0:
            return '''<div class="osef-demo">
              <div class="clip-track">
                <small>Video 1 · Two overlapping cuts (unpooled)</small>
                <div class="track-rail">
                  <span class="clip-bar is-muted" style="left:6%;width:42%">[1,7] · 0.30</span>
                  <span class="clip-bar is-muted is-low" style="left:6%;width:49%">[1,8] · 0.29</span>
                </div>
              </div>
              <div class="clip-track">
                <small>Video 2 · Single peak candidate (top pick)</small>
                <div class="track-rail">
                  <span class="clip-bar is-win" style="left:36%;width:30%">Video 2 · 0.31</span>
                </div>
              </div>
              <div class="osef-summary"><span>Single-peak picks <strong>Video 2 (0.31)</strong></span><span>Overlap ignored</span></div>
            </div>'''
        if state == 1:
            return '''<div class="osef-demo">
              <div class="clip-track">
                <small>Video 1 · Compatible-Mass pooled (IoU 6/7 &gt;= 0.5)</small>
                <div class="track-rail">
                  <span class="clip-bar is-pool" style="left:6%;width:52%">0.30 + 0.29 = 0.59 · Video 1</span>
                </div>
              </div>
              <div class="clip-track">
                <small>Video 2 · Single peak candidate</small>
                <div class="track-rail">
                  <span class="clip-bar is-muted" style="left:36%;width:30%">Video 2 · 0.31</span>
                </div>
              </div>
              <div class="osef-summary"><span><strong>0.59 &gt; 0.31</strong> without retraining</span><span>4 cohorts: <strong>+2.40 to +6.79 pts</strong></span></div>
            </div>'''
        return '''<div class="osef-demo">
          <div class="endpoint-grid">
            <div class="ep-card is-pos">
              <small>16-bin rounded grid · 3-step NIV</small>
              <strong>+2.40 pts</strong>
              <span>Pooled 29.33% vs single 26.93%</span>
            </div>
            <div class="ep-card is-neg">
              <small>Raw continuous timestamps · same predictions</small>
              <strong>−3.10 pts</strong>
              <span>Pooled 16.32% vs single 19.42%</span>
            </div>
          </div>
          <div class="osef-summary"><span>Frozen model weights · 0.5 overlap ratio</span><span>Rounding convention alone flips winner</span></div>
        </div>'''

    # i == 5: Changing the manual never changes the reported device facts.
    mode = ZEBRA_DEMO[state]
    rows = ''.join(
        f'<div class="{status}"><b>{escape(name)}</b><code>{escape(value)}</code></div>'
        for name, value, status in mode['rows']
    )
    return f'''<div class="rooms">
    <div class="gate-bar is-ask"><small>{escape(mode['label'])}</small><strong>{escape(mode['query'])}</strong></div>
    {rows}</div>'''


def cue_strip(w):
    cues = (
        ('c', 'Context', w.tag_context),
        ('e', 'Example', w.tag_example),
        ('d', 'Idea', w.tag_idea),
        ('v', 'Verified', w.tag_verified),
    )
    items = ''.join(
        f'<div class="cue" data-role="{role}"><span class="cue-tag">{label}</span><p>{escape(text)}</p></div>'
        for role, label, text in cues if text
    )
    return f'<div class="cue-strip" aria-label="Learning cues">{items}</div>'


def panel(i, w):
    buttons = ''.join(
        f'<button type="button" data-mode="{n}" aria-pressed="{str(n == 0).lower()}">{escape(s)}</button>'
        for n, s in enumerate(w.toggle)
    )
    snapshots = ''.join(
        f'''<div class="run" data-state="{n}" {"hidden" if n else ""}>
        <div class="picture">{diagram(i, n)}</div><p class="explain"><strong>{escape(a)}</strong> {escape(b)}</p></div>'''
        for n, (a, b) in enumerate(w.states)
    )
    cluster_name = CLUSTER_LABELS.get(w.cluster, w.cluster)
    switch_label = {'agent-continue': 'Starting condition', 'weflow-harness': 'Who’s asking?',
                    'forge-docs': 'Compare manuals'}.get(w.key, 'Switch condition')
    return f'''<section id="{w.key}" class="example p{i}" aria-labelledby="title-{i}">
    <div class="story">
      <p class="index-no">0{i+1} / {escape(w.title)} <span class="cluster-pill">{escape(cluster_name)}</span></p>
      <h2 id="title-{i}" tabindex="-1">{escape(w.question)}</h2>
      <p class="built">{escape(w.role)}</p>
      {cue_strip(w)}
      <p class="note-thread"><a class="wiki" href="{w.note_url}" data-node="note-{w.note_n}" data-kind="Chapter" data-role="chapter" data-loc="Ch. {w.note_n:02d}" data-title="{escape(w.note_title)}" data-summary="{escape(w.note_preview)}">Ch. {w.note_n:02d} · {escape(w.note_title)}</a></p>
      <div class="links">
        <a class="primary" href="projects/{w.brief}.html">Case study →</a>
        <a href="{w.link[1]}">{escape(w.link[0])} ↗</a>
        <a class="orbit-focus" href="#sky-{w.key}" data-sky-focus="{w.key}">Focus in 3D orbit ↑</a>
      </div>
    </div>
    <div class="workbench">
      <div class="switches"><span>{switch_label}</span>
        <div class="toggle" role="group" aria-label="Change the example">{buttons}</div>
      </div>
      <div class="results" aria-live="polite" aria-atomic="true">{snapshots}</div>
      {replay(i)}
    </div>
    {related(w)}</section>'''


def satellite_strip():
    chips = ''.join(
        f'<a class="wiki sat-chip" href="{href}" data-node="{slug}" data-kind="Satellite" data-role="satellite" '
        f'data-title="{escape(label)}" data-sketch="{svg}" data-summary="{escape(summary)}">{escape(label)} ↗</a>'
        for slug, label, href, svg, summary in SATELLITES
    )
    return f'''<div class="satellite-block">
      <small class="satellite-heading">More case studies</small>
      <div class="satellite-strip" aria-label="Additional projects in orbit">{chips}</div>
    </div>'''


# Each link still describes the task in plain text with CSS, motion or SVG disabled.
def project_sketch(key):
    art = {
        'command': """<path d="M7 17Q25 15 46 16L45 51L8 52Z" fill="#ebf0fc"/>
            <path d="M8 25L45 24M13 20h1m4 0h1m4 0h1M16 32l6 5-6 5m10 0h6"/>
            <path d="M48 35Q61 32 70 34" stroke-dasharray="3 4"/>
            <path d="M79 15L103 17 101 52 79 51Z" fill="#fffefa"/>
            <path d="M84 24l13 1m-13 6h10m-10 7h10m-9 7h2" stroke="#002fa7"/>
            <g class="motif"><path d="M75 34C75 50 51 50 51 34C51 18 74 18 75 34Z" fill="#f8f3e7"/>
            <path d="M60 30v8m6-8v8" stroke="#7d5612" stroke-width="3"/></g>
            <path d="M54 15l-3-6m10 5 2-8m6 10 5-6" stroke="#9e3b28"/>""",
        'table': """<path d="M17 8L49 5 59 13 64 55 22 60Z" fill="#edf6f3"/>
            <path d="M49 6l1 9 9-1M24 18l18-2M25 26l27-3m-26 11 29-3m-27 10 27-3m-26 11 28-3M37 25l3 22M47 24l3 22" stroke="#155e4a" stroke-width="1.45"/>
            <path d="M28 38l26-3" stroke="#7d5612" stroke-width="4" opacity=".35"/>
            <g class="motif"><path d="M80 39l15 14-5 5-16-15" fill="#faf1ef"/>
            <path d="M85 29C85 51 50 52 49 30S83 5 85 29Z" fill="#ebf0fc"/>
            <path d="M55 30Q57 18 68 18" stroke="#fffefa" stroke-width="2.7"/>
            <path d="M61 35l12-12m-12 1h1m10 11h1" stroke-width="3" stroke="#155e4a"/></g>""",
        'studio': """<g transform="rotate(18 55 34)"><g class="motif">
            <rect x="40" y="6" width="33" height="55" rx="7" fill="#9e3b28"/>
            <rect x="36" y="5" width="32" height="54" rx="7" fill="#faf1ef"/>
            <rect x="40" y="10" width="15" height="15" rx="4" fill="#fffefa"/>
            <path d="M44.5 14h.2m6.1 6.5h.2" stroke-width="4.8"/>
            <path d="M41 42l10-10m-9 18 20-20M48 53l14-14m-6 14 6-6" stroke="#9e3b28" opacity=".48"/></g></g>
            <path d="M32 23Q-6 33 28 45m-7-9 8 9-12 1M79 44Q109 34 81 23m7 9-8-9 12-1" stroke="#002fa7"/>
            <path d="M26 7v10m-5-5h10m47 38v8m-4-4h8" stroke="#7d5612"/>"""
    }
    return ('<svg class="task-sketch" viewBox="0 0 110 66" fill="none" stroke="#181715" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + art[key] + '</svg>')


def home():
    panels = ''.join(panel(i, w) for i, w in enumerate(WORK))
    return page('Zhentong (Tony) Ye · Applied AI & Frontend Engineering', f'''
    <section class="profile" aria-label="About me and my work">
      <div class="profile-copy">
        <p class="status"><svg viewBox="0 0 30 30" aria-hidden="true"><path d="M2 14 28 16M15 2l-.5 26M5 5l19 20M5 24 24 5"/></svg>Northwestern MSCS · Seeking Summer 2027 internship</p>
        <h1>I build AI tools <br>you can <em class="brush-accent">check.{BRUSH_UNDERLINE_SVG}</em></h1>
        <p class="intro">I’m Tony Ye. A browser can say “connected” while a command is still stuck on Windows. I started Agent Continue to see which step needs attention.</p>
        <div class="actions">
          <a class="cta" href="#sky">Explore the project map ↓</a>
          <a class="cta-secondary" href="#projects">Try the demos ↓</a>
          <a href="{SOURCE}">GitHub ↗</a>
          <a href="{PROFILE}">LinkedIn ↗</a>
        </div>
      </div>
      <aside class="jump-work" aria-label="Explore three projects">
        <a href="#agent-continue">{project_sketch('command')}<span><small>Agent Continue</small>Find where a command stopped</span>↘</a>
        <a href="#nvidia-rag">{project_sketch('table')}<span><small>Financial RAG</small>Trace a figure to its source</span>↘</a>
        <a href="#spartina-studio">{project_sketch('studio')}<span><small>Spartina Studio</small>Turn a phone case in the light</span>↘</a>
      </aside>
    </section>
    {observatory()}
    <section id="projects" aria-label="Selected work">
      <header class="selection">
        <div class="selection-head"><h2>Selected work</h2><small>Choose a project to try it</small></div>
        {index_links()}
      </header>
      <div class="stage" id="demo">{panels}</div>
    </section>
    <section id="background" class="directory" aria-labelledby="experience-title">
      <h2 id="experience-title">Experience<br> &amp; education</h2>
      <div class="timeline">
        <a href="projects/spartina-studio.html" data-node="spartina-studio" data-kind="Planet" data-role="planet" data-title="Spartina Studio" data-sketch="spartina-studio.svg" data-summary="Three.js physically based (PBR) lighting, soft contact shadows, and parametric camera-rim molds across PRs #97–#99, backed by split viewer and mold checks."><small>2026 · Frontend &amp; 3D WebGL contributor · Spartina Technology</small>
        <b>Spartina Studio&nbsp;↗</b><span>A flat design can look very different once it wraps around a phone. On the Spartina team, I worked on the 3D preview so shoppers could rotate the case and see how light falls across the camera rim.</span></a>
        <a href="projects/artisk-agent-product.html" data-node="artisk-agent-product" data-kind="Satellite" data-role="satellite" data-title="Artisk Inc." data-sketch="artisk-agent-product.svg" data-summary="Summer 2026 SWE Intern: four React and TypeScript specialist views passing structured case history across handoffs, plus 41 team architecture and citation checks."><small>Summer 2026 · Software Engineering Intern</small>
        <b>Artisk Inc.&nbsp;↗</b><span>When a customer case changed hands, the next specialist needed the history. I built four React and TypeScript views that pass the case details along so the next person can pick up the conversation.</span></a>
        <a href="projects/osef-video-evidence.html" data-node="osef-video-evidence" data-kind="Planet" data-role="planet" data-title="OSEF · arXiv v3" data-sketch="osef-video-evidence.svg" data-summary="First-author preprint (arXiv:2607.29401v3): Compatible-Mass overlap pooling (+2.40 to +6.79 percentage points) and 16-bin vs raw timestamp audit."><small>First-author preprint · arXiv:2607.29401v3</small>
        <b>OSEF: Video evidence for action plans&nbsp;↗</b><span>Two methods can trade places on a leaderboard just because someone rounded the timestamps. I checked 11 video sources and compared the rankings before and after rounding.</span></a>
        <a href="projects/heterogeneous-systems.html" data-node="heterogeneous-systems" data-kind="Satellite" data-role="satellite" data-title="Heterogeneous 125B MoE Serving" data-sketch="heterogeneous-systems.svg" data-summary="24 GB GPU hot experts and 250 GiB DDR5 cold weights with 8-bit key-value caching, holding a 262K standby context behind a three-tier failover bus."><small>2026 · Local LLM serving &amp; systems · Spartina Technology</small>
        <b>Heterogeneous 125B MoE Serving&nbsp;↗</b><span>Our model was too large for a single 24 GB graphics card. Yingda Yu and I kept the busiest parts on the card and the rest in system memory. That left room for a longer conversation.</span></a>
        <div><small>Education</small><b>Northwestern University</b><span>MS in Computer Science · Expected June 2028<br>BA in Mathematical Sciences · Wenzhou-Kean University, 2026 · Magna Cum Laude</span></div>
        {satellite_strip()}
        <div class="satellite-block">
          <small class="satellite-heading">Interactive demos</small>
          <div class="satellite-strip">
            <a class="sat-chip" href="https://1235357.github.io/debate-engine/">DebateEngine · Compare critiques ↗</a>
            <a class="sat-chip" href="{WEFLOW_SEARCH_URL}">WeFlow · Search the cost sheet ↗</a>
            <a class="sat-chip" href="https://1235357.github.io/Interactive-Visual-Scheduler-Simulator/">Simulate CPU scheduling ↗</a>
          </div>
        </div>
      </div>
    </section>
    <section id="labs" class="directory" aria-labelledby="labs-title">
      <h2 id="labs-title">Browser labs</h2>
      <div class="lab-list">
        <a href="browser-rag/systems-lab.html" class="wiki-lab" data-node="lab-systems" data-kind="Lab" data-role="lab" data-title="Systems Lab · Role-Scoped Permissions" data-summary="Compare two sample searches. Change who can read a chat, then change which result appears first.">Compare search permissions <span><i class="lab-cue">Try It</i> Systems lab →</span></a>
        <a href="browser-rag/notebook.html" class="wiki-lab" data-node="lab-notebook" data-kind="Lab" data-role="lab" data-title="Interactive RAG Notebook" data-summary="Trace 48 evaluation queries across 64 documents from keyword and dense search through structured table denominator checks.">Trace a search from document to draft <span><i class="lab-cue">Try It</i> Notebook →</span></a>
        <a href="browser-rag/inspector.html" class="wiki-lab" data-node="lab-inspector" data-kind="Lab" data-role="lab" data-title="WebGPU PDF Evidence Inspector" data-summary="Open a local PDF in your browser, search passages with WebGPU embeddings, and jump straight to the highlighted row.">Find a passage in a PDF <span><i class="lab-cue">Try It</i> PDF inspector →</span></a>
      </div>
    </section>''')
