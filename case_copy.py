"""Planetary Horizon case-study copy, 5-tag structure, and 16 interactive sandboxes."""
from fractions import Fraction
from html import escape
from math import ceil, floor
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
    'spartina-studio': 'a phone case',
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
        'From a winter poem to a phone case',
        'Try the artwork',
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


WEFLOW_CODE = 'https://github.com/1235357/weflow-harness/blob/b8645e08465a25ccce28d2b2bd1dad20eefd24dc/'

SOURCE_LINKS = {
    'financial-rag': ('See why the right page can give the wrong year', 'https://github.com/1235357/nvidia-financial-rag/blob/f5b2e34d726cdb8d7b5c1bbdfc20c8e714156d49/docs/fiscal-year-check.md'),
    'cs496-support-evidence-gate': ('Read the v0.17.0 side panel notes', 'https://github.com/1235357/cs496-evidence-agent/blob/55c6c1b/README.md'),
    'agent-continue': ('See the v6.3.0 scheduler tests', 'https://github.com/Spartina-Technology/agent-continue/blob/v6.3.0/tests/task-pool-tests.mjs'),
    'weflow-harness': ('Hybrid search · Python keyword step', WEFLOW_CODE + 'weflow/rag/engine.py#L443-L476'),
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
        '<caption>One public notice, two versions of the search</caption>'
        '<thead><tr><th scope="col">Private messages</th><th scope="col">Old query</th>'
        '<th scope="col">Revised query</th></tr></thead>'
        '<tbody><tr><th scope="row">39</th><td>Found</td><td>Found</td></tr>'
        '<tr><th scope="row">40</th><td class="miss">Missing</td><td>Found</td></tr></tbody></table>'
        '<p class="passage-lead">In a local replay, the first 40 matches were private. The old query missed the public notice even when asked for 50 results. The revised query checks access before it fills the 40 slots.</p>'
        '<p class="notice-sources">'
        + _wiki_note('blog-weflow-02-rbac-ledger.html', 'Trace the old and revised queries')
        + f'{link}<a class="wiki" href="{browser}">Browser search ↗</a>'
        + '<a class="wiki" href="https://github.com/1235357/weflow-harness/blob/a69aff76b4e908637cd0858f2dc75d386489ffd5/examples/notice_cutoff.py">Old replay ↗</a>'
        + f'<a class="wiki" href="{WEFLOW_CODE}examples/notice_cutoff.py">Revised replay ↗</a></p>'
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
            'A profile can track eight chats and dispatch three at a time. Dispatches to the same origin start at least 1.2 seconds apart. For memory limits, see '
            + _wiki_planet('heterogeneous-systems', 'Heterogeneous Systems')
            + '.'
        ),
        'example_lead': (
            'A pause stops the command on Windows. What would a Linux log show for a command that never left the bridge?'
        ),
        'idea_lead': (
            'I read each check in order. A skipped SSH check leaves Linux reachability open.'
        ),
        'tradeoff': (
            'The browser can reach Windows while a command is still waiting.',
            'I check the error with the status code. Here, 403 flags a rejected key and 423 a pause.',
            'Checking the client takes another step. It tells me whether the client could actually read the file.',
        ),
        'fig2_caption': 'The local check follows six steps. When /ext/status returns 403 with invalid_extension_token, the bridge rejected the browser key.',
        'compare_lead': 'Compare a rejected key, a pause and a successful local check.',
        'verified_lead': 'In v6.8.6, the Windows bridge checks a fresh test file against the chat reply and one new log entry. A green connection badge alone tells me only that a service answered.',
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
        'question': 'Who can see the proposed shipping date?',
        'example_label': 'One question, three rooms',
        'context_html': (
            'In this demo, a customer wants a shipping date. The only proposal is in a private chat. I worked with coding agents on '
            + _wiki_note('blog-weflow-02-rbac-ledger.html', 'pre-ranking permissions')
            + ' and reply recovery in the open-source '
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
            'The public FAQ says three to five business days. Packaging suggests Thursday in a private chat. Neither message confirms a shipping date.'
        ),
        'idea_lead': (
            'I check who can read a room before I sort keyword matches. Try the two roles and watch which message disappears.'
        ),
        'tradeoff': (
            'A private message can take the last spot in a search, even if we hide it later.',
            'In the keyword path, only rooms the reader can open compete for a spot.',
            'Ranking only the allowed matches can take more work. The search still uses word frequencies across the shared index.',
        ),
        'fig2_caption': 'The five tabs use sample data to show what the assistant can read, remember and send.',
        'compare_lead': 'Keep the question, change the reader.',
        'verified_lead': (
            'The customer sees one public guide. Packaging can also see the proposed date. A separate Python replay checks whether private messages can crowd a public notice out of the results.'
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
            ('heterogeneous-systems', 'Self-hosted team workflows'),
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
        'question': 'Does the raised rim protect the camera?',
        'example_label': 'One rim, two shadows',
        'context_html': 'Studio turns poems into artwork for screens and printed cases. A clock and a camera can hide different parts of the same painting. I worked on the 3D lighting, shadows and raised camera rim.',
        'example_lead': (
            'Turn the light. The bright spot moves around the camera opening while the rim stays the same height.'
        ),
        'idea_lead_html': (
            'Moving the light changes the shadow. To judge clearance, I compare the height of the rim with the lens. Here is how I '
            + _wiki_note('06-evaluation-labels-before-scores.html#camera-rim', 'check what the picture can tell you')
            + '.'
        ),
        'tradeoff': (
            'A screenshot changes when the light moves.',
            'Measure the gap between the rim and the lens in the model.',
            'A molded sample is still needed to check fit.',
        ),
        'fig2_caption': 'The model sets the height of the rim. The lighting changes how high it looks.',
        'compare_lead': 'Follow a winter landscape from the gallery to a phone.',
        'verified_lead': 'Studio is a public product with a private repository. In the team’s Art-to-Product collection, Dream Among Lotuses and Solitude in Snow connect a poem to 4K art. BiRefNet separates the foreground so part of the picture can sit in front of the clock. The same artwork can appear on a 3D case or lead into the museum. Shared links support EN/ES/ZH.',
        'notes': (
            ('06-evaluation-labels-before-scores.html#camera-rim', 'Can a shadow tell you how high the rim is?', 6),
        ),
        'connections': (
            ('artisk-agent-product', 'React & TypeScript UI craft'),
            ('weflow-harness', 'Self-hosted team workflows'),
            ('wku-overseas-lead-qualification', 'Commerce & storefront workflows'),
        ),
        'sandbox': {
            'title': 'Studio V28 · 3D, print and playback',
            'kind': 'case3d',
            'modes': (
                {
                    'label': 'PBR & Camera Rim',
                    'mode_id': 'pbr',
                    'yaw': -22,
                    'pitch': 8,
                    'badges': (
                        ('Commits in PR #99', 'Three.js PBR + contact shadow', 'pass'),
                        ('V28 Studio', '21 models · 210+ 4K originals', 'idle'),
                    ),
                    'strong': 'Turn the case. The highlight moves.',
                    'text': 'The rim stays the same height. Switch to the shadow view to move just the light.',
                },
                {
                    'label': 'Split view & print',
                    'mode_id': 'split',
                    'split': 16,
                    'badges': (
                        ('Recorded example', '1440 × 3120 px · matte impact case', 'idle'),
                    ),
                    'strong': 'Avoid Camera Cutout moves the same artwork by different amounts.',
                    'text': 'These two recorded examples start at 100% zoom. Another V28 preview showed 469 DPI on an 81.6 × 167.0 mm canvas with 3 mm wrap. Print density changes with the crop. Check physical fit on a sample.',
                },
                {
                    'label': 'Camera Rim vs Shadow',
                    'mode_id': 'rim_shadow',
                    'light': 20,
                    'badges': (
                        ('Viewer check', 'Shadow moves with light (1.1–3.6 mm)', 'pass'),
                        ('Mold check', 'Mesh Z-height locked at 1.40 mm', 'pass'),
                    ),
                    'strong': 'Moving the key light stretches the cast shadow without changing the 1.40 mm camera-rim mesh.',
                    'text': 'Coupled screenshot diffs flag intentional lighting updates as mold bugs, so the checks contributed in PR #99 keep viewer lighting assertions separate from camera-opening geometry checks.',
                },
                {
                    'label': 'Playback proposal',
                    'mode_id': 'cinema',
                    'badges': (
                        ('open PR #170 (not yet merged)', 'Playback proposal', 'idle'),
                        ('Merged PRs #109–#110', '2-shard serial Playwright CI', 'idle'),
                    ),
                    'strong': 'Switch episodes while the first video loads.',
                    'text': 'I proposed checking which playback attempt a reply belongs to. If you choose B while A loads, B keeps its poster until B starts.',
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
            'A specialist opening a new tab needed the case history from the last conversation. During my Artisk internship, I built four React and TypeScript views sharing one intake history.'
        ),
        'example_lead': '“I already sent the documents.” Can the next specialist see when they arrived?',
        'idea_lead': (
            'I passed the same case data between four React views and checked each draft for a citation ID.'
        ),
        'tradeoff': (
            'When each tab owns a separate form, a handoff can lose the last upload.',
            'All four views read the same case history. A draft needs a citation ID before it can appear.',
            'A missing citation holds the draft back. Someone still has to check that the source supports it.',
        ),
        'fig2_caption': 'The four views share one case history. The graph connects 180 nodes through 571 links.',
        'compare_lead': 'Change what the second specialist can see. Then remove a citation.',
        'verified_lead': 'My teammates and I wrote 41 checks for the four views and their citation rules.',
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
            'An analyst wants to check a percentage in an annual report. I built a Python search API and a browser lab. In the lab, follow a figure to its '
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
            'The old screen listed two divisions. Compute looked like 83.69% of their combined sales. The notebook counted three and reported 75.84%.'
        ),
        'idea_lead': (
            'Each indexed passage keeps its PDF page and UTF-16 character offsets so clicking a hit highlights the exact row and column header.'
        ),
        'tradeoff': (
            'Two figures sit a few characters apart. Their column headings put them a year apart.',
            'I keep the year and the metric with the value, then look up the total for that same period.',
            'The index needs the table structure as well as the text. Without the total, the share stays blank.',
        ),
        'fig2_caption': 'Search ranks passages by words and meaning. The viewer uses the saved positions to highlight the match.',
        'compare_lead': 'What share of sales came from Compute? Swap two amounts and watch the total and the percentage.',
        'verified_lead': 'In the browser sample, reversing the three rows preserves 75.84%. Removing Cloud from the input stops the calculation. The sample has a known list of divisions. A new filing needs its own check.',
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
                    'strong': 'This is a subtotal.',
                    'text': 'Add Cloud’s $1,390 million back to get the company total.',
                },
                {
                    'label': 'Swap two amounts',
                    'col': 0,
                    'dropped': False,
                    'swapped': True,
                    'share_pct': '14.78%',
                    'share_w': '14.78%',
                    'other_w': '75.84%',
                    'eq': '$2,190 ÷ $14,820',
                    'vals': ('$2,190M', '$11,240M', '$1,390M'),
                    'strong': 'Same total, wrong division.',
                    'text': 'The copy gives Compute the $2,190 million that belongs to Networking. Page 2 lists $11,240 million for Compute. Its share is 75.84%.',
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
            'A reply from the last search can arrive after the next one, even on the same PDF.',
            'I match the worker, the open document and the current question before painting a highlight.',
            'A late result costs computation. I discard it so it cannot move the reader to an old answer.',
        ),
        'fig2_caption': 'The file can change while the search runs. The search can also change while the file stays open.',
        'compare_lead': 'Compare what happens when the viewer checks the IDs and when it skips the check.',
        'verified_lead': 'Eight regression tests check which replies can update the viewer, including replies that arrive after a worker restart.',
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
            'Two overlapping clips can split the vote for one plan.',
            'I combine votes only when the clips support the same plan in the same video.',
            'I rescored three runs on the same 333 NIV cases. Pooling gained 2.40 points on the 16-bin grid and lost 3.10 with unrounded boundaries.',
        ),
        'fig2_caption': 'Each compatible window in the same video contributes its probability for this plan, even if it ranks a different plan first.',
        'compare_lead': 'See how two clips can beat one. Then keep the predictions and change how the reference interval is scored.',
        'verified_lead': 'Across four development sets, pooling improved joint success by 2.40 to 6.79 percentage points at temporal IoU 0.5 with 16 time bins.',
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
                    'text': 'I kept every prediction and changed how the scorer marked the start and end of each action.',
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
            'Two questions about frame 104 can land in separate sets. Watch where the second question goes when you group by image.'
        ),
        'idea_lead': (
            'The example groups questions by image ID. The audit counts matching IDs in the original split.'
        ),
        'tradeoff': (
            'Two different questions can show the model the same image.',
            'I checked the image ID attached to each validation question against the training IDs.',
            'An ID match is easy to count. It misses copies stored under new IDs.',
        ),
        'fig2_caption': 'One image ID appears in both source lists. It accounts for 16 of 322 validation rows. The example below shows how grouping by ID would change a split.',
        'compare_lead': 'Follow two sample frames, 104 and 209, as the split changes.',
        'verified_lead': '16 of 322 validation rows shared an image ID with training. This counts rows, so several hits can refer to one image.',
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
            'A developer wanted to read text from a label. The scanner could already take a photo. With our Northwestern Forge team, I audited '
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
            'A scanner may take a photo yet lack the text recognition setting in the guide.',
            'I check the installed DataWedge build against the release notes before recommending a setting.',
            'It can take another message to get the build number. Until then I leave the setting open.',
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
        'verified_lead': 'Our team collected 54 forum cases and separately verified nine findings in the manuals. They came from different reviews.',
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
            'A support ticket names the device. The proposed fix needs Android 13 or later. Which fact is missing?'
        ),
        'idea_lead': (
            'The rule checks the ticket before the model sees it. The saved record tells the next technician why a draft was held back.'
        ),
        'tradeoff': (
            'A TC52 model number alone leaves the installed Android version unknown.',
            'I ask for missing facts, stop on a mismatch and prepare a cited answer only when the requirements hold.',
            'One extra question delays the reply. The technician gets a chance to rule out an incompatible fix.',
        ),
        'fig2_caption': 'The prototype saves its decision in a local JSON file, including whether it called the model.',
        'compare_lead': 'Leave the version blank, then try Android 11 and Android 13.',
        'verified_lead': 'The local example records which fact led to ASK, STOP or CITE. The Android version changes that decision before a model is called.',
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
            'In the Spartina-Technology GitHub organization infrastructure project, our 125B model was too large for a 24 GiB graphics card. I helped plan how to '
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
            'The 163.3 GB checkpoint takes 152.08 GiB. With 128 GiB of RAM and a 24 GiB GPU, I get 136 GiB for weights if I reserve 16 GiB for the OS, runtime and cache.'
        ),
        'idea_lead': (
            'A mixture-of-experts model needs only some of its weights for each token. Keeping the busiest ones on the card saves transfers, but it leaves less room for the conversation.'
        ),
        'tradeoff': (
            'The checkpoint alone takes more memory than the graphics card has.',
            'I budget for the operating system and the active context before deciding which weights can stay on the GPU.',
            'Keeping less active weights in system memory frees up the GPU. Moving them back across the bus takes time.',
        ),
        'fig2_caption': 'One endpoint routes requests across three tiers. The standby machine has 250 GiB of system memory alongside the 24 GiB graphics card.',
        'compare_lead': 'Compare two standby memory budgets, follow the fallback route or inspect the 8-GPU batch mode switch.',
        'verified_lead': 'The standby example compares a 152.08 GiB checkpoint against a 136 GiB budget (16.08 GiB short). On our team’s 208 GB Multi-GPU Batch Host, toggling duo_interactive to cinema_batch_8gpu frees 82 GiB in 8.5–17.2 s and pipelines 12-shot 64 s 48 fps films from ~105 min to ~13.2 min (~8×), while isolated GPU leases peak at 1,054.5 MiB and leave protected GPUs at 15 MiB / 0 PID.',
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
                    'text': 'That leaves 105.92 GiB to spare. A long chat changes the estimate. At 262K tokens with INT8, the lab puts 16.62 GiB of cache in system memory alone.',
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
                {
                    'label': '8-GPU switch',
                    'steps': (
                        ('Control-Plane Host', 'duo_interactive ↔ cinema_batch_8gpu', 'pass'),
                        ('Batch Host (208 GB)', 'Frees 82 GiB in 8.5–17.2 s', 'pass'),
                        ('64 s 12-shot 48 fps', '~105 min → ~13.2 min (~8×)', 'pass'),
                        ('Isolated GPU lease', '1,054.5 MiB · protected 15 MiB / 0 PID', 'pass'),
                    ),
                    'strong': 'Reversible 8-GPU switching speeds 48 fps mastering ~8× without disturbing protected GPUs.',
                    'text': 'With Yingda Yu and the Spartina team, reclaiming 82 GiB pipelines 12 shots across 6× RTX 3090 + 2× Tesla V100S while lease locks hold protected GPUs at 15 MiB / 0 PID.',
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
        'example_label': 'Illustration · printing a book',
        'context_html': (
            'For CS 461, I kept Qwen2.5-3B fixed and built a Python controller that '
            + _wiki_note('qwen-serving-cutover.html#worked-trace-frozen-qwen25-3b-0-7-7-7', 'passes columns by handle')
            + '.'
        ),
        'further_reading': (
            'See '
            + _wiki_planet('heterogeneous-systems', 'Heterogeneous Systems')
            + ' for local serving limits.'
        ),
        'example_lead': (
            'In this example a book sells for $12 and costs $5 to print. Change the order size to see when the two calculations part ways.'
        ),
        'idea_lead': (
            'Qwen names a column and chooses a calculation. My controller checks the arguments and asks Python to run it.'
        ),
        'tradeoff': (
            'One book gives the right profit either way. The mistake appears when a customer buys more.',
            'I check the units. Each copy carries its own printing cost.',
            'Python catches bad arguments. I still need a second quantity to test the formula.',
        ),
        'fig2_caption': 'The controller checks the format and available tools. The task itself tells us whether the choice made sense.',
        'compare_lead': 'The direct prompt scored 0/7. Adding the controller and Python tools gave 7/7 on those tasks and 7/10 on new ones.',
        'verified_lead': 'The original tasks included one required refusal. The three misses involved a cost per item, the values used for a standard deviation and a discount formula. Each tool finished normally.',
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
                    'text': 'Python stored the intermediate results and did the arithmetic. One task called for a refusal.',
                },
                {
                    'label': 'New tasks',
                    'passed': 7,
                    'total': 10,
                    'tag': 'Ten additional tasks',
                    'run': QWEN_RUNS[2],
                    'strong': 'Three answers were wrong. Every tool ran.',
                    'text': 'On task 4, the agent charged a cost once per row even when the row covered several items. Try the book example below.',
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
            'ReviewReceipt tracks which draft each reviewer saw on the left. In DebateEngine I also wanted to know which objections made it to the judge.'
        ),
        'tradeoff': (
            'Two reviewers can both reply and leave the judge with nothing it can read.',
            'I count replies and readable proposals separately. Without a readable proposal, the judge stops.',
            'A review can stop after both replies arrive. The record keeps the parse failures for the next attempt.',
        ),
        'fig2_caption': 'The two tools preserve different details. One keeps minority objections. The other records what each reviewer actually saw.',
        'compare_lead': 'Switch to the two reviewers and follow answer X through both ballots.',
        'verified_lead': 'In the replay, the judge stops when both proposals fail to parse. ReviewReceipt shows how two reviewers can pick the same draft in opposite columns.',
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
            'A weekly average can give Monday’s forecast a glimpse of Friday.',
            'I fit each window using only dates before the forecast day.',
            'The first windows have less history. Checking a market close also requires the time of day.',
        ),
        'fig2_caption': 'Each stage checks its input before passing the result along. The training cutoff moves with the forecast date.',
        'compare_lead': 'Move the cutoff and watch which dates enter training.',
        'verified_lead': 'The browser replays a saved example. In the command-line pipeline, each step checks the previous file before reading it.',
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
            'Ten stale addresses can push a weak lead ahead of a better match.',
            'I score the product fit, buyer identity and contact freshness separately.',
            'A promising buyer with an old address stays on the list. A person still needs to check the contact.',
        ),
        'fig2_caption': 'Records from five providers feed a shortlist. A source link lets reviewers check a contact before approving a draft.',
        'compare_lead': 'Compare a ranking based on counts with a review of each contact.',
        'verified_lead': 'I used sample records to test the scorecard, review screen and CRM field mapping. The demo ends at human review.',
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
        lookup = 'No share · missing Cloud' if mode['dropped'] else mode['share_pct']
        basis = 'Two divisions' if mode['dropped'] else 'Three divisions'
        swapped = mode.get('swapped', False)
        caption = 'Horizon Photonics · altered FY2025 sample' if swapped else 'Horizon Photonics · sample figures'
        def amount(original, current):
            if not swapped:
                return original
            return f'<del>{original}</del> <ins>{escape(current.removesuffix("M"))}</ins>'
        trace = (
            '<a href="https://1235357.github.io/agent-delivery-handbook/notes/09-structured-data-rag.html#cell-trace">'
            'Why did the check pass? Follow both amounts →</a>' if swapped else ''
        )
        return (
            '<div class="sb-table-wrap">'
            f'<table class="sb-table"><caption>{caption} in $ millions</caption>'
            f'<thead><tr><th scope="col">Division</th><th scope="col"{c0}>FY2025</th><th scope="col"{c1}>FY2024</th></tr></thead>'
            '<tbody>'
            f'<tr><th scope="row">Data Center Compute</th><td{c0}>{amount("$11,240", v0)}</td><td{c1}>$6,530</td></tr>'
            f'<tr><th scope="row">Networking</th><td{c0}>{amount("$2,190", v1)}</td><td{c1}>$1,810</td></tr>'
            f'<tr{row3_cls}><th scope="row">Sovereign Cloud</th><td{c0}>$1,390</td><td{c1}>$1,070</td></tr>'
            '</tbody></table>'
            '<div class="sb-share-block">'
            f'<div class="sb-share-head"><span>{basis} · {escape(mode["eq"])}</span><strong>≈ {escape(mode["share_pct"])}</strong></div>'
            '<div class="sb-share-bar" aria-hidden="true">'
            f'<span class="sb-seg-a" style="width:{mode["share_w"]}"></span>'
            f'<span class="sb-seg-b" style="width:{mode["other_w"]}"></span>'
            '</div>'
            '<div class="sb-share-legend">'
            f'<span>Data Center Compute ({escape(v0)})</span>'
            f'<span>Networking ({escape(v1)})</span>'
            f'<span{row3_cls}>Sovereign Cloud ({escape(v2)})</span>'
            '</div></div>'
            f'<div class="sb-lookup"><span>Browser lookup · replay</span><strong>{lookup}</strong></div></div>'
            f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])} {trace}</p>'
        )

    if kind == 'case3d':
        badges = ''.join(
            f'<span class="sb-badge is-{st}"><em>{escape(k)}</em> {escape(v)}</span>'
            for k, v, st in mode['badges']
        )
        mid = mode['mode_id']
        if mid == 'pbr':
            yaw = mode['yaw']
            pitch = mode['pitch']
            glint = 50 - yaw
            shadow_dx = round(-yaw * 0.45)
            coastal_svg = (
                '<svg class="sb-case-artwork" viewBox="0 0 140 220" aria-hidden="true">'
                '<defs>'
                '<linearGradient id="st-sky" x1="0" y1="0" x2="1" y2="1">'
                '<stop offset="0%" stop-color="#193b47"/>'
                '<stop offset="52%" stop-color="#1d5451"/>'
                '<stop offset="100%" stop-color="#112832"/>'
                '</linearGradient>'
                '<linearGradient id="st-gold" x1="0" y1="0" x2="1" y2="1">'
                '<stop offset="0%" stop-color="#e3c47b"/>'
                '<stop offset="100%" stop-color="#b6893a"/>'
                '</linearGradient>'
                '</defs>'
                '<rect width="140" height="220" fill="url(#st-sky)"/>'
                '<circle cx="102" cy="54" r="17" fill="#f3e6c8" fill-opacity=".86"/>'
                '<path d="M0 118Q34 94 74 114T140 104V220H0Z" fill="#13333d" fill-opacity=".82"/>'
                '<path d="M0 144Q42 124 84 146T140 136V220H0Z" fill="#0d252e"/>'
                '<path d="M10 156Q48 136 86 154T134 144" fill="none" stroke="#84bfa9" stroke-opacity=".58" stroke-width="1.4"/>'
                '<path d="M14 96L48 124L72 114L108 148L130 136" fill="none" stroke="url(#st-gold)" stroke-width="1.6" stroke-linecap="round"/>'
                '<path d="M48 124L36 168L68 184" fill="none" stroke="url(#st-gold)" stroke-opacity=".82" stroke-width="1.15" stroke-linecap="round"/>'
                '<circle cx="70" cy="118" r="24" fill="none" stroke="#fdfdfb" stroke-opacity=".26" stroke-width="2.6"/>'
                '<line x1="70" y1="147" x2="70" y2="157" stroke="#fdfdfb" stroke-opacity=".26" stroke-width="2.6" stroke-linecap="round"/>'
                '</svg>'
            )
            return (
                f'<div class="sb-case3d is-pbr" style="--yaw:{yaw}deg;--pitch:{pitch}deg;--glint:{glint}%;--shadow-dx:{shadow_dx}px">'
                '<div class="sb-stage3d">'
                '<div class="sb-phone-card">'
                f'{coastal_svg}'
                '<div class="sb-camera-island" aria-hidden="true">'
                '<span class="sb-lens"></span><span class="sb-lens"></span><span class="sb-lens"></span>'
                '<span class="sb-sensor-stack"><i class="sb-flash"></i><i class="sb-lidar"></i></span>'
                '</div>'
                '<div class="sb-glare" aria-hidden="true"></div>'
                '<div class="sb-monogram"><span>SPARTINA · V28</span><small>BRASS MONOGRAM</small></div>'
                '</div>'
                '<div class="sb-contact-shadow" aria-hidden="true"></div>'
                '</div>'
                '<div class="sb-case3d-meta">'
                f'<div class="sb-badges">{badges}</div>'
                f'<label class="sb-angle-control"><span>Viewing tilt <output data-angle-out>{yaw}°</output></span>'
                f'<input type="range" min="-32" max="32" value="{yaw}" data-angle-slider aria-label="Rotate 3D phone case preview"></label>'
                '<dl class="sb-readout-grid">'
                f'<div><dt>Specular glare</dt><dd data-glare-out>{glint}% across back</dd></div>'
                f'<div><dt>Shadow shift</dt><dd data-shadow-out>{shadow_dx:+d} px</dd></div>'
                '<div class="is-locked"><dt>Camera rim Z</dt><dd>1.40 mm (fixed)</dd></div>'
                '</dl>'
                '</div></div>'
                f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
            )

        if mid == 'split':
            split_mm = mode['split']
            split_px = round(split_mm * 1.15, 1)
            return (
                f'<div class="sb-case3d is-split" style="--split:{split_px}px">'
                '<div class="sb-split-stage">'
                '<div class="sb-split-stack" aria-hidden="true">'
                '<div class="sb-bare-phone">'
                '<span class="sb-layer-tag">Bare phone</span>'
                '<div class="sb-bare-bump"><i></i><i></i><i></i></div>'
                '<div class="sb-oled-badge">Screen</div>'
                '</div>'
                '<div class="sb-case-shell">'
                '<span class="sb-layer-tag">Case</span>'
                '<div class="sb-shell-cutout"></div>'
                '<div class="sb-shell-ring"></div>'
                '<div class="sb-shell-foot">Artwork</div>'
                '</div>'
                '</div>'
                '<div class="sb-preflight-bar" role="status" aria-atomic="true">'
                '<span><small>Zoom</small><b data-fit-zoom>100%</b></span>'
                '<span><small>Down</small><b data-fit-y>0%</b></span>'
                '<span><small>Print DPI</small><b data-fit-dpi>519</b></span>'
                '</div></div>'
                '<div class="sb-case3d-meta">'
                f'<div class="sb-badges">{badges}</div>'
                '<label class="sb-fit">Phone model<select data-fit-model>'
                '<option data-start="519" data-end="451" data-down="19">Galaxy S25</option>'
                '<option data-start="512" data-end="445" data-down="16">iPhone 16 Pro</option>'
                '</select></label>'
                '<label class="sb-fit-toggle"><input type="checkbox" data-fit-enabled> Avoid Camera Cutout</label>'
                f'<label class="sb-angle-control"><span>Exploded separation <output data-split-out>{split_mm} mm</output></span>'
                f'<input type="range" min="0" max="24" value="{split_mm}" data-split-slider aria-label="Adjust phone and case separation"></label>'
                '</div></div>'
                f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
            )

        if mid == 'rim_shadow':
            light_deg = mode['light']
            shadow_mm = round(1.40 * (1.1 + abs(light_deg) * 0.05), 2)
            sun_x = round(160 + light_deg * 3.0, 1)
            sh_end = round(166 + (26 + abs(light_deg) * 1.65) * (-1 if light_deg > 0 else 1), 1)
            sh_left = min(132.0, sh_end) if light_deg > 0 else 166.0
            sh_right = 132.0 if light_deg > 0 else max(166.0, sh_end)
            return (
                '<div class="sb-case3d is-rim-shadow">'
                '<div class="sb-rim-stage">'
                '<svg class="sb-rim-svg" viewBox="0 0 320 132" role="img" aria-label="Side cross-section showing light angle moving the shadow while the 1.40 mm camera rim stays fixed">'
                '<rect x="0" y="0" width="320" height="132" rx="6" fill="var(--elevated)"/>'
                f'<line data-rim-ray x1="{sun_x}" y1="22" x2="149" y2="62" stroke="#7d5612" stroke-width="1.6" stroke-dasharray="4 3"/>'
                f'<circle data-rim-sun cx="{sun_x}" cy="20" r="8" fill="#f5e7c6" stroke="#7d5612" stroke-width="1.7"/>'
                f'<rect data-rim-shadow-rect x="{sh_left}" y="86" width="{abs(sh_right - sh_left):.1f}" height="8" rx="2" fill="#9e3b28" fill-opacity=".35"/>'
                '<rect x="28" y="92" width="264" height="18" rx="4" fill="#d7ebe4" stroke="#155e4a" stroke-width="1.6"/>'
                '<rect x="132" y="64" width="34" height="28" rx="3" fill="#002fa7" fill-opacity=".14" stroke="#002fa7" stroke-width="2"/>'
                '<line x1="176" y1="64" x2="176" y2="92" stroke="#155e4a" stroke-width="1.4"/>'
                '<line x1="172" y1="64" x2="180" y2="64" stroke="#155e4a" stroke-width="1.4"/>'
                '<line x1="172" y1="92" x2="180" y2="92" stroke="#155e4a" stroke-width="1.4"/>'
                '<text x="184" y="77" font-size="11" font-weight="650" fill="#155e4a" paint-order="stroke" stroke="var(--elevated)" stroke-width="3">Z = 1.40 mm</text>'
                '<text x="36" y="105" font-size="10.5" fill="#155e4a">Case backplane</text>'
                '<text x="136" y="57" font-size="10.5" font-weight="650" fill="#002fa7">Rim</text>'
                '</svg>'
                '</div>'
                '<div class="sb-case3d-meta">'
                f'<div class="sb-badges">{badges}</div>'
                f'<label class="sb-angle-control"><span>Key light angle <output data-light-out>{light_deg:+d}°</output></span>'
                f'<input type="range" min="-30" max="30" value="{light_deg}" data-light-slider aria-label="Move directional light angle across the camera rim"></label>'
                '<dl class="sb-readout-grid">'
                f'<div><dt>Cast shadow</dt><dd data-shadow-len-out>{shadow_mm:.2f} mm (varies)</dd></div>'
                '<div class="is-locked"><dt>Mesh Z-height</dt><dd data-rim-z-out>1.40 mm (fixed)</dd></div>'
                '</dl>'
                '</div></div>'
                f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
            )

        if mid == 'cinema':
            return (
                '<div class="sb-cinema-panel">'
                f'<div class="sb-badges">{badges}</div>'
                '<div class="sb-cinema-default" data-cinema-default>'
                '<ol class="sb-route sb-cinema-route">'
                '<li class="sb-node is-pass"><small>1 · Press play</small><b>Keep the poster</b></li>'
                '<li class="sb-node is-warn"><small>2 · Browser</small><b>Sound blocked</b></li>'
                '<li class="sb-node is-pass"><small>3 · Try once</small><b>Play muted</b></li>'
                '<li class="sb-node is-idle"><small>4 · If that fails</small><b>Offer retry</b></li>'
                '</ol>'
                '</div>'
                '<div class="sb-cinema-race" data-cinema-race hidden>'
                '<ol class="sb-route sb-cinema-route">'
                '<li class="sb-node is-pass"><small>Start A</small><b>Waiting for A</b></li>'
                '<li class="sb-node is-warn"><small>Choose B</small><b>Show B’s poster</b></li>'
                '<li class="sb-node is-stop"><small>A starts late</small><b>Ignore A’s reply</b></li>'
                '<li class="sb-node is-idle"><small>Still waiting</small><b>B needs its own reply</b></li>'
                '</ol>'
                '</div>'
                '<button type="button" class="sb-replay-btn" data-cinema-switch aria-pressed="false" '
                'data-default-label="Simulate episode switch (A → B) →" '
                'data-active-label="↺ Show the sound check">'
                'Simulate episode switch (A → B) →</button>'
                '<p><a href="https://1235357.github.io/agent-delivery-handbook/notes/06-evaluation-labels-before-scores.html#episode-switch">Follow the browser’s reply in Engineering Notes ↗</a></p>'
                '</div>'
                f'<p class="sb-explain"><strong>{escape(mode["strong"])}</strong> {escape(mode["text"])}</p>'
            )

        raise ValueError('Unknown case3d mode_id: ' + mid)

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


