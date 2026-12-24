"""Planetary Horizon case-study copy, 5-tag structure, and 16 interactive sandboxes."""
from html import escape
import re

from visual_resume import BOOK

ORBIT_ORDER = (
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
)

ARCHIVED_ORBIT = {
    'wku-ecommerce-agent': ('wku-overseas-lead-qualification', 'spartina-studio'),
}

ORBIT_LINK_LABELS = {
    ('agent-continue', 'weflow-harness'): 'Access control',
    ('weflow-harness', 'spartina-studio'): 'Spartina engineering',
    ('spartina-studio', 'artisk-agent-product'): 'React & TypeScript UI',
    ('artisk-agent-product', 'financial-rag'): 'Citation verification',
    ('financial-rag', 'browser-rag-evidence-inspector'): 'PDF state ownership',
    ('browser-rag-evidence-inspector', 'osef-video-evidence'): 'Evidence grounding',
    ('osef-video-evidence', 'llava-gi'): 'Split leakage audits',
    ('llava-gi', 'zebra-techdocs'): 'Source-pinned evaluation',
    ('zebra-techdocs', 'cs496-support-evidence-gate'): 'Version preconditions',
    ('cs496-support-evidence-gate', 'heterogeneous-systems'): 'Fail-closed gates',
    ('heterogeneous-systems', 'qwen-tool-call-controller'): 'Local model reliability',
    ('qwen-tool-call-controller', 'debate-engine'): 'Structured schemas',
    ('debate-engine', 'newspulse-cs310'): 'Leak-free evaluation',
    ('newspulse-cs310', 'wku-overseas-lead-qualification'): 'Decision scorecards',
    ('wku-overseas-lead-qualification', 'agent-continue'): 'End-to-end delivery',
    ('wku-overseas-lead-qualification', 'wku-ecommerce-agent'): 'WKU research lineage',
    ('wku-ecommerce-agent', 'spartina-studio'): 'Storefront engineering',
}


def _wiki_note(url, label):
    return (
        f'<a class="wiki" href="{BOOK}{url}" data-peek-note="{url}">'
        f'{escape(label)}</a>'
    )


def _wiki_planet(slug, label):
    return (
        f'<a class="wiki" href="{slug}.html" data-peek-planet="{slug}" '
        f'data-peek-thumb="../{slug}.svg">{escape(label)}</a>'
    )


# Preserved 3-tuple export (title, plain_role, fig1_caption) for backwards compatibility.
CASES = {
    'agent-continue': (
        'Following a command from browser to Linux',
        'A browser can reach Windows while a command to Linux still fails. I built Agent Continue so I could tell whether to pair the browser again, resume a paused bridge, or check the remote connection.',
        'Windows rejects the browser key before anything reaches Linux, so pairing on Windows is the first place to check.',
    ),
    'artisk-agent-product': (
        'One case history for four specialists',
        'When a customer case moved between specialists at Artisk, switching screens forced teams to re-read notes and ask customers to repeat themselves. During my summer software engineering internship at Artisk Inc., I built four React and TypeScript views carrying structured case state across handoffs. I also modeled a 180-node, 571-edge concept graph, and my teammates and I wrote 41 checks blocking unsupported claims.',
        'Each specialist sees the same case through a different view. My teammates and I wrote 41 checks for the app structure and citations.',
    ),
    'browser-rag-evidence-inspector': (
        'Keeping search highlights on the right PDF',
        'When a reader switches PDFs while a local search is still running, a late reply can paint highlights onto the wrong file. For my Northwestern CS 381 project, I split status projection, record-pane lifetime, and query bindings into three modules. Tagging every document and search with an ID lets eight regression tests and a Windows Chromium check confirm stale replies drop cleanly.',
        'A reader switches to file B while the search in file A is still running. The old result arrives too late to change the screen.',
    ),
    'cs496-support-evidence-gate': (
        'Checking a device before suggesting a fix',
        'Support assistants often return fluent steps written for the wrong hardware or operating system (OS) release, sending technicians down dead ends. Independently of our Forge practicum, I built this Northwestern CS 496 Python prototype to check product, OS, and memory preconditions before prompting. Missing facts trigger one question, failed checks halt generation, and each run writes an offline JSON receipt.',
        'If the version is missing, the assistant asks for it. If the guide covers a different version, the assistant stops.',
    ),
    'debate-engine': (
        'Does the order of two answers change a review?',
        'Single-pass model judges often miss edge-case objections or silently favor whichever answer appears first on the page. With co-author JerryshuaiwuDong, I built DebateEngine (PyPI v0.2.0) to type critiques with Pydantic, keep minority dissent, and export Static Analysis Results Interchange Format (SARIF) alerts. Independently, I built ReviewReceipt in React, TypeScript, and Hono to hide authors and swap answer order across raters.',
        'The reviewer sees both answers in swapped order with authors hidden. Each vote maps back to the original answer before comparison.',
    ),
    'financial-rag': (
        'Finding the number behind a financial answer',
        'Financial tables place several fiscal years on one row, so keyword search can pull a real figure from the wrong period. I built a Python retrieval API and a browser-native WebGPU PDF lab that preserve physical page numbers and UTF-16 character offsets. Answer generation stays optional behind a refusal gate, backed by a 64-document, 48-query notebook evaluation.',
        'In this sample report, both years share a row. The column heading tells us which number to use.',
    ),
    'heterogeneous-systems': (
        'Running a large model on a 24 GB graphics card',
        'Running a sparse 125-billion-parameter Mixture-of-Experts (MoE) model on one 24 GB GPU hits out-of-memory crashes when contexts or media jobs compete for video memory (VRAM). Alongside Yingda Yu at Spartina Technology, I mapped hot experts into 24 GB VRAM with cold weights in 250 GiB DDR5 standby memory. A 128 GiB host fell 16.08 GiB short, while the standby bus uses 8-bit integer (INT8) key-value caching to hold a 262K context behind zero-token script gates.',
        'Keeping rarely used experts in 250 GiB system memory leaves room on the 24 GB GPU for the active conversation.',
    ),
    'llava-gi': (
        'Finding repeated images in a medical dataset',
        'Medical visual question answering (VQA) datasets often pair several questions with one clinical frame, so question-level splits leak memorized images into validation. As a Wenzhou-Kean University collaborator, I prepared Kvasir-VQA pairs and audited splits for duplicate endoscopy frames. Alongside teammate Lareina2441, who hosts the repo and weights, I ran memory-bounded parameter-efficient fine-tuning (PEFT) Low-Rank Adaptation (LoRA) evaluations on LLaVA-13B.',
        'A new question can reuse a familiar endoscopy frame. Splitting the dataset by question alone hides that overlap.',
    ),
    'newspulse-cs310': (
        'Testing a forecast with yesterday’s news',
        'Market sentiment demos often look strong only because normalization or model fitting peeks at future trading days. For our Northwestern CS 310 team project, I wrote a walk-forward Python backtest fitting strictly on prior dates before scoring decision-date headlines. I also built the stage-validated command-line tool and a standalone static demo that compares every run against an always-up baseline.',
        'At each cutoff the model sees only earlier dates. Moving the cutoff forward one trading day at a time prevents lookahead leakage.',
    ),
    'osef-video-evidence': (
        'OSEF finds the video clips behind an action plan',
        'Procedure-planning models often predict plausible steps while failing to locate the actual video clip that proves those steps happened. As first author of arXiv:2607.29401v3, I audited 11 Cross-Video Scene Procedure Planning (CVSPP) sources, withheld the leaky GUIDE benchmark split, and designed training-free Compatible-Mass clip pooling. Joint plan-and-interval success rose by +2.40 to +6.79 percentage points across four cohorts, while fixed-prediction checks showed 16-bin rounded timestamps give +2.40 versus −3.10 on unsnapped original times.',
        'The prediction stays fixed. Moving the reference interval changes how much of the predicted clip counts as a match.',
    ),
    'qwen-tool-call-controller': (
        'Helping Qwen choose and call a tool',
        'Small local language models often emit broken JSON or invent missing tools when asked to call APIs directly. For my solo Northwestern CS 461 project, I kept Qwen2.5-3B-Instruct frozen and built a Python controller checking schemas and enforcing structured refusals. Fixed-suite accuracy rose from 0 / 7 to 7 / 7, while ten new tasks surfaced three planning errors where valid calls picked the wrong tool.',
        'With the controller, Qwen passed all seven original tests and seven of ten new ones. Even a well-formed request can name the wrong tool.',
    ),
    'spartina-studio': (
        'Inspecting a custom 3D phone case before ordering',
        'Shoppers viewing a flat 2D phone-case mockup could not judge raised camera-rim lips, curved rigid or thermoplastic polyurethane (TPU) edges, or glare before ordering. Working with Yingda Yu and the Spartina Technology team across PRs #97, #98, and #99, I added 3D physically based rendering (PBR) lighting, soft contact shadows, and parametric camera-opening mold details. I also added smooth rotation, an editorial empty-card fallback, and separate viewer-vs-mold checks on https://studio.spartina.tech/customize.',
        'Replacing a flat back view with a 3D PBR viewer and parametric camera-rim mold lets shoppers inspect rims and glare, protected by separate viewer and mold checks.',
    ),
    'weflow-harness': (
        'Who can see a private chat in WeFlow?',
        'When an assistant searches personal and team chats, ranking private messages first and filtering them later risks leaking restricted context. Building on Apache-2.0 WeFlow by Yingda Yu and Spartina contributors, I engineered SQL role-based access control (RBAC) pre-filtering and symmetric scope checks before Reciprocal Rank Fusion (RRF). I also built a role-based tool pruner, abstract syntax tree (AST) merge gates, and a five-stage browser lab.',
        'With access to the packaging chat, the assistant sees Thursday’s proposed shipping date. The private training message stays locked.',
    ),
    'wku-ecommerce-agent': (
        'Planning stock for unusually busy days',
        'Retail teams sharing one catalog across support, inventory, and copywriting hit quiet reorder errors when duplicate codes or stockout days distort demand models. As AI Technical Lead at Wenzhou-Kean University, I defined the shared catalog search interface and audited nine product codes shared across channels. I also designed a 50th, 80th, and 90th percentile (P50 / P80 / P90) walk-forward backtest flagging stockouts and promotions separately.',
        'A well-calibrated 90th percentile forecast should cover demand about nine times in ten. The dots illustrate that target.',
    ),
    'wku-overseas-lead-qualification': (
        'Which sales leads deserve a second look?',
        'Export sales teams comparing buyer leads across five providers lose hours when stale emails or inflated contact counts bury a strong importer. As Agent Engineer at Wenzhou-Kean University, I built a weighted scorecard separating product fit, buyer identity, and contact quality. I also built the review dashboard, CSV templates, and customer relationship management (CRM) mappings demonstrated by the founder, keeping source links and human sign-off on every draft.',
        'A strong product match can arrive with an outdated email address. The scorecard keeps those checks separate.',
    ),
    'zebra-techdocs': (
        'Finding the right Zebra guide for a scanner',
        'Developers troubleshooting Zebra scanners often land on manuals written for another DataWedge release or device model (SKU), wasting hours on missing settings. With my Northwestern Forge team (delivered Dec 2026), I reviewed 54 forum questions, verified nine separate findings on live Zebra TechDocs pages, and published the handoff portal. Each finding links to its captured vendor passage, and the work later inspired my independent CS 496 prototype.',
        'The newer guide adds a text recognition setting. That version mismatch later inspired my separate CS 496 prototype.',
    ),
}


SOURCE_LINKS = {
    'financial-rag': ('Compare two empty responses in the Python demo', 'https://github.com/1235357/nvidia-financial-rag/blob/fd9bf42/README.md'),
    'cs496-support-evidence-gate': ('Read the v0.17.0 side panel notes', 'https://github.com/1235357/cs496-evidence-agent/blob/55c6c1b/README.md'),
    'agent-continue': ('Check the scheduler tests for v6.3.0', 'https://github.com/Spartina-Technology/agent-continue/blob/v6.3.0/tests/task-pool-tests.mjs'),
    'weflow-harness': ('See where the keyword limit applies', 'https://github.com/1235357/weflow-harness/blob/c94f446796/weflow/rag/engine.py#L445-L470'),
    'zebra-techdocs': ('See the ten-question replay', 'https://1235357.github.io/zebra-public-site-archive/extension.html'),
}


def _source_link(slug: str) -> str:
    if slug not in SOURCE_LINKS:
        return ''
    label, href = SOURCE_LINKS[slug]
    return f'<p><a class="wiki" href="{escape(href)}">{escape(label)} ↗</a></p>'


