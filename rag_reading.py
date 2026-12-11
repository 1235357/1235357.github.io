"""Additive reading aids for the existing RAG notes. No runtime or model work."""
from html import escape

# Order is pedagogical, not the original publication numbering.
BEGINNER_PATH = (
    '01-two-lifecycles', '04-preserve-evidence-before-embedding',
    '03-ranking-is-not-confidence', '05-generation-is-not-verification',
    '06-evaluation-labels-before-scores',
)
CHAPTERS = {
    '01-two-lifecycles': ('Prepare once. Ask again.', 'Architecture',
        'Separate reusable document preparation from the work each new question needs.',
        (('offline-work-creates-a-reusable-representation', 'Document preparation'),
         ('the-actual-request-contract', 'One new question'))),
    '04-preserve-evidence-before-embedding': ('Keep the source attached.', 'Source evidence',
        'Follow a passage back to its page, then check the date, row, and unit around it.',
        (('trace-one-document-through-the-actual-code', 'Follow the source'),
         ('walk-one-chunk-back-to-the-source', 'Inspect a chunk'))),
    '03-ranking-is-not-confidence': ('Read a ranking carefully.', 'Retrieval',
        'Work through a similarity score and identify what it cannot tell you about an answer.',
        (('first-understand-the-exact-calculation', 'Calculate a score'),
         ('top-k-is-a-ranking-budget-not-a-quality-guarantee', 'Understand Top K'))),
    '05-generation-is-not-verification': ('Inspect the answer draft.', 'Generation',
        'Trace evidence into a prompt and distinguish output checks from factual support.',
        (('read-the-prompt-as-a-contract-proposal', 'Read the prompt'),
         ('understand-what-the-validator-actually-rejects', 'Check the output'))),
    '06-evaluation-labels-before-scores': ('Decide what counts as correct.', 'Evaluation',
        'Choose what to judge before computing a metric, then check the financial claim against its source.',
        (('work-a-retrieval-metric-by-hand', 'Work a small example'),
         ('a-financial-rubric-that-a-reviewer-can-actually-use', 'Check the claim'))),
    '07-operational-receipts': ('Follow a browser operation.', 'Browser lab',
        'Inspect what each operation produced, who owns it, and what happens when the question changes.',
        (('the-readers-browser-owns-the-work', 'Find the responsibilities'),
         ('a-public-model-run-with-its-evidence-preserved', 'Read a dated run'))),
    '02-contracts-before-services': ('Read the service contract.', 'Python integration',
        'Follow a request through validation, retrieval, and the response a caller can interpret.',
        (('follow-one-http-request', 'Trace a request'),
         ('failure-is-part-of-the-interface', 'Interpret failures'))),
    '08-source-bound-startup': ('Start with explicit sources.', 'Python integration',
        'Follow the prepared inputs and checks that determine what a running service can serve.',
        (('decide-what-the-service-will-serve', 'Choose the inputs'),
         ('leaving-a-feature-off-differs-from-configuring-it-incorrectly', 'Check the configuration'))),
    '09-structured-data-rag': ('Integrate structured tables and tools.', 'Structured data & tools',
        'Separate unstructured semantic lookup from deterministic SQL/table execution and numeric synthesis.',
        (('the-limits-of-unstructured-chunk-similarity', 'Unstructured limits'),
         ('deterministic-table-and-sql-tool-paths', 'Tool & SQL paths'))),
    '10-production-scalability': ('Scale ingestion, prefix caching, and multi-level caches.', 'Production scalability',
        'Split CPU preprocessing from GPU embedding actors, align prompts for KV prefix caching, and guard semantic cache keys.',
        (('heterogeneous-cpu-gpu-ingestion-pipelines', 'CPU/GPU ingestion'),
         ('prefix-caching-and-multi-level-cache-design', 'Prefix & multi-level caching'))),
}

DOCS_TREE_GROUPS = (
    ('Overview & Labs', (
        ('RAG Field Guide', 'browser-rag/index.html', 'rag-guide'),
        ('Jupyter RAG Notebook', 'browser-rag/notebook.html', 'rag-notebook'),
        ('WebGPU PDF Lab', 'browser-rag/inspector.html', 'rag-lab'),
    )),
    ('Chapters 01–05 · Core Pipeline', (
        ('01 · Two Lifecycles', '01-two-lifecycles.html', '01-two-lifecycles'),
        ('02 · Service Contracts', '02-contracts-before-services.html', '02-contracts-before-services'),
        ('03 · Retrieval & Hybrid Search', '03-ranking-is-not-confidence.html', '03-ranking-is-not-confidence'),
        ('04 · Data Ingestion & Chunking', '04-preserve-evidence-before-embedding.html', '04-preserve-evidence-before-embedding'),
        ('05 · Generation & Citations', '05-generation-is-not-verification.html', '05-generation-is-not-verification'),
    )),
    ('Chapters 06–10 · Eval & Scale', (
        ('06 · Evaluation & Batch Ray', '06-evaluation-labels-before-scores.html', '06-evaluation-labels-before-scores'),
        ('07 · Browser Operational Lab', '07-operational-receipts.html', '07-operational-receipts'),
        ('08 · Source-Bound Startup', '08-source-bound-startup.html', '08-source-bound-startup'),
        ('09 · Structured Data & Tools', '09-structured-data-rag.html', '09-structured-data-rag'),
        ('10 · Production Scalability', '10-production-scalability.html', '10-production-scalability'),
    )),
)

EXAMPLE_THREADS = {
    '01-two-lifecycles': ('Prepare the report once; a question about the other year needs its own query computation.', 'Reusable passages do not supply a permanently correct answer.'),
    '04-preserve-evidence-before-embedding': ('Extract the table and keep the 240 value connected to its row, date, unit, and source page.', 'A retained number alone does not preserve the table relationship.'),
    '03-ranking-is-not-confidence': ('Compare a question with prepared passage representations to obtain ranked candidates.', 'A high similarity score is not a probability that the period and amount are correct.'),
    '05-generation-is-not-verification': ('Assemble the question and selected evidence into a prompt for an answer draft.', 'A valid citation can identify evidence without proving that the draft uses the right year.'),
    '06-evaluation-labels-before-scores': ('Compare the draft with the source row, period, and unit, then record the judgment.', 'This exposed teaching example cannot establish accuracy on unseen financial questions.'),
}