# A left-to-right component map. The last two nodes share the same upstream state.
# Each node has an icon, a component, its output and the inspection question.
SYSTEM_MAPS = {
    'financial-rag': (
        'Which rows count toward company sales?', '09-structured-data-rag.html#system-design',
        ('chat', 'Analyst', 'FY2025 share', 'The analyst wants to know how much of each sales dollar came from Compute. The browser notebook uses a fictional company with three divisions.'),
        ('file', 'Table check', 'Division names', 'The notebook knows which divisions belong in this sample. It checks their names before selecting the requested year. Try removing Cloud or reversing the rows in the note.'),
        ('pulse', 'Calculate', 'All three rows', 'Compute brought in $11,240 million. Divide by $14,820 million across the three divisions. That gives 75.84%, even if the rows come in reverse order.'),
        ('search', 'Stop', 'Cloud missing', 'With only two divisions in the input, the lookup returns no share. Open page 2 and check the missing row before reporting a percentage.')),
    'agent-continue': (
        'Which check can actually open a file?', 'agent-continue-blog.html#system-design',
        ('browser', 'Browser', 'Profile key', 'Each browser profile keeps its own pairing key. A restart can leave this profile with an old key.'),
        ('server', 'Windows bridge', 'Two checks', 'The bridge answers a health check without a key. Before running a file tool, it checks the browser key and whether someone paused the tools.'),
        ('pulse', 'Health check', '200 · online', 'A green badge means that a process answered on this computer. It can stay green while the bridge refuses the file request.'),
        ('file', 'File tool', 'Allowed reads', 'A refused request stops at the bridge. A successful read must return the expected text to the calling browser.')),
    'weflow-harness': (
        'Which messages can the bot use?', 'blog-weflow-02-rbac-ledger.html#system-design',
        ('chat', 'Question', 'Reader + text', 'A customer asks for a shipping date. Keep the words fixed and try the same search as a sales rep.'),
        ('lock', 'Room policy', 'Allowed rooms', 'The keyword search checks room access before ranking. Otherwise a private message can use up a result slot even if the bot hides it later.'),
        ('search', 'Rank matches', 'Visible rooms', 'A customer can find the public delivery guide. A rep with access to the packaging chat can also see the proposed date.'),
        ('lock', 'Exclude', 'Private rooms', 'The revised query keeps private memos out of the customer’s 40 keyword slots. Follow one public notice through the old and revised searches.')),
    'spartina-studio': (
        'What changes when the same painting goes to print?', '06-evaluation-labels-before-scores.html#camera-rim',
        ('art', 'Gallery', 'Poem + art', 'A visitor picks a painting inspired by a poem. On a lock screen, a cutout of the foreground can sit in front of the clock.'),
        ('phone', 'Customizer', 'Phone + crop', 'The chosen phone sets the camera opening. Moving the picture changes what fits. Zooming in leaves fewer source pixels per inch of print.'),
        ('cube', '3D preview', 'Shape + light', 'I worked on the camera rim and contact shadows. Change the light to see the shadow move. Check the mesh to see whether the rim moved.'),
        ('file', 'Print guide', 'Edges + density', 'The flat guide lets a designer inspect the camera opening and print density. A physical sample still needs a fit check.')),
    'heterogeneous-systems': (
        'Which part of a reply was slow?', 'qwen-serving-cutover.html#system-design',
        ('chat', 'Client', 'Model alias', 'Two machines can answer to the same model name. Keep the request ID to find the worker that actually answered.'),
        ('server', 'Serving path', 'Request ID', 'Follow the same request through routing and the worker queue. Match the worker and model build before comparing speed.'),
        ('time', 'Queue time', 'Arrival to start', 'A single busy slot keeps the next question waiting. Subtract the arrival time from the worker start time.'),
        ('pulse', 'Generation', 'Tokens per second', 'Count generated tokens over the time spent generating them. This rate leaves out the queue and the time spent reading the prompt.')),
    'browser-rag-evidence-inspector': (
        'Can a correct citation still leave a question unanswered?', '06-evaluation-labels-before-scores.html#system-design',
        ('file', 'Policy files', 'Three facts', 'In the notebook benchmark, one question asks for two numbers and a rule about using figures from a different year.'),
        ('search', 'Retrieval', 'Pages 4 and 2', 'The search finds the two files. The draft receives only selected pages. Page 1 contains the missing rule.'),
        ('pulse', 'Benchmark', 'Two values found', 'The evidence check sees the expected files and both numbers. It can pass without checking every part of the reply.'),
        ('chat', 'Draft review', 'One rule missing', 'Read the draft against each part of the question. The two numbers alone cannot settle whether last year’s answer is safe to reuse.')),
    'qwen-tool-call-controller': (
        'Who checks the arithmetic?', 'qwen-serving-cutover.html#cost-breakdown',
        ('chat', 'Book order', '3 copies', 'Each book sells for $12 and costs $5 to print. Three copies make $36 in sales.'),
        ('server', 'Controller', 'Python call', 'The model writes a calculation. The controller runs it with Python. Valid code can still charge for printing only one book.'),
        ('pulse', 'Run result', '$31 · one fee', 'Subtracting $5 once from $36 returns $31. Python has no way to tell that the fee applies to each copy.'),
        ('file', 'Order check', '$21 · three fees', 'Check the unit against the order. Three fees cost $15. A one-book test would let the wrong formula pass.')),
}

