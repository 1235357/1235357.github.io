"""Build showcase/universe-graph.js from curated portfolio facts and sky-index.js."""
from __future__ import annotations

import base64
import json
import math
from pathlib import Path

from project_paths import WEFLOW_CHATS_URL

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

SUN = {'id': 'sun',
 'key': 'sun',
 'slug': 'sun',
 'kind': 'sun',
 'title': 'Zhentong (Tony) Ye',
 'subject': 'AI agent engineering',
 'summary': 'I build AI agents. Follow a tool call (α), a handoff (β) or a search for evidence (γ).',
 'href': '#background',
 'color': '#7d5612',
 'pigment': '#f5e7c6',
 'cues': {'c': 'A useful agent needs access to the right information and a way to act on it.',
          'e': 'A customer asks a simple question. Two rooms mention the order, but only one is public.',
          'd': 'Check which sources the agent can use before it ranks messages or suggests a reply.',
          'v': 'Switch readers in WeFlow to see how permissions change the answer.'}}

TRINARY_STARS = [{'id': 'star-agents',
  'key': 'star-agents',
  'slug': 'star-agents',
  'kind': 'star',
  'symbol': 'α',
  'shortLabel': 'α · Tools',
  'title': 'Star α · Tools',
  'subject': 'What can the agent do?',
  'cluster': 'agents',
  'secondaryClusters': [],
  'color': '#002fa7',
  'pigment': '#dce6fa',
  'labelInk': '#00227a',
  'href': '#agent-continue',
  'orbitRole': 'inner-a',
  'mass': 0.36,
  'notes': [13, 21, 22, 23, 25, 28, 32],
  'summary': 'Trace a command across machines. A running service can still turn away a tool call.',
  'cues': {'c': 'The call has left the browser. Where did it stop?',
           'e': 'A paused bridge can report its health while refusing work.',
           'd': 'Inspect the tool result before trying again.',
           'v': 'Compare a rejected key with a paused bridge.'}},
 {'id': 'star-frontend',
  'key': 'star-frontend',
  'slug': 'star-frontend',
  'kind': 'star',
  'symbol': 'β',
  'shortLabel': 'β · Handoffs',
  'title': 'Star β · Handoffs',
  'subject': 'When should a person take over?',
  'cluster': 'frontend',
  'secondaryClusters': [],
  'color': '#155e4a',
  'pigment': '#d7ebe4',
  'labelInk': '#0f4738',
  'href': '#forge-docs',
  'orbitRole': 'inner-b',
  'mass': 0.34,
  'notes': [5, 7, 18, 35, 37, 39, 40],
  'summary': 'See which details an agent carries forward when it asks a specialist for help.',
  'cues': {'c': 'A technician needs a fix. The guide assumes a different software version.',
           'e': 'The support agent can ask for that version before drafting a reply.',
           'd': 'Hand off the missing information with the question.',
           'v': 'Compare the device in the support prototype with the two manuals.'}},
 {'id': 'star-evidence',
  'key': 'star-evidence',
  'slug': 'star-evidence',
  'kind': 'star',
  'symbol': 'γ',
  'shortLabel': 'γ · Context',
  'title': 'Star γ · Context',
  'subject': 'Which sources can the agent use?',
  'cluster': 'rag',
  'secondaryClusters': ['research'],
  'color': '#8c5a18',
  'pigment': '#f6ead0',
  'labelInk': '#66400d',
  'href': '#weflow-harness',
  'orbitRole': 'outer-c',
  'mass': 0.3,
  'notes': [1, 3, 4, 6, 9, 11, 12, 19],
  'summary': 'Check access before searching a chat, then follow the evidence behind an answer.',
  'cues': {'c': 'Two messages give different dates for the same order.',
           'e': 'One is a training date that the customer cannot see.',
           'd': 'Keep useful context attached to its source.',
           'v': 'Try the same search as two people in WeFlow.'}}]

CLUSTERS = {'all': {'label': 'All orbits', 'color': '#002fa7', 'yaw': -0.24, 'pitch': 0.62},
 'agents': {'label': 'Tool use', 'color': '#002fa7', 'yaw': -0.58, 'pitch': 0.56},
 'frontend': {'label': 'Human handoff', 'color': '#155e4a', 'yaw': 0.34, 'pitch': 0.52},
 'rag': {'label': 'Context', 'color': '#334268', 'yaw': 0.85, 'pitch': 0.64},
 'research': {'label': 'Agent evaluation', 'color': '#7d5612', 'yaw': -1.02, 'pitch': 0.6}}

