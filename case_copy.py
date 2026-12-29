"""Planetary Horizon case-study copy, 5-tag structure, and 16 interactive sandboxes."""
from html import escape
import re

from grass_story import deployment_replay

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

from build_universe_graph import ARCHIVED, ORBIT_ORDER

ARCHIVED_ORBIT = {k: (v['prev'], v['next']) for k, v in ARCHIVED.items()}

ORBIT_LINK_LABELS = {('agent-continue', 'qwen-tool-call-controller'): 'Tool calls',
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
        'How does a team track a job in WeFlow?',
        'Switch roles',
        'If a search keeps just one result and Training takes that spot, removing the private message leaves the reader with nothing.',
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


WEFLOW_CODE = 'https://github.com/1235357/weflow-harness/blob/bcfd82f5d3bc3f9ac56795f203ea0fdb7eb97845/'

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
        '<th scope="col">Hybrid Python</th></tr></thead>'
        '<tbody><tr><th scope="row">39</th><td>Found</td><td>Found</td></tr>'
        '<tr><th scope="row">40</th><td>Found</td><td class="miss">Missing</td></tr></tbody></table>'
        '<p class="passage-lead">When 40 private hits fill the global cutoff first, the second hybrid run drops the public notice.</p>'
        '<p class="notice-sources">'
        + _wiki_note('blog-weflow-02-rbac-ledger.html', 'Follow the notice through the search')
        + f'{link}<a class="wiki" href="{browser}">Browser search ↗</a>'
        + '<a class="wiki" href="https://github.com/1235357/weflow-harness/blob/c1d4c72d63597a5396a794246f997b3191f7b251/examples/notice_cutoff.py">Replay both Python searches ↗</a></p>'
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
            'The browser said “connected,” yet my command stalled. I built Agent Continue and its Windows-to-Linux bridge with coding agents to isolate '
            + _wiki_note('blog-ac-03-l1-l6-recovery.html', 'where a tool call stops')
            + '.'
        ),
        'further_reading': (
            'Each profile tracks up to 8 chats (3 concurrent, 1.2 s spacing) and staggers retries under host memory pressure; compare '
            + _wiki_planet('heterogeneous-systems', 'Heterogeneous Systems')
            + '.'
        ),
        'example_lead': (
            'A green badge only proves the browser reached Windows; a 403 key mismatch or 423 operator pause still halts execution locally.'
        ),
        'idea_lead': (
            'HTTP 200 only means the diagnostic JSON arrived. Each layer reports its own verdict, so a skipped SSH probe leaves Linux reachability untested.'
        ),
        'tradeoff': (
            'Treat /readyz HTTP 200 or a reopened SSH port as "ready to dispatch."',
            'Probe L1 to L6 separately (403 key, 423 pause, client file-read marker) before sending Linux work.',
            'Adds a <5 s pre-flight check and 1.2 s per-site spacing, trading burst speed for zero blind retries across 84 test suites.',
        ),
        'fig2_caption': 'The local check follows six steps. When /ext/status returns 403 with invalid_extension_token, the bridge rejected the browser key.',
        'compare_lead': 'Compare a rejected key, a pause and a successful local check.',
        'verified_lead': 'v6.8.3 exposes 18 core and 8 desktop MCP tools, supervises OpenSSH and HTTPS OAuth 2.1 relays across 84 test suites, and verifies actual client file reads separately from local self-tests.',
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
        'question': 'How does a chat agent keep track of a job?',
        'example_label': 'One slot, two chats',
        'context_html': (
            'In team chats, the newest file is often not the reviewed cut. I worked with coding agents on '
            + _wiki_note('blog-weflow-02-rbac-ledger.html', 'pre-ranking permissions')
            + ' and reply recovery; try the open-source '
            + '<a href="https://1235357.github.io/weflow-harness/team.html">WeFlow console</a>.'
        ),
        'further_reading': (
            'See how '
            + _wiki_note('blog-weflow-09-project-hint-and-scope.html', 'a private message can still rank second')
            + ' or follow a command through '
            + _wiki_planet('agent-continue', 'Agent Continue')
            + '.'
        ),
        'example_lead': (
            'A customer asks for a shipping date while Packaging proposes Thursday privately. '
            'If Tuesday’s training chat fills that one spot first, post-filtering returns nothing.'
        ),
        'idea_lead': (
            'The browser lab and keyword search restrict room access before scoring; '
            'the hybrid Python path pulls up to 40 keyword matches first, which can crowd out a public notice.'
        ),
        'tradeoff': (
            'Fetch top keyword matches globally across rooms, then strip private chats afterward.',
            'Filter permitted room scopes before ranking, and require paste-readback plus receipt checks before sending.',
            'Scoped queries cannot share one global top-K cache, trading cache reuse for zero private DM leaks (1,099 raw notes pruned to 51 scoped rows).',
        ),
        'fig2_caption': 'The five tabs use sample data to show what the assistant can read, remember and send.',
        'compare_lead': 'Keep the question, change the reader.',
        'verified_lead': (
            'Verified across 125+ pytest checks and 7/7 Node lab suites: 34 MCP tools narrow to 11 read-only tools for restricted callers, and every local “Wednesday” sample stayed isolated by role.'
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
            'Shoppers could not judge camera-rim height from a flat top-down render. I tuned Three.js lighting, shadows and rim geometry in Spartina Studio.'
        ),
        'example_lead': (
            'Tilt the case: specular glare sweeps across the backplate while the raised camera lip holds its position.'
        ),
        'idea_lead_html': (
            'A softer shadow can make an unchanged rim look taller, so I split viewer lighting checks from mesh bounds; see how to '
            + _wiki_note('06-evaluation-labels-before-scores.html#camera-rim', 'check what the picture can tell you')
            + '.'
        ),
        'tradeoff': (
            'Validate the 3D phone-case customizer with a single rendered screenshot diff.',
            'Decouple Three.js PBR lighting and contact-shadow checks from camera-opening mesh geometry tests.',
            'Maintains two separate test harnesses (within 1,620 Vitest checks alongside 6-market BigInt pricing), while physical snap-fit still requires a molded sample.',
        ),
        'fig2_caption': 'The model sets the height of the rim. The lighting changes how high it looks.',
        'compare_lead': 'Tilt the 3D card to see surface glare move while camera-rim geometry stays fixed.',
        'verified_lead': 'Shipped metadata in PR #97, empty-card and selection fixes in #98, and PBR lighting, contact shadows and camera-rim geometry in #99 within a 1,620-test Vitest suite.',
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
            'Customers hated repeating their story across handoffs. During my Artisk internship, I built four React and TypeScript views sharing one intake history.'
        ),
        'example_lead': 'When a customer says, “I already sent the documents,” the next specialist sees the upload timestamp immediately.',
        'idea_lead': (
            'All four views read one typed case history linked to a 180-node concept graph, and a citation gate blocks drafts without a source ID.'
        ),
        'tradeoff': (
            'Keep separate local form state per specialist tab and validate citations after draft export.',
            'Bind all four React/TS views to one intake store and block any draft card missing a concept-graph node ID.',
            'Requires strict schema typing upfront across 180 nodes and 571 edges, withholding uncited drafts until a source record is attached.',
        ),
        'fig2_caption': 'The four views share one case history. The graph connects 180 nodes through 571 links.',
        'compare_lead': 'Change what the second specialist can see. Then remove a citation.',
        'verified_lead': 'My teammates and I wrote 41 checks covering view structure and citation rules; the production repository stays private at Artisk.',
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
            'One filing row often lists two fiscal years side by side. I built a Python retrieval API and browser lab that pin each figure to its '
            + _wiki_note('01-two-lifecycles.html', 'original page')
            + ' and '
            + _wiki_note('09-structured-data-rag.html', 'column heading')
            + '.'
        ),
        'further_reading': (
            'The '
            + _wiki_planet('browser-rag-evidence-inspector', 'PDF Evidence Inspector')
            + ' keeps the highlight attached to the open document.'
        ),
        'example_lead': (
            'Compute’s share requires dividing by the full-year total in the same column; dropping Sovereign Cloud inflates 75.84% to 83.69%.'
        ),
        'idea_lead': (
            'Each indexed passage keeps its PDF page and UTF-16 character offsets so clicking a hit highlights the exact row and column header.'
        ),
        'tradeoff': (
            'Chunk PDF tables into flat 512-character passages and let the LLM compute revenue shares.',
            'Preserve UTF-16 page spans plus table headers, and verify that year, metric and amount share one structured row.',
            'Indexes both prose spans and 531 structured table cells (204 quarterly, 327 annual) and abstains when a period or denominator row is missing.',
        ),
        'fig2_caption': 'Search ranks passages by words and meaning. The viewer uses the saved positions to highlight the match.',
        'compare_lead': 'Switch fiscal years or omit Sovereign Cloud to see how column alignment and dropped rows alter Compute’s share.',
        'verified_lead': 'Evaluated on 48 queries across 64 documents in the browser notebook and 605 CI tests in the Python EvidenceService, including same-row fiscal-year verification.',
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
            'A slow worker reply from PDF A could paint highlights onto PDF B. In Northwestern CS 381, I attached '
            + _wiki_note('07-operational-receipts.html', 'document and query IDs')
            + ' to discard stale replies.'
        ),
        'further_reading': (
            'The same viewer powers '
            + _wiki_planet('financial-rag', 'Financial RAG')
            + '.'
        ),
        'example_lead': (
            'Even inside one PDF, an earlier search for “revenue” can finish after a newer search for “costs,” so filename matching fails.'
        ),
        'idea_lead': (
            'Before updating the screen, the viewer checks worker instance, open document ID and active query ID; any mismatch drops the reply.'
        ),
        'tradeoff': (
            'Key incoming Web Worker search replies by PDF filename alone.',
            'Stamp every worker request with worker epoch, document ID and query ID; drop any reply missing the active triple.',
            'Discards in-flight worker computation on tab or query switches rather than caching partial highlights.',
        ),
        'fig2_caption': 'The file can change while the search runs. The search can also change while the file stays open.',
        'compare_lead': 'Compare what happens when the viewer checks the IDs and when it skips the check.',
        'verified_lead': 'Eight regression tests enforce document and query ID ownership across worker restarts, backed by a Windows Chromium smoke check on a two-page financial PDF.',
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
            'Planners can guess the right action steps while pointing to the wrong video clip. As first author of OSEF (arXiv:2607.29401v3), I built training-free '
            + _wiki_note('blog-osef-video-evidence.html', 'overlap evidence pooling')
            + '.'
        ),
        'further_reading': (
            'See '
            + _wiki_note('blog-osef-03-reference-sensitivity.html', 'how reference timestamps shift the score')
            + ' or compare split leakage in '
            + _wiki_planet('llava-gi', 'LLaVA-GI')
            + '.'
        ),
        'example_lead': (
            'With video features zeroed across three NIV runs (333 cases), text priors predicted all three steps 71.87% of the time yet grounded the clip in only 8.01%.'
        ),
        'idea_lead': (
            'Overlapping clips in one video often split probability across the same sequence; OSEF sums compatible mass before selecting a plan.'
        ),
        'tradeoff': (
            'Pick the single highest-scoring video window and rank all 11 benchmarks together.',
            'Pool probability mass across overlapping same-video clips backing the same plan, and audit train-val leakage and endpoint rounding.',
            'Training-free pooling (+2.40 to +6.79 pp on 16-bin grids) flips to −3.10 pp on unsnapped NIV endpoints, and withholding GUIDE removes 1,291 leaky rows.',
        ),
        'fig2_caption': 'Each compatible window in the same video contributes its probability for this plan, even if it ranks a different plan first.',
        'compare_lead': 'See how two clips can beat one. Then keep the predictions and change how the reference interval is scored.',
        'verified_lead': 'Across 11 sources (25,750 three-step videos), pooling gained +2.40 to +6.79 pp on 16-bin grids; we excluded GUIDE after finding 933/1,291 validation plans in training.',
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
            'Random question splits can leak the same endoscopy frame into validation. At Wenzhou-Kean University, I audited '
            + _wiki_note('blog-llava-gi.html', 'repeated frames')
            + ' and ran LoRA evaluations with Lareina2441.'
        ),
        'further_reading': (
            'Follow '
            + _wiki_note('blog-llava-gi-02-question-through-inference.html', 'one question through inference')
            + ' or compare video split checks in '
            + _wiki_planet('osef-video-evidence', 'OSEF')
            + '.'
        ),
        'example_lead': (
            'If one question asks polyp size and another asks location on Frame 104, splitting by question shows the model the same image twice.'
        ),
        'idea_lead': (
            'Group every question sharing an image ID into one split before comparing zero-shot LLaVA-13B against our rank-128 LoRA adapter.'
        ),
        'tradeoff': (
            'Split medical VQA datasets randomly by question row and treat higher CIDEr as clinical accuracy.',
            'Audit image-ID intersections across splits and group all questions for an endoscopy frame together.',
            'Finds 16 of 322 validation rows sharing a training image ID, and bounds ROUGE-1/CIDEr strictly to caption wording overlap.',
        ),
        'fig2_caption': 'One image ID appears in both source lists. It accounts for 16 of 322 validation rows. The example below shows how grouping by ID would change a split.',
        'compare_lead': 'Follow two sample frames, 104 and 209, as the split changes.',
        'verified_lead': 'Lareina2441 hosts the training code and LoRA weights; ROUGE-1 and CIDEr score wording overlap against reference captions rather than clinical diagnosis.',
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
            'A scanner can capture a label photo and still lack text OCR in its installed firmware. With our Northwestern Forge team, I audited '
            + _wiki_note('blog-zebra-02-versioned-triage.html', 'versioned Zebra manuals')
            + ' and built a separate '
            + _wiki_planet('cs496-support-evidence-gate', 'CS 496 prototype')
            + ' to check device prerequisites.'
        ),
        'example_lead': (
            'The developer cited the 11.2 guide without naming the scanner’s DataWedge build. '
            'Because minor updates add settings within one manual edition, I check release notes for the exact installed build first.'
        ),
        'idea_lead': (
            'Forum threads showed where developers stalled; our team checked each proposed edit against the matching guide edition and archived the verbatim passage.'
        ),
        'tradeoff': (
            'Divide 9 documentation findings by 54 forum cases as a portal error rate and auto-answer from the cited manual.',
            'Track developer questions (54) separately from version-pinned manual defects (9), and ask for the exact DataWedge build first.',
            'Requires manual edition checks across 58 TechDocs portals instead of one headline percentage, preventing wrong-firmware config advice.',
        ),
        'fig2_caption': 'The register tracks developer questions and verified documentation issues separately.',
        'further_reading': (
            'Compare <code>selected_workflow_name</code> in Zebra’s tables: only 15.0 lists <code>free_form_ocr</code> beside <code>free_form_capture</code>.'
            '<span class="notice-sources">'
            '<a href="https://techdocs.zebra.com/datawedge/11-2/guide/api/setconfig/#workflowinputparameters">11.2 Set Config table ↗</a>'
            '<a href="https://techdocs.zebra.com/datawedge/15-0/guide/api/setconfig/#workflowinputparameters">15.0 Set Config table ↗</a>'
            '</span>'
        ),
        'compare_lead': 'Keep the same scanner and switch guides. Which settings appear in each table?',
        'verified_lead': 'Across 58 portals (2,274 pages) and 2,935 forum threads (1,439 screened, 905 mobile software), our team curated 54 cases, verified 9 manual findings, and shipped Chrome extension v1.1.0 (v1.2.0 relay in source).',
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
                    'query': 'Northwestern Forge · What did we count?',
                    'rows': (
                        ('905 relevant threads', 'AI-assisted topic screening · Dec 27', 'open'),
                        ('54 curated Forge cases', 'Questions the team reviewed by hand', 'open'),
                        ('9 verified TechDocs findings', 'Issues checked against specific guide editions', 'open'),
                    ),
                    'strong': 'Why can’t we divide nine by 54 to get an error rate?',
                    'text': 'One question can involve several manuals. Several questions can point to the same sentence. The team counted questions and documentation issues separately.',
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
            'Technicians often name the handheld model (TC52) and omit the OS build. Building on '
            + _wiki_planet('zebra-techdocs', 'Forge × Zebra')
            + ', I wrote a separate CS 496 Python prototype that '
            + _wiki_note('blog-cs496-evidence-agent.html', 'checks prerequisites first')
            + '.'
        ),
        'further_reading': (
            'The '
            + _wiki_note('blog-cs496-02-audit-the-receipt.html', 'saved receipt')
            + ' logs why the gate asked, stopped or cited a passage.'
        ),
        'example_lead': (
            'When a fix requires Android 13+ and the ticket only names a TC52, drafting instructions immediately risks breaking an Android 11 device.'
        ),
        'idea_lead': (
            'Missing facts trigger ASK; failed requirements trigger STOP; only a verified match prepares a source-pinned prompt.'
        ),
        'tradeoff': (
            'Retrieve top manual passages immediately and tell the LLM prompt to hedge if device versions are missing.',
            'Evaluate device, OS and memory preconditions in 3-valued logic (ASK, STOP, CITE) before any model call.',
            'Adds one clarifying turn when OS build is unknown, trading instant prose for zero incompatible instructions and offline JSON receipts (80 unittest modules).',
        ),
        'fig2_caption': 'The prototype saves its decision in a local JSON file, including whether it called the model.',
        'compare_lead': 'Leave the version blank, then try Android 11 and Android 13.',
        'verified_lead': 'Backed by 80 unittest modules, the Python gate logs every ASK, STOP or CITE decision to a local JSON receipt with zero network calls.',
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
            'Our 125B MoE model exceeded a single 24 GiB graphics card. At Spartina Technology, I '
            + _wiki_note('blog-strata-01-moe-offload.html', 'split the weights')
            + ' across GPU VRAM and system memory.'
        ),
        'further_reading': (
            'Follow '
            + _wiki_note('blog-strata-04-request-admission.html', 'admission under memory pressure')
            + ' or compare '
            + _wiki_planet('weflow-harness', 'WeFlow')
            + ' and '
            + _wiki_planet('agent-continue', 'Agent Continue')
            + '.'
        ),
        'example_lead': (
            'A 163.3 GB checkpoint takes 152.08 GiB in binary units. After reserving 16 GiB for the OS, a 128 GiB RAM + 24 GiB GPU host leaves 136 GiB usable and falls 16.08 GiB short.'
        ),
        'idea_lead': (
            'Each token activates only a subset of MoE experts: hot experts and the 8-bit KV cache stay in 24 GiB VRAM while cold experts stream from 250 GiB system memory.'
        ),
        'tradeoff': (
            'Quantize the entire 125B model aggressively until it squeezes onto one 24 GiB graphics card.',
            'Pin hot router/attention layers and an 8-bit KV cache in 24 GiB GPU VRAM while streaming cold MoE experts from 250 GiB DDR5 system memory.',
            'Accepts PCIe bus latency on cold experts in exchange for weight fidelity and a 262,144-token standby window behind a 3-tier failover router.',
        ),
        'fig2_caption': 'One endpoint routes requests across three tiers. The standby machine has 250 GiB of system memory alongside the 24 GiB graphics card.',
        'compare_lead': 'Compare two memory budgets, then follow the fallback route.',
        'verified_lead': 'The standby tier serves up to 262,144 context tokens using 24 GiB GPU VRAM plus 250 GiB DDR5 system memory behind one 3-tier failover endpoint, while burst media workers free VRAM on exit.',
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
            'In Northwestern CS 461, I kept Qwen2.5-3B weights frozen and built a stateful Python controller that '
            + _wiki_note('qwen-serving-cutover.html#worked-trace-frozen-qwen25-3b-0-7-7-7', 'passes columns by handle')
            + '.'
        ),
        'further_reading': (
            'See '
            + _wiki_planet('heterogeneous-systems', 'Heterogeneous Systems')
            + ' for local serving limits.'
        ),
        'example_lead': (
            'Three books sell for $12 each with $5 printing per copy: subtracting $5 once per order gives $31 instead of $21, with zero tool errors.'
        ),
        'idea_lead': (
            'Qwen emits JSON tool calls referencing named column handles; Python validates types and runs the math, while formula choice stays with the model.'
        ),
        'tradeoff': (
            'Fine-tune the 3B model or paste 40-row tables directly into chain-of-thought arithmetic.',
            'Freeze Qwen2.5-3B, store intermediate columns under short Python handles, and validate JSON tool args before execution.',
            'Eliminated syntax and arithmetic crashes (0/7 to 7/7), while 10 new tasks (7/10) proved valid tool calls cannot catch wrong per-order vs. per-item formulas.',
        ),
        'fig2_caption': 'The controller checks the format and available tools. The task itself tells us whether the choice made sense.',
        'compare_lead': 'Qwen passed 0/7 with a direct prompt and 7/7 with the controller and Python tools. On ten new tasks it passed 7/10.',
        'verified_lead': 'Scored within 1% numeric tolerance (counting one required refusal as a pass) with Qwen2.5-3B weights held fixed across both benchmarks.',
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
            + ' so majority votes cannot erase a valid bug report; I built '
            + _wiki_note('blog-reviewreceipt-blind.html', 'ReviewReceipt')
            + ' separately to test position bias.'
        ),
        'further_reading': (
            'Compare how the '
            + _wiki_planet('cs496-support-evidence-gate', 'support agent')
            + ' withholds advice when a device version is missing.'
        ),
        'example_lead': (
            'In ReviewReceipt, Rater 1 picks A and Rater 2 picks B: because Rater 2 saw the candidates swapped, both actually voted for Answer X.'
        ),
        'idea_lead': (
            'ReviewReceipt canonicalizes swapped blind ballots after two votes lock; DebateEngine anonymizes Pydantic v2 critiques and preserves minority dissent.'
        ),
        'tradeoff': (
            'Let majority voting summarize multi-agent code reviews and show side-by-side A/B drafts in fixed column order.',
            'Retain typed minority critiques for SARIF export in DebateEngine, and swap masked A/B order across voters in ReviewReceipt.',
            'Separates counted replies from readable proposals (halting the judge when 0 proposals parse) and waits for two locked ballots before unmasking.',
        ),
        'fig2_caption': 'The two tools preserve different details. One keeps minority objections. The other records what each reviewer actually saw.',
        'compare_lead': 'Switch to the two reviewers and follow answer X through both ballots.',
        'verified_lead': 'JerryshuaiwuDong and I shipped DebateEngine v0.2.0 on PyPI with 3 MCP tools, CIS sycophancy scoring and a GitHub SARIF gate; I built ReviewReceipt independently.',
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
            'Full-window normalization lets Friday’s news leak into Monday’s signal. For our CS 310 team, I built the '
            + _wiki_note('blog-newspulse-cs310.html', 'walk-forward backtest')
            + ' and '
            + _wiki_note('blog-newspulse-02-keep-the-run-together.html', 'stage-checked CLI')
            + '.'
        ),
        'further_reading': (
            'Compare how reference timestamps shift scores in '
            + _wiki_planet('osef-video-evidence', 'OSEF')
            + '.'
        ),
        'example_lead': (
            'Standardizing Monday’s headlines with a full-week mean quietly hands the forecast four days of future news.'
        ),
        'idea_lead': (
            'Each fold fits only on dates prior to Day t, validates intermediate sentiment-to-signal files, and compares against an always-up baseline.'
        ),
        'tradeoff': (
            'Normalize headline sentiment across the full sample window before scoring daily return signals.',
            'Fit rolling statistics strictly on prior dates (< t), validate JSON schemas between CLI stages, and benchmark against an always-up baseline.',
            'Early folds train on smaller windows, and daily UTC buckets still require intraday timestamps to exclude post-4 p.m. ET headlines.',
        ),
        'fig2_caption': 'Each stage checks its input before passing the result along. The training cutoff moves with the forecast date.',
        'compare_lead': 'Move the cutoff and watch which dates enter training.',
        'verified_lead': 'The CLI enforces schema checks between sentiment, correlation and signal stages, and the static browser demo replays bundled fixtures without AWS credentials.',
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
        'short_name': 'Sales Lead Review',
        'short_nav': 'Sales Lead Review',
        'sky_key': 'wku-overseas-lead-qualification',
        'cluster': 'frontend',
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'question': 'Which sales leads merit follow-up?',
        'example_label': 'A good match with a stale address',
        'context_html': (
            'For a university–industry prototype, I designed a three-axis scorecard that separates product fit, buyer identity and contact freshness.'
        ),
        'further_reading': (
            'Human '
            + _wiki_note('blog-email-02-sha256-approval.html', 'draft sign-off')
            + ' happens before sending; compare scoped message search in '
            + _wiki_planet('weflow-harness', 'WeFlow')
            + '.'
        ),
        'example_lead': (
            'Provider A lists ten outdated emails for a strong buyer while Provider B lists one active address; counting contacts ranks the dead list first.'
        ),
        'idea_lead': (
            'Keeping product fit separate from contact quality preserves strong buyers on the shortlist while flagging stale emails for human verification.'
        ),
        'tradeoff': (
            'Rank prospective buyers with one blended score combining product keywords and email count.',
            'Score product fit, buyer identity and contact freshness on three separate axes with source URLs and mandatory human sign-off.',
            'Reviewers verify flagged contacts manually before outreach rather than running automated bulk email sends.',
        ),
        'fig2_caption': 'Records from five providers feed a shortlist. A source link lets reviewers check a contact before approving a draft.',
        'compare_lead': 'Compare a ranking based on counts with a review of each contact.',
        'verified_lead': 'I built the weighted proof-of-concept scorecard, review dashboard, CSV templates and CRM field mappings on sample records; live sales outcomes stayed outside scope.',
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