_MAP_PATHS = {
    'browser': 'M3 5h26v22H3zM3 11h26M7 8h1m3 0h1M9 17l4 3-4 3m8 0h5',
    'server': 'M4 4h24v10H4zM4 18h24v10H4zM8 9h1m4 0h1m-6 14h1m4 0h1',
    'file': 'M7 3h12l6 6v20H7zM19 3v7h6M11 16h10m-10 5h7',
    'time': 'M29 16a13 13 0 1 1-26 0 13 13 0 1 1 26 0M16 8v8l6 4',
    'pulse': 'M2 16h7l4-10 6 20 4-10h7',
    'lock': 'M6 14h20v15H6zM10 14V9a6 6 0 1 1 12 0v5M16 20v4',
    'search': 'M22 13a9 9 0 1 1-18 0 9 9 0 1 1 18 0M20 20l9 9',
    'chat': 'M4 5h24v17H14l-7 6v-6H4zM9 11h14m-14 5h9',
    'phone': 'M8 2h16v28H8zM13 5h6m-6 21h6M11 9h4v4h-4z',
    'cube': 'M16 2l13 7v14l-13 7-13-7V9zM3 9l13 7 13-7M16 16v14M10 6l12 7',
    'art': 'M3 5h26v22H3zM4 24l9-10 6 7 4-4 6 7M24 11a2 2 0 1 1-4 0 2 2 0 0 1 4 0',
}


