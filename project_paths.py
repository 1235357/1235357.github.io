"""Canonical topic parts and project reading paths for the engineering notes."""

AGENT_CONTINUE_RELEASE = 'v6.8.6'
WEFLOW_CHATS_URL = 'https://1235357.github.io/weflow-harness/lab/index.html?stage=chats#stage-switcher'
WEFLOW_SEARCH_URL = 'https://1235357.github.io/weflow-harness/lab/index.html?stage=search#stage-switcher'

# Six topic groups organizing all 51 engineering notes and linked projects.
GITBOOK_PARTS = (
    {
        'id': 'part-1',
        'numeral': 'Part I',
        'short': 'Part I · Document RAG',
        'title': 'Answers from documents',
        'color': '#002fa7',
        'soft': '#ebf0fc',
        'summary': 'A report lists two years side by side. How do you find the right figure and cite its source?',
        'project_ids': ('rag',),
        'projects': (
            ('NVIDIA Financial RAG', 'projects/financial-rag.html'),
            ('Browser RAG Evidence Inspector', 'projects/browser-rag-evidence-inspector.html'),
        ),
        'labs': (
            ('RAG Notebook', 'browser-rag/notebook.html'),
            ('WebGPU PDF Lab', 'browser-rag/inspector.html'),
        ),
    },
    {
        'id': 'part-2',
        'numeral': 'Part II',
        'short': 'Part II · Context & Harnesses',
        'title': 'Permissions for AI assistants',
        'color': '#9e3b28',
        'soft': '#faf1ef',
        'summary': 'Two colleagues ask the same question. Which messages can each of them search?',
        'project_ids': ('weflow',),
        'projects': (
            ('WeFlow-Harness', 'projects/weflow-harness.html'),
        ),
        'labs': (
            ('Search the cost sheet', WEFLOW_SEARCH_URL),
        ),
    },
    {
        'id': 'part-3',
        'numeral': 'Part III',
        'short': 'Part III · Tunnels & MCP Bridges',
        'title': 'Browser and desktop automation',
        'color': '#334268',
        'soft': '#eff2f8',
        'summary': 'Follow a browser request to a desktop tool and find out where the connection broke.',
        'project_ids': ('agent-continue', 'email-mcp'),
        'projects': (
            (f'Agent Continue {AGENT_CONTINUE_RELEASE}', 'projects/agent-continue.html'),
            ('Universal Email MCP', 'blog-universal-email-mcp.html'),
        ),
        'labs': (
            ('6-Layer Bridge Explorer', 'figures/agent-continue-architecture.html'),
        ),
    },
    {
        'id': 'part-4',
        'numeral': 'Part IV',
        'short': 'Part IV · Local LLM Serving',
        'title': 'Running models locally',
        'color': '#155e4a',
        'soft': '#eef6f3',
        'summary': 'Estimate how much memory a model needs and decide when a request should wait.',
        'project_ids': ('strata',),
        'projects': (
            ('Heterogeneous Strata Serving', 'projects/heterogeneous-systems.html'),
            ('Qwen2.5-3B Tool-Call Controller', 'projects/qwen-tool-call-controller.html'),
        ),
        'labs': (
            ('Live Systems Lab', 'browser-rag/systems-lab.html'),
        ),
    },
    {
        'id': 'part-5',
        'numeral': 'Part V',
        'short': 'Part V · Gates & Blind Eval',
        'title': 'Testing AI answers',
        'color': '#1d4996',
        'soft': '#ebf0fc',
        'summary': 'Check whether advice fits the device, then see how reviewers compare competing answers.',
        'project_ids': ('zebra', 'cs496', 'debate', 'reviewreceipt'),
        'projects': (
            ('Forge × Zebra', 'projects/zebra-techdocs.html'),
            ('CS 496 Evidence Agent', 'projects/cs496-support-evidence-gate.html'),
            ('DebateEngine', 'projects/debate-engine.html'),
            ('ReviewReceipt', 'projects/debate-engine.html#reviewreceipt-blind'),
        ),
        'labs': (
            ('Forge Docs Workflow', 'figures/forge-docs-workflow.html'),
        ),
    },
    {
        'id': 'part-6',
        'numeral': 'Part VI',
        'short': 'Part VI · Multimodal & Craft',
        'title': 'Videos, forecasts and research writing',
        'color': '#7d5612',
        'soft': '#f8f4ea',
        'summary': 'Find the clip that supports a prediction, test a forecast on later dates or revise a paper draft.',
        'project_ids': ('osef', 'llava-gi', 'newspulse', 'writing'),
        'projects': (
            ('OSEF arXiv v3', 'projects/osef-video-evidence.html'),
            ('LLaVA-GI', 'projects/llava-gi.html'),
            ('NewsPulse CS 310', 'projects/newspulse-cs310.html'),
            ('Academic Writing Guide Skill', 'blog-academic-writing-skill.html'),
        ),
        'labs': (),
    },
)