PLANETS = [{'key': 'agent-continue',
  'id': 'agent-continue',
  'slug': 'agent-continue',
  'kind': 'planet',
  'title': 'Agent Continue',
  'subject': 'Agent runtime',
  'cluster': 'agents',
  'secondaryClusters': ['frontend'],
  'color': '#002fa7',
  'pigment': '#dce6fa',
  'labelInk': '#00227a',
  'chapter': 'blog-ac-03-l1-l6-recovery',
  'notes': [21, 22, 23, 24, 25, 26, 27],
  'orbitR': 0.45,
  'inclination': 0.13,
  'ascNode': 0.2,
  'phase': 0.35,
  'radius': 0.056,
  'tilt': 0.26,
  'href': 'projects/agent-continue.html',
  'sketch': 'agent-continue.svg',
  'repoUrl': 'https://github.com/Spartina-Technology/agent-continue/releases',
  'question': 'Why did the command stop?',
  'summary': 'I built a browser extension, a Windows bridge and a scheduler with coding agents. '
             'The bridge can answer a health check while a pause blocks the command.',
  'cues': {'c': 'The browser says connected, but Linux never sees the command.',
           'e': 'Windows can return a report with HTTP 200 even when a paused tool request receives 423.',
           'd': 'Read the result of the operation itself before retrying.',
           'v': 'The local bridge can answer /readyz with 200 and reject the extension key with 403.'}},
 {'key': 'weflow-harness',
  'id': 'weflow-harness',
  'slug': 'weflow-harness',
  'kind': 'planet',
  'title': 'WeFlow-Harness',
  'subject': 'Memory and access',
  'cluster': 'rag',
  'secondaryClusters': ['agents'],
  'color': '#9e3b28',
  'pigment': '#f3ded9',
  'labelInk': '#7a2919',
  'chapter': 'blog-weflow-02-rbac-ledger',
  'notes': [11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
  'orbitR': 0.59,
  'inclination': -0.15,
  'ascNode': 1.25,
  'phase': 2.75,
  'radius': 0.058,
  'tilt': -0.34,
  'href': 'projects/weflow-harness.html',
  'sketch': 'weflow-harness.svg',
  'liveUrl': 'https://1235357.github.io/weflow-harness/lab/index.html?stage=chats#stage-switcher',
  'liveLabel': 'Switch chats in WeFlow',
  'repoUrl': 'https://github.com/1235357/weflow-harness',
  'question': 'Who can see the shipping date?',
  'summary': 'I worked on search permissions. Compare the customer’s shipping estimate with the date Packaging proposed.',
  'cues': {'c': 'A customer asks when an order will ship.',
           'e': 'Packaging suggests Thursday. Training mentions Tuesday in a private chat.',
           'd': 'A team can see a proposed date before anyone approves it.',
           'v': 'The lab searches sample messages. The Python case shows how a 40-match limit can hide a '
                'public notice.'}},
 {'orbitR': 0.73,
  'inclination': 0.17,
  'ascNode': 2.35,
  'phase': 5.15,
  'radius': 0.06,
  'tilt': 0.22,
  'labelInk': '#155e4a',
  'id': 'qwen-tool-call-controller',
  'key': 'qwen-tool-call-controller',
  'slug': 'qwen-tool-call-controller',
  'title': 'Qwen Tool Controller',
  'subject': 'Tool evaluation',
  'notes': [30, 13, 32],
  'chapter': 'qwen-serving-cutover',
  'chapterFragment': '#worked-trace-frozen-qwen25-3b-0-7-7-7',
  'color': '#155e4a',
  'pigment': '#dceee8',
  'secondaryClusters': ['research'],
  'href': 'projects/qwen-tool-call-controller.html',
  'sketch': 'qwen-tool-call-controller.svg',
  'question': 'How can every tool run and the answer still be wrong?',
  'summary': 'My Python controller checked a model’s proposed tool calls. It passed all seven fixed '
             'tasks, but new tasks exposed planning errors.',
  'kind': 'planet',
  'cues': {'c': 'Imagine an order for three books. How often should the agent subtract the cost of printing one?',
           'e': 'Qwen applied a per-item cost only once per row. Every tool ran successfully.',
           'd': 'One item hides the error. Three items expose it.',
           'v': 'With tools, seven of seven original tasks passed. On ten more tasks, three answers were wrong.'},
  'cluster': 'agents'},
 {'key': 'nvidia-rag',
  'id': 'nvidia-rag',
  'slug': 'financial-rag',
  'kind': 'planet',
  'title': 'Financial RAG',
  'subject': 'Grounded answers',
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
  'liveLabel': 'Inspect a PDF',
  'repoUrl': 'https://github.com/1235357/nvidia-financial-rag',
  'question': 'How much of each dollar came from Compute?',
  'summary': 'A search can find the right table and return the wrong year. I built a retrieval service '
             'and a PDF viewer to trace a figure back to its column.',
  'cues': {'c': 'Two years of sales share the same row.',
           'e': 'Missing one division row shifts a computed revenue share from 75.84% to a misleading '
                '83.69%.',
           'd': 'Keep the year with the amount. Check that every division is in the total.',
           'v': 'Switch to FY2024. Compute earned $6,530 million out of $9,410 million, or 69.39%.'}},
 {'orbitR': 1.01,
  'inclination': 0.16,
  'ascNode': 4.55,
  'phase': 3.67,
  'radius': 0.06,
  'tilt': 0.25,
  'labelInk': '#68460d',
  'id': 'agent-review',
  'key': 'agent-review',
  'slug': 'debate-engine',
  'title': 'DebateEngine',
  'subject': 'Multi-agent review',
  'notes': [39, 40, 41, 42],
  'chapter': 'blog-debate-engine-02-quorum-and-partial-review',
  'color': '#7d5612',
  'pigment': '#f5e7c6',
  'secondaryClusters': ['frontend', 'agents'],
  'href': 'projects/debate-engine.html',
  'sketch': 'debate-engine.svg',
  'question': 'What if the judge can read only one proposal?',
  'summary': 'I co-authored DebateEngine to keep disagreements visible. In a separate app, '
             'ReviewReceipt, I hid the authors’ names and reversed the answer order for the second reader.',
  'kind': 'planet',
  'liveUrl': 'https://1235357.github.io/debate-engine/',
  'liveLabel': 'Try three replies',
  'repoUrl': 'https://github.com/1235357/debate-engine',
  'cues': {'c': 'Three agents have a chance to object.',
           'e': 'One of two replies cannot be read. Only one proposal reaches the judge.',
           'd': 'Count replies and usable proposals separately.',
           'v': 'Run the demo with an unreadable reply, then a timeout.'},
  'cluster': 'research'},
 {'key': 'forge-docs',
  'id': 'forge-docs',
  'slug': 'zebra-techdocs',
  'kind': 'planet',
  'title': 'Forge × Zebra',
  'subject': 'Support handoff',
  'cluster': 'frontend',
  'secondaryClusters': ['rag'],
  'color': '#334268',
  'pigment': '#e1e5f0',
  'labelInk': '#232e4a',
  'chapter': 'blog-zebra-02-versioned-triage',
  'notes': [34, 35, 36],
  'orbitR': 1.14,
  'inclination': -0.12,
  'ascNode': 5.6,
  'phase': 6.07,
  'radius': 0.058,
  'tilt': -0.21,
  'href': 'projects/zebra-techdocs.html',
  'sketch': 'zebra-techdocs.svg',
  'liveUrl': 'https://1235357.github.io/zebra-public-site-archive/',
  'liveLabel': 'Browse support cases',
  'repoUrl': 'https://github.com/1235357/zebra-public-site-archive',
  'question': 'Can this scanner read the words on a label?',
  'summary': 'Our team checked 54 support cases. I built a separate agent prototype that asks for the '
             'device version before suggesting a fix.',
  'cues': {'c': 'A developer cited the 11.2 guide but left out the scanner’s software version.',
           'e': 'Both tables list photo capture. Only the 15.0 table lists a separate setting for '
                'reading text.',
           'd': 'Ask for the installed DataWedge build and check its release notes before suggesting a '
                'setting.',
           'v': 'The Dec 26 audit covered 682 forum threads. A separate scan found 3,887 raw conflict '
                'markers on 104 TechDocs pages.'}}]

SATELLITES = [{'id': 'grass',
  'key': 'grass',
  'slug': 'grass',
  'kind': 'satellite',
  'title': 'Grass',
  'subject': 'Did my reply go through?',
  'cluster': 'agents',
  'secondaryClusters': ['frontend'],
  'parent': 'agent-continue',
  'moonOrbitR': 0.086,
  'moonPhase': 2.4,
  'moonInc': 0.16,
  'summary': 'Grass is a WeChat team agent in private beta. In this simulated exchange, a reply times out. '
             'Change the receipt to see what the agent can safely tell the team.',
  'href': 'projects/grass.html',
  'sketch': 'grass.svg',
  'chapter': 'blog-weflow-05-evidence-and-completion',
  'notes': [15, 25],
  'roleTag': 'e',
  'color': '#155e4a',
  'pigment': '#dceee8',
  'question': 'Does this receipt belong to the reply we tried to send?',
  'cues': {'c': 'The connection drops while Grass is answering a teammate.',
           'e': 'Grass asks about r1. The gateway says it sent r2.',
           'd': 'Check which reply the status belongs to before deciding whether to try again.',
           'v': 'Switch the receipt to r1. The gateway records a send. We still do not know who read it.'}},
 {'id': 'artisk-agent-product',
  'key': 'artisk-agent-product',
  'slug': 'artisk-agent-product',
  'kind': 'satellite',
  'title': 'Artisk Inc.',
  'subject': 'Share a case between specialists',
  'cluster': 'frontend',
  'secondaryClusters': ['agents'],
  'parent': 'agent-review',
  'moonOrbitR': 0.082,
  'moonPhase': 0.45,
  'moonInc': 0.16,
  'summary': 'When a customer question moves between specialists, what should travel with it? My work at '
             'Artisk connected four views so the next person could pick up the thread.',
  'href': 'projects/artisk-agent-product.html',
  'sketch': 'artisk-agent-product.svg',
  'chapter': None,
  'notes': [5, 7],
  'roleTag': 'd',
  'color': '#155e4a',
  'pigment': '#dceee8',
  'question': 'How do four specialists share one case without making the customer repeat themselves?'},
 {'id': 'heterogeneous-systems',
  'key': 'heterogeneous-systems',
  'slug': 'heterogeneous-systems',
  'kind': 'satellite',
  'title': 'Heterogeneous 125B MoE',
  'subject': 'Fit a model on limited hardware',
  'cluster': 'agents',
  'secondaryClusters': [],
  'parent': 'qwen-tool-call-controller',
  'moonOrbitR': 0.084,
  'moonPhase': 0.35,
  'moonInc': 0.16,
  'summary': 'The graphics card has 24 GiB of memory. See which parts of a 125B model can stay there and '
             'which have to move to system memory.',
  'href': 'projects/heterogeneous-systems.html',
  'sketch': 'heterogeneous-systems.svg',
  'chapter': 'blog-strata-01-moe-offload',
  'notes': [28, 29, 30, 31, 32, 33],
  'roleTag': 'd',
  'color': '#9e3b28',
  'pigment': '#f4e2de',
  'question': 'What has to move when a model is too large for one graphics card?'},
 {'id': 'browser-rag-evidence-inspector',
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
  'summary': 'Open another PDF while a search runs. I used document and query IDs to discard a late '
             'reply before it could highlight the wrong file.',
  'href': 'projects/browser-rag-evidence-inspector.html',
  'sketch': 'browser-rag-evidence-inspector.svg',
  'chapter': '07-operational-receipts',
  'notes': [7, 2],
  'roleTag': 'e',
  'color': '#1d4996',
  'pigment': '#e0e9f8',
  'question': 'You switch PDFs while a search is running: how does the UI keep old highlights off the '
              'new page?'},
 {'id': 'cs496-support-evidence-gate',
  'key': 'cs496-support-evidence-gate',
  'slug': 'cs496-support-evidence-gate',
  'kind': 'satellite',
  'title': 'CS 496 Evidence Gate',
  'subject': 'Check a device before giving advice',
  'cluster': 'rag',
  'secondaryClusters': ['agents'],
  'parent': 'forge-docs',
  'moonOrbitR': 0.08,
  'moonPhase': 0.8,
  'moonInc': 0.16,
  'summary': 'My course prototype checks the device, operating system and memory first. A missing detail '
             'prompts a question. A mismatch stops the recommendation.',
  'href': 'projects/cs496-support-evidence-gate.html',
  'sketch': 'cs496-support-evidence-gate.svg',
  'chapter': 'blog-cs496-evidence-agent',
  'notes': [37, 38],
  'roleTag': 'd',
  'color': '#334268',
  'pigment': '#e3e7f1',
  'question': 'Should a support agent guess when the OS build is missing or ask before drafting a fix?'},
 {'id': 'wku-overseas-lead-qualification',
  'key': 'wku-overseas-lead-qualification',
  'slug': 'wku-overseas-lead-qualification',
  'kind': 'satellite',
  'title': 'Overseas Lead Scorecard',
  'subject': 'Compare potential buyers',
  'cluster': 'frontend',
  'secondaryClusters': ['agents'],
  'parent': 'forge-docs',
  'moonOrbitR': 0.084,
  'moonPhase': 3.59,
  'moonInc': -0.16,
  'summary': 'I designed a prototype scorecard that separates product fit from contact quality. A person '
             'reviews each candidate before outreach.',
  'href': 'projects/wku-overseas-lead-qualification.html',
  'sketch': 'wku-overseas-lead-qualification.svg',
  'chapter': 'blog-weflow-08-qualify-one-record',
  'notes': [18],
  'roleTag': 'c',
  'color': '#155e4a',
  'pigment': '#dceee8',
  'question': 'How do you keep a strong buyer match from being buried by one outdated email address?'},
 {'id': 'lab-systems',
  'key': 'lab-systems',
  'slug': 'lab-systems',
  'kind': 'lab',
  'title': 'Systems Lab',
  'subject': 'Switch roles and compare results',
  'cluster': 'rag',
  'secondaryClusters': ['agents'],
  'parent': 'weflow-harness',
  'moonOrbitR': 0.082,
  'moonPhase': 4.54,
  'moonInc': 0.16,
  'summary': 'Change the reader’s role and compare the search results. Which conversations can enter the '
             'ranking at all?',
  'href': 'browser-rag/systems-lab.html',
  'chapter': 'blog-weflow-02-rbac-ledger',
  'notes': [11, 12, 19],
  'roleTag': 'v',
  'color': '#002fa7',
  'pigment': '#dfe7fb',
  'question': 'Switch roles in the browser: do private chats vanish before ranking starts?'},
 {'id': 'lab-notebook',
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
  'summary': 'Follow a question through 64 documents. Inspect the ranking and check the cited rows '
             'behind a draft answer.',
  'href': 'browser-rag/notebook.html',
  'chapter': '06-evaluation-labels-before-scores',
  'notes': [1, 3, 6],
  'roleTag': 'v',
  'color': '#1d4996',
  'pigment': '#e0e9f8',
  'question': 'Trace one query across 64 filings from BM25+dense scores to cited spans.'},
 {'id': 'lab-inspector',
  'key': 'lab-inspector',
  'slug': 'lab-inspector',
  'kind': 'lab',
  'title': 'WebGPU PDF Lab',
  'subject': 'Find a passage in a PDF',
  'cluster': 'frontend',
  'secondaryClusters': ['rag'],
  'parent': 'nvidia-rag',
  'moonOrbitR': 0.09,
  'moonPhase': 4.96,
  'moonInc': -0.14,
  'summary': 'Open a PDF and select a search result to see the exact passage on the page. The document '
             'stays in the browser.',
  'href': 'browser-rag/inspector.html',
  'chapter': '04-preserve-evidence-before-embedding',
  'notes': [4, 5, 7],
  'roleTag': 'v',
  'color': '#155e4a',
  'pigment': '#dceee8',
  'question': 'Open a financial PDF locally and jump straight to the highlighted table cell.'},
 {'id': 'edu-nu',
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
  'summary': 'M.S. in Computer Science, expected June 2028. My projects cover language models, software '
             'design and systems.',
  'href': '#background',
  'chapter': None,
  'notes': [34, 37],
  'roleTag': 'c',
  'color': '#334268',
  'pigment': '#e3e7f1',
  'question': 'Graduate computer science training grounded in production agent and systems engineering.'},
 {'id': 'edu-wku',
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
  'summary': 'B.A. in Mathematical Sciences with a computer science minor, 2026. I studied data '
             'analytics and worked on visual question answering.',
  'href': '#background',
  'chapter': None,
  'notes': [18],
  'roleTag': 'c',
  'color': '#002fa7',
  'pigment': '#dfe7fb',
  'question': 'Mathematical and statistical foundation behind calibrated evaluation and VQA audits.'}]

ORBIT_ORDER = ['agent-continue', 'grass', 'qwen-tool-call-controller', 'heterogeneous-systems', 'weflow-harness',
 'financial-rag', 'browser-rag-evidence-inspector', 'zebra-techdocs', 'cs496-support-evidence-gate',
 'artisk-agent-product', 'debate-engine', 'wku-overseas-lead-qualification']

ARCHIVED = {'spartina-studio': {'prev': 'artisk-agent-product',
                     'next': 'weflow-harness',
                     'slug': 'spartina-studio',
                     'href': 'projects/spartina-studio.html',
                     'title': 'Spartina Studio',
                     'summary': 'I worked on lighting, shadows and '
                                'camera rims. Turn the case to see how the reflection changes.',
                     'sketch': 'spartina-studio.svg',
                     'subject': 'Preview a phone case in 3D',
                     'color': '#155e4a',
                     'pigment': '#d7ebe4',
                     'cluster': 'frontend',
                     'question': 'How can shoppers inspect raised camera rims, edge curves, and surface '
                                 'glare before ordering?'},
 'osef-video-evidence': {'prev': 'financial-rag',
                         'next': 'debate-engine',
                         'slug': 'osef-video-evidence',
                         'href': 'projects/osef-video-evidence.html',
                         'title': 'OSEF · arXiv v3',
                         'summary': 'In my first-author study, the same video predictions changed rank '
                                    'when we scored them against unrounded annotations.',
                         'sketch': 'osef-video-evidence.svg',
                         'subject': 'Find the clip behind a prediction',
                         'color': '#7d5612',
                         'pigment': '#efe3ca',
                         'cluster': 'research',
                         'question': 'Can a planner find one video segment that supports the full sequence of steps?'},
 'llava-gi': {'prev': 'financial-rag',
              'next': 'qwen-tool-call-controller',
              'slug': 'llava-gi',
              'href': 'projects/llava-gi.html',
              'title': 'LLaVA-GI Medical VQA',
              'summary': 'I checked whether the same frame appeared in both training and validation data '
                         'and helped evaluate the model. My teammate hosts the code and weights.',
              'sketch': 'llava-gi.svg',
              'subject': 'Look for repeated images',
              'color': '#7d5612',
              'pigment': '#f1e6d0',
              'cluster': 'research',
              'question': 'What happens to medical VQA scores when the same endoscopy frame appears in '
                          'both train and validation?'},
 'newspulse-cs310': {'prev': 'debate-engine',
                     'next': 'financial-rag',
                     'slug': 'newspulse-cs310',
                     'href': 'projects/newspulse-cs310.html',
                     'title': 'NewsPulse (CS 310)',
                     'summary': 'For our team’s forecasting project, I trained on earlier dates only and '
                                'compared each prediction with a simple baseline that always predicted a '
                                'rise.',
                     'sketch': 'newspulse-cs310.svg',
                     'subject': 'Test a forecast against later data',
                     'color': '#1d4996',
                     'pigment': '#e0e9f8',
                     'cluster': 'rag',
                     'question': 'How do you backtest market news sentiment without letting after-close '
                                 'headlines peek into the future?'},
 'wku-ecommerce-agent': {'prev': 'wku-overseas-lead-qualification',
                         'next': 'weflow-harness',
                         'slug': 'wku-ecommerce-agent',
                         'href': 'projects/wku-ecommerce-agent.html',
                         'title': 'E-Commerce Agent Platform',
                         'summary': 'Defined a shared catalog search interface across support, '
                                    'inventory, and copywriting, audited nine duplicate product codes, '
                                    'and designed a P50 / P80 / P90 walk-forward backtest.',
                         'sketch': 'wku-ecommerce-agent.svg',
                         'subject': 'Catalog contract & quantile backtest',
                         'color': '#7d5612',
                         'pigment': '#efe3ca',
                         'cluster': 'agents',
                         'question': 'How do stockout zero-sales days distort a retail reorder '
                                     'forecast?'}}

EDGES = [{'from': 'star-agents', 'to': 'agent-continue', 'label': 'Tool execution', 'notes': [21, 23]},
 {'from': 'agent-continue', 'to': 'grass', 'label': 'Recover a missing reply', 'notes': [15, 25]},
 {'from': 'grass', 'to': 'weflow-harness', 'label': 'Check the conversation', 'notes': [12, 17]},
 {'from': 'star-agents', 'to': 'qwen-tool-call-controller', 'label': 'Check the calculation', 'notes': [30]},
 {'from': 'star-frontend', 'to': 'forge-docs', 'label': 'Escalate a support question', 'notes': [34, 35]},
 {'from': 'star-frontend', 'to': 'artisk-agent-product', 'label': 'Hand off a case', 'notes': [5, 7]},
 {'from': 'star-frontend', 'to': 'agent-review', 'label': 'Preserve objections', 'notes': [39, 40]},
 {'from': 'star-evidence', 'to': 'weflow-harness', 'label': 'Choose accessible chats', 'notes': [11, 12]},
 {'from': 'star-evidence', 'to': 'nvidia-rag', 'label': 'Verify a figure', 'notes': [4, 9]},
 {'from': 'agent-continue',
  'to': 'qwen-tool-call-controller',
  'label': 'Validate before dispatch',
  'notes': [13, 23]},
 {'from': 'agent-continue', 'to': 'weflow-harness', 'label': 'Check permissions', 'notes': [12, 22]},
 {'from': 'agent-continue',
  'to': 'heterogeneous-systems',
  'label': 'Recover from a timeout',
  'notes': [23, 30]},
 {'from': 'weflow-harness', 'to': 'nvidia-rag', 'label': 'Find the right source', 'notes': [3, 19]},
 {'from': 'weflow-harness', 'to': 'lab-systems', 'label': 'Switch readers', 'notes': [11, 12]},
 {'from': 'weflow-harness',
  'to': 'wku-overseas-lead-qualification',
  'label': 'Look up the right account',
  'notes': [18]},
 {'from': 'qwen-tool-call-controller',
  'to': 'heterogeneous-systems',
  'label': 'Choose a local model',
  'notes': [28, 32]},
 {'from': 'qwen-tool-call-controller',
  'to': 'agent-review',
  'label': 'Evaluate model output',
  'notes': [13, 39]},
 {'from': 'qwen-tool-call-controller',
  'to': 'cs496-support-evidence-gate',
  'label': 'Check prerequisites',
  'notes': [13, 37]},
 {'from': 'nvidia-rag', 'to': 'lab-notebook', 'label': 'Inspect ranking', 'notes': [3, 6]},
 {'from': 'nvidia-rag',
  'to': 'browser-rag-evidence-inspector',
  'label': 'Attach a page citation',
  'notes': [2, 4, 7]},
 {'from': 'browser-rag-evidence-inspector',
  'to': 'lab-inspector',
  'label': 'Highlight the source',
  'notes': [4]},
 {'from': 'nvidia-rag', 'to': 'lab-inspector', 'label': 'Inspect the original PDF', 'notes': [7]},
 {'from': 'nvidia-rag', 'to': 'forge-docs', 'label': 'Check whether evidence applies', 'notes': [9, 35]},
 {'from': 'forge-docs',
  'to': 'cs496-support-evidence-gate',
  'label': 'Ask for a missing version',
  'notes': [35, 37]},
 {'from': 'forge-docs', 'to': 'agent-review', 'label': 'Review support advice', 'notes': [36, 39]},
 {'from': 'cs496-support-evidence-gate',
  'to': 'artisk-agent-product',
  'label': 'Preserve a missing detail',
  'notes': [7, 38]},
 {'from': 'artisk-agent-product',
  'to': 'agent-review',
  'label': 'Keep reviewer context',
  'notes': [7, 41]},
 {'from': 'agent-review',
  'to': 'wku-overseas-lead-qualification',
  'label': 'Read before approval',
  'notes': [18, 41]},
 {'from': 'wku-overseas-lead-qualification',
  'to': 'agent-continue',
  'label': 'Check before acting',
  'notes': [18, 25]},
 {'from': 'heterogeneous-systems',
  'to': 'weflow-harness',
  'label': 'Local context limits',
  'notes': [17, 32]},
 {'from': 'cs496-support-evidence-gate',
  'to': 'agent-review',
  'label': 'Check a verdict',
  'notes': [38, 40]},
 {'from': 'weflow-harness',
  'to': 'artisk-agent-product',
  'label': 'Share the right context',
  'notes': [17, 7]},
 {'from': 'agent-review', 'to': 'agent-continue', 'label': 'Inspect a missing reply', 'notes': [40, 23]}]

STORYLINES = [{'id': 'story-cross-os',
  'shortTitle': 'Tool use',
  'title': 'Run an agent tool',
  'cluster': 'agents',
  'color': '#002fa7',
  'caption': 'Where did the agent’s command stop?',
  'steps': [{'id': 'star-agents',
             'badge': '1',
             'label': 'Tool use',
             'edgeLabel': 'An agent proposes a tool call. Who decides whether it can run?'},
            {'id': 'qwen-tool-call-controller',
             'badge': '2',
             'label': 'Check the call',
             'edgeLabel': 'All the tools ran. A per-item cost was deducted just once for the whole order.'},
            {'id': 'agent-continue',
             'badge': '3',
             'label': 'Follow the command',
             'edgeLabel': 'Windows responds to a health check. A paused bridge can still refuse the next '
                          'command.'},
            {'id': 'weflow-harness',
             'badge': '4',
             'label': 'Check access',
             'edgeLabel': 'A working tool can read only the rooms its caller can open.'},
            {'id': 'wku-overseas-lead-qualification',
             'badge': '5',
             'label': 'Review the action',
             'edgeLabel': 'A good sales lead can have a stale address. A person still needs to check the '
                          'recipient.'}]},
 {'id': 'story-grounded-rag',
  'shortTitle': 'Context',
  'title': 'Choose context for an answer',
  'cluster': 'rag',
  'color': '#1d4996',
  'caption': 'Which sources can an agent use for this person?',
  'steps': [{'id': 'star-evidence',
             'badge': '1',
             'label': 'Context',
             'edgeLabel': 'Two sources give different answers. Start by checking which ones the caller '
                          'can see.'},
            {'id': 'weflow-harness',
             'badge': '2',
             'label': 'Read a chat',
             'edgeLabel': 'The packaging team’s proposed date is visible to the team. The customer sees '
                          'the public estimate.'},
            {'id': 'lab-systems',
             'badge': '3',
             'label': 'Switch roles',
             'edgeLabel': 'Change the reader. Check which conversations enter the result before '
                          'comparing scores.'},
            {'id': 'nvidia-rag',
             'badge': '4',
             'label': 'Check the year',
             'edgeLabel': 'A report can have two figures in one row. Follow the amount up to the column '
                          'heading.'},
            {'id': 'lab-inspector',
             'badge': '5',
             'label': 'See the source',
             'edgeLabel': 'Open a local PDF and click a result to check the original passage.'}]},
 {'id': 'story-3d-ui',
  'shortTitle': 'Handoff',
  'title': 'Ask for help and keep context',
  'cluster': 'frontend',
  'color': '#155e4a',
  'caption': 'When should the agent ask a person for help?',
  'steps': [{'id': 'star-frontend',
             'badge': '1',
             'label': 'Handoff',
             'edgeLabel': 'A technician needs a fix. Which detail could change the advice?'},
            {'id': 'forge-docs',
             'badge': '2',
             'label': 'Compare guides',
             'edgeLabel': 'The same device can run different software. Two manuals list different '
                          'settings.'},
            {'id': 'cs496-support-evidence-gate',
             'badge': '3',
             'label': 'Ask first',
             'edgeLabel': 'When the installed version is missing, my prototype asks for it before '
                          'drafting instructions.'},
            {'id': 'artisk-agent-product',
             'badge': '4',
             'label': 'Pass on context',
             'edgeLabel': 'When a customer switches specialists, the next person needs to see what the '
                          'first one already learned.'},
            {'id': 'agent-review',
             'badge': '5',
             'label': 'Check objections',
             'edgeLabel': 'The judge may receive fewer proposals than the number of replies suggests.'}]},
 {'id': 'story-local-models',
  'shortTitle': 'Local models',
  'title': 'Serve and evaluate agent requests',
  'cluster': 'research',
  'color': '#9e3b28',
  'caption': 'What can the model actually do with the resources it has?',
  'steps': [{'id': 'star-agents',
             'badge': '1',
             'label': 'Local models',
             'edgeLabel': 'The model is larger than the graphics card’s memory. Which parts need to stay '
                          'on the card?'},
            {'id': 'heterogeneous-systems',
             'badge': '2',
             'label': 'Fit the model',
             'edgeLabel': 'I worked on a split between the graphics card and host memory. A fast answer '
                          'alone cannot identify the model that ran.'},
            {'id': 'qwen-tool-call-controller',
             'badge': '3',
             'label': 'Try a small model',
             'edgeLabel': 'In a separate experiment I kept a smaller model fixed and checked the '
                          'arguments to its tool calls.'},
            {'id': 'agent-review',
             'badge': '4',
             'label': 'Catch a bad reply',
             'edgeLabel': 'Watch what the judge receives when one agent’s reply is unreadable.'},
            {'id': 'agent-continue',
             'badge': '5',
             'label': 'Find a timeout',
             'edgeLabel': 'Before you retry a stalled command, check whether it reached the machine that '
                          'would run it.'}]}]

PART_BELTS = {'Reading financial reports': {'cluster': 'rag',
                               'parent': 'nvidia-rag',
                               'orbitR': 0.94,
                               'inclination': -0.17,
                               'ascNode': 3.5,
                               'color': '#3b6659'},
 'Memory and permissions': {'cluster': 'rag',
                            'parent': 'weflow-harness',
                            'orbitR': 0.66,
                            'inclination': -0.21,
                            'ascNode': 1.3,
                            'color': '#7c4d42'},
 'Browser and email agents': {'cluster': 'agents',
                              'parent': 'agent-continue',
                              'orbitR': 0.52,
                              'inclination': 0.17,
                              'ascNode': 0.3,
                              'color': '#3b557d'},
 'Running models locally': {'cluster': 'agents',
                            'parent': 'heterogeneous-systems',
                            'orbitR': 0.8,
                            'inclination': 0.24,
                            'ascNode': 1.9,
                            'color': '#4f566b'},
 'Support and review': {'cluster': 'rag',
                        'parent': 'forge-docs',
                        'orbitR': 1.205,
                        'inclination': -0.14,
                        'ascNode': 5.6,
                        'color': '#4a5d8a'}}

# The personal map follows the first five sections of the independent reader.
# Earlier project links and all book chapter numbers remain valid.
MAP_CHAPTERS = 42


def load_sky_index(path: Path = SKY_INDEX_PATH) -> list[dict]:
    raw = path.read_text(encoding='utf8')
    _, body = raw.split(' = ', 1)
    return json.loads(body.strip().rstrip(';'))


def build_universe(notes: list[dict] | None = None) -> dict:
    notes = notes if notes is not None else load_sky_index()
    notes = notes[:MAP_CHAPTERS]
    if len(notes) != MAP_CHAPTERS or notes[-1]['url'] != 'blog-reviewreceipt-02-no-winner.html':
        raise ValueError('Check the agent reading path against the current handbook')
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

    # Retiring an entry must not leave its neighbours crowded into the
    # remaining arc. Keep each group's first phase and space its siblings.
    families = {}
    for item in satellites:
        families.setdefault(item['parent'], []).append(item)
    for group in families.values():
        start = group[0]['moonPhase']
        for i, item in enumerate(group):
            item['moonPhase'] = round((start + i * math.tau / len(group)) % math.tau, 8)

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

    # Direct résumé links still resolve for projects outside the active map.
    active_slugs = {p['slug'] for p in planets} | {
        s['slug'] for s in satellites if s['kind'] == 'satellite'
    }
    if set(ORBIT_ORDER) != active_slugs or len(ORBIT_ORDER) != len(active_slugs) or active_slugs & set(ARCHIVED):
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
