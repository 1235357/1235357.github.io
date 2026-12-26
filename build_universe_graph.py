"""Build showcase/universe-graph.js from curated portfolio facts and sky-index.js."""
from __future__ import annotations

import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHOWCASE = ROOT / 'showcase'
SKY_INDEX_PATH = SHOWCASE / 'sky-index.js'
UNIVERSE_GRAPH_PATH = SHOWCASE / 'universe-graph.js'

BOOK_BASE = 'https://1235357.github.io/agent-delivery-handbook/notes/'

# Encoded privacy and punctuation guard list so no forbidden token appears in source.
_ENCODED_GUARDS = (
    '4oCU',
    'MTkyLjE2OC4=',
    'MTAuMzMu',
    'RWFzeUNvbm5lY3Q=',
    'YzNkZ3g=',
)
FORBIDDEN_SUBSTRINGS = tuple(
    base64.b64decode(tok).decode('utf8') for tok in _ENCODED_GUARDS
)

SUN = {
    'id': 'sun',
    'key': 'sun',
    'slug': 'sun',
    'kind': 'sun',
    'title': 'Zhentong (Tony) Ye',
    'subject': 'Trinary Core Barycenter · Applied AI & Frontend',
    'summary': (
        'I study computer science at Northwestern. Explore how an agent acts (α), what a person sees (β) and how they can check an answer (γ).'
    ),
    'href': '#background',
    'color': '#7d5612',
    'pigment': '#f5e7c6',
    'cues': {
        'c': 'The handoff between people and software is where I look for mistakes.',
        'e': 'A support answer can cite a real manual and still describe the wrong device.',
        'd': 'Expose the input, the decision and the evidence so a person can spot a mismatch.',
        'v': 'Open a project to see my role, the team’s work and the limits of each result.',
    },
}

TRINARY_STARS = [
    {
        'id': 'star-agents',
        'key': 'star-agents',
        'slug': 'star-agents',
        'kind': 'star',
        'symbol': 'α',
        'shortLabel': 'α · Agents',
        'title': 'Star α · AI Agents & Runtime',
        'subject': 'From a browser to a remote machine',
        'cluster': 'agents',
        'secondaryClusters': [],
        'color': '#002fa7',
        'pigment': '#dce6fa',
        'labelInk': '#00227a',
        'href': '#agent-continue',
        'orbitRole': 'inner-a',
        'mass': 0.36,
        'notes': [11, 13, 21, 23, 28, 32],
        'summary': (
            'A command leaves a browser on Windows and stalls. Trace how far it got before deciding whether to retry.'
        ),
        'cues': {
            'c': 'An acknowledgement can tell you that a message arrived. The job may still be waiting to run.',
            'e': 'Agent Continue v6.6.1 isolates each hop from browser to Linux with an opt-in Browser Resource Governor, and WeFlow-Harness enforces room permissions before search ranking.',
            'd': 'Verify the condition that permits each step before moving to the next one.',
            'v': 'Compare the hardware constraints in 125B MoE Serving with the seven fixed tasks in Qwen Controller.',
        },
    },
    {
        'id': 'star-frontend',
        'key': 'star-frontend',
        'slug': 'star-frontend',
        'kind': 'star',
        'symbol': 'β',
        'shortLabel': 'β · 3D & UI',
        'title': 'Star β · Frontend, 3D & WebGL',
        'subject': 'What a user can see and inspect',
        'cluster': 'frontend',
        'secondaryClusters': [],
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'labelInk': '#0f4738',
        'href': '#spartina-studio',
        'orbitRole': 'inner-b',
        'mass': 0.34,
        'notes': [2, 4, 5, 7, 18],
        'summary': (
            'Turn a phone case to inspect its raised rim. Then switch PDFs while a search is running and check where the result lands.'
        ),
        'cues': {
            'c': 'A preview can look convincing while showing the wrong shape or an outdated result.',
            'e': 'Changing the angle of the light reveals an edge that disappears in a flat view.',
            'd': 'Let the viewer inspect the geometry. In a document viewer, tie each result to the file and query that produced it.',
            'v': 'See Spartina Studio PRs #97-#99, the four specialist views at Artisk Inc. and the CS 381 PDF Inspector.',
        },
    },
    {
        'id': 'star-evidence',
        'key': 'star-evidence',
        'slug': 'star-evidence',
        'kind': 'star',
        'symbol': 'γ',
        'shortLabel': 'γ · Evidence',
        'title': 'Star γ · Evidence, RAG & Research',
        'subject': 'From an answer back to its source',
        'cluster': 'rag',
        'secondaryClusters': ['research'],
        'color': '#8c5a18',
        'pigment': '#f6ead0',
        'labelInk': '#66400d',
        'href': '#nvidia-rag',
        'orbitRole': 'outer-c',
        'mass': 0.30,
        'notes': [1, 6, 9, 35, 37, 41, 43, 45],
        'summary': (
            'A financial report repeats the same row label across years. Check which column supports the answer, then see what changes when a row is missing.'
        ),
        'cues': {
            'c': 'A citation can point to the right page but support the wrong number.',
            'e': 'Omitting one revenue row shifts Compute’s share from 75.84% to 83.69%.',
            'd': 'Keep enough context to recover the table cell, the video clip or the relevant manual version.',
            'v': 'Compare the 48-query RAG eval, the four development cohorts in arXiv:2607.29401v3 and the 57-entry Zebra register.',
        },
    },
]

CLUSTERS = {
    'all': {'label': 'All orbits', 'color': '#002fa7', 'yaw': -0.24, 'pitch': 0.62},
    'agents': {'label': 'Agents & Runtime', 'color': '#002fa7', 'yaw': -0.58, 'pitch': 0.56},
    'frontend': {'label': 'Frontend & 3D', 'color': '#155e4a', 'yaw': 0.34, 'pitch': 0.52},
    'rag': {'label': 'RAG & Triage', 'color': '#334268', 'yaw': 0.85, 'pitch': 0.64},
    'research': {'label': 'Video & Research', 'color': '#7d5612', 'yaw': -1.02, 'pitch': 0.60},
}