PART_BY_PROJECT_ID = {
    pid: part
    for part in GITBOOK_PARTS
    for pid in part['project_ids']
}

# Individual project paths ordered cleanly by Part V then Part VI.
INDIVIDUAL_PATHS_PART_V = (
    ('zebra', 'Zebra TechDocs', 'Zebra TechDocs', '#002fa7', '#ebf0fc',
     'projects/zebra-techdocs.html', 'Map support reports to exact vendor guide editions and ranking replays.',
     'When should the guide change?', 'blog-zebra-techdocs',
     'Our team reviewed 54 support questions. We checked the wording against specific editions of the manuals and verified nine documentation issues.'),
    ('cs496', 'CS 496 Evidence Agent', 'CS 496 Evidence Agent', '#1d4996', '#ebf0fc',
     'projects/cs496-support-evidence-gate.html', 'Enforce OS/SKU/RAM preconditions before prompting and audit receipts.',
     'Does the evidence apply to this device?', 'blog-cs496-evidence-agent',
     'A search result mentions the right symptom. Check the device model, operating system and memory before using the advice.'),
    ('debate', 'DebateEngine', 'DebateEngine', '#334268', '#eff2f8',
     'projects/debate-engine.html', 'Trace typed critiques through CIS uptake scoring and SARIF export.',
     'Counting adopted critiques', 'blog-debate-engine',
     'Compare the first answer with the revision. Which objections changed the answer, and which still need attention?'),
    ('reviewreceipt', 'ReviewReceipt', 'ReviewReceipt', '#334268', '#eff2f8',
     'blog-reviewreceipt-blind.html', 'Mask candidate identities with opposite display orders and locked ballots.',
     'Comparing blind-review ballots', 'blog-reviewreceipt-blind',
     'Two people see the same answers in reverse order. Compare their votes after both have committed.'),
)

INDIVIDUAL_PATHS_PART_VI = (
    ('llava-gi', 'LLaVA-GI', 'LLaVA-GI', '#1d4996', '#ebf0fc',
     'projects/llava-gi.html', 'Audit Kvasir-VQA splits for shared images and verify inference inputs.',
     'What counts as held-out data?', 'blog-llava-gi',
     'If the same image appears in training and validation, how much of the test is new to the model?'),
    ('newspulse', 'NewsPulse', 'NewsPulse', '#9e3b28', '#faf1ef',
     'projects/newspulse-cs310.html', 'Align prior-day fits, daily sentiment, and next-day returns without leakage.',
     'What did the model know that day?', 'blog-newspulse-cs310',
     'Train on earlier dates, then compare tomorrow’s prediction with a simple guess that the market always goes up.'),
    ('writing', 'Academic Writing Skill', 'Academic Writing Skill', '#155e4a', '#eef6f3',
     'blog-academic-writing-skill.html', 'Run deterministic title and sentence checks against claims and tables.',
     'What can a title check tell you?', 'blog-academic-writing-skill',
     'Try a long title and a long sentence. Which words would you actually cut?'),
)

INDIVIDUAL_PATHS = INDIVIDUAL_PATHS_PART_V + INDIVIDUAL_PATHS_PART_VI