def _read_receipt():
    return f"""<fieldset class="receipt-demo" id="read-receipt">
<legend>Did the chat read my file?</legend>
<p>Imagine asking a chat to open a test file before you share a report. The chat gives the right answer both times.</p>
<input type="radio" name="read-log" id="single-read" checked><label for="single-read">One log entry</label>
<input type="radio" name="read-log" id="double-read"><label for="double-read">Repeat the entry</label>
<div class="receipt-result" aria-live="polite">
<div class="receipt-route">
<div><svg viewBox="0 0 32 32" aria-hidden="true"><path d="{_MAP_PATHS['file']}"/></svg>Test file<b>K7</b></div>
<div><svg viewBox="0 0 32 32" aria-hidden="true"><path d="{_MAP_PATHS['chat']}"/></svg>Chat reply<b>K7</b></div>
<div><svg viewBox="0 0 32 32" aria-hidden="true"><path d="{_MAP_PATHS['server']}"/></svg>Windows log<b>Read 1</b><b class="extra">Read 1</b></div>
</div>
<p class="single"><strong>One matching read.</strong> The bridge can link this reply to one file read.</p>
<p class="extra"><strong>Which read?</strong> The bridge leaves the result unconfirmed. Both entries match.</p>
</div>
<small>Illustration with a shortened test code. Neither result identifies the chat.</small>
<a href="{BOOK}agent-continue-blog.html#read-receipt">See where Windows stops the check ↗</a>
</fieldset>"""