PLANETS = [
    {
        'key': 'agent-continue',
        'id': 'agent-continue',
        'slug': 'agent-continue',
        'kind': 'planet',
        'title': 'Agent Continue',
        'subject': 'Trace a command across machines',
        'cluster': 'agents',
        'secondaryClusters': ['frontend'],
        'color': '#002fa7',
        'pigment': '#dce6fa',
        'labelInk': '#00227a',
        'chapter': 'blog-ac-03-l1-l6-recovery',
        'notes': [21, 22, 23, 24, 25, 26, 27],
        'orbitR': 0.45,
        'inclination': 0.13,
        'ascNode': 0.20,
        'phase': 0.35,
        'radius': 0.056,
        'tilt': 0.26,
        'href': 'projects/agent-continue.html',
        'sketch': 'agent-continue.svg',
        'repoUrl': 'https://github.com/Spartina-Technology/agent-continue/releases',
        'question': 'Why did the browser say connected while Linux never ran the command?',
        'summary': (
            'When a browser task stalls, six checks show whether the command made it past Windows on its way to Linux.'
        ),
        'cues': {
            'c': 'Multi-step browser agents lose trust when a green badge hides where a command stopped.',
            'e': 'Windows can return a report with HTTP 200 even when a paused tool request receives 423.',
            'd': 'Inspect each layer status inside the payload so a local pass stays separate from the remote SSH probe.',
            'v': 'Shipped v6.6.1: Yingda Yu’s v6.3.0 scheduler runs 8 chats per profile (3 concurrent, 1,200 ms spacing), alongside 18 core + 8 desktop tools, v6.6.0 Browser Resource Governor, and v6.6.1 CLI pause guard.',
        },
    },
    {
        'key': 'weflow-harness',
        'id': 'weflow-harness',
        'slug': 'weflow-harness',
        'kind': 'planet',
        'title': 'WeFlow-Harness',
        'subject': 'Who can search a chat?',
        'cluster': 'agents',
        'secondaryClusters': ['rag'],
        'color': '#9e3b28',
        'pigment': '#f3ded9',
        'labelInk': '#7a2919',
        'chapter': 'blog-weflow-09-project-hint-and-scope',
        'notes': [11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
        'orbitR': 0.59,
        'inclination': -0.15,
        'ascNode': 1.25,
        'phase': 2.75,
        'radius': 0.058,
        'tilt': -0.34,
        'href': 'projects/weflow-harness.html',
        'sketch': 'weflow-harness.svg',
        'liveUrl': 'https://1235357.github.io/weflow-harness/?v=721f22e',
        'repoUrl': 'https://github.com/1235357/weflow-harness',
        'question': 'When two roles search the same chat phrase, who is allowed to see each room?',
        'summary': (
            'Three private messages can push a public answer out of the results. In my WeFlow lab, change the reader’s role to see what they can find.'
        ),
        'cues': {
            'c': 'Filtering private chats after ranking lets restricted snippets crowd out public answers or leak across teams.',
            'e': 'A ranking hint puts Packaging first while letting Training room dates slip into slot two.',
            'd': 'SQL pre-filtering restricts rooms before hybrid ranking, and the engine validates its top 40 keyword hits against permitted IDs before rank fusion.',
            'v': 'WeFlow-Harness exposes 34 role-scoped tools and ships a five-stage browser lab showing how caller roles reshape the shortlist.',
        },
    },
    {
        'key': 'spartina-studio',
        'id': 'spartina-studio',
        'slug': 'spartina-studio',
        'kind': 'planet',
        'title': 'Spartina Studio',
        'subject': 'Preview a phone case in 3D',
        'cluster': 'frontend',
        'secondaryClusters': [],
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'labelInk': '#0f4738',
        'chapter': '06-evaluation-labels-before-scores',
        'chapterFragment': '#camera-rim',
        'notes': [6],
        'orbitR': 0.73,
        'inclination': 0.17,
        'ascNode': 2.35,
        'phase': 5.15,
        'radius': 0.060,
        'tilt': 0.22,
        'hasPrism': True,
        'href': 'projects/spartina-studio.html',
        'sketch': 'spartina-studio.svg',
        'liveUrl': 'https://studio.spartina.tech/customize',
        'question': 'How can shoppers inspect raised camera rims, edge curves, and surface glare before ordering?',
        'summary': (
            'I worked with Yingda Yu and the Spartina team on lighting, shadows and camera rims. Turn the case to see how the reflection changes.'
        ),
        'cues': {
            'c': 'Flat 2D back mockups hide raised camera-rim lips, curved edges, and real viewing-angle glare.',
            'e': 'Without separate checks, lighting or UI tweaks can mask subtle camera-cutout mold regressions.',
            'd': 'Combined Three.js physically based lighting, soft contact shadows, and parametric empty-case rims.',
            'v': 'Live at studio.spartina.tech/customize with separate viewer-vs-mold regression checks.',
        },
    },
    {
        'key': 'nvidia-rag',
        'id': 'nvidia-rag',
        'slug': 'financial-rag',
        'kind': 'planet',
        'title': 'Financial RAG',
        'subject': 'Trace a figure to a table',
        'cluster': 'rag',
        'secondaryClusters': ['frontend'],
        'color': '#1d4996',
        'pigment': '#dde7f7',
        'labelInk': '#14356e',
        'chapter': '09-structured-data-rag',
        'notes': [1, 2, 3, 4, 5, 6, 8, 9, 10],
        'orbitR': 0.87,
        'inclination': -0.14,
        'ascNode': 3.45,
        'phase': 1.27,
        'radius': 0.063,
        'tilt': -0.32,
        'ringed': True,
        'href': 'projects/financial-rag.html',
        'sketch': 'financial-rag.svg',
        'liveUrl': 'browser-rag/inspector.html',
        'repoUrl': 'https://github.com/1235357/nvidia-financial-rag',
        'question': 'Two fiscal years sit on the same table row: which cell backs the answer?',
        'summary': (
            'A link to the right page can still point to the wrong year. Check a number against its column heading in the PDF.'
        ),
        'cues': {
            'c': 'Financial tables share row labels across years and units, making unverified keyword hits risky.',
            'e': 'Missing one division row shifts a computed revenue share from 75.84% to a misleading 83.69%.',
            'd': 'Preserve atomic table structure, UTF-16 page spans, and optional generation behind a refusal gate.',
            'v': 'Backed by a 64-document, 48-query notebook evaluation and live local PDF inspector.',
        },
    },
    {
        'key': 'osef-video',
        'id': 'osef-video',
        'slug': 'osef-video-evidence',
        'kind': 'planet',
        'title': 'OSEF · arXiv v3',
        'subject': 'Find the clip behind a prediction',
        'cluster': 'research',
        'secondaryClusters': [],
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'labelInk': '#5e400b',
        'chapter': 'blog-osef-video-evidence',
        'notes': [43, 44, 45, 50, 51],
        'orbitR': 1.01,
        'inclination': 0.16,
        'ascNode': 4.55,
        'phase': 3.67,
        'radius': 0.060,
        'tilt': 0.25,
        'hasIntervals': True,
        'href': 'projects/osef-video-evidence.html',
        'sketch': 'osef-video-evidence.svg',
        'liveUrl': 'https://arxiv.org/abs/2607.29401v3',
        'question': 'Can a planner predict the steps and locate the exact video interval that proves them?',
        'summary': (
            'A video step can span two clips. In my first-author study, I tested how the choice of timestamps affects which method wins.'
        ),
        'cues': {
            'c': 'Whole-video summaries give conflicting clips in the same recording identical context.',
            'e': 'In the text-only (no-video) ablation, 71.87% of plans are right while only 8.01% match video and span; 16-bin rounded timestamps yield +2.40 percentage points, whereas unsnapped original timestamps reverse the gap to -3.10 percentage points.',
            'd': 'Condition per candidate interval and pool probability mass across overlapping clips sharing one ordered plan.',
            'v': 'Audited 11 Cross-Video Scene Procedure Planning sources (25,750 videos, withholding the leaky GUIDE split) across four dev cohorts.',
        },
    },
    {
        'key': 'forge-docs',
        'id': 'forge-docs',
        'slug': 'zebra-techdocs',
        'kind': 'planet',
        'title': 'Forge × Zebra',
        'subject': 'Match a manual to a scanner',
        'cluster': 'rag',
        'secondaryClusters': ['agents'],
        'color': '#334268',
        'pigment': '#e1e5f0',
        'labelInk': '#232e4a',
        'chapter': 'blog-zebra-02-versioned-triage',
        'notes': [34, 35, 36],
        'orbitR': 1.14,
        'inclination': -0.12,
        'ascNode': 5.60,
        'phase': 6.07,
        'radius': 0.058,
        'tilt': -0.21,
        'href': 'projects/zebra-techdocs.html',
        'sketch': 'zebra-techdocs.svg',
        'liveUrl': 'https://1235357.github.io/zebra-public-site-archive/',
        'repoUrl': 'https://github.com/1235357/zebra-public-site-archive',
        'question': 'How do you stop a developer from following a manual written for the wrong scanner build?',
        'summary': (
            'Our Forge team audited 54 curated forum posts and verified nine Zebra TechDocs findings, then scaled v1.0.1 to a 682-thread census and 102 live TechDocs merge conflicts.'
        ),
        'cues': {
            'c': 'Enterprise developers burn hours when keyword search opens instructions for a different DataWedge release.',
            'e': 'Guide 11.2 only describes photo capture, while Guide 15.0 adds free_form_ocr for shipping-label text.',
            'd': 'Anchor every documentation finding to verbatim captured vendor pages and separate forum review from error rates.',
            'v': 'v1.0.1 (CWS pending review): 682-thread census and 102 live TechDocs merge conflicts, kept separate from the 54 curated cases (+ 3 historical references) and 9 manual findings.',
        },
    },
]

SATELLITES = [
    # 9 active project & internship satellites
    {
        'id': 'artisk-agent-product',
        'key': 'artisk-agent-product',
        'slug': 'artisk-agent-product',
        'kind': 'satellite',
        'title': 'Artisk Inc.',
        'subject': 'Share a case between specialists',
        'cluster': 'frontend',
        'secondaryClusters': ['agents'],
        'parent': 'spartina-studio',
        'moonOrbitR': 0.082,
        'moonPhase': 0.45,
        'moonInc': 0.16,
        'summary': (
            'When a customer question moves between specialists, what should travel with it? My work at Artisk connected four views so the next person could pick up the thread.'
        ),
        'href': 'projects/artisk-agent-product.html',
        'sketch': 'artisk-agent-product.svg',
        'chapter': None,
        'notes': [5, 7],
        'roleTag': 'd',
        'color': '#155e4a',
        'pigment': '#dceee8',
        'question': 'How do four specialists share one case without making the customer repeat themselves?',
    },
    {
        'id': 'heterogeneous-systems',
        'key': 'heterogeneous-systems',
        'slug': 'heterogeneous-systems',
        'kind': 'satellite',
        'title': 'Heterogeneous 125B MoE',
        'subject': 'Fit a model on limited hardware',
        'cluster': 'agents',
        'secondaryClusters': [],
        'parent': 'weflow-harness',
        'moonOrbitR': 0.084,
        'moonPhase': 0.35,
        'moonInc': 0.16,
        'summary': (
            'The graphics card has 24 GB of memory. See which parts of a 125B model can stay there and which have to move to system memory.'
        ),
        'href': 'projects/heterogeneous-systems.html',
        'sketch': 'heterogeneous-systems.svg',
        'chapter': 'blog-strata-01-moe-offload',
        'notes': [28, 29, 30, 31, 32, 33],
        'roleTag': 'd',
        'color': '#9e3b28',
        'pigment': '#f4e2de',
        'question': 'How do you keep a 125B sparse MoE model serving a 262K standby context on one 24 GB GPU?',
    },
    {
        'id': 'qwen-tool-call-controller',
        'key': 'qwen-tool-call-controller',
        'slug': 'qwen-tool-call-controller',
        'kind': 'satellite',
        'title': 'Qwen Tool Controller',
        'subject': 'Check a proposed tool call',
        'cluster': 'agents',
        'secondaryClusters': ['research'],
        'parent': 'weflow-harness',
        'moonOrbitR': 0.078,
        'moonPhase': 2.44,
        'moonInc': -0.16,
        'summary': (
            'My Python controller checked a model’s proposed tool calls. It passed all seven fixed tasks, but new tasks exposed planning errors.'
        ),
        'href': 'projects/qwen-tool-call-controller.html',
        'sketch': 'qwen-tool-call-controller.svg',
        'chapter': 'blog-weflow-03-mcp-pruner-ast',
        'notes': [13, 32],
        'roleTag': 'v',
        'color': '#9e3b28',
        'pigment': '#f4e2de',
        'question': 'What happens when a small local model proposes malformed JSON or invents a missing tool?',
    },
    {
        'id': 'browser-rag-evidence-inspector',
        'key': 'browser-rag-evidence-inspector',
        'slug': 'browser-rag-evidence-inspector',
        'kind': 'satellite',
        'title': 'PDF Evidence Inspector',
        'subject': 'Keep a search tied to its PDF',
        'cluster': 'frontend',
        'secondaryClusters': ['rag'],
        'parent': 'nvidia-rag',
        'moonOrbitR': 0.088,
        'moonPhase': 0.25,
        'moonInc': 0.14,
        'summary': (
            'Open another PDF while a search runs. I used document and query IDs to discard a late reply before it could highlight the wrong file.'
        ),
        'href': 'projects/browser-rag-evidence-inspector.html',
        'sketch': 'browser-rag-evidence-inspector.svg',
        'chapter': '07-operational-receipts',
        'notes': [7, 2],
        'roleTag': 'e',
        'color': '#1d4996',
        'pigment': '#e0e9f8',
        'question': 'You switch PDFs while a search is running: how does the UI keep old highlights off the new page?',
    },
    {
        'id': 'cs496-support-evidence-gate',
        'key': 'cs496-support-evidence-gate',
        'slug': 'cs496-support-evidence-gate',
        'kind': 'satellite',
        'title': 'CS 496 Evidence Gate',
        'subject': 'Check a device before giving advice',
        'cluster': 'rag',
        'secondaryClusters': ['agents'],
        'parent': 'forge-docs',
        'moonOrbitR': 0.080,
        'moonPhase': 0.80,
        'moonInc': 0.16,
        'summary': (
            'My course prototype checks the device, operating system and memory first. A missing detail prompts a question. A mismatch stops the recommendation.'
        ),
        'href': 'projects/cs496-support-evidence-gate.html',
        'sketch': 'cs496-support-evidence-gate.svg',
        'chapter': 'blog-cs496-evidence-agent',
        'notes': [37, 38],
        'roleTag': 'd',
        'color': '#334268',
        'pigment': '#e3e7f1',
        'question': 'Should a support agent guess when the OS build is missing or ask before drafting a fix?',
    },
    {
        'id': 'debate-engine',
        'key': 'debate-engine',
        'slug': 'debate-engine',
        'kind': 'satellite',
        'title': 'DebateEngine & ReviewReceipt',
        'subject': 'Keep objections in a review',
        'cluster': 'research',
        'secondaryClusters': ['rag', 'agents'],
        'parent': 'forge-docs',
        'moonOrbitR': 0.086,
        'moonPhase': 3.94,
        'moonInc': -0.16,
        'summary': (
            'I co-authored DebateEngine to keep disagreements visible. In a separate app, ReviewReceipt, I hid the order of proposals for a blind vote.'
        ),
        'href': 'projects/debate-engine.html',
        'sketch': 'debate-engine.svg',
        'chapter': 'blog-debate-engine',
        'notes': [39, 40, 41, 42],
        'roleTag': 'v',
        'color': '#334268',
        'pigment': '#e3e7f1',
        'question': 'If you hide the authors and flip display order, do reviewers still pick the same answer?',
    },
    {
        'id': 'newspulse-cs310',
        'key': 'newspulse-cs310',
        'slug': 'newspulse-cs310',
        'kind': 'satellite',
        'title': 'NewsPulse (CS 310)',
        'subject': 'Test a forecast against later data',
        'cluster': 'rag',
        'secondaryClusters': ['research'],
        'parent': 'nvidia-rag',
        'moonOrbitR': 0.084,
        'moonPhase': 1.82,
        'moonInc': -0.14,
        'summary': (
            'For our team’s forecasting project, I trained on earlier dates only and compared each prediction with a simple baseline that always predicted a rise.'
        ),
        'href': 'projects/newspulse-cs310.html',
        'sketch': 'newspulse-cs310.svg',
        'chapter': 'blog-newspulse-cs310',
        'notes': [48, 49],
        'roleTag': 'e',
        'color': '#1d4996',
        'pigment': '#e0e9f8',
        'question': 'How do you backtest market news sentiment without letting after-close headlines peek into the future?',
    },
    {
        'id': 'llava-gi',
        'key': 'llava-gi',
        'slug': 'llava-gi',
        'kind': 'satellite',
        'title': 'LLaVA-GI Medical VQA',
        'subject': 'Look for repeated images',
        'cluster': 'research',
        'secondaryClusters': [],
        'parent': 'osef-video',
        'moonOrbitR': 0.080,
        'moonPhase': 1.55,
        'moonInc': 0.16,
        'summary': (
            'I checked whether the same frame appeared in both training and validation data and helped evaluate the model. My teammate hosts the code and weights.'
        ),
        'href': 'projects/llava-gi.html',
        'sketch': 'llava-gi.svg',
        'chapter': 'blog-llava-gi',
        'notes': [46, 47],
        'roleTag': 'e',
        'color': '#7d5612',
        'pigment': '#f1e6d0',
        'question': 'What happens to medical VQA scores when the same endoscopy frame appears in both train and validation?',
    },
    {
        'id': 'wku-overseas-lead-qualification',
        'key': 'wku-overseas-lead-qualification',
        'slug': 'wku-overseas-lead-qualification',
        'kind': 'satellite',
        'title': 'Overseas Lead Scorecard',
        'subject': 'Compare potential buyers',
        'cluster': 'frontend',
        'secondaryClusters': ['agents'],
        'parent': 'spartina-studio',
        'moonOrbitR': 0.084,
        'moonPhase': 3.59,
        'moonInc': -0.16,
        'summary': (
            'I designed a prototype scorecard that separates product fit from contact quality. A person reviews each candidate before outreach.'
        ),
        'href': 'projects/wku-overseas-lead-qualification.html',
        'sketch': 'wku-overseas-lead-qualification.svg',
        'chapter': 'blog-weflow-08-qualify-one-record',
        'notes': [18],
        'roleTag': 'c',
        'color': '#155e4a',
        'pigment': '#dceee8',
        'question': 'How do you keep a strong buyer match from being buried by one outdated email address?',
    },

    # 3 Browser Lab docking stations
    {
        'id': 'lab-systems',
        'key': 'lab-systems',
        'slug': 'lab-systems',
        'kind': 'lab',
        'title': 'Systems Lab',
        'subject': 'Switch roles and compare results',
        'cluster': 'agents',
        'secondaryClusters': ['rag'],
        'parent': 'weflow-harness',
        'moonOrbitR': 0.082,
        'moonPhase': 4.54,
        'moonInc': 0.16,
        'summary': (
            'Change the reader’s role and compare the search results. Which conversations can enter the ranking at all?'
        ),
        'href': 'browser-rag/systems-lab.html',
        'chapter': 'blog-weflow-02-rbac-ledger',
        'notes': [11, 12, 19],
        'roleTag': 'v',
        'color': '#002fa7',
        'pigment': '#dfe7fb',
        'question': 'Switch roles in the browser: do private chats vanish before ranking starts?',
    },
    {
        'id': 'lab-notebook',
        'key': 'lab-notebook',
        'slug': 'lab-notebook',
        'kind': 'lab',
        'title': 'RAG Notebook',
        'subject': 'Follow a question through 64 documents',
        'cluster': 'rag',
        'secondaryClusters': [],
        'parent': 'nvidia-rag',
        'moonOrbitR': 0.086,
        'moonPhase': 3.39,
        'moonInc': 0.14,
        'summary': (
            'Follow a question through 64 documents. Inspect the ranking and check the cited rows behind a draft answer.'
        ),
        'href': 'browser-rag/notebook.html',
        'chapter': '06-evaluation-labels-before-scores',
        'notes': [1, 3, 6],
        'roleTag': 'v',
        'color': '#1d4996',
        'pigment': '#e0e9f8',
        'question': 'Trace one query across 64 filings from BM25+dense scores to cited spans.',
    },
    {
        'id': 'lab-inspector',
        'key': 'lab-inspector',
        'slug': 'lab-inspector',
        'kind': 'lab',
        'title': 'WebGPU PDF Lab',
        'subject': 'Find a passage in a PDF',
        'cluster': 'frontend',
        'secondaryClusters': ['rag'],
        'parent': 'nvidia-rag',
        'moonOrbitR': 0.090,
        'moonPhase': 4.96,
        'moonInc': -0.14,
        'summary': (
            'Open a PDF and select a search result to see the exact passage on the page. The document stays in the browser.'
        ),
        'href': 'browser-rag/inspector.html',
        'chapter': '04-preserve-evidence-before-embedding',
        'notes': [4, 5, 7],
        'roleTag': 'v',
        'color': '#155e4a',
        'pigment': '#dceee8',
        'question': 'Open a financial PDF locally and jump straight to the highlighted table cell.',
    },

    # 2 Education beacons (orbiting Sun in an outer celestial compass crown)
    {
        'id': 'edu-nu',
        'key': 'edu-nu',
        'slug': 'edu-nu',
        'kind': 'education',
        'title': 'Northwestern MSCS',
        'subject': 'Expected June 2028 · Evanston, IL',
        'cluster': 'research',
        'secondaryClusters': [],
        'parent': 'sun',
        'moonOrbitR': 1.21,
        'moonPhase': 0.95,
        'moonInc': 0.09,
        'summary': (
            'M.S. in Computer Science, expected June 2028. My projects cover language models, software design and systems.'
        ),
        'href': '#background',
        'chapter': None,
        'notes': [34, 37, 48],
        'roleTag': 'c',
        'color': '#334268',
        'pigment': '#e3e7f1',
        'question': 'Graduate computer science training grounded in production agent and systems engineering.',
    },
    {
        'id': 'edu-wku',
        'key': 'edu-wku',
        'slug': 'edu-wku',
        'kind': 'education',
        'title': 'Wenzhou-Kean BA Math',
        'subject': '2026 · Magna Cum Laude · CS minor',
        'cluster': 'research',
        'secondaryClusters': [],
        'parent': 'sun',
        'moonOrbitR': 1.21,
        'moonPhase': 4.09,
        'moonInc': -0.09,
        'summary': (
            'B.A. in Mathematical Sciences with a computer science minor, 2026. I studied data analytics and worked on visual question answering.'
        ),
        'href': '#background',
        'chapter': None,
        'notes': [46, 47],
        'roleTag': 'c',
        'color': '#002fa7',
        'pigment': '#dfe7fb',
        'question': 'Mathematical and statistical foundation behind calibrated evaluation and VQA audits.',
    },
]

ORBIT_ORDER = [
    'agent-continue',
    'weflow-harness',
    'spartina-studio',
    'artisk-agent-product',
    'financial-rag',
    'browser-rag-evidence-inspector',
    'osef-video-evidence',
    'llava-gi',
    'zebra-techdocs',
    'cs496-support-evidence-gate',
    'heterogeneous-systems',
    'qwen-tool-call-controller',
    'debate-engine',
    'newspulse-cs310',
    'wku-overseas-lead-qualification',
]

ARCHIVED = {
    'wku-ecommerce-agent': {
        'prev': 'wku-overseas-lead-qualification',
        'next': 'spartina-studio',
        'slug': 'wku-ecommerce-agent',
        'title': 'E-Commerce Agent Platform',
        'subject': 'Catalog contract & quantile backtest',
        'cluster': 'agents',
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'href': 'projects/wku-ecommerce-agent.html',
        'sketch': 'wku-ecommerce-agent.svg',
        'question': 'How do stockout zero-sales days distort a retail reorder forecast?',
        'summary': (
            'Defined a shared catalog search interface across support, inventory, and copywriting, '
            'audited nine duplicate product codes, and designed a P50 / P80 / P90 walk-forward backtest.'
        ),
    },
}

# Rich bidirectional conceptual edges connecting trinary stars, planets, satellites, and note chapter indices (1..51).
EDGES = [
    # 7 core trinary-star anchor edges
    {
        'from': 'star-agents',
        'to': 'agent-continue',
        'label': 'Trace a command from Windows to Linux',
        'notes': [21, 22, 23],
    },
    {
        'from': 'star-agents',
        'to': 'weflow-harness',
        'label': 'Check permissions before ranking messages',
        'notes': [11, 12, 13],
    },
    {
        'from': 'star-frontend',
        'to': 'spartina-studio',
        'label': 'Turn the case to see its raised rim',
        'notes': [7],
    },
    {
        'from': 'star-frontend',
        'to': 'nvidia-rag',
        'label': 'Highlight the original passage in a PDF',
        'notes': [2, 4, 5, 7],
    },
    {
        'from': 'star-evidence',
        'to': 'nvidia-rag',
        'label': 'Match a figure with its row and year',
        'notes': [1, 6, 9],
    },
    {
        'from': 'star-evidence',
        'to': 'osef-video',
        'label': 'Find the clip that supports a prediction',
        'notes': [43, 44, 45],
    },
    {
        'from': 'star-evidence',
        'to': 'forge-docs',
        'label': 'Check the device version against the manual',
        'notes': [34, 35, 37],
    },
    {
        'from': 'agent-continue',
        'to': 'weflow-harness',
        'label': 'Stop a request if access is missing',
        'notes': [22, 13, 23],
    },
    {
        'from': 'agent-continue',
        'to': 'forge-docs',
        'label': 'Find the first check that failed',
        'notes': [23, 35, 37],
    },
    {
        'from': 'agent-continue',
        'to': 'heterogeneous-systems',
        'label': 'Check whether the machine can serve the model',
        'notes': [21, 31, 33],
    },
    {
        'from': 'weflow-harness',
        'to': 'nvidia-rag',
        'label': 'Check which sources the reader can search',
        'notes': [11, 12, 3, 19],
    },
    {
        'from': 'weflow-harness',
        'to': 'heterogeneous-systems',
        'label': 'Check who is running a task and where',
        'notes': [14, 30, 33],
    },
    {
        'from': 'weflow-harness',
        'to': 'qwen-tool-call-controller',
        'label': 'Limit the tools an agent can choose',
        'notes': [13, 32],
    },
    {
        'from': 'weflow-harness',
        'to': 'lab-systems',
        'label': 'Change roles and compare search results',
        'notes': [11, 12, 19],
    },
    {
        'from': 'spartina-studio',
        'to': 'artisk-agent-product',
        'label': 'See what changes when the view changes',
        'notes': [7],
    },
    {
        'from': 'spartina-studio',
        'to': 'browser-rag-evidence-inspector',
        'label': 'Keep the view in sync with the selected item',
        'notes': [7, 2],
    },
    {
        'from': 'spartina-studio',
        'to': 'wku-overseas-lead-qualification',
        'label': 'Review a product before making a decision',
        'notes': [18],
    },
    {
        'from': 'artisk-agent-product',
        'to': 'nvidia-rag',
        'label': 'Check a citation before showing it',
        'notes': [5, 6],
    },
    {
        'from': 'nvidia-rag',
        'to': 'forge-docs',
        'label': 'Match the answer to the right source',
        'notes': [5, 9, 34, 35],
    },
    {
        'from': 'nvidia-rag',
        'to': 'browser-rag-evidence-inspector',
        'label': 'Discard replies from an earlier search',
        'notes': [2, 7],
    },
    {
        'from': 'nvidia-rag',
        'to': 'lab-inspector',
        'label': 'Highlight the exact text in the PDF',
        'notes': [4, 5, 7],
    },
    {
        'from': 'nvidia-rag',
        'to': 'lab-notebook',
        'label': 'Compare searches across 64 documents',
        'notes': [1, 3, 6],
    },
    {
        'from': 'nvidia-rag',
        'to': 'newspulse-cs310',
        'label': 'Use only information available at the time',
        'notes': [8, 9, 48, 49],
    },
    {
        'from': 'osef-video',
        'to': 'llava-gi',
        'label': 'Look for examples that appear in both datasets',
        'notes': [44, 46, 47],
    },
    {
        'from': 'osef-video',
        'to': 'debate-engine',
        'label': 'Change the scoring rule and compare rankings',
        'notes': [45, 41, 42],
    },
    {
        'from': 'osef-video',
        'to': 'nvidia-rag',
        'label': 'Find the source behind a claim',
        'notes': [43, 5, 6],
    },
    {
        'from': 'forge-docs',
        'to': 'cs496-support-evidence-gate',
        'label': 'Ask for the missing device details',
        'notes': [35, 37, 38],
    },
    {
        'from': 'forge-docs',
        'to': 'debate-engine',
        'label': 'Compare reviews without showing the authors',
        'notes': [36, 39, 41, 42],
    },
    {
        'from': 'cs496-support-evidence-gate',
        'to': 'qwen-tool-call-controller',
        'label': 'Check for missing facts before drafting',
        'notes': [37, 38, 13],
    },
    {
        'from': 'newspulse-cs310',
        'to': 'osef-video',
        'label': 'Keep test data separate from training data',
        'notes': [48, 49, 45],
    },
    {
        'from': 'edu-nu',
        'to': 'forge-docs',
        'label': 'Northwestern Forge practicum',
        'notes': [34, 35],
    },
    {
        'from': 'edu-nu',
        'to': 'cs496-support-evidence-gate',
        'label': 'Northwestern CS 496 systems',
        'notes': [37, 38],
    },
    {
        'from': 'edu-wku',
        'to': 'llava-gi',
        'label': 'Wenzhou-Kean medical VQA',
        'notes': [46, 47],
    },
    {
        'from': 'edu-wku',
        'to': 'wku-overseas-lead-qualification',
        'label': 'Wenzhou-Kean industry research',
        'notes': [18],
    },
]

# Curated 5-step career storylines guiding readers through Tony's interconnected systems.
STORYLINES = [
    {
        'id': 'story-cross-os',
        'shortTitle': 'Agent tools',
        'title': 'Cross-OS Agent Runtime',
        'cluster': 'agents',
        'color': '#002fa7',
        'caption': (
            'A command stalls. Which machine saw it, and did it have permission to run?'
        ),
        'steps': [
            {'id': 'star-agents', 'badge': '1', 'label': 'Agents', 'edgeLabel': 'How a command reaches a machine'},
            {'id': 'agent-continue', 'badge': '2', 'label': 'Trace a command', 'edgeLabel': 'Find the first failed check'},
            {'id': 'weflow-harness', 'badge': '3', 'label': 'Check access', 'edgeLabel': 'Pre-ranking permissions'},
            {'id': 'forge-docs', 'badge': '4', 'label': 'Find the manual', 'edgeLabel': 'Versioned manuals'},
            {'id': 'cs496-support-evidence-gate', 'badge': '5', 'label': 'Check the device', 'edgeLabel': 'ASK / STOP / CITE'},
        ],
    },
    {
        'id': 'story-grounded-rag',
        'shortTitle': 'Checking sources',
        'title': 'Cited Tables & Video Evidence',
        'cluster': 'rag',
        'color': '#1d4996',
        'caption': (
            'Follow a number back to a table, or a step back to a video clip.'
        ),
        'steps': [
            {'id': 'star-evidence', 'badge': '1', 'label': 'Evidence', 'edgeLabel': 'Grounded claims'},
            {'id': 'nvidia-rag', 'badge': '2', 'label': 'Find the row', 'edgeLabel': 'Keep years and figures together'},
            {'id': 'lab-notebook', 'badge': '3', 'label': 'Audit answers', 'edgeLabel': 'Compare how the results were ranked'},
            {'id': 'osef-video', 'badge': '4', 'label': 'Match a clip', 'edgeLabel': 'Combine evidence from overlapping clips'},
            {'id': 'debate-engine', 'badge': '5', 'label': 'Compare reviews', 'edgeLabel': 'Compare answers in different orders'},
        ],
    },
    {
        'id': 'story-3d-ui',
        'shortTitle': 'Interfaces',
        'title': '3D WebGL & Inspectable UI',
        'cluster': 'frontend',
        'color': '#155e4a',
        'caption': (
            'Turn a case, hand off a customer question, or follow a link to the exact line in a PDF.'
        ),
        'steps': [
            {'id': 'star-frontend', 'badge': '1', 'label': 'Interfaces', 'edgeLabel': 'Visual craft'},
            {'id': 'spartina-studio', 'badge': '2', 'label': 'Turn the case', 'edgeLabel': 'Camera-rim depth'},
            {'id': 'artisk-agent-product', 'badge': '3', 'label': 'Pass on context', 'edgeLabel': 'Shared case history'},
            {'id': 'browser-rag-evidence-inspector', 'badge': '4', 'label': 'Switch PDFs', 'edgeLabel': 'Cancel stale runs'},
            {'id': 'lab-inspector', 'badge': '5', 'label': 'Try the viewer', 'edgeLabel': 'Jump to the matching text'},
        ],
    },
    {
        'id': 'story-local-models',
        'shortTitle': 'Local models',
        'title': 'Local Models & Guardrails',
        'cluster': 'research',
        'color': '#9e3b28',
        'caption': (
            'Where can a model run when it’s too large for the graphics card?'
        ),
        'steps': [
            {'id': 'star-agents', 'badge': '1', 'label': 'Runtime', 'edgeLabel': 'Local hardware'},
            {'id': 'heterogeneous-systems', 'badge': '2', 'label': 'Fit a model', 'edgeLabel': '24 GB GPU + 250 GiB DDR5'},
            {'id': 'qwen-tool-call-controller', 'badge': '3', 'label': 'Check a tool call', 'edgeLabel': 'Compare seven fixed test cases'},
            {'id': 'llava-gi', 'badge': '4', 'label': 'Audit data splits', 'edgeLabel': 'Duplicate frame check'},
            {'id': 'newspulse-cs310', 'badge': '5', 'label': 'Test on later dates', 'edgeLabel': 'Train on earlier dates only'},
        ],
    },
]

# Maps each of the 6 handbook Parts to a 3D inclined asteroid belt & default cluster lens.
PART_BELTS = {
    'Reading financial reports': {
        'cluster': 'rag',
        'parent': 'nvidia-rag',
        'orbitR': 0.940,
        'inclination': -0.17,
        'ascNode': 3.5,
        'color': '#3b6659',
    },
    'Memory and permissions': {
        'cluster': 'agents',
        'parent': 'weflow-harness',
        'orbitR': 0.660,
        'inclination': -0.21,
        'ascNode': 1.3,
        'color': '#7c4d42',
    },
    'Browser and email agents': {
        'cluster': 'agents',
        'parent': 'agent-continue',
        'orbitR': 0.520,
        'inclination': 0.17,
        'ascNode': 0.3,
        'color': '#3b557d',
    },
    'Running models locally': {
        'cluster': 'agents',
        'parent': 'heterogeneous-systems',
        'orbitR': 0.800,
        'inclination': 0.24,
        'ascNode': 1.9,
        'color': '#4f566b',
    },
    'Support and review': {
        'cluster': 'rag',
        'parent': 'forge-docs',
        'orbitR': 1.205,
        'inclination': -0.14,
        'ascNode': 5.6,
        'color': '#4a5d8a',
    },
    'Video, data and writing': {
        'cluster': 'research',
        'parent': 'osef-video',
        'orbitR': 1.075,
        'inclination': 0.22,
        'ascNode': 4.8,
        'color': '#7a5e2f',
    },
}


def load_sky_index(path: Path = SKY_INDEX_PATH) -> list[dict]:
    raw = path.read_text(encoding='utf8')
    _, body = raw.split(' = ', 1)
    return json.loads(body.strip().rstrip(';'))


def build_universe(notes: list[dict] | None = None) -> dict:
    notes = notes if notes is not None else load_sky_index()
    chapter_to_index = {
        n['url'].removesuffix('.html'): idx
        for idx, n in enumerate(notes, start=1)
    }

    trinary_stars = []
    for st in TRINARY_STARS:
        item = dict(st)
        for note_idx in item.get('notes', []):
            if not (1 <= note_idx <= len(notes)):
                raise ValueError(f'Invalid note index {note_idx} in trinary star {item["id"]}')
        trinary_stars.append(item)

    planets = []
    for p in PLANETS:
        item = dict(p)
        ch = item.get('chapter')
        if ch and ch not in chapter_to_index:
            raise ValueError(f'Unknown flagship chapter {ch!r} for {item["key"]}')
        item['chapterIndex'] = chapter_to_index[ch] if ch else None
        planets.append(item)

    satellites = []
    for s in SATELLITES:
        item = dict(s)
        ch = item.get('chapter')
        if ch and ch not in chapter_to_index:
            raise ValueError(f'Unknown satellite chapter {ch!r} for {item["slug"]}')
        item['chapterIndex'] = chapter_to_index[ch] if ch else None
        satellites.append(item)

    key_to_slug = {st['id']: st['slug'] for st in trinary_stars}
    for p in planets:
        key_to_slug[p['key']] = p['slug']
    for s in satellites:
        key_to_slug[s['slug']] = s['slug']

    valid_ids = (
        {p['key'] for p in planets}
        | {s['slug'] for s in satellites}
        | {st['id'] for st in trinary_stars}
        | {'sun'}
    )
    enriched_edges = []
    for edge in EDGES:
        if edge['from'] not in valid_ids or edge['to'] not in valid_ids:
            raise ValueError(f'Invalid edge endpoint: {edge}')
        for note_idx in edge.get('notes', []):
            if not (1 <= note_idx <= len(notes)):
                raise ValueError(f'Invalid note index {note_idx} in edge {edge}')
        enriched_edges.append({
            'from': edge['from'],
            'to': edge['to'],
            'fromSlug': key_to_slug.get(edge['from'], edge['from']),
            'toSlug': key_to_slug.get(edge['to'], edge['to']),
            'label': edge['label'],
            'notes': list(edge.get('notes', [])),
        })

    step_keys = {'id', 'badge', 'label', 'edgeLabel'}
    storylines = []
    for story in STORYLINES:
        item = dict(story)
        validated_steps = []
        for idx, step in enumerate(item.get('steps', []), start=1):
            if set(step.keys()) != step_keys:
                raise ValueError(f'Storyline {item["id"]} step {idx} keys mismatch: {step}')
            if step['id'] not in valid_ids:
                raise ValueError(f'Invalid storyline step id {step["id"]!r} in {item["id"]}')
            validated_steps.append({
                'id': step['id'],
                'badge': step['badge'],
                'label': step['label'],
                'edgeLabel': step['edgeLabel'],
            })
        item['steps'] = validated_steps
        storylines.append(item)

    # Verify orbitOrder covers exactly the 15 active projects (6 flagships + 9 project satellites).
    active_slugs = {p['slug'] for p in planets} | {
        s['slug'] for s in satellites if s['kind'] == 'satellite'
    }
    if set(ORBIT_ORDER) != active_slugs or len(ORBIT_ORDER) != 15:
        raise ValueError(f'orbitOrder mismatch: expected {sorted(active_slugs)}, got {ORBIT_ORDER}')

    return {
        'version': 2,
        'bookBase': BOOK_BASE,
        'counts': {
            'trinaryStars': len(trinary_stars),
            'storylines': len(storylines),
            'planets': len(planets),
            'satellites': len(satellites),
            'activeProjects': len(ORBIT_ORDER),
            'totalProjects': len(ORBIT_ORDER) + len(ARCHIVED),
            'labs': sum(1 for s in satellites if s['kind'] == 'lab'),
            'education': sum(1 for s in satellites if s['kind'] == 'education'),
            'notes': len(notes),
            'edges': len(enriched_edges),
        },
        'sun': SUN,
        'trinaryStars': trinary_stars,
        'storylines': storylines,
        'clusters': CLUSTERS,
        'partBelts': PART_BELTS,
        'planets': planets,
        'satellites': satellites,
        'orbitOrder': list(ORBIT_ORDER),
        'archived': ARCHIVED,
        'edges': enriched_edges,
    }


def render_js(universe: dict) -> str:
    payload = 'window.knowledgeUniverse = ' + json.dumps(
        universe, ensure_ascii=False, indent=1
    ) + ';\n'
    for bad in FORBIDDEN_SUBSTRINGS:
        if bad in payload:
            raise ValueError(f'Forbidden substring {bad!r} found in generated universe-graph.js')
    return payload


def write_universe_graph(
    sky_index_path: Path = SKY_INDEX_PATH,
    output_path: Path = UNIVERSE_GRAPH_PATH,
) -> dict:
    notes = load_sky_index(sky_index_path)
    universe = build_universe(notes)
    js_text = render_js(universe)
    output_path.write_text(js_text, encoding='utf8', newline='\n')
    return universe


if __name__ == '__main__':
    result = write_universe_graph()
    c = result['counts']
    print(
        f'Wrote {UNIVERSE_GRAPH_PATH.name}: '
        f'{c["trinaryStars"]} trinary stars, {c["storylines"]} storylines, '
        f'{c["planets"]} planets, {c["satellites"]} satellites '
        f'({c["activeProjects"]} active / {c["totalProjects"]} total projects, '
        f'{c["labs"]} labs, {c["education"]} education), '
        f'{c["notes"]} notes, {c["edges"]} conceptual edges.'
    )
