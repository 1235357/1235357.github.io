"""Compose the curated résumé and the separate, linked book in a guarded staging tree."""
from dataclasses import dataclass
from html import escape
from typing import Literal

from project_paths import AGENT_CONTINUE_RELEASE, WEFLOW_CHATS_URL, WEFLOW_SEARCH_URL

BOOK = 'https://1235357.github.io/agent-delivery-handbook/notes/'

# Keep the recorded order in the demo, the case and its small-screen fallback.
# The no-tools baseline and the full controller ran on the same seven tasks.
# The ten additional tasks are a different set. An expected refusal counts.
QWEN_RUNS = ((False,) * 7, (True,) * 7, tuple(i not in (4, 5, 7) for i in range(1, 11)))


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
    live_demo: tuple[str, str] | None = None
    note_n: int = 1
    note_title: str = ''
    note_fragment: str = ''
    note_preview: str = ''

    @property
    def note_url(self) -> str:
        return f'{BOOK}{self.chapter}.html{self.note_fragment}'


CLUSTER_LABELS = {
    'agents': 'Tool use',
    'frontend': 'Human handoff',
    'rag': 'Evidence',
    'research': 'Evaluation',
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
        subject='Agent runtime',
        brief='agent-continue',
        chapter='blog-ac-03-l1-l6-recovery',
        role='I started Agent Continue so I could keep several chats moving. With coding agents, I built the scheduler and a Windows bridge.',
        question='Why did the command stop?',
        toggle=('Key rejected (403)', 'Paused (423)', 'SSH check'),
        states=(
            ('Windows rejected the browser key.', 'The Windows bridge answered /readyz. When the browser asked for /ext/status, the same bridge replied with invalid_extension_token.'),
            ('The operator paused commands.', 'A paused bridge blocks the tool call with 423. The diagnostic report can still arrive with HTTP 200.'),
            ('OpenSSH timed out.', 'The browser paired with the Windows bridge. The next check timed out before Linux could answer.'),
        ),
        link=(f'{AGENT_CONTINUE_RELEASE} Releases', 'https://github.com/Spartina-Technology/agent-continue/releases'),
        cluster='agents',
        color='#002fa7',
        pigment='#dce6fa',
        live_demo=('Bridge guide', 'https://spartina-technology.github.io/agent-continue/'),
        note_n=23,
        note_title='A running bridge and a rejected key',
    ),
    Work(
        key='weflow-harness',
        title='WeFlow-Harness',
        subject='Memory and access',
        brief='weflow-harness',
        chapter='blog-weflow-02-rbac-ledger',
        role='I worked on chat permissions and reply recovery with coding agents. Try asking the same question as a customer and as a teammate.',
        question='Who can see the shipping date?',
        toggle=tuple(reader[0] for reader in WEFLOW_READERS),
        states=tuple(reader[2:] for reader in WEFLOW_READERS),
        link=('Switch chats in WeFlow', WEFLOW_CHATS_URL),
        cluster='rag',
        color='#9e3b28',
        pigment='#f3ded9',
        live_demo=('Compare permissions', 'browser-rag/systems-lab.html'),
        note_n=12,
        note_title='Permissions before ranking',
        note_preview='If 40 private hits fill the list, can the customer still find a public message?',
    ),
    Work(
        key='qwen-tool-call-controller',
        title='Qwen Tool Controller',
        subject='Tool evaluation',
        brief='qwen-tool-call-controller',
        chapter='qwen-serving-cutover',
        note_fragment='#worked-trace-frozen-qwen25-3b-0-7-7-7',
        role='I kept the model fixed and changed the Python tools and controller together. One of the seven passes was a correct refusal.',
        question='How can every tool run and the answer still be wrong?',
        toggle=('Model alone', 'With tools', 'New tasks'),
        states=(
            ('The model missed all seven.', 'Qwen had to read a table and do the math in its reply. In one run it listed only 19 of the 40 prices it needed.'),
            ('The same seven now pass.', 'Python did the arithmetic. The model could reuse a whole column by name. One correct response was to decline a calculation the tools couldn’t perform.'),
            ('Three answers were wrong.', 'All three ran without a tool error. On one task the agent charged a cost once per order. It should have charged it once per item.'),
        ),
        link=('See the comparison', 'projects/qwen-tool-call-controller.html#case-state-0'),
        cluster='agents',
        color='#155e4a',
        pigment='#dceee8',
        note_n=30,
        note_title='One cost per item or per order?',
        note_preview='Try one book, then three. The second order reveals a mistake the first one hides.',
    ),
    Work(
        key='nvidia-rag',
        title='Financial RAG',
        subject='Grounded answers',
        brief='financial-rag',
        chapter='09-structured-data-rag',
        role='I built a search service and a PDF viewer. This sample table shows why I check the year and the rows behind a percentage.',
        question='How much of each dollar came from Compute?',
        toggle=('FY2025', 'FY2024', 'Omit Cloud in 2025'),
        states=(
            ('Compute brought in about 76 cents of every dollar.', 'In 2025, Compute earned $11,240 million. Add all three divisions in the same column to get $14,820 million.'),
            ('A year earlier, Compute brought in 69 cents per dollar.', 'Move one column to the right. Both figures change. Compute earned $6,530 million out of $9,410 million.'),
            ('Leave out Cloud and Compute suddenly looks bigger.', 'Compute earned the same amount. This example leaves $1,390 million out of the total. The older notebook showed two rows but actually added all three.'),
        ),
        link=('Open PDF lab', 'browser-rag/inspector.html'),
        cluster='rag',
        color='#1d4996',
        pigment='#dde7f7',
        live_demo=('RAG notebook', 'browser-rag/notebook.html'),
        note_n=9,
        note_title='Arithmetic on the wrong rows',
    ),
    Work(
        key='agent-review',
        title='DebateEngine',
        subject='Multi-agent review',
        brief='debate-engine',
        chapter='blog-debate-engine-02-quorum-and-partial-review',
        role='I co-developed DebateEngine to keep objections alongside the verdict. Try taking away the text of a review while keeping the reply.',
        question='Can two replies leave the judge with nothing?',
        toggle=('A + B', 'B unreadable', 'Both unreadable', 'Two timeouts'),
        states=(
            ('The judge sees the disagreement.', 'A and B returned readable critiques. C timed out. The judge can compare both proposals.'),
            ('Two replies, one proposal.', 'B still counts toward the minimum of two replies. The judge can read only A’s proposal.'),
            ('Two replies, no usable critique.', 'Both replies count. Neither supplied the fields the judge needs, so the program stops before asking for a verdict.'),
            ('One reply falls short.', 'A’s proposal is readable. The system returns it for review without calling the judge.'),
        ),
        link=('See the review trace', 'https://1235357.github.io/debate-engine/?reply=neither#replay'),
        cluster='research',
        color='#7d5612',
        pigment='#f5e7c6',
        note_n=40,
        note_title='When a reviewer drops out',
        note_preview='A missing critique and a vote of confidence leave very different records.',
    ),
    Work(
        key='forge-docs',
        title='Forge × Zebra',
        subject='Support handoff',
        brief='zebra-techdocs',
        chapter='blog-zebra-02-versioned-triage',
        role='I helped our Northwestern Forge team compare developer questions with Zebra manuals. My separate CS 496 prototype checks device requirements before drafting advice.',
        question='Can this scanner read the words on a label?',
        toggle=tuple(mode['label'] for mode in ZEBRA_DEMO),
        states=tuple((mode['strong'], mode['text']) for mode in ZEBRA_DEMO),
        link=('See the support agent', 'projects/cs496-support-evidence-gate.html'),
        cluster='frontend',
        color='#334268',
        pigment='#e1e5f0',
        live_demo=('CS 496 evidence gate', 'projects/cs496-support-evidence-gate.html'),
        note_n=35,
        note_title='One scanner, two manuals',
        note_preview='The developer needs text. One manual lists a photo setting, and the other lists a separate way to read the letters.',
    ),
)