def _component_map(slug):
    if slug not in SYSTEM_MAPS:
        return ''
    question, target, *nodes = SYSTEM_MAPS[slug]
    proof = _read_receipt() if slug == 'agent-continue' else ''
    cards = []
    for i, (icon, title, output, detail) in enumerate(nodes):
        cards.append(
            f'<button type="button" class="part-{i}" data-component="{escape(detail)}" '
            f'aria-pressed="{str(i == 1).lower()}" aria-controls="component-detail">'
            f'<svg viewBox="0 0 32 32" aria-hidden="true"><path d="{_MAP_PATHS[icon]}"/></svg>'
            f'<b>{escape(title)}</b><span>{escape(output)}</span></button>'
        )
    return (
        '<section class="component-map" id="system-design" aria-label="System design">'
        '<small>System design · Select a component</small>'
        f'<h3>{escape(question)}</h3><div class="parts">'
        + ''.join(cards) +
        '<svg class="branches" viewBox="0 0 32 200" preserveAspectRatio="none" aria-hidden="true">'
        '<path d="M0 100H15V50H31M15 100V150H31M24 44l7 6-7 6M24 144l7 6-7 6"/></svg></div>'
        f'<p id="component-detail" role="status">{escape(nodes[1][3])}</p>'
        f'{proof}<a href="{BOOK}{target}">Follow this decision in Engineering Notes ↗</a></section>'
    )