CASE_META = {
    'agent-continue': {
        'short_name': 'Agent Continue',
        'short_nav': 'Agent Continue',
        'sky_key': 'agent-continue',
        'cluster': 'agents',
        'color': '#002fa7',
        'pigment': '#dce6fa',
        'question': 'Why did a green badge still fail?',
        'context_html': (
            'I wanted to know why a connected browser could leave a command waiting. '
            'Yingda Yu added scheduling for up to eight chats per profile, with three dispatches at once. The optional Windows bridge has its own checks. I walk through one failure in '
            + _wiki_note('blog-ac-03-l1-l6-recovery.html', 'Chapter 23')
            + '. For the separate question of whether a remote machine has capacity, see '
            + _wiki_planet('heterogeneous-systems', 'Heterogeneous Systems')
            + '.'
        ),
        'example_lead': (
            'A browser popup can show Windows connected while key pairing rejects the request or a pause lock holds the bridge. '
            'Without layer-specific codes, every stoppage looks like a broken Linux tunnel.'
        ),
        'idea_lead': (
            'A successful response from /ext/self-test tells you that the report arrived. Read the checks inside it. '
            'A guarded request can return 423 while the report returns 200. A skipped discovery check leaves the public route untested.'
        ),
        'fig2_caption': 'Six diagnostic areas in v6.3.0. A remote SSH session requires its own check.',
        'compare_lead': 'Switch the bridge state below to see which layer stops the command and what fix the self-test points to.',
        'verified_lead': 'The bridge lists 18 core tools and eight optional desktop tools. These examples simulate three outcomes without opening a remote connection.',
        'notes': (
            ('blog-ac-03-l1-l6-recovery.html', 'A running bridge and a rejected key', 23),
            ('agent-continue-blog.html', 'Behind a connected badge', 21),
            ('blog-ac-02-security-relay.html', 'Two routes to one desktop', 22),
            ('blog-ac-04-rollback-evidence.html', 'The version that boots tomorrow', 24),
        ),
        'connections': (
            ('weflow-harness', 'Fail-closed access policy'),
            ('heterogeneous-systems', 'Local GPU and SSH control plane'),
            ('zebra-techdocs', 'Pre-flight device diagnostics'),
        ),
        'sandbox': {
            'title': 'Read a sample bridge report',
            'kind': 'route',
            'modes': (
                {
                    'label': 'Key rejected (403)',
                    'steps': (
                        ('L2 · Device', '200 · Ready', 'pass'),
                        ('L4 · Identity', '403 · Denied', 'stop'),
                        ('Remote SSH', 'Not reached', 'idle'),
                    ),
                    'strong': 'Windows rejected the browser key before anything reached Linux.',
                    'text': 'Re-pair the extension on Windows first instead of restarting SSH on Linux.',
                    'replay_label': 'Pair again in this example →',
                    'replay_steps': (
                        ('L2 · Device', '200 · Ready', 'pass'),
                        ('L4 · Identity', 'OK · Paired', 'pass'),
                        ('Remote SSH', 'Untested', 'idle'),
                    ),
                    'replay_strong': 'After pairing, Windows accepted the key.',
                    'replay_text': 'Linux still needs its own probe so a local pass never masks a remote outage.',
                },
                {
                    'label': 'Paused lock (423)',
                    'steps': (
                        ('L2 · Device', '200 · Ready', 'pass'),
                        ('L4 · Identity', 'OK · Paired', 'pass'),
                        ('L6 · Pause', '423 · Paused', 'stop'),
                        ('Remote SSH', 'Held locally', 'idle'),
                    ),
                    'strong': 'The key passed, and the local pause lock held the command.',
                    'text': 'HTTP 423 separates an intentional pause from a dropped tunnel or bad key.',
                    'replay_label': 'Resume commands in this example →',
                    'replay_steps': (
                        ('L2 · Device', '200 · Ready', 'pass'),
                        ('L4 · Identity', 'OK · Paired', 'pass'),
                        ('L6 · Pause', 'Active', 'pass'),
                        ('Remote SSH', 'Untested', 'idle'),
                    ),
                    'replay_strong': 'The pause is off in this example.',
                    'replay_text': 'A fresh remote check would tell us whether Linux is reachable.',
                },
                {
                    'label': 'Local echo only',
                    'steps': (
                        ('L5 · Tools', 'Echo OK', 'pass'),
                        ('L3 · Transport', 'Skipped', 'warn'),
                        ('Remote SSH', 'Untested', 'idle'),
                    ),
                    'strong': 'The local tool answered. Public discovery was skipped.',
                    'text': 'Check the public endpoint separately if the client uses one. SSH remains untested.',
                },
            ),
        },
    },
    'weflow-harness': {
        'short_name': 'WeFlow-Harness',
        'short_nav': 'WeFlow',
        'sky_key': 'weflow-harness',
        'cluster': 'agents',
        'color': '#9e3b28',
        'pigment': '#f3ded9',
        'question': 'Which room can answer the question?',
        'context_html': (
            'When an assistant searches personal and team chats, ranking private messages before filtering risks leaking restricted context or hiding public answers. '
            'Building on Apache-2.0 WeFlow by Yingda Yu and Spartina contributors, I engineered SQL role-based access control (RBAC) pre-filtering and symmetric scope checks in '
            + _wiki_note('blog-weflow-02-rbac-ledger.html', 'Chapter 12')
            + '. I also added a role-based tool pruner, abstract syntax tree (AST) merge gates, and a five-stage lab with '
            + _wiki_note('blog-weflow-09-project-hint-and-scope.html', 'Chapter 19')
            + ' and '
            + _wiki_planet('agent-continue', 'Agent Continue')
            + '.'
        ),
        'example_lead': (
            'Two teams post two dates: a private training session on Tuesday and a packaging shipping plan on Thursday. '
            'Ranking every room first lets private memos push valid public answers out of the top results.'
        ),
        'idea_lead': (
            'The browser illustrates a query scoped to permitted rooms. The hybrid store checks keyword hits against permitted IDs before combining ranks. Its keyword search takes up to 40 hits first, so a permitted hit can still miss that cutoff. '
            'A second filter narrows the tools shown to a role. The service must still check permission when a tool runs.'
        ),
        'fig2_caption': 'The five stages of the browser lab trace one request from caller scope to approval.',
        'compare_lead': 'Switch the caller role below before searching for "release window" and watch which chat rooms survive pre-filtering.',
        'verified_lead': 'The lab uses sample rooms. The implementation below shows how the full-text and vector results are combined.',
        'notes': (
            ('blog-weflow-09-project-hint-and-scope.html', 'Two teams, two release dates', 19),
            ('blog-weflow-02-rbac-ledger.html', 'Permissions before ranking', 12),
            ('blog-weflow-harness.html', 'A missing public answer', 11),
            ('blog-weflow-03-mcp-pruner-ast.html', 'The tools an assistant can see', 13),
        ),
        'connections': (
            ('agent-continue', 'Fail-closed policy boundary'),
            ('financial-rag', 'Reciprocal Rank Fusion (RRF) search ranking'),
            ('heterogeneous-systems', 'Spartina local agent stack'),
        ),
        'sandbox': {
            'title': 'Search "release window" under three caller roles',
            'kind': 'rooms',
            'modes': (
                {
                    'label': 'Client role',
                    'query': 'SQL WHERE domain IN ("public_client") · pre-RRF',
                    'rows': (
                        ('Public FAQ', 'Starter plan shipping: 3 to 5 business days', 'open'),
                        ('Packaging room', 'Dropped before ranking', 'blocked'),
                        ('Training room', 'Dropped before ranking', 'blocked'),
                    ),
                    'strong': 'The sample SQL query excludes both team rooms.',
                    'text': 'The public FAQ stays rank #1 instead of being displaced by higher-scoring internal memos.',
                },
                {
                    'label': 'Packaging role',
                    'query': 'SQL WHERE domain IN ("public_client", "packaging") · pre-RRF',
                    'rows': (
                        ('Packaging room', 'Thursday · Proposed shipping date', 'open'),
                        ('Training room', 'Locked · Excluded pre-RRF', 'blocked'),
                    ),
                    'strong': 'Thursday is tentative, and the training chat stays invisible.',
                    'text': 'Only authorized packaging context enters hybrid BM25 plus dense fusion.',
                },
                {
                    'label': 'Dev / Admin role',
                    'query': 'SQL WHERE domain IN (all 4 role tiers) · pre-RRF',
                    'rows': (
                        ('Packaging room', 'Thursday · Proposed shipping date', 'open'),
                        ('Training room', 'Tuesday · Onboarding session', 'open'),
                    ),
                    'strong': 'Two dates, two distinct rooms with provenance labels kept intact.',
                    'text': 'Because room scope rides with each row, the assistant does not blend Tuesday training with Thursday shipping.',
                },
            ),
        },
    },
    'spartina-studio': {
        'short_name': 'Spartina Studio',
        'short_nav': 'Spartina 3D',
        'sky_key': 'spartina-studio',
        'cluster': 'frontend',
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'question': 'Inspect a 3D case before ordering',
        'context_html': (
            'Shoppers viewing a flat 2D back mockup could not judge raised camera-rim lips, curved thermoplastic polyurethane (TPU) edges, or surface glare before ordering. '
            'With Yingda Yu and the Spartina Technology team across PRs #97, #98, and #99, I contributed 3D physically based rendering (PBR) lighting, soft contact shadows, and parametric camera-opening mold details. '
            'I also added smooth rotation, an editorial empty-card fallback, and split viewer-vs-mold checks on '
            '<a class="wiki" href="https://studio.spartina.tech/customize">studio.spartina.tech/customize</a>, echoing UI discipline from '
            + _wiki_planet('artisk-agent-product', 'Artisk Agent Product')
            + ' and '
            + _wiki_note('07-operational-receipts.html', 'Chapter 7')
            + '.'
        ),
        'example_lead': (
            'On a flat 2D product image, a glossy print looks identical to a matte finish and a raised camera bezel disappears. '
            'Shoppers only discover rim height and edge sheen after the parcel arrives.'
        ),
        'idea_lead': (
            'Render the case with 3D PBR lighting, soft contact shadows, and parametric camera-opening mold geometry, backed by selector hardening and an empty-card fallback. '
            'Split viewer checks from mold-geometry checks so a lighting edit never hides a cutout bug.'
        ),
        'fig2_caption': 'Spartina Studio 3D pipeline from phone-case SKU and artwork through Three.js PBR lighting, parametric camera-rim mold, and split viewer-vs-mold checks.',
        'compare_lead': 'Flip between the flat 2D mockup, 3D PBR lighting, and camera-rim mold inspection, or drag the viewing angle slider.',
        'verified_lead': 'Merged across PRs #97, #98, and #99 with Yingda Yu and the Spartina Technology team, protected by separate viewer and mold checks on studio.spartina.tech/customize.',
        'notes': (
            ('07-operational-receipts.html', 'Cancelling a browser request', 7),
            ('blog-weflow-06-durable-draft.html', 'A draft survives a restart', 16),
            ('blog-ac-04-rollback-evidence.html', 'The version that boots tomorrow', 24),
        ),
        'connections': (
            ('artisk-agent-product', 'React & TypeScript UI craft'),
            ('weflow-harness', 'Spartina Technology platform'),
            ('wku-overseas-lead-qualification', 'Commerce & storefront workflows'),
        ),
        'sandbox': {
            'title': 'Inspect the 3D phone-case finish & camera-rim mold',
            'kind': 'case3d',
            'modes': (
                {
                    'label': 'Flat 2D mockup',
                    'mode_id': 'flat',
                    'yaw': 0,
                    'pitch': 0,
                    'badges': (('Preview', '2D back sprite', 'warn'), ('Rim depth', 'Hidden', 'stop'), ('Glare cue', 'None', 'idle')),
                    'strong': 'A flat back view hides raised camera rims, curved edges, and surface glare.',
                    'text': 'Shoppers cannot tell rigid polycarbonate from curved TPU edges before ordering.',
                },
                {
                    'label': '3D PBR + soft shadow',
                    'mode_id': 'pbr',
                    'yaw': -22,
                    'pitch': 9,
                    'badges': (('PR #97', 'PBR + contact shadow', 'pass'), ('Rotation', 'Smooth spring', 'pass'), ('Viewer check', 'PASS', 'pass')),
                    'strong': 'PBR lighting and a soft contact shadow reveal finish glare across angles.',
                    'text': 'Smooth rotation transitions and an editorial empty-card fallback keep the customizer calm even before art loads.',
                },
                {
                    'label': 'Camera-rim mold check',
                    'mode_id': 'mold',
                    'yaw': 20,
                    'pitch': 12,
                    'badges': (('PR #98/#99', 'Parametric rim lip', 'pass'), ('Viewer check', 'PASS (isolated)', 'pass'), ('Mold check', 'PASS (isolated)', 'pass')),
                    'strong': 'Viewer rendering and parametric camera-cutout mold checks run independently.',
                    'text': 'Separating both suites ensures lighting or selector polish can never silently mask a mold-geometry regression.',
                },
            ),
        },
    },
    'artisk-agent-product': {
        'short_name': 'Artisk Agent Product',
        'short_nav': 'Artisk',
        'sky_key': 'artisk-agent-product',
        'cluster': 'frontend',
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'question': 'One case history across four views',
        'context_html': (
            'When a customer case moved between specialists at Artisk, switching screens forced teams to re-read notes and repeat questions. '
            'During my summer software engineering internship at Artisk Inc., I built four React and TypeScript specialist views that carry structured case state across handoffs. '
            'I also modeled a 180-node, 571-edge concept graph, and my teammates and I wrote 41 checks blocking uncited claims alongside '
            + _wiki_planet('financial-rag', 'Financial RAG')
            + ' and '
            + _wiki_planet('spartina-studio', 'Spartina Studio')
            + '.'
        ),
        'example_lead': (
            'When each specialist opens a disconnected screen, intake notes stay behind in the first tab and recommendations arrive without traceable evidence.'
        ),
        'idea_lead': (
            'Forward one typed case payload across all four React and TypeScript views and ground recommendations in a 180-node, 571-edge concept graph. '
            'A citation schema gate blocks unsupported claims before they render.'
        ),
        'fig2_caption': 'Four React/TypeScript specialist views backed by the 180-node, 571-edge concept graph and 41 team architecture and citation checks.',
        'compare_lead': 'Switch between siloed screens, shared case state, and an uncited recommendation to see how the handoff guard behaves.',
        'verified_lead': 'Delivered during my Summer 2026 internship at Artisk Inc. (private repository); verified by 41 team architecture and citation checks across the 180-node, 571-edge graph.',
        'notes': (
            ('05-generation-is-not-verification.html', 'When the citation changes the answer', 5),
            ('02-contracts-before-services.html', 'A refusal and a timeout', 2),
            ('blog-weflow-07-context-in-a-real-workflow.html', 'A reply moves into a group chat', 17),
        ),
        'connections': (
            ('spartina-studio', 'Production React & TypeScript UI'),
            ('financial-rag', 'Citation verification gate'),
            ('debate-engine', 'Structured review schemas'),
        ),
        'sandbox': {
            'title': 'Trace one customer case across four specialist views',
            'kind': 'route',
            'modes': (
                {
                    'label': 'Siloed screens',
                    'steps': (
                        ('1 · Intake', 'Notes saved locally', 'pass'),
                        ('2 · Triage', 'Context dropped', 'stop'),
                        ('3 · Advisory', 'Customer re-asked', 'stop'),
                        ('4 · Follow-up', 'Uncited draft', 'warn'),
                    ),
                    'strong': 'Every screen boundary drops earlier answers and invites unsupported guesses.',
                    'text': 'Specialists spend minutes piecing together history that the previous view already captured.',
                },
                {
                    'label': 'Shared state + graph',
                    'steps': (
                        ('1 · Intake', 'Typed payload', 'pass'),
                        ('2 · Triage', 'State forwarded', 'pass'),
                        ('3 · Advisory', '180 nodes · 571 edges', 'pass'),
                        ('4 · Follow-up', '41 checks · PASS', 'pass'),
                    ),
                    'strong': 'All four React and TypeScript views read the same structured case history.',
                    'text': 'The typed concept graph keeps recommendations inspectable across handoffs.',
                },
                {
                    'label': 'Uncited claim blocked',
                    'steps': (
                        ('Graph query', '21 relations · 68 concepts', 'pass'),
                        ('Draft card', 'Missing citation ID', 'warn'),
                        ('Citation guard', 'Blocked pre-UI', 'stop'),
                    ),
                    'strong': 'The citation schema halts unsupported recommendations before display.',
                    'text': 'My teammates and I wrote 41 checks to enforce both app structure and citation integrity.',
                },
            ),
        },
    },
    'financial-rag': {
        'short_name': 'Financial RAG',
        'short_nav': 'Financial RAG',
        'sky_key': 'nvidia-rag',
        'cluster': 'rag',
        'color': '#1d4996',
        'pigment': '#dde7f7',
        'ringed': True,
        'question': 'Which year sits above that figure?',
        'context_html': (
            'Financial tables place several fiscal years on one row, so keyword search can return a real number from the wrong period. '
            'I built a Python retrieval API and a browser-native WebGPU PDF lab that keep physical page numbers and UTF-16 character offsets across '
            + _wiki_note('01-two-lifecycles.html', 'Chapter 1')
            + ' to '
            + _wiki_note('09-structured-data-rag.html', 'Chapter 9')
            + '. Answer generation stays optional behind a refusal gate, paired with '
            + _wiki_planet('browser-rag-evidence-inspector', 'PDF Evidence Inspector')
            + '.'
        ),
        'example_lead': (
            'Ask for revenue share and a text chunker can slice off the year header or drop a third division row. '
            'Real numbers from the filing then produce the wrong year or an inflated percentage.'
        ),
        'idea_lead': (
            'Separate offline indexing from online verification and save physical page numbers with UTF-16 offsets on every chunk. '
            'Keeping text generation optional lets readers inspect the highlighted PDF row directly.'
        ),
        'fig2_caption': 'Citation-grounded retrieval flow from PDF ingestion and UTF-16 offsets through hybrid BM25 + MiniLM WebGPU ranking to clickable PDF row highlights.',
        'compare_lead': 'Switch the fiscal year or drop Sovereign Cloud below to watch how the exact same table changes the verified share.',
        'verified_lead': 'The browser notebook uses 64 documents and 48 questions. The Python demo skips answer generation. Two requests can both return an empty answer with HTTP 200, even though only one found evidence. Check the citations and evidence_passed field.',
        'notes': (
            ('09-structured-data-rag.html', 'Arithmetic on the wrong rows', 9),
            ('03-ranking-is-not-confidence.html', 'The top hit had the wrong year', 3),
            ('04-preserve-evidence-before-embedding.html', 'Keeping the column heading', 4),
            ('01-two-lifecycles.html', 'Indexing a report once', 1),
        ),
        'connections': (
            ('browser-rag-evidence-inspector', 'Browser PDF highlight ownership'),
            ('weflow-harness', 'Hybrid BM25 + dense ranking'),
            ('zebra-techdocs', 'Source-pinned document verification'),
        ),
        'sandbox': {
            'title': 'Check the column heading and denominator completeness',
            'kind': 'table_share',
            'modes': (
                {
                    'label': 'Jan 2025 · Full table',
                    'col': 0,
                    'dropped': False,
                    'share_pct': '75.84%',
                    'share_w': '75.84%',
                    'other_w': '14.78%',
                    'eq': '$11,240 ÷ $14,820 = 75.84%',
                    'vals': ('$11,240M', '$2,190M', '$1,390M'),
                    'strong': 'Data Center Compute is 75.84% of fiscal 2025 revenue ($11,240M of $14,820M).',
                    'text': 'Keeping both column headings and all three rows preserves the unit ($ millions) and the true denominator.',
                },
                {
                    'label': 'Jan 2024 · Same row',
                    'col': 1,
                    'dropped': False,
                    'share_pct': '69.39%',
                    'share_w': '69.39%',
                    'other_w': '19.23%',
                    'eq': '$6,530 ÷ $9,410 = 69.39%',
                    'vals': ('$6,530M', '$1,810M', '$1,070M'),
                    'strong': 'One column earlier shifts Compute to $6,530M and 69.39% of $9,410M.',
                    'text': 'UTF-16 offsets let readers jump to the PDF row and confirm which fiscal year sits above the cell.',
                },
                {
                    'label': 'Dropped 3rd row',
                    'col': 0,
                    'dropped': True,
                    'share_pct': '83.69%',
                    'share_w': '83.69%',
                    'other_w': '16.31%',
                    'eq': '$11,240 ÷ $13,430 = 83.69% (missing Cloud)',
                    'vals': ('$11,240M', '$2,190M', '$1,390M'),
                    'strong': 'Omitting Sovereign Cloud inflates the computed share from 75.84% to 83.69%.',
                    'text': 'Every number came from the filing, yet dropping one row turned valid arithmetic into a wrong answer.',
                },
            ),
        },
    },
    'browser-rag-evidence-inspector': {
        'short_name': 'PDF Evidence Inspector',
        'short_nav': 'PDF Inspector',
        'sky_key': 'browser-rag-evidence-inspector',
        'cluster': 'rag',
        'color': '#1d4996',
        'pigment': '#dde7f7',
        'question': 'Keep stale search off the new PDF',
        'context_html': (
            'When a reader switches PDFs while a local search is running, a late async reply can paint highlights onto the wrong file. '
            'For my Northwestern CS 381 project, I split status projection, record-pane lifetime, and query bindings into three modules following '
            + _wiki_note('07-operational-receipts.html', 'Chapter 7')
            + '. Tagging every document and query with an ID powers the inspector inside '
            + _wiki_planet('financial-rag', 'Financial RAG')
            + ', verified by eight regression tests and a Windows Chromium check.'
        ),
        'example_lead': (
            'Start a slow search in PDF A, switch to PDF B before it finishes, and two seconds later the old worker returns. '
            'Without an explicit owner check, PDF A’s highlights land on PDF B.'
        ),
        'idea_lead': (
            'Bind every screen update to an active document ID and query epoch across three isolated modules. '
            'Any late response whose ID no longer matches the open pane drops silently at the view boundary.'
        ),
        'fig2_caption': 'Three-module browser ownership boundary checking active document ID and query epoch before committing highlights.',
        'compare_lead': 'Switch from PDF A to PDF B while Search #1 is still running and compare what lands on screen.',
        'verified_lead': 'Verified by 8 lifecycle and ownership regression cases plus a native Windows Chromium smoke check on a two-page PDF fixture.',
        'notes': (
            ('07-operational-receipts.html', 'Cancelling a browser request', 7),
            ('02-contracts-before-services.html', 'A refusal and a timeout', 2),
            ('08-source-bound-startup.html', 'A familiar filename, a different report', 8),
        ),
        'connections': (
            ('financial-rag', 'WebGPU PDF retrieval workbench'),
            ('spartina-studio', 'Clean client-side state ownership'),
            ('artisk-agent-product', 'Typed view boundary contracts'),
        ),
        'sandbox': {
            'title': 'Switch PDFs while Search #1 is still in flight',
            'kind': 'route',
            'modes': (
                {
                    'label': 'No query ID check',
                    'steps': (
                        ('PDF A · Search #1', 'Slow worker finishes', 'warn'),
                        ('Active pane', 'Switched to PDF B', 'pass'),
                        ('Screen update', 'Stale highlights on PDF B', 'stop'),
                    ),
                    'strong': 'A late async reply overwrites the active document with stale highlights.',
                    'text': 'Because the UI trusted whichever promise resolved last, the wrong file looked cited.',
                },
                {
                    'label': 'Doc + query ID guard',
                    'steps': (
                        ('Reply (doc_1, q_1)', 'Arrives 2s late', 'warn'),
                        ('Boundary check', 'Active is (doc_2, q_2)', 'pass'),
                        ('Active PDF B', 'Clean · stale reply dropped', 'pass'),
                    ),
                    'strong': 'The boundary drops (doc_1, q_1) silently while PDF B stays untouched.',
                    'text': 'All 8 ownership regression tests and the Windows Chromium smoke check verify this guard.',
                },
            ),
        },
    },
    'osef-video-evidence': {
        'short_name': 'OSEF · arXiv v3',
        'short_nav': 'OSEF v3',
        'sky_key': 'osef-video',
        'cluster': 'research',
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'question': 'Which clip proves an action plan?',
        'context_html': (
            'Procedure-planning models often predict plausible steps while failing to locate the video clip that proves those steps happened. '
            'As first author of <a class="wiki" href="https://arxiv.org/abs/2607.29401v3">arXiv:2607.29401v3</a>, I audited 11 Cross-Video Scene Procedure Planning (CVSPP) sources, withheld the leaky GUIDE benchmark split, and designed Compatible-Mass clip pooling in '
            + _wiki_note('blog-osef-video-evidence.html', 'Chapter 43')
            + '. Joint success rose +2.40 to +6.79 percentage points across four cohorts, sharing split-audit rigor with '
            + _wiki_note('blog-osef-03-reference-sensitivity.html', 'Chapter 45')
            + ' and '
            + _wiki_planet('llava-gi', 'LLaVA-GI')
            + '.'
        ),
        'example_lead': (
            'In the text-only (no-video) ablation on three-step Narrated Instructional Videos (NIV), 71.87% named the right steps while only 8.01% matched the right clip. '
            'Holding full-model predictions fixed, 16-bin rounded timestamps gave a +2.40 percentage-point lead, whereas unsnapped original timestamps reversed that gap to −3.10.'
        ),
        'idea_lead': (
            'Condition the plan adapter on each candidate interval separately instead of summarizing the whole video once. '
            'Then sum probability mass across overlapping spans in the same video that agree on the exact ordered plan.'
        ),
        'fig2_caption': 'OSEF architecture from start-goal query and multi-video pool through interval lattice, per-interval E2P adapter, and training-free Compatible-Mass pooling.',
        'compare_lead': 'Compare single-span decoding, Compatible-Mass overlap pooling, and 16-bin rounded vs. unsnapped original timestamps on fixed predictions.',
        'verified_lead': 'Audited across 11 video sources (25,750 eligible T=3 videos; GUIDE split withheld after flagging 933/1,291 pairs) with +2.40 to +6.79 percentage-point joint-success gain at Intersection over Union (IoU) 0.5.',
        'notes': (
            ('blog-osef-video-evidence.html', 'Finding the clip behind a plan', 43),
            ('blog-osef-02-benchmark-audit.html', 'Recounting the videos', 44),
            ('blog-osef-03-reference-sensitivity.html', 'Different scores for the same clips', 45),
        ),
        'connections': (
            ('llava-gi', 'Dataset split & leakage auditing'),
            ('newspulse-cs310', 'Protocol-honest evaluation'),
            ('financial-rag', 'Pinning answers to source spans'),
        ),
        'sandbox': {
            'title': 'Compare single-clip decoding, Compatible-Mass pooling & 16-bin rounding',
            'kind': 'bars',
            'modes': (
                {
                    'label': 'Top-1 span only',
                    'bars': (
                        ('Plan B · single clip', '0.31', '31%', 'warn'),
                        ('Plan A · Video 1 clip 1', '0.30', '30%', 'idle'),
                        ('Plan A · Video 1 clip 2 (overlap)', '0.29', '29%', 'idle'),
                    ),
                    'strong': 'Taking only the top single span picks Plan B (0.31) and splits Plan A’s evidence.',
                    'text': 'Two overlapping spans in Video 1 that support the exact same action sequence compete against each other.',
                },
                {
                    'label': 'Compatible-Mass pooling',
                    'bars': (
                        ('Plan A · pooled Video 1 overlap (0.30 + 0.29)', '0.59', '59%', 'pass'),
                        ('Plan B · single clip', '0.31', '31%', 'idle'),
                    ),
                    'strong': 'Pooling overlapping same-video spans lifts Plan A to 0.59 with zero retraining.',
                    'text': 'Across four dev cohorts (NIV, CrossTask, COIN), joint success rose by +2.40 to +6.79 percentage points.',
                },
                {
                    'label': '16-bin vs original times',
                    'bars': (
                        ('Fixed predictions · 16-bin rounded ref', '+2.40 pts (29.33% vs 26.93%)', '64%', 'pass'),
                        ('Same predictions · unsnapped original NIV', '−3.10 pts (16.32% vs 19.42%)', '34%', 'stop'),
                    ),
                    'strong': '16-bin rounded timestamps give +2.40 percentage points, while unsnapped original times drop the same predictions to −3.10.',
                    'text': 'Evaluating identical predictions under both references proves why timestamp rounding must be audited alongside model changes.',
                },
            ),
        },
    },
    'llava-gi': {
        'short_name': 'LLaVA-GI',
        'short_nav': 'LLaVA-GI',
        'sky_key': 'llava-gi',
        'cluster': 'research',
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'question': 'Did one frame cross train and val?',
        'context_html': (
            'Medical visual question answering (VQA) datasets often pair several questions with one clinical image, letting memorized frames leak into validation. '
            'As a Wenzhou-Kean University collaborator, I prepared Kvasir-VQA pairs and audited train and validation splits for duplicate endoscopy frames in '
            + _wiki_note('blog-llava-gi.html', 'Chapter 46')
            + '. Alongside teammate Lareina2441, who hosts the repo and weights, I ran parameter-efficient fine-tuning (PEFT) Low-Rank Adaptation (LoRA) evaluations traced in '
            + _wiki_note('blog-llava-gi-02-question-through-inference.html', 'Chapter 47')
            + ' and '
            + _wiki_planet('osef-video-evidence', 'OSEF · arXiv v3')
            + '.'
        ),
        'example_lead': (
            'One endoscopy frame can carry multiple questions about lesion location and size. '
            'If one question lands in training and another in validation, the model scores high by recognizing the frame instead of generalizing.'
        ),
        'idea_lead': (
            'Group examples by clinical image before running LoRA adaptation (r=128, alpha=256) on memory-bounded GPUs. '
            'Score adapted outputs against the base model with reproducible ROUGE-1 and CIDEr scripts while keeping non-clinical limits explicit.'
        ),
        'fig2_caption': 'Kvasir-VQA frame-overlap audit, memory-bounded PyTorch PEFT LoRA pipeline on LLaVA-13B, and reproducible text-overlap evaluation.',
        'compare_lead': 'Toggle between splitting by question and grouping by clinical image frame below.',
        'verified_lead': 'Public training code and LoRA weights hosted under teammate Lareina2441 on GitHub and Hugging Face; ROUGE-1 and CIDEr measure text agreement, separate from clinical validation.',
        'notes': (
            ('blog-llava-gi.html', 'A training image in the validation set', 46),
            ('blog-llava-gi-02-question-through-inference.html', 'The question that reached the model', 47),
            ('blog-osef-02-benchmark-audit.html', 'Recounting the videos', 44),
        ),
        'connections': (
            ('osef-video-evidence', 'Benchmark & split leakage audit'),
            ('newspulse-cs310', 'Preventing train-to-test leakage'),
            ('qwen-tool-call-controller', 'Memory-bounded local model eval'),
        ),
        'sandbox': {
            'title': 'Audit train/validation splits on multi-question endoscopy frames',
            'kind': 'rooms',
            'modes': (
                {
                    'label': 'Split by question',
                    'query': 'Random 80/20 split over (image, question) rows',
                    'rows': (
                        ('Train · Frame #104 (Q1)', '"What abnormality is visible?"', 'open'),
                        ('Val · Frame #104 (Q2)', 'Duplicate frame leaked across split', 'stop'),
                        ('Score reliability', 'ROUGE-1 / CIDEr inflated by memorization', 'warn'),
                    ),
                    'strong': 'Question-level splitting leaks memorized clinical frames into validation.',
                    'text': 'Validation metrics rise even when the model fails on unseen patients.',
                },
                {
                    'label': 'Group by image frame',
                    'query': 'Image-ID grouped split before LoRA fine-tuning',
                    'rows': (
                        ('Train · Frame #104 (Q1, Q2)', 'All questions for frame kept together', 'open'),
                        ('Val · Frame #209 (Q3)', 'Unseen clinical frame · 0 overlap', 'open'),
                        ('Metric boundary', 'ROUGE-1 / CIDEr = text overlap, not clinical diagnosis', 'warn'),
                    ),
                    'strong': 'Grouping by frame keeps validation clean and keeps metric boundaries explicit.',
                    'text': 'Adapted vs. base outputs stay directly comparable with reproducible inference scripts.',
                },
            ),
        },
    },
    'zebra-techdocs': {
        'short_name': 'Forge × Zebra',
        'short_nav': 'Forge × Zebra',
        'sky_key': 'forge-docs',
        'cluster': 'rag',
        'color': '#334268',
        'pigment': '#e1e5f0',
        'question': 'Does this manual match the SKU?',
        'context_html': (
            'A developer can follow the right scanner instructions for the wrong software version. The menu looks familiar, but a setting is missing. '
            'Our Northwestern Forge team reviewed 54 forum questions and verified nine findings against Zebra TechDocs. I walk through one example in '
            + _wiki_note('blog-zebra-02-versioned-triage.html', 'Chapter 35')
            + '. That work later inspired my independent '
            + _wiki_planet('cs496-support-evidence-gate', 'CS 496 Evidence Gate')
            + ' prototype to catch version mismatches before prompting.'
        ),
        'example_lead': (
            'A developer asks whether a scanner supports free-form optical character recognition (OCR). '
            'DataWedge Guide 11.2 only lists photo capture, while Guide 15.0 introduces the text-recognition key under a nearly identical menu.'
        ),
        'idea_lead': (
            'A forum question tells us where a developer got stuck. To suggest an edit, we had to find the conflicting lines in the right manual. '
            'The team recorded the exact passage for each of the nine findings.'
        ),
        'fig2_caption': 'Forge × Zebra workflow from 54 developer forum questions through live TechDocs verification to 9 source-pinned findings and the public portal.',
        'compare_lead': 'Switch between DataWedge Guide 11.2, Guide 15.0, and the 54-question vs. 9-finding audit split below.',
        'verified_lead': 'The register lists 54 forum cases and three historical references. In a separate ten-question replay, TechDocs Assistant v0.62.0 drafted six edits for review and left four questions open. You can replay the run or try eight local writing checks without an AI key.',
        'notes': (
            ('blog-zebra-02-versioned-triage.html', 'One scanner, two manuals', 35),
            ('blog-zebra-techdocs.html', 'From a forum report to a documentation change', 34),
            ('blog-zebra-03-rank-the-right-faq.html', 'An unchanged total hid a regression', 36),
        ),
        'connections': (
            ('cs496-support-evidence-gate', 'Automated version precondition gate'),
            ('financial-rag', 'Source-pinned passage selection'),
            ('debate-engine', 'Audit trails & review receipts'),
        ),
        'sandbox': {
            'title': 'Compare DataWedge manuals & separate forum triage from doc findings',
            'kind': 'rooms',
            'modes': (
                {
                    'label': 'Guide 11.2',
                    'query': 'DataWedge 11.2 · Set Config reference',
                    'rows': (
                        ('Photo capture', 'free_form_capture · Listed', 'open'),
                        ('Text recognition', 'Not listed in Guide 11.2', 'blocked'),
                    ),
                    'strong': 'Guide 11.2 confirms photo capture and leaves text recognition unconfirmed.',
                    'text': 'Recommending an OCR key on this release sends the developer to a missing menu.',
                },
                {
                    'label': 'Guide 15.0',
                    'query': 'DataWedge 15.0 · Set Config reference',
                    'rows': (
                        ('Photo capture', 'free_form_capture · Listed', 'open'),
                        ('Text recognition', 'free_form_ocr · Added in 15.0', 'open'),
                    ),
                    'strong': 'Text recognition has its own setting in 15.0, so device release comes first.',
                    'text': 'Pinning each finding to the exact vendor URL prevents quiet release drift.',
                },
                {
                    'label': '54 cases vs 9 findings',
                    'query': 'Practicum accounting boundary · Dec 2026',
                    'rows': (
                        ('54 developer forum questions', 'Discovery input: where to inspect docs', 'open'),
                        ('9 verified TechDocs findings', 'Distinct issues confirmed on official pages', 'open'),
                    ),
                    'strong': 'Keep 54 forum questions and 9 documentation findings separate.',
                    'text': 'Dividing 9 by 54 would invent a misleading error rate across two different populations.',
                },
            ),
        },
    },
    'cs496-support-evidence-gate': {
        'short_name': 'CS 496 Evidence Gate',
        'short_nav': 'CS 496 Gate',
        'sky_key': 'cs496-support-evidence-gate',
        'cluster': 'rag',
        'color': '#334268',
        'pigment': '#e1e5f0',
        'question': 'Ask or stop before guessing a fix?',
        'context_html': (
            'Support assistants often return fluent steps written for another hardware model or operating system (OS) release, sending technicians down dead ends. '
            'Independently of our '
            + _wiki_planet('zebra-techdocs', 'Forge × Zebra')
            + ' practicum, I built this Northwestern CS 496 Python prototype to check product, OS, and memory preconditions before prompting. '
            'Missing facts trigger one question, failed checks halt generation, and every run writes an offline receipt in '
            + _wiki_note('blog-cs496-evidence-agent.html', 'Chapter 37')
            + ' and '
            + _wiki_note('blog-cs496-02-audit-the-receipt.html', 'Chapter 38')
            + '.'
        ),
        'example_lead': (
            'A technician asks how to enable a feature on a TC52 handheld without naming the OS version. '
            'A standard retrieval-augmented generation (RAG) prompt grabs the newest manual and writes confident steps that fail on Android 11.'
        ),
        'idea_lead': (
            'Evaluate every candidate guide against three-valued preconditions (MISSING, FAILED, MET) before retrieval enters a prompt. '
            'Write a local COMPLETE.json receipt logging network_called=false whenever the gate halts.'
        ),
        'fig2_caption': 'Three-valued precondition gate (MISSING -> Ask, FAILED -> Stop, MET -> Grounded Prompt) writing immutable offline JSON receipts.',
        'compare_lead': 'Change the technician’s supplied device details below to trigger ASK, STOP, or PASS.',
        'verified_lead': 'The Python prototype records the decision locally. A separate side panel prototype suggests passages from the same product and guide edition. A reviewer still needs to check the installed version.',
        'notes': (
            ('blog-cs496-evidence-agent.html', 'The right fix for a different device', 37),
            ('blog-cs496-02-audit-the-receipt.html', 'Following a sentence back to its source', 38),
            ('blog-zebra-02-versioned-triage.html', 'One scanner, two manuals', 35),
        ),
        'connections': (
            ('zebra-techdocs', 'Real-world scanner triage origin'),
            ('qwen-tool-call-controller', 'Pre-execution validation gate'),
            ('weflow-harness', 'Filter before model ranking'),
        ),
        'sandbox': {
            'title': 'Test the three-valued device precondition gate',
            'kind': 'route',
            'modes': (
                {
                    'label': 'Missing OS version',
                    'steps': (
                        ('Model: TC52', 'MET', 'pass'),
                        ('OS version', 'MISSING', 'warn'),
                        ('Gate output', 'ASK · Request OS build', 'warn'),
                    ),
                    'strong': 'Missing facts trigger one focused follow-up question instead of a guess.',
                    'text': 'Receipt logs model_inference_performed=false until the technician supplies the OS build.',
                },
                {
                    'label': 'Incompatible OS (v11)',
                    'steps': (
                        ('Model: TC52', 'MET', 'pass'),
                        ('OS: Android 11', 'FAILED (needs 13+)', 'stop'),
                        ('Gate output', 'STOP · Halted pre-LLM', 'stop'),
                    ),
                    'strong': 'A failed prerequisite stops before any language model drafts instructions.',
                    'text': 'Incompatible release guides never enter the prompt, preventing plausible dead ends.',
                },
                {
                    'label': 'All specs matched',
                    'steps': (
                        ('Model: TC52', 'MET', 'pass'),
                        ('OS: Android 13', 'MET', 'pass'),
                        ('Gate output', 'PASS · Cite + COMPLETE.json', 'pass'),
                    ),
                    'strong': 'Only release-matched passages enter the prompt, paired with an offline receipt.',
                    'text': 'Reviewers can trace every claim back to its source passage without re-running the model.',
                },
            ),
        },
    },
    'heterogeneous-systems': {
        'short_name': 'Heterogeneous Systems',
        'short_nav': 'Local MoE',
        'sky_key': 'heterogeneous-systems',
        'cluster': 'agents',
        'color': '#9e3b28',
        'pigment': '#f3ded9',
        'question': 'Fit a 125B MoE on one 24 GB GPU',
        'context_html': (
            'Running a sparse 125B Mixture-of-Experts (MoE) model on one 24 GB GPU hits out-of-memory crashes when contexts or media jobs fight for video memory (VRAM). '
            'Alongside Yingda Yu at Spartina Technology, I mapped hot experts into 24 GB VRAM and cold weights into 250 GiB DDR5 standby memory in '
            + _wiki_note('blog-strata-01-moe-offload.html', 'Chapter 28')
            + '. A 128 GiB host fell 16.08 GiB short, so clients use a three-tier bus with 8-bit integer (INT8) caching in '
            + _wiki_note('blog-strata-04-request-admission.html', 'Chapter 31')
            + '. Abstract syntax tree (AST) script gates also protect worktrees behind '
            + _wiki_planet('weflow-harness', 'WeFlow-Harness')
            + ' and '
            + _wiki_planet('agent-continue', 'Agent Continue')
            + '.'
        ),
        'example_lead': (
            'A 125B sparse model cannot fit inside 24 GB VRAM, and a 128 GiB host runs 16.08 GiB short when cold weights spill over. '
            'One giant prompt can also stall short chat turns unless standby tiers isolate traffic.'
        ),
        'idea_lead': (
            'Cache active experts and INT8 key-value states in 24 GB VRAM while pinning cold weights in 250 GiB DDR5, behind one three-tier OpenAI-compatible failover bus. '
            'Spawn burst media workers on demand and verify worktrees with zero-token build, test, AST, and secret gates.'
        ),
        'fig2_caption': 'OpenAI-compatible 3-tier routing bus into 24 GB VRAM + 250 GiB DDR5 MoE standby, continuity pool, burst media, and zero-token script gates.',
        'compare_lead': 'Compare the failing 128 GiB host, the 24 GB GPU + 250 GiB DDR5 standby node, and 3-tier failover below.',
        'verified_lead': 'Holds a 262,144-token standby context limit on 24 GB VRAM + 250 GiB DDR5, with exit-code-0 build, test, AST, and secret gates verified across Part IV chapters.',
        'notes': (
            ('blog-strata-01-moe-offload.html', 'Where the model weights live', 28),
            ('blog-strata-02-kv-mtp-262k.html', 'The cost of a longer conversation', 29),
            ('qwen-serving-cutover.html', 'A fast reply from the standby model', 30),
            ('blog-strata-06-serving-identity.html', 'Two servers sharing a model name', 33),
        ),
        'connections': (
            ('weflow-harness', 'Multi-agent worktree & AST gates'),
            ('qwen-tool-call-controller', 'Local small-model tool reliability'),
            ('agent-continue', 'Cross-OS local developer runtime'),
        ),
        'sandbox': {
            'title': 'Compare host memory budgets & 3-tier failover routing',
            'kind': 'bars',
            'modes': (
                {
                    'label': '24 GB GPU + 128 GiB host',
                    'bars': (
                        ('24 GB VRAM (saturated)', '24 / 24 GB', '100%', 'stop'),
                        ('128 GiB DDR5 host', '16.08 GiB short · OOM', '100%', 'stop'),
                    ),
                    'strong': 'A 128 GiB DDR5 host runs 16.08 GiB short before the full MoE weight footprint fits.',
                    'text': 'Trying to force cold weights into an undersized host crashes before serving a single turn.',
                },
                {
                    'label': '24 GB GPU + 250 GiB standby',
                    'bars': (
                        ('24 GB VRAM (hot experts + INT8 KV)', 'Active hot cache', '82%', 'pass'),
                        ('250 GiB DDR5 standby (cold weights)', 'Pinned · 262K limit', '66%', 'pass'),
                    ),
                    'strong': '24 GB VRAM plus 250 GiB DDR5 holds the 125B-A6B MoE online with a 262K context window.',
                    'text': 'Keeping cold experts in system RAM frees GPU memory for active tokens, trading latency for capacity.',
                },
                {
                    'label': '3-tier bus + 0-token gate',
                    'bars': (
                        ('Tier 1 -> Tier 2 (125B) -> Tier 3', 'Single /v1 endpoint', '90%', 'pass'),
                        ('Worktree gate (build, test, AST, secrets)', 'Exit-0 required · 0 tokens', '100%', 'pass'),
                    ),
                    'strong': 'Clients never reconfigure during failovers, and broken diffs fail at zero token cost.',
                    'text': 'On-demand burst media workers also free GPU allocations immediately upon exit.',
                },
            ),
        },
    },
    'qwen-tool-call-controller': {
        'short_name': 'Qwen Tool Controller',
        'short_nav': 'Qwen Ctrl',
        'sky_key': 'qwen-tool-call-controller',
        'cluster': 'agents',
        'color': '#9e3b28',
        'pigment': '#f3ded9',
        'question': 'Help a frozen 3B model call tools',
        'context_html': (
            'Small local models often emit broken JSON or invent missing tools when asked to call APIs directly. '
            'For my solo Northwestern CS 461 project, I kept Qwen2.5-3B-Instruct frozen and built a Python controller validating schemas and enforcing refusals. '
            'Fixed-suite accuracy rose from 0 / 7 to 7 / 7, complementing '
            + _wiki_planet('heterogeneous-systems', 'Heterogeneous Systems')
            + ' and tool pruning in '
            + _wiki_note('blog-weflow-03-mcp-pruner-ast.html', 'Chapter 13')
            + '.'
        ),
        'example_lead': (
            'Prompted directly, frozen Qwen2.5-3B-Instruct failed all seven fixed tasks with broken JSON or hallucinated tool names. '
            'Even after schema validation fixed syntax, three harder tasks still picked the wrong tool.'
        ),
        'idea_lead': (
            'Treat the model as a proposal generator and keep execution in Python. '
            'Validate every argument against the schema, return a clear refusal for missing tools, and log each result before the next turn.'
        ),
        'fig2_caption': 'Python controller loop around frozen Qwen2.5-3B-Instruct: JSON schema check, refusal gate for missing tools, execution receipt, and planning audit.',
        'compare_lead': 'Compare direct prompting, the Python controller on the fixed suite, and the 10-task extension set below.',
        'verified_lead': 'Solo Northwestern CS 461 project with frozen Qwen2.5-3B-Instruct: 0 / 7 direct -> 7 / 7 with controller -> 7 / 10 on exploratory extension tasks.',
        'notes': (
            ('blog-weflow-03-mcp-pruner-ast.html', 'The tools an assistant can see', 13),
            ('qwen-serving-cutover.html', 'A fast reply from the standby model', 30),
            ('blog-cs496-evidence-agent.html', 'The right fix for a different device', 37),
        ),
        'connections': (
            ('heterogeneous-systems', 'Local model serving & routing'),
            ('cs496-support-evidence-gate', 'Deterministic pre-call checks'),
            ('debate-engine', 'Schema-first validation'),
        ),
        'sandbox': {
            'title': 'Compare frozen Qwen2.5-3B across direct, fixed, and extension runs',
            'kind': 'dots',
            'modes': (
                {
                    'label': 'Direct prompt (0 / 7)',
                    'passed': 0,
                    'total': 7,
                    'tag': 'Malformed JSON / invented tool names',
                    'strong': 'Direct prompting passed 0 of 7 fixed tasks.',
                    'text': 'Without a controller boundary, small formatting slips and missing-tool guesses crash execution.',
                },
                {
                    'label': 'With controller (7 / 7)',
                    'passed': 7,
                    'total': 7,
                    'tag': 'Schema check + explicit refusal on missing tools',
                    'strong': 'Keeping weights frozen, the Python controller lifted the fixed suite to 7 / 7.',
                    'text': 'Valid calls execute and return logged results; unavailable tools produce a clear structured refusal.',
                },
                {
                    'label': 'Extension set (7 / 10)',
                    'passed': 7,
                    'total': 10,
                    'tag': '3 planning errors despite valid JSON',
                    'strong': 'Seven of ten new tasks passed; three valid-JSON calls chose the wrong tool.',
                    'text': 'Schema checks eliminate syntax failures, showing that tool selection still needs task-level evaluation.',
                },
            ),
        },
    },
    'debate-engine': {
        'short_name': 'DebateEngine & ReviewReceipt',
        'short_nav': 'DebateEngine',
        'sky_key': 'debate-engine',
        'cluster': 'research',
        'color': '#334268',
        'pigment': '#e1e5f0',
        'question': 'Does answer order flip a review?',
        'context_html': (
            'Single-pass model judges often miss edge-case objections or quietly favor whichever answer appears first on the page. '
            'With co-author JerryshuaiwuDong, I built DebateEngine (PyPI v0.2.0) to type critiques with Pydantic, preserve minority dissent, and export Static Analysis Results Interchange Format (SARIF) alerts in '
            + _wiki_note('blog-debate-engine.html', 'Chapter 39')
            + '. Independently, I built ReviewReceipt in React, TypeScript, and Hono to hide authors and swap order across raters in '
            + _wiki_note('blog-reviewreceipt-blind.html', 'Chapter 41')
            + ', alongside '
            + _wiki_planet('newspulse-cs310', 'NewsPulse')
            + '.'
        ),
        'example_lead': (
            'When a lone critic spots a real security edge case, a majority summary often smooths it away. '
            'In side-by-side human ratings, showing the same answer first silently inflates its win rate.'
        ),
        'idea_lead': (
            'Validate every critique claim with Pydantic v2 and keep minority dissent into Critique Implementation Score (CIS) and SARIF alerts. '
            'In ReviewReceipt, enforce opposite display orders across raters and lock reveals until both ballots submit.'
        ),
        'fig2_caption': 'Two-track pipeline: Pydantic multi-agent critique into CIS and SARIF CI (left) alongside order-masked two-ballot blind reveal (right).',
        'compare_lead': 'Switch between a single judge, order-swapped blind human voting, and CIS + SARIF export below.',
        'verified_lead': 'Published as DebateEngine PyPI v0.2.0 + GitHub Action with JerryshuaiwuDong, paired with my solo ReviewReceipt web app at scopecheck-zye.app.space.',
        'notes': (
            ('blog-debate-engine.html', 'The objection that disappeared', 39),
            ('blog-reviewreceipt-blind.html', 'The same answers in reverse order', 41),
            ('blog-debate-engine-02-quorum-and-partial-review.html', 'When a reviewer drops out', 40),
            ('blog-reviewreceipt-02-no-winner.html', 'Agreement without a winner', 42),
        ),
        'connections': (
            ('newspulse-cs310', 'Eliminating evaluation bias'),
            ('qwen-tool-call-controller', 'Typed Pydantic / JSON contracts'),
            ('artisk-agent-product', 'React & TypeScript review UI'),
        ),
        'sandbox': {
            'title': 'Compare single-judge drift against order-masked blind voting',
            'kind': 'rooms',
            'modes': (
                {
                    'label': 'Single LLM judge',
                    'query': 'Unmasked single pass · Answer X shown first',
                    'rows': (
                        ('Position bias', 'Picks top option without order check', 'stop'),
                        ('Minority security risk', 'Dropped during consensus summary', 'stop'),
                    ),
                    'strong': 'A single pass can favor screen position and erase the lone useful objection.',
                    'text': 'Without schema tracking or order flips, reviewers cannot tell quality from layout bias.',
                },
                {
                    'label': 'Blind /blind room',
                    'query': 'order1 != order2 · identities locked until 2 ballots',
                    'rows': (
                        ('Rater 1 sees [X, Y]', 'Votes A -> mapped back to Answer X', 'open'),
                        ('Rater 2 sees [Y, X]', 'Votes B -> mapped back to Answer X', 'open'),
                        ('Reveal lock', 'Unlocked after 2 ballots · Consistent win', 'open'),
                    ),
                    'strong': 'Both raters chose Answer X even after its screen position flipped.',
                    'text': 'Mapping each vote back to the canonical answer cancels left/right position bias.',
                },
                {
                    'label': 'CIS + SARIF export',
                    'query': 'DebateEngine v0.2.0 · Pydantic v2 schema',
                    'rows': (
                        ('Minority dissent', 'Retained alongside verdict (critic ID stripped)', 'open'),
                        ('CIS & SARIF alert', 'Tracks fixed objections in GitHub Code Scanning', 'open'),
                    ),
                    'strong': 'High-severity objections stay visible in PR CI until a revision actually resolves them.',
                    'text': 'Critique Implementation Score measures revision uptake instead of prose politeness.',
                },
            ),
        },
    },
    'newspulse-cs310': {
        'short_name': 'NewsPulse',
        'short_nav': 'NewsPulse',
        'sky_key': 'newspulse-cs310',
        'cluster': 'research',
        'color': '#1d4996',
        'pigment': '#dde7f7',
        'question': 'Test a forecast without peeking',
        'context_html': (
            'Market sentiment demos often look impressive only because normalization or fitting peeks at future trading days. '
            'For our Northwestern CS 310 team project, I wrote a walk-forward Python backtest fitting strictly on prior dates in '
            + _wiki_note('blog-newspulse-cs310.html', 'Chapter 48')
            + '. I also built the stage-validated command-line pipeline and a static demo comparing runs against an always-up baseline in '
            + _wiki_note('blog-newspulse-02-keep-the-run-together.html', 'Chapter 49')
            + ' and '
            + _wiki_planet('osef-video-evidence', 'OSEF · arXiv v3')
            + '.'
        ),
        'example_lead': (
            'Compute sentiment z-scores across the whole month first, and Monday’s model quietly learns Friday’s rally. '
            'The backtest chart climbs smoothly until live headlines arrive.'
        ),
        'idea_lead': (
            'Move the cutoff forward one trading day at a time: fit on prior dates (< t), score decision-date headlines, and evaluate on day t + lag. '
            'Check schemas between stages and compare against an always-up baseline.'
        ),
        'fig2_caption': 'Walk-forward 3-stage pipeline (sentiment -> correlation -> signal) with strict < t fitting, schema checks, and always-up baseline.',
        'compare_lead': 'Toggle between a leaky full-window split and a strict walk-forward cutoff below.',
        'verified_lead': 'Reproducible via the standalone static fixture demo (newspulse-cs310-demo) and stage-validated CLI independently of our team AWS stack.',
        'notes': (
            ('blog-newspulse-cs310.html', 'The last headline before the cutoff', 48),
            ('blog-newspulse-02-keep-the-run-together.html', 'Keeping a backtest together', 49),
            ('06-evaluation-labels-before-scores.html', 'Where a score hides a mistake', 6),
        ),
        'connections': (
            ('osef-video-evidence', 'Leak-free evaluation protocols'),
            ('llava-gi', 'Catching train-val overlap'),
            ('debate-engine', 'Honest benchmark baselines'),
        ),
        'sandbox': {
            'title': 'Compare a leaky window against a strict walk-forward cutoff',
            'kind': 'route',
            'modes': (
                {
                    'label': 'Leaky split (peeks ahead)',
                    'steps': (
                        ('Scaler & fit', 'Uses Days t-3 .. t+2', 'stop'),
                        ('Score Day t', 'Knows future volatility', 'stop'),
                        ('Backtest lift', 'Artificially inflated', 'warn'),
                    ),
                    'strong': 'Fitting across future trading days hides leakage behind an impressive chart.',
                    'text': 'In live markets, tomorrow’s mean and variance are unavailable when today’s signal runs.',
                },
                {
                    'label': 'Walk-forward (< t only)',
                    'steps': (
                        ('Fit (< t)', 'Prior trading days only', 'pass'),
                        ('Score Day t', 'Decision-date headlines', 'pass'),
                        ('Eval (t + lag)', 'Vs. always-up baseline', 'pass'),
                    ),
                    'strong': 'Each trading day sees strictly earlier history and faces an always-up baseline.',
                    'text': 'Stage schema checks between sentiment, correlation, and signal catch partial caches before scoring.',
                },
            ),
        },
    },
    'wku-overseas-lead-qualification': {
        'short_name': 'Overseas Lead Scorecard',
        'short_nav': 'Overseas Leads',
        'sky_key': 'wku-overseas-lead-qualification',
        'cluster': 'frontend',
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'question': 'Which sales leads merit follow-up?',
        'context_html': (
            'Export sales teams comparing buyer leads across five providers waste hours when stale emails or inflated contact counts bury a strong importer. '
            'As Agent Engineer at Wenzhou-Kean University, I designed a weighted scorecard separating product fit, buyer identity, and contact quality. '
            'I built the review dashboard, CSV templates, and customer relationship management (CRM) mappings demonstrated by the founder, pairing human sign-off from '
            + _wiki_note('blog-email-02-sha256-approval.html', 'Chapter 26')
            + ' with storefront work on '
            + _wiki_planet('spartina-studio', 'Spartina Studio')
            + '.'
        ),
        'example_lead': (
            'Two providers find the same importer: one lists ten outdated email addresses while the other lists one active buyer email. '
            'A single blended score rewards raw volume and sends outreach to dead inboxes.'
        ),
        'idea_lead': (
            'Score product fit, buyer identity, and contact freshness on three separate axes and preserve source URLs in every export. '
            'Hold drafted multilingual quote requests behind human sign-off before sending.'
        ),
        'fig2_caption': 'Five-provider lead ingestion into the separated 3-axis scorecard (product fit, buyer identity, contact quality), source-linked CSV export, and human outreach sign-off.',
        'compare_lead': 'Compare a single blended contact score against the separated 3-axis scorecard on two providers below.',
        'verified_lead': 'Built the proof-of-concept scorecard, review dashboard, CSV templates, and CRM field mappings demonstrated to stakeholders by the project founder across 5 providers.',
        'notes': (
            ('blog-email-02-sha256-approval.html', 'One word after approval', 26),
            ('blog-universal-email-mcp.html', 'A draft and a missing reply', 25),
            ('blog-weflow-08-qualify-one-record.html', 'An empty score column', 18),
        ),
        'connections': (
            ('spartina-studio', '3D product customization'),
            ('artisk-agent-product', 'Structured specialist review UI'),
            ('financial-rag', 'Source-pinned record inspection'),
        ),
        'sandbox': {
            'title': 'Compare two data providers finding the same overseas buyer',
            'kind': 'rooms',
            'modes': (
                {
                    'label': 'Blended count score',
                    'query': 'Single score = product keywords + email count',
                    'rows': (
                        ('Provider A (10 stale emails)', 'Ranked #1 · High volume hides bounces', 'stop'),
                        ('Provider B (1 current email)', 'Ranked #2 · Buried despite clean contact', 'warn'),
                    ),
                    'strong': 'Rewarding raw contact volume promotes stale email lists over real buyers.',
                    'text': 'Sales reps waste hours chasing bounced addresses or discarding strong importers.',
                },
                {
                    'label': 'Separated 3-axis scorecard',
                    'query': 'Product fit · Buyer identity · Contact quality (source kept)',
                    'rows': (
                        ('Product fit & identity', 'Strong match kept on shortlist with source URL', 'open'),
                        ('Contact quality', 'Provider B wins · Stale emails flagged separately', 'open'),
                        ('Outreach draft', 'Held for human sign-off before sending', 'open'),
                    ),
                    'strong': 'A stale email never erases a high-fit buyer, and bad contacts never inflate product fit.',
                    'text': 'Reviewers open the original source link, verify the buyer, and approve outreach manually.',
                },
            ),
        },
    },
    'wku-ecommerce-agent': {
        'short_name': 'E-Commerce Agent Platform',
        'short_nav': 'E-Commerce AI',
        'sky_key': '',
        'cluster': 'rag',
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'question': 'Why stockouts fool demand models',
        'context_html': (
            'Retail teams sharing one catalog across support, inventory, and copywriting hit quiet reorder errors when duplicate codes or stockouts distort demand models. '
            'As AI Technical Lead at Wenzhou-Kean University, I defined the shared catalog search interface and audited nine product codes shared across channels. '
            'I also designed a 50th, 80th, and 90th percentile (P50 / P80 / P90) walk-forward backtest alongside '
            + _wiki_planet('wku-overseas-lead-qualification', 'Overseas Lead Scorecard')
            + ' and '
            + _wiki_note('blog-newspulse-cs310.html', 'Chapter 48')
            + '.'
        ),
        'example_lead': (
            'A store sells its last unit on Monday and records zero sales on Tuesday. '
            'A raw sales log treats Tuesday as zero customer demand, teaching the model to under-order on busy days.'
        ),
        'idea_lead': (
            'Share one catalog search layer across support, inventory, and copy while flagging nine duplicate product codes and stockout days before modeling. '
            'Check how often observed demand stays at or below dated P50, P80, and P90 forecasts.'
        ),
        'fig2_caption': 'Shared catalog search, duplicate-code and stockout flagging, and P50 / P80 / P90 walk-forward quantile calibration.',
        'compare_lead': 'Compare fitting on raw zero-sales logs against flagging stockouts and auditing P90 quantile coverage.',
        'verified_lead': 'Audited 9 duplicate product IDs across 3 workflows (support, inventory, copy) with a dated P50 / P80 / P90 walk-forward evaluation design.',
        'notes': (
            ('blog-newspulse-cs310.html', 'The last headline before the cutoff', 48),
            ('06-evaluation-labels-before-scores.html', 'Where a score hides a mistake', 6),
            ('09-structured-data-rag.html', 'Arithmetic on the wrong rows', 9),
        ),
        'connections': (
            ('wku-overseas-lead-qualification', 'WKU applied AI research'),
            ('spartina-studio', 'Storefront engineering'),
            ('newspulse-cs310', 'Walk-forward backtest calibration'),
        ),
        'sandbox': {
            'title': 'Check how stockout days skew demand forecasts',
            'kind': 'dots',
            'modes': (
                {
                    'label': 'Raw log (stockout = 0)',
                    'passed': 6,
                    'total': 10,
                    'tag': 'Stockout Tuesday treated as 0 demand · 9 duplicate codes unflagged',
                    'strong': 'Treating stockout days as zero demand pulls reorder targets too low.',
                    'text': 'Observed busy-day demand exceeds the forecast far more often than the target 1-in-10 rate.',
                },
                {
                    'label': 'Flagged stockout + P90',
                    'passed': 9,
                    'total': 10,
                    'tag': 'Stockouts & promos flagged · 9 duplicate codes audited · P90 target',
                    'strong': 'A calibrated 90th percentile forecast covers demand about 9 periods in 10.',
                    'text': 'Flagging stockouts, promotions, and duplicate product IDs keeps walk-forward calibration honest.',
                },
            ),
        },
    },
}


