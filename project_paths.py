"""Canonical project reading paths shared by the library, sidebar, and Atlas."""

# Published project, concise graph label, colors, overview, and its authored lesson.
INDIVIDUAL_PATHS = (
    ('llava-gi', 'LLaVA-GI', 'LLaVA-GI', '#0e6b82', '#e6f4f7',
     'projects/llava-gi.html', 'Join answers to questions, then audit train and validation for shared images.',
     'What counts as held-out data?', 'blog-llava-gi'),
    ('zebra', 'Zebra TechDocs', 'Zebra TechDocs', '#002fa7', '#e6edfa',
     'projects/zebra-techdocs.html', 'Trace a documentation question to the exact vendor guide and version.',
     'When should the guide change?', 'blog-zebra-techdocs'),
    ('cs496', 'CS 496 Evidence Agent', 'CS 496 Evidence Agent', '#0e6b82', '#e6f4f7',
     'projects/cs496-support-evidence-gate.html', 'Check device prerequisites and inspect the resulting support receipt.',
     'Does the evidence apply to this device?', 'blog-cs496-evidence-agent'),
    ('debate', 'DebateEngine', 'DebateEngine', '#4f46e5', '#eef2ff',
     'projects/debate-engine.html', 'Follow a critique through a revision, a computed measure, and a SARIF export.',
     'Counting adopted critiques', 'blog-debate-engine'),
    ('reviewreceipt', 'ReviewReceipt', 'ReviewReceipt', '#4f46e5', '#eef2ff',
     'blog-reviewreceipt-blind.html', 'Trace two independently recorded votes through opposite display orders.',
     'Comparing blind-review ballots', 'blog-reviewreceipt-blind'),
    ('newspulse', 'NewsPulse', 'NewsPulse', '#c2410c', '#fee8de',
     'projects/newspulse-cs310.html', 'Follow the earlier fit, daily sentiment, and later return on a single timeline.',
     'What did the model know that day?', 'blog-newspulse-cs310'),
    ('writing', 'Academic Writing Skill', 'Academic Writing Skill', '#4a6400', '#f2f8e1',
     'blog-academic-writing-skill.html', 'Run a title check and trace a scientific claim to its supporting table.',
     'What can a title check tell you?', 'blog-academic-writing-skill'),
)

FOLLOW_ON_CHAPTERS = {
    'debate': (
        ('blog-debate-engine-02-quorum-and-partial-review', 'When can a review continue?', 'blog-debate-engine-02-quorum-and-partial-review.html',
         'Trace a review through critic timeouts, quorum checks and the judge before interpreting a partial result.'),
    ),
    'reviewreceipt': (
        ('blog-reviewreceipt-02-no-winner', 'When both reviewers abstain', 'blog-reviewreceipt-02-no-winner.html',
         'Read raw agreement and the final outcome when two reviewers decline to choose a candidate.'),
    ),
    'newspulse': (
        ('blog-newspulse-02-keep-the-run-together', 'When does one NewsPulse run end?', 'blog-newspulse-02-keep-the-run-together.html',
         'Change a lookback window and check which results still belong to the same request.'),
    ),
    'writing': (
        ('blog-academic-writing-02-sentence-count', 'Why did the sentence count change?', 'blog-academic-writing-02-sentence-count.html',
         'Replay a real checker revision on the same document and trace which sentences it counts.'),
    ),
    'llava-gi': (
        ('blog-llava-gi-02-question-through-inference', 'Did the model get the question?', 'blog-llava-gi-02-question-through-inference.html',
         'Check which question and image actually reach generation before trusting the evaluation row.'),
    ),
    'zebra': (
        ('blog-zebra-02-versioned-triage', 'Verify the edition before changing a guide', 'blog-zebra-02-versioned-triage.html',
         'Compare the same support symptom in two editions and decide which documentation change the evidence supports.'),
        ('blog-zebra-03-rank-the-right-faq', 'Why did the right FAQ rank lower?', 'blog-zebra-03-rank-the-right-faq.html',
         'Trace three saved DataWedge queries and find the regression hidden by a flat top-1 count.'),
    ),
    'cs496': (
        ('blog-cs496-02-audit-the-receipt', 'Audit the answer and its receipt', 'blog-cs496-02-audit-the-receipt.html',
         'Trace a support claim back to the reviewed source and decide which parts of a drafted answer have actually been checked.'),
    ),
}