def _studio_art_path():
    """An original landscape sketch, separate from the measured print replay."""
    return """
<div class="ink-path" data-ink-path>
  <svg viewBox="0 0 320 206" class="ink-art" role="img" aria-labelledby="ink-art-title ink-art-desc">
    <title id="ink-art-title">Snow on a river, adapted for a phone</title>
    <desc id="ink-art-desc">The source landscape is on the left. On the right the phone adds a clock or a camera opening. Move the sun clear of the opening.</desc>
    <defs>
      <linearGradient id="ink-sky" x2="0" y2="1"><stop stop-color="#dae8e7"/><stop offset=".55" stop-color="#fff9e9"/><stop offset="1" stop-color="#9ec5ca"/></linearGradient>
      <linearGradient id="ink-hill" x2=".2" y2="1"><stop stop-color="#163c53"/><stop offset="1" stop-color="#95b5b9"/></linearGradient>
      <clipPath id="ink-sheet"><rect width="112" height="164" rx="3"/></clipPath>
      <clipPath id="ink-device"><rect width="100" height="179" rx="14"/></clipPath>
      <g id="ink-scene">
        <rect x="-10" y="-50" width="135" height="255" fill="url(#ink-sky)"/>
        <circle cx="23" cy="25" r="11" fill="#d65839"/>
        <path d="M-8 88 16 63 27 70 49 46 58 50 79 20 94 39 120 48V100H-8Z" fill="#aec7c7"/>
        <path d="m46 51 6-9 6 4 20-29 13 13 11 9-21-8-7 10-2-7-12 21Z" fill="#fffef7"/>
        <path d="M-8 100 24 82 33 85 72 49 91 56 121 37V99Q51 87-8 104Z" fill="url(#ink-hill)"/>
        <path d="m42 78 30-30 10 3 23-6-17 6-5 7-11-4-12 8-2 6Z" fill="#fbfcf5"/>
        <path d="M-8 57 22 81 29 93 54 106H-8ZM120 59 92 85 76 94 60 101 120 99Z" fill="#1e4c58"/>
        <path d="M-4 102Q61 114 94 106T124 110M4 114H55M76 117H108M54 134H97M18 141H63M27 150H83M37 170H97" stroke="#fcfcf6" stroke-width="1.4" fill="none"/>
        <path d="M26 124Q45 128 65 123L61 128Q44 132 31 128Z" fill="#1c3940"/>
        <path d="M44 125q0-11 5-9l5 9M41 117l7-5 6 5Z" fill="#263e44"/>
        <path d="m52 120 19 11" stroke="#674938" stroke-width=".9"/>
        <path d="M-7 161 23 157 47 160 64 154 117 158V205H-7Z" fill="#f8faf6"/>
        <path d="M-5 160 23 156 46 159 65 153 113 157" stroke="#b29460" stroke-width=".8" fill="none"/>
        <g fill="#fff"><circle cx="9" cy="38" r="1.3"/><circle cx="44" cy="19" r="1"/><circle cx="31" cy="71" r="1.4"/><circle cx="79" cy="65" r="1.3"/><circle cx="98" cy="36" r="1.2"/><circle cx="87" cy="91" r="1.6"/><circle cx="20" cy="86" r="1"/></g>
      </g>
    </defs>
    <g transform="translate(12 18)" clip-path="url(#ink-sheet)"><use href="#ink-scene"/><rect x="5" y="5" width="102" height="154" fill="none" stroke="#a68754" stroke-width=".6"/></g>
    <path d="M133 102h54m-6-5 6 5-6 5" fill="none" stroke="currentColor" stroke-width="1.3"/>
    <g transform="translate(199 11)">
      <rect x="-3" y="-3" width="106" height="185" rx="17" fill="#1e3440"/>
      <g clip-path="url(#ink-device)">
        <use href="#ink-scene" class="ink-copy"/>
        <g class="ink-time" fill="#163843"><rect x="35" y="4" width="30" height="6" rx="3"/><text x="50" y="43" text-anchor="middle" font-size="22" font-weight="600">9:41</text></g>
        <g class="ink-camera" fill="#132d3b" stroke="#c7b17a"><rect x="5" y="5" width="38" height="36" rx="10"/><circle cx="16" cy="16" r="7"/><circle cx="32" cy="24" r="7"/><circle cx="16" cy="31" r="7"/></g>
      </g>
    </g>
  </svg>
  <div class="ink-copy-panel">
    <strong>One painting, two different crops</strong>
    <div role="group" aria-label="Choose the framing" class="ink-options">
      <button type="button" aria-pressed="true" data-ink="screen">Lock screen</button>
      <button type="button" aria-pressed="false" data-ink="case">Case</button>
      <button type="button" aria-pressed="false" data-ink="shift">Move art down</button>
    </div>
    <p role="status">The sun sits beside the clock. Switch to the case and watch the top left corner.</p>
    <small>Original sketch · illustrative crop</small>
  </div>
</div>"""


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