def orbit_neighbors(slug):
    """Return (prev_slug, next_slug, prev_label, next_label) for a case slug."""
    if slug in ARCHIVED_ORBIT:
        prev_slug, next_slug = ARCHIVED_ORBIT[slug]
    else:
        idx = ORBIT_ORDER.index(slug)
        prev_slug = ORBIT_ORDER[(idx - 1) % len(ORBIT_ORDER)]
        next_slug = ORBIT_ORDER[(idx + 1) % len(ORBIT_ORDER)]
    prev_label = (
        ORBIT_LINK_LABELS.get((prev_slug, slug))
        or ORBIT_LINK_LABELS.get((slug, prev_slug))
        or 'Shared architecture'
    )
    next_label = (
        ORBIT_LINK_LABELS.get((slug, next_slug))
        or ORBIT_LINK_LABELS.get((next_slug, slug))
        or 'Shared architecture'
    )
    return prev_slug, next_slug, prev_label, next_label


def _horizon_planet_svg(slug, side, ringed=False):
    """Render a crisp hand-drawn partial planet SVG peeking out of the left or right edge."""
    pat_id = f'hp-{side}-{slug}'
    clip_id = f'hc-{side}-{slug}'
    cx = 6 if side == 'prev' else 106
    cy = 74
    r = 56
    shadow_dx = 5 if side == 'prev' else -5
    tilt = -18 if side == 'prev' else 18
    crescent_x = cx - 12 if side == 'prev' else cx + 12
    crater_x = cx + 22 if side == 'prev' else cx - 22
    crater2_x = cx + 34 if side == 'prev' else cx - 34
    moon_x = cx + 62 if side == 'prev' else cx - 62
    moon_y = cy - 19
    back_ring = (
        f'<ellipse cx="{cx}" cy="{cy}" rx="86" ry="23" '
        f'transform="rotate({tilt} {cx} {cy})" fill="none" '
        f'stroke="var(--wing-ink)" stroke-opacity=".28" stroke-width="1.35" stroke-dasharray="4 4"/>'
    )
    front_ring = (
        f'<path d="M {cx - 84} {cy} A 84 22 {tilt} 0 0 {cx + 84} {cy}" '
        f'fill="none" stroke="var(--wing-ink)" stroke-opacity="{".72" if ringed else ".42"}" '
        f'stroke-width="{"2.1" if ringed else "1.3"}" stroke-linecap="round"/>'
    )
    return (
        f'<svg viewBox="0 0 112 148" width="112" height="148" aria-hidden="true">'
        f'<defs>'
        f'<pattern id="{pat_id}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-32)">'
        f'<line x1="0" y1="0" x2="0" y2="7" stroke="var(--wing-ink)" stroke-opacity=".22" stroke-width="1.5"/>'
        f'</pattern>'
        f'<clipPath id="{clip_id}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
        f'</defs>'
        f'<circle cx="{cx + shadow_dx}" cy="{cy + 5}" r="{r}" fill="rgba(18,20,23,.07)"/>'
        f'{back_ring}'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="var(--wing-pigment)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{pat_id})"/>'
        f'<g clip-path="url(#{clip_id})">'
        f'<circle cx="{crescent_x}" cy="{cy + 14}" r="{r + 4}" fill="var(--wing-ink)" fill-opacity=".14"/>'
        f'<path d="M {cx - 54} {cy - 18} Q {cx} {cy - 4} {cx + 54} {cy - 20}" '
        f'fill="none" stroke="var(--wing-ink)" stroke-opacity=".26" stroke-width="1.2"/>'
        f'<path d="M {cx - 56} {cy + 16} Q {cx} {cy + 28} {cx + 56} {cy + 12}" '
        f'fill="none" stroke="var(--wing-ink)" stroke-opacity=".22" stroke-width="1.15"/>'
        f'<circle cx="{crater_x}" cy="{cy - 18}" r="6.5" fill="#fdfdfb" fill-opacity=".78"/>'
        f'<circle cx="{crater2_x}" cy="{cy + 4}" r="3.2" fill="#fdfdfb" fill-opacity=".72"/>'
        f'</g>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="var(--wing-ink)" stroke-width="1.95"/>'
        f'<circle cx="{cx + (1 if side == "prev" else -1)}" cy="{cy - 1}" r="{r - 1.5}" '
        f'fill="none" stroke="var(--wing-ink)" stroke-opacity=".35" stroke-width="1"/>'
        f'{front_ring}'
        f'<circle cx="{moon_x}" cy="{moon_y}" r="4.2" fill="#fdfdfb" stroke="var(--wing-ink)" stroke-width="1.45"/>'
        f'</svg>'
    )