READING_META = {
    '01-two-lifecycles': {
        'read_time': '9 min read',
        'prereq': ('browser-rag/index.html', 'RAG Field Guide'),
        'notebook': ('browser-rag/notebook.html#cell-corpus', 'Open In [1] Corpus Explorer'),
        'takeaways': (
            'Split offline ingestion and embedding from online query retrieval and generation.',
            'Freeze SHA-256 document IDs and cache weights so follow-up questions reuse artifacts.',
            'Recognize when RAG wins cleanly over fine-tuning or brute-force long context.',
        ),
    },
    '02-contracts-before-services': {
        'read_time': '8 min read',
        'prereq': ('10-production-scalability.html', 'Ch 10 · Production Scalability'),
        'notebook': ('browser-rag/notebook.html#cell-retrieval', 'Open In [4] Query Pipeline'),
        'takeaways': (
            'Bind every HTTP request to explicit validation, timeouts, and request-ID scoping.',
            'Distinguish semantic abstentions (REFUSE) from transport or runtime outages.',
            'Never hide missing upstream dependencies behind fabricated fallback prose.',
        ),
    },
    '03-ranking-is-not-confidence': {
        'read_time': '10 min read',
        'prereq': ('04-preserve-evidence-before-embedding.html', 'Ch 04 · Ingestion & Spans'),
        'notebook': ('browser-rag/notebook.html#cell-retrieval', 'Open In [4] Hybrid Retrieval'),
        'takeaways': (
            'Apply metadata filters before Top-K scoring so decoy fiscal years never outrank targets.',
            'Combine query transformation (rewrite/HyDE), BM25 + dense RRF, and cross-encoder reranking.',
            'Never equate high cosine similarity rank with factual answer certainty.',
        ),
    },
    '04-preserve-evidence-before-embedding': {
        'read_time': '9 min read',
        'prereq': ('01-two-lifecycles.html', 'Ch 01 · Two Lifecycles'),
        'notebook': ('browser-rag/notebook.html#cell-chunking', 'Open In [2] UTF-16 Chunking'),
        'takeaways': (
            'Preserve UTF-16 source spans and disable destructive normalization during PDF parse.',
            'Keep Markdown/SEC table headers bound inside atomic chunks instead of slicing rows in half.',
            'Pair small child retrieval chunks with rich parent/contextual metadata headers.',
        ),
    },
    '05-generation-is-not-verification': {
        'read_time': '10 min read',
        'prereq': ('03-ranking-is-not-confidence.html', 'Ch 03 · Retrieval & Rerank'),
        'notebook': ('browser-rag/notebook.html#cell-context', 'Open In [5] Context U-Curve'),
        'takeaways': (
            'Reorder selected chunks edges-first ([E1, E3, E5, E4, E2]) to counter lost-in-the-middle drops.',
            'Treat strict schema JSON + citation IDs as claim locators, never truth verification.',
            'Run grounded self-checks before exposing generated drafts to downstream readers.',
        ),
    },
    '06-evaluation-labels-before-scores': {
        'read_time': '11 min read',
        'prereq': ('05-generation-is-not-verification.html', 'Ch 05 · Generation & Citations'),
        'notebook': ('browser-rag/notebook.html#cell-eval', 'Open In [8] RAG Eval & Quiz'),
        'takeaways': (
            'Evaluate Retriever (Context Relevance/Recall/NDCG) independently of Generator faithfulness.',
            'Score across the RAG Triad (20 eval cases) and isolate 4 failure buckets [A..D] before tuning prompts.',
            'Run offline batch judges in Ray Data pipelines rather than blocking online requests.',
        ),
    },
    '07-operational-receipts': {
        'read_time': '9 min read',
        'prereq': ('02-contracts-before-services.html', 'Ch 02 · Service Contracts'),
        'notebook': ('browser-rag/notebook.html#cell-vectors', 'Open In [3] Vector Inspector'),
        'takeaways': (
            'Execute parsing, chunking, and WebGPU embeddings locally inside dedicated browser workers.',
            'Keep asynchronous job ownership and cancellation scoped cleanly to single UI actions.',
            'Pin exact runtime/model bytes and inspect every failure boundary on the device.',
        ),
    },
    '08-source-bound-startup': {
        'read_time': '7 min read',
        'prereq': ('07-operational-receipts.html', 'Ch 07 · Browser Operational Lab'),
        'notebook': ('browser-rag/notebook.html#cell-corpus', 'Open In [1] Corpus Snapshot'),
        'takeaways': (
            'Make startup load immutable, explicitly scoped document snapshots before serving traffic.',
            'Differentiate disabled optional features cleanly from misconfigured runtime states.',
            'Keep fiscal period keys and structured statement cells explicit at initialization time.',
        ),
    },
    '09-structured-data-rag': {
        'read_time': '7 min read',
        'prereq': ('06-evaluation-labels-before-scores.html', 'Ch 06 · Evaluation & Batch Ray'),
        'notebook': ('browser-rag/notebook.html#cell-structured', 'Open In [6] SQL & Table Tool'),
        'takeaways': (
            'Route exact arithmetic, sums, shares, and joins to sandboxed SQL/table tools instead of prose chunks.',
            'Serialize rows with typed metadata filters so dense/BM25 lookups respect fiscal periods.',
            'Enforce read-only SQL schemas, query timeouts, and unit consistency before returning numbers.',
        ),
    },
    '10-production-scalability': {
        'read_time': '8 min read',
        'prereq': ('09-structured-data-rag.html', 'Ch 09 · Structured Data & Tools'),
        'notebook': ('browser-rag/notebook.html#cell-eval', 'Open In [8] Ray Scaling Calc'),
        'takeaways': (
            'Separate CPU PDF parsing workers from stateful GPU embedding actors via Ray Data.',
            'Decouple embedding inference from Vector DB indexing using immutable Parquet checkpoints.',
            'Place static prompt prefixes first with PrefixCacheAffinityRouter and qualifier-keyed caches.',
        ),
    },
}


PROJECT_BLOG_LINKS = (
    ('WeFlow-Harness · Ch 01: 8-Stage Harness', 'blog-weflow-harness.html', 'blog-weflow-harness'),
    ('WeFlow-Harness · Ch 02: SQL RBAC & Ledger', 'blog-weflow-02-rbac-ledger.html', 'blog-weflow-02-rbac-ledger'),
    ('WeFlow-Harness · Ch 03: 34→11 Pruner & AST', 'blog-weflow-03-mcp-pruner-ast.html', 'blog-weflow-03-mcp-pruner-ast'),
    ('WeFlow-Harness · Ch 04: WAL & Staging Ops', 'blog-weflow-04-production-ops.html', 'blog-weflow-04-production-ops'),
    ('Strata LLM · Ch 01: 24GB+250GB MoE Offload', 'blog-strata-01-moe-offload.html', 'blog-strata-01-moe-offload'),
    ('Strata LLM · Ch 02: 262K KV & 4-Tok MTP', 'blog-strata-02-kv-mtp-262k.html', 'blog-strata-02-kv-mtp-262k'),
    ('Strata LLM · Ch 03: Dual-Node Cutover', 'qwen-serving-cutover.html', 'qwen-serving-cutover'),
    ('Agent Continue · Ch 01: 4-Layer Bridge', 'agent-continue-blog.html', 'agent-continue-blog'),
    ('Agent Continue · Ch 02: MV3 & 26-Tool Gate', 'blog-ac-02-security-relay.html', 'blog-ac-02-security-relay'),
    ('Agent Continue · Ch 03: L1–L6 Recovery', 'blog-ac-03-l1-l6-recovery.html', 'blog-ac-03-l1-l6-recovery'),
    ('Email MCP · Ch 01: 9+27 Dual Transport', 'blog-universal-email-mcp.html', 'blog-universal-email-mcp'),
    ('Email MCP · Ch 02: SHA-256 Tamper Gate', 'blog-email-02-sha256-approval.html', 'blog-email-02-sha256-approval'),
    ('Email MCP · Ch 03: OAuth 2.1 & Cloud CI', 'blog-email-03-oauth-cloud-deploy.html', 'blog-email-03-oauth-cloud-deploy'),
    ('OSEF Video Evidence', 'blog-osef-video-evidence.html', 'blog-osef-video-evidence'),
    ('LLaVA-GI Medical VQA', 'blog-llava-gi.html', 'blog-llava-gi'),
    ('Forge × Zebra TechDocs', 'blog-zebra-techdocs.html', 'blog-zebra-techdocs'),
    ('CS 496 Evidence Agent', 'blog-cs496-evidence-agent.html', 'blog-cs496-evidence-agent'),
    ('DebateEngine v0.2.0', 'blog-debate-engine.html', 'blog-debate-engine'),
    ('ReviewReceipt (/blind)', 'blog-reviewreceipt-blind.html', 'blog-reviewreceipt-blind'),
    ('NewsPulse CS 310 Pipeline', 'blog-newspulse-cs310.html', 'blog-newspulse-cs310'),
    ('Academic Writing Skill', 'blog-academic-writing-skill.html', 'blog-academic-writing-skill'),
)

