"""Canonical topic parts and project reading paths for the engineering notes."""

# Six topic groups organizing all 51 engineering notes and linked projects.
GITBOOK_PARTS = (
    {
        'id': 'part-1',
        'numeral': 'Part I',
        'short': 'Part I · Document RAG',
        'title': 'Answers from documents',
        'color': '#002fa7',
        'soft': '#e6edfa',
        'summary': 'A report lists two years side by side. How do you find the right figure and cite its source?',
        'project_ids': ('rag',),
        'projects': (
            ('NVIDIA Financial RAG', 'projects/financial-rag.html'),
            ('Browser RAG Evidence Inspector', 'projects/browser-rag-evidence-inspector.html'),
        ),
        'labs': (
            ('Jupyter RAG Notebook', 'browser-rag/notebook.html'),
            ('WebGPU PDF Lab', 'browser-rag/inspector.html'),
        ),
    },
    {
        'id': 'part-2',
        'numeral': 'Part II',
        'short': 'Part II · Context & Harnesses',
        'title': 'Permissions for AI assistants',
        'color': '#c2410c',
        'soft': '#fee8de',
        'summary': 'Two colleagues ask the same question. Which messages can each of them search?',
        'project_ids': ('weflow',),
        'projects': (
            ('WeFlow-Harness', 'projects/weflow-harness.html'),
        ),
        'labs': (
            ('Live 5-Stage Lab', 'https://1235357.github.io/weflow-harness/'),
        ),
    },
    {
        'id': 'part-3',
        'numeral': 'Part III',
        'short': 'Part III · Tunnels & MCP Bridges',
        'title': 'Browser and desktop automation',
        'color': '#4f46e5',
        'soft': '#eef2ff',
        'summary': 'Follow a browser request to a desktop tool and find out where the connection broke.',
        'project_ids': ('agent-continue', 'email-mcp'),
        'projects': (
            ('Agent Continue v5.9.1', 'projects/agent-continue.html'),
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
        'color': '#4a6400',
        'soft': '#f2f8e1',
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
        'color': '#0e6b82',
        'soft': '#e6f4f7',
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
        'color': '#7a5f00',
        'soft': '#fbf6e1',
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
    ('zebra', 'Zebra TechDocs', 'Zebra TechDocs', '#002fa7', '#e6edfa',
     'projects/zebra-techdocs.html', 'Map support reports to exact vendor guide editions and ranking replays.',
     'When should the guide change?', 'blog-zebra-techdocs',
     'Check 54 forum questions and verify nine findings directly against public TechDocs.'),
    ('cs496', 'CS 496 Evidence Agent', 'CS 496 Evidence Agent', '#0e6b82', '#e6f4f7',
     'projects/cs496-support-evidence-gate.html', 'Enforce OS/SKU/RAM preconditions before prompting and audit receipts.',
     'Does the evidence apply to this device?', 'blog-cs496-evidence-agent',
     'Check device, OS, and hardware prerequisites before retrieved text enters the prompt.'),
    ('debate', 'DebateEngine', 'DebateEngine', '#4f46e5', '#eef2ff',
     'projects/debate-engine.html', 'Trace typed critiques through CIS uptake scoring and SARIF export.',
     'Counting adopted critiques', 'blog-debate-engine',
     'Track which objections change a revised answer and export surviving warnings to CI.'),
    ('reviewreceipt', 'ReviewReceipt', 'ReviewReceipt', '#4f46e5', '#eef2ff',
     'blog-reviewreceipt-blind.html', 'Mask candidate identities with opposite display orders and locked ballots.',
     'Comparing blind-review ballots', 'blog-reviewreceipt-blind',
     'Show two raters opposite answer orders without labels and reveal after both lock.'),
)

INDIVIDUAL_PATHS_PART_VI = (
    ('llava-gi', 'LLaVA-GI', 'LLaVA-GI', '#0e6b82', '#e6f4f7',
     'projects/llava-gi.html', 'Audit Kvasir-VQA splits for shared images and verify inference inputs.',
     'What counts as held-out data?', 'blog-llava-gi',
     'Check train and validation splits for shared clinical images before trusting scores.'),
    ('newspulse', 'NewsPulse', 'NewsPulse', '#c2410c', '#fee8de',
     'projects/newspulse-cs310.html', 'Align prior-day fits, daily sentiment, and next-day returns without leakage.',
     'What did the model know that day?', 'blog-newspulse-cs310',
     'Fit strictly on prior dates and compare predictions against an always-up baseline.'),
    ('writing', 'Academic Writing Skill', 'Academic Writing Skill', '#4a6400', '#f2f8e1',
     'blog-academic-writing-skill.html', 'Run deterministic title and sentence checks against claims and tables.',
     'What can a title check tell you?', 'blog-academic-writing-skill',
     'Use automated checks to flag bloated titles and long sentences before review.'),
)

INDIVIDUAL_PATHS = INDIVIDUAL_PATHS_PART_V + INDIVIDUAL_PATHS_PART_VI

FOLLOW_ON_CHAPTERS = {
    'zebra': (
        ('blog-zebra-02-versioned-triage', 'Verify the edition before changing a guide', 'blog-zebra-02-versioned-triage.html',
         'Compare one symptom across two editions before approving a doc edit.'),
        ('blog-zebra-03-rank-the-right-faq', 'Why did the right FAQ rank lower?', 'blog-zebra-03-rank-the-right-faq.html',
         'Replay three DataWedge queries to catch a regression hidden by flat top-1 totals.'),
    ),
    'cs496': (
        ('blog-cs496-02-audit-the-receipt', 'Audit the answer and its receipt', 'blog-cs496-02-audit-the-receipt.html',
         'Trace a drafted claim back to its source span and verified device prerequisites.'),
    ),
    'debate': (
        ('blog-debate-engine-02-quorum-and-partial-review', 'When can a review continue?', 'blog-debate-engine-02-quorum-and-partial-review.html',
         'Handle critic timeouts and quorum checks before trusting a partial verdict.'),
    ),
    'reviewreceipt': (
        ('blog-reviewreceipt-02-no-winner', 'When both reviewers abstain', 'blog-reviewreceipt-02-no-winner.html',
         'Interpret agreement and final outcomes when neither rater picks a winner.'),
    ),
    'llava-gi': (
        ('blog-llava-gi-02-question-through-inference', 'Did the model get the question?', 'blog-llava-gi-02-question-through-inference.html',
         'Verify which image and prompt reached generation before trusting an eval row.'),
    ),
    'newspulse': (
        ('blog-newspulse-02-keep-the-run-together', 'When does one NewsPulse run end?', 'blog-newspulse-02-keep-the-run-together.html',
         'Keep lookback windows and cached stage outputs bound to one request.'),
    ),
    'writing': (
        ('blog-academic-writing-02-sentence-count', 'Why did the sentence count change?', 'blog-academic-writing-02-sentence-count.html',
         'Replay a checker update on one draft to trace sentence-boundary changes.'),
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
        'soft': '#e6edfa',
        'hub_href': 'browser-rag/index.html',
        'summary': 'Ten notes on span indexing, hybrid retrieval, table tools, and RAG evaluation.',
        'chapters': (
            ('01-two-lifecycles', '01 · What runs once per PDF and once per question?', '01-two-lifecycles.html', 'Separate one-time document indexing from per-question verification.'),
            ('02-contracts-before-services', '02 · Did the service refuse or time out?', '02-contracts-before-services.html', 'Use the request ID to tell a refusal from a lost response.'),
            ('03-ranking-is-not-confidence', '03 · Search ranking and confidence', '03-ranking-is-not-confidence.html', 'Compare lexical and dense ranks and see why top rank does not prove fit.'),
            ('04-preserve-evidence-before-embedding', '04 · Keeping passages tied to sources', '04-preserve-evidence-before-embedding.html', 'Keep exact text offsets, page numbers, and table headers intact.'),
            ('05-generation-is-not-verification', '05 · Generation and citation checks', '05-generation-is-not-verification.html', 'Order retrieved passages carefully and check claims against cited spans.'),
            ('06-evaluation-labels-before-scores', '06 · Evaluation labels before scores', '06-evaluation-labels-before-scores.html', 'Measure retrieval recall separately from answer faithfulness.'),
            ('07-operational-receipts', '07 · Browser operations and receipts', '07-operational-receipts.html', 'Track active worker ownership, cancellation, and pinned model hashes.'),
            ('08-source-bound-startup', '08 · Has the PDF changed?', '08-source-bound-startup.html', 'Compare the file against its saved fingerprint before searching.'),
            ('09-structured-data-rag', '09 · Structured tables and tools', '09-structured-data-rag.html', 'Route table math to structured queries and catch wrong-year rows.'),
            ('10-production-scalability', '10 · Scaling ingestion and caches', '10-production-scalability.html', 'Find ingestion bottlenecks and measure which stages a cache skips.'),
        ),
    },
    # Part II · Scoped Context, RBAC & Multi-Agent Harnesses
    {
        'id': 'weflow',
        'catalog_category': 'agents-mcp',
        'short': 'WeFlow-Harness',
        'label': 'WeFlow-Harness',
        'color': '#c2410c',
        'soft': '#fee8de',
        'hub_href': 'projects/weflow-harness.html',
        'summary': 'Ten notes on role-scoped RAG, two-way context ledgers, tool pruning, and durable handoffs.',
        'chapters': (
            ('blog-weflow-harness', 'Ch 01 · What happens after a chat message arrives?', 'blog-weflow-harness.html', 'Follow a message from the chat app to a saved result.'),
            ('blog-weflow-02-rbac-ledger', 'Ch 02 · Search and context access', 'blog-weflow-02-rbac-ledger.html', 'Filter out private messages before combining search results.'),
            ('blog-weflow-03-mcp-pruner-ast', 'Ch 03 · Tool selection and merge checks', 'blog-weflow-03-mcp-pruner-ast.html', 'Prune tools by role and run AST caller checks pre-merge.'),
            ('blog-weflow-04-production-ops', 'Ch 04 · Who owns the job?', 'blog-weflow-04-production-ops.html', 'Track job ownership across reassignment before publishing results.'),
            ('blog-weflow-05-evidence-and-completion', 'Ch 05 · Reconcile a delivery', 'blog-weflow-05-evidence-and-completion.html', 'Separate timed-out RPC calls from independently observed events.'),
            ('blog-weflow-06-durable-draft', 'Ch 06 · Replay a draft', 'blog-weflow-06-durable-draft.html', 'Verify idempotent draft keys and queue caps across restarts.'),
            ('blog-weflow-07-context-in-a-real-workflow', 'Ch 07 · What can the assistant recall?', 'blog-weflow-07-context-in-a-real-workflow.html', 'Compare private vs. group room recall across Forge and Grass.'),
            ('blog-weflow-08-qualify-one-record', 'Ch 08 · When a lead-screening batch is empty', 'blog-weflow-08-qualify-one-record.html', 'Distinguish a scored zero from a missing model assessment.'),
            ('blog-weflow-09-project-hint-and-scope', 'Ch 09 · Can a keyword unlock another chat?', 'blog-weflow-09-project-hint-and-scope.html', 'Search for a release date shared by two teams. Which schedule can you see?'),
            ('blog-weflow-10-window-identity', 'Ch 10 · Recover the same chat window', 'blog-weflow-10-window-identity.html', 'Re-verify target chat identity after a Windows handle changes.'),
        ),
    },
    # Part III · OS Tunnels, MCP Security & Desktop/Browser Bridges
    {
        'id': 'agent-continue',
        'catalog_category': 'agents-mcp',
        'short': 'Agent Continue',
        'label': 'Agent Continue v5.9.1 Bridge',
        'color': '#4f46e5',
        'soft': '#eef2ff',
        'hub_href': 'agent-continue.html',
        'summary': 'Four notes on MV3 automation, shared security gates, L1–L6 diagnostics, and rollback recovery.',
        'chapters': (
            ('agent-continue-blog', 'Ch 01 · Browser-to-Linux bridge layers', 'agent-continue-blog.html', 'Keep private Linux GPUs off the internet behind a Windows bridge.'),
            ('blog-ac-02-security-relay', 'Ch 02 · Where permission is checked', 'blog-ac-02-security-relay.html', 'Trace one request from OAuth relay through local policy gates.'),
            ('blog-ac-03-l1-l6-recovery', 'Ch 03 · Diagnose the recovery layer', 'blog-ac-03-l1-l6-recovery.html', 'Separate bridge readiness, pairing state, and credential revocation.'),
            ('blog-ac-04-rollback-evidence', 'Ch 04 · Recover a failed upgrade', 'blog-ac-04-rollback-evidence.html', 'Verify which release pointers a failed upgrade must restore.'),
        ),
    },
    {
        'id': 'email-mcp',
        'catalog_category': 'agents-mcp',
        'short': 'Universal Email MCP',
        'label': 'Universal Email MCP',
        'color': '#0e6b82',
        'soft': '#e6f4f7',
        'hub_href': 'blog-universal-email-mcp.html',
        'summary': 'Three notes on dual-transport email tools, SHA-256 draft locks, and OAuth deployment checks.',
        'chapters': (
            ('blog-universal-email-mcp', 'Ch 01 · Dual-transport email tools', 'blog-universal-email-mcp.html', 'Unify provider-agnostic email search, drafting, and bounded MIME reads.'),
            ('blog-email-02-sha256-approval', 'Ch 02 · Approval follows the draft', 'blog-email-02-sha256-approval.html', 'Invalidate approval tokens whenever draft content changes.'),
            ('blog-email-03-oauth-cloud-deploy', 'Ch 03 · OAuth and deployment checks', 'blog-email-03-oauth-cloud-deploy.html', 'Audit scoped OAuth and isolate preview from production configs.'),
        ),
    },
    # Part IV · Local LLM Serving, VRAM Math & Request Queues
    {
        'id': 'strata',
        'catalog_category': 'eval-systems',
        'short': 'Local LLM Systems',
        'label': 'Heterogeneous Local LLM & Strata Cutover',
        'color': '#4a6400',
        'soft': '#f2f8e1',
        'hub_href': 'projects/heterogeneous-systems.html',
        'summary': 'Six notes on MoE offload, KV-cache math, hot-standby cutovers, and request queues.',
        'chapters': (
            ('blog-strata-01-moe-offload', 'Ch 01 · Fitting a large model on one GPU', 'blog-strata-01-moe-offload.html', 'Separate GPU memory, host RAM pressure, and disk paging.'),
            ('blog-strata-02-kv-mtp-262k', 'Ch 02 · Context memory', 'blog-strata-02-kv-mtp-262k.html', 'Size quantized context caches and trace speculative draft acceptance.'),
            ('qwen-serving-cutover', 'Ch 03 · Switching local model servers', 'qwen-serving-cutover.html', 'Run hot-standby cutovers, alias routing, and strict tool schemas.'),
            ('blog-strata-04-request-admission', 'Ch 04 · Test request admission', 'blog-strata-04-request-admission.html', 'Separate healthy model lists from single-slot queueing delays.'),
            ('blog-strata-05-context-to-generation', 'Ch 05 · Follow the routed answer', 'blog-strata-05-context-to-generation.html', 'Separate missing context, timeouts, and unsupported claims.'),
            ('blog-strata-06-serving-identity', 'Ch 06 · Which model service did the work?', 'blog-strata-06-serving-identity.html', 'Attribute token usage to the actual backend that replied.'),
        ),
    },
) + _build_individual_paths(INDIVIDUAL_PATHS_PART_V) + (
    # Part VI · Multimodal Grounding, Walk-Forward Backtests & Scientific Craft
    {
        'id': 'osef',
        'catalog_category': 'multimodal-vision',
        'short': 'OSEF',
        'label': 'OSEF Video Evidence',
        'color': '#7a5f00',
        'soft': '#fbf6e1',
        'hub_href': 'projects/osef-video-evidence.html',
        'summary': 'Three walkthroughs on compatible-mass decoding, benchmark audits, and endpoint scoring.',
        'chapters': (
            ('blog-osef-video-evidence', 'Ch 01 · Follow the video evidence', 'blog-osef-video-evidence.html', 'Trace how compatible-mass decoding pools overlapping intervals.'),
            ('blog-osef-02-benchmark-audit', 'Ch 02 · Audit the benchmark', 'blog-osef-02-benchmark-audit.html', 'Recount CVSPP sources and inspect why GUIDE was withheld.'),
            ('blog-osef-03-reference-sensitivity', 'Ch 03 · When the scoring rule changes the winner', 'blog-osef-03-reference-sensitivity.html', 'Replay fixed predictions under three interval-scoring rules.'),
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