def _render_sandbox_state(kind, mode):
    if kind == 'route':
        steps_html = ''.join(
            f'<li class="sb-node is-{st}"><small>{escape(head)}</small><b>{escape(val)}</b></li>'
            for head, val, st in mode['steps']
        )
        replay_html = ''
        if mode.get('replay_steps'):
            r_steps = ''.join(
                f'<li class="sb-node is-{st}"><small>{escape(head)}</small><b>{escape(val)}</b></li>'
                for head, val, st in mode['replay_steps']
            )
            replay_html = (
                f'<div class="sb-replay-panel" hidden>'
                f'<ol class="sb-route">{r_steps}</ol>'
                f'<p class="sb-explain"><strong>{escape(mode["replay_strong"])}</strong> {escape(mode["replay_text"])}</p>'
                f'</div>'
                f'<button type="button" class="sb-replay-btn" data-replay-label="{escape(mode["replay_label"], quote=True)}">'
                f'{escape(mode["replay_label"])}</button>'
            )
        return (
            f'<div class="sb-primary">'
            f'<ol class="sb-route">{steps_html}</ol>'
            f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
            f'</div>{replay_html}'
        )

    if kind == 'rooms':
        rows_html = ''.join(
            f'<div class="sb-room is-{st}"><b>{escape(name)}</b><span>{escape(desc)}</span></div>'
            for name, desc, st in mode['rows']
        )
        return (
            f'<div class="sb-rooms"><small class="sb-query">{escape(mode["query"])}</small>{rows_html}</div>'
            f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
        )

    if kind == 'table_share':
        c0 = ' class="is-chosen"' if mode['col'] == 0 else ''
        c1 = ' class="is-chosen"' if mode['col'] == 1 else ''
        row3_cls = ' class="is-dropped"' if mode['dropped'] else ''
        v0, v1, v2 = mode['vals']
        return (
            '<div class="sb-table-wrap">'
            '<table class="sb-table"><caption>Horizon Photonics · revenue by division ($ millions)</caption>'
            '<thead><tr><th>Division</th><th>Jan 2025</th><th>Jan 2024</th></tr></thead>'
            '<tbody>'
            f'<tr><th>Data Center Compute</th><td{c0}>$11,240</td><td{c1}>$6,530</td></tr>'
            '<tr><th>Networking</th><td>$2,190</td><td>$1,810</td></tr>'
            f'<tr{row3_cls}><th>Sovereign Cloud</th><td>$1,390</td><td>$1,070</td></tr>'
            '</tbody></table>'
            '<div class="sb-share-block">'
            f'<div class="sb-share-head"><span>{escape(mode["eq"])}</span><strong>{escape(mode["share_pct"])}</strong></div>'
            '<div class="sb-share-bar" aria-hidden="true">'
            f'<span class="sb-seg-a" style="width:{mode["share_w"]}"></span>'
            f'<span class="sb-seg-b" style="width:{mode["other_w"]}"></span>'
            '</div>'
            '<div class="sb-share-legend">'
            f'<span>Data Center Compute ({escape(v0)})</span>'
            f'<span>Networking ({escape(v1)})</span>'
            f'<span{row3_cls}>Sovereign Cloud ({escape(v2)})</span>'
            '</div></div></div>'
            f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
        )

    if kind == 'case3d':
        badges = ''.join(
            f'<span class="sb-badge is-{st}"><em>{escape(k)}</em> {escape(v)}</span>'
            for k, v, st in mode['badges']
        )
        mid = mode['mode_id']
        yaw = mode['yaw']
        pitch = mode['pitch']
        return (
            f'<div class="sb-case3d is-{mid}" style="--yaw:{yaw}deg;--pitch:{pitch}deg">'
            '<div class="sb-stage3d">'
            '<div class="sb-phone-card">'
            '<div class="sb-camera-island"><span class="sb-lens"></span><span class="sb-lens"></span><span class="sb-lens"></span><span class="sb-rim-tag">Raised rim</span></div>'
            '<div class="sb-glare" aria-hidden="true"></div>'
            '<div class="sb-phone-art"><span>Spartina Studio</span><small>3D PBR · TPU Edge</small></div>'
            '</div>'
            '<div class="sb-contact-shadow" aria-hidden="true"></div>'
            '</div>'
            '<div class="sb-case3d-meta">'
            f'<div class="sb-badges">{badges}</div>'
            f'<label class="sb-angle-control"><span>Viewing angle <output data-angle-out>{yaw}°</output></span>'
            f'<input type="range" min="-32" max="32" value="{yaw}" data-angle-slider aria-label="Rotate 3D phone case preview"></label>'
            '</div></div>'
            f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
        )

    if kind == 'bars':
        bars_html = ''.join(
            '<div class="sb-bar-row">'
            f'<div class="sb-bar-head"><span>{escape(label)}</span><b>{escape(val)}</b></div>'
            f'<div class="sb-bar-track"><span class="sb-bar-fill is-{st}" style="width:{width}"></span></div>'
            '</div>'
            for label, val, width, st in mode['bars']
        )
        return (
            f'<div class="sb-bars">{bars_html}</div>'
            f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
        )

    if kind == 'dots':
        passed = mode['passed']
        total = mode['total']
        dots = ''.join(
            '<i class="ok" aria-hidden="true"></i>' if i < passed else '<i aria-hidden="true"></i>'
            for i in range(total)
        )
        return (
            '<div class="sb-dots-panel">'
            f'<div class="sb-dots-head"><span>{escape(mode["tag"])}</span><b>{passed} / {total}</b></div>'
            f'<div class="sb-dots" role="img" aria-label="{passed} of {total} passed">{dots}</div>'
            '</div>'
            f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
        )

    raise ValueError('Unknown sandbox kind: ' + kind)