PILLAR_TREE = (
    ('rag', 'Full-Spectrum RAG', '#002fa7', (
        ('RAG Field Guide', 'browser-rag/index.html', 'rag-guide'),
        ('Jupyter RAG Notebook', 'browser-rag/notebook.html', 'rag-notebook'),
        ('WebGPU PDF Lab', 'browser-rag/inspector.html', 'rag-lab'),
        ('01 · Two Lifecycles', '01-two-lifecycles.html', '01-two-lifecycles'),
        ('02 · Service Contracts', '02-contracts-before-services.html', '02-contracts-before-services'),
        ('03 · Retrieval & Hybrid RRF', '03-ranking-is-not-confidence.html', '03-ranking-is-not-confidence'),
        ('04 · Data Ingestion & UTF-16', '04-preserve-evidence-before-embedding.html', '04-preserve-evidence-before-embedding'),
        ('05 · Generation & Citations', '05-generation-is-not-verification.html', '05-generation-is-not-verification'),
        ('06 · Evaluation & Batch Ray', '06-evaluation-labels-before-scores.html', '06-evaluation-labels-before-scores'),
        ('07 · Browser Operational Lab', '07-operational-receipts.html', '07-operational-receipts'),
        ('08 · Source-Bound Startup', '08-source-bound-startup.html', '08-source-bound-startup'),
        ('09 · Structured Data & SQL', '09-structured-data-rag.html', '09-structured-data-rag'),
        ('10 · Production Scalability', '10-production-scalability.html', '10-production-scalability'),
    )),
    ('weflow', 'WeFlow-Harness v6.5.0', '#c2410c', (
        ('Ch 01 · 8-Stage Harness', 'blog-weflow-harness.html', 'blog-weflow-harness'),
        ('Ch 02 · SQL RBAC & Ledger', 'blog-weflow-02-rbac-ledger.html', 'blog-weflow-02-rbac-ledger'),
        ('Ch 03 · 34→11 Pruner & AST', 'blog-weflow-03-mcp-pruner-ast.html', 'blog-weflow-03-mcp-pruner-ast'),
        ('Ch 04 · WAL & Staging Swap', 'blog-weflow-04-production-ops.html', 'blog-weflow-04-production-ops'),
    )),
    ('strata', 'Heterogeneous LLM & Strata Cutover', '#4a6400', (
        ('Ch 01 · Strata MoE Offload', 'blog-strata-01-moe-offload.html', 'blog-strata-01-moe-offload'),
        ('Ch 02 · 262K KV & 4-Tok MTP', 'blog-strata-02-kv-mtp-262k.html', 'blog-strata-02-kv-mtp-262k'),
        ('Ch 03 · Dual-Node Cutover', 'qwen-serving-cutover.html', 'qwen-serving-cutover'),
    )),
    ('agent-continue', 'Agent Continue v5.9.1', '#4f46e5', (
        ('Ch 01 · 4-Layer Derivation', 'agent-continue-blog.html', 'agent-continue-blog'),
        ('Ch 02 · MV3 & 26-Tool Gate', 'blog-ac-02-security-relay.html', 'blog-ac-02-security-relay'),
        ('Ch 03 · L1–L6 Recovery', 'blog-ac-03-l1-l6-recovery.html', 'blog-ac-03-l1-l6-recovery'),
    )),
    ('email-mcp', 'Universal Email MCP', '#0e6b82', (
        ('Ch 01 · 9+27 Dual Transport', 'blog-universal-email-mcp.html', 'blog-universal-email-mcp'),
        ('Ch 02 · SHA-256 Tamper Gate', 'blog-email-02-sha256-approval.html', 'blog-email-02-sha256-approval'),
        ('Ch 03 · OAuth 2.1 & Cloud CI', 'blog-email-03-oauth-cloud-deploy.html', 'blog-email-03-oauth-cloud-deploy'),
    )),
    ('research', 'Vision & Evaluation Research', '#7a5f00', (
        ('OSEF Video Evidence', 'blog-osef-video-evidence.html', 'blog-osef-video-evidence'),
        ('LLaVA-GI Medical VQA', 'blog-llava-gi.html', 'blog-llava-gi'),
        ('Forge × Zebra TechDocs', 'blog-zebra-techdocs.html', 'blog-zebra-techdocs'),
        ('CS 496 Evidence Agent', 'blog-cs496-evidence-agent.html', 'blog-cs496-evidence-agent'),
        ('DebateEngine v0.2.0', 'blog-debate-engine.html', 'blog-debate-engine'),
        ('ReviewReceipt (/blind)', 'blog-reviewreceipt-blind.html', 'blog-reviewreceipt-blind'),
        ('NewsPulse CS 310 Pipeline', 'blog-newspulse-cs310.html', 'blog-newspulse-cs310'),
        ('Academic Writing Skill', 'blog-academic-writing-skill.html', 'blog-academic-writing-skill'),
    )),
)