PROJECT_PATHS = (
    {
        'id': 'rag',
        'catalog_category': 'rag-series',
        'short': 'Document RAG & Lab',
        'label': 'Document Retrieval and the Financial RAG Lab',
        'color': '#002fa7',
        'soft': '#e6edfa',
        'hub_href': 'browser-rag/index.html',
        'summary': 'Ten articles follow document preparation, retrieval, and evaluation across local and distributed runtimes.',
        'chapters': (
            ('01-two-lifecycles', '01 · Two Lifecycles', '01-two-lifecycles.html', 'Separate offline artifact preparation from online per-query verification.'),
            ('02-contracts-before-services', '02 · Service Contracts', '02-contracts-before-services.html', 'Request-ID scoping, timeouts, and REFUSE vs transport outage separation.'),
            ('03-ranking-is-not-confidence', '03 · Retrieval & Hybrid RRF', '03-ranking-is-not-confidence.html', 'Compare dense and lexical candidates, then inspect how rank fusion changes the order.'),
            ('04-preserve-evidence-before-embedding', '04 · UTF-16 Ingestion', '04-preserve-evidence-before-embedding.html', 'Preserve exact UTF-16 character offsets and atomic Markdown/SEC tables.'),
            ('05-generation-is-not-verification', '05 · Generation & Citations', '05-generation-is-not-verification.html', 'Edges-first context ordering and citation-to-chunk verification.'),
            ('06-evaluation-labels-before-scores', '06 · Eval & Batch Ray', '06-evaluation-labels-before-scores.html', 'Choose a retrieval metric, then independently judge whether a draft uses the right source and period.'),
            ('07-operational-receipts', '07 · Browser Ops Lab', '07-operational-receipts.html', 'Dedicated worker ownership, cancellation, and pinned model receipts.'),
            ('08-source-bound-startup', '08 · Source-Bound Startup', '08-source-bound-startup.html', 'Load immutable document snapshots and distinguish disabled vs bad config.'),
            ('09-structured-data-rag', '09 · Structured Data & Tools', '09-structured-data-rag.html', 'Recompute a share from all rows and catch a tool result drawn from the wrong year.'),
            ('10-production-scalability', '10 · Production Scalability', '10-production-scalability.html', 'Calculate the ingestion bottleneck and compare simulated cache effects with an archived serving observation.'),
        ),
    },
    {
        'id': 'weflow',
        'catalog_category': 'agents-mcp',
        'short': 'WeFlow-Harness',
        'label': 'WeFlow-Harness',
        'color': '#c2410c',
        'soft': '#fee8de',
        'hub_href': 'projects/weflow-harness.html',
        'summary': 'Follow scoped context, role-aware retrieval, candidate tool selection, and job handoff.',
        'chapters': (
            ('blog-weflow-harness', 'Ch 01 · Harness boundaries', 'blog-weflow-harness.html', 'Trace the boundary between an adapter, a protected scope, and a durable result.'),
            ('blog-weflow-02-rbac-ledger', 'Ch 02 · Search and context access', 'blog-weflow-02-rbac-ledger.html', 'Trace the lexical role filter and the rules for saving evidence.'),
            ('blog-weflow-03-mcp-pruner-ast', 'Ch 03 · Tool selection and merge checks', 'blog-weflow-03-mcp-pruner-ast.html', 'Inspect a narrowed tool list and a static caller check before merging.'),
            ('blog-weflow-04-production-ops', 'Ch 04 · Who owns the job?', 'blog-weflow-04-production-ops.html', 'Follow a task through reassignment and see which worker can publish its result.'),
            ('blog-weflow-05-evidence-and-completion', 'Ch 05 · Reconcile a delivery', 'blog-weflow-05-evidence-and-completion.html', 'Distinguish a timed-out request from an independently observed event for the same action.'),
            ('blog-weflow-06-durable-draft', 'Ch 06 · Replay a draft', 'blog-weflow-06-durable-draft.html', 'Reopen the draft database and see when the same key returns the original text or hits the queue limit.'),
            ('blog-weflow-07-context-in-a-real-workflow', 'Ch 07 · What can the assistant recall?', 'blog-weflow-07-context-in-a-real-workflow.html', 'Follow a project question from Forge to Grass and compare the evidence available in private and group conversations.'),
            ('blog-weflow-08-qualify-one-record', 'Ch 08 · When a lead-screening batch is empty', 'blog-weflow-08-qualify-one-record.html', 'Follow each company record through the optional model assessment and distinguish a real zero score from a missing result.'),
        ),
    },
    {
        'id': 'strata',
        'catalog_category': 'eval-systems',
        'short': 'Local LLM Systems',
        'label': 'Heterogeneous Local LLM & Strata Cutover',
        'color': '#4a6400',
        'soft': '#f2f8e1',
        'hub_href': 'projects/heterogeneous-systems.html',
        'summary': 'Follow the weight placement, context budget and request queue of a local model service.',
        'chapters': (
            ('blog-strata-01-moe-offload', 'Ch 01 · Strata MoE Offload', 'blog-strata-01-moe-offload.html', 'Distinguish capacity, host-memory pressure and disk reads during generation.'),
            ('blog-strata-02-kv-mtp-262k', 'Ch 02 · Context memory', 'blog-strata-02-kv-mtp-262k.html', 'Calculate attention-cache memory and trace which draft tokens the verifier accepts.'),
            ('qwen-serving-cutover', 'Ch 03 · Dual-Node Cutover', 'qwen-serving-cutover.html', 'Hot-standby cutover, compatibility routing aliases, and strict JSON tool checks.'),
            ('blog-strata-04-request-admission', 'Ch 04 · Test request admission', 'blog-strata-04-request-admission.html', 'Separate a healthy model-list response, a long prompt completing, and a short request getting a slot.'),
            ('blog-strata-05-context-to-generation', 'Ch 05 · Follow the routed answer', 'blog-strata-05-context-to-generation.html', 'Distinguish missing evidence, a generation timeout, and a claim that contradicts the source it cites.'),
            ('blog-strata-06-serving-identity', 'Ch 06 · Which model service did the work?', 'blog-strata-06-serving-identity.html', 'Track per-request usage on the service that actually returned the response, including fallback and missing usage.'),
        ),
    },
    {
        'id': 'agent-continue',
        'catalog_category': 'agents-mcp',
        'short': 'Agent Continue',
        'label': 'Agent Continue v5.9.1 Bridge',
        'color': '#4f46e5',
        'soft': '#eef2ff',
        'hub_href': 'agent-continue.html',
        'summary': 'Follow the extension, Windows bridge, relay, and recovery checks across their separate boundaries.',
        'chapters': (
            ('agent-continue-blog', 'Ch 01 · 4-Layer Derivation', 'agent-continue-blog.html', 'First-principles Windows-Linux bridge keeping private GPU nodes off the internet.'),
            ('blog-ac-02-security-relay', 'Ch 02 · Where permission is checked', 'blog-ac-02-security-relay.html', 'Follow one request from the relay to the local decision.'),
            ('blog-ac-03-l1-l6-recovery', 'Ch 03 · Diagnose the recovery layer', 'blog-ac-03-l1-l6-recovery.html', 'Distinguish process readiness, pairing state, and revocation.'),
            ('blog-ac-04-rollback-evidence', 'Ch 04 · Recover a failed upgrade', 'blog-ac-04-rollback-evidence.html', 'Use a temporary-directory fixture to see which two release pointers a failed upgrade must restore.'),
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
        'summary': 'Trace the local and hosted email tools, draft approval, and account linking.',
        'chapters': (
            ('blog-universal-email-mcp', 'Ch 01 · 9+27 Dual Transport', 'blog-universal-email-mcp.html', 'Unified provider-agnostic email discovery, drafting, and bounded MIME reads.'),
            ('blog-email-02-sha256-approval', 'Ch 02 · Approval follows the draft', 'blog-email-02-sha256-approval.html', 'See why editing an approved draft changes what must be approved.'),
            ('blog-email-03-oauth-cloud-deploy', 'Ch 03 · OAuth and deployment checks', 'blog-email-03-oauth-cloud-deploy.html', 'Trace authorization and separate isolated tests from deployment evidence.'),
        ),
    },
    {
        'id': 'osef',
        'catalog_category': 'multimodal-vision',
        'short': 'OSEF',
        'label': 'OSEF Video Evidence',
        'color': '#7a5f00',
        'soft': '#fbf6e1',
        'hub_href': 'projects/osef-video-evidence.html',
        'summary': 'Read the paper through its original figures and results.',
        'chapters': (
            ('blog-osef-video-evidence', 'Ch 01 · Follow the video evidence', 'blog-osef-video-evidence.html', 'Read two saved predictions and see how the method combines overlapping intervals.'),
            ('blog-osef-02-benchmark-audit', 'Ch 02 · Audit the benchmark', 'blog-osef-02-benchmark-audit.html', 'Recount the paper’s videos and action windows, then inspect why some sources were held out of ranking.'),
        ),
    },
) + tuple(
    {
        'id': pid, 'short': short, 'label': label, 'color': color, 'soft': soft,
        'catalog_category': {
            'llava-gi': 'multimodal-vision',
            'writing': 'agents-mcp',
        }.get(pid, 'eval-systems'),
        'hub_href': href, 'summary': summary,
        'chapters': ((slug, lesson, f'{slug}.html', summary),) + FOLLOW_ON_CHAPTERS.get(pid, ()),
    }
    for pid, label, short, color, soft, href, summary, lesson, slug in INDIVIDUAL_PATHS
)