def _render_sandbox(slug, meta):
    sb = meta['sandbox']
    buttons = ''.join(
        f'<button type="button" data-sb-btn="{i}" aria-pressed="{"true" if i == 0 else "false"}">'
        f'{escape(m["label"])}</button>'
        for i, m in enumerate(sb['modes'])
    )
    states = ''.join(
        f'<div class="sb-state" data-sb-state="{i}"{"" if i == 0 else " hidden"}>'
        f'{_render_sandbox_state(sb["kind"], m)}</div>'
        for i, m in enumerate(sb['modes'])
    )
    return (
        f'<figure class="case-sandbox" data-sandbox="{slug}">'
        '<div class="sb-bar">'
        f'<span class="sb-title">{escape(sb["title"])}</span>'
        f'<div class="sb-toggle" role="group" aria-label="Choose a condition">{buttons}</div>'
        '</div>'
        f'<div class="sb-body" aria-live="polite" aria-atomic="true">{states}</div>'
        '</figure>'
    )


def _render_wings_and_bars(slug, meta):
    prev_slug, next_slug, prev_label, next_label = orbit_neighbors(slug)
    prev_meta = CASE_META[prev_slug]
    next_meta = CASE_META[next_slug]
    sky_href = f'../index.html#sky-{meta["sky_key"]}' if meta['sky_key'] else '../index.html#sky'

    orbital_bar = (
        '<nav class="orbital-bar" aria-label="Planetary orbit navigation">'
        f'<a class="orbital-bar-link is-prev" href="{prev_slug}.html">'
        f'<span aria-hidden="true">←</span><span>{escape(prev_meta["short_nav"])}</span></a>'
        f'<a class="orbital-bar-hub" href="{sky_href}">◎ 3D Orbit</a>'
        f'<a class="orbital-bar-link is-next" href="{next_slug}.html">'
        f'<span>{escape(next_meta["short_nav"])}</span><span aria-hidden="true">→</span></a>'
        '</nav>'
    )

    note_items = ''.join(
        f'<li><a class="wiki" href="{BOOK}{url}" data-peek-note="{url}">'
        f'<span class="note-num">Ch. {num:02d}</span><span class="note-title">{escape(title)}</span></a></li>'
        for url, title, num in meta['notes']
    )
    conn_items = ''.join(
        f'<li><a href="{target}.html" data-peek-planet="{target}" data-peek-thumb="../{target}.svg" '
        f'data-caption="{escape(CASE_META[target]["question"], quote=True)}">'
        f'<span class="planet-dot" style="--dot-ink:{CASE_META[target]["color"]};--dot-fill:{CASE_META[target]["pigment"]}" aria-hidden="true"></span>'
        f'<span class="conn-copy"><strong>{escape(CASE_META[target]["short_name"])}</strong>'
        f'<small>{escape(edge_label)}</small></span></a></li>'
        for target, edge_label in meta['connections']
    )

    left_wing = (
        '<aside class="planet-wing wing-prev" aria-label="Previous planet and reading outline">'
        f'<a class="horizon-planet is-prev" href="{prev_slug}.html" '
        f'data-peek-planet="{prev_slug}" data-peek-thumb="../{prev_slug}.svg" '
        f'data-caption="{escape(prev_meta["question"], quote=True)}" '
        f'style="--wing-ink:{prev_meta["color"]};--wing-pigment:{prev_meta["pigment"]}">'
        f'<div class="horizon-arc">{_horizon_planet_svg(prev_slug, "prev", prev_meta.get("ringed", False))}</div>'
        '<div class="horizon-meta">'
        '<span class="horizon-dir">← Orbit West</span>'
        f'<strong class="horizon-name">{escape(prev_meta["short_name"])}</strong>'
        f'<span class="horizon-q">{escape(prev_meta["question"])}</span>'
        f'<span class="horizon-pill">{escape(prev_label)}</span>'
        '</div></a>'
        '<div class="wing-sticky">'
        '<nav class="planet-outline" aria-label="On this planet">'
        '<div class="wing-heading">On this planet</div>'
        '<ol class="outline-milestones">'
        '<li><a href="#sec-context" data-role="c"><span class="role-dot" aria-hidden="true"></span>Context</a></li>'
        '<li><a href="#sec-example" data-role="e"><span class="role-dot" aria-hidden="true"></span>Example</a></li>'
        '<li><a href="#sec-idea" data-role="d"><span class="role-dot" aria-hidden="true"></span>Idea</a></li>'
        '<li><a href="#sec-compare" data-role="t"><span class="role-dot" aria-hidden="true"></span>Try It</a></li>'
        '<li><a href="#sec-verified" data-role="v"><span class="role-dot" aria-hidden="true"></span>Verified</a></li>'
        '</ol>'
        '<div class="tag-spotlight" role="group" aria-label="Spotlight sections by learning tag">'
        '<span class="spotlight-label">Spotlight tag</span>'
        '<div class="spotlight-pills">'
        '<button type="button" data-filter-role="c" data-role="c" aria-pressed="false">Context</button>'
        '<button type="button" data-filter-role="e" data-role="e" aria-pressed="false">Example</button>'
        '<button type="button" data-filter-role="d" data-role="d" aria-pressed="false">Idea</button>'
        '<button type="button" data-filter-role="t" data-role="t" aria-pressed="false">Try It</button>'
        '<button type="button" data-filter-role="v" data-role="v" aria-pressed="false">Verified</button>'
        '</div></div>'
        '<div class="local-constellation">'
        '<div class="wing-heading">Local constellation</div>'
        f'<div class="constellation-slot" data-constellation="{slug}" '
        f'data-planet-name="{escape(meta["short_nav"], quote=True)}" '
        f'data-planet-color="{meta["color"]}" data-planet-pigment="{meta["pigment"]}">'
        '<p class="constellation-fallback">Connected planets and linked handbook chapters appear in orbit.</p>'
        '</div></div>'
        '</nav></div></aside>'
    )

    right_wing = (
        '<aside class="planet-wing wing-next" aria-label="Next planet and knowledge graph">'
        f'<a class="horizon-planet is-next" href="{next_slug}.html" '
        f'data-peek-planet="{next_slug}" data-peek-thumb="../{next_slug}.svg" '
        f'data-caption="{escape(next_meta["question"], quote=True)}" '
        f'style="--wing-ink:{next_meta["color"]};--wing-pigment:{next_meta["pigment"]}">'
        '<div class="horizon-meta">'
        '<span class="horizon-dir">Orbit East →</span>'
        f'<strong class="horizon-name">{escape(next_meta["short_name"])}</strong>'
        f'<span class="horizon-q">{escape(next_meta["question"])}</span>'
        f'<span class="horizon-pill">{escape(next_label)}</span>'
        '</div>'
        f'<div class="horizon-arc">{_horizon_planet_svg(next_slug, "next", next_meta.get("ringed", False))}</div></a>'
        '<div class="wing-sticky">'
        '<div class="planet-graph-panel">'
        '<div class="graph-block">'
        '<div class="wing-heading">Linked Engineering Notes <small>(Moons)</small></div>'
        f'<ul class="graph-list note-links">{note_items}</ul>'
        '</div>'
        '<div class="graph-block">'
        '<div class="wing-heading">Connected Planets <small>(Backlinks &amp; Outlinks)</small></div>'
        f'<ul class="graph-list planet-links">{conn_items}</ul>'
        '</div>'
        f'<a class="cosmic-cta" href="{sky_href}">'
        '<span class="cosmic-cta-orb" aria-hidden="true"></span>'
        '<span>Explore in 3D Knowledge Universe ↗</span></a>'
        '</div></div></aside>'
    )

    mobile_drawer = (
        '<details class="mobile-connections">'
        '<summary>Linked notes, connected planets &amp; 3D orbit</summary>'
        '<div class="mobile-connections-body">'
        '<div class="graph-block">'
        '<div class="wing-heading">Linked Engineering Notes (Moons)</div>'
        f'<ul class="graph-list note-links">{note_items}</ul>'
        '</div>'
        '<div class="graph-block">'
        '<div class="wing-heading">Connected Planets</div>'
        f'<ul class="graph-list planet-links">{conn_items}</ul>'
        '</div>'
        f'<a class="cosmic-cta" href="{sky_href}">'
        '<span class="cosmic-cta-orb" aria-hidden="true"></span>'
        '<span>Explore in 3D Knowledge Universe ↗</span></a>'
        '</div></details>'
    )

    return orbital_bar, left_wing, right_wing, mobile_drawer