PROJECT_BLOG_META = {
    'qwen-serving-cutover': {
        'kicker': 'LOCAL SERVING · INFERENCE & TOOL CALLS',
        'read_time': '9 min read',
        'prereq': ('projects/heterogeneous-systems.html', 'Heterogeneous Systems Brief'),
        'brief': ('projects/qwen-tool-call-controller.html', 'Qwen Tool-Call Case Study'),
        'goal': 'Compare single-GPU + DDR5 MoE serving cutover telemetry, compatibility routing aliases, and strict JSON tool-call envelope validation.',
        'takeaways': (
            'Keep cold fallback standby slots separate from primary throughput probes and measure real tokens/sec cutovers.',
            'Enforce compatibility routing aliases cleanly so downstream OpenAI-style callers require zero hard-coded model rewrites.',
            'Validate deterministic schema JSON tool calls separately from raw prose generation before committing actions.',
        ),
    },
    'agent-continue-blog': {
        'kicker': 'AGENTIC RUNTIME · 5-STAGE DEEP DIVE',
        'read_time': '11 min read',
        'prereq': ('agent-continue.html', 'Agent Continue v5.9.1 Showcase'),
        'brief': ('projects/agent-continue.html', 'Open Project Brief'),
        'goal': 'Trace how an MV3 browser scheduler and 6-layer (L1–L6) diagnostic bridge enforce 18 core + 8 toggleable tools, Workers OAuth defaults, and bounded /ext/self-test verification.',
        'takeaways': (
            'Isolate L1–L6 failures cleanly via /readyz vs /ext/status probes and bounded <5s POST /ext/self-test round-trips.',
            'Enforce identical Kill Switch, Computer Use toggle (18 core + 8 UIA = 26 tools), and gem-banner paired consent gates.',
            'Default remote relays to persistent cloudflare-worker URLs while flagging 198.18.0.0/15 TUN Fake-IP proxy drops.',
        ),
    },
    'blog-weflow-harness': {
        'kicker': 'MULTI-AGENT RUNTIME · FAIL-CLOSED RAG',
        'read_time': '10 min read',
        'prereq': ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
        'brief': ('https://1235357.github.io/weflow-harness/', 'Launch Live 5-Stage Lab'),
        'goal': 'Enforce SQL-level 4-tier RBAC pre-filtering, symmetric scope ledgers, RoleToolPruner, and AST cross-file merge gates.',
        'takeaways': (
            'Apply ALLOWED_DOMAINS_BY_ROLE inside SQL WHERE predicates before BM25/Dense RRF scoring so unauthorized existence never leaks.',
            'Guard desktop edge automation behind symmetric two-way allowlists and PEP 562 lazy imports (< 85 modules).',
            'Enforce monotonic PROVENANCE_RANK precedence and AST cross-file import checks before accepting multi-agent diffs.',
        ),
    },
    'blog-osef-video-evidence': {
        'kicker': 'FIRST-AUTHOR RESEARCH · VIDEO PLANNING',
        'read_time': '9 min read',
        'prereq': ('projects/osef-video-evidence.html', 'OSEF (arXiv v3) Brief'),
        'brief': ('https://arxiv.org/abs/2607.29401v3', 'Read arXiv:2607.29401v3'),
        'goal': 'Condition ordered action-sequence planning on candidate video intervals and pool compatible overlapping spans without retraining.',
        'takeaways': (
            'Condition complete action plans on each candidate video interval rather than collapsing multiple spans upfront.',
            'Pool compatible probability mass across overlapping same-video spans for +2.40 to +6.79 pp joint success on matched dev runs.',
            'Audit strict single-reference temporal sensitivity: NIV shifts +2.40 pp (16-bin) vs. -3.10 pp (original endpoints).',
        ),
    },
    'blog-zebra-techdocs': {
        'kicker': 'PRACTICUM DELIVERY · DOC EVALUATION',
        'read_time': '9 min read',
        'prereq': ('projects/zebra-techdocs.html', 'Forge × Zebra Brief'),
        'brief': ('https://zebra-techdocs-practicum.vercel.app/', 'Open 4-Tab Live Portal'),
        'goal': 'Separate retrospective developer forum pattern checks from live source-pinned documentation findings without synthetic leaderboards.',
        'takeaways': (
            'Keep retrospective diagnostic cases (54 forum issues) clearly distinct from human-verified live findings (9 TechDocs findings).',
            'Pin captured vendor pages with timestamps and SHA-256 digests so vendor doc updates never obscure verification.',
            'Withhold synthetic cross-model percentages where comparative ground-truth adjudication remains intentionally out of scope.',
        ),
    },
    'blog-cs496-evidence-agent': {
        'kicker': 'COURSE RESEARCH · VERSION-AWARE RAG',
        'read_time': '8 min read',
        'prereq': ('projects/cs496-support-evidence-gate.html', 'CS 496 Brief'),
        'brief': ('https://github.com/1235357/cs496-evidence-agent', 'Inspect GitHub Repo'),
        'goal': 'Block cross-version hardware and SDK hallucinations deterministically before any language model prompt is assembled.',
        'takeaways': (
            'Evaluate typed product, OS, and hardware preconditions cleanly before semantic ranking or synthesis.',
            'Separate missing prerequisites (clarify) from violated prerequisites (fail-closed refusal prior to LLM inference).',
            'Emit exclusive audit bundles with explicit network_called=False and human review gating.',
        ),
    },
    'blog-debate-engine': {
        'kicker': 'EVALUATION SYSTEMS · STRUCTURED CRITIQUE',
        'read_time': '8 min read',
        'prereq': ('projects/debate-engine.html', 'DebateEngine Brief'),
        'brief': ('https://1235357.github.io/debate-engine/', 'Open Live Demo'),
        'goal': 'Prevent multi-agent sycophancy using Pydantic v2 typed claims, Devil’s Advocate rotation, minority preservation, and CI SARIF.',
        'takeaways': (
            'Enforce Pydantic v2 schema contracts on every round so risk claims stay bound to file paths and evidence.',
            'Rotate an explicit Devil’s Advocate role across rounds and preserve dissenting critiques alongside judge synthesis.',
            'Export high-severity findings directly as GitHub Code Scanning SARIF artifacts.',
        ),
    },
    'blog-reviewreceipt-blind': {
        'kicker': 'HUMAN–AI REVIEW · BLIND ADJUDICATION',
        'read_time': '7 min read',
        'prereq': ('projects/debate-engine.html#reviewreceipt-blind', 'ReviewReceipt Overview'),
        'brief': ('https://scopecheck-zye.app.space/', 'Open /blind Web App'),
        'goal': 'Eliminate position and brand-identity bias in model output evaluations using per-rater order masking and locked ballot receipts.',
        'takeaways': (
            'Assign strictly complementary presentation permutations (order1 !== order2) per human reviewer in /blind rooms.',
            'Withhold model identity until both independent ballots lock so brand priors never sway tie/win verdicts.',
            'Canonicalize ballots back to true candidates inside tamper-evident JSON receipts.',
        ),
    },
    'blog-llava-gi': {
        'kicker': 'MULTIMODAL RESEARCH · MEDICAL VQA',
        'read_time': '8 min read',
        'prereq': ('projects/llava-gi.html', 'LLaVA-GI Brief'),
        'brief': ('https://github.com/Lareina2441/LLaVA-GI', 'View Team Training Code'),
        'goal': 'Adapt LLaVA-13B to gastrointestinal visual question answering using LoRA adapters on Kvasir-VQA within strict non-clinical bounds.',
        'takeaways': (
            'Pair Kvasir-VQA frames with curated question-answer formatting before running low-rank adapter updates.',
            'Evaluate generated answers alongside ROUGE-1 recall and CIDEr to detect template drift vs. visual grounding.',
            'Maintain strict non-clinical research scope while crediting collaborator Lareina2441 public model releases.',
        ),
    },
    'blog-universal-email-mcp': {
        'kicker': 'MCP INFRASTRUCTURE · TOOL ROUTING',
        'read_time': '7 min read',
        'prereq': ('agent-continue.html', 'MCP Ecosystem Overview'),
        'brief': ('https://github.com/Spartina-Technology/universal-email-mcp', 'Inspect GitHub Repo'),
        'goal': 'Standardize agent email discovery, drafting, and confirmation fences across Gmail and IMAP/SMTP backends behind MCP.',
        'takeaways': (
            'Normalize read, search, draft, and send semantics into one provider-agnostic MCP schema.',
            'Separate idempotent read/draft operations from high-impact outbound dispatch requiring human review.',
            'Enforce bounded snippet windows and explicit MIME attachment inspection boundaries.',
        ),
    },
    'blog-newspulse-cs310': {
        'kicker': 'SERVERLESS SYSTEMS · WALK-FORWARD EVAL',
        'read_time': '8 min read',
        'prereq': ('projects/newspulse-cs310.html', 'NewsPulse Brief'),
        'brief': ('https://github.com/1235357/newspulse-cs310-demo', 'Open Public Demo Repo'),
        'goal': 'Separate sentiment, correlation, and signal operations across a 3-stage AWS Lambda pipeline guarded by strict walk-forward time bounds.',
        'takeaways': (
            'Fit backtest mappings strictly on prior observations and exclude same-day leakage at prediction time.',
            'Expose explicit synthetic vs. caller-supplied API modes in a zero-dependency frontend inspector.',
            'Validate intermediate JSON contracts across CLI stages against always-up comparison baselines.',
        ),
    },
    'blog-academic-writing-skill': {
        'kicker': 'AGENT SKILLS · DIAGNOSTIC RUBRICS',
        'read_time': '7 min read',
        'prereq': ('blog.html#track-systems', 'Systems & Tools Hub'),
        'brief': ('https://github.com/1235357/research-english-academic-paper-writing-guide', 'View Skill v4.7.5'),
        'goal': 'Turn a 13-lecture research writing curriculum into zero-dependency Python diagnostics and venue-aware editing workflows.',
        'takeaways': (
            'Run zero-dependency Python scripts to surface vague claim verbs, passive hedge clusters, and title imbalance.',
            'Separate claim-evidence verification from stylistic polishing so revisions never invent benchmark numbers.',
            'Package repeatable editing rubrics cleanly as a versioned v4.7.5 Agent Skill.',
        ),
    },
    'blog-weflow-02-rbac-ledger': {
        'kicker': 'WEFLOW-HARNESS · CHAPTER 02 · RBAC & LEDGER',
        'read_time': '9 min read',
        'prereq': ('blog-weflow-harness.html', 'Ch 01 · 8-Stage Harness'),
        'brief': ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
        'goal': 'Enforce 4-tier SQL WHERE domain pre-filtering before BM25/Dense RRF scoring and preserve exact 4-scope context ledgers.',
        'takeaways': (
            'Push role-domain allowlists into SQLite WHERE clauses before scoring so unauthorized rows never leak existence.',
            'Enforce monotonic PROVENANCE_RANK precedence (user_fact > verified > ai_candidate) across merges.',
            'Separate 4 context scopes cleanly so long-running agent threads never silently overwrite verified facts.',
        ),
    },
    'blog-weflow-03-mcp-pruner-ast': {
        'kicker': 'WEFLOW-HARNESS · CHAPTER 03 · PRUNER & AST',
        'read_time': '9 min read',
        'prereq': ('blog-weflow-02-rbac-ledger.html', 'Ch 02 · SQL RBAC & Ledger'),
        'brief': ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
        'goal': 'Compact 34 MCP tools down to 11 role-scoped schemas for KV prefix stability, paired with AST cross-file merge gates.',
        'takeaways': (
            'Prune unused tool definitions per role to cut prompt-token overhead and stabilize KV prefix-cache hit rates.',
            'Validate cross-file Python/JS symbol imports via AST before accepting multi-agent diffs.',
            'Keep deterministic SOP/RSI health loops at 0-token overhead when no intervention is required.',
        ),
    },
    'blog-weflow-04-production-ops': {
        'kicker': 'WEFLOW-HARNESS · CHAPTER 04 · PRODUCTION OPS',
        'read_time': '9 min read',
        'prereq': ('blog-weflow-03-mcp-pruner-ast.html', 'Ch 03 · 34→11 Pruner & AST'),
        'brief': ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
        'goal': 'Eliminate split-brain task claims, broken live Next.js builds, and silent OOM stalls with WAL leases and staging swaps.',
        'takeaways': (
            'Use SQLite WAL single-lease atomic claims to prevent duplicate worker dispatch under contention.',
            'Build Next.js artifacts into an isolated staging directory and atomically swap only after health checks pass.',
            'Pair memory watermarks with dual-timer watchdog guards so stalled workers release leases cleanly.',
        ),
    },
    'blog-strata-01-moe-offload': {
        'kicker': 'HETEROGENEOUS LLM · CHAPTER 01 · STRATA MOE',
        'read_time': '10 min read',
        'prereq': ('projects/heterogeneous-systems.html', 'Heterogeneous Systems Brief'),
        'brief': ('qwen-serving-cutover.html', 'Ch 03 · Dual-Node Cutover'),
        'goal': 'Trace how Strata pins hot MoE experts inside 24 GB VRAM while streaming cold experts from 250 GB DDR5 at 228.6 vs 69.1 tok/s.',
        'takeaways': (
            'Budget active experts, attention weights, and KV residency inside 24,564 MiB VRAM without OOM thrashing.',
            'Quantify PCIe cold-expert transfer latency and why expert-cache locality dominates single-GPU MoE throughput.',
            'Compare real measured decode throughput across Strata and llama.cpp under identical prompt workloads.',
        ),
    },
    'blog-strata-02-kv-mtp-262k': {
        'kicker': 'HETEROGENEOUS LLM · CHAPTER 02 · 262K KV & MTP',
        'read_time': '10 min read',
        'prereq': ('blog-strata-01-moe-offload.html', 'Ch 01 · Strata MoE Offload'),
        'brief': ('qwen-serving-cutover.html', 'Ch 03 · Dual-Node Cutover'),
        'goal': 'Budget 262K context windows using Gated DeltaNet, INT8 KV residency, a 32 GiB DDR5 prefix cache, and 4-token MTP.',
        'takeaways': (
            'Halve KV footprint via INT8 quantization while retaining 32 GiB DDR5 prefix blocks for rapid TTFT reuse.',
            'Model how 4-token Multi-Token Prediction (MTP) acceptance rates multiply effective decode speed.',
            'Recognize exact memory cliffs where context growth forces KV eviction or cold-expert spillover.',
        ),
    },
    'blog-ac-02-security-relay': {
        'kicker': 'AGENT CONTINUE · CHAPTER 02 · SECURITY RELAY',
        'read_time': '9 min read',
        'prereq': ('agent-continue-blog.html', 'Ch 01 · 4-Layer Derivation'),
        'brief': ('agent-continue.html', 'Agent Continue v5.9.1 Showcase'),
        'goal': 'Enforce paired-button Gemini consent guards and unified 26-tool (18+8) mcp-security parity across Workers OAuth 2.1 and Tunnel stdio.',
        'takeaways': (
            'Require visible paired Deny+Allow siblings inside gem-banner confirmation cards before dispatching consent.',
            'Enforce identical Kill Switch, Computer Use toggle, and fail-closed policy parsing across HTTP and stdio.',
            'Detect 198.18.0.0/15 TUN Fake-IP interception and Cloudflare Error 1033 before blaming local MCP.',
        ),
    },
    'blog-ac-03-l1-l6-recovery': {
        'kicker': 'AGENT CONTINUE · CHAPTER 03 · L1–L6 RECOVERY',
        'read_time': '9 min read',
        'prereq': ('blog-ac-02-security-relay.html', 'Ch 02 · MV3 & 26-Tool Gate'),
        'brief': ('agent-continue.html', 'Agent Continue v5.9.1 Showcase'),
        'goal': 'Replace blind reinstalls with an L1–L6 reboot recovery ladder, <5s POST /ext/self-test verification, and clean revocation.',
        'takeaways': (
            'Distinguish /readyz 200 from /ext/status 401/403 so expired pairing triggers a targeted re-pair instead of reinstall.',
            'Run bounded <5s /ext/self-test probes verifying 401 unauth, 404 unknown session, 423 pause, and live echo.',
            'Audit token revocation and DPAPI secret cleanup across Windows logon and Scheduled Task restarts.',
        ),
    },
    'blog-email-02-sha256-approval': {
        'kicker': 'UNIVERSAL EMAIL MCP · CHAPTER 02 · TAMPER GATE',
        'read_time': '8 min read',
        'prereq': ('blog-universal-email-mcp.html', 'Ch 01 · 9+27 Dual Transport'),
        'brief': ('https://github.com/Spartina-Technology/universal-email-mcp', 'Inspect GitHub Repo'),
        'goal': 'Stop prompt-injected email exfiltration with a 3-gate out-of-band approval flow and single-use SHA-256 draft binding.',
        'takeaways': (
            'Bind every approved send token to SHA-256(to | subject | body) so a 1-byte mutation fails closed with 403.',
            'Keep draft creation idempotent while requiring out-of-band human confirmation before outbound dispatch.',
            'Invalidate single-use approval tokens immediately upon send or expiry to prevent replay.',
        ),
    },
    'blog-email-03-oauth-cloud-deploy': {
        'kicker': 'UNIVERSAL EMAIL MCP · CHAPTER 03 · OAUTH & CI',
        'read_time': '8 min read',
        'prereq': ('blog-email-02-sha256-approval.html', 'Ch 02 · SHA-256 Tamper Gate'),
        'brief': ('https://github.com/Spartina-Technology/universal-email-mcp', 'Inspect GitHub Repo'),
        'goal': 'Deploy 27 cloud Streamable HTTP MCP tools behind OAuth 2.1 PKCE S256, isolated preview/prod Postgres, and 323/323 Vitest CI.',
        'takeaways': (
            'Enforce OAuth 2.1 PKCE S256 and per-tenant token isolation across cloud Streamable HTTP sessions.',
            'Separate preview and production Postgres schemas cleanly so integration tests never touch live mailboxes.',
            'Gate every deployment on 323/323 deterministic Vitest contract tests covering auth, drafts, and MIME bounds.',
        ),
    },
}