FOLLOW_ON_CHAPTERS = {
    'zebra': (
        ('blog-zebra-02-versioned-triage', 'Verify the edition before changing a guide', 'blog-zebra-02-versioned-triage.html',
         'The same symptom appears in two editions of a guide. Which one applies to the reader’s device?'),
        ('blog-zebra-03-rank-the-right-faq', 'Why did the right FAQ rank lower?', 'blog-zebra-03-rank-the-right-faq.html',
         'The total number of correct first results stayed the same. Which DataWedge question got a worse answer?'),
    ),
    'cs496': (
        ('blog-cs496-02-audit-the-receipt', 'Audit the answer and its receipt', 'blog-cs496-02-audit-the-receipt.html',
         'Pick one sentence from a draft and find the passage that supports it for this device.'),
    ),
    'debate': (
        ('blog-debate-engine-02-quorum-and-partial-review', 'When can a review continue?', 'blog-debate-engine-02-quorum-and-partial-review.html',
         'One reviewer misses the deadline. Check how many replies the team needs before it can use the verdict.'),
    ),
    'reviewreceipt': (
        ('blog-reviewreceipt-02-no-winner', 'When both reviewers abstain', 'blog-reviewreceipt-02-no-winner.html',
         'Neither reviewer chose a winner. Should that count as agreement, and how should the system record the result?'),
    ),
    'llava-gi': (
        ('blog-llava-gi-02-question-through-inference', 'Did the model get the question?', 'blog-llava-gi-02-question-through-inference.html',
         'Check the image and the exact question the model received when it produced an unexpected answer.'),
    ),
    'newspulse': (
        ('blog-newspulse-02-keep-the-run-together', 'When does one NewsPulse run end?', 'blog-newspulse-02-keep-the-run-together.html',
         'Change the date range and check whether a saved result still belongs to the current request.'),
    ),
    'writing': (
        ('blog-academic-writing-02-sentence-count', 'Why did the sentence count change?', 'blog-academic-writing-02-sentence-count.html',
         'Run two versions of the checker on the same paragraph and find the punctuation that changed the count.'),
    ),
}


def _build_individual_paths(rows):
    return tuple(
        {
            'id': pid, 'short': short, 'label': label, 'color': color, 'soft': soft,
            'catalog_category': {
                'llava-gi': 'multimodal-vision',
                'writing': 'agents-mcp',
            }.get(pid, 'eval-systems'),
            'hub_href': href, 'summary': summary,
            'chapters': ((slug, lesson, f'{slug}.html', first_desc),) + FOLLOW_ON_CHAPTERS.get(pid, ()),
        }
        for pid, label, short, color, soft, href, summary, lesson, slug, first_desc in rows
    )


