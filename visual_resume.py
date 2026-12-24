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


CLUSTER_LABELS = {
    'agents': 'Agents',
    'frontend': 'Frontend & 3D',
    'rag': 'RAG & Triage',
    'research': 'Research',
}


WORK = (
    Work(
        key='agent-continue',
        title='Agent Continue',
        subject='Cross-OS agent runtime',
        brief='agent-continue',
        chapter='blog-ac-03-l1-l6-recovery',
        role='Creator and maintainer at Spartina Technology. I built a Manifest V3 browser extension, a Windows OpenSSH bridge, and a six-layer self-test (L1–L6) that pinpoints where a command stopped.',
        question='Why did the command stop?',
        toggle=('Key rejected (403)', 'Paused lock (423)', 'SSH check'),
        states=(
            ('Windows rejected the browser key.', 'The bridge answered 200 Ready, then pairing stopped at 403 Denied. OpenSSH and Linux never saw the command.'),
            ('The key worked, then policy paused it.', 'Browser, relay, and pairing succeeded. Windows returned 423 Paused before OpenSSH ran.'),
            ('Local hops passed; OpenSSH timed out.', 'Browser, relay, and Windows Bridge cleared their checks. The stall sits in the OpenSSH tunnel to Linux.'),
        ),
        link=('Releases', 'https://github.com/Spartina-Technology/agent-continue/releases'),
        cluster='agents',
        color='#002fa7',
        pigment='#dce6fa',
        tag_context='Green browser badges hide which cross-OS hop failed.',
        tag_example='HTTP 200 Ready still stops at 403 key or 423 pause.',
        tag_idea='Separate L1–L6 probes isolate each hop before retrying.',
        tag_verified='Distinct 403, 423, and SSH checks on Windows and Linux.',
        live_demo=('Architecture explorer', 'figures/agent-continue-architecture.html'),
        note_n=23,
        note_title='A running bridge and a rejected key',
    ),
    Work(
        key='weflow-harness',
        title='WeFlow-Harness',
        subject='Role-scoped chat permissions',
        brief='weflow-harness',
        chapter='blog-weflow-09-project-hint-and-scope',
        role='Built on WeFlow by Yingda Yu and Spartina contributors (Apache-2.0). I added SQL role-based access control (RBAC) before hybrid ranking, plus syntax-tree (AST) merge checks and a five-stage browser lab.',
        question='Who can search a private chat?',
        toggle=('Client role', 'Packaging role', 'Admin role'),
        states=(
            ('Only the public FAQ survives SQL pre-filtering.', 'Packaging and Training rooms drop out in SQLite before keyword and vector ranking ever run.'),
            ('Thursday is tentative; Training stays locked.', 'Only Public FAQ and Packaging enter hybrid ranking. Private onboarding dates never surface in second place.'),
            ('Two dates, two rooms.', 'Tuesday is an internal Training session. Thursday is Packaging’s proposed shipping date.'),
        ),
        link=('5-Stage Lab', 'https://1235357.github.io/weflow-harness/'),
        cluster='agents',
        color='#9e3b28',
        pigment='#f3ded9',
        tag_context='Workspace search mixes public FAQs with private team rooms.',
        tag_example='Post-filter ranking lets private chats leak or crowd out hits.',
        tag_idea='Apply SQL role filters before combined hybrid ranking runs.',
        tag_verified='Dual-OS test suites and interactive 5-stage browser lab.',
        live_demo=('RBAC systems lab', 'browser-rag/systems-lab.html'),
        note_n=19,
        note_title='Two teams, two release dates',
    ),
    Work(
        key='spartina-studio',
        title='Spartina Studio',
        subject='3D WebGL & React UI',
        brief='spartina-studio',
        chapter='07-operational-receipts',
        role='With Yingda Yu and the Spartina Technology team across PRs #97, #98, and #99, I added Three.js physically based (PBR) lighting, soft contact shadows, and parametric camera-rim molds. I also added smooth rotation, empty-card fallback states, and select hardening.',
        question='Can shoppers inspect rims and glare before ordering?',
        toggle=('Flat 2D mockup', '3D PBR + contact shadow', 'Camera-rim mold'),
        states=(
            ('A flat back view hides edge depth and glare.', 'Without directional lighting or contact shadows, curved case edges and raised camera lips look flat.'),
            ('PBR specular light and contact shadows ground the case.', 'Shoppers rotate the case smoothly to inspect material sheen, curved corners, and fallback states before ordering.'),
            ('Parametric mold geometry stays tested apart from viewer polish.', 'Separate viewer and mold regression checks protect raised camera-rim lips when lighting changes.'),
        ),
        link=('Open live 3D studio', 'https://studio.spartina.tech/customize'),
        cluster='frontend',
        color='#155e4a',
        pigment='#d7ebe4',
        tag_context='Flat 2D mockups hide raised camera lips, corners, and sheen.',
        tag_example='Lighting tweaks can silently break camera-cutout geometry.',
        tag_idea='Three.js PBR lighting paired with parametric camera-rim molds.',
        tag_verified='Shipped in PRs #97–#99 with split viewer and mold checks.',
        live_demo=('Live 3D studio', 'https://studio.spartina.tech/customize'),
        note_n=7,
        note_title='Cancelling a browser request',
    ),
    Work(
        key='nvidia-rag',
        title='Financial RAG',
        subject='Citation & table search',
        brief='financial-rag',
        chapter='09-structured-data-rag',
        role='I built a Python search service and a browser-native WebGPU PDF inspector. Every figure stays bound to its page, fiscal column heading, and exact character span.',
        question='Which table rows enter the denominator?',
        toggle=('Jan 2025', 'Jan 2024', 'Missing 3rd row'),
        states=(
            ('Data Center Compute is 75.84% of fiscal 2025 revenue.', 'All three divisions sum to $14,820M. The citation pins the exact Jan 2025 column heading and unit line.'),
            ('One column earlier shifts Compute to $6,530M (69.39%).', 'The same row label pulls a real figure from the wrong fiscal year unless the column header travels with it.'),
            ('Omitting Sovereign Cloud inflates the share to 83.69%.', 'Top-2 text chunks add Compute ($11,240M) and Networking ($2,190M) while dropping Cloud ($1,390M). That shrinks the denominator to $13,430M.'),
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
        role='First author of arXiv:2607.29401v3. I audited 11 procedure-planning video sources and designed training-free Compatible-Mass overlap pooling across clips. I also measured how timestamp rounding shifts benchmark rankings.',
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
        role='With our Northwestern Forge team (Dec 2026), I reviewed 54 developer forum questions and verified nine findings against live Zebra TechDocs. I then independently built a CS 496 three-valued precondition gate.',
        question='Does this guide match the scanner on the desk?',
        toggle=('Guide 11.2', 'Guide 15.0', 'Missing OS version'),
        states=(
            ('STOP: Guide 11.2 covers photo capture, not text recognition (OCR).', 'Across 54 developer questions and nine verified TechDocs findings, edition gaps pointed engineers to settings missing on their scanner.'),
            ('CITE: Release 15.0.90 meets the manual floor for text recognition.', 'DataWedge 15.0 adds free_form_ocr separately. Once typed rules pass, the CS 496 gate releases a cited candidate for review.'),
            ('ASK: Caller gave 15.0 without the patch number.', 'Release 15.0.9 sits 81 patches below 15.0.90. The independent CS 496 gate halts drafting and asks for the third digit.'),
        ),
        link=('57-case archive & report', 'https://1235357.github.io/zebra-public-site-archive/'),
        cluster='rag',
        color='#334268',
        pigment='#e1e5f0',
        tag_context='Scanner settings shift quietly across DataWedge releases.',
        tag_example='Build 15.0.9 shares prefix 15.0 yet sits 81 patches below 15.0.90.',
        tag_idea='Run a three-valued ASK, STOP, or CITE check before drafting.',
        tag_verified='Forge 54 questions and 9 findings; offline CS 496 receipts.',
        live_demo=('CS 496 evidence gate', 'projects/cs496-support-evidence-gate.html'),
        note_n=35,
        note_title='One scanner, two manuals',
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
      <img src="{prefix}assets/portrait/zhentong-ye.jpg" width="48" height="48" alt="">
      <span>Zhentong <i>(Tony)</i> Ye</span></a>
    <nav aria-label="Main navigation">
      <a href="{prefix}index.html#universe">Universe</a>
      <a href="{prefix}index.html#projects">Work</a>
      <a href="{prefix}index.html#background">Experience</a>
      <a href="{prefix}index.html#labs">Labs</a>
      <a href="{BOOK}">Engineering notes ↗</a></nav>
    </div></header>"""


def page(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="theme-color" content="#fafaf8">
<meta name="description" content="Zhentong (Tony) Ye, Northwestern MSCS. I build AI agent applications end to end, pairing retrieval, permissions, and runtime checks with React, TypeScript, and 3D WebGL interfaces.">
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
      <div class="sky-anchors" hidden aria-hidden="true">{anchors}</div>
      <div class="sky-head">
        <div class="sky-head-copy">
          <h2>Knowledge universe</h2>
          <span class="sky-count"><span class="sky-stat">3 stars</span><span class="sky-stat">16 projects</span><span class="sky-stat">51 notes</span><span class="sky-stat">4 storylines</span></span>
        </div>
        <div class="sky-lenses" role="group" aria-label="Filter constellation">
          <button type="button" data-lens="all" aria-pressed="true">All</button>
          <button type="button" data-lens="agents" aria-pressed="false">Agents</button>
          <button type="button" data-lens="frontend" aria-pressed="false">Frontend &amp; 3D</button>
          <button type="button" data-lens="rag" aria-pressed="false">RAG &amp; Triage</button>
          <button type="button" data-lens="research" aria-pressed="false">Research</button>
        </div>
      </div>
      <div class="sky-shell">
        <div class="sky-stage">
          <div class="system-slot">
            <div class="system">
              <img class="orbits" src="orbit.svg" alt="Illustrated 3D knowledge universe">
              <div class="sky-story-bar" role="region" aria-label="Career storylines" hidden>
                <div class="sky-story-top">
                  <span class="sky-story-kicker">Storylines</span>
                  <div class="sky-story-pills" role="group" aria-label="Choose a career storyline"></div>
                  <button type="button" class="sky-story-auto" aria-pressed="true" title="Cycle storylines gently while idle">Auto-tour</button>
                </div>
                <div class="sky-story-caption-row">
                  <p class="sky-story-caption"></p>
                  <div class="sky-story-steps" aria-label="Storyline steps"></div>
                </div>
              </div>
              <div class="sky-window" hidden>
                <canvas tabindex="0" aria-label="Interactive 3D knowledge universe. Scroll inside to zoom, drag to tilt in 3D, Shift+drag or arrow keys to pan, plus and minus to zoom, zero to reset, space to pause."></canvas>
                <div class="sky-hint" hidden></div>
                <div class="sky-3d-badge" aria-hidden="true">Scroll inside to zoom · Drag to tilt 3D · Click any star or planet</div>
              </div>
              <div class="sky-tools" role="group" aria-label="Universe controls" hidden>
                <button type="button" class="motion">Pause</button>
                <button type="button" class="core-mode" aria-pressed="false" title="Switch central three-body star choreography">Core: Trinary</button>
                <button type="button" class="out" aria-label="Zoom out">−</button>
                <button type="button" class="fit" aria-label="Reset zoom and position" title="Fit all orbits">100%</button>
                <button type="button" class="in" aria-label="Zoom in">+</button>
                <span class="sky-lod-pill" aria-live="polite">System view</span>
                <button type="button" class="tilt-reset" aria-label="Reset 3D tilt">Reset 3D</button>
                <button type="button" class="theater" aria-pressed="false">Full view</button>
              </div>
            </div>
          </div>
        </div>
        <aside class="sky-inspector" aria-label="Selected universe node">
          <header><h2>Node inspector</h2><small>Click any star, planet, or note</small></header>
          <div class="sky-guide">
            <span>Core · 3-Star System</span>
            <span>Planet · Flagship</span>
            <span>Satellite · Project / Lab</span>
            <span>Asteroid · Note</span>
            <span>Education · Alma Mater</span>
            <span>Comet · Bridge</span>
          </div>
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
          <li class="pass" data-replay-ssh><small>OpenSSH</small><b>Ready</b></li>
          <li class="idle" data-replay-linux><small>Linux</small><b>Untested</b></li>
        </ol>
      </div>
      <p class="explain"><strong>After retry, Windows accepted the key.</strong> <span>Linux still needs a separate check.</span></p>
    </div>
    <button class="try-again" type="button" hidden>Pair again in this example →</button>'''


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
                ('OpenSSH', 'L5 · Timeout', 'stop'),
                ('Linux', 'Untested', 'idle'),
            )
        return '<ol class="route route-5">' + ''.join(
            f'<li class="{cls}"><small>{a}</small><b>{route_label(b)}</b></li>'
            for a, b, cls in steps
        ) + '</ol>'

    if i == 1:
        scopes = (
            ("role = 'client' -> ('public',)", False, False),
            ("role = 'packaging' -> ('public', 'packaging')", True, False),
            ("role = 'admin' -> ('public', 'packaging', 'training')", True, True),
        )
        sql_pred, pack_open, train_open = scopes[state]
        return f'''<div class="rooms">
        <div class="sql-gate"><small>SQL pre-filter · before hybrid ranking</small><code>{escape(sql_pred)}</code></div>
        <div class="open"><b>Public FAQ</b><span>Order cutoff · Ranked</span></div>
        <div class="{"open" if pack_open else "blocked"}"><b>Packaging</b><span>{"Thursday · Proposed" if pack_open else "Dropped before ranking"}</span></div>
        <div class="{"open" if train_open else "blocked"}"><b>Training</b><span>{"Tuesday · Onboarding" if train_open else "Dropped before ranking"}</span></div>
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
            share_pct, other_pct, cloud_pct = 69.39, 19.23, 11.38
            eq = '$6,530 ÷ $9,410 = 69.39%'
            cloud_cls = ''
            col25_cls, col24_cls = '', 'chosen'
        else:
            share_pct, other_pct, cloud_pct = 83.69, 16.31, 0.0
            eq = '$11,240 ÷ $13,430 = 83.69% (missing Cloud)'
            cloud_cls = 'omitted'
            col25_cls, col24_cls = 'chosen', ''
        return f'''<div class="fin-demo">
          <table><caption>Horizon Photonics segment revenue · $ millions</caption>
          <thead><tr><th>Division</th><th>Jan 2025</th><th>Jan 2024</th></tr></thead>
          <tbody>
            <tr><th>Data Center Compute</th><td class="{col25_cls}">11,240</td><td class="{col24_cls}">6,530</td></tr>
            <tr><th>Networking</th><td class="{col25_cls if state == 2 else ""}">2,190</td><td>1,810</td></tr>
            <tr class="{cloud_cls}"><th>Sovereign Cloud</th><td>1,390</td><td>1,070</td></tr>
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

    # i == 5: Forge x Zebra + CS 496 three-valued precondition gate
    if state == 0:
        return '''<div class="rooms">
        <div class="gate-bar is-stop"><small>CS 496 gate</small><strong>STOP · UNMET</strong><span>Guide 11.2 lacks text recognition</span></div>
        <div class="open"><b>Photo capture</b><code>free_form_capture</code></div>
        <div class="blocked"><b>Text OCR</b><code>Not listed in 11.2</code></div>
        <div class="gate-foot">Forge practicum: 54 forum questions · 9 verified TechDocs findings</div></div>'''
    if state == 1:
        return '''<div class="rooms">
        <div class="gate-bar is-cite"><small>CS 496 gate</small><strong>CITE · MET</strong><span>Build 15.0.90 &gt;= floor</span></div>
        <div class="open"><b>Photo capture</b><code>free_form_capture</code></div>
        <div class="open"><b>Text OCR</b><code>free_form_ocr</code></div>
        <div class="gate-foot">Cited candidate released for human sign-off · offline JSON receipt</div></div>'''
    return '''<div class="rooms">
    <div class="gate-bar is-ask"><small>CS 496 gate</small><strong>ASK · UNKNOWN</strong><span>Missing 3rd digit</span></div>
    <div class="blocked"><b>Reported build</b><code>15.0 (15.0.9 &lt; 15.0.90)</code></div>
    <div class="blocked"><b>Model draft</b><code>Blocked · clarify patch</code></div>
    <div class="gate-foot">CLARIFY_PRECONDITION_STATE · zero network calls</div></div>'''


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
    note_url = f'{BOOK}{w.chapter}.html'
    return f'''<section id="{w.key}" class="example p{i}" aria-labelledby="title-{i}">
    <div class="story">
      <p class="index-no">0{i+1} / {escape(w.title)} <span class="cluster-pill">{escape(cluster_name)}</span></p>
      <h2 id="title-{i}" tabindex="-1">{escape(w.question)}</h2>
      <p class="built">{escape(w.role)}</p>
      {cue_strip(w)}
      <p class="note-thread">Handbook note: <a class="wiki" href="{note_url}" data-node="note-{w.note_n}" data-kind="Chapter" data-role="chapter" data-loc="Ch. {w.note_n:02d}" data-title="{escape(w.note_title)}">Ch. {w.note_n:02d} · {escape(w.note_title)}</a></p>
      <div class="links">
        <a class="primary" href="projects/{w.brief}.html">Case study →</a>
        <a href="{w.link[1]}">{escape(w.link[0])} ↗</a>
        <a class="orbit-focus" href="#sky-{w.key}" data-sky-focus="{w.key}">Focus in 3D orbit ↑</a>
        <a href="{note_url}">Notes ↗</a>
      </div>
    </div>
    <div class="workbench">
      <div class="switches"><span>{"Starting condition" if i == 0 else "Switch condition"}</span>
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
      <small class="satellite-heading">More planets in orbit</small>
      <div class="satellite-strip" aria-label="Additional projects in orbit">{chips}</div>
    </div>'''


def home():
    panels = ''.join(panel(i, w) for i, w in enumerate(WORK))
    return page('Zhentong (Tony) Ye · Applied AI & Frontend Engineering', f'''
    <section class="profile" aria-label="About me and my work">
      <div class="profile-copy">
        <p class="status"><svg viewBox="0 0 30 30" aria-hidden="true"><path d="M2 14 28 16M15 2l-.5 26M5 5l19 20M5 24 24 5"/></svg>Seeking a Summer 2027 internship</p>
        <h1>I build tools<br>for <em>AI agents.<svg viewBox="0 0 290 20" preserveAspectRatio="none" aria-hidden="true"><path d="M3 15Q131 -4 286 7 M46 16Q185 2 264 11"/></svg></em></h1>
        <p class="intro">I’m Tony, a Northwestern MSCS student building AI agent applications end to end. I pair retrieval, permissions, and runtime checks with React, TypeScript, and 3D WebGL interfaces people can inspect and trust.</p>
        <div class="actions">
          <a class="cta" href="#sky">Explore the 3D universe ↓</a>
          <a class="cta-secondary" href="#projects">Try interactive demos ↓</a>
          <a href="{SOURCE}">GitHub ↗</a>
          <a href="{PROFILE}">LinkedIn ↗</a>
        </div>
      </div>
      <aside class="hero-ledger" aria-label="Portfolio overview">
        <div class="ledger-row"><b>6</b><span>Flagship systems with interactive demos below</span></div>
        <div class="ledger-row"><b>51</b><span>Linked engineering notes in the open handbook</span></div>
        <div class="ledger-row"><b>3D</b><span>Tilt, filter, and trace every connection live</span></div>
        <div class="ledger-legend" aria-hidden="true">
          <span style="--dot:#002fa7">Agents</span>
          <span style="--dot:#155e4a">Frontend &amp; 3D</span>
          <span style="--dot:#334268">RAG &amp; Triage</span>
          <span style="--dot:#7d5612">Research</span>
        </div>
      </aside>
    </section>
    {observatory()}
    <section id="projects" aria-label="Selected work">
      <header class="selection">
        <div class="selection-head"><h2>Selected work</h2><small>Six flagship systems · switch planets or test each condition</small></div>
        {index_links()}
      </header>
      <div class="stage" id="demo">{panels}</div>
    </section>
    <section id="background" class="directory" aria-labelledby="experience-title">
      <h2 id="experience-title">Experience<br> &amp; constellation</h2>
      <div class="timeline">
        <a href="projects/spartina-studio.html" data-node="spartina-studio" data-kind="Planet" data-role="planet" data-title="Spartina Studio" data-sketch="spartina-studio.svg" data-summary="Three.js physically based (PBR) lighting, soft contact shadows, and parametric camera-rim molds across PRs #97–#99, backed by split viewer and mold checks."><small>2026 · Frontend &amp; 3D WebGL contributor · Spartina Technology</small>
        <b>Spartina Studio&nbsp;↗</b><span>With Yingda Yu and the Spartina Technology team across PRs #97, #98, and #99, I contributed Three.js physically based (PBR) lighting, soft contact shadows, and parametric camera-rim molds. I also added smooth rotation, empty-card fallback states, and split viewer-vs-mold checks.</span></a>
        <a href="projects/artisk-agent-product.html" data-node="artisk-agent-product" data-kind="Satellite" data-role="satellite" data-title="Artisk Inc." data-sketch="artisk-agent-product.svg" data-summary="Summer 2026 SWE Intern: four React and TypeScript specialist views passing structured case history across handoffs, plus 41 team architecture and citation checks."><small>Summer 2026 · Software Engineering Intern</small>
        <b>Artisk Inc.&nbsp;↗</b><span>I built four React and TypeScript specialist views that carry structured customer case history across handoffs. I also modeled a 180-node concept graph and wrote 41 architecture and citation checks with the team.</span></a>
        <a href="projects/osef-video-evidence.html" data-node="osef-video-evidence" data-kind="Planet" data-role="planet" data-title="OSEF · arXiv v3" data-sketch="osef-video-evidence.svg" data-summary="First-author preprint (arXiv:2607.29401v3): Compatible-Mass overlap pooling (+2.40 to +6.79 percentage points) and 16-bin vs raw timestamp audit."><small>First-author preprint · arXiv:2607.29401v3</small>
        <b>OSEF: Video evidence for action plans&nbsp;↗</b><span>I audited 11 video sources and combined overlapping clips with Compatible-Mass pooling to lift joint plan-and-interval accuracy. I also showed how 16-bin timestamp rounding alone can flip which method wins.</span></a>
        <a href="projects/heterogeneous-systems.html" data-node="heterogeneous-systems" data-kind="Satellite" data-role="satellite" data-title="Heterogeneous 125B MoE Serving" data-sketch="heterogeneous-systems.svg" data-summary="24 GB GPU hot experts and 250 GiB DDR5 cold weights with 8-bit key-value caching, holding a 262K standby context behind a three-tier failover bus."><small>2026 · Local LLM serving &amp; systems · Spartina Technology</small>
        <b>Heterogeneous 125B MoE Serving&nbsp;↗</b><span>Alongside Yingda Yu, I mapped hot 125B Mixture-of-Experts (MoE) weights into a 24 GB GPU with cold weights in 250 GiB DDR5 and 8-bit key-value caching. That held a 262K standby context after a 128 GiB host fell short, backed by a three-tier failover bus and zero-token worktree checks.</span></a>
        <div><small>Education</small><b>Northwestern University</b><span>MS in Computer Science · Expected June 2028<br>BA in Mathematical Sciences · Wenzhou-Kean University, 2026 · Magna Cum Laude</span></div>
        {satellite_strip()}
      </div>
    </section>
    <section id="labs" class="directory" aria-labelledby="labs-title">
      <h2 id="labs-title">Browser labs</h2>
      <div class="lab-list">
        <a href="browser-rag/systems-lab.html" class="wiki-lab" data-node="lab-systems" data-kind="Lab" data-role="lab" data-title="Systems Lab · Role-Scoped Permissions" data-summary="Switch user roles live to test how SQL pre-filtering removes private chat rooms before hybrid ranking runs.">Compare search permissions <span><i class="lab-cue">Try It</i> Systems lab →</span></a>
        <a href="browser-rag/notebook.html" class="wiki-lab" data-node="lab-notebook" data-kind="Lab" data-role="lab" data-title="Interactive RAG Notebook" data-summary="Trace 48 evaluation queries across 64 documents from keyword and dense search through structured table denominator checks.">Trace a search from document to draft <span><i class="lab-cue">Try It</i> Notebook →</span></a>
        <a href="browser-rag/inspector.html" class="wiki-lab" data-node="lab-inspector" data-kind="Lab" data-role="lab" data-title="WebGPU PDF Evidence Inspector" data-summary="Open a local PDF in your browser, search passages with WebGPU embeddings, and jump straight to the highlighted row.">Find a passage in a PDF <span><i class="lab-cue">Try It</i> PDF inspector →</span></a>
      </div>
    </section>''')