def project_blog_aids(slug, *, available_blog_pages=None):
    """Return TL;DR header card + footer return links for project deep-dive blogs."""
    meta = PROJECT_BLOG_META.get(slug)
    if not meta:
        return '', ''
    prereq = meta['prereq']
    brief = meta['brief']
    takeaways = ''.join(f'<li>{escape(item)}</li>' for item in meta['takeaways'])
    opening = (
        '<section class="chapter-guide" aria-label="Reading guide">'
        '<div class="chapter-guide-meta">'
        f'<p class="reading-kicker">{escape(meta["kicker"])}</p>'
        f'<span class="reading-time-badge">{escape(meta["read_time"])}</span>'
        f'<span class="chapter-prereq">Context: <a href="{escape(prereq[0], quote=True)}">{escape(prereq[1])}</a></span>'
        '</div>'
        f'<p>{escape(meta["goal"])}</p>'
        f'<ul class="chapter-tldr-list">{takeaways}</ul>'
        '<nav aria-label="Project quick links">'
        f'<span>Deep Dive</span><a href="{escape(prereq[0], quote=True)}">{escape(prereq[1])}</a>'
        f'<a class="chapter-guide-nb" href="{escape(brief[0], quote=True)}">{escape(brief[1])} →</a>'
        '</nav></section>'
    )
    order = [
        item[2] for item in PROJECT_BLOG_LINKS
        if available_blog_pages is None or item[1] in available_blog_pages
    ]
    labels = {item[2]: item[0] for item in PROJECT_BLOG_LINKS}
    hrefs = {item[2]: item[1] for item in PROJECT_BLOG_LINKS}
    idx = order.index(slug) if slug in order else -1
    prev_slug = order[idx - 1] if idx > 0 else 'blog'
    next_slug = order[idx + 1] if (0 <= idx < len(order) - 1) else '01-two-lifecycles'
    total_posts = len(CHAPTERS) + len(order)
    prev_link = (
        f'<a href="{hrefs[prev_slug]}"><span>Previous Deep-Dive</span>{escape(labels[prev_slug])}</a>'
        if prev_slug in hrefs else f'<a href="blog.html"><span>All {total_posts} Chapters</span>Engineering Blog Hub</a>'
    )
    next_link = (
        f'<a href="{hrefs[next_slug]}"><span>Next Deep-Dive</span>{escape(labels[next_slug])}</a>'
        if next_slug in hrefs else '<a href="01-two-lifecycles.html"><span>RAG Series</span>Start Chapter 01</a>'
    )
    ending = (
        f'<nav class="chapter-pagination" aria-label="Continue reading">{prev_link}{next_link}</nav>'
        f'<p class="reading-return"><a href="blog.html">Browse all {total_posts} chapters</a> · '
        '<a href="atlas.html">Open Mind-Map Atlas</a> · '
        '<a href="index.html#projects">Back to portfolio</a></p>'
    )
    return opening, ending