def _clip_timing_example():
    """Illustrate the three reference intervals from the OSEF note on one scale."""
    start, end = Fraction(9, 2), Fraction(13, 2)
    # A includes the last bin. D uses the end of the smallest covering set.
    rules = (
        ('A', 'Paper grid', floor(15 * start / 16), ceil(15 * end / 16) + 1,
         'The grid rounds the end out to 8 s. The long clip now covers half the reference.'),
        ('B', 'Original times', start, end,
         'The short clip covers half the action. The longer clip shares just half a second with it.'),
        ('D', 'Tight cover', floor(start), ceil(end),
         'Both clips share one second with the reference. Neither covers enough time to pass.'),
    )
    controls, panels = [], []
    def bar(left, right):
        return f'left:{float(left - 4) * 25:g}%;width:{float(right - left) * 25:g}%'
    for key, label, lo, hi, result in rules:
        checked = ' checked' if key == 'A' else ''
        controls.append(
            f'<label><input type="radio" name="boundary" value="{key}"{checked}>{label}</label>'
        )
        rows = [
            f'<div class="clip-label"><strong>Reference</strong><span>{float(lo):g} to {float(hi):g} s</span></div>'
            f'<div class="clip-track" aria-hidden="true"><i style="{bar(lo, hi)}"></i></div>'
        ]
        for name, a, b in (('Short', 5, 6), ('Long', 6, 8)):
            left, right = max(a, lo), min(b, hi)
            overlap = max(0, right - left)
            score = Fraction(overlap, (hi - lo) + (b - a) - overlap)
            verdict = 'Pass' if score >= Fraction(1, 2) else 'Miss'
            rows.append(
                f'<div class="clip-label"><strong>{name}</strong><span>{a} to {b} s</span>'
                f'<span class="clip-score"><b>{score}</b> {verdict}</span></div>'
                f'<div class="clip-track" aria-hidden="true"><i class="clip-union" style="{bar(min(a,lo), max(b,hi))}"></i>'
                f'<i class="clip-cut" style="{bar(a, b)}"></i>'
                f'<i class="clip-common" style="{bar(left, right)}"></i></div>'
            )
        panels.append(
            f'<section data-boundary="{key}" aria-label="{label}">'
            '<div class="clip-ticks" aria-hidden="true"><span>4</span><span>5</span><span>6</span><span>7</span><span>8 s</span></div>'
            f'{"".join(rows)}<p>{result}</p></section>'
        )
    return (
        '<details class="technical-figures clip-timing" id="clip-timing">'
        '<summary>Which clip passes when I move the boundaries?</summary>'
        '<div class="clip-body"><p><strong>Illustration.</strong> The action runs from 4.5 to 6.5 seconds in a 16-second video. '
        'Keep both cuts fixed. Change how the scorer marks the action.</p>'
        '<fieldset class="print-order"><legend>Scoring rule</legend>'
        f'<div class="print-choices">{"".join(controls)}</div>'
        '<p class="clip-key">The outline spans both intervals. Blue marks the overlap. Half or more passes.</p>'
        f'<div aria-live="polite" aria-atomic="true">{"".join(panels)}</div></fieldset>'
        f'<a href="{BOOK}blog-osef-03-reference-sensitivity.html#recompute-the-reversal-by-hand">'
        'See how I calculated the overlap</a></div></details>'
    )