def _pop_section(html, pattern):
    match = re.search(pattern, html, re.S)
    if not match:
        return '', html
    return match.group(0), html[:match.start()] + html[match.end():]


def revise(text, slug, work):
    title, role, caption = CASES[slug]
    meta = CASE_META[slug]
    title_esc, caption_esc = escape(title), escape(caption)
    fig2_caption_esc = escape(meta['fig2_caption'])

    if work:
        text = re.sub(
            r'<p class="brief-breadcrumb">.*?</p>',
            lambda _: f'<p class="brief-breadcrumb"><a href="../index.html#{work.key}">{escape(work.title)}</a> / {escape(work.subject)}</p>',
            text,
            count=1,
            flags=re.S,
        )
    text = re.sub(r'<title>.*?</title>', f'<title>{title_esc} · Zhentong Ye</title>', text, count=1)
    text = re.sub(r'(<h1[^>]*>).*?</h1>', lambda m: m[1] + title_esc + '</h1>', text, count=1, flags=re.S)
    text = re.sub(r'<p class="(?:hero-intro|case-path-link)">.*?</p>', '', text, flags=re.S)
    text = text.replace('Practicum contributor (Forge) &amp; author (CS 496)', 'Northwestern Forge contributor · CS 496 prototype author')
    text = text.replace('Builder · Zhentong Ye', 'Independent project')

    if not work:
        if slug in {'artisk-agent-product', 'qwen-tool-call-controller', 'wku-ecommerce-agent', 'wku-overseas-lead-qualification'}:
            link = re.search(r'<div class="hero-actions">(.*?)</div>', text, re.S)
            if link:
                dest = re.search(r'href="([^"]+)"', link[1])[1]
                label = {
                    'artisk-agent-product': 'Related project · Search a financial report',
                    'qwen-tool-call-controller': 'Related project · Running a large model locally',
                    'wku-ecommerce-agent': 'Related project · Checking sales leads',
                    'wku-overseas-lead-qualification': 'Related project · 3D product customization',
                }[slug]
                text = text.replace(link[0], '').replace(
                    '<a class="return"',
                    f'<a class="related-case" href="{dest}">{label} →</a><a class="return"',
                    1,
                )

        def more_links(m):
            actions = re.findall(r'<a .*?</a>', m[1], re.S)
            if not actions:
                return m[0]
            if slug == 'heterogeneous-systems':
                actions.insert(0, '<a href="../blog-strata-01-moe-offload.html">Where the model fits →</a>')
            if slug == 'osef-video-evidence':
                actions.sort(key=lambda a: 'arxiv.org/abs/2607.29401v3' not in a)
            first = re.sub(r' class="primary-link"', '', actions.pop(0))
            first = re.sub(r'\s*<span>→</span>', ' →', first)
            first = first.replace('<a ', '<a class="primary-link" ', 1)
            first = re.sub(r'Read Part [IVX]+', 'Read my notes', first)
            extra = '<details><summary>More links</summary><div>' + ''.join(actions) + '</div></details>' if actions else ''
            return '<div class="hero-actions">' + first + extra + '</div>'

        text = re.sub(r'<div class="hero-actions">(.*?)</div>', more_links, text, count=1, flags=re.S)

    scope_block, text = _pop_section(text, r'<section [^>]*id="project-scope"[^>]*>.*?</section>')
    if scope_block:
        scope_block = re.sub(
            r'(<p class="course-bridge showcase-boundary">).*?</p>',
            lambda m: m[1] + meta['context_html'] + '</p>',
            scope_block,
            count=1,
            flags=re.S,
        )
    else:
        scope_block = (
            '<section class="portfolio-section" id="project-scope" aria-label="Scope and attribution">'
            '<div class="section-heading"><h2>My role</h2></div>'
            f'<p class="course-bridge showcase-boundary">{meta["context_html"]}</p></section>'
        )

    content_m = re.search(r'(<div class="case-reading-content">)(.*?)(</div>\s*</main>)', text, re.S)
    if not content_m:
        raise ValueError('Missing case-reading-content for ' + slug)
    body = content_m.group(2)

    body = re.sub(r'<nav class="case-reading-nav".*?</nav>', '', body, count=1, flags=re.S)

    tail_m = re.search(
        r'(<nav class="pair".*?</nav>|<a class="related-case".*?</a>\s*<a class="return".*?</a>|<a class="return".*?</a>)\s*$',
        body,
        re.S,
    )
    tail_nav = tail_m.group(1) if tail_m else ''
    if tail_m:
        body = body[:tail_m.start()]

    summary_block, body = _pop_section(body, r'<section [^>]*id="project-summary"[^>]*>.*?</section>')
    if not summary_block:
        raise ValueError('Missing overview for ' + slug)
    primary_fig_block, body = _pop_section(body, r'<section [^>]*id="project-figure"[^>]*>.*?</section>')
    secondary_fig_block, body = _pop_section(body, r'<section [^>]*id="related-figure"[^>]*>.*?</section>')
    decomp_block, body = _pop_section(body, r'<section [^>]*project-decomposition-section[^>]*>.*?</section>')
    decisions_block, body = _pop_section(body, r'<section [^>]*aria-labelledby="decisions-title"[^>]*>.*?</section>')
    leftover_sections = body.strip()

    compact = ''
    if slug in {'qwen-tool-call-controller', 'wku-ecommerce-agent'}:
        tests = slug == 'qwen-tool-call-controller'
        samples = (
            [('Direct prompt', 0, 7), ('With controller', 7, 7), ('New tasks', 7, 10)]
            if tests else [('Demand within forecast', 9, 10)]
        )
        label = 'Tests passed' if tests else 'Illustrative target'
        compact = f'<div class="phone-score"><strong>{label}</strong>'
        for stage, passed, total in samples:
            marks = ''.join('<i class="ok"></i>' if i < passed else '<i></i>' for i in range(total))
            compact += (
                f'<div><span>{stage}</span><b>{passed} / {total}</b></div>'
                f'<div class="dots" aria-hidden="true">{marks}</div>'
            )
        compact += '<small>' + (
            'A cross marks a failed test.' if tests else 'The cross marks a day when demand exceeds the forecast.'
        ) + '</small></div>'

    fig1_html = (
        '<figure class="sketch">'
        '<div class="sketch-scroll" role="region" aria-label="Problem illustration" tabindex="0">'
        f'<a href="../{slug}.svg" aria-label="Open the full drawing"><img src="../{slug}.svg" alt="{caption_esc}"></a>'
        '</div>'
        f'{compact}'
        f'<figcaption>{caption_esc} <a download href="../{slug}.excalidraw">Edit in Excalidraw ↓</a></figcaption>'
        '</figure>'
    )

    fig2_html = (
        '<figure class="sketch sketch-flow">'
        '<div class="sketch-scroll" role="region" aria-label="System flow diagram" tabindex="0">'
        f'<a href="../{slug}-flow.svg" aria-label="Open the full system flow diagram">'
        f'<img src="../{slug}-flow.svg" alt="{fig2_caption_esc}"></a>'
        '</div>'
        f'<figcaption>{fig2_caption_esc} <a download href="../{slug}-flow.excalidraw">Edit in Excalidraw ↓</a></figcaption>'
        '</figure>'
    )

    deep_figures_html = ''.join(b for b in (primary_fig_block, secondary_fig_block) if b)
    if deep_figures_html and slug in {'agent-continue', 'weflow-harness', 'zebra-techdocs', 'debate-engine', 'heterogeneous-systems', 'financial-rag'}:
        deep_figures_html = (
            '<details class="technical-figures"><summary>Explore the detailed diagrams</summary>'
            f'{deep_figures_html}</details>'
        )

    tech_drawer_html = ''
    if decomp_block:
        tech_drawer_html = (
            '<details class="tech-drawer">'
            '<summary>System components &amp; code contract</summary>'
            f'<div class="tech-drawer-body">{decomp_block}</div>'
            '</details>'
        )

    orbital_bar, left_wing, right_wing, mobile_drawer = _render_wings_and_bars(slug, meta)

    five_sections = (
        '<section class="passage" data-role="c" id="sec-context">'
        '<header class="tagline"><span class="tag">Context</span>'
        '<span class="tagline-hint">Who needed this &amp; what I built</span></header>'
        f'{scope_block}'
        '</section>'

        '<section class="passage" data-role="e" id="sec-example">'
        '<header class="tagline"><span class="tag">Example</span>'
        '<span class="tagline-hint">What breaks before the fix</span></header>'
        f'<p class="passage-lead">{escape(meta["example_lead"])}</p>'
        f'{fig1_html}'
        '</section>'

        '<section class="passage" data-role="d" id="sec-idea">'
        '<header class="tagline"><span class="tag">Idea</span>'
        '<span class="tagline-hint">How the mechanism works</span></header>'
        f'<p class="passage-lead">{escape(meta["idea_lead"])}</p>'
        f'{fig2_html}'
        f'{deep_figures_html}'
        '</section>'

        '<section class="passage" data-role="t" id="sec-compare">'
        '<header class="tagline"><span class="tag">Try It</span>'
        '<span class="tagline-hint">Flip a condition and watch what changes</span></header>'
        f'<p class="passage-lead">{escape(meta["compare_lead"])}</p>'
        f'{_render_sandbox(slug, meta)}'
        '</section>'

        '<section class="passage" data-role="v" id="sec-verified">'
        '<header class="tagline"><span class="tag">Verified</span>'
        '<span class="tagline-hint">Measured results, design decisions &amp; code contract</span></header>'
        f'<p class="passage-lead">{escape(meta["verified_lead"])}</p>{_source_link(slug)}'
        f'{summary_block}'
        f'{decisions_block}'
        f'{leftover_sections}'
        f'{tech_drawer_html}'
        '</section>'
        f'{mobile_drawer}'
        f'{tail_nav}'
    )

    text = text[:content_m.start()] + content_m.group(1) + five_sections + content_m.group(3) + text[content_m.end():]

    desk_open = (
        f'{orbital_bar}'
        f'<div class="planet-desk" data-slug="{slug}" data-sky-key="{meta["sky_key"]}" '
        f'style="--planet-ink:{meta["color"]};--planet-pigment:{meta["pigment"]}">'
        f'{left_wing}'
    )
    desk_close = f'{right_wing}</div>'

    text = re.sub(
        r'(<main class="portfolio-main"[^>]*>)',
        lambda m: desk_open + m.group(1),
        text,
        count=1,
    )
    text = re.sub(
        r'(</main>)',
        lambda m: m.group(1) + desk_close,
        text,
        count=1,
    )
    return text