def _resolve_doc_href(rel_path, path_prefix=''):
    if path_prefix == '../' and rel_path.startswith('browser-rag/'):
        return rel_path[len('browser-rag/'):]
    return path_prefix + rel_path


def render_docs_tree(*, current_key='', path_prefix='', has_notebook=True,
                     has_systems_lab=False, available_project_blogs=None):
    """Render fixed non-scrolling utility slot + balanced 6-pillar auto-syncing accordion tree."""
    atlas_href = _resolve_doc_href('atlas.html', path_prefix)
    notebook_href = _resolve_doc_href('browser-rag/notebook.html', path_prefix)
    systems_href = _resolve_doc_href('browser-rag/systems-lab.html', path_prefix)
    blog_href = _resolve_doc_href('blog.html', path_prefix)
    blog_current = ' aria-current="page"' if current_key in ('blog', 'journal') else ''

    cta_html = (
        f'<a class="docs-cta-pill" href="{escape(notebook_href, quote=True)}">Try RAG Notebook →</a>'
        if has_notebook else ''
    )
    systems_pill = (
        f'<a class="docs-utility-link" href="{escape(systems_href, quote=True)}">Systems Lab →</a>'
        if has_systems_lab else ''
    )
    utility_slot = (
        '<div class="docs-utility-slot">'
        f'<a class="docs-atlas-pill" href="{escape(atlas_href, quote=True)}" data-atlas-trigger="sidebar">Mind-Map Atlas →</a>'
        f'{cta_html}'
        f'<div class="docs-utility-row">'
        f'<a class="docs-utility-link" href="{escape(blog_href, quote=True)}"{blog_current}>Blog Home</a>'
        f'{systems_pill}'
        '</div></div>'
    )

    pillars_html = []
    matched_pillar = ''
    filtered_pillars = []
    for pid, plabel, pcolor, items in PILLAR_TREE:
        kept = []
        for label, rel_path, key in items:
            if key == 'rag-notebook' and not has_notebook:
                continue
            if pid != 'rag' and available_project_blogs is not None and rel_path not in available_project_blogs:
                continue
            if key == current_key:
                matched_pillar = pid
            kept.append((label, rel_path, key))
        if kept:
            filtered_pillars.append((pid, plabel, pcolor, kept))

    if not matched_pillar and filtered_pillars:
        matched_pillar = filtered_pillars[0][0]

    for pid, plabel, pcolor, kept in filtered_pillars:
        open_attr = ' open' if pid == matched_pillar else ''
        links = []
        for label, rel_path, key in kept:
            href = _resolve_doc_href(rel_path, path_prefix)
            current = ' aria-current="page"' if key == current_key else ''
            links.append(
                f'<li><a href="{escape(href, quote=True)}"{current} data-doc-key="{escape(key, quote=True)}">{escape(label)}</a></li>'
            )
        chapter_count = sum(1 for _, rel, _ in kept if not rel.startswith('browser-rag/'))
        count_label = f'{chapter_count}' if chapter_count else f'{len(kept)}'
        pillars_html.append(
            f'<details class="docs-pillar" data-pillar="{escape(pid, quote=True)}" style="--pillar-color:{escape(pcolor, quote=True)}"{open_attr}>'
            f'<summary><span class="docs-pillar-dot" aria-hidden="true"></span>'
            f'<span class="docs-pillar-name">{escape(plabel)}</span>'
            f'<span class="docs-pillar-count">{count_label}</span></summary>'
            f'<ul>{"".join(links)}</ul>'
            '</details>'
        )

    return (
        f'<nav class="docs-tree" aria-label="6-pillar engineering documentation">'
        f'{utility_slot}'
        f'<div class="docs-tree-scroll" data-pillar-accordion>{"".join(pillars_html)}</div>'
        '</nav>'
    )


def chapter_aids(slug, *, has_notebook=True):
    """Return an orientation panel and end navigation without changing authored text."""
    if slug not in CHAPTERS:
        return '', ''
    title, category, goal, stops = CHAPTERS[slug]
    extra_chain = (
        '09-structured-data-rag',
        '10-production-scalability',
        '02-contracts-before-services',
        '07-operational-receipts',
        '08-source-bound-startup',
    )
    if slug in BEGINNER_PATH:
        position = BEGINNER_PATH.index(slug)
        label = f'Foundations · Step {position + 1} of {len(BEGINNER_PATH)}'
        next_slug = BEGINNER_PATH[position + 1] if position + 1 < len(BEGINNER_PATH) else extra_chain[0]
        previous = BEGINNER_PATH[position - 1] if position else None
    else:
        label = category
        idx = extra_chain.index(slug)
        previous = ('06-evaluation-labels-before-scores' if idx == 0 else extra_chain[idx - 1])
        next_slug = (extra_chain[idx + 1] if idx + 1 < len(extra_chain) else '01-two-lifecycles')
    meta = READING_META.get(slug, {})
    read_time = meta.get('read_time', '')
    prereq = meta.get('prereq')
    prereq_html = (
        f'<span class="chapter-prereq">Prereq: <a href="{escape(prereq[0], quote=True)}">{escape(prereq[1])}</a></span>'
        if prereq else ''
    )
    read_badge = f'<span class="reading-time-badge">{escape(read_time)}</span>' if read_time else ''
    meta_bar = (
        f'<div class="chapter-guide-meta"><p class="reading-kicker">{escape(label)}</p>{read_badge}{prereq_html}</div>'
    )
    takeaways = meta.get('takeaways', ())
    takeaways_html = (
        '<ul class="chapter-tldr-list">' + ''.join(f'<li>{escape(item)}</li>' for item in takeaways) + '</ul>'
        if takeaways else ''
    )
    nb_meta = meta.get('notebook')
    nb_link = (
        f'<a class="chapter-guide-nb" href="{escape(nb_meta[0], quote=True)}">{escape(nb_meta[1])} →</a>'
        if (has_notebook and nb_meta) else ''
    )
    jumps = ''.join(f'<a href="#{escape(anchor)}">{escape(text)}</a>' for anchor, text in stops)
    opening = (f'<section class="chapter-guide" aria-label="Reading guide">'
               f'{meta_bar}<p>{escape(goal)}</p>{takeaways_html}'
               f'<nav aria-label="First reading stops"><span>First pass</span>{jumps}{nb_link}</nav></section>')
    previous_link = (f'<a href="{previous}.html"><span>Previous</span>{escape(CHAPTERS[previous][0])}</a>'
                     if previous else '<a href="browser-rag/index.html"><span>Start here</span>RAG reading guide</a>')
    ending = (f'<nav class="chapter-pagination" aria-label="Continue reading">{previous_link}'
              f'<a href="{next_slug}.html"><span>Continue</span>{escape(CHAPTERS[next_slug][0])}</a></nav>'
              '<p class="reading-return"><a href="browser-rag/index.html">All paths and key terms</a> · '
              '<a href="browser-rag/inspector.html">Open the browser lab</a></p>')
    return opening, ending


