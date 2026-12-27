"""Planetary Horizon case-study copy, 5-tag structure, and 16 interactive sandboxes."""
from html import escape
import re

from visual_resume import BOOK, QWEN_RUNS, BRUSH_UNDERLINE_SVG, WEFLOW_READERS, WEFLOW_SEARCH, ZEBRA_GUIDES, weflow_rooms

CASE_H1_ACCENTS = {
    'agent-continue': 'browser to Linux',
    'artisk-agent-product': 'four specialists',
    'browser-rag-evidence-inspector': 'the right PDF',
    'cs496-support-evidence-gate': 'suggesting a fix',
    'debate-engine': 'change a review?',
    'financial-rag': 'financial answer',
    'heterogeneous-systems': 'system memory',
    'llava-gi': 'medical dataset',
    'newspulse-cs310': 'yesterday’s news',
    'osef-video-evidence': 'an action plan',
    'qwen-tool-call-controller': 'calls Python',
    'spartina-studio': 'before ordering',
    'weflow-harness': 'in WeFlow?',
    'wku-ecommerce-agent': 'busy days',
    'wku-overseas-lead-qualification': 'a second look?',
    'zebra-techdocs': 'for a scanner',
}


def _format_case_h1(title, slug):
    phrase = CASE_H1_ACCENTS.get(slug)
    if phrase and phrase in title:
        before, after = title.split(phrase, 1)
        return (
            f'{escape(before)}'
            f'<em class="brush-accent">{escape(phrase)}{BRUSH_UNDERLINE_SVG}</em>'
            f'{escape(after)}'
        )
    return escape(title)

from build_universe_graph import ARCHIVED, ORBIT_ORDER, SATELLITES

ARCHIVED_ORBIT = {k: (v['prev'], v['next']) for k, v in ARCHIVED.items()}

ORBIT_LINK_LABELS = {('agent-continue', 'grass'): 'Missing replies',
 ('grass', 'qwen-tool-call-controller'): 'Checking a result',
 ('agent-continue', 'qwen-tool-call-controller'): 'Tool calls',
 ('qwen-tool-call-controller', 'heterogeneous-systems'): 'Local serving',
 ('heterogeneous-systems', 'weflow-harness'): 'Model access',
 ('weflow-harness', 'financial-rag'): 'Source selection',
 ('financial-rag', 'browser-rag-evidence-inspector'): 'Document state',
 ('browser-rag-evidence-inspector', 'zebra-techdocs'): 'Matching evidence',
 ('zebra-techdocs', 'cs496-support-evidence-gate'): 'Version checks',
 ('cs496-support-evidence-gate', 'artisk-agent-product'): 'Case handoff',
 ('artisk-agent-product', 'debate-engine'): 'Personal review',
 ('debate-engine', 'wku-overseas-lead-qualification'): 'Approval',
 ('wku-overseas-lead-qualification', 'agent-continue'): 'Tool execution'}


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
        'Check a command',
        'Windows rejects the key before the command leaves for Linux.',
    ),
    'artisk-agent-product': (
        'One case history for four specialists',
        'Follow a handoff',
        'With the note in view, the specialist can ask for a date and spare the customer a second upload.',
    ),
    'browser-rag-evidence-inspector': (
        'Keeping search highlights on the right PDF',
        'Switch PDFs',
        'File B is open when the reply for file A arrives. The viewer leaves B untouched.',
    ),
    'cs496-support-evidence-gate': (
        'Checking a device before suggesting a fix',
        'Change the version',
        'If the version is missing, the assistant asks for it. If the guide covers a different version, the assistant stops.',
    ),
    'debate-engine': (
        'Does the order of two answers change a review?',
        'Swap the answers',
        'The reviewer sees both answers in swapped order with authors hidden. Each vote maps back to the original answer before comparison.',
    ),
    'financial-rag': (
        'Finding the number behind a financial answer',
        'Change the year',
        'Both fiscal years share one table row, so the column heading anchors which figure enters the ratio.',
    ),
    'heterogeneous-systems': (
        'Sharing a 125B model between GPU and system memory',
        'Compare memory limits',
        'Keeping rarely used experts in 250 GiB system memory leaves room on the 24 GiB GPU for the active conversation.',
    ),
    'llava-gi': (
        'Finding repeated images in a medical dataset',
        'Track one image',
        'A new question can reuse a familiar endoscopy frame. Splitting the dataset by question alone hides that overlap.',
    ),
    'newspulse-cs310': (
        'Testing a forecast with yesterday’s news',
        'Move the cutoff',
        'The backtest uses earlier daily scores to judge the next one. A daily total cannot tell us which headlines a reader saw at 4 p.m.',
    ),
    'osef-video-evidence': (
        'OSEF finds the video clips behind an action plan',
        'Compare clip scores',
        'The prediction stays fixed. Moving the reference interval changes how much of the predicted clip counts as a match.',
    ),
    'qwen-tool-call-controller': (
        'When Qwen calls Python',
        'Compare test runs',
        'The first two runs used the same seven tasks. The last used ten new ones. Tasks 4, 5 and 7 gave wrong answers without a single tool error.',
    ),
    'spartina-studio': (
        'Inspecting a custom 3D phone case before ordering',
        'Tilt the case',
        'The raised lip is easier to see at an angle.',
    ),
    'weflow-harness': (
        'Who can see the shipping date in WeFlow?',
        'Switch roles',
        'If a search keeps just one result and Training takes that spot, removing the private message leaves the reader with nothing.',
    ),
    'wku-ecommerce-agent': (
        'Planning stock for unusually busy days',
        'Check a forecast',
        'A calibrated 90th-percentile forecast covers realized demand on roughly nine of ten days.',
    ),
    'wku-overseas-lead-qualification': (
        'Which sales leads deserve a second look?',
        'Compare two lists',
        'A strong product match can arrive with an outdated email address. The scorecard keeps those checks separate.',
    ),
    'zebra-techdocs': (
        'Finding the right Zebra guide for a scanner',
        'Compare manuals',
        'The two tables differ. Neither tells us which DataWedge build runs on the scanner.',
    ),
}


WEFLOW_CODE = 'https://github.com/1235357/weflow-harness/blob/32265efa25b1c90504a351455753a22de956d583/'

SOURCE_LINKS = {
    'financial-rag': ('See why the right page can give the wrong year', 'https://github.com/1235357/nvidia-financial-rag/blob/f5b2e34d726cdb8d7b5c1bbdfc20c8e714156d49/docs/fiscal-year-check.md'),
    'cs496-support-evidence-gate': ('Read the v0.17.0 side panel notes', 'https://github.com/1235357/cs496-evidence-agent/blob/55c6c1b/README.md'),
    'agent-continue': ('See the v6.3.0 scheduler tests', 'https://github.com/Spartina-Technology/agent-continue/blob/v6.3.0/tests/task-pool-tests.mjs'),
    'weflow-harness': ('Hybrid search · Python keyword step', WEFLOW_CODE + 'weflow/rag/engine.py#L443-L465'),
    'zebra-techdocs': ('See the ten-question replay', 'https://1235357.github.io/zebra-public-site-archive/extension.html'),
}


def _source_link(slug: str) -> str:
    if slug not in SOURCE_LINKS:
        return ''
    label, href = SOURCE_LINKS[slug]
    link = f'<a class="wiki" href="{escape(href)}">{escape(label)} ↗</a>'
    if slug != 'weflow-harness':
        return f'<p>{link}</p>'
    browser = WEFLOW_CODE + 'weflow_site/lab/engines/retrieval-engine.mjs#L120-L150'
    return (
        '<table class="notice-check">'
        '<caption>One public notice, two searches</caption>'
        '<thead><tr><th scope="col">Private messages</th><th scope="col">Browser lab</th>'
        '<th scope="col">Python</th></tr></thead>'
        '<tbody><tr><th scope="row">39</th><td>Found</td><td>Found</td></tr>'
        '<tr><th scope="row">40</th><td>Found</td><td class="miss">Missing</td></tr></tbody></table>'
        '<p class="passage-lead">The lab searched the messages the customer could read. '
        'In the second Python run, all 40 places went to private messages. '
        'The query leaves the order open, so a different batch can include the notice.</p>'
        '<p class="notice-sources">'
        + _wiki_note('blog-weflow-02-rbac-ledger.html', 'Follow the notice through the search')
        + f'{link}<a class="wiki" href="{browser}">Browser search ↗</a></p>'
    )