def _render_wings_and_bars(slug, meta):
    prev_slug, next_slug, prev_label, next_label = orbit_neighbors(slug)
    prev_meta = CASE_META[prev_slug]
    next_meta = CASE_META[next_slug]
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


def _render_tradeoff_strip(meta):
    tradeoff = meta.get('tradeoff')
    if not tradeoff:
        return ''
    first_instinct, invariant, cost_accepted = tradeoff
    arrow = (
        '<svg class="to-arrow" viewBox="0 0 24 16" width="20" height="14" aria-hidden="true" '
        'fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M2 8h18M15 3l5 5-5 5"/></svg>'
    )
    return (
        '<div class="tradeoff-strip" role="region" aria-label="Engineering trade-off">'
        '<div class="to-card is-trap">'
        '<span class="to-kicker">First instinct · What breaks</span>'
        f'<p>{escape(first_instinct)}</p></div>'
        f'{arrow}'
        '<div class="to-card is-fix">'
        '<span class="to-kicker">Invariant I enforced</span>'
        f'<p>{escape(invariant)}</p></div>'
        f'{arrow}'
        '<div class="to-card is-cost">'
        '<span class="to-kicker">Trade-off accepted</span>'
        f'<p>{escape(cost_accepted)}</p></div>'
        '</div>'
    )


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
    if slug == 'qwen-tool-call-controller':
        samples = [('Direct prompt', 0, 7), ('With controller', 7, 7), ('New tasks', 7, 10)]
        label = 'Tests passed'
        compact = f'<div class="phone-score"><strong>{label}</strong>'
        for index, (stage, passed, total) in enumerate(samples):
            outcomes = QWEN_RUNS[index]
            marks = ''.join('<i class="ok"></i>' if ok else '<i></i>' for ok in outcomes)
            compact += (
                f'<div><span>{stage}</span><b>{passed} / {total}</b></div>'
                f'<div class="dots" aria-hidden="true">{marks}</div>'
            )
        compact += '<small>' + (
            'Crosses mark failed tests. The last row missed tasks 4, 5 and 7.'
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

    if slug == 'osef-video-evidence':
        deep_figures_html = primary_fig_block
        if secondary_fig_block:
            deep_figures_html += (
                '<details class="technical-figures"><summary>Explore Paper Figure 2 (CVSPP benchmark audit)</summary>'
                f'{secondary_fig_block}</details>'
            )
    else:
        deep_figures_html = ''.join(b for b in (primary_fig_block, secondary_fig_block) if b)
        if deep_figures_html:
            deep_figures_html = (
                '<details class="technical-figures"><summary>Explore the detailed diagrams</summary>'
                f'{deep_figures_html}</details>'
            )

    reading_map_block = ''
    if leftover_sections and 'id="chapter-reading-map"' in leftover_sections:
        reading_map_block, leftover_sections = _pop_section(
            leftover_sections, r'<section [^>]*id="chapter-reading-map"[^>]*>.*?</section>'
        )
        leftover_sections = leftover_sections.strip()

    drawer_parts = ''.join(b for b in (decisions_block, reading_map_block, decomp_block) if b)
    tech_drawer_html = ''
    if drawer_parts:
        drawer_label = 'Design decisions & implementation details' if decomp_block else 'Design decisions & edge cases'
        tech_drawer_html = (
            '<details class="tech-drawer">'
            f'<summary>{escape(drawer_label)}</summary>'
            f'<div class="tech-drawer-body">{drawer_parts}</div>'
            '</details>'
        )

    orbital_bar, left_wing, right_wing, mobile_drawer = _render_wings_and_bars(slug, meta)
    tradeoff_html = _render_tradeoff_strip(meta)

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
        f'{tradeoff_html}'
        f'{fig2_html}{further_reading}'
        f'{deep_figures_html}'
        '</section>'
        f'{deployment_replay() if slug == "weflow-harness" else ""}'

        '<section class="passage" data-role="v" id="sec-verified">'
        '<header class="tagline"><span class="tag">Evidence</span>'
        '<span class="tagline-hint">Results and limits</span></header>'
        f'<p class="passage-lead">{escape(meta["verified_lead"])}</p>{_source_link(slug)}'
        f'{summary_block}'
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