def _book_order_example():
    """A small counterexample, separate from the scored runs above it."""
    controls, results = [], []
    for copies in (1, 2, 3):
        word = 'copy' if copies == 1 else 'copies'
        checked = ' checked' if copies == 1 else ''
        controls.append(
            f'<label><input type="radio" name="copies" value="{copies}"{checked}>'
            f'{copies} {word}</label>'
        )
        rows = []
        for label, charges in (('Once per order', 1), ('Once per copy', copies)):
            tiles = ''.join(
                f'<span class="print-copy{"" if i < charges else " gap"}">'
                f'{"−$5" if i < charges else "?"}</span>' for i in range(copies)
            )
            profit = copies * 12 - charges * 5
            rows.append(
                f'<div class="print-row"><span>{label}</span>'
                f'<span class="print-copies" aria-hidden="true">{tiles}</span>'
                f'<strong>${profit}</strong></div>'
            )
        explanation = (
            'Both give $7. A one-copy test would pass either formula.'
            if copies == 1 else
            f'The first formula misses {copies - 1} printing {"charge" if copies == 2 else "charges"}. '
            f'Profit looks ${(copies - 1) * 5} too high.'
        )
        results.append(
            f'<div class="print-result" data-copies="{copies}">{"".join(rows)}'
            f'<p>{explanation}</p></div>'
        )
    return (
        '<fieldset class="print-order" id="printing-cost">'
        '<legend>How many copies?</legend>'
        f'<div class="print-choices">{"".join(controls)}</div>'
        '<div class="print-head"><span>Printing cost</span><span>Profit</span></div>'
        f'<div aria-live="polite" aria-atomic="true">{"".join(results)}</div>'
        '</fieldset>'
    )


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
    if slug in SYSTEM_MAPS:
        local_demo += '<a href="#system-design">System design ↓</a>'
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
            open_attr = ' open' if slug in ('spartina-studio', 'heterogeneous-systems') else ''
            deep_figures_html = (
                f'<details class="technical-figures"{open_attr}><summary>Explore the detailed diagrams</summary>'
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
        + (_studio_art_path() if slug == 'spartina-studio' else '')
        + f'{_render_sandbox(slug, meta)}'
        f'{_clip_timing_example() if slug == "osef-video-evidence" else ""}'
        '<nav class="demo-exit" aria-label="Project sections">'
        '<a href="#brief-title">↑ Project overview</a><a href="#sec-example">View diagram ↓</a></nav>'
        '</section>'

        '<section class="passage" data-role="e" id="sec-example">'
        f'{_component_map(slug)}'
        '<header class="tagline"><span class="tag">Example</span>'
        f'<span class="tagline-hint">{escape(meta["example_label"])}</span></header>'
        f'<p class="passage-lead">{escape(meta["example_lead"])}</p>'
        f'{_book_order_example() if slug == "qwen-tool-call-controller" else ""}'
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