CASE_META = {
    'agent-continue': {
        'short_name': 'Agent Continue',
        'short_nav': 'Agent Continue',
        'sky_key': 'agent-continue',
        'cluster': 'agents',
        'color': '#002fa7',
        'pigment': '#dce6fa',
        'question': 'Why is the command waiting?',
        'example_label': 'A connected browser and a waiting command',
        'context_html': (
            'The browser said “connected,” but my command was still waiting. I started the extension and worked with coding agents on the Windows bridge to show '
            + _wiki_note('blog-ac-03-l1-l6-recovery.html', 'where a command stopped')
            + '.'
        ),
        'further_reading': (
            'The scheduler I built with coding agents handles up to eight chats per profile. It can pick up to three chats at once. After picking one, it waits at least 1.2 seconds before picking another for the same site. Quiet hours can still stop a selected chat before it sends a request. What happens when two browsers on the same computer run out of memory together? In v6.7.0 the bridge coordinates when they can resume work. For a different kind of delay, see '
            + _wiki_planet('heterogeneous-systems', 'Heterogeneous Systems')
            + '.'
        ),
        'example_lead': (
            'A green light means the browser can reach Windows. The command '
            'can still stop there if the key is wrong or the bridge is paused.'
        ),
        'idea_lead': (
            'A 200 response to the self-test means the report arrived. Read the checks inside it. '
            'A command can still stop at a 423 pause. A skipped SSH probe tells us nothing about Linux.'
        ),
        'fig2_caption': 'The local check follows six steps. When /ext/status returns 403 with invalid_extension_token, the bridge rejected the browser key.',
        'compare_lead': 'Compare a rejected key, a pause and a successful local check.',
        'verified_lead': 'Guided setup grants read_file for one folder. The full v6.7.0 configuration supports 18 core tools and eight optional desktop tools. A rejected key (403) and a paused bridge (423) both stop a command before it reaches Linux. In v6.6.1 the command line also began checking for a pause during unattended setup.',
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
            'title': 'Read a bridge report',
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
                    'text': 'Here /ext/status returned invalid_extension_token. Check the extension pairing on Windows first.',
                    'replay_label': 'After pairing the key →',
                    'replay_steps': (
                        ('L2 · Device', '200 · Ready', 'pass'),
                        ('L4 · Identity', 'OK · Paired', 'pass'),
                        ('Remote SSH', 'Untested', 'idle'),
                    ),
                    'replay_strong': 'After pairing, Windows accepted the key.',
                    'replay_text': 'Remote SSH runs as a separate probe so a local pairing pass never masks a tunnel outage.',
                },
                {
                    'label': 'Paused (423)',
                    'steps': (
                        ('L2 · Device', '200 · Ready', 'pass'),
                        ('L4 · Identity', 'OK · Paired', 'pass'),
                        ('L6 · Pause', '423 · Paused', 'stop'),
                        ('Remote SSH', 'Held locally', 'idle'),
                    ),
                    'strong': 'The key passed, and the local pause lock held the command.',
                    'text': 'The operator paused this bridge. Leave it paused until the operator resumes work.',
                    'replay_label': 'After the operator resumes →',
                    'replay_steps': (
                        ('L2 · Device', '200 · Ready', 'pass'),
                        ('L4 · Identity', 'OK · Paired', 'pass'),
                        ('L6 · Pause', 'Active', 'pass'),
                        ('Remote SSH', 'Untested', 'idle'),
                    ),
                    'replay_strong': 'The operator resumed work. Windows now accepts commands.',
                    'replay_text': 'SSH still needs its own check. This report stops at Windows.',
                },
                {
                    'label': 'Local echo only',
                    'steps': (
                        ('L5 · Tools', 'Echo OK', 'pass'),
                        ('L3 · Transport', 'Skipped', 'warn'),
                        ('Remote SSH', 'Untested', 'idle'),
                    ),
                    'strong': 'The local echo tool passed while public discovery stayed skipped.',
                    'text': 'Verify the relay endpoint and remote SSH tunnel with their own probes before dispatching Linux jobs.',
                },
                {
                    'label': 'SSH timed out',
                    'steps': (
                        ('Windows', '200 · Ready', 'pass'),
                        ('Browser key', 'Paired', 'pass'),
                        ('Remote SSH', 'Timed out', 'stop'),
                        ('Linux result', 'Unknown', 'idle'),
                    ),
                    'strong': 'Windows answered. The SSH check timed out.',
                    'text': 'Check the remote record for this command before sending it again. A missing reply leaves its outcome open.',
                    'replay_label': 'After SSH reconnects →',
                    'replay_steps': (
                        ('Windows', '200 · Ready', 'pass'),
                        ('Browser key', 'Paired', 'pass'),
                        ('Remote SSH', 'Connected', 'pass'),
                        ('Earlier job', 'Check log', 'idle'),
                    ),
                    'replay_strong': 'SSH answers now.',
                    'replay_text': 'That tells us about this connection. The earlier command still needs its own record.',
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
        'question': 'Who can see the shipping date?',
        'example_label': 'One slot, two chats',
        'context_html': (
            'A customer wants a shipping date. Packaging has proposed Thursday, but that message is private. '
            'I worked on '
            + _wiki_note('blog-weflow-02-rbac-ledger.html', 'search permissions')
            + ' and built a browser lab so you can switch readers and inspect the messages the assistant sees.'
        ),
        'further_reading': (
            'See how '
            + _wiki_note('blog-weflow-09-project-hint-and-scope.html', 'a private message can still rank second')
            + ' or follow a command through '
            + _wiki_planet('agent-continue', 'Agent Continue')
            + '.'
        ),
        'example_lead': (
            'Now picture an assistant with room for one result. Packaging can read the shipping proposal. '
            'What happens if Tuesday’s training message takes that one spot?'
        ),
        'idea_lead': (
            'The browser lab first sets aside messages the reader can’t open. '
            'WeFlow’s hybrid Python search, with vectors off, takes up to 40 keyword matches from all rooms, '
            'then checks access. The separate keyword search starts with the rooms the reader can open.'
        ),
        'fig2_caption': 'The five tabs use sample data to show what the assistant can read, remember and send.',
        'compare_lead': 'Keep the question, change the reader.',
        'verified_lead': (
            'In a local test, every sample message contained “Wednesday.” A customer could read just one, '
            'a delivery notice added last. Both searches used keywords alone.'
        ),
        'notes': (
            ('blog-weflow-02-rbac-ledger.html', 'What fills the 40 slots?', 12),
            ('blog-weflow-09-project-hint-and-scope.html', 'Two teams, two release dates', 19),
            ('blog-weflow-harness.html', 'A missing public answer', 11),
            ('blog-weflow-03-mcp-pruner-ast.html', 'The tools an assistant can see', 13),
        ),
        'connections': (
            ('agent-continue', 'Fail-closed policy boundary'),
            ('financial-rag', 'Reciprocal Rank Fusion (RRF) search ranking'),
            ('heterogeneous-systems', 'Spartina local agent stack'),
        ),
        'sandbox': {
            'title': WEFLOW_SEARCH,
            'kind': 'rooms',
            'modes': tuple(
                {
                    'label': label,
                    'query': f'Sample search · {visible} of {len(weflow_rooms(i))} sources visible',
                    'rows': weflow_rooms(i),
                    'strong': lead,
                    'text': note,
                }
                for i, (label, visible, lead, note) in enumerate(WEFLOW_READERS)
            ),
        },
    },
    'spartina-studio': {
        'short_name': 'Spartina Studio',
        'short_nav': 'Spartina 3D',
        'sky_key': '',
        'cluster': 'frontend',
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'question': 'Inspect a 3D case before ordering',
        'example_label': 'The edge of the camera opening',
        'context_html': (
            'How far does the camera rim rise above the back? I worked on the shape, lighting and shadows that help a shopper see the edge.'
        ),
        'example_lead': (
            'Tilt the case. The bright reflection moves across the back. The lip around the lens stays in place.'
        ),
        'idea_lead_html': (
            'I separated the checks for the viewer from the checks for the shape. A shadow can make the lip look taller even when its height stays the same. '
            'The handbook shows how to '
            + _wiki_note('06-evaluation-labels-before-scores.html#camera-rim', 'check what the picture can tell you')
            + '.'
        ),
        'fig2_caption': 'The model sets the height of the rim. The lighting changes how high it looks.',
        'compare_lead': 'Tilt the 3D card to see surface glare move while camera-rim geometry stays fixed.',
        'verified_lead': 'My changes covered page metadata in PR #97, missing previews and selection controls in #98, and lighting, rotation and the camera rim in #99.',
        'notes': (
            ('06-evaluation-labels-before-scores.html#camera-rim', 'Can a shadow tell you how high the rim is?', 6),
        ),
        'connections': (
            ('artisk-agent-product', 'React & TypeScript UI craft'),
            ('weflow-harness', 'Spartina Technology platform'),
            ('wku-overseas-lead-qualification', 'Commerce & storefront workflows'),
        ),
        'sandbox': {
            'title': 'Inspect the camera opening',
            'kind': 'case3d',
            'modes': (
                {
                    'label': 'Lighting and shadow',
                    'mode_id': 'pbr',
                    'yaw': -22,
                    'pitch': 9,
                    'badges': (('PR #99', 'Lighting and shadow', 'pass'), ('Studio', 'Concept preview', 'idle')),
                    'strong': 'Tilting the case shifts surface glare across the back while the raised camera lip holds its geometry.',
                    'text': 'Inspect the full Three.js PBR model and contact shadows directly in the live studio.',
                },
                {
                    'label': 'Flat view',
                    'mode_id': 'flat',
                    'yaw': 0,
                    'pitch': 0,
                    'badges': (('View', 'Flat artwork', 'idle'), ('Rim depth', 'Hidden', 'warn')),
                    'strong': 'The opening is visible from above.',
                    'text': 'Without directional lighting or tilt, rim height disappears into the back print.',
                },
                {
                    'label': 'Camera rim',
                    'mode_id': 'mold',
                    'yaw': 20,
                    'pitch': 12,
                    'badges': (('PR #99', 'Camera opening', 'pass'), ('Tests', 'Viewer and geometry', 'idle')),
                    'strong': 'A bright edge can make a low rim look tall.',
                    'text': 'Separate regression suites verify viewer lighting and camera-opening mold geometry independently.',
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
        'example_label': 'A change of specialist',
        'context_html': (
            'Imagine a customer explaining the same issue to four specialists. During my Artisk internship, I built four React and TypeScript views that share the customer’s answers.'
        ),
        'example_lead': 'The customer says, “I already sent the documents.” The next specialist needs to know when.',
        'idea_lead': (
            'All four views read the same case history. I linked related concepts so specialists could '
            'trace a recommendation to its source. A separate check blocks drafts that lack a citation ID.'
        ),
        'fig2_caption': 'The four views share one case history. The graph connects 180 nodes through 571 links.',
        'compare_lead': 'Change what the second specialist can see. Then remove a citation.',
        'verified_lead': 'My teammates and I wrote 41 checks covering the app’s structure and citation rules; the production repository stays private at Artisk. Toggle the states above to trace shared intake state and the citation-ID gate across four specialist views.',
        'notes': (
            ('05-generation-is-not-verification.html', 'When the citation changes the answer', 5),
            ('02-contracts-before-services.html', 'A refusal and a timeout', 2),
            ('blog-weflow-07-context-in-a-real-workflow.html', 'A reply moves into a group chat', 17),
        ),
        'connections': (
            ('weflow-harness', 'Sharing context across roles'),
            ('financial-rag', 'Citation verification gate'),
            ('debate-engine', 'Structured review schemas'),
        ),
        'sandbox': {
            'title': 'Follow a customer handoff',
            'kind': 'route',
            'modes': (
                {
                    'label': 'Separate notes',
                    'steps': (
                        ('1 · Intake', 'Notes saved locally', 'pass'),
                        ('2 · Triage', 'Context dropped', 'stop'),
                        ('3 · Advisory', 'Customer re-asked', 'stop'),
                        ('4 · Follow-up', 'Uncited draft', 'warn'),
                    ),
                    'strong': 'The second specialist has to ask the same question.',
                    'text': 'The answer is still on the intake screen, out of sight of the next specialist.',
                },
                {
                    'label': 'Shared history',
                    'steps': (
                        ('1 · Intake', 'Answer saved', 'pass'),
                        ('2 · Triage', 'Answer visible', 'pass'),
                        ('3 · Advisory', 'History available', 'pass'),
                        ('4 · Follow-up', 'History visible', 'pass'),
                    ),
                    'strong': 'The answer follows the case.',
                    'text': 'The next specialist can ask a follow-up question.',
                },
                {
                    'label': 'Missing citation',
                    'steps': (
                        ('Graph query', '21 relations · 68 concepts', 'pass'),
                        ('Draft card', 'Missing citation ID', 'warn'),
                        ('Citation guard', 'Draft withheld', 'stop'),
                    ),
                    'strong': 'The citation guard blocks drafts without a source ID.',
                    'text': 'Binding each draft card to a graph node ID puts the supporting record one click away for specialist review.',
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
        'example_label': 'One row, several fiscal years',
        'context_html': (
            'A single row lists revenue for two years. I built a Python retrieval API and a browser lab that keep the '
            + _wiki_note('01-two-lifecycles.html', 'original page')
            + ' with each result so a reader can check the '
            + _wiki_note('09-structured-data-rag.html', 'column heading')
            + '.'
        ),
        'further_reading': (
            'The '
            + _wiki_planet('browser-rag-evidence-inspector', 'PDF Evidence Inspector')
            + ' keeps the highlight attached to the open document.'
        ),
        'example_lead': (
            'To find Compute’s share, divide its revenue by the total '
            'for the same year. Lose one division and the total shrinks.'
        ),
        'idea_lead': (
            'The index stores each passage with its PDF page and character positions. Clicking a result '
            'takes you back to the row so you can check the heading and add up the other divisions.'
        ),
        'fig2_caption': 'Search ranks passages by words and meaning. The viewer uses the saved positions to highlight the match.',
        'compare_lead': 'Switch fiscal years or omit Sovereign Cloud to see how column alignment and dropped rows alter Compute’s share.',
        'verified_lead': 'The browser notebook checks 48 queries across 64 documents. For a single annual figure in a standard table, the Python service checks that the year, metric and amount come from the same entry.',
        'notes': (
            ('09-structured-data-rag.html', 'Arithmetic on the wrong rows', 9),
            ('03-ranking-is-not-confidence.html', 'Two percentages and four missing amounts', 3),
            ('04-preserve-evidence-before-embedding.html', 'Keeping the column heading', 4),
            ('01-two-lifecycles.html', 'Indexing a report once', 1),
        ),
        'connections': (
            ('browser-rag-evidence-inspector', 'Browser PDF highlight ownership'),
            ('weflow-harness', 'Hybrid BM25 + dense ranking'),
            ('zebra-techdocs', 'Source-pinned document verification'),
        ),
        'sandbox': {
            'title': 'Compute’s share of revenue',
            'kind': 'table_share',
            'modes': (
                {
                    'label': 'FY2025',
                    'col': 0,
                    'dropped': False,
                    'share_pct': '75.84%',
                    'share_w': '75.84%',
                    'other_w': '14.78%',
                    'eq': '$11,240 ÷ $14,820',
                    'vals': ('$11,240M', '$2,190M', '$1,390M'),
                    'strong': 'The full table totals $14,820 million.',
                    'text': 'Compute, Networking and Cloud earned $11,240, $2,190 and $1,390 million respectively.',
                },
                {
                    'label': 'FY2024',
                    'col': 1,
                    'dropped': False,
                    'share_pct': '69.39%',
                    'share_w': '69.39%',
                    'other_w': '19.23%',
                    'eq': '$6,530 ÷ $9,410',
                    'vals': ('$6,530M', '$1,810M', '$1,070M'),
                    'strong': 'The 2024 figure sits one column to the right.',
                    'text': 'Compute earned $6,530 million out of $9,410 million in total revenue.',
                },
                {
                    'label': 'Omit Cloud in 2025',
                    'col': 0,
                    'dropped': True,
                    'share_pct': '83.69%',
                    'share_w': '83.69%',
                    'other_w': '16.31%',
                    'eq': '$11,240 ÷ $13,430',
                    'vals': ('$11,240M', '$2,190M', '$1,390M'),
                    'strong': '83.69% covers just two divisions.',
                    'text': 'The Compute figure stayed the same. The missing Cloud row shrank the total by $1,390 million.',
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
        'example_label': 'A late reply from the first PDF',
        'context_html': (
            'A late search result could highlight the wrong PDF. In my Northwestern CS 381 project, I gave each document and search '
            + _wiki_note('07-operational-receipts.html', 'an ID')
            + ' so the viewer could ignore stale replies.'
        ),
        'further_reading': (
            'The same viewer is part of '
            + _wiki_planet('financial-rag', 'Financial RAG')
            + '.'
        ),
        'example_lead': (
            'Even within one PDF, a slow search for “revenue” can finish after a '
            'newer search for “costs”. The file name alone cannot tell them apart.'
        ),
        'idea_lead': (
            'Before drawing a highlight, the viewer checks which worker sent the reply, which PDF was open '
            'and which search was running. Even a restart of the same worker makes the old reply stale.'
        ),
        'fig2_caption': 'The file can change while the search runs. The search can also change while the file stays open.',
        'compare_lead': 'Compare what happens when the viewer checks the IDs and when it skips the check.',
        'verified_lead': 'Eight regression tests enforce document and query ID ownership against stale replies, backed by a Windows Chromium smoke check on a two-page financial PDF.',
        'notes': (
            ('07-operational-receipts.html', 'Cancelling a browser request', 7),
            ('02-contracts-before-services.html', 'A refusal and a timeout', 2),
            ('08-source-bound-startup.html', 'A familiar filename, a different report', 8),
        ),
        'connections': (
            ('financial-rag', 'WebGPU PDF retrieval workbench'),
            ('weflow-harness', 'Keeping the right context'),
            ('artisk-agent-product', 'Typed view boundary contracts'),
        ),
        'sandbox': {
            'title': 'Two searches in flight',
            'kind': 'route',
            'modes': (
                {
                    'label': 'Accept every reply',
                    'steps': (
                        ('PDF A · Search #1', 'Reply still pending', 'warn'),
                        ('Active pane', 'Switched to PDF B', 'pass'),
                        ('Screen update', 'Stale highlights on PDF B', 'stop'),
                    ),
                    'strong': 'The viewer draws the wrong highlights.',
                    'text': 'An old reply from A arrives after B opens.',
                },
                {
                    'label': 'Check both IDs',
                    'steps': (
                        ('Reply for PDF A', 'Arrives 2s late', 'warn'),
                        ('Open document', 'PDF B · Search #2', 'pass'),
                        ('Active PDF B', 'Old reply ignored', 'pass'),
                    ),
                    'strong': 'PDF B stays unchanged.',
                    'text': 'The reply belongs to an earlier search in a different file.',
                },
            ),
        },
    },
    'osef-video-evidence': {
        'short_name': 'OSEF · arXiv v3',
        'short_nav': 'OSEF v3',
        'sky_key': '',
        'cluster': 'research',
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'question': 'Which clip proves an action plan?',
        'example_label': 'The right step at the wrong time',
        'context_html': (
            'A model can name the right steps and point to the wrong clip. As first author of the OSEF preprint, I designed a way to '
            + _wiki_note('blog-osef-video-evidence.html', 'combine evidence from overlapping clips')
            + '.'
        ),
        'further_reading': (
            'I also checked '
            + _wiki_note('blog-osef-03-reference-sensitivity.html', 'how the reference times changed the score')
            + '. The '
            + _wiki_planet('llava-gi', 'LLaVA-GI')
            + ' project covers a different evaluation risk.'
        ),
        'example_lead': (
            'With the video features set to zero, the model could still use the question and the candidate window positions. '
            'Across three runs on 333 NIV cases, it got the three steps right 71.87% of the time. '
            'It also found the right video and interval in 8.01% of cases.'
        ),
        'idea_lead': (
            'Two overlapping clips from the same video can support the same sequence. OSEF adds their scores '
            'before choosing a plan. A plan with two close contenders can overtake the strongest single clip.'
        ),
        'fig2_caption': 'Each compatible window in the same video contributes its probability for this plan, even if it ranks a different plan first.',
        'compare_lead': 'See how two clips can beat one. Then keep the predictions and change how the reference interval is scored.',
        'verified_lead': 'On the 16-bin grid, pooling gained 2.40 to 6.79 percentage points over picking one candidate across four development comparisons. We kept GUIDE out of the rankings because 933 of its 1,291 validation questions appeared in training with the same plan.',
        'notes': (
            ('blog-osef-video-evidence.html', 'Finding the clip behind a plan', 43),
            ('blog-osef-02-benchmark-audit.html', 'Recounting the videos', 44),
            ('blog-osef-03-reference-sensitivity.html', 'Different scores for the same clips', 45),
        ),
        'connections': (
            ('llava-gi', 'Dataset split & leakage auditing'),
            ('newspulse-cs310', 'Compare evaluation methods'),
            ('financial-rag', 'Pinning answers to source spans'),
        ),
        'sandbox': {
            'title': 'Which plan wins?',
            'kind': 'bars',
            'modes': (
                {
                    'label': 'Single clip',
                    'bars': (
                        ('Plan B · single clip', '0.31', '31%', 'warn'),
                        ('Plan A · Video 1 clip 1', '0.30', '30%', 'idle'),
                        ('Plan A · Video 1 clip 2 (overlap)', '0.29', '29%', 'idle'),
                    ),
                    'strong': 'Plan B wins with 0.31.',
                    'text': 'The two clips supporting A compete with each other.',
                },
                {
                    'label': 'Pool matching clips',
                    'bars': (
                        ('Plan A · pooled Video 1 overlap (0.30 + 0.29)', '0.59', '59%', 'pass'),
                        ('Plan B · single clip', '0.31', '31%', 'idle'),
                    ),
                    'strong': 'Plan A wins with 0.59.',
                    'text': 'The two overlapping clips support the same sequence, so their scores add up.',
                },
                {
                    'label': 'Reference times',
                    'bars': (
                        ('16 bins · Pooled', '29.33%', '29.33%', 'pass'),
                        ('16 bins · Single clip', '26.93%', '26.93%', 'idle'),
                        ('Original endpoints · Pooled', '16.32%', '16.32%', 'stop'),
                        ('Original endpoints · Single clip', '19.42%', '19.42%', 'idle'),
                    ),
                    'strong': 'On NIV, the gap shifts from +2.40 to −3.10 percentage points.',
                    'text': 'The predictions stay fixed. We first score against reference intervals mapped to 16 bins, then against their original normalized endpoints.',
                },
            ),
        },
    },
    'llava-gi': {
        'short_name': 'LLaVA-GI',
        'short_nav': 'LLaVA-GI',
        'sky_key': '',
        'cluster': 'research',
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'question': 'Did the model see this frame before?',
        'example_label': 'The same frame in two datasets',
        'context_html': (
            'Could the model have seen the image before? At Wenzhou-Kean University, I paired questions with images, '
            + _wiki_note('blog-llava-gi.html', 'checked for repeated frames')
            + ' and ran evaluations with Lareina2441.'
        ),
        'further_reading': (
            'Follow '
            + _wiki_note('blog-llava-gi-02-question-through-inference.html', 'one question through the model')
            + ' or compare the video evaluation in '
            + _wiki_planet('osef-video-evidence', 'OSEF')
            + '.'
        ),
        'example_lead': (
            'Two questions ask about the size and location of the same feature. Put one '
            'in training and one in validation, and the model sees the same image twice.'
        ),
        'idea_lead': (
            'Keep every question about a frame together. Then compare '
            'the original and adapted models on the same held-out frames.'
        ),
        'fig2_caption': 'One image ID appears in both source lists. It accounts for 16 of 322 validation rows. The example below shows how grouping by ID would change a split.',
        'compare_lead': 'Follow two sample frames, 104 and 209, as the split changes.',
        'verified_lead': 'Lareina2441 hosts the training code and LoRA adapter weights. ROUGE-1 and CIDEr measure wording overlap against reference captions rather than clinical diagnosis.',
        'notes': (
            ('blog-llava-gi.html', 'A training image in the validation set', 46),
            ('blog-llava-gi-02-question-through-inference.html', 'What did the second program receive?', 47),
            ('blog-osef-02-benchmark-audit.html', 'Recounting the videos', 44),
        ),
        'connections': (
            ('osef-video-evidence', 'Benchmark & split leakage audit'),
            ('newspulse-cs310', 'Preventing train-to-test leakage'),
            ('qwen-tool-call-controller', 'Memory-bounded local model eval'),
        ),
        'sandbox': {
            'title': 'Which images has the model seen?',
            'kind': 'rooms',
            'modes': (
                {
                    'label': 'Split by question',
                    'query': 'Question-level split · Same endoscopy frame across train and val',
                    'rows': (
                        ('Training · Frame #104 (Q1)', '"What abnormality is visible?"', 'open'),
                        ('Validation · Frame #104 (Q2)', 'Duplicate frame leaked across split', 'stop'),
                        ('Score impact', 'Unknown from the ID lists alone', 'warn'),
                    ),
                    'strong': 'Frame 104 appears in both sets.',
                    'text': 'A second question can reuse a training image. We would need a separate comparison to measure any effect on scores.',
                },
                {
                    'label': 'Group by frame',
                    'query': 'Image-grouped split · All questions for one frame stay together',
                    'rows': (
                        ('Training · Frame #104 (Q1, Q2)', 'All questions for frame kept together', 'open'),
                        ('Validation · Frame #209 (Q3)', 'Held-out endoscopy frame unseen during training', 'open'),
                        ('Metric scope', 'ROUGE-1 and CIDEr measure caption overlap, not clinical diagnosis', 'warn'),
                    ),
                    'strong': 'Frame 104 stays in training.',
                    'text': 'Here every question about frame 104 stays together. To test new patients, we would need to check patient IDs across both sets.',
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
        'question': 'Does the guide match the scanner?',
        'example_label': 'A setting missing from a manual',
        'context_html': (
            'A developer needs to read the words on a shipping label. The scanner can take a photo. '
            'Can it return the text? I helped our Northwestern Forge team check '
            + _wiki_note('blog-zebra-02-versioned-triage.html', 'what the manuals actually say')
            + '. I later built a separate '
            + _wiki_planet('cs496-support-evidence-gate', 'CS 496 prototype')
            + ' to check device requirements before drafting advice.'
        ),
        'example_lead': (
            'The developer cited the 11.2 guide. I’d ask, “Which DataWedge build does the scanner show?” '
            'Even one edition of the manual can cover several software updates. I’d check the release notes '
            'for that exact build before recommending a setting.'
        ),
        'idea_lead': (
            'The forum showed where developers got stuck. Our team checked each proposed '
            'edit against the matching manual and saved the passage behind each finding.'
        ),
        'fig2_caption': 'The register tracks developer questions and verified documentation issues separately.',
        'further_reading': (
            'Look for <code>selected_workflow_name</code> in Zebra’s two tables. '
            'Only the 15.0 table lists <code>free_form_ocr</code> alongside <code>free_form_capture</code>.'
            '<span class="notice-sources">'
            '<a href="https://techdocs.zebra.com/datawedge/11-2/guide/api/setconfig/#workflowinputparameters">11.2 Set Config table ↗</a>'
            '<a href="https://techdocs.zebra.com/datawedge/15-0/guide/api/setconfig/#workflowinputparameters">15.0 Set Config table ↗</a>'
            '</span>'
        ),
        'compare_lead': 'Keep the same scanner and switch guides. Which settings appear in each table?',
        'verified_lead': 'The team reviewed 54 forum cases, kept three older references for context and verified nine documentation findings by hand. The Dec 26 census counted 682 distinct Zebra threads, including 599 confirmed mobile computing software threads. A separate scan of 104 affected TechDocs pages found 3,887 raw conflict markers. The earlier v0.62.0 replay produced six drafts for review and left four questions open.',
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
            'title': 'Can this scanner read the words on a label?',
            'kind': 'rooms',
            'modes': (
                *ZEBRA_GUIDES,
                # Preserve existing links to the project register at #case-state-2.
                {
                    'label': 'Case register',
                    'query': 'Northwestern Forge · v1.0.1 & Dec 2026 baseline',
                    'rows': (
                        ('Dec 26 documentation scan', '3,887 raw conflict markers across 104 TechDocs pages', 'open'),
                        ('54 curated Forge cases', 'Initial practicum register + 3 historical references', 'open'),
                        ('9 verified TechDocs findings', 'Manually confirmed gaps on official pages', 'open'),
                    ),
                    'strong': 'How can thousands of markers and nine verified findings both be right?',
                    'text': 'A page can contain many conflict markers. One marker flags a line for review. Only a reader comparing the device, version and guide can tell whether that line changes the answer.',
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
        'example_label': 'A missing operating system version',
        'context_html': (
            'A technician knows the scanner model but leaves out the software version. Drawing on '
            + _wiki_planet('zebra-techdocs', 'Forge × Zebra')
            + ', I built a separate Python prototype for Northwestern CS 496 that '
            + _wiki_note('blog-cs496-evidence-agent.html', 'asks for missing details')
            + '.'
        ),
        'further_reading': (
            'The '
            + _wiki_note('blog-cs496-02-audit-the-receipt.html', 'saved record')
            + ' shows why the prototype asked, stopped or prepared a prompt.'
        ),
        'example_lead': (
            'Suppose a guide requires Android 13 or later. A technician identifies '
            'the handheld as a TC52 but leaves out its operating system.'
        ),
        'idea_lead': (
            'The prototype asks for missing details. It stops if a requirement fails. '
            'Only a match lets it prepare a prompt with the relevant passages.'
        ),
        'fig2_caption': 'The prototype saves its decision in a local JSON file, including whether it called the model.',
        'compare_lead': 'Leave the version blank, then try Android 11 and Android 13.',
        'verified_lead': 'The Python prototype writes each gate decision to a local JSON receipt with zero network calls, and the side panel pins candidate passages to the matched guide edition for reviewer sign-off.',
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
            'title': 'A guide that requires Android 13',
            'kind': 'route',
            'modes': (
                {
                    'label': 'Version unknown',
                    'steps': (
                        ('Model: TC52', 'MET', 'pass'),
                        ('OS version', 'MISSING', 'warn'),
                        ('Decision', 'Ask for the version', 'warn'),
                    ),
                    'strong': 'Which Android version is installed?',
                    'text': 'The prototype asks before calling the model.',
                },
                {
                    'label': 'Android 11',
                    'steps': (
                        ('Model: TC52', 'MET', 'pass'),
                        ('OS: Android 11', 'FAILED (needs 13+)', 'stop'),
                        ('Decision', 'Stop before calling the model', 'stop'),
                    ),
                    'strong': 'The matched guide requires Android 13 or later.',
                    'text': 'The prototype stops before drafting instructions.',
                },
                {
                    'label': 'Android 13',
                    'steps': (
                        ('Model: TC52', 'MET', 'pass'),
                        ('OS: Android 13', 'MET', 'pass'),
                        ('Decision', 'Prepare a cited prompt', 'pass'),
                    ),
                    'strong': 'The guide matches the supplied details.',
                    'text': 'The prototype records the selected passage for review.',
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
        'question': 'Where do the remaining weights go?',
        'example_label': 'A model larger than the graphics card',
        'context_html': (
            'Our 125B model was too large for one 24 GiB graphics card. At Spartina Technology, I '
            + _wiki_note('blog-strata-01-moe-offload.html', 'split the model')
            + ' between the card and system memory.'
        ),
        'further_reading': (
            'Follow '
            + _wiki_note('blog-strata-04-request-admission.html', 'a request when memory runs low')
            + ' or compare how '
            + _wiki_planet('weflow-harness', 'WeFlow')
            + ' and '
            + _wiki_planet('agent-continue', 'Agent Continue')
            + ' decide whether to proceed.'
        ),
        'example_lead': (
            'Start with the 163.3 GB file. If its weights take the same space in memory, that’s about 152.08 GiB. '
            'Reserve another 16 GiB for other work. A sample machine with 128 GiB of RAM and a 24 GiB card has 152 GiB in all. It falls 16.08 GiB short.'
        ),
        'idea_lead': (
            'The model calls on different components, called experts, for each token. We keep '
            'the busiest experts on the GPU. Reaching the rest in system memory can take longer.'
        ),
        'fig2_caption': 'One endpoint routes requests across three tiers. The standby machine has 250 GiB of system memory alongside the 24 GiB graphics card.',
        'compare_lead': 'Compare two memory budgets, then follow the fallback route.',
        'verified_lead': 'The standby configuration sets a 262,144-token limit and uses an 8-bit cache for the conversation. Even with 250 GiB of main memory, only 24 GiB fits on the card.',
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
            'title': 'Where the model fits',
            'kind': 'route',
            'modes': (
                {
                    'label': '128 GiB RAM',
                    'steps': (
                        ('GPU', '24 GiB', 'pass'),
                        ('128 GiB RAM', '16.08 GiB short', 'stop'),
                    ),
                    'strong': 'The sample budget falls 16.08 GiB short.',
                    'text': 'With 16 GiB set aside, 136 GiB remains for an estimated 152.08 GiB of weights.',
                },
                {
                    'label': '250 GiB RAM',
                    'steps': (
                        ('24 GiB GPU', 'Active experts and cache', 'pass'),
                        ('250 GiB RAM', 'Less active experts', 'pass'),
                    ),
                    'strong': 'A larger host makes room for less active experts.',
                    'text': 'The same estimate leaves 105.92 GiB free overall. Fetching weights from the host can still slow a reply.',
                },
                {
                    'label': 'Fallback route',
                    'steps': (
                        ('Client', 'One endpoint', 'pass'),
                        ('Routing', 'Three service tiers', 'pass'),
                    ),
                    'strong': 'The client keeps one endpoint.',
                    'text': 'The router can move a request to another tier without changing the address in the client.',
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
        'question': 'What did Qwen count only once?',
        'example_label': 'The cost of three books',
        'context_html': (
            'For Northwestern CS 461, I kept Qwen2.5-3B fixed and built a controller that lets the model '
            + _wiki_note('qwen-serving-cutover.html#worked-trace-frozen-qwen25-3b-0-7-7-7', 'reuse results from Python')
            + '.'
        ),
        'further_reading': (
            'See '
            + _wiki_planet('heterogeneous-systems', 'Heterogeneous Systems')
            + ' for the hardware constraints.'
        ),
        'example_lead': (
            'A smaller example shows the error. A shop sells three books for $12 each. Printing costs $5 per book. Taking $5 off the whole sale gives $31. Taking it off each book gives $21.'
        ),
        'idea_lead': (
            'Qwen can ask for a column, keep the result under a short name and pass that name to a second tool. Python checks each call and runs it. The decision to subtract a cost before or after multiplying still belongs to the model.'
        ),
        'fig2_caption': 'The controller checks the format and available tools. The task itself tells us whether the choice made sense.',
        'compare_lead': 'Qwen passed 0/7 with a direct prompt and 7/7 with the controller and Python tools. On ten new tasks it passed 7/10.',
        'verified_lead': 'I compared numeric answers with reference values using a 1% tolerance. A correct refusal also counted as a pass. I changed the tools and controller together, keeping the Qwen2.5-3B model fixed.',
        'notes': (
            ('qwen-serving-cutover.html#worked-trace-frozen-qwen25-3b-0-7-7-7', 'One cost per item or per order?', 30),
            ('blog-weflow-03-mcp-pruner-ast.html', 'The tools an assistant can see', 13),
            ('blog-cs496-evidence-agent.html', 'The right fix for a different device', 37),
        ),
        'connections': (
            ('heterogeneous-systems', 'Local model serving & routing'),
            ('cs496-support-evidence-gate', 'Deterministic pre-call checks'),
            ('debate-engine', 'Schema-first validation'),
        ),
        'sandbox': {
            'title': 'Qwen2.5-3B with and without tools',
            'kind': 'dots',
            'modes': (
                {
                    'label': 'Direct prompt',
                    'passed': 0,
                    'total': 7,
                    'tag': 'No controller',
                    'strong': 'The model missed all seven cases.',
                    'text': 'With only the table and a prompt, Qwen left out rows in one calculation. Two replies ran out of space.',
                },
                {
                    'label': 'With controller',
                    'passed': 7,
                    'total': 7,
                    'tag': 'Python tools and controller',
                    'strong': 'The same model passed the seven original cases.',
                    'text': 'Python stored the intermediate results and did the arithmetic. One task required recognizing a missing capability.',
                },
                {
                    'label': 'New tasks',
                    'passed': 7,
                    'total': 10,
                    'tag': 'Ten additional tasks',
                    'run': QWEN_RUNS[2],
                    'strong': 'Tasks 4, 5 and 7 failed with zero tool errors.',
                    'text': 'The agent deducted a per-item cost only once per row, used the wrong values for a statistic and misapplied a discount.',
                },
            ),
        },
    },
    'debate-engine': {
        'short_name': 'DebateEngine & ReviewReceipt',
        'short_nav': 'DebateEngine',
        'sky_key': 'agent-review',
        'cluster': 'research',
        'color': '#334268',
        'pigment': '#e1e5f0',
        'question': 'Did both reviewers pick the same answer?',
        'example_label': 'What each reviewer saw',
        'context_html': (
            'JerryshuaiwuDong and I built '
            + _wiki_note('blog-debate-engine.html', 'DebateEngine')
            + ' to preserve objections alongside a verdict. I built '
            + _wiki_note('blog-reviewreceipt-blind.html', 'ReviewReceipt')
            + ' separately to see whether reviewers still agree when the answers switch places.'
        ),
        'further_reading': (
            'When a reply is missing, compare how the '
            + _wiki_planet('cs496-support-evidence-gate', 'support agent')
            + ' deals with an unknown version.'
        ),
        'example_lead': (
            'In ReviewReceipt, one person picks A. The other picks B. Before you call that a disagreement, '
            'look at the two screens. The second person saw the answers in reverse order.'
        ),
        'idea_lead': (
            'ReviewReceipt matches both votes to answer X. Now imagine a third reviewer spots a bug in X. '
            'In DebateEngine, you can look for that warning in the minority report even when the judge favors X.'
        ),
        'fig2_caption': 'The two tools preserve different details. One keeps minority objections. The other records what each reviewer actually saw.',
        'compare_lead': 'Switch to the two reviewers and follow answer X through both ballots.',
        'verified_lead': 'JerryshuaiwuDong and I released DebateEngine v0.2.0 on PyPI with a GitHub Action. I built ReviewReceipt separately.',
        'notes': (
            ('blog-debate-engine.html', 'The objection that disappeared', 39),
            ('blog-reviewreceipt-blind.html', 'The same answers in reverse order', 41),
            ('blog-debate-engine-02-quorum-and-partial-review.html', 'When a reviewer drops out', 40),
            ('blog-reviewreceipt-02-no-winner.html', 'Agreement without a winner', 42),
        ),
        'connections': (
            ('cs496-support-evidence-gate', 'When to withhold a decision'),
            ('qwen-tool-call-controller', 'Typed Pydantic / JSON contracts'),
            ('artisk-agent-product', 'React & TypeScript review UI'),
        ),
        'sandbox': {
            'title': 'Follow answer X',
            'kind': 'rooms',
            'modes': (
                {
                    'label': 'One judge',
                    'query': 'One person sees X first and Y second.',
                    'rows': (
                        ('Position A', 'Answer X · chosen', 'open'),
                        ('Position B', 'Answer Y', 'stop'),
                    ),
                    'strong': 'The first vote goes to X.',
                    'text': 'Did the reviewer prefer X, or just pick the first answer? Switch to Two reviewers to see the second ballot.',
                },
                {
                    'label': 'Two reviewers',
                    'query': 'Names stay hidden until both reviewers vote',
                    'rows': (
                        ('Rater 1 sees [X, Y]', 'Chooses A · Answer X', 'open'),
                        ('Rater 2 sees [Y, X]', 'Chooses B · Answer X', 'open'),
                        ('Reveal lock', 'Opens after both votes', 'open'),
                    ),
                    'strong': 'Both reviewers selected Answer X across opposite display orders.',
                    'text': 'The letters differ because X moved. To measure how often people favor the first position, we would need more pairs.',
                },
                {
                    'label': 'Export objections',
                    'query': 'Only the minority note mentions a repeat click that could send the same request twice.',
                    'rows': (
                        ('Minority report', 'The warning survives here', 'open'),
                        ('Readable critiques', 'The warning is missing here', 'stop'),
                    ),
                    'strong': 'The exported file leaves out this warning.',
                    'text': 'The exporter reads the critique summary. Add the risk there as a major critique and it appears in the file as a warning.',
                },
            ),
        },
    },
    'newspulse-cs310': {
        'short_name': 'NewsPulse',
        'short_nav': 'NewsPulse',
        'sky_key': '',
        'cluster': 'research',
        'color': '#1d4996',
        'pigment': '#dde7f7',
        'question': 'Test a forecast without peeking',
        'example_label': 'A forecast with a look ahead',
        'context_html': (
            'Could Monday’s forecast use Tuesday’s news? For our Northwestern CS 310 team, I wrote a '
            + _wiki_note('blog-newspulse-cs310.html', 'backtest')
            + ' that trains only on earlier dates, plus the '
            + _wiki_note('blog-newspulse-02-keep-the-run-together.html', 'command-line workflow and demo')
            + '.'
        ),
        'further_reading': (
            'The '
            + _wiki_planet('osef-video-evidence', 'OSEF')
            + ' project shows how a different choice of reference times changes a score.'
        ),
        'example_lead': (
            'Suppose we compare Monday’s headlines with the average for '
            'the whole week. Friday’s news now affects Monday’s score.'
        ),
        'idea_lead': (
            'Take each date with a news score. Fit the rule on earlier dates, then compare its call with the return on a later trading day. '
            'Several news dates can point to the same trading day.'
        ),
        'fig2_caption': 'Each stage checks its input before passing the result along. The training cutoff moves with the forecast date.',
        'compare_lead': 'Move the cutoff and watch which dates enter training.',
        'verified_lead': 'The stage-validated CLI checks inputs between sentiment, correlation, and signal steps locally, and the standalone static demo replays bundled fixtures without requiring our team’s AWS stack.',
        'notes': (
            ('blog-newspulse-cs310.html', 'The last headline before the cutoff', 48),
            ('blog-newspulse-02-keep-the-run-together.html', 'Keeping a backtest together', 49),
            ('06-evaluation-labels-before-scores.html', 'Where a score hides a mistake', 6),
        ),
        'connections': (
            ('osef-video-evidence', 'What the evaluation could see'),
            ('llava-gi', 'Catching train-val overlap'),
            ('debate-engine', 'Honest benchmark baselines'),
        ),
        'sandbox': {
            'title': 'What was known on Monday?',
            'kind': 'route',
            'modes': (
                {
                    'label': 'Full window',
                    'steps': (
                        ('Fit the model', 'Include Tuesday to Friday', 'stop'),
                        ('Score Day t', 'Later data included', 'stop'),
                        ('Evaluation', 'Lookahead leakage', 'stop'),
                    ),
                    'strong': 'Later dates influence an earlier forecast.',
                    'text': 'Using the whole week to fit the model gives Monday’s forecast four days of news that hadn’t happened yet.',
                },
                {
                    'label': 'Earlier dates only',
                    'steps': (
                        ('Fit (< t)', 'Earlier news dates only', 'pass'),
                        ('Score Day t', 'Today’s headlines', 'pass'),
                        ('Check later', 'Vs. always-up baseline', 'pass'),
                    ),
                    'strong': 'The rule fits on earlier news dates.',
                    'text': 'Compare both rules on the same dates. A forecast made at 4 p.m. would also need the arrival time for each headline.',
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
        'example_label': 'A good match with a stale address',
        'context_html': (
            'An outdated address can hide a promising buyer. At Wenzhou-Kean University, I designed a scorecard that separates product fit, buyer identity and contact quality.'
        ),
        'further_reading': (
            'The '
            + _wiki_note('blog-email-02-sha256-approval.html', 'draft review')
            + ' comes before sending. To see how the agent finds relevant messages, try '
            + _wiki_planet('weflow-harness', 'WeFlow')
            + '.'
        ),
        'example_lead': (
            'One provider lists ten outdated addresses for an importer. Another lists '
            'one current address. Counting contacts puts the longer list first.'
        ),
        'idea_lead': (
            'Reviewers can check the buyer, the product fit and the contact details separately. Each '
            'exported row links to its source. A person reviews the draft before it can go out.'
        ),
        'fig2_caption': 'Records from five providers feed a shortlist. A source link lets reviewers check a contact before approving a draft.',
        'compare_lead': 'Compare a ranking based on counts with a review of each contact.',
        'verified_lead': 'I built the prototype dashboard, scorecard, CSV templates and field mappings. The project founder demonstrated the workflow to stakeholders.',
        'notes': (
            ('blog-email-02-sha256-approval.html', 'One word after approval', 26),
            ('blog-universal-email-mcp.html', 'A draft and a missing reply', 25),
            ('blog-weflow-08-qualify-one-record.html', 'An empty score column', 18),
        ),
        'connections': (
            ('weflow-harness', 'Find the right customer'),
            ('artisk-agent-product', 'Structured specialist review UI'),
            ('financial-rag', 'Source-pinned record inspection'),
        ),
        'sandbox': {
            'title': 'One buyer, two contact lists',
            'kind': 'rooms',
            'modes': (
                {
                    'label': 'Count addresses',
                    'query': 'Single score = product keywords + email count',
                    'rows': (
                        ('Provider A (10 stale emails)', 'First by count', 'stop'),
                        ('Provider B (1 current email)', 'Second by count', 'warn'),
                    ),
                    'strong': 'Ten outdated addresses outrank one current address.',
                    'text': 'The count hides whether anyone is reachable.',
                },
                {
                    'label': 'Check each source',
                    'query': 'Product fit · Buyer identity · Contact quality (source kept)',
                    'rows': (
                        ('Product fit & identity', 'Strong match kept on shortlist with source URL', 'open'),
                        ('Contact quality', 'Provider B wins · Stale emails flagged separately', 'open'),
                        ('Outreach draft', 'Held for human sign-off before sending', 'open'),
                    ),
                    'strong': 'Keep the buyer and flag the outdated addresses.',
                    'text': 'A reviewer checks the current address before approving a draft.',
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
        'example_label': 'Zero sales on an empty shelf',
        'context_html': (
            'An empty shelf can make a busy day look quiet. At Wenzhou-Kean University, I defined a shared catalog search and designed a backtest for reorder forecasts.'
        ),
        'further_reading': (
            'Compare the '
            + _wiki_planet('wku-overseas-lead-qualification', 'Overseas Lead Scorecard')
            + ' and how '
            + _wiki_note('blog-newspulse-cs310.html', 'NewsPulse')
            + ' checks forecasts against later results.'
        ),
        'example_lead': (
            'A shop sells its last unit on Monday. Tuesday’s sales show '
            'zero, even if customers came in looking for the item.'
        ),
        'idea_lead': (
            'Flag days when the product sold out. Then compare each forecast with later demand where '
            'it can be observed. A 90th percentile forecast should cover about nine days in ten.'
        ),
        'fig2_caption': 'A shared catalog keeps the same product code attached to support, stock and copywriting records.',
        'compare_lead': 'Compare an under-covered stockout window against the 90th-percentile coverage target used to calibrate the backtest.',
        'verified_lead': 'I audited nine duplicate product codes, defined the shared catalog interface, and designed a walk-forward quantile backtest for the 50th, 80th, and 90th percentiles.',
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
            'title': 'When the shelf is empty',
            'kind': 'dots',
            'modes': (
                {
                    'label': 'Stockout distortion',
                    'passed': 6,
                    'total': 10,
                    'tag': 'Uncorrected forecast · Days covered',
                    'strong': 'Demand exceeds the uncorrected forecast on four of ten days.',
                    'text': 'Zero-sales stockout days pull naive averages down because empty shelves censor unmet customer demand.',
                },
                {
                    'label': 'Coverage target',
                    'passed': 9,
                    'total': 10,
                    'tag': 'P90 calibration target · Days covered',
                    'strong': 'A calibrated P90 quantile covers realized demand on nine of ten days.',
                    'text': 'Flagging sold-out days separately lets the walk-forward backtest measure actual coverage across P50, P80, and P90.',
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
        f'<circle cx="{crater_x}" cy="{cy - 18}" r="6.5" fill="#fffefa" fill-opacity=".78"/>'
        f'<circle cx="{crater2_x}" cy="{cy + 4}" r="3.2" fill="#fffefa" fill-opacity=".72"/>'
        f'</g>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="var(--wing-ink)" stroke-width="1.95"/>'
        f'<circle cx="{cx + (1 if side == "prev" else -1)}" cy="{cy - 1}" r="{r - 1.5}" '
        f'fill="none" stroke="var(--wing-ink)" stroke-opacity=".35" stroke-width="1"/>'
        f'{front_ring}'
        f'<circle cx="{moon_x}" cy="{moon_y}" r="4.2" fill="#fffefa" stroke="var(--wing-ink)" stroke-width="1.45"/>'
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
            '<table class="sb-table"><caption>Horizon Photonics · sample figures in $ millions</caption>'
            f'<thead><tr><th scope="col">Division</th><th scope="col"{c0}>FY2025</th><th scope="col"{c1}>FY2024</th></tr></thead>'
            '<tbody>'
            f'<tr><th scope="row">Data Center Compute</th><td{c0}>$11,240</td><td{c1}>$6,530</td></tr>'
            f'<tr><th scope="row">Networking</th><td{c0}>$2,190</td><td{c1}>$1,810</td></tr>'
            f'<tr{row3_cls}><th scope="row">Sovereign Cloud</th><td{c0}>$1,390</td><td{c1}>$1,070</td></tr>'
            '</tbody></table>'
            '<div class="sb-share-block">'
            f'<div class="sb-share-head"><span>{escape(mode["eq"])}</span><strong>= {escape(mode["share_pct"])}</strong></div>'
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
            f'<div class="sb-case3d is-{mid}" style="--yaw:{yaw}deg;--pitch:{pitch}deg;--glint:{50-yaw}%">'
            '<div class="sb-stage3d">'
            '<div class="sb-phone-card">'
            '<div class="sb-camera-island"><span class="sb-lens"></span><span class="sb-lens"></span><span class="sb-lens"></span><span class="sb-rim-tag">Raised rim</span></div>'
            '<div class="sb-glare" aria-hidden="true"></div>'
            '<div class="sb-phone-art"><span>Spartina Studio</span><small>Case preview</small></div>'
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
        outcomes = mode.get('run', [i < passed for i in range(total)])
        if len(outcomes) != total or sum(outcomes) != passed:
            raise ValueError('Score does not match the comparison')
        dots = ''.join(
            '<i class="ok" aria-hidden="true"></i>' if ok else '<i aria-hidden="true"></i>'
            for ok in outcomes
        )
        return (
            '<div class="sb-dots-panel">'
            f'<div class="sb-dots-head"><span>{escape(mode["tag"])}</span><b>{passed} / {total}</b></div>'
            f'<div class="sb-dots" aria-hidden="true">{dots}</div>'
            '</div>'
            f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
        )

    raise ValueError('Unknown sandbox kind: ' + kind)


def _render_sandbox(slug, meta):
    sb = meta['sandbox']
    buttons = ''.join(
        f'<button type="button" data-sb-btn="{i}" aria-controls="case-state-{i}" aria-pressed="{"true" if i == 0 else "false"}">'
        f'{escape(m["label"])}</button>'
        for i, m in enumerate(sb['modes'])
    )
    states = ''.join(
        f'<div class="sb-state" id="case-state-{i}" data-sb-state="{i}"{"" if i == 0 else " hidden"}>'
        f'{_render_sandbox_state(sb["kind"], m)}</div>'
        for i, m in enumerate(sb['modes'])
    )
    return (
        f'<figure class="case-sandbox" data-sandbox="{slug}">'
        '<div class="sb-bar">'
        f'<span class="sb-title" id="case-demo-title">{escape(sb["title"])}</span>'
        f'<div class="sb-toggle" role="group" aria-label="Choose a condition">{buttons}</div>'
        '</div>'
        f'<div class="sb-body" aria-live="polite" aria-atomic="true">{states}</div>'
        '</figure>'
    )


# Standalone replays can sit beside template cases in the orbit. Their
# navigation cards use the same titles and colors as the star map.
ORBIT_CARDS = {
    **{s['slug']: dict(s, short_nav=s['title'], short_name=s['title'])
       for s in SATELLITES if s['kind'] == 'satellite'},
    **CASE_META,
}


def _render_wings_and_bars(slug, meta):
    prev_slug, next_slug, prev_label, next_label = orbit_neighbors(slug)
    prev_meta = ORBIT_CARDS[prev_slug]
    next_meta = ORBIT_CARDS[next_slug]
    sky_label = 'Show on the star map' if meta['sky_key'] else 'Explore the agent map'
    sky_href = f'../index.html#sky-{meta["sky_key"]}' if meta['sky_key'] else '../index.html#sky'

    orbital_bar = (
        '<nav class="orbital-bar" aria-label="Planetary orbit navigation">'
        f'<a class="orbital-bar-link is-prev" href="{prev_slug}.html">'
        f'<span aria-hidden="true">←</span><span>{escape(prev_meta["short_nav"])}</span></a>'
        f'<a class="orbital-bar-hub" href="{sky_href}">◎ Star map</a>'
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
        f'data-caption="{escape(ORBIT_CARDS[target]["question"], quote=True)}">'
        f'<span class="planet-dot" style="--dot-ink:{ORBIT_CARDS[target]["color"]};--dot-fill:{ORBIT_CARDS[target]["pigment"]}" aria-hidden="true"></span>'
        f'<span class="conn-copy"><strong>{escape(ORBIT_CARDS[target]["short_name"])}</strong>'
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
        '<span class="horizon-dir">← Previous project</span>'
        f'<strong class="horizon-name">{escape(prev_meta["short_name"])}</strong>'
        f'<span class="horizon-q">{escape(prev_meta["question"])}</span>'
        '</div></a>'
        '<div class="wing-sticky">'
        '<nav class="planet-outline" aria-label="On this page">'
        '<div class="wing-heading">On this page</div>'
        '<ol class="outline-milestones">'
        '<li><a href="#sec-context" data-role="c"><span class="role-dot" aria-hidden="true"></span>Context</a></li>'
        '<li><a href="#sec-compare" data-role="t"><span class="role-dot" aria-hidden="true"></span>Try it</a></li>'
        '<li><a href="#sec-example" data-role="e"><span class="role-dot" aria-hidden="true"></span>Example</a></li>'
        '<li><a href="#sec-idea" data-role="d"><span class="role-dot" aria-hidden="true"></span>Idea</a></li>'
        '<li><a href="#sec-verified" data-role="v"><span class="role-dot" aria-hidden="true"></span>Evidence</a></li>'
        '</ol>'
        '<div class="local-constellation">'
        '<div class="wing-heading">Connections</div>'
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
        '<span class="horizon-dir">Next project →</span>'
        f'<strong class="horizon-name">{escape(next_meta["short_name"])}</strong>'
        f'<span class="horizon-q">{escape(next_meta["question"])}</span>'
        '</div>'
        f'<div class="horizon-arc">{_horizon_planet_svg(next_slug, "next", next_meta.get("ringed", False))}</div></a>'
        '<div class="wing-sticky">'
        '<div class="planet-graph-panel">'
        '<div class="graph-block">'
        '<div class="wing-heading">Engineering Notes</div>'
        f'<ul class="graph-list note-links">{note_items}</ul>'
        '</div>'
        '<div class="graph-block">'
        '<div class="wing-heading">Related projects</div>'
        f'<ul class="graph-list planet-links">{conn_items}</ul>'
        '</div>'
        f'<a class="cosmic-cta" href="{sky_href}">'
        '<span class="cosmic-cta-orb" aria-hidden="true"></span>'
        f'<span>{sky_label} ↗</span></a>'
        '</div></div></aside>'
    )

    mobile_drawer = (
        '<details class="mobile-connections">'
        '<summary>Related projects and notes</summary>'
        '<div class="mobile-connections-body">'
        '<div class="graph-block">'
        '<div class="wing-heading">Engineering Notes</div>'
        f'<ul class="graph-list note-links">{note_items}</ul>'
        '</div>'
        '<div class="graph-block">'
        '<div class="wing-heading">Related projects</div>'
        f'<ul class="graph-list planet-links">{conn_items}</ul>'
        '</div>'
        f'<a class="cosmic-cta" href="{sky_href}">'
        '<span class="cosmic-cta-orb" aria-hidden="true"></span>'
        f'<span>{sky_label} ↗</span></a>'
        '</div></details>'
    )

    return orbital_bar, left_wing, right_wing, mobile_drawer


def _pop_section(html, pattern):
    match = re.search(pattern, html, re.S)
    if not match:
        return '', html
    return match.group(0), html[:match.start()] + html[match.end():]


def revise(text, slug, work):
    title, demo_label, caption = CASES[slug]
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
    h1_html = _format_case_h1(title, slug)
    text = re.sub(r'(<h1[^>]*>).*?</h1>', lambda m: m[1] + h1_html + '</h1>', text, count=1, flags=re.S)
    text = re.sub(r'<p class="(?:hero-intro|case-path-link)">.*?</p>', '', text, flags=re.S)
    text = text.replace('Practicum contributor (Forge) &amp; author (CS 496)', 'Northwestern Forge contributor · CS 496 prototype author')
    text = text.replace('Builder · Zhentong Ye', 'Independent project')

    # Every case can be opened from a résumé. Make the local example the first
    # action, keeping the homepage example in the breadcrumb and the original
    # references in the links menu.
    local_demo = f'<a class="primary-link" href="#sec-compare">{demo_label} ↓</a>'

    # The publisher nests archived links in a single <details> for featured
    # work. Read both formats so each destination appears just once.
    hero = re.search(r'<div class="hero-actions">((?:<details>.*?</details>|<a .*?</a>|\s+)*)</div>', text, re.S)
    if not hero:
        raise ValueError('Missing project links for ' + slug)
    links = {}
    for action in re.findall(r'<a .*?</a>', hero[1], re.S):
        href = re.search(r'href="([^"]+)"', action)[1]
        if work and href == f'../index.html#{work.key}':
            continue
        clean = re.sub(r' class="primary-link"', '', action)
        clean = re.sub(r'\s*<span>→</span>', ' →', clean)
        if not work:
            clean = re.sub(r'Read Part [IVX]+', 'Read my notes', clean)
        links.setdefault(href, clean)

    related_label = {
        'artisk-agent-product': 'Related project · Search a financial report',
        'wku-ecommerce-agent': 'Related project · Checking sales leads',
    }.get(slug)
    if related_label:
        dest = next(iter(links))
        del links[dest]
        text = text.replace('<a class="return"',
                            f'<a class="related-case" href="{dest}">{related_label} →</a><a class="return"', 1)
    if slug == 'heterogeneous-systems':
        links = {'../blog-strata-01-moe-offload.html': '<a href="../blog-strata-01-moe-offload.html">Where the model fits →</a>', **links}
    if slug == 'financial-rag' and '../browser-rag/inspector.html' in links:
        labs = '../browser-rag/inspector.html'
        links = {labs: links[labs], **links}
    first = links.pop(next(iter(links))) if links else ''
    extra = '<details><summary>More links</summary><div>' + ''.join(links.values()) + '</div></details>' if links else ''
    text = text.replace(hero[0], f'<div class="hero-actions">{local_demo}{first}{extra}</div>', 1)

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
    flow_compact = ''
    if slug == 'weflow-harness':
        compact = (
            '<dl class="chat-paths">'
            '<div><dt>Take one result first</dt><dd>Tuesday → Private → Empty</dd></div>'
            '<div><dt>Check access first</dt><dd>Packaging → Thursday proposed</dd></div>'
            '</dl>'
        )
        flow_compact = (
            '<ol class="chat-paths">'
            '<li><b>Chats</b> Which room is asking?</li>'
            '<li><b>Search</b> Which sources can it read?</li>'
            '<li><b>Memory</b> Where did the fact come from?</li>'
            '<li><b>Tools</b> Which actions appear?</li>'
            '<li><b>Send</b> Has anyone approved the draft?</li>'
            '</ol>'
        )
    if slug in {'qwen-tool-call-controller', 'wku-ecommerce-agent'}:
        tests = slug == 'qwen-tool-call-controller'
        samples = (
            [('Direct prompt', 0, 7), ('With controller', 7, 7), ('New tasks', 7, 10)]
            if tests else [('Demand within forecast', 9, 10)]
        )
        label = 'Tests passed' if tests else 'P90 coverage target'
        compact = f'<div class="phone-score"><strong>{label}</strong>'
        for index, (stage, passed, total) in enumerate(samples):
            outcomes = QWEN_RUNS[index] if tests else [i < passed for i in range(total)]
            marks = ''.join('<i class="ok"></i>' if ok else '<i></i>' for ok in outcomes)
            compact += (
                f'<div><span>{stage}</span><b>{passed} / {total}</b></div>'
                f'<div class="dots" aria-hidden="true">{marks}</div>'
            )
        compact += '<small>' + (
            'Crosses mark failed tests. The last row missed tasks 4, 5 and 7.' if tests else 'The cross marks a day when demand exceeds the forecast.'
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
        f'{flow_compact}'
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
            '<summary>Implementation details</summary>'
            f'<div class="tech-drawer-body">{decomp_block}</div>'
            '</details>'
        )

    orbital_bar, left_wing, right_wing, mobile_drawer = _render_wings_and_bars(slug, meta)

    further_reading = (
        f'<p class="case-reading-links">{meta["further_reading"]}</p>'
        if meta.get('further_reading') else ''
    )
    five_sections = (
        '<section class="passage" data-role="c" id="sec-context">'
        '<header class="tagline"><span class="tag">Context</span>'
        '</header>'
        f'{scope_block}'
        '</section>'

        '<section class="passage" data-role="t" id="sec-compare" tabindex="-1" aria-labelledby="case-demo-title">'
        '<header class="tagline"><span class="tag">Try it</span>'
        f'<span class="tagline-hint">{escape(meta["compare_lead"])}</span></header>'
        f'{_render_sandbox(slug, meta)}'
        '<nav class="demo-exit" aria-label="Project sections">'
        '<a href="#brief-title">↑ Project overview</a><a href="#sec-example">View diagram ↓</a></nav>'
        '</section>'

        '<section class="passage" data-role="e" id="sec-example">'
        '<header class="tagline"><span class="tag">Example</span>'
        f'<span class="tagline-hint">{escape(meta["example_label"])}</span></header>'
        f'<p class="passage-lead">{escape(meta["example_lead"])}</p>'
        f'{fig1_html}'
        '</section>'

        '<section class="passage" data-role="d" id="sec-idea">'
        '<header class="tagline"><span class="tag">Idea</span>'
        '<span class="tagline-hint">How it works</span></header>'
        f'<p class="passage-lead">{meta["idea_lead_html"] if "idea_lead_html" in meta else escape(meta["idea_lead"])}</p>'
        f'{fig2_html}{further_reading}'
        f'{deep_figures_html}'
        '</section>'

        '<section class="passage" data-role="v" id="sec-verified">'
        '<header class="tagline"><span class="tag">Evidence</span>'
        '<span class="tagline-hint">Results and limits</span></header>'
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