# Ordered strictly Part I -> Part VI so sidebar, picker, catalog, and Atlas stay aligned.
PROJECT_PATHS = (
    # Part I · Document RAG & Evidence Grounding
    {
        'id': 'rag',
        'catalog_category': 'rag-series',
        'short': 'Document RAG & Lab',
        'label': 'Document Retrieval & Financial RAG Lab',
        'color': '#002fa7',
        'soft': '#ebf0fc',
        'hub_href': 'browser-rag/index.html',
        'summary': 'Ten notes on span indexing, hybrid retrieval, table tools, and RAG evaluation.',
        'chapters': (
            ('01-two-lifecycles', '01 · What runs once per PDF and once per question?', '01-two-lifecycles.html', 'Index a report once. When someone asks about revenue, check the year and the source passage again.'),
            ('02-contracts-before-services', '02 · Did the service refuse or time out?', '02-contracts-before-services.html', 'An empty screen could mean the service refused to answer or the reply got lost. Look up the request ID to tell which happened.'),
            ('03-ranking-is-not-confidence', '03 · Search ranking and confidence', '03-ranking-is-not-confidence.html', 'Keyword search and vector search put different passages first. Which passage actually answers the question?'),
            ('04-preserve-evidence-before-embedding', '04 · Keeping passages tied to sources', '04-preserve-evidence-before-embedding.html', 'Follow a number back to its page, column heading and exact position in the PDF.'),
            ('05-generation-is-not-verification', '05 · Generation and citation checks', '05-generation-is-not-verification.html', 'Read the passages in the order the model saw them. Does each citation support the sentence beside it?'),
            ('06-evaluation-labels-before-scores', '06 · Evaluation labels before scores', '06-evaluation-labels-before-scores.html', 'Did search find the right passage? Did the answer use it accurately? Score each step separately.'),
            ('07-operational-receipts', '07 · Browser operations and receipts', '07-operational-receipts.html', 'Cancel a request and check which worker was running it and which model file it loaded.'),
            ('08-source-bound-startup', '08 · Has the PDF changed?', '08-source-bound-startup.html', 'Someone replaced the PDF under the same filename. Can the old index still be trusted?'),
            ('09-structured-data-rag', '09 · Structured tables and tools', '09-structured-data-rag.html', 'A calculation can be correct for the wrong year. Check which rows the table query selected.'),
            ('10-production-scalability', '10 · Scaling ingestion and caches', '10-production-scalability.html', 'Run the same PDF twice and time each step to see what the cache saved.'),
        ),
    },
    # Part II · Scoped Context, RBAC & Multi-Agent Harnesses
    {
        'id': 'weflow',
        'catalog_category': 'agents-mcp',
        'short': 'WeFlow-Harness',
        'label': 'WeFlow-Harness',
        'color': '#9e3b28',
        'soft': '#faf1ef',
        'hub_href': 'projects/weflow-harness.html',
        'summary': 'Ten notes on role-scoped RAG, two-way context ledgers, tool pruning, and durable handoffs.',
        'chapters': (
            ('blog-weflow-harness', 'Ch 01 · What happens after a chat message arrives?', 'blog-weflow-harness.html', 'Follow one message through the chat app and see where the system saves the result.'),
            ('blog-weflow-02-rbac-ledger', 'Ch 02 · Search and context access', 'blog-weflow-02-rbac-ledger.html', 'Two coworkers search for the same word. A private conversation should appear only for the person who can read it.'),
            ('blog-weflow-03-mcp-pruner-ast', 'Ch 03 · Tool selection and merge checks', 'blog-weflow-03-mcp-pruner-ast.html', 'Remove tools a user cannot call, then check the code for callers that still try to use them.'),
            ('blog-weflow-04-production-ops', 'Ch 04 · Who owns the job?', 'blog-weflow-04-production-ops.html', 'Two workers finish the same job after a reassignment. Which one can publish the result?'),
            ('blog-weflow-05-evidence-and-completion', 'Ch 05 · Reconcile a delivery', 'blog-weflow-05-evidence-and-completion.html', 'A call timed out. Look for a separate event that tells you whether the action happened.'),
            ('blog-weflow-06-durable-draft', 'Ch 06 · Replay a draft', 'blog-weflow-06-durable-draft.html', 'Restart the queue with a draft pending. Check for duplicate drafts and count how many jobs can wait.'),
            ('blog-weflow-07-context-in-a-real-workflow', 'Ch 07 · What can the assistant recall?', 'blog-weflow-07-context-in-a-real-workflow.html', 'Ask Forge and Grass the same question in private and in a group. Which messages can each search?'),
            ('blog-weflow-08-qualify-one-record', 'Ch 08 · When a lead-screening batch is empty', 'blog-weflow-08-qualify-one-record.html', 'A blank score and a zero mean different things. Find out whether the model ever ran the review.'),
            ('blog-weflow-09-project-hint-and-scope', 'Ch 09 · Can a keyword unlock another chat?', 'blog-weflow-09-project-hint-and-scope.html', 'Search for a release date shared by two teams. Which schedule can you see?'),
            ('blog-weflow-10-window-identity', 'Ch 10 · Recover the same chat window', 'blog-weflow-10-window-identity.html', 'Windows reused a window handle. How can the app tell which chat it is about to open?'),
        ),
    },
    # Part III · OS Tunnels, MCP Security & Desktop/Browser Bridges
    {
        'id': 'agent-continue',
        'catalog_category': 'agents-mcp',
        'short': 'Agent Continue',
        'label': f'Agent Continue {AGENT_CONTINUE_RELEASE} Bridge',
        'color': '#334268',
        'soft': '#eff2f8',
        'hub_href': 'projects/agent-continue.html',
        'summary': 'Four notes on MV3 automation, shared security gates, L1–L6 diagnostics, and rollback recovery.',
        'chapters': (
            ('agent-continue-blog', 'Ch 01 · Browser-to-Linux bridge layers', 'agent-continue-blog.html', 'A browser needs a GPU on a private Linux machine. See how a Windows computer connects the two.'),
            ('blog-ac-02-security-relay', 'Ch 02 · Where permission is checked', 'blog-ac-02-security-relay.html', 'The relay accepts a request. Can the desktop still block it? Follow the permission checks on both machines.'),
            ('blog-ac-03-l1-l6-recovery', 'Ch 03 · Diagnose the recovery layer', 'blog-ac-03-l1-l6-recovery.html', 'The bridge is running but the browser cannot connect. Check the pairing and whether the key still works.'),
            ('blog-ac-04-rollback-evidence', 'Ch 04 · Recover a failed upgrade', 'blog-ac-04-rollback-evidence.html', 'An upgrade failed halfway through. Find every setting that still points to the new release.'),
        ),
    },
    {
        'id': 'email-mcp',
        'catalog_category': 'agents-mcp',
        'short': 'Universal Email MCP',
        'label': 'Universal Email MCP',
        'color': '#1d4996',
        'soft': '#ebf0fc',
        'hub_href': 'blog-universal-email-mcp.html',
        'summary': 'Three notes on dual-transport email tools, SHA-256 draft locks, RFC 8058 one-click unsubscribe, and IMAP sync recovery.',
        'chapters': (
            ('blog-universal-email-mcp', 'Ch 01 · Dual-transport email tools', 'blog-universal-email-mcp.html', 'Open an email thread and prepare a reply. Compare the tools available on your computer with those on the hosted service.'),
            ('blog-email-02-sha256-approval', 'Ch 02 · Approval follows the draft', 'blog-email-02-sha256-approval.html', 'Change one word in an approved email and see why you need permission to send it again.'),
            ('blog-email-03-oauth-cloud-deploy', 'Ch 03 · OAuth and deployment checks', 'blog-email-03-oauth-cloud-deploy.html', 'Check what the email app can access and which OAuth settings belong to the preview deployment.'),
        ),
    },
    # Part IV · Local LLM Serving, VRAM Math & Request Queues
    {
        'id': 'strata',
        'catalog_category': 'eval-systems',
        'short': 'Local LLM Systems',
        'label': 'Heterogeneous Local LLM & Strata Cutover',
        'color': '#155e4a',
        'soft': '#eef6f3',
        'hub_href': 'projects/heterogeneous-systems.html',
        'summary': 'Six notes on MoE offload, KV-cache math, hot-standby cutovers, and request queues.',
        'chapters': (
            ('blog-strata-01-moe-offload', 'Ch 01 · Fitting a large model on one GPU', 'blog-strata-01-moe-offload.html', 'When a model slows down, check which parts fit on the GPU and which spill into RAM or onto disk.'),
            ('blog-strata-02-kv-mtp-262k', 'Ch 02 · Context memory', 'blog-strata-02-kv-mtp-262k.html', 'Estimate how much memory a longer conversation takes, then count how many suggested tokens the model keeps.'),
            ('qwen-serving-cutover', 'Ch 03 · Switching local model servers', 'qwen-serving-cutover.html', 'Switch to the standby model and check where a tool call goes and whether its arguments still fit.'),
            ('blog-strata-04-request-admission', 'Ch 04 · Test request admission', 'blog-strata-04-request-admission.html', 'The model appears online. Why is your request waiting behind someone else’s?'),
            ('blog-strata-05-context-to-generation', 'Ch 05 · Follow the routed answer', 'blog-strata-05-context-to-generation.html', 'A reply came back without a useful answer. Check what the model saw, how long it had and what it claimed.'),
            ('blog-strata-06-serving-identity', 'Ch 06 · Which model service did the work?', 'blog-strata-06-serving-identity.html', 'Two servers share a model name. Which one answered, and how many tokens did it report?'),
        ),
    },
) + _build_individual_paths(INDIVIDUAL_PATHS_PART_V) + (
    # Part VI · Multimodal Grounding, Walk-Forward Backtests & Scientific Craft
    {
        'id': 'osef',
        'catalog_category': 'multimodal-vision',
        'short': 'OSEF',
        'label': 'OSEF Video Evidence',
        'color': '#7d5612',
        'soft': '#f8f4ea',
        'hub_href': 'projects/osef-video-evidence.html',
        'summary': 'Three walkthroughs on compatible-mass decoding, benchmark audits, and endpoint scoring.',
        'chapters': (
            ('blog-osef-video-evidence', 'Ch 01 · Follow the video evidence', 'blog-osef-video-evidence.html', 'Several clips overlap. See how their scores combine when the model chooses one segment for the complete action sequence.'),
            ('blog-osef-02-benchmark-audit', 'Ch 02 · Audit the benchmark', 'blog-osef-02-benchmark-audit.html', 'Recount the source videos in CVSPP and see why the authors left GUIDE out of the comparison.'),
            ('blog-osef-03-reference-sensitivity', 'Ch 03 · When the scoring rule changes the winner', 'blog-osef-03-reference-sensitivity.html', 'Keep the predicted video clips fixed. How much does the score change under three ways of judging overlap?'),
        ),
    },
) + _build_individual_paths(INDIVIDUAL_PATHS_PART_VI)