# Store each flagship relationship once so every case study has symmetric neighbours.
EDGES = (
    ('agent-continue', 'weflow-harness', 'Access'),
    ('weflow-harness', 'nvidia-rag', 'Retrieval'),
    ('nvidia-rag', 'forge-docs', 'Source checks'),
    ('forge-docs', 'agent-review', 'Review'),
    ('agent-review', 'qwen-tool-call-controller', 'Evaluation'),
    ('qwen-tool-call-controller', 'agent-continue', 'Execution'),
)

SATELLITES = (
    ('cs496-support-evidence-gate', 'Support agent', 'projects/cs496-support-evidence-gate.html', 'cs496-support-evidence-gate.svg',
     'I built a prototype that asks for missing device information before it recommends a fix.'),
    ('browser-rag-evidence-inspector', 'PDF inspector', 'projects/browser-rag-evidence-inspector.html', 'browser-rag-evidence-inspector.svg',
     'When you switch documents, a late reply should stay with the PDF you searched.'),
    ('wku-overseas-lead-qualification', 'Outreach review', 'projects/wku-overseas-lead-qualification.html', 'wku-overseas-lead-qualification.svg',
     'A promising buyer has an outdated contact address. The agent needs a separate decision before sending anything.'),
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
    'nvidia-rag',
    'forge-docs',
    'artisk-agent-product',
    'browser-rag-evidence-inspector',
    'cs496-support-evidence-gate',
    'agent-review',
    'debate-engine',
    'heterogeneous-systems',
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
      <a href="{prefix}index.html#universe">Agent map</a>
      <a href="{prefix}index.html#projects">Work</a>
      <a href="{prefix}index.html#background">Background</a>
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
<meta name="description" content="Zhentong (Tony) Ye, Northwestern MSCS. I build AI agents. Explore my work on tool use, team memory, agent evaluation and human review.">
{PAPER_BOOT_SCRIPT}
<link rel="preload" href="newsreader-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="paper.css"><link rel="stylesheet" href="resume.css"><link rel="stylesheet" href="peek.css"><link rel="stylesheet" href="sky.css">
<noscript><style>.toggle,.switches,.studio-controls{{display:none}}</style></noscript>
<script defer src="sky-index.js"></script><script defer src="universe-graph.js"></script><script defer src="rough.js"></script><script defer src="resume.js"></script><script defer src="sky-dynamics.js"></script><script defer src="sky.js"></script></head>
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
          <h2>AI agent universe</h2>
          <span class="sky-count">6 demos · 42 notes</span>
        </div>
        <div class="sky-lenses" role="group" aria-label="Focus the map on a skill or see all projects">
          <button type="button" data-lens="all" aria-pressed="true">All</button>
          <div class="sky-story-pills" role="group" aria-label="Choose a project path"></div>
          <button type="button" data-lens="research" aria-pressed="false">Evaluation</button>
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
                <div class="sky-scale" aria-hidden="true" hidden><svg viewBox="0 0 96 60" width="96" height="60"></svg></div>
                <div class="sky-3d-badge" aria-hidden="true">Scroll inside map to zoom · Drag to tilt 3D</div>
              </div>
              <button class="sky-open-selection" type="button" aria-controls="sky-selection"><span></span> <b>Details ↓</b></button>
              <div class="sky-tools" role="group" aria-label="Universe controls" hidden>
                <button type="button" class="motion">Pause</button>
                <button type="button" class="core-mode" aria-pressed="false" title="Show three stars tracing a figure eight">Triple orbit</button>
                <button type="button" class="sky-rate" aria-label="Orbit speed 1×. Switch to 2×">Speed 1×</button>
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
            <span class="map-comet-key">Comet · Linked note</span>
            <span class="map-inset-key">Zoom in to see your position in the blue frame. Select the percentage to fit all orbits.</span>
          </div></details>
          <nav class="static-choices" aria-label="Direct project links"><a href="#agent-continue">Trace a stalled command →</a><a href="#weflow-harness">Check message access →</a><a href="#qwen-tool-call-controller">Follow a calculation →</a><a href="#nvidia-rag">Check a financial figure →</a><a href="#agent-review">Trace a review →</a><a href="#forge-docs">Compare manuals →</a><a href="projects/spartina-studio.html">Inspect a 3D phone case →</a><a href="https://1235357.github.io/agent-delivery-handbook/notes/">Read the engineering notes ↗</a></nav>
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
          <li class="pass"><small>/readyz</small><b><span>200<i> · </i></span>Ready</b></li>
          <li class="pass" data-replay-bridge><small>Windows Bridge</small><b><span>200<i> · </i></span>Paired</b></li>
          <li class="idle" data-replay-ssh><small>OpenSSH</small><b>Untested</b></li>
          <li class="idle" data-replay-linux><small>Linux</small><b>Untested</b></li>
        </ol>
      </div>
      <p class="explain"><strong>Windows accepted the re-paired browser key.</strong> <span>Run the SSH probe next to verify Linux reachability.</span></p>
    </div>
    <button class="try-again" type="button" hidden>After pairing the key →</button>'''


def diagram(i, state):
    if i == 0:
        if state == 0:
            steps = (
                ('Browser', 'Ext · Sent', 'pass'),
                ('/readyz', '200 · Ready', 'pass'),
                ('/ext/status', '403 · Denied', 'stop'),
                ('OpenSSH', 'Skipped', 'idle'),
                ('Linux', 'Untested', 'idle'),
            )
        elif state == 1:
            steps = (
                ('Browser', 'Ext · Sent', 'pass'),
                ('/readyz', '200 · Ready', 'pass'),
                ('Windows Bridge', '423 · Paused', 'stop'),
                ('OpenSSH', 'Skipped', 'idle'),
                ('Linux', 'Untested', 'idle'),
            )
        else:
            steps = (
                ('Browser', 'Ext · Sent', 'pass'),
                ('/readyz', '200 · Ready', 'pass'),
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
        run = QWEN_RUNS[state]
        passed, total = sum(run), len(run)
        label = '10 new tasks' if state == 2 else '7 original tasks'
        dots = ''.join(
            f'<i class="{"hit" if ok else "miss"}">{"✓" if ok else "×"}</i>'
            for ok in run
        )
        return (
            f'<div class="call-report"><small>Qwen2.5-3B · {label}</small>'
            f'<p><b>{passed}</b> of {total} passed</p>'
            f'<div class="call-grid" aria-hidden="true">{dots}</div>'
            f'<span>{("Plain prompt · no tools", "Python tools and controller", "Missed tasks 4, 5 and 7")[state]}</span></div>'
        )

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
        # Keep qualifying calls distinct from structured critiques, just like the demo.
        label = ('Disagrees', 'Unreadable', 'Unreadable', 'Timed out')[state]
        result = ('Reads A and B', 'Reads A only', 'Skipped', 'Skipped')[state]
        count = ('2 count · 2 readable', '2 count · 1 readable', '2 count · 0 readable', '1 counts · 1 readable')[state]
        def row(agent, text, color):
            return f'<div class="{color}"><b>{agent}</b><span>{text}</span></div>'
        return ('<div class="rooms verdict-path"><div class="room-prompt">'
                f'<small>Sample review · {count}</small>'
                f'<strong>Judge · {result}</strong></div>'
                + row('Agent A', 'Unreadable' if state == 2 else 'Proposal ready', 'warn' if state == 2 else 'open')
                + row('Agent B', label, ('open', 'warn', 'warn', 'stop')[state])
                + row('Agent C', 'Timed out', 'stop') + '</div>')

    # i == 5: Changing the manual never changes the reported device facts.
    mode = ZEBRA_DEMO[state]
    rows = ''.join(
        f'<div class="{status}"><b>{escape(name)}</b><code>{escape(value)}</code></div>'
        for name, value, status in mode['rows']
    )
    return f'''<div class="rooms">
    <div class="gate-bar is-ask"><small>{escape(mode['label'])}</small><strong>{escape(mode['query'])}</strong></div>
    {rows}</div>'''


def work_sketch(w):
    # A small drawing for the decision behind the demo. Keep labels in HTML
    # so the comparison survives font zoom, narrow screens and screen readers.
    if w.key == 'agent-continue':
        caption = 'One profile tracks up to eight chats. Three can run at once across sites.'
        art = ''.join(
            f'<g transform="translate({4 + 30 * (n % 4)} {4 + 25 * (n // 4)})">'
            f'<path d="M1 1H23V16H12L6 21V16H1Z" fill="{"currentColor" if n < 3 else "none"}"/>'
            + ('<path d="M7 9h10m-4-4 4 4-4 4" stroke="white"/>' if n < 3 else '<path d="M8 9h8"/>')
            + '</g>' for n in range(8))
    elif w.key == 'weflow-harness':
        caption = 'Take the first four hits, then hide private ones. The public message in fifth place is lost.'
        art = ''.join(
            f'<g transform="translate({3 + 24 * n} 16)"><path d="M5 8V5a4 4 0 0 1 8 0v3"/>'
            '<rect x="1" y="8" width="16" height="14" rx="3"/><path d="M9 14v3"/></g>'
            for n in range(4))
        art += ('<path d="M2 42v5h90v-5M96 6v44" stroke-dasharray="3 3"/>'
                '<path d="M101 16h16v21h-16zM105 23h8m-8 5h6" fill="#edf6f3" stroke="#155e4a"/>')
    elif w.key == 'qwen-tool-call-controller':
        caption = 'A fee per item and a fee per order look identical until someone buys a second item.'
        art = ('<path d="M4 8h20v14H4zm0 24h20v14H4zm24 0h20v14H28z" fill="var(--pigment)"/>'
               '<path d="M30 15h30m-4-4 4 4-4 4M53 39h7m-4-4 4 4-4 4"/>'
               '<circle cx="76" cy="15" r="8"/><circle cx="76" cy="39" r="8"/>'
               '<circle cx="99" cy="39" r="8" stroke-dasharray="3 3" stroke="#9e3b28"/>'
               '<path d="M95 35l8 8m-8 0 8-8" stroke="#9e3b28"/>')
    elif w.key == 'nvidia-rag':
        caption = 'Same sales, smaller total. Drop Cloud and the 2025 share jumps from 75.84% to 83.69%.'
        art = ''.join(
            f'<rect x="3" y="{y}" width="114" height="13" rx="2"/>'
            f'<rect x="3" y="{y}" width="{114 * fraction:.2f}" height="13" rx="2" fill="currentColor"/>'
            for y, fraction in ((7, 11240 / 14820), (31, 11240 / 13430)))
        art += '<path d="M89.46 21v29m8.94-23v23" stroke="#9e3b28" stroke-dasharray="2 3"/>'
    elif w.key == 'agent-review':
        caption = 'Two replies can meet the minimum even when the judge can read neither one.'
        art = ('<path d="M5 4h33v18H5zM5 32h33v18H5zM13 13h17M13 41h17" fill="var(--pigment)"/>'
               '<path d="M39 13h10l15 14-15 14H39M65 27h17" stroke-dasharray="3 3"/>'
               '<circle cx="99" cy="27" r="15" stroke="#9e3b28"/>'
               '<path d="M89 37l20-20" stroke="#9e3b28"/>')
    elif w.key == 'forge-docs':
        caption = 'Two editions of the manual. One scanner with an unknown software version.'
        art = ('<path d="M5 9Q19 3 35 11Q50 3 65 9V44Q51 38 35 46Q19 38 5 44Z" fill="var(--pigment)"/>'
               '<path d="M35 11v35M12 17q7-3 16 0m-16 8q7-3 16 0M42 17q7-3 16 0m-16 8q7-3 16 0m-16 8q7-3 16 0"/>'
               '<rect x="83" y="5" width="30" height="44" rx="5"/>'
               '<path d="M93 20a5 5 0 1 1 6 5l-1 4m0 5v1m-4 8h8"/>')
    else:
        raise ValueError(f'Missing demo sketch for {w.key}')
    return (f'<figure class="work-sketch"><svg viewBox="0 0 120 54" aria-hidden="true" '
            'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round">{art}</svg><figcaption>{escape(caption)}</figcaption></figure>')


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
    switch_label = {'agent-continue': 'Sample trace · no commands run', 'weflow-harness': 'Who’s asking?',
                    'forge-docs': 'Compare manuals', 'qwen-tool-call-controller': 'Compare results',
                    'agent-review': 'Compare replies'}.get(w.key, 'Switch condition')
    if w.key == 'agent-review':
        variants = ' '.join(f'data-reply-{n}="{w.link[1].replace("neither", reply)}"'
                            for n, reply in enumerate(('fix', 'unreadable', 'neither', 'timeout')))
        work_links = (f'<a class="primary" data-review-link {variants} href="{w.link[1].replace("neither", "fix")}">See this review ↗</a>'
                      f'<a href="projects/{w.brief}.html">Compare blind votes →</a>')
    elif w.key in ('agent-continue', 'weflow-harness', 'qwen-tool-call-controller'):
        # Preserve old links. Case 2 on the bridge is the original local-echo check.
        indices = (0, 1, 3) if w.key == 'agent-continue' else (0, 1, 2)
        path = f'projects/{w.brief}.html'
        attrs = ' '.join(f'data-target-{n}="{path}#case-state-{j}"' for n, j in enumerate(indices))
        anchor = f'data-comparison {attrs} href="{path}#case-state-0"'
        if w.key == 'qwen-tool-call-controller':
            work_links = (f'<a class="primary" href="{path}">Case study →</a>'
                          f'<a {anchor}>{escape(w.link[0])} →</a>')
        else:
            work_links = (f'<a class="primary" {anchor}>Follow this case →</a>'
                          f'<a href="{w.link[1]}">{escape(w.link[0])} ↗</a>')
    else:
        work_links = (f'<a class="primary" href="projects/{w.brief}.html">Case study →</a>'
                      f'<a href="{w.link[1]}">{escape(w.link[0])} ↗</a>')
    return f'''<section id="{w.key}" class="example p{i}" aria-labelledby="title-{i}">
    <div class="story">
      <p class="index-no">0{i+1} / {escape(w.title)} <span class="cluster-pill">{escape(cluster_name)}</span></p>
      <h2 id="title-{i}" tabindex="-1">{escape(w.question)}</h2>
      <p class="built">{escape(w.role)}</p>
      {work_sketch(w)}
      <p class="note-thread"><a class="wiki" href="{w.note_url}" data-node="note-{w.note_n}" data-kind="Chapter" data-role="chapter" data-loc="Ch. {w.note_n:02d}" data-title="{escape(w.note_title)}" data-summary="{escape(w.note_preview)}">Ch. {w.note_n:02d} · {escape(w.note_title)}</a></p>
      <div class="links">
        {work_links}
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
      <small class="satellite-heading">More open-source projects</small>
      <div class="satellite-strip" aria-label="Additional open-source projects in orbit">{chips}</div>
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
        'access': """<path d="M9 12Q36 8 67 11L66 35L34 36L22 44L23 36L8 35Z" fill="#edf6f3"/>
            <path d="M18 20l34-1M18 26h21" stroke="#155e4a"/>
            <path d="M44 31Q74 28 100 31L101 52L91 52L93 60L78 53L44 54Z" fill="#fffefa"/>
            <path d="M54 40l23-1M54 46h15"/>
            <g class="motif"><path d="M78 24L77 18Q77 7 84 8Q92 8 91 20L91 24" stroke="#002fa7"/>
            <path d="M72 21L97 22L96 40L73 41Z" fill="#ebf0fc"/><path d="M85 29l-.4 5" stroke-width="3"/></g>""",
        'cost': """<path d="M10 7L54 10L51 57L44 53L36 57L28 52L20 55L14 51L8 54Z" fill="#f8f3e7"/>
            <path d="M18 16l28 2M17 24l10 1m10 1 9 .5m-30 6 10 1m10 1 9 .5m-30 6 10 1m10 1 9 .5"/>
            <path d="M65 12L100 9L104 52L69 55Z" fill="#ebf0fc"/>
            <path d="M73 18l20-2 1 8-20 2Z" fill="#fffefa"/>
            <path d="M77 34h1m7-1h1m-8 9h1m7-1h1m8 3-1-11" stroke="#002fa7" stroke-width="3"/>
            <g class="motif"><path d="M29 35C27 25 49 24 51 32C54 42 31 44 30 36" stroke="#a23e26"/>
            <path d="M32 37Q44 43 49 36" stroke="#a23e26" stroke-width="1"/></g>"""
    }
    return ('<svg class="task-sketch" viewBox="0 0 110 66" fill="none" stroke="#181715" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + art[key] + '</svg>')


def directory_sketch(key):
    art = {
        'exp-ac': """<rect x="6" y="10" width="38" height="28" rx="4" fill="#ebf0fc"/><path d="M13 20h18M13 27h11" stroke="#002fa7"/><path d="M46 24h14" stroke-dasharray="3 3"/><rect x="62" y="10" width="42" height="28" rx="4" fill="#edf6f3"/><path d="M70 21l6 5-6 5m10 0h10" stroke="#155e4a"/>""",
        'exp-artisk': """<path d="M16 38H94" stroke="#002fa7"/>""" + ''.join(
            f'<rect x="{x-10}" y="7" width="20" height="24" rx="3" fill="#ebf0fc"/><path d="M{x-5} 15h10m-10 6h6M{x} 31v7"/><circle cx="{x}" cy="38" r="2.5" fill="#002fa7"/>'
            for x in (16, 42, 68, 94)),
        'exp-moe': """<rect x="8" y="8" width="31" height="31" rx="4" fill="#ebf0fc"/><rect x="15" y="15" width="17" height="17" rx="2" stroke="#002fa7"/><path d="M15 4v4m8-4v4m8-4v4M15 39v4m8-4v4m8-4v4M40 24h18"/><rect x="59" y="8" width="44" height="13" rx="2" fill="#f8f3e7"/><rect x="59" y="27" width="44" height="13" rx="2" fill="#f8f3e7"/><path d="M66 12v5m8-5v5m8-5v5m8-5v5M66 31v5m8-5v5m8-5v5m8-5v5" stroke="#7d5612"/>""",
        'exp-studio': """<ellipse cx="44" cy="42" rx="18" ry="3.2" fill="#ebf0fc" stroke="none"/><rect x="24" y="6" width="28" height="35" rx="5" fill="#edf6f3" stroke="#155e4a"/><rect x="28" y="10" width="11" height="11" rx="2.5" fill="#fffefa" stroke="#155e4a"/><circle cx="31.5" cy="13.5" r="1.4" fill="#002fa7" stroke="none"/><circle cx="35.5" cy="17.5" r="1.4" fill="#002fa7" stroke="none"/><path d="M40 25l8-11" stroke="#7d5612"/><circle cx="38" cy="27" r="4.5" stroke="#7d5612" stroke-dasharray="2 2"/><path d="M62 12h36M62 21h28M62 30h32" stroke="#002fa7"/><path d="M62 37h20" stroke="#155e4a"/>""",
        'lab-rbac': """<circle cx="24" cy="24" r="14" fill="#edf6f3" stroke="#155e4a"/><circle cx="42" cy="24" r="14" fill="#faf1ef" stroke="#9e3b28" fill-opacity=".75"/><path d="M64 16h34M64 24h26M64 32h18" stroke="#002fa7"/>""",
        'lab-nb': """<rect x="8" y="9" width="92" height="30" rx="4" fill="#fffefa"/><path d="M8 19h92M40 9v30M72 9v30" stroke="#c7c4c0"/><rect x="41" y="20" width="30" height="18" fill="#ebf0fc" stroke="none"/>""",
        'lab-pdf': """<rect x="12" y="7" width="46" height="34" rx="3" fill="#fffefa"/><rect x="18" y="18" width="34" height="7" fill="#f7e7b4" stroke="none"/><circle cx="76" cy="23" r="11" fill="#ebf0fc" stroke="#002fa7"/><path d="M84 31l10 9" stroke="#002fa7" stroke-width="2.5"/>""",
    }
    return ('<svg class="dir-sketch" viewBox="0 0 110 48" fill="none" stroke="#181715" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + art[key] + '</svg>')


BackgroundKind = Literal['internship', 'education', 'org_project']

ORG_PROJECTS_SUBTITLE = (
    'Open-source and collaborative projects under the Spartina-Technology '
    'GitHub organization, separate from employment.'
)


@dataclass(frozen=True)
class BackgroundEntry:
    id: str
    kind: BackgroundKind
    kicker: str
    title: str
    summary: str
    href: str | None = None
    sketch_key: str | None = None
    peek_node: str | None = None
    peek_kind: str | None = None
    peek_role: str | None = None
    peek_title: str | None = None
    peek_sketch: str | None = None
    peek_summary: str | None = None
    extra_line: str | None = None
    live_link: tuple[str, str] | None = None


BACKGROUND_ENTRIES: tuple[BackgroundEntry, ...] = (
    BackgroundEntry(
        id='artisk-agent-product',
        kind='internship',
        kicker='Summer 2026 · Software Engineering Intern',
        title='Artisk Inc.',
        summary='I built four React and TypeScript views around one case history. The next specialist can see what the customer already answered.',
        href='projects/artisk-agent-product.html',
        sketch_key='exp-artisk',
        peek_node='artisk-agent-product',
        peek_kind='Satellite',
        peek_role='satellite',
        peek_title='Artisk Inc.',
        peek_sketch='artisk-agent-product.svg',
        peek_summary='Summer 2026 SWE Intern: four React and TypeScript specialist views passing structured case history across handoffs, plus 41 team architecture and citation checks.',
    ),
    BackgroundEntry(
        id='education',
        kind='education',
        kicker='Education',
        title='Northwestern University',
        summary='MS in Computer Science · Expected June 2028',
        extra_line='BA in Mathematical Sciences · Wenzhou-Kean University, 2026 · Magna Cum Laude',
    ),
    BackgroundEntry(
        id='agent-continue',
        kind='org_project',
        kicker=f'Spartina-Technology GitHub org project · Creator & maintainer · {AGENT_CONTINUE_RELEASE}',
        title='Agent Continue',
        summary='The browser can reach Windows while Linux stays silent. I worked on checks that tell those two steps apart.',
        href='projects/agent-continue.html',
        sketch_key='exp-ac',
        peek_node='agent-continue',
        peek_kind='Planet',
        peek_role='planet',
        peek_title='Agent Continue',
        peek_sketch='agent-continue.svg',
        peek_summary='Follow a single tool call from a browser through the Windows bridge.',
    ),
    BackgroundEntry(
        id='spartina-studio',
        kind='org_project',
        kicker='Spartina-Technology GitHub org project · Open-source contributor · PRs #97, #109–#110, commits in #98–#99, open PR #170',
        title='Spartina Studio',
        summary=(
            'With Yingda Yu and the Spartina-Technology team on live Studio V28: 21-model 3D PBR customizer '
            'with live Avoid Camera Cutout (100% → 115%, Y 0 → 14%), Art-to-Product poetry depth lockscreens, '
            '20-room Virtual Museum, and 48 fps Silent Cinema. My contributions: PRs #97, #109–#110, commits in '
            '#98–#99, and open PR #170 (not yet merged).'
        ),
        href='projects/spartina-studio.html',
        sketch_key='exp-studio',
        peek_node='spartina-studio',
        peek_kind='Case study',
        peek_role='d',
        peek_title='Spartina Studio',
        peek_sketch='spartina-studio.svg',
        peek_summary=(
            'Spartina-Technology GitHub org project with Yingda Yu and the Spartina team on live Studio V28: '
            '21-model 3D PBR customizer, 20-room Virtual Museum, and 48 fps Silent Cinema. '
            'My contributions: PRs #97, #109–#110, commits in #98–#99, and open PR #170 (not yet merged).'
        ),
        live_link=('Live Studio V28', 'https://studio.spartina.tech/'),
    ),
    BackgroundEntry(
        id='heterogeneous-systems',
        kind='org_project',
        kicker='Spartina-Technology GitHub org project · Heterogeneous Systems · Open-source infrastructure contributor',
        title='Running a local model for agents',
        summary='I worked on fitting a 125B model across GPU and host memory. A separate check tells us which model answered.',
        href='projects/heterogeneous-systems.html',
        sketch_key='exp-moe',
        peek_node='heterogeneous-systems',
        peek_kind='Satellite',
        peek_role='satellite',
        peek_title='Local model serving',
        peek_sketch='heterogeneous-systems.svg',
        peek_summary='See what fits in 24 GiB of graphics memory and what stays in host memory.',
    ),
)

_FORBIDDEN_EMPLOYMENT_TOKENS = (
    'spartina',
    'agent continue',
    'heterogeneous systems',
    'weflow-harness',
    'universal email mcp',
)


def partition_background_entries(
    entries: tuple[BackgroundEntry, ...] = BACKGROUND_ENTRIES,
) -> tuple[tuple[BackgroundEntry, ...], tuple[BackgroundEntry, ...]]:
    """Enforce strict separation between Internship & Education and GitHub Org Projects."""
    internship_education: list[BackgroundEntry] = []
    org_projects: list[BackgroundEntry] = []
    for entry in entries:
        if entry.kind in ('internship', 'education'):
            blob = ' '.join(
                part for part in (entry.id, entry.kicker, entry.title, entry.summary, entry.href, entry.extra_line)
                if part
            ).casefold()
            for token in _FORBIDDEN_EMPLOYMENT_TOKENS:
                if token in blob:
                    raise ValueError(
                        f'GitHub org project token {token!r} cannot appear in {entry.kind!r} entry {entry.id!r}'
                    )
            internship_education.append(entry)
        elif entry.kind == 'org_project':
            kicker_low = entry.kicker.casefold()
            if 'spartina' in kicker_low and 'github org' not in kicker_low and 'github organization' not in kicker_low:
                raise ValueError(
                    f'Spartina-Technology org_project entry {entry.id!r} must state GitHub org project in kicker'
                )
            org_projects.append(entry)
        else:
            raise ValueError(f'Unknown BackgroundEntry kind: {entry.kind!r}')
    return tuple(internship_education), tuple(org_projects)


def _render_background_entry(entry: BackgroundEntry) -> str:
    if entry.kind == 'education':
        body = escape(entry.summary)
        if entry.extra_line:
            body += '<br>' + escape(entry.extra_line)
        return (
            f'<div data-entry-kind="{entry.kind}">'
            f'<small>{escape(entry.kicker)}</small>'
            f'<b>{escape(entry.title)}</b>'
            f'<span>{body}</span></div>'
        )
    sketch = directory_sketch(entry.sketch_key) if entry.sketch_key else ''
    peek_attrs = ''
    if entry.peek_node:
        peek_attrs = (
            f' data-node="{escape(entry.peek_node, quote=True)}"'
            f' data-kind="{escape(entry.peek_kind or "", quote=True)}"'
            f' data-role="{escape(entry.peek_role or "", quote=True)}"'
            f' data-title="{escape(entry.peek_title or entry.title, quote=True)}"'
            f' data-sketch="{escape(entry.peek_sketch or "", quote=True)}"'
            f' data-summary="{escape(entry.peek_summary or entry.summary, quote=True)}"'
        )
    if entry.live_link:
        live_label, live_href = entry.live_link
        return (
            f'<div class="exp-row" data-entry-kind="{entry.kind}">{sketch}<div>'
            f'<small>{escape(entry.kicker)}</small>'
            f'<b><a href="{escape(entry.href or "#", quote=True)}"{peek_attrs}>{escape(entry.title)}&nbsp;↗</a></b>'
            f'<span>{escape(entry.summary)} '
            f'<a class="exp-live-link" href="{escape(live_href, quote=True)}">{escape(live_label)}&nbsp;↗</a></span>'
            f'</div></div>'
        )
    return (
        f'<a class="exp-row" data-entry-kind="{entry.kind}" href="{escape(entry.href or "#", quote=True)}"{peek_attrs}>'
        f'{sketch}<div><small>{escape(entry.kicker)}</small>'
        f'<b>{escape(entry.title)}&nbsp;↗</b>'
        f'<span>{escape(entry.summary)}</span></div></a>'
    )


def home():
    panels = ''.join(panel(i, w) for i, w in enumerate(WORK))
    internship_education, org_projects = partition_background_entries()
    internship_education_html = '\n        '.join(_render_background_entry(e) for e in internship_education)
    org_projects_html = '\n        '.join(_render_background_entry(e) for e in org_projects)
    return page('Tony Ye · AI Agent Engineering', f'''
    <section class="profile" aria-label="About me and my work">
      <div class="profile-copy">
        <p class="status"><svg viewBox="0 0 30 30" aria-hidden="true"><path d="M2 14 28 16M15 2l-.5 26M5 5l19 20M5 24 24 5"/></svg>Northwestern MSCS · Seeking Summer 2027 internship</p>
        <h1>I build <em class="brush-accent">AI agents.{BRUSH_UNDERLINE_SVG}</em></h1>
        <p class="intro">I’m Tony Ye. When an agent says “done,” I want to know what it read, which command ran, and what still needs a person’s judgment.</p>
        <div class="actions">
          <a class="cta" href="#sky">Explore the agent map ↓</a>
          <a class="cta-secondary" href="#projects">Try a demo ↓</a>
          <a href="{SOURCE}">GitHub ↗</a>
          <a href="{PROFILE}">LinkedIn ↗</a>
        </div>
      </div>
      <aside class="jump-work" aria-label="Explore three projects">
        <a href="#weflow-harness">{project_sketch('access')}<span><small>WeFlow Harness · Self-hosted</small>Follow a request through a team chat</span>↘</a>
        <a href="#agent-continue">{project_sketch('command')}<span><small>Agent Continue</small>Trace a command that stalled</span>↘</a>
        <a href="#qwen-tool-call-controller">{project_sketch('cost')}<span><small>Qwen Tool Controller</small>Spot the cost an agent missed</span>↘</a>
      </aside>
    </section>
    {observatory()}
    <section id="projects" aria-label="Selected work">
      <header class="selection">
        <div class="selection-head"><h2>Agent demos</h2><small>Change one input and see what happens</small></div>
        {index_links()}
      </header>
      <div class="stage" id="demo">{panels}</div>
    </section>
    <section id="background" class="directory-stack" aria-labelledby="experience-title">
      <div class="directory background-band" data-background-group="internship-education">
        <div class="directory-head">
          <h2 id="experience-title">Internship &amp; education</h2>
        </div>
        <div class="timeline">
        {internship_education_html}
        </div>
      </div>
      <div class="directory background-band background-band-org" data-background-group="org-projects">
        <div class="directory-head">
          <h2 id="org-projects-title">Open-source &amp; GitHub organization projects</h2>
          <p class="directory-subtitle">{escape(ORG_PROJECTS_SUBTITLE)}</p>
        </div>
        <div class="timeline">
        {org_projects_html}
        {satellite_strip()}
        <div class="satellite-block" id="course-projects">
          <small class="satellite-heading">Live demos</small>
          <div class="satellite-strip">
            <a class="sat-chip" href="https://studio.spartina.tech/">Spartina Studio · Live V28 ↗</a>
            <a class="sat-chip" href="https://1235357.github.io/debate-engine/">DebateEngine · Compare critiques ↗</a>
            <a class="sat-chip" href="{WEFLOW_SEARCH_URL}">WeFlow · Search the cost sheet ↗</a>
            <a class="sat-chip" href="projects/qwen-tool-call-controller.html#case-state-2">Qwen · Compare new tasks ↗</a>
          </div>
        </div>
        </div>
      </div>
    </section>
    <section id="labs" class="directory" aria-labelledby="labs-title">
      <h2 id="labs-title">Browser labs</h2>
      <div class="lab-list">
        <a href="browser-rag/systems-lab.html" class="wiki-lab" data-node="lab-systems" data-kind="Lab" data-role="lab" data-title="Systems Lab · Role-Scoped Permissions" data-summary="Compare two sample searches. Change who can read a chat, then change which result appears first.">Compare search permissions <span>{directory_sketch('lab-rbac')}<i class="lab-cue">Try It</i> Systems lab →</span></a>
        <a href="browser-rag/notebook.html" class="wiki-lab" data-node="lab-notebook" data-kind="Lab" data-role="lab" data-title="Interactive RAG Notebook" data-summary="Trace 48 evaluation queries across 64 documents from keyword and dense search through structured table denominator checks.">Trace a search from document to draft <span>{directory_sketch('lab-nb')}<i class="lab-cue">Try It</i> Notebook →</span></a>
        <a href="browser-rag/inspector.html" class="wiki-lab" data-node="lab-inspector" data-kind="Lab" data-role="lab" data-title="WebGPU PDF Evidence Inspector" data-summary="Open a local PDF in your browser, search passages with WebGPU embeddings, and jump straight to the highlighted row.">Find a passage in a PDF <span>{directory_sketch('lab-pdf')}<i class="lab-cue">Try It</i> PDF inspector →</span></a>
      </div>
    </section>''')