def guide_teaser():
    return ('<section class="guide-teaser" aria-label="Beginner RAG guide">'
            '<p class="reading-kicker">NEW TO RAG?</p><h2>Start with the whole picture.</h2>'
            '<p>Ten structured chapters, an 8-cell visual Jupyter notebook, and a client-side WebGPU PDF lab.</p>'
            '<a class="reading-button" href="browser-rag/index.html">Explore the reading guide</a></section>')


def render_guide(*, public_release=False, has_notebook=True, has_triad_figure=True):
    browser_scope = (
        'MiniLM retrieval + optional Qwen answer drafts in this public build.'
        if public_release else
        'MiniLM retrieval; Qwen generation is disabled in this local build.'
    )
    model_scope = (
        'Embedding and generation are optional, explicit actions. They require compatible browser hardware and can involve large downloads. The uncached generator assets total about 816 MB. Treat any generated answer as an unverified draft.'
        if public_release else
        'Embedding is an optional, explicit action that downloads model assets and requires compatible browser hardware. Qwen generation is disabled in this local build. The public profile enables a separate generation stage; it is not part of this source-check exercise.'
    )
    cards = []
    for ordinal, slug in enumerate(BEGINNER_PATH, 1):
        title, category, goal, _ = CHAPTERS[slug]
        example, limit = EXAMPLE_THREADS[slug]
        cards.append(f'''<li><a class="path-card" href="../{slug}.html">
<span class="path-number" aria-hidden="true">0{ordinal}</span><div>
<p class="reading-kicker">{escape(category)} · Chapter {slug[:2]}</p>
<h3>{escape(title)}</h3><p>{escape(goal)}</p><span class="path-action">Read the lesson</span>
<p class="path-example"><strong>Follow the example:</strong> {escape(example)}</p><p class="path-limit"><strong>Keep in mind:</strong> {escape(limit)}</p>
</div></a></li>''')
    notebook_hero_card = (
        '<section class="rag-launch-card" aria-labelledby="rag-launch-title">'
        '<p class="reading-kicker">INTERACTIVE JUPYTER RAG LAB · ZERO DOWNLOADS</p>'
        '<h2 id="rag-launch-title">Run all 8 glass-box RAG stages live in your browser.</h2>'
        '<p>Step through <strong>64 multi-domain documents</strong>, table-safe UTF-16 chunking, 64-d vs 384-d vectors, Dense/BM25/Hybrid RRF fusion, context ordering, SQL tables, claim checks, and a <strong>48-query evaluation harness</strong> — with Shift+Enter cell execution and raw intermediate JSON.</p>'
        '<ol class="rag-launch-pills" aria-label="8 notebook pipeline cells">'
        '<li><span>In [1]</span> Corpus (64 Docs)</li><li><span>In [2]</span> UTF-16 Chunking</li>'
        '<li><span>In [3]</span> Vectors &amp; PCA</li><li><span>In [4]</span> Hybrid RRF</li>'
        '<li><span>In [5]</span> Context Order</li><li><span>In [6]</span> SQL Table Tool</li>'
        '<li><span>In [7]</span> Claim Check</li><li><span>In [8]</span> 48-Query Eval</li>'
        '</ol>'
        '<div class="reading-actions">'
        '<a class="reading-button" href="notebook.html">Launch 8-Cell Jupyter RAG Notebook (64 Docs) →</a>'
        '<a class="reading-button reading-button-secondary" href="inspector.html">Open Local PDF / WebGPU Inspector →</a>'
        '</div>'
        '<p class="rag-launch-note">Static field guide page — no model runs on this page. Launching the notebook runs instant deterministic JS cells locally; optional WebGPU models download only on explicit click inside the lab.</p>'
        '</section>'
        if has_notebook else ''
    )
    notebook_hero_cta = ('<a class="reading-button" href="notebook.html">Launch 8-Cell Jupyter RAG Notebook →</a>'
                         if has_notebook else '<a class="reading-button" href="../01-two-lifecycles.html">Start the first lesson</a>')
    notebook_practice_cta = (' <a class="reading-action-link" href="notebook.html">Explore 8-cell Jupyter Notebook →</a>'
                             if has_notebook else '')
    notebook_summary_line = (' · 64-doc 8-cell notebook' if has_notebook else '')
    triad_figure = (
        '<figure class="kunling-figure" id="rag-vs-finetuning-longcontext-figure">'
        '<div class="diagram-scroll-frame">'
        '<img src="../figures/00-rag-vs-finetuning-longcontext.svg" '
        'alt="Decision triad comparing RAG Pipeline, Fine-Tuning LoRA, and Long-Context Prompting across knowledge update cost, latency, and citation auditability." loading="eager" decoding="async">'
        '</div>'
        '<figcaption>Architecture Triad · Choosing between RAG, Fine-Tuning, and Long-Context Prompting. '
        '<a href="../figures/00-rag-vs-finetuning-longcontext.svg">Open full-size SVG →</a> · '
        '<a href="../figures/00-rag-vs-finetuning-longcontext.drawio">Editable Draw.io XML →</a></figcaption>'
        '</figure>'
        if has_triad_figure else ''
    )
    return '''<section class="rag-guide-hero" aria-labelledby="guide-title">
<div class="rag-hero-copy"><p class="reading-kicker">THE RAG FIELD GUIDE / ZHENTONG YE</p>
<h1 id="guide-title">From a document<br>to an answer<br><em>you can inspect.</em></h1>
<p class="rag-intro">Learn retrieval-augmented generation (RAG) across Anyscale’s 4 engineering pillars: follow a document through preparation, retrieval, structured tools, generation verification, evaluation, and production scaling.</p>
<div class="reading-actions">''' + notebook_hero_cta + '''<a class="reading-button reading-button-secondary" href="../01-two-lifecycles.html">Start the first lesson</a><a href="#reading-path">See the five-step path</a></div>
<p class="rag-meta">5 foundation lessons · 5 deeper dives''' + notebook_summary_line + ''' · No setup to read</p><p class="runtime-summary"><strong>Browser lab:</strong> ''' + browser_scope + '''<br><strong>Separate Python paths:</strong> BGE evidence-only baseline; installed TF-IDF retrieval and optional source-cell selection, not generated answers.</p></div>
<figure class="evidence-map" aria-labelledby="evidence-map-title">
<figcaption id="evidence-map-title">THE IDEA IN THREE STAGES</figcaption>
<ol><li><span class="map-number">01</span><div><strong>Your document</strong><p>Keep the text connected to its page.</p><div class="map-paper" aria-hidden="true"><i></i><i></i><i></i><i></i></div></div></li>
<li><span class="map-number">02</span><div><strong>Retrieved passages</strong><p>Find candidates for one question.</p><span class="map-tag">Source page + exact quote</span></div></li>
<li><span class="map-number">03</span><div><strong>An answer draft</strong><p>Check the claim against its source.</p><span class="map-tag map-warning">Still needs verification</span></div></li></ol>
<p class="map-caption">Concept map only. No model runs on this page.</p></figure></section>
''' + notebook_hero_card + '''

<section class="source-exercise" aria-labelledby="source-exercise-title"><div><p class="reading-kicker">TRY THE IDEA BEFORE THE CODE</p><h2 id="source-exercise-title">The right row.<br>The right year.</h2><p>A question asks for Net income for the year ended January 31, 2025. Which value answers it, and what unit must you keep?</p><p class="example-label">Fictional teaching example from Chapter 04. These are not NVIDIA figures or model output.</p></div><div><div class="reading-table" role="region" aria-label="Fictional Net income table" tabindex="0"><p class="table-hint">Dollars in millions · scroll horizontally if needed</p><table><thead><tr><th scope="col">Metric</th><th scope="col">Jan 31, 2025</th><th scope="col">Jan 31, 2024</th></tr></thead><tbody><tr><th scope="row">Net income</th><td>240</td><td>180</td></tr></tbody></table></div><details><summary>Check your reasoning</summary><p>The candidate is <strong>240 million dollars (currency code unspecified)</strong>. The value 180 belongs to the previous year. A passage can mention the right metric while carrying the wrong period. Keep the row, date, and unit together when you inspect the source.</p><a href="../04-preserve-evidence-before-embedding.html">Follow this example through chunking</a></details></div></section>
<section class="rag-guide-section" id="reading-path" aria-labelledby="path-title">
<div class="guide-section-heading"><p class="reading-kicker">01 / BUILD THE MENTAL MODEL</p><h2 id="path-title">One question. Five useful distinctions.</h2>
<p>Read in this order on your first visit. The chapter numbers preserve the original series; the steps follow the path from source to evaluation. These are reading steps, not the lab's operation stages.</p></div>
<ol class="reading-path">''' + ''.join(cards) + '''</ol></section>
<section class="rag-guide-section rag-practice" aria-labelledby="practice-title">
<div><p class="reading-kicker">02 / TRY BOTH INTERACTIVE WORKSPACES</p><h2 id="practice-title">Start small.<br>Inspect every calculation.</h2>
<p>Step through the preloaded 64-document, 48-query 8-cell Jupyter RAG Notebook with zero downloads, or parse a local PDF and verify UTF-16 spans directly in the WebGPU lab.</p>
<div class="reading-actions"><a class="reading-button" href="inspector.html">Open the browser lab</a>''' + notebook_practice_cta + '''</div></div>
<ol class="practice-steps"><li><strong>Predict.</strong> Find one answer-bearing sentence in the PDF or compare chunking and BM25 vs Dense retrieval in the 8-cell notebook.</li>
<li><strong>Inspect.</strong> Select the PDF in the lab and build chunks. Compare one chunk with the original sentence and page.</li>
<li><strong>Explain.</strong> What survived the extraction? What would you still need to check before accepting an answer?</li></ol>
<p class="practice-boundary">''' + model_scope + '''</p></section>
<section class="rag-guide-section" aria-labelledby="terms-title"><div class="guide-section-heading"><p class="reading-kicker">03 / A FEW WORDS TO KEEP NEARBY</p><h2 id="terms-title">The terms, in plain language.</h2></div>
<dl class="rag-glossary"><div><dt>Chunk</dt><dd>A passage prepared from a document. Its source mapping lets you trace it back to the original text.</dd></div>
<div><dt>Embedding</dt><dd>A numerical representation used to compare a question with passages. Similarity does not establish truth.</dd></div>
<div><dt>Retrieval</dt><dd>Selecting and ranking candidate passages for a question.</dd></div>
<div><dt>Context</dt><dd>The selected evidence assembled for the model. Missing or unsuitable evidence can limit the answer.</dd></div>
<div><dt>Citation</dt><dd>A reference to retained evidence. Check whether that evidence supports the particular claim.</dd></div>
<div><dt>Receipt</dt><dd>A record of an operation's inputs, settings, and outcome. Read its stated scope before drawing conclusions.</dd></div></dl></section>
<section class="rag-guide-section" aria-labelledby="deeper-title"><div class="guide-section-heading"><p class="reading-kicker">04 / FOUR ANYSCALE RAG PILLARS</p><h2 id="deeper-title">Choose your architecture pillar.</h2></div>
''' + triad_figure + '''
<div class="deeper-paths">
<div><p class="reading-kicker">PILLAR 1 · QUALITY IMPROVEMENT</p><h3>Ingestion, Hybrid Search &amp; Context</h3><p>Keep UTF-16 table provenance intact, pair BM25 + dense RRF, and reorder evidence to resist lost-in-the-middle drops.</p><a href="../04-preserve-evidence-before-embedding.html">Ch 04 · Data ingestion &amp; chunking</a><a href="../03-ranking-is-not-confidence.html">Ch 03 · Retrieval &amp; hybrid search</a><a href="../05-generation-is-not-verification.html">Ch 05 · Generation &amp; citations</a></div>
<div><p class="reading-kicker">PILLAR 2 · EVALUATION &amp; BATCH RAY</p><h3>Labels Before Scores &amp; Batch Judges</h3><p>Compute retrieval recall/NDCG alongside faithfulness rubrics and understand online vs batch Ray Data evaluators.</p><a href="../06-evaluation-labels-before-scores.html">Ch 06 · Evaluation &amp; batch Ray</a>''' + ('<a href="notebook.html#cell-eval">Try In [8] Automated Eval →</a>' if has_notebook else '') + '''</div>
<div><p class="reading-kicker">PILLAR 3 · STRUCTURED DATA &amp; TOOLS</p><h3>Tables, SQL Routing &amp; Schemas</h3><p>Recognize when vector similarity fails exact numeric lookups and pair RAG with deterministic table/SQL tools.</p><a href="../09-structured-data-rag.html">Ch 09 · Structured data &amp; tools</a>''' + ('<a href="notebook.html#cell-structured">Try In [6] SQL Table Tool →</a>' if has_notebook else '') + '''</div>
<div><p class="reading-kicker">PILLAR 4 · PRODUCTION &amp; CONTRACTS</p><h3>Ray Scaling, Caching &amp; Contracts</h3><p>Design heterogeneous CPU/GPU pipelines, KV prefix affinity, HTTP error boundaries, and source-bound startup.</p><a href="../10-production-scalability.html">Ch 10 · Production scalability</a><a href="../02-contracts-before-services.html">Ch 02 · Service contracts</a><a href="../07-operational-receipts.html">Ch 07 · Browser operations</a><a href="../08-source-bound-startup.html">Ch 08 · Source-bound startup</a></div>
</div></section>
<section class="guide-evidence-note" aria-label="How to read the evidence"><h2>Keep the evidence in view.</h2>
<p>The notes distinguish fictional teaching examples, controlled tests, and dated model runs. These support different claims. The Python service and browser lab use different runtimes; neither a test count nor a generated citation establishes financial accuracy.</p>
<p>Diagram workflows and lifecycle boundaries draw directly on <a href="https://docs.anyscale.com/rag">Anyscale’s RAG architecture documentation</a> and the <a href="https://www.anyscale.com/blog/rag-pipelines-how-to">production RAG pipeline guide</a>, with editable Draw.io and static SVG source pairs embedded across Chapters 01–10.</p>
<p>All ten curriculum chapters, all twelve project deep-dives, technical details, and archived historical observations remain available. <a href="../blog.html">Browse the complete blog</a>.</p></section>'''