# Cross-project links connecting shared engineering problems across the 6 Parts.
CROSS_PROBLEM_EDGES = (
    ('rag', 'weflow', 'Choose the evidence the question is allowed to use',
     '03-ranking-is-not-confidence', 'blog-weflow-09-project-hint-and-scope'),
    ('weflow', 'email-mcp', 'Carry permission from choosing a tool to using it',
     'blog-weflow-03-mcp-pruner-ast', 'blog-email-02-sha256-approval'),
    ('weflow', 'strata', 'Trace a request from room scope to the service that replied',
     'blog-weflow-09-project-hint-and-scope', 'blog-strata-06-serving-identity'),
    ('weflow', 'zebra', 'Check the source revision before writing a handoff',
     'blog-weflow-07-context-in-a-real-workflow', 'blog-zebra-02-versioned-triage'),
    ('rag', 'strata', 'Explain where an answer failed',
     '05-generation-is-not-verification', 'blog-strata-05-context-to-generation'),
    ('weflow', 'agent-continue', 'Recheck the saved identity when an integration reconnects',
     'blog-weflow-10-window-identity', 'blog-ac-03-l1-l6-recovery'),
    ('zebra', 'cs496', 'Verify the passage behind a version-specific claim',
     'blog-zebra-02-versioned-triage', 'blog-cs496-02-audit-the-receipt'),
    ('rag', 'cs496', 'Check the evidence behind a draft',
     '05-generation-is-not-verification', 'blog-cs496-02-audit-the-receipt'),
    ('rag', 'zebra', 'Find the failures that a single metric hides',
     '06-evaluation-labels-before-scores', 'blog-zebra-03-rank-the-right-faq'),
    ('osef', 'llava-gi', 'Match an answer to its video interval or image',
     'blog-osef-video-evidence', 'blog-llava-gi'),
    ('debate', 'reviewreceipt', 'Trace a reviewed decision to its record',
     'blog-debate-engine', 'blog-reviewreceipt-blind'),
    ('reviewreceipt', 'writing', 'Read what a review check actually covers',
     'blog-reviewreceipt-blind', 'blog-academic-writing-skill'),
    ('newspulse', 'llava-gi', 'Decide what a test really held out',
     'blog-newspulse-cs310', 'blog-llava-gi'),
)

# Tutorial membership follows the problem being taught, not the project's primary category.
RETRIEVAL_APPLICATIONS = frozenset({
    'blog-weflow-02-rbac-ledger',
    'blog-weflow-07-context-in-a-real-workflow',
    'blog-weflow-09-project-hint-and-scope',
    'blog-zebra-techdocs',
    'blog-zebra-02-versioned-triage',
    'blog-zebra-03-rank-the-right-faq',
    'blog-cs496-evidence-agent',
    'blog-cs496-02-audit-the-receipt',
    'blog-strata-05-context-to-generation',
    'blog-strata-06-serving-identity',
})

# Search vocabulary for readers who already know the technical term.
CHAPTER_SEARCH_TERMS = {
    '01-two-lifecycles': 'indexing verification',
    '02-contracts-before-services': 'request ID timeout',
    '03-ranking-is-not-confidence': 'lexical dense retrieval ranking',
    '04-preserve-evidence-before-embedding': 'text offsets',
    '05-generation-is-not-verification': 'cited spans',
    '06-evaluation-labels-before-scores': 'retrieval recall answer faithfulness',
    '07-operational-receipts': 'cancellation model hashes',
    '08-source-bound-startup': 'fingerprint',
    '09-structured-data-rag': 'structured queries',
    '10-production-scalability': 'ingestion bottlenecks',
    'blog-weflow-harness': 'workflow',
    'blog-weflow-02-rbac-ledger': 'prefilter',
    'blog-weflow-03-mcp-pruner-ast': 'AST tool pruning',
    'blog-weflow-04-production-ops': 'job ownership',
    'blog-weflow-05-evidence-and-completion': 'RPC',
    'blog-weflow-06-durable-draft': 'idempotent draft keys queue caps',
    'blog-weflow-07-context-in-a-real-workflow': 'scoped recall',
    'blog-weflow-08-qualify-one-record': 'model assessment',
    'blog-weflow-09-project-hint-and-scope': 'project hint',
    'blog-weflow-10-window-identity': 'Windows handle',
    'agent-continue-blog': 'private GPU',
    'blog-ac-02-security-relay': 'OAuth relay',
    'blog-ac-03-l1-l6-recovery': 'credential revocation',
    'blog-ac-04-rollback-evidence': 'rollback',
    'blog-universal-email-mcp': 'MIME stdio HTTP',
    'blog-email-02-sha256-approval': 'approval tokens',
    'blog-email-03-oauth-cloud-deploy': 'OAuth scope',
    'blog-strata-01-moe-offload': 'paging',
    'blog-strata-02-kv-mtp-262k': 'quantized KV cache speculative decoding',
    'qwen-serving-cutover': 'alias routing tool schemas',
    'blog-strata-04-request-admission': 'single-slot queueing',
    'blog-strata-05-context-to-generation': 'missing context timeout',
    'blog-strata-06-serving-identity': 'token accounting backend',
    'blog-zebra-techdocs': 'TechDocs',
    'blog-zebra-02-versioned-triage': 'edition',
    'blog-zebra-03-rank-the-right-faq': 'top-1 regression',
    'blog-cs496-evidence-agent': 'SKU RAM',
    'blog-cs496-02-audit-the-receipt': 'source span',
    'blog-debate-engine': 'CI',
    'blog-debate-engine-02-quorum-and-partial-review': 'quorum',
    'blog-reviewreceipt-blind': 'blind review',
    'blog-reviewreceipt-02-no-winner': 'abstain',
    'blog-osef-video-evidence': 'compatible-mass decoding',
    'blog-osef-02-benchmark-audit': 'CVSPP GUIDE',
    'blog-osef-03-reference-sensitivity': 'interval scoring',
    'blog-llava-gi': 'validation split',
    'blog-llava-gi-02-question-through-inference': 'inference inputs',
    'blog-newspulse-cs310': 'always-up baseline',
    'blog-newspulse-02-keep-the-run-together': 'lookback window',
    'blog-academic-writing-skill': 'title',
    'blog-academic-writing-02-sentence-count': 'sentence boundary',
}
