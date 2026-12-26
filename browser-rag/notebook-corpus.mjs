// Project notes and fictional examples in seven domains for the
// interactive 8-cell Jupyter-style Browser RAG Notebook.
// Zero DOM dependencies. Not audited SEC filings.

export const CORPUS_DISCLAIMER =
  'Project notes sit beside simulations. The company, service targets and performance figures in the simulations are invented. The sample reports are not audited SEC filings.';

export const CORPUS_COLLECTIONS = Object.freeze([
  Object.freeze({
    id: 'all',
    label: 'All Collections (64 Docs)',
    description:
      'Explore 64 short documents. The sample company, timings and policies let you trace the steps of a search. Project notes link to their evidence separately.',
  }),
  Object.freeze({
    id: 'financial',
    label: 'Horizon Photonics Filings (15)',
    description:
      'Synthetic multi-year financial filings (FY2023 to FY2026 contracts), margin bridges, backlog reconciliations, debt covenants, and FY2025 capex schedules.',
  }),
  Object.freeze({
    id: 'anyscale',
    label: 'RAG design examples (10)',
    description:
      'Illustrative search designs covering lifecycles, contextual headers, OCR dual-indexing, ColBERT late interaction, multi-hop decomposition, hybrid RRF, SQL tools, eval triad, and Ray scaling.',
  }),
  Object.freeze({
    id: 'systems',
    label: 'Agent & MCP Systems (11)',
    description:
      'Follow an agent command, a document permission check, a missing critique or a request to send a draft.',
  }),
  Object.freeze({
    id: 'multimodal',
    label: 'Multimodal & Vision (6)',
    description:
      'Video interval fusion (OSEF), LoRA medical VQA (LLaVA-GI), chart/table OCR, temporal boundary evaluation, ASR transcript alignment, and cross-modal reranking.',
  }),
  Object.freeze({
    id: 'hardware',
    label: 'GPU & Eval Specs (6)',
    description:
      'Synthetic timing and memory data for comparing decoding strategies, device limits and network settings.',
  }),
  Object.freeze({
    id: 'policy',
    label: 'Governance, Security & SLA (6)',
    description:
      'Source-pinned verification audits, PII redaction & prompt-injection guardrails, optical procurement SLAs, semantic cache keys, and canary release gates.',
  }),
  Object.freeze({
    id: 'agent_mcp_ops',
    label: 'Agent & MCP Operations (10)',
    description:
      'Sample policies cover permissions, queues and outage handling. The email example traces a local approval through the public project.',
  }),
]);

// A separate collection keeps the source-linked questions out of the bundled benchmark.
export const PROJECT_SOURCE_COLLECTION = Object.freeze({
  id: 'project_sources',
  label: 'Public project notes',
});

function publicProjectNote({ id, title, system, query, source, text }) {
  return Object.freeze({
    id,
    title,
    collection: PROJECT_SOURCE_COLLECTION.id,
    fiscalPeriod: 'Reference',
    docType: system,
    query,
    source: Object.freeze(source),
    pages: Object.freeze([Object.freeze({ pageNumber: 1, label: 'Source summary', text })]),
  });
}

export const PROJECT_SOURCE_DOCUMENTS = Object.freeze([
  publicProjectNote({
    id: 'public-weflow-versioned-handoff',
    title: 'WeFlow: recall the allowed revision of a project handoff',
    system: 'Versioned project context',
    query: 'How does WeFlow carry a saved artifact revision into a project handoff without reading another room?',
    source: {
      section: 'WeFlow public reference · Artifact revisions and isolated scope test',
      url: 'https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73',
    },
    text: 'PowerContext stores a handoff with artifact references. The public test cases recover a named artifact revision and verify that recall in an isolated conversation scope stays inside that scope. A relevant phrase in another room cannot supply context. Retaining a revision identifies which artifact the handoff refers to, even when the project changes.',
  }),
  publicProjectNote({
    id: 'public-osef-reference-endpoints',
    title: 'OSEF: overlap can miss the reference endpoints',
    system: 'Video interval evaluation',
    query: 'Can an intersection over union of one half miss both reference endpoint cells in OSEF Figure A.7?',
    source: {
      section: 'OSEF arXiv v3 · Appendix Figures A.7 and A.8',
      url: 'https://arxiv.org/html/2607.29401v3#osef-endpoint-coverage',
    },
    text: 'Figure A.7 constructs an example with sixteen reference cells. The predicted interval containing cells five through twelve covers half of the reference and therefore reaches an intersection over union of one half. It misses both endpoint cells. The additional reference-containment check asks whether both endpoint cells lie in the predicted interval.',
  }),
  publicProjectNote({
    id: 'public-llava-question-input',
    title: 'LLaVA-GI: follow the actual question into model generation',
    system: 'Visual question input',
    query: 'Where does LLaVA-GI model_vqa insert the image marker and pass question tokens into model.generate?',
    source: {
      section: 'LLaVA-GI team code · Evaluation prompt, image tensor and generation',
      url: 'https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/eval/model_vqa.py#L36-L81',
    },
    text: 'The LLaVA-GI model_vqa evaluation reads the text and image filename from a question record. It adds an image marker in the conversation template. It tokenizes the prompt and passes the resulting IDs plus the processed image to model.generate. The saved answer record keeps the original question as a reference to the request.',
  }),
  publicProjectNote({
    id: 'public-financial-rag-startup',
    title: 'Financial RAG: verify what the service will index',
    system: 'Financial RAG',
    query: 'What happens when statement PDFs are requested but the fiscal declarations are missing?',
    source: {
      section: 'Verified corpus startup · Start with the installed command',
      url: 'https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/docs/verified-corpus-startup.md#start-with-the-installed-command',
    },
    text: 'The installed Financial RAG service applies selected document IDs to both lexical retrieval and the optional statement snapshot. A statement index uses reviewed PDFs plus fiscal declarations that bind those reports to their periods. If statement mode is requested but the PDFs or declarations are missing or inconsistent, startup stops before listening. Starting in lexical-only mode is a separate choice.',
  }),
  publicProjectNote({
    id: 'public-weflow-role-retrieval',
    title: 'WeFlow: filter eligible search results by role',
    system: 'Role-scoped retrieval',
    query: 'How does the WeFlow lexical reader apply a role filter before the ordered result limit?',
    source: {
      section: 'WeFlow public code · lexical retrieve()',
      url: 'https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L111-L140',
    },
    text: 'The WeFlow lexical reader maps the caller to permitted document domains. Its SQLite FTS5 query limits matching rows to those domains, optionally restricts the project, orders by BM25 and then applies a result limit. An unrecognized role gets the public domain in this reader. The hybrid store has its own dense and lexical candidate logic.',
  }),
  publicProjectNote({
    id: 'public-cs496-typed-prerequisites',
    title: 'CS 496 evidence agent: ask for the missing prerequisite',
    system: 'Documentation evidence and review',
    query: 'What happens before inference when an installed release or hardware prerequisite is unknown?',
    source: {
      section: 'CS 496 evidence agent · Reviewed typed prerequisites',
      url: 'https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/TYPED_PRECONDITIONS.md#reviewed-typed-prerequisites',
    },
    text: 'A reviewer can bind a version, numerical or hardware prerequisite to a selected official documentation passage. The installed release and target release come from the reviewed task scope, because a document edition does not identify a device installation. Workbench inference stops when an asserted prerequisite is unknown or unmet. The other review and approval gates remain after the comparison passes.',
  }),
  publicProjectNote({
    id: 'public-osef-joint-video-evidence',
    title: 'OSEF: link an action plan to a video and interval',
    system: 'Video procedure planning',
    query: 'How does OSEF compatible-mass decoding link the complete action plan to the video interval?',
    source: {
      section: 'OSEF arXiv v3 · Abstract',
      url: 'https://arxiv.org/abs/2607.29401v3',
    },
    text: 'OSEF plans actions from candidate video evidence, a different task from document RAG. An early retrieval mistake can hide the right clip from a planner, so OSEF keeps candidate features while modeling the supporting interval and the action plan. Compatible-mass decoding pools probability for the same complete plan across overlapping intervals in the same video. The joint metric requires the video, interval and complete action plan to match a single reference.',
  }),
  publicProjectNote({
    id: 'public-weflow-tool-candidates',
    title: 'WeFlow: choose which candidate tools to show',
    system: 'Tool selection',
    query: 'What does the WeFlow candidate list do when a read-only context has no configured read-only names?',
    source: {
      section: 'WeFlow public code · Candidate pruning for read-only runs',
      url: 'https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/orchestration/context_cache.py#L110-L139',
    },
    text: 'The candidate selector filters tool names against the configured read-only names first when read-only mode is requested. If the read-only names are empty, the result is empty even when the candidate list is shorter than the pruning threshold. This function prepares the list of tools shown for a context. The MCP dispatch path is separate.',
  }),
  publicProjectNote({
    id: 'public-ac-pairing-check',
    title: 'Agent Continue: process readiness and pairing',
    system: 'Bridge diagnostics',
    query: 'Why does Agent Continue /ext/status return 403 invalid_extension_token when the Windows bridge is reachable?',
    source: {
      section: 'Agent Continue v5.9.1 · Extension status handler',
      url: 'https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L3286-L3292',
    },
    text: 'The Agent Continue /ext/status handler checks the presented extension token and replies with HTTP 403 and invalid_extension_token when the token cannot be resolved. A reachability result for the Windows process answers a different question from the pairing check. Separating the observations helps identify why a running bridge can still deny the extension request.',
  }),
  publicProjectNote({
    id: 'public-email-approval-binding',
    title: 'Universal Email MCP: approval follows the reviewed draft',
    system: 'Draft approval',
    query: 'Why does the local draft approval ledger reject a token for a different content hash?',
    source: {
      section: 'Universal Email MCP · Local approval test cases',
      url: 'https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/approval.test.ts',
    },
    text: 'The local approval ledger checks the account, draft identifier, approved content hash, expiry, and prior use. A token for a different content hash fails the check. A token already consumed is rejected on replay. These ledger tests use local fixtures. Provider submission and mailbox receipt are separate events.',
  }),
  publicProjectNote({
    id: 'public-weflow-hybrid-text-cutoff',
    title: 'WeFlow hybrid search: an eligible passage can miss the lexical cutoff',
    system: 'Hybrid candidate coverage',
    query: 'What does the shared forty-match lexical cutoff do before WeFlow rank fusion?',
    source: {
      section: 'WeFlow public hybrid source · Bound text candidates before fusion',
      url: 'https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/engine.py#L410-L476',
    },
    text: 'The public hybrid store builds a scoped dense ranking and reads up to forty lexical matches from the shared text index. It intersects the lexical matches with the eligible row IDs before rank fusion. A permissible passage below the shared lexical cutoff does not enter through that branch, although dense ranking can still retrieve it. The separate lexical-only reader places the allowed domain in the query before its result limit.',
  }),
  publicProjectNote({
    id: 'public-serving-fallback-alias',
    title: 'The completed model route identifies the responding service',
    system: 'Model routing receipts',
    query: 'Which responding alias does the public failover router return after primary failure?',
    source: {
      section: 'WeFlow public reference · Failover response and model alias',
      url: 'https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/llm_failover.py#L87-L110',
    },
    text: 'The public failover router tries a primary service and falls back when that request fails. A successful call returns the alias of the service whose response the router used. Use that alias when reading a completed routing receipt. A configured name and a completed response answer different questions, and the alias alone does not identify the model weights loaded by a particular server.',
  }),
  publicProjectNote({
    id: 'public-cs496-snapshot-binding',
    title: 'CS 496 Evidence Agent: verify an exact passage against its capture',
    system: 'Evidence snapshot integrity',
    query: 'How does a unique candidate verify its passage SHA-256 and raw capture identity?',
    source: {
      section: 'CS 496 Evidence Agent · Selection and raw capture checks',
      url: 'https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/retrieval_review.py#L23-L68',
    },
    text: 'The reviewed passage must match a unique candidate under the evidence selection. The retrieval review checks the source lane, URL, anchor, passage SHA-256 and raw capture identity, then verifies the original bytes. A valid binding identifies the captured evidence for that case. Determining whether it supports a proposed answer is a separate review.',
  }),
  publicProjectNote({
    id: 'public-zebra-datawedge-ranking',
    title: 'Zebra TechDocs: trace the NFC and reboot FAQ ranks',
    system: 'Lexical retrieval evaluation',
    query: 'How did the DataWedge 15.0 FAQ rank the NFC, reboot, and DWDemo questions across v0, v1, and v2?',
    source: {
      section: 'Zebra TechDocs practicum · DataWedge 15.0 FAQ ranking run notes',
      url: 'https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/V2-NOTES.md',
    },
    text:
      'All three runs used the same DataWedge 15.0 FAQ snapshot. On the three questions used for tuning, v0, v1, and v2 ranked DWDemo first each time, NFC outside the top three then first twice, and reboot first, second, then first. The top-rank totals were 2/3, 2/3, and 3/3. The runs recorded no model generation or device testing.\n\n' +
      'Version 2 scored the heading and body separately, normalized each by the square root of its unique-term count, and doubled the heading weight.',
  }),
]);

export const STRUCTURED_TABLES = Object.freeze([
  Object.freeze({
    id: 'tbl-segment-fy2025',
    title: 'Horizon Photonics FY2025 Operating Segment Revenue Breakdown',
    docId: 'fin-fy2025-10k',
    pageNumber: 2,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions',
    columns: Object.freeze(['Operating Segment', 'FY2025 ($M)', 'FY2024 ($M)', 'YoY %', 'Revenue Share %']),
    rows: Object.freeze([
      Object.freeze({
        'Operating Segment': 'Data Center Compute',
        'FY2025 ($M)': 11240,
        'FY2024 ($M)': 6530,
        'YoY %': '+72.13%',
        'Revenue Share %': '75.84%',
      }),
      Object.freeze({
        'Operating Segment': 'Edge and Campus Networking',
        'FY2025 ($M)': 2190,
        'FY2024 ($M)': 1810,
        'YoY %': '+20.99%',
        'Revenue Share %': '14.78%',
      }),
      Object.freeze({
        'Operating Segment': 'Sovereign Cloud Systems',
        'FY2025 ($M)': 1390,
        'FY2024 ($M)': 1070,
        'YoY %': '+29.91%',
        'Revenue Share %': '9.38%',
      }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-income-fy2025',
    title: 'Horizon Photonics FY2025 Condensed Consolidated Statements of Income',
    docId: 'fin-fy2025-10k',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions',
    columns: Object.freeze(['Line Item', 'FY2025 ($M)', 'FY2024 ($M)', 'YoY %']),
    rows: Object.freeze([
      Object.freeze({ 'Line Item': 'Consolidated revenue', 'FY2025 ($M)': 14820, 'FY2024 ($M)': 9410, 'YoY %': '+57.49%' }),
      Object.freeze({ 'Line Item': 'Cost of revenue', 'FY2025 ($M)': 4150, 'FY2024 ($M)': 3090, 'YoY %': '+34.30%' }),
      Object.freeze({ 'Line Item': 'Gross profit', 'FY2025 ($M)': 10670, 'FY2024 ($M)': 6320, 'YoY %': '+68.83%' }),
      Object.freeze({ 'Line Item': 'Research and development', 'FY2025 ($M)': 1840, 'FY2024 ($M)': 1380, 'YoY %': '+33.33%' }),
      Object.freeze({ 'Line Item': 'Operating income', 'FY2025 ($M)': 6420, 'FY2024 ($M)': 3650, 'YoY %': '+75.89%' }),
      Object.freeze({ 'Line Item': 'Net income', 'FY2025 ($M)': 5310, 'FY2024 ($M)': 3020, 'YoY %': '+75.83%' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-balance-fy2025',
    title: 'Horizon Photonics FY2025 Liquidity, Debt & Cash Flow',
    docId: 'fin-fy2025-10k',
    pageNumber: 3,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions',
    columns: Object.freeze(['Balance Sheet & Cash Flow Item', 'FY2025 ($M)', 'FY2024 ($M)', 'YoY %']),
    rows: Object.freeze([
      Object.freeze({ 'Balance Sheet & Cash Flow Item': 'Cash and marketable securities', 'FY2025 ($M)': 8950, 'FY2024 ($M)': 5420, 'YoY %': '+65.13%' }),
      Object.freeze({ 'Balance Sheet & Cash Flow Item': 'Long-term debt obligations', 'FY2025 ($M)': 1620, 'FY2024 ($M)': 1890, 'YoY %': '-14.29%' }),
      Object.freeze({ 'Balance Sheet & Cash Flow Item': 'Operating cash flow', 'FY2025 ($M)': 5610, 'FY2024 ($M)': 3480, 'YoY %': '+61.21%' }),
      Object.freeze({ 'Balance Sheet & Cash Flow Item': 'Free cash flow', 'FY2025 ($M)': 4790, 'FY2024 ($M)': 2960, 'YoY %': '+61.82%' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-region-fy2025',
    title: 'Horizon Photonics FY2025 Geographic Revenue Mix',
    docId: 'fin-fy2025-guidance',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions',
    columns: Object.freeze(['Region', 'FY2025 ($M)', 'FY2024 ($M)', 'YoY %', 'Share %']),
    rows: Object.freeze([
      Object.freeze({ Region: 'North America', 'FY2025 ($M)': 9640, 'FY2024 ($M)': 5980, 'YoY %': '+61.20%', 'Share %': '65.05%' }),
      Object.freeze({ Region: 'Europe & UK', 'FY2025 ($M)': 2810, 'FY2024 ($M)': 1890, 'YoY %': '+48.68%', 'Share %': '18.96%' }),
      Object.freeze({ Region: 'Asia-Pacific', 'FY2025 ($M)': 2370, 'FY2024 ($M)': 1540, 'YoY %': '+53.90%', 'Share %': '15.99%' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-q1-fy2026',
    title: 'Horizon Photonics Q1 FY2026 Quarterly Segment Revenue',
    docId: 'fin-q1-fy2026',
    pageNumber: 1,
    fiscalPeriod: 'Q1 FY2026',
    unit: 'USD millions',
    columns: Object.freeze(['Q1 Segment', 'Q1 FY2026 ($M)', 'Q1 FY2025 ($M)', 'YoY %', 'Q1 Share %']),
    rows: Object.freeze([
      Object.freeze({ 'Q1 Segment': 'Data Center Compute', 'Q1 FY2026 ($M)': 3560, 'Q1 FY2025 ($M)': 2410, 'YoY %': '+47.72%', 'Q1 Share %': '79.46%' }),
      Object.freeze({ 'Q1 Segment': 'Edge and Campus Networking', 'Q1 FY2026 ($M)': 560, 'Q1 FY2025 ($M)': 490, 'YoY %': '+14.29%', 'Q1 Share %': '12.50%' }),
      Object.freeze({ 'Q1 Segment': 'Sovereign Cloud Systems', 'Q1 FY2026 ($M)': 360, 'Q1 FY2025 ($M)': 280, 'YoY %': '+28.57%', 'Q1 Share %': '8.04%' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-debt-schedule',
    title: 'Horizon Photonics Long-Term Debt Maturity & Tranche Schedule (FY2025)',
    docId: 'fin-fx-debt-schedule',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions',
    columns: Object.freeze(['Debt Facility', 'Principal ($M)', 'Prior Year ($M)', 'Coupon %', 'Maturity Year']),
    rows: Object.freeze([
      Object.freeze({ 'Debt Facility': 'Senior Notes Series A', 'Principal ($M)': 640, 'Prior Year ($M)': 740, 'Coupon %': '4.10%', 'Maturity Year': 2027 }),
      Object.freeze({ 'Debt Facility': 'Senior Notes Series B', 'Principal ($M)': 580, 'Prior Year ($M)': 650, 'Coupon %': '4.45%', 'Maturity Year': 2029 }),
      Object.freeze({ 'Debt Facility': 'Cleanroom Term Facility', 'Principal ($M)': 400, 'Prior Year ($M)': 500, 'Coupon %': '5.20%', 'Maturity Year': 2028 }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-rag-vs-ft',
    title: 'Anyscale Pattern Decision Matrix: RAG vs Fine-Tuning vs Long-Context',
    docId: 'anyscale-architecture-basics',
    pageNumber: 2,
    fiscalPeriod: 'Reference',
    unit: 'Qualitative / Relative',
    columns: Object.freeze(['Architecture Option', 'Freshness Speed', 'Citation Provenance', 'Unit Cost at Scale']),
    rows: Object.freeze([
      Object.freeze({ 'Architecture Option': 'RAG (Hybrid + Citations)', 'Freshness Speed': 'Minutes (re-index)', 'Citation Provenance': 'Exact chunk & page ID', 'Unit Cost at Scale': 'Low (Top-K only)' }),
      Object.freeze({ 'Architecture Option': 'Fine-Tuning (LoRA / Full)', 'Freshness Speed': 'Hours-Days (retrain)', 'Citation Provenance': 'Implicit in weights', 'Unit Cost at Scale': 'High training GPU' }),
      Object.freeze({ 'Architecture Option': 'Naive Long-Context Stuffing', 'Freshness Speed': 'Immediate', 'Citation Provenance': 'Lost-in-middle drift', 'Unit Cost at Scale': 'Quadratic prefill TTFT' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-gpu-serving',
    title: 'Serving a request on a 24 GB GPU · simulated times',
    docId: 'hw-gpu-serving-spec',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'ms / percentage',
    columns: Object.freeze(['Serving Configuration', 'Precision', 'Prefix Hit %', 'TTFT (ms)', 'KV Saving %']),
    rows: Object.freeze([
      Object.freeze({ 'Serving Configuration': 'Baseline Stateless', Precision: 'FP16', 'Prefix Hit %': 0, 'TTFT (ms)': 680, 'KV Saving %': 0 }),
      Object.freeze({ 'Serving Configuration': 'Prefix Cache Only', Precision: 'FP16', 'Prefix Hit %': 75, 'TTFT (ms)': 290, 'KV Saving %': 0 }),
      Object.freeze({ 'Serving Configuration': 'FP8 + Prefix Router + Spec', Precision: 'FP8', 'Prefix Hit %': 75, 'TTFT (ms)': 180, 'KV Saving %': 45 }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-quant-matrix',
    title: 'Edge & Single-GPU Weight + KV Quantization Footprint Benchmarks',
    docId: 'hw-edge-quantization-matrix',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'GB / ms / percentage',
    columns: Object.freeze(['Precision Profile', 'Weight VRAM (GB)', 'Baseline VRAM (GB)', 'KV Saving %', 'Prefill Speedup']),
    rows: Object.freeze([
      Object.freeze({ 'Precision Profile': 'BF16 Unquantized', 'Weight VRAM (GB)': 16.0, 'Baseline VRAM (GB)': 16.0, 'KV Saving %': '0%', 'Prefill Speedup': '1.00x' }),
      Object.freeze({ 'Precision Profile': 'FP8 E4M3', 'Weight VRAM (GB)': 8.2, 'Baseline VRAM (GB)': 16.0, 'KV Saving %': '45%', 'Prefill Speedup': '1.30x' }),
      Object.freeze({ 'Precision Profile': 'INT4 AWQ Edge', 'Weight VRAM (GB)': 4.6, 'Baseline VRAM (GB)': 16.0, 'KV Saving %': '68%', 'Prefill Speedup': '1.48x' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-sla-policy',
    title: 'Enterprise RAG Governance, PII Redaction & Cache Invalidation SLA Targets',
    docId: 'pol-pii-redaction-sla',
    pageNumber: 2,
    fiscalPeriod: 'Reference',
    unit: 'seconds / ms / percentage',
    columns: Object.freeze(['Governance Control', 'Target SLA', 'Max Ceiling', 'Enforcement Gate']),
    rows: Object.freeze([
      Object.freeze({ 'Governance Control': 'Sandbox SQL Execution', 'Target SLA': '120 ms', 'Max Ceiling': '250 ms', 'Enforcement Gate': 'Read-only AST parser' }),
      Object.freeze({ 'Governance Control': 'Webhook Cache Purge', 'Target SLA': '30 s', 'Max Ceiling': '60 s', 'Enforcement Gate': 'Version epoch key bump' }),
      Object.freeze({ 'Governance Control': 'PII NER Masking Coverage', 'Target SLA': '99.8%', 'Max Ceiling': '100.0%', 'Enforcement Gate': 'Pre-embedding ingest gate' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-capex-fy2025',
    title: 'Horizon Photonics FY2025 Capital Expenditure & Test Capacity Allocation',
    docId: 'fin-fy2025-capex-backlog',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions',
    columns: Object.freeze(['Capital Allocation Program', 'FY2025 ($M)', 'FY2024 ($M)', 'Capex Share %']),
    rows: Object.freeze([
      Object.freeze({ 'Capital Allocation Program': 'Optical Lithography Testers', 'FY2025 ($M)': 310, 'FY2024 ($M)': 210, 'Capex Share %': '41.89%' }),
      Object.freeze({ 'Capital Allocation Program': 'Cleanroom Optical Benches', 'FY2025 ($M)': 220, 'FY2024 ($M)': 160, 'Capex Share %': '29.73%' }),
      Object.freeze({ 'Capital Allocation Program': 'Sovereign Spares Depots', 'FY2025 ($M)': 140, 'FY2024 ($M)': 95, 'Capex Share %': '18.92%' }),
      Object.freeze({ 'Capital Allocation Program': 'Reliability Burn-In Ovens', 'FY2025 ($M)': 70, 'FY2024 ($M)': 55, 'Capex Share %': '9.46%' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-network-bench',
    title: 'Coherent Optical Fabric Interconnect & RoCEv2 Tail-Latency Benchmark',
    docId: 'hw-network-rdma-spec',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'us / W / BER',
    columns: Object.freeze(['Optical Fabric Profile', 'Tail Latency (us)', 'Power / Port (W)', 'FEC Margin']),
    rows: Object.freeze([
      Object.freeze({ 'Optical Fabric Profile': '400G QSFP-DD Legacy', 'Tail Latency (us)': 4.8, 'Power / Port (W)': 14.5, 'FEC Margin': '1e-12' }),
      Object.freeze({ 'Optical Fabric Profile': 'CPO-800G Leaf-Spine', 'Tail Latency (us)': 2.1, 'Power / Port (W)': 9.2, 'FEC Margin': '1e-15' }),
      Object.freeze({ 'Optical Fabric Profile': 'SKU-OPT-1600 RoCEv2', 'Tail Latency (us)': 1.4, 'Power / Port (W)': 11.8, 'FEC Margin': '1e-15' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-margin-bridge-fy2025',
    title: 'Horizon Photonics FY2024 to FY2025 Gross Margin Basis-Point Bridge',
    docId: 'fin-fy2025-margin-bridge',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'basis points (bps)',
    columns: Object.freeze(['Margin Bridge Driver', 'Impact (bps)', 'Cumulative GM %', 'Primary Cost Center']),
    rows: Object.freeze([
      Object.freeze({ 'Margin Bridge Driver': 'FY2024 Baseline Gross Margin', 'Impact (bps)': 0, 'Cumulative GM %': '67.16%', 'Primary Cost Center': 'Baseline' }),
      Object.freeze({ 'Margin Bridge Driver': 'Co-Packaged 800G Silicon Mix', 'Impact (bps)': 340, 'Cumulative GM %': '70.56%', 'Primary Cost Center': 'Data Center Fab' }),
      Object.freeze({ 'Margin Bridge Driver': 'InP Wafer Epitaxy Yield Improvement', 'Impact (bps)': 190, 'Cumulative GM %': '72.46%', 'Primary Cost Center': 'Cleanroom Line 3' }),
      Object.freeze({ 'Margin Bridge Driver': 'Substrate Freight Optimization', 'Impact (bps)': 65, 'Cumulative GM %': '73.11%', 'Primary Cost Center': 'Supply Logistics' }),
      Object.freeze({ 'Margin Bridge Driver': 'Cleanroom Depreciation Step-Up', 'Impact (bps)': -115, 'Cumulative GM %': '71.96%', 'Primary Cost Center': 'Test Equipment' }),
      Object.freeze({ 'Margin Bridge Driver': 'Sovereign Assembly Tariffs', 'Impact (bps)': -45, 'Cumulative GM %': '71.51%', 'Primary Cost Center': 'Customs Reserve' }),
      Object.freeze({ 'Margin Bridge Driver': 'Optical Binning Scrap Offset', 'Impact (bps)': 35, 'Cumulative GM %': '71.86%', 'Primary Cost Center': 'QA Calibration' }),
      Object.freeze({ 'Margin Bridge Driver': 'Warranty Reserve Adjustment', 'Impact (bps)': 30, 'Cumulative GM %': '72.16%', 'Primary Cost Center': 'Field Service' }),
      Object.freeze({ 'Margin Bridge Driver': 'Unallocated bridge difference', 'Impact (bps)': -16, 'Cumulative GM %': '72.00%', 'Primary Cost Center': 'Unassigned' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-backlog-quarterly',
    title: 'Horizon Photonics FY2025 RPO by quarter end with recognition expected over the next 12 months',
    docId: 'fin-q4-fy2025-backlog',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions',
    columns: Object.freeze(['Quarter Horizon', 'Booked Backlog ($M)', 'Recognized ($M)', 'Cancellation %']),
    rows: Object.freeze([
      Object.freeze({ 'Quarter Horizon': 'Q1 FY2025 Ending', 'Booked Backlog ($M)': 4280, 'Recognized ($M)': 2910, 'Cancellation %': '0.4%' }),
      Object.freeze({ 'Quarter Horizon': 'Q2 FY2025 Ending', 'Booked Backlog ($M)': 4890, 'Recognized ($M)': 3340, 'Cancellation %': '0.3%' }),
      Object.freeze({ 'Quarter Horizon': 'Q3 FY2025 Ending', 'Booked Backlog ($M)': 5640, 'Recognized ($M)': 3980, 'Cancellation %': '0.2%' }),
      Object.freeze({ 'Quarter Horizon': 'Q4 FY2025 Ending', 'Booked Backlog ($M)': 6420, 'Recognized ($M)': 4590, 'Cancellation %': '0.2%' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-retrieval-modes-bench',
    title: 'ColBERT MaxSim vs Bi-Encoder vs Cross-Encoder Reranking Latency & Recall',
    docId: 'anyscale-colbert-late-interaction',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'ms / Recall@10',
    columns: Object.freeze(['Retriever Architecture', 'Recall@10 (%)', 'p95 Rerank (ms)', 'Index Overhead']),
    rows: Object.freeze([
      Object.freeze({ 'Retriever Architecture': 'BM25 Lexical Baseline', 'Recall@10 (%)': 72.4, 'p95 Rerank (ms)': 4.2, 'Index Overhead': '0.12x' }),
      Object.freeze({ 'Retriever Architecture': 'Bi-Encoder Dense (384-d)', 'Recall@10 (%)': 78.6, 'p95 Rerank (ms)': 6.5, 'Index Overhead': '1.00x' }),
      Object.freeze({ 'Retriever Architecture': 'ColBERTv2 Late Interaction', 'Recall@10 (%)': 91.5, 'p95 Rerank (ms)': 24.0, 'Index Overhead': '4.80x' }),
      Object.freeze({ 'Retriever Architecture': 'Hybrid + Cross-Encoder Top-25', 'Recall@10 (%)': 93.8, 'p95 Rerank (ms)': 48.0, 'Index Overhead': '1.12x' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-weflow-rbac-tiers',
    title: 'WeFlow SQLite RBAC · Which roles can read a company document?',
    docId: 'sys-weflow-rbac-rag',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'eligible domains',
    columns: Object.freeze(['Role Tier', 'Allowed Domains', 'Additional Domain', 'Can read private_company']),
    rows: Object.freeze([
      Object.freeze({ 'Role Tier': 'client', 'Allowed Domains': 1, 'Additional Domain': 'public_client', 'Can read private_company': 'No' }),
      Object.freeze({ 'Role Tier': 'welcoming', 'Allowed Domains': 2, 'Additional Domain': 'welcoming_showcase', 'Can read private_company': 'No' }),
      Object.freeze({ 'Role Tier': 'sales', 'Allowed Domains': 3, 'Additional Domain': 'private_company', 'Can read private_company': 'Yes' }),
      Object.freeze({ 'Role Tier': 'dev', 'Allowed Domains': 4, 'Additional Domain': 'internal_dev', 'Can read private_company': 'Yes' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-osef-dev-metrics',
    title: 'OSEF (arXiv:2607.29401v3): Joint Success in Table 3(b) and Section 6.5',
    docId: 'mm-osef-compatible-mass',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'percentage points (pp)',
    columns: Object.freeze(['Matched Evaluation Split', 'Baseline Joint (%)', 'OSEF Fusion (%)', 'Delta (pp)']),
    rows: Object.freeze([
      Object.freeze({ 'Matched Evaluation Split': 'NIV 3-action (16-bin ref)', 'Baseline Joint (%)': 26.93, 'OSEF Fusion (%)': 29.33, 'Delta (pp)': '+2.40 pp' }),
      Object.freeze({ 'Matched Evaluation Split': 'NIV 4-action (16-bin ref)', 'Baseline Joint (%)': 18.29, 'OSEF Fusion (%)': 21.06, 'Delta (pp)': '+2.78 pp' }),
      Object.freeze({ 'Matched Evaluation Split': 'CrossTask 3-action (locator + window planner)', 'Baseline Joint (%)': 24.62, 'OSEF Fusion (%)': 27.25, 'Delta (pp)': '+2.63 pp' }),
      Object.freeze({ 'Matched Evaluation Split': 'COIN 3-action', 'Baseline Joint (%)': 24.77, 'OSEF Fusion (%)': 31.57, 'Delta (pp)': '+6.79 pp' }),
      Object.freeze({ 'Matched Evaluation Split': 'NIV 3-action (original endpoints)', 'Baseline Joint (%)': 19.42, 'OSEF Fusion (%)': 16.32, 'Delta (pp)': '-3.10 pp' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-llava-gi-eval',
    title: 'LLaVA-GI · Kvasir-VQA validation and training image IDs',
    docId: 'mm-llava-gi-lora-vqa',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'questions and images',
    columns: Object.freeze(['Validation group', 'Questions', 'Distinct image IDs']),
    rows: Object.freeze([
      Object.freeze({ 'Validation group': 'All validation', 'Questions': 322, 'Distinct image IDs': 19 }),
      Object.freeze({ 'Validation group': 'Image ID present in training', 'Questions': 16, 'Distinct image IDs': 1 }),
      Object.freeze({ 'Validation group': 'Image ID absent from training', 'Questions': 306, 'Distinct image IDs': 18 }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-speculative-speedup',
    title: 'N-Gram Lookahead Speculative Decoding & DDR5 Offload Throughput Profile',
    docId: 'hw-speculative-ngram-kv',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'tokens/sec / acceptance rate',
    columns: Object.freeze(['Decoding Strategy', 'Mean Tokens/s', 'Acceptance %', 'VRAM Ceiling (GB)']),
    rows: Object.freeze([
      Object.freeze({ 'Decoding Strategy': 'Standard Autoregressive BF16', 'Mean Tokens/s': 24.5, 'Acceptance %': '100.0%', 'VRAM Ceiling (GB)': 22.8 }),
      Object.freeze({ 'Decoding Strategy': 'Prompt Lookup N-Gram (k=3)', 'Mean Tokens/s': 41.2, 'Acceptance %': '68.4%', 'VRAM Ceiling (GB)': 18.4 }),
      Object.freeze({ 'Decoding Strategy': 'Draft Model + INT8 KV Cache', 'Mean Tokens/s': 53.8, 'Acceptance %': '74.1%', 'VRAM Ceiling (GB)': 19.6 }),
      Object.freeze({ 'Decoding Strategy': 'Hybrid MoE Hot-Expert VRAM + DDR5', 'Mean Tokens/s': 36.4, 'Acceptance %': '71.0%', 'VRAM Ceiling (GB)': 23.2 }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-zebra-audit-counts',
    title: 'Northwestern Forge × Zebra · Forum cases and manual findings',
    docId: 'pol-zebra-source-pinning',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'separate counts',
    columns: Object.freeze(['Audit Workstream', 'Count', 'Evidence']),
    rows: Object.freeze([
      Object.freeze({ 'Audit Workstream': 'Retrospective Developer Forum Triage', 'Count': 54, 'Evidence': 'Public forum cases' }),
      Object.freeze({ 'Audit Workstream': 'Live TechDocs Manual Audit', 'Count': 9, 'Evidence': 'Findings in the versioned manuals' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-quarterly-cadence-fy2025',
    title: 'Horizon Photonics FY2025 Quarterly Revenue, Gross Margin & Operating Expense Cadence',
    docId: 'fin-fy2025-quarterly-cadence',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions / percentage',
    columns: Object.freeze(['Fiscal Quarter', 'Revenue ($M)', 'Gross Margin %', 'OpEx ($M)', 'Operating Income ($M)']),
    rows: Object.freeze([
      Object.freeze({ 'Fiscal Quarter': 'Q1 FY2025', 'Revenue ($M)': 3180, 'Gross Margin %': '70.79%', 'OpEx ($M)': 980, 'Operating Income ($M)': 1271 }),
      Object.freeze({ 'Fiscal Quarter': 'Q2 FY2025', 'Revenue ($M)': 3520, 'Gross Margin %': '71.51%', 'OpEx ($M)': 1030, 'Operating Income ($M)': 1487 }),
      Object.freeze({ 'Fiscal Quarter': 'Q3 FY2025', 'Revenue ($M)': 3840, 'Gross Margin %': '72.29%', 'OpEx ($M)': 1090, 'Operating Income ($M)': 1686 }),
      Object.freeze({ 'Fiscal Quarter': 'Q4 FY2025', 'Revenue ($M)': 4280, 'Gross Margin %': '73.04%', 'OpEx ($M)': 1150, 'Operating Income ($M)': 1976 }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-working-capital-fy2025',
    title: 'Horizon Photonics FY2025 Working Capital Efficiency & Cash Conversion Cycle',
    docId: 'fin-fy2025-working-capital',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'days / turns',
    columns: Object.freeze(['Working Capital Metric', 'FY2025', 'FY2024', 'YoY Delta']),
    rows: Object.freeze([
      Object.freeze({ 'Working Capital Metric': 'Days Sales Outstanding (DSO)', FY2025: 44, FY2024: 51, 'YoY Delta': '-7 days' }),
      Object.freeze({ 'Working Capital Metric': 'Days Inventory Outstanding (DIO)', FY2025: 68, FY2024: 79, 'YoY Delta': '-11 days' }),
      Object.freeze({ 'Working Capital Metric': 'Days Payables Outstanding (DPO)', FY2025: 54, FY2024: 49, 'YoY Delta': '+5 days' }),
      Object.freeze({ 'Working Capital Metric': 'Cash Conversion Cycle (CCC)', FY2025: 58, FY2024: 81, 'YoY Delta': '-23 days' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-customer-cohorts-fy2025',
    title: 'Horizon Photonics FY2025 Customer Cohort Retention & Annual Recurring Optics Revenue',
    docId: 'fin-fy2025-customer-cohorts',
    pageNumber: 1,
    fiscalPeriod: 'FY2025',
    unit: 'USD millions / percentage',
    columns: Object.freeze(['Customer Tier', 'FY2025 ARR ($M)', 'Net Dollar Retention %', 'Active Accounts']),
    rows: Object.freeze([
      Object.freeze({ 'Customer Tier': 'Tier-1 Cloud Hyperscalers', 'FY2025 ARR ($M)': 8420, 'Net Dollar Retention %': '142.0%', 'Active Accounts': 14 }),
      Object.freeze({ 'Customer Tier': 'Sovereign AI Consortia', 'FY2025 ARR ($M)': 3180, 'Net Dollar Retention %': '128.5%', 'Active Accounts': 29 }),
      Object.freeze({ 'Customer Tier': 'Enterprise Telecom Carriers', 'FY2025 ARR ($M)': 2140, 'Net Dollar Retention %': '111.2%', 'Active Accounts': 86 }),
      Object.freeze({ 'Customer Tier': 'Research & HPC Laboratories', 'FY2025 ARR ($M)': 1080, 'Net Dollar Retention %': '108.4%', 'Active Accounts': 62 }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-email-mcp-tools',
    title: 'Universal Email MCP · Local stdio and cloud HTTP tools',
    docId: 'sys-universal-email-mcp-surface',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'tools',
    columns: Object.freeze(['Deployment Mode', 'Exposed Tools', 'Auth Boundary', 'Send approval']),
    rows: Object.freeze([
      Object.freeze({ 'Deployment Mode': 'Local Stdio CLI Server', 'Exposed Tools': 9, 'Auth Boundary': 'Process access', 'Send approval': 'Single-use approval for the draft' }),
      Object.freeze({ 'Deployment Mode': 'Cloud Streamable HTTP MCP', 'Exposed Tools': 27, 'Auth Boundary': 'Configured bearer token or OAuth with PKCE', 'Send approval': 'Job approval or a matching auto_send grant' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-weflow-ops-slas',
    title: 'WeFlow thin edge · Heartbeat interval and request timeouts',
    docId: 'sys-weflow-v65-ops-harness',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'seconds',
    columns: Object.freeze(['Heartbeat setting', 'Seconds', 'Meaning']),
    rows: Object.freeze([
      Object.freeze({ 'Heartbeat setting': 'Base interval', 'Seconds': 240, 'Meaning': 'Default interval' }),
      Object.freeze({ 'Heartbeat setting': 'Recommended minimum', 'Seconds': 15, 'Meaning': 'Lower bound for a suggested interval' }),
      Object.freeze({ 'Heartbeat setting': 'Recommended maximum', 'Seconds': 600, 'Meaning': 'Upper bound for a suggested interval' }),
      Object.freeze({ 'Heartbeat setting': 'Readiness timeout', 'Seconds': 3, 'Meaning': 'Wait for the local status endpoint' }),
      Object.freeze({ 'Heartbeat setting': 'Heartbeat POST timeout', 'Seconds': 8, 'Meaning': 'Wait for the heartbeat response' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-task-gate-metrics',
    title: 'Distributed Task Attempt-Gate-Receipt Lifecycle Benchmarks',
    docId: 'sys-multi-agent-task-queue',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'ms / percentage',
    columns: Object.freeze(['Lifecycle Stage', 'p50 Latency (ms)', 'p99 Latency (ms)', 'Idempotency Key']),
    rows: Object.freeze([
      Object.freeze({ 'Lifecycle Stage': 'SQLite WAL Lease Claim', 'p50 Latency (ms)': 4, 'p99 Latency (ms)': 18, 'Idempotency Key': 'task_id + lease_epoch' }),
      Object.freeze({ 'Lifecycle Stage': 'Deterministic Gate Verification', 'p50 Latency (ms)': 320, 'p99 Latency (ms)': 1450, 'Idempotency Key': 'attempt_id + sha256_diff' }),
      Object.freeze({ 'Lifecycle Stage': 'Signed Receipt Commit', 'p50 Latency (ms)': 9, 'p99 Latency (ms)': 34, 'Idempotency Key': 'request_id + receipt_hash' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-oob-approval-gates',
    title: 'Universal Email MCP · Three checks in a local send',
    docId: 'ops-oob-approval-sha256',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'local draft and approval state',
    columns: Object.freeze(['Approval Gate', 'What the program checks', 'When it stops']),
    rows: Object.freeze([
      Object.freeze({ 'Approval Gate': 'Gate 1 · Policy', 'What the program checks': 'Sending enabled, provider capable', 'When it stops': 'Sending disabled or unsupported' }),
      Object.freeze({ 'Approval Gate': 'Gate 2 · Draft', 'What the program checks': 'Draft status and recipients', 'When it stops': 'Already sent or disallowed recipient' }),
      Object.freeze({ 'Approval Gate': 'Gate 3 · Approval', 'What the program checks': 'Unused, unexpired token for this account, draft and contentHash', 'When it stops': 'Missing, expired, used or mismatched approval' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-dual-node-failover-tiers',
    title: 'Heterogeneous Tier-1 / Tier-2 Dual-Node LLM Failover Circuit Breaker Matrix',
    docId: 'ops-dual-node-failover',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'context tokens / ms / failover rule',
    columns: Object.freeze(['Serving Tier', 'Context Window (k)', 'Health Probe (ms)', 'Breaker Failover Rule']),
    rows: Object.freeze([
      Object.freeze({ 'Serving Tier': 'Tier-1 Primary Reasoning Node', 'Context Window (k)': 262, 'Health Probe (ms)': 180, 'Breaker Failover Rule': 'Trip after 3 consecutive 5xx/timeouts' }),
      Object.freeze({ 'Serving Tier': 'Tier-2 Warm Standby Node', 'Context Window (k)': 131, 'Health Probe (ms)': 240, 'Breaker Failover Rule': 'Auto-promote during Tier-1 cooldown (60s)' }),
      Object.freeze({ 'Serving Tier': 'Local Deterministic Fallback', 'Context Window (k)': 16, 'Health Probe (ms)': 12, 'Breaker Failover Rule': 'Abstain & queue receipt if both tiers offline' }),
    ]),
  }),
]);

const TABLES_BY_ID = Object.fromEntries(STRUCTURED_TABLES.map((t) => [t.id, t]));

export const DOCUMENTS = Object.freeze([
  // ==================== DOMAIN 1: FINANCIAL (7 docs, 21 pages) ====================
  Object.freeze({
    id: 'fin-fy2023-annual',
    title: 'Horizon Photonics Corp. — Synthetic FY2023 Annual Report',
    collection: 'financial',
    fiscalPeriod: 'FY2023',
    docType: 'synthetic-annual-filing',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FY2023-P1',
        text:
          '# Horizon Photonics Corp. — Synthetic FY2023 Annual Summary\n' +
          'Fiscal Year Ended January 29, 2023 (Synthetic Reference Filing — Not an audited SEC report).\n' +
          '\n' +
          'During FY2023, Horizon Photonics generated consolidated revenue of $6,120 million as initial 400-gigabit optical modules entered volume deployment across regional cloud providers and telecom aggregation sites.\n' +
          '\n' +
          'Cost of revenue totaled $2,300 million, leaving gross profit of $3,820 million. Gross margin rose from 60.0 percent in FY2022 ($2,690 million on $4,480 million) to 62.4 percent in FY2023. The unrounded ratios give a gain of 237.37 basis points.\n' +
          '\n' +
          'Operating expenses reflected disciplined SG&A scaling at $820 million while full-year operating income rose 55.7 percent to $2,040 million and net income closed at $1,680 million.\n' +
          '\n' +
          'Engineering headcount expanded by 19 percent in FY2023 as teams taped out first-generation silicon modulators and coherent DSP reference boards ahead of the 800G transition.\n' +
          '\n' +
          '| Line Item | FY2023 ($M) | FY2022 ($M) | YoY Change |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Consolidated revenue | 6120 | 4480 | +36.6% |\n' +
          '| Gross profit | 3820 | 2690 | +42.0% |\n' +
          '| Research and development | 960 | 740 | +29.7% |\n' +
          '| Operating income | 2040 | 1310 | +55.7% |\n' +
          '| Net income | 1680 | 1090 | +54.1% |\n' +
          '\n' +
          'FY2023 precedes the 800G Data Center Compute ramp in FY2024 and FY2025.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2023-P2',
        text:
          '## FY2023 Operating Segment Revenue & Liquidity\n' +
          'In FY2023, Data Center Compute revenue reached $3,840 million (62.7 percent of consolidated revenue), Edge and Campus Networking contributed $1,510 million (24.7 percent), and Sovereign Cloud Systems delivered $770 million (12.6 percent).\n' +
          '\n' +
          'Edge and Campus deployments in FY2023 centered on pluggable SR4 and DR4 modules connecting regional enterprise campuses to hybrid storage clusters.\n' +
          '\n' +
          'Operating cash flow stood at $1,940 million in FY2023, ending the fiscal year with $3,310 million in cash and marketable securities against $2,120 million in long-term debt obligations ($1,190 million net cash).\n' +
          '\n' +
          'Capital expenditures totaled $390 million primarily for wafer test fixtures, automated optical coupling stations, and thermal chamber qualification benches.\n' +
          '\n' +
          'These FY2023 figures cover a full year. Revenue of $6,120 million also appears in the prior-year column of the FY2024 report.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2023-P3',
        text:
          '## FY2023 Backlog, Regional Mix & Foundry Baseline\n' +
          'Backlog exiting FY2023 stood at $2,140 million for 400G optical engines across 14 regional cloud customers spanning North America, Western Europe, and Japan telecom carriers.\n' +
          '\n' +
          'Weighted average selling prices declined 4.2 percent sequentially as high-volume manufacturing shifted onto automated fiber-array assembly benches with dual-lane optical alignment.\n' +
          '\n' +
          'Research spending in FY2023 prioritized low-power CMOS laser drivers and wafer-level burn-in fixtures ahead of the FY2024 Data Center Compute inflection.\n' +
          '\n' +
          'Gross working capital days improved by 6 days sequentially following shorter foundry cycle times on mature 28nm analog laser controller wafers.\n' +
          '\n' +
          'The synthetic FY2023 schedule lists only recurring quarterly wafer reservation deposits as unamortized substrate prepayments.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2023-P4',
        text:
          '## FY2023 Manufacturing Footprint & Test Automation Baseline\n' +
          'Wafer sort capacity during FY2023 ran across two qualified optical foundries in Singapore and Taiwan using mature 28nm CMOS transimpedance amplifier dies.\n\n' +
          'In-line cleanroom metrology checked optical waveguide coupling efficiency across 100 percent of completed 400G transceiver sub-assemblies prior to tape-and-reel packout.\n\n' +
          'Annual depreciation and amortization totaled $195 million in FY2023 as first-generation automated fiber-alignment benches entered commercial multi-shift operation.\n\n' +
          'Environmental compliance monitoring verified closed-loop solvent recovery exceeding 96 percent across optical wafer-etching bays throughout FY2023.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-fy2024-annual',
    title: 'Horizon Photonics Corp. — Synthetic FY2024 Annual Report',
    collection: 'financial',
    fiscalPeriod: 'FY2024',
    docType: 'synthetic-annual-filing',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FY2024-P1',
        text:
          '# Horizon Photonics Corp. — Synthetic FY2024 Consolidated Financial Statements\n' +
          'Fiscal Year Ended January 28, 2024 (Synthetic Reference Filing — Not an audited SEC report).\n' +
          '\n' +
          'Consolidated revenue expanded to $9,410 million in FY2024 (+53.8 percent compared with $6,120 million in FY2023), reflecting early volume shipments of 800G optical engines to AI training clusters.\n' +
          '\n' +
          'Cost of revenue was $3,090 million, producing gross profit of $6,320 million and expanding consolidated gross margin to 67.2 percent across multi-tenant data center builds.\n' +
          '\n' +
          'Research and development investment increased to $1,380 million, while operating income reached $3,650 million and net income totaled $3,020 million ($2.41 diluted EPS).\n' +
          '\n' +
          'Effective tax rate stabilized at 16.8 percent in FY2024 while weighted average diluted shares stood at 1,253 million following routine employee RSU settlement.\n' +
          '\n' +
          '| Consolidated Metric | FY2024 ($M) | FY2023 ($M) | YoY Change |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Consolidated revenue | 9410 | 6120 | +53.8% |\n' +
          '| Cost of revenue | 3090 | 2300 | +34.3% |\n' +
          '| Gross profit | 6320 | 3820 | +65.4% |\n' +
          '| Research and development | 1380 | 960 | +43.8% |\n' +
          '| Operating income | 3650 | 2040 | +78.9% |\n' +
          '| Net income | 3020 | 1680 | +79.8% |\n' +
          '\n' +
          'The FY2024 report compares FY2024 with FY2023. The FY2025 report repeats these FY2024 amounts in its prior-year column.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2024-P2',
        text:
          '## FY2024 Segment Mix & Balance Sheet\n' +
          'Segment revenue in FY2024 comprised Data Center Compute at $6,530 million (69.4 percent share), Edge and Campus Networking at $1,810 million (19.2 percent share), and Sovereign Cloud Systems at $1,070 million (11.4 percent share).\n' +
          '\n' +
          'Cash and marketable securities ended FY2024 at $5,420 million against $1,890 million of long-term debt, leaving $3,530 million in net cash. Operating cash flow of $3,480 million less $520 million in capital expenditures left $2,960 million in free cash flow. There was no other cash investment deduction in FY2024.\n' +
          '\n' +
          'Debt principal reductions of $230 million lowered annual interest burden ahead of multi-region sovereign cloud backlog expansion.\n' +
          '\n' +
          'Customer concentration across the top two hyperscale cloud buyers measured 31 percent of FY2024 revenue (19 percent and 12 percent respectively).\n' +
          '\n' +
          'The period changes the share. Data Center Compute accounted for $6,530 million of $9,410 million in FY2024 and $11,240 million of $14,820 million in FY2025.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2024-P3',
        text:
          '## FY2024 Inventory, Regional Split & Gross Margin Drivers\n' +
          'Finished-goods inventory rose to $980 million at FY2024 year-end to support 800-gigabit optical ramps ahead of lead customer cluster turn-ups.\n' +
          '\n' +
          'Gross margin expansion from 62.4 percent in FY2023 to 67.2 percent in FY2024 stemmed from higher silicon photonics die yield and improved test-floor utilization across North American packaging facilities.\n' +
          '\n' +
          'Regional revenue in FY2024 reached $5,980 million in North America, $1,890 million in Europe & UK, and $1,540 million across Asia-Pacific deployments.\n' +
          '\n' +
          'Consolidated days sales outstanding (DSO) averaged 51 days in FY2024. The company reported no material credit write-offs for the year.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2024-P4',
        text:
          '## FY2024 Co-Packaged Optics Transition & Quality Yield Progression\n' +
          'Pilot production of first-generation 800G optical switch modules scaled from 12,000 units in Q1 FY2024 to over 68,000 units per quarter by Q4 FY2024.\n' +
          '\n' +
          'Cleanroom automated test yield improved 420 basis points year over year in FY2024 after replacing manual optical splice stations with robotic laser welding.\n' +
          '\n' +
          'Operating expenses included $540 million of customer application engineering supporting liquid-cooled hyperscale switch blade integration across five cloud regions.\n' +
          '\n' +
          'FY2024 capital expenditures totaled $520 million across four programs. Optical lithography testers cost $210 million, cleanroom optical benches $160 million, sovereign spares depots $95 million and reliability burn-in ovens $55 million.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-fy2025-10k',
    title: 'Horizon Photonics Corp. — Synthetic FY2025 Consolidated Annual Filing',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-annual-filing',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FY2025-P1',
        text:
          '# Horizon Photonics Corp. — Synthetic FY2025 Consolidated Statements of Income\n' +
          'Fiscal Year Ended January 26, 2025 (Synthetic Reference Filing — Not an official SEC 10-K).\n' +
          '\n' +
          'Horizon Photonics designs photonic interconnects and compute acceleration modules. Consolidated revenue in FY2025 climbed to $14,820 million, up 57.49 percent from $9,410 million in FY2024, driven by Co-Packaged Optical Switch Assemblies across partner foundries.\n' +
          '\n' +
          'Consolidated gross profit rose to $10,670 million and consolidated gross margin expanded to 72.0 percent in FY2025 from 67.2 percent in FY2024, with diluted net income per share reaching $4.18 (versus $2.41 in FY2024).\n' +
          '\n' +
          'Operating income rose 75.89 percent to $6,420 million while full-year GAAP net income climbed to $5,310 million (+75.83 percent year over year), converting 35.8 percent of consolidated revenue into bottom-line profit.\n' +
          '\n' +
          'Research and development expense grew 33.33 percent to $1,840 million as optical designers completed first-pass tape-outs of 1.6-terabit coherent transceivers.\n' +
          '\n' +
          '| Line Item | FY2025 ($M) | FY2024 ($M) | YoY % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Consolidated revenue | 14820 | 9410 | +57.49% |\n' +
          '| Cost of revenue | 4150 | 3090 | +34.30% |\n' +
          '| Gross profit | 10670 | 6320 | +68.83% |\n' +
          '| Research and development | 1840 | 1380 | +33.33% |\n' +
          '| Operating income | 6420 | 3650 | +75.89% |\n' +
          '| Net income | 5310 | 3020 | +75.83% |\n' +
          '\n' +
          'The left amount column gives FY2025 results. The right amount column repeats FY2024 results. Year-over-year growth uses the FY2024 amount as the denominator.',
        tables: Object.freeze([TABLES_BY_ID['tbl-income-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2025-P2',
        text:
          '## FY2025 Operating Segment Revenue Breakdown\n' +
          'In FY2025, Data Center Compute revenue reached $11,240 million (+72.13 percent year over year from $6,530 million in FY2024), representing a 75.84 percent share of consolidated revenue ($14,820 million).\n' +
          '\n' +
          'Edge and Campus Networking delivered $2,190 million (+20.99 percent YoY from $1,810 million, 14.78 percent share), and Sovereign Cloud Systems added $1,390 million (+29.91 percent YoY from $1,070 million, 9.38 percent share).\n' +
          '\n' +
          'Sovereign Cloud Systems demand stemmed from national supercomputing center interconnects across European and allied Pacific research agencies.\n' +
          '\n' +
          '| Operating Segment | FY2025 ($M) | FY2024 ($M) | YoY % | Revenue Share % |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| Data Center Compute | 11240 | 6530 | +72.13% | 75.84% |\n' +
          '| Edge and Campus Networking | 2190 | 1810 | +20.99% | 14.78% |\n' +
          '| Sovereign Cloud Systems | 1390 | 1070 | +29.91% | 9.38% |\n' +
          '\n' +
          'The three segments together account for consolidated revenue of $14,820 million ($11,240M + $2,190M + $1,390M). The Data Center Compute share uses this total as its denominator.\n' +
          '\n' +
          'Data Center Compute adoption accelerated behind 800-gigabit optical transceiver racks, liquid-cooled switch trays, and initial qualification deliveries of next-generation 1.6-terabit optical interconnect modules.',
        tables: Object.freeze([TABLES_BY_ID['tbl-segment-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-P3',
        text:
          '## FY2025 Liquidity, Balance Sheet & Cash Flow Disclosures\n' +
          'Horizon Photonics ended FY2025 with $8,950 million in cash and marketable securities and $1,620 million in long-term debt obligations, resulting in net cash of $7,330 million ($8,950M minus $1,620M, up from $3,530M in FY2024).\n' +
          '\n' +
          'Operating cash flow rose 61.21 percent to $5,610 million in FY2025. This synthetic report defines free cash flow as operating cash flow less capital expenditures and other cash investment. The FY2025 deductions total $820 million, comprising $740 million in capex and $80 million in other cash investment. That leaves $4,790 million in free cash flow.\n' +
          '\n' +
          'Short-term investments earned $290 million in interest income during FY2025.\n' +
          '\n' +
          '| Balance Sheet & Cash Flow Item | FY2025 ($M) | FY2024 ($M) | YoY % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Cash and marketable securities | 8950 | 5420 | +65.13% |\n' +
          '| Long-term debt obligations | 1620 | 1890 | -14.29% |\n' +
          '| Operating cash flow | 5610 | 3480 | +61.21% |\n' +
          '| Free cash flow | 4790 | 2960 | +61.82% |\n' +
          '\n' +
          'For FY2024, the same definition gives $3,480M - $520M - $0M = $2,960M. Net cash compares two balances at year-end. Free cash flow measures activity during the year.',
        tables: Object.freeze([TABLES_BY_ID['tbl-balance-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2025-P4',
        text:
          '## FY2025 Risk Summary, Segment Unit Economics & Shareholder Returns\n' +
          'Consolidated gross margin expansion to 72.0 percent in FY2025 reflected stronger 800-gigabit optical mix shift and automated wafer burn-in throughput gains.\n' +
          '\n' +
          'Stock-based compensation across optical architecture and embedded firmware engineering teams totaled $410 million during FY2025 (2.8 percent of consolidated revenue).\n' +
          '\n' +
          'Horizon Photonics repurchased $1,120 million of common equity in FY2025 and ended the year with $8,950 million in cash and marketable securities.\n' +
          '\n' +
          'Full-year FY2025 disclosures explicitly refrain from printing speculative FY2027 revenue targets or non-USD currency earnings guidance.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-fy2025-ops',
    title: 'Horizon Photonics Corp. — FY2025 Operations, Identifiers & Risk Addendum',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-risk-disclosure',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS2025-P1',
        text:
          '# FY2025 Product Identifiers: CPO-800G & SKU-OPT-1600 Supply Disclosures\n' +
          'Horizon Photonics ships two flagship optical interconnect product families inside Data Center Compute: Co-Packaged Optical Switch Assemblies (CPO-800G) and 1.6-terabit silicon photonics transceivers (SKU-OPT-1600).\n' +
          '\n' +
          'Assembly schedules track the two product families separately, even when they share a foundry.\n' +
          '\n' +
          'Foundry Bottlenecks in FY2025: Deliveries of CPO-800G and SKU-OPT-1600 depend on two specialized manufacturing bottlenecks: (1) high-density glass substrate interposer yield at partner wafer foundries, and (2) coherent digital signal processor (DSP) die allocation capped by advanced-packaging cleanroom slots.\n' +
          '\n' +
          'Partner wafer start reservations increased by 35 percent entering late FY2025 to relieve interposer backlogs on multi-reticle optical switch substrates.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS2025-P2',
        text:
          '## Export Controls and Customer Concentration Risk (FY2025)\n' +
          'In this fictional scenario, Horizon requires destination-specific end-use verification for CPO-800G and SKU-OPT-1600 rack deliveries outside its Tier-1 markets.\n' +
          '\n' +
          'Regulatory review shifts or bonded customs holds can defer recognized shipments across fiscal quarters even when factory acceptance testing has passed.\n' +
          '\n' +
          'Customer Concentration Risk: Two hyperscale cloud infrastructure buyers accounted for 38 percent of synthetic consolidated FY2025 revenue (22 percent and 16 percent individually), rising sharply from 31 percent combined concentration in FY2024.\n' +
          '\n' +
          'No single non-cloud enterprise or regional sovereign deployment exceeded 6 percent of consolidated revenue during FY2025.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS2025-P3',
        text:
          '## Qualification Timelines & Substrate Lead-Time Buffer (FY2025)\n' +
          'Customer qualification cycles for SKU-OPT-1600 span 16 to 22 weeks of thermal burn-in and optical eye-diagram stress testing before volume revenue recognition.\n\n' +
          'Standard glass substrate lead times stretched to 18 weeks during Q4 FY2025 while laser-array epitaxy wafers maintained dual-sourced contracts covering 82 percent of projected FY2026 demand.\n\n' +
          'Vendor lead-time buffers included $320 million in consigned epitaxy wafers staged inside bonded domestic cleanrooms to protect Q4 assembly schedules.\n\n' +
          'FY2025 research engineering ($1,840 million) advanced 1.6-terabit SKU-OPT-1600 waveguides, multi-fiber ferrule alignment tooling, and liquid-cooled interconnect trays.\n\n' +
          'Qualification sign-offs across tier-1 hyperscale lab environments cut final burn-in turnaround by four calendar weeks entering early FY2026 deliveries.\n\n' +
          'Automated substrate barcode serialization links every shipped CPO-800G blade back to exact foundry epitaxy wafer lots for quality traceability.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS2025-P4',
        text:
          '## Packaging Capacity Allocation & Regional Spares Logistics (FY2025)\n' +
          'Advanced-packaging co-allocation agreements secured multi-quarter reservation deposits across primary cleanroom OSAT partners for CPO-800G optical interposers.\n\n' +
          'Automated optical inspection gates screen solder-bump warpage and laser-coupler insertion loss across every outbound transceiver tray prior to lot release.\n\n' +
          'Regional forward-staging hubs in Virginia, Frankfurt, and Singapore hold calibrated spare optical modules under 4-hour hyperscale cluster replacement commitments.\n\n' +
          'Backlog visibility entering FY2026 spans committed cluster build schedules across 14 hyperscale and sovereign AI data center campuses worldwide.\n\n' +
          'Multi-quarter supplier scorecard reviews track optical transceiver yield stability and glass interposer dimensional tolerances every 90 days.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-fy2025-guidance',
    title: 'Horizon Photonics Corp. — FY2025 Geographic Mix & Capital Allocation Note',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-supplemental-filing',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'GEO2025-P1',
        text:
          '# FY2025 Geographic Revenue Mix and Regional Demand Drivers\n' +
          'Consolidated FY2025 revenue of $14,820 million was distributed across three primary sales territories: North America ($9,640 million, or 65.05 percent share), Europe & UK ($2,810 million, or 18.96 percent share), and Asia-Pacific ($2,370 million, or 15.99 percent share).\n\n' +
          '| Region | FY2025 ($M) | FY2024 ($M) | YoY % | Share % |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| North America | 9640 | 5980 | +61.20% | 65.05% |\n' +
          '| Europe & UK | 2810 | 1890 | +48.68% | 18.96% |\n' +
          '| Asia-Pacific | 2370 | 1540 | +53.90% | 15.99% |\n\n' +
          'North America growth (+61.20 percent YoY) reflected multi-thousand-cluster AI fabric deployments across hyperscale and colocation buyers.\n\n' +
          'Europe & UK revenue grew +48.68 percent to $2,810 million on sovereign research cloud awards, while Asia-Pacific rose +53.90 percent to $2,370 million on regional telecom backbone upgrades.',
        tables: Object.freeze([TABLES_BY_ID['tbl-region-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'GEO2025-P2',
        text:
          '## Capital Expenditure & Operating Discipline (FY2025)\n' +
          'Capital expenditures totaled $740 million in FY2025, or 5.0 percent of consolidated revenue. The four programs covered optical lithography testers, cleanroom optical benches, sovereign spares depots and reliability burn-in ovens.\n' +
          '\n' +
          'SG&A expense of $2,410 million and R&D expense of $1,840 million brought operating expenses to $4,250 million. Operating margin rose from 38.8 percent in FY2024 to 43.3 percent in FY2025.\n' +
          '\n' +
          'Free cash flow of $4,790 million equaled 90.2 percent of $5,310 million in net income after the model deducted $740 million of capex and $80 million in other cash investment from operating cash flow.\n' +
          '\n' +
          'Headcount additions stayed tightly weighted toward optical verification engineering and cleanroom test automation.\n' +
          '\n' +
          'Regional customer-support engineering hubs expanded spare optical module inventory across Europe and Asia-Pacific colocation depots throughout FY2025 to shorten replacement SLAs.\n' +
          '\n' +
          'Warranty return claims remained under 0.5 percent of shipped transceiver units across all three geographical sales territories during FY2025 following dual-lane optical testing.\n' +
          '\n' +
          'Long-horizon power and rack cooling allocations inside North American colocation campuses supported multi-year AI fabric expansions without cleanroom installation delays.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'GEO2025-P3',
        text:
          '## Disclosure Boundaries & Unreported Horizon Bounds\n' +
          'Management did not publish audited FY2027 financial guidance, preferred-stock Q4 FY2026 dividend schedules, or Japanese Yen (JPY) denominated earnings targets anywhere in the FY2025 synthetic filings.\n' +
          '\n' +
          'Forward capital frameworks span rolling 4-quarter equipment commitments only, excluding speculative 24-month bottom-line profit forecasts.\n' +
          '\n' +
          'The contract schedules describe equipment commitments. They provide no basis for a foreign-currency earnings estimate.\n' +
          '\n' +
          'Audit review controls cross-check quarterly capital release authorizations against committed equipment vendor milestone schedules before capital deployment across cleanroom test facilities.\n' +
          '\n' +
          'Quarterly capital expenditure budget reviews prioritize automated wafer burn-in and optical alignment capacity ahead of discretionary general facility expansion projects.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'GEO2025-P4',
        text:
          '## Working Capital Conversion & Sovereign Deployment Economics (FY2025)\n' +
          'FY2025 days sales outstanding (DSO) averaged 38 days for North America and 51 days for the European sovereign procurement group. Across all customers, FY2025 DSO averaged 44 days. Consolidated DSO was 51 days in FY2024.\n' +
          '\n' +
          'Consolidated cash conversion benefited from milestone prepayments attached to multi-quarter optical switch rack commitments spanning North America and Asia-Pacific.\n' +
          '\n' +
          'Disciplined working capital management preserved zero short-term commercial paper borrowings across all four fiscal quarters of FY2025.\n' +
          '\n' +
          'Incremental depreciation from cleanroom optical testers remained evenly absorbed through expanding Data Center Compute gross margins.\n' +
          '\n' +
          'Geographic diversification cushioned regional grid turn-up timing swings while preserving strong operating cash generation across all four fiscal quarters.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-q1-fy2026',
    title: 'Horizon Photonics Corp. — Synthetic Q1 FY2026 Interim Report',
    collection: 'financial',
    fiscalPeriod: 'Q1 FY2026',
    docType: 'synthetic-quarterly-filing',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'Q1FY26-P1',
        text:
          '# Horizon Photonics Corp. — Q1 FY2026 Interim Financial Results\n' +
          'Three Months Ended April 27, 2025 (Q1 FY2026 Synthetic Filing — Distinct from 12-month FY2025).\n' +
          '\n' +
          'In Q1 FY2026, Horizon Photonics posted consolidated quarterly revenue of $4,480 million (+40.88 percent YoY versus $3,180 million in Q1 FY2025).\n' +
          '\n' +
          'Quarterly Data Center Compute revenue reached $3,560 million (79.46 percent of Q1 revenue, up 47.72 percent from $2,410 million in Q1 FY2025), while Edge and Campus Networking contributed $560 million and Sovereign Cloud Systems delivered $360 million.\n' +
          '\n' +
          'Sequential shipments across hyperscale fabrics benefited from reduced cleanroom queuing compared with Q4 FY2025 year-end maintenance.\n' +
          '\n' +
          '| Q1 Segment | Q1 FY2026 ($M) | Q1 FY2025 ($M) | YoY % | Q1 Share % |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| Data Center Compute | 3560 | 2410 | +47.72% | 79.46% |\n' +
          '| Edge and Campus Networking | 560 | 490 | +14.29% | 12.50% |\n' +
          '| Sovereign Cloud Systems | 360 | 280 | +28.57% | 8.04% |\n' +
          '\n' +
          'The $4,480 million total covers Q1 FY2026. The same dollar amount in the FY2023 annual comparison covers all of FY2022. The annual FY2025 total was $14,820 million, including $11,240 million from Data Center Compute.',
        tables: Object.freeze([TABLES_BY_ID['tbl-q1-fy2026']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'Q1FY26-P2',
        text:
          '## Q1 FY2026 Profitability & Cash Position\n' +
          'Q1 FY2026 consolidated gross margin reached 73.4 percent ($3,288 million gross profit) on improved wafer sort yields and automated test binning.\n' +
          '\n' +
          'R&D investment totaled $510 million for the quarter, operating income reached $2,020 million (45.1 percent operating margin), and quarterly net income reached $1,690 million.\n' +
          '\n' +
          'Cash and marketable securities rose to $9,520 million at quarter-end while long-term debt declined slightly to $1,580 million ($7,940 million net cash).\n' +
          '\n' +
          'Diluted quarterly earnings per share rose to $1.34 versus $0.92 in Q1 FY2025.\n' +
          '\n' +
          'The difference between quarterly gross profit and operating income was $1,268 million of operating expenses, including the $510 million of R&D.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'Q1FY26-P3',
        text:
          '## Q1 FY2026 Working Capital & Product Ramp Disclosure\n' +
          'Volume shipments of SKU-OPT-1600 began contributing 14 percent of Data Center Compute revenue in Q1 FY2026 following lead hyperscaler qualification closure.\n' +
          '\n' +
          'Operating cash flow for Q1 FY2026 reached $1,540 million. The quarter had $210 million in capital expenditures and no other cash investment deduction, leaving $1,330 million in quarterly free cash flow.\n' +
          '\n' +
          'Inventory turns accelerated to 5.4x annualized run-rate as silicon photonics transceiver trays cleared final burn-in.\n' +
          '\n' +
          'Quarterly filings contain no Q4 FY2026 preferred-stock dividend declarations or audited FY2027 targets.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'Q1FY26-P4',
        text:
          '## Q1 FY2026 Customer Mix, Backlog & Cleanroom Utilization\n' +
          'Top-three hyperscale infrastructure buyers represented 41 percent of Q1 FY2026 bookings. The 38 percent concentration figure for FY2025 measures the top two buyers by recognized annual revenue.\n' +
          '\n' +
          'Fab and optical cleanroom utilization held steady at 91 percent during Q1 FY2026 following scheduled holiday calibration turnarounds completed cleanly in January.\n' +
          '\n' +
          'Warranty reserve ratios stayed under 0.6 percent of hardware sales thanks to stricter wafer-level optical burn-in screening implemented prior to volume release.\n' +
          '\n' +
          'Management reiterated that three-month Q1 FY2026 run-rates reflect early-year cluster commissioning and should not be summed blindly with full-year FY2025 ledgers.\n' +
          '\n' +
          'Customer transition velocity toward 1.6-terabit coherent optics remained ahead of initial FY2026 supply plan allocations throughout the quarter.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-fx-debt-schedule',
    title: 'Horizon Photonics Corp. — FY2025 Debt Maturity & Currency Exposure Note',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-debt-schedule',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'DEBT2025-P1',
        text:
          '# Horizon Photonics Corp. — FY2025 Debt Tranches & Maturity Schedule\n' +
          'Total long-term debt obligations at FY2025 fiscal year-end stood at $1,620 million across three fixed-rate instruments, down $270 million from $1,890 million in FY2024 through scheduled principal prepayments.\n' +
          '\n' +
          '| Debt Facility | Principal ($M) | Prior Year ($M) | Coupon % | Maturity Year |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| Senior Notes Series A | 640 | 740 | 4.10% | 2027 |\n' +
          '| Senior Notes Series B | 580 | 650 | 4.45% | 2029 |\n' +
          '| Cleanroom Term Facility | 400 | 500 | 5.20% | 2028 |\n' +
          '\n' +
          'The principal-weighted coupon was 4.50 percent at year-end. Senior Notes Series A ($640 million) represented 39.51 percent of the $1,620 million total.\n' +
          '\n' +
          'Senior Notes Series B ($580 million due 2029) and the Cleanroom Term Facility ($400 million due 2028) carry zero call penalties past 2026.',
        tables: Object.freeze([TABLES_BY_ID['tbl-debt-schedule']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'DEBT2025-P2',
        text:
          '## FY2025 coupon coverage and revolving credit\n' +
          'The synthetic revolving credit agreement calls for positive net cash and an interest coverage ratio above 8.0x. Horizon ended FY2025 with $7,330 million of net cash and $750 million of undrawn credit maturing in FY2029.\n' +
          '\n' +
          'At year-end principal balances, the three fixed-rate instruments imply annual coupons of $26.24 million, $25.81 million and $20.80 million. That is $72.85 million a year.\n' +
          '\n' +
          "Using FY2025 operating income as a proxy for EBIT gives illustrative coupon coverage of $6,420M / $72.85M = 88.13x. The schedule omits actual interest expense and the lender's adjustments. It cannot establish audited interest coverage or covenant compliance.",
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'DEBT2025-P3',
        text:
          '## Foreign-Exchange Billing Mix & Hedging Guardrail (FY2025)\n' +
          'In this synthetic FY2025 example, billings happened to total $14,820 million. Customers settled 94 percent in USD (about $13,931 million).\n' +
          '\n' +
          'Customers settled the other 6 percent (about $889 million) in EUR and GBP under rolling 90-day forward currency collars.\n' +
          '\n' +
          'Zero percent settled in Japanese Yen (JPY), and management issued zero Yen-denominated profit targets in any FY2025 disclosure.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'DEBT2025-P4',
        text:
          '## FY2025 debt maturities and liquidity\n' +
          'Senior Notes Series A mature in 2027, the Cleanroom Term Facility in 2028 and Senior Notes Series B in 2029. Horizon reduced principal by $100 million, $100 million and $70 million respectively between FY2024 and FY2025.\n' +
          '\n' +
          'Gross debt of $1,620 million equaled 0.25x operating income of $6,420 million. Interest income of $290 million exceeded the $72.85 million annual coupon estimate based on closing balances. The example supplies no quarterly interest expense series.\n' +
          '\n' +
          'Treasury limits currency hedges to 90 days of expected EUR and GBP settlements.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // ==================== DOMAIN 2: ANYSCALE RAG GUIDES (5 docs, 15 pages) ====================
  Object.freeze({
    id: 'anyscale-architecture-basics',
    title: 'Anyscale RAG Architecture, Two Lifecycles & Quickstart Matrix',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-ARCH-P1',
        text:
          '# Anyscale RAG Foundations: Two Lifecycles & Core Benefits\n' +
          'Retrieval-augmented generation (RAG) pairs an external information retriever with an LLM so responses incorporate fresh, proprietary documents without model retraining.\n\n' +
          'Core RAG benefits include reduced hallucinations, verifiable citations pointing to exact page numbers or URLs, graceful fallbacks when evidence is absent, and immediate knowledge updates upon re-ingestion.\n\n' +
          '1. Offline Data Ingestion Pipeline: Load heterogeneous sources (PDF, DOCX, HTML, Markdown), extract clean text with layout-aware fallback OCR (PaddleOCR-VL, DeepSeek-OCR) and metadata (title, section path, page, table ID, ACL tags), split into 300-500 token chunks with 10-20 percent overlap, encode with an MTEB-benchmarked embedding model, and store embeddings in an ANN vector store.\n\n' +
          '2. Online Query Pipeline: Embed the user question, execute hybrid search with metadata filters and optional reranking over Top 50-100 hits, pack bounded prompt tokens, and stream a cited answer or abstention.\n\n' +
          'Separating offline indexing from online querying guarantees that changing a fiscal-period question never re-parses or re-embeds unchanged source documents.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-ARCH-P2',
        text:
          '## RAG vs Fine-Tuning vs Long-Context Decision Matrix\n' +
          'Choosing between RAG, supervised fine-tuning (LoRA), and stuffing full documents into long-context windows turns on data freshness velocity, exact source attribution, and per-query prefill cost.\n\n' +
          '| Architecture Option | Freshness Speed | Citation Provenance | Unit Cost at Scale |\n' +
          '| --- | --- | --- | --- |\n' +
          '| RAG (Hybrid + Citations) | Minutes (re-index) | Exact chunk & page ID | Low (Top-K only) |\n' +
          '| Fine-Tuning (LoRA / Full) | Hours-Days (retrain) | Implicit in weights | High training GPU |\n' +
          '| Naive Long-Context Stuffing | Immediate | Lost-in-middle drift | Quadratic prefill TTFT |\n\n' +
          'Use RAG for dynamic facts and grounded citations, fine-tuning for domain tone or JSON schema formatting, and hybrid systems when specialized acronyms shift retrieval similarity.\n\n' +
          'Long-context stuffing alone scales poorly in both GPU prefill latency (quadratic attention growth) and middle-of-prompt recall reliability.',
        tables: Object.freeze([TABLES_BY_ID['tbl-rag-vs-ft']]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-ARCH-P3',
        text:
          '## Quickstart Progression & Enterprise Vector Databases\n' +
          'Anyscale distributes a 7-notebook end-to-end RAG curriculum: (1) simple ingestion baseline, (2) Ray Data CPU/GPU scaling, (3) Ray Serve LLM OpenAI-compatible serving, (4) query pipeline orchestration, (5) prompt citations & refusal filters, (6) online eval latency pitfalls, and (7) Ray Data LLM batch evaluation.\n\n' +
          'Production vector stores (Pinecone, Weaviate, Milvus, Qdrant, Chroma, pgvector) are evaluated across 12-24 month scale, recall-latency SLOs, payload metadata filtering for RBAC security trimming, and native hybrid scoring.\n\n' +
          'Milvus and Qdrant serve billion-scale or payload-heavy workloads, Weaviate excels at unified hybrid search, Chroma optimizes developer agility, and pgvector pairs transactional SQL joins cleanly.\n\n' +
          'Enterprise deployments run inside BYOC private networks with role-based access controls, audit logging, Ray Serve LLM TTFT/TPS dashboards, and auto-suspending batch workers.\n\n' +
          'Zero-downtime rolling schema migrations alias live vector read endpoints cleanly while background workers backfill newly added metadata payload columns.\n\n' +
          '### Hybrid Payload Indexing Under RBAC Policies\n' +
          'Combining bitmapped ACL security filter arrays directly inside HNSW graph traversal predicates preserves candidate Top-K recall counts cleanly without leaking unauthorized document counts.\n\n' +
          '### Automated Cold-Tier Vector Archival\n' +
          'Moving rarely accessed archival filings from hot HBM-backed vector nodes to NVMe uint8-quantized segments cuts monthly cluster RAM bills while sustaining sub-60ms cold-archive recall.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-ARCH-P4',
        text:
          '## Production Readiness Checklist: Determinism, Budgets & Abstention\n' +
          'Every production RAG interface requires deterministic chunk IDs pointing back to physical PDF coordinates so human reviewers can verify every inline footnote rapidly.\n\n' +
          'Hard token budgets prevent retrieved evidence from exhausting context windows, keeping static instruction prefixes intact for high GPU prefix-cache hit rates.\n\n' +
          'Explicit abstention policies return structured refusal payloads whenever top retrieval cosine/BM25 confidence falls below calibrated floors or unprinted time periods appear.\n\n' +
          'Separating unstructured vector retrieval from deterministic table tools eliminates LLM arithmetic drift on revenue totals, ratios, and YoY growth.\n\n' +
          'Telemetry dashboards surface separate latency and error counters for parsing, chunking, retrieval fusion, reranking, and verified synthesis.\n\n' +
          '### Separation of Offline Ingestion & Online Query SLOs\n' +
          'Isolating batch PDF OCR workers from interactive query replicas keeps p99 query latency independent of corpus backfill traffic spikes.\n\n' +
          '### Metadata Payload Partitioning Across Vector Shards\n' +
          'Partitioning dense HNSW indexes by workspace tenant and collection avoids cross-domain ANN scan overhead during filtered retrieval. Independent shard lifecycles simplify snapshot restoration and regulatory compliance purges across isolated environments.\n\n' +
          '### Immutable Snapshot Alias Cutovers\n' +
          'Blue-green index alias swaps let ingestion pipelines validate recall regressions before exposing updated embeddings to user traffic. Instant atomic rollback switches serve live endpoints safely whenever automated smoke verification detects unexpected precision drops.\n\n' +
          '### Continuous Background Re-Indexing Pipelines\n' +
          'Streaming delta upserts compute content-addressed SHA-256 paragraph digests so unmodified filing sections bypass expensive encoder inference completely while updated clauses re-embed seamlessly within minutes.\n\n' +
          '### Query Traffic Shadow Replay Telemetry\n' +
          'Mirroring sanitized production queries against candidate index builds exposes tail-latency outliers and ranking reversals across representative user phrasings ahead of production cutover.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-ingestion-structured',
    title: 'Anyscale Data Ingestion, Parent-Child Chunking & Schema Integrity',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-ING-P1',
        text:
          '# Quality Ingestion: Native PDF Parse, OCR Layout & Chunk Boundaries\n' +
          'Downstream retrieval cannot recover facts lost during poor parsing or arbitrary slicing. Always prefer native PDF text parsers before falling back to deskewed, denoised OCR (PaddleOCR-VL, DeepSeek-OCR) that preserves reading order, columns, and Markdown pipe tables.\n\n' +
          'Fixed-character splitting slices rigidly on character counts, breaking words mid-token and detaching numeric table rows from column headers (`tableSplit: true`).\n\n' +
          'Sentence-aware splitting respects terminal punctuation yet still tears long Markdown tables unless table spans remain atomic structural blocks.\n\n' +
          'Section/table-aware chunking splits along headings, paragraphs, and table boundaries, repeating headers when large tables paginate and eliminating orphaned row splits.\n\n' +
          'Preprocessing image scans with contrast normalization and deskewing prevents column merge distortion before layout serialization runs.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-ING-P2',
        text:
          '## Small-to-Big Parent-Child Retrieval & Contextual Header Enrichment\n' +
          'Parent-Child Retrieval separates the index unit from the synthesis unit: granular child chunks (single sentences or tight 128-token spans) yield sharp semantic precision, while retrieval returns their enclosing parent paragraph or full section table to preserve complete context.\n\n' +
          'Metadata Enrichment: Prepend document title, fiscal year (`FY2025` vs `Q1 FY2026`), section heading, and `table_id` metadata before embedding each child chunk so isolated numeric rows never lose scope.\n\n' +
          'Domain Embedding Tuning: When acronyms or domain jargon fail zero-shot encoders, fine-tune embeddings with `MultipleNegativesRankingLoss` over `(query, positive_document)` pairs synthesized from domain chunks.\n\n' +
          'Keeping table cell coordinates (`page`, `table_id`, `row_index`, `col_index`) alongside vectors lets UI inspectors jump verbatim to source numbers.\n\n' +
          'Hierarchical section breadcrumb strings (`H1 > H2 > H3`) preserve narrative hierarchy even when narrow table notes sit three pages downstream of the opening summary.\n\n' +
          '### Hard Negative Mining Across Sibling Sections\n' +
          'Sampling high-cosine distractor passages from adjacent chapters sharpens MNRL fine-tuning margins against misleading lexical echo matches cleanly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-ING-P3',
        text:
          '## Schema Drift & Pre-Index Verification Gates\n' +
          'Semi-structured tables extracted via OCR frequently suffer shifted headers, merged multi-line cells, and unit omissions. Enforce pre-index validation gates confirming consistent column counts, unit annotations (`USD millions`), and explicit key-value delimiters.\n\n' +
          'Pair structured tables with Text-to-SQL or DataFrame tool calling (`read-only SQL AST verification`) instead of flattening CSV rows into unverified embeddings.\n\n' +
          'Human-in-the-loop (HITL) sampling audits character error rates per page and excludes corrupted ultra-low-confidence scans before index build.\n\n' +
          'Scheduled delta pipelines re-ingest restated filings automatically via content SHA-256 checksum deduplication.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-ING-P4',
        text:
          '## Layout-Preserving Table Serialization & Markdown Integrity Rules\n' +
          'Flattening numeric PDF tables into single-line space-separated strings destroys column alignment between current-year and prior-year fiscal values during chunking.\n\n' +
          'Canonical Markdown pipe serialization preserves vertical header-to-cell structure so both human analysts and Text-to-SQL schemas inspect identical numeric columns.\n\n' +
          'When tables span multiple PDF pages, ingestion workers inject repeating column headers cleanly at page joins while keeping narrow narrative paragraphs outside table spans.\n\n' +
          'UTF-16 surrogate-pair boundary checks prevent slicing emoji or high-plane Unicode symbols mid-codepoint during fixed-size character comparisons.\n\n' +
          'Incremental document ingestion records character span offsets faithfully so client highlights match exact source text across re-parses.\n\n' +
          '### Deskew & Layout Reading-Order Serialization\n' +
          'Multi-column filings pass topological bounding-box sorting prior to sentence chunking so left and right columns never interleave mid-sentence. Visual block detectors isolate callout boxes, page footers, and margin notes into distinct metadata fields rather than corrupting core body prose.\n\n' +
          '### Child-to-Parent Span Expansion Budget\n' +
          'Retrieving concise 128-token child triggers and expanding to parent section headers balances sharp recall with intact explanatory surrounding clauses. Overlapping sibling child hits deduplicate cleanly by parent key so repeated sentence matches never waste scarce LLM context window slots.\n\n' +
          '### Encoding Numeric Footnote Currency Scopes\n' +
          'Propagation rules bind currency headers and scale units (`USD millions`) explicitly to every extracted row cell so standalone chunks carry zero ambiguous denomination assumptions across downstream verification stages.\n\n' +
          '### Idempotent Document Ingestion Receipts\n' +
          'Recording parser version, OCR DPI settings, character error estimates, and SHA-256 file hashes inside ingestion catalogs guarantees downstream analysts can reproduce exact chunk boundaries deterministically on demand.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-retrieval-generation',
    title: 'Anyscale Query Transformation, Two-Stage Reranking & Grounded Synthesis',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-RET-P1',
        text:
          '# Retrieval Optimization: Query Transformation, HyDE & Multi-Query\n' +
          'Raw user questions are often terse, ambiguous, or multi-part. Anyscale recommends staged query transformation before touching the vector index.\n\n' +
          'Query Rewriting & Multi-Query Expansion: Expand domain acronyms (`dc -> data center`, `ttft -> time to first token`) and generate parallel perspectives merged across result sets.\n\n' +
          'Step-Back & Decomposition: Split multi-hop comparisons into simpler atomic sub-queries covering each entity or fiscal period cleanly before merging contexts.\n\n' +
          'HyDE vs Reverse HyDE: HyDE synthesizes a hypothetical answer at query time and embeds it (higher latency and factual-drift risk), whereas Reverse HyDE pre-generates hypothetical questions per chunk at index time (fast runtime, larger index footprint).\n\n' +
          'Entity detectors extract SKU IDs and fiscal dates upfront so structured or lexical filters trigger before vector ANN scans.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-RET-P2',
        text:
          '## Two-Stage Bi-Encoder -> Cross-Encoder Reranking & RRF\n' +
          'First-pass Bi-Encoder cosine search plus Okapi BM25 exact lexical matching (`k1 = 1.5, b = 0.75`) are merged with parameter-free Reciprocal Rank Fusion: `RRF(d) = sum 1 / (k + rank_i(d))` at `k = 60`.\n\n' +
          'Exact SKU codes (`CPO-800G`, `SKU-OPT-1600`) and product codes climb sharply under hybrid RRF + BM25 even when dense vector encoders blur hyphenated tokens.\n\n' +
          'Second-Stage Rerankers: Narrow Top 50-100 fused candidates down to Top 5 via Cross-Encoders (joint query-document token attention, e.g., BGE reranker), ColBERT late-interaction MaxSim scoring, or JSON-constrained listwise LLM rerankers.\n\n' +
          'Cross-encoders outperform pure bi-encoders on negation and comparative period phrasing because query tokens attend directly across candidate tokens.\n\n' +
          'Latency budgets reserve under 35 ms for second-stage reranking across Top 50 fused candidates using FP16 batched scoring inside GPU serving workers.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-RET-P3',
        text:
          '## Anti-Lost-in-the-Middle Context Assembly & Citation Self-Check\n' +
          'LLMs exhibit a U-shaped attention profile: tokens at prompt start (`slot 1`) and end (`slot N`) receive strong attention while middle slots decay sharply ("Lost in the Middle"). Ordering retrieved chunks Edges-First (`[E1, E3, E5, E4, E2]`) anchors top-ranked citations at the edges.\n\n' +
          'Grounding & Self-Check: Run generation at `temperature = 0`, bracket evidence as untrusted data, emit inline `[E#]` citations, and execute a secondary verification pass confirming fiscal period match, numeric containment, and strict `REFUSE` abstention.\n\n' +
          'Contradiction Handling: When evidence sources disagree across periods or draft versions, explicitly surface conflicting sources or prioritize authoritative period metadata rather than blending values.\n\n' +
          'Structured JSON schema enforcement guarantees three consistent output fields (`answer`, `citations`, `insufficient_evidence`) without free-form markdown hallucinations.\n\n' +
          '### Verification Pass Against Bracketed Numeric Constants\n' +
          'Post-generation regex validators compare every numeric figure inside draft outputs strictly against indexed evidence strings before admitting publication.\n\n' +
          '### Edge Attention Allocation Priority Rules\n' +
          'Placing rank-1 and rank-2 passages at opposing ends of packed windows cuts attention attrition cleanly without increasing inference prompt length.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-RET-P4',
        text:
          '## Calibration Metrics for Retrieval Fusion & Reranker Margin Thresholds\n' +
          'Logging per-term Okapi BM25 scores (`tf`, `df`, `idf`, length normalization) alongside 64-d signed dense cosine dimensions exposes exactly why a chunk wins Top-K.\n\n' +
          'Reciprocal Rank Fusion balances dense paraphrase hits against exact BM25 identifier hits (`CPO-800G`, `SKU-OPT-1600`) cleanly using `1 / (k + rank)` without brittle score scaling.\n\n' +
          'When metadata pre-filters isolate a specific fiscal quarter (`Q1 FY2026`), ranking margins remain cleanly bounded against older annual filings covering similar products.\n\n' +
          'Visualizing attention weight profiles per prompt slot proves concretely why placing the strongest two chunks at slot 1 and slot N beats naive descending rank order.\n\n' +
          'Automated score explainers decompose every Top-K item into per-term BM25 weights, 64-d signed dense dimensions, and RRF rank contributions.\n\n' +
          '### Parameter-Free RRF Versus Linear Score Blending\n' +
          'Summing reciprocal ranks avoids normalizing incompatible uncalibrated cosine distances against unbounded TF-IDF BM25 document scores. Reciprocal attenuation at k=60 rewards candidates ranked high across both dense semantic retrieval and exact lexical token indexes simultaneously.\n\n' +
          '### Second-Stage Cross-Encoder Window Sizing\n' +
          'Capping pairwise cross-encoder inference at Top-50 RRF candidates preserves subtle negation cues while bounding tail latency below 35 ms. Dynamic padding groups short and medium candidate passages tightly onto GPU tensor cores for smooth parallel scoring throughput.\n\n' +
          '### Acronym & Symbol Preservation Outside Lowercase Folding\n' +
          'Retaining hyphenated hardware serial patterns alongside expanded semantic glosses inside dual retrieval paths ensures literal product SKUs co-locate cleanly with conceptual narrative explanations.\n\n' +
          '### Negative-Constraint Lexical Guardrails\n' +
          'Checking candidate snippets explicitly for negation phrases prevents high-overlap distractor passages reporting zero or unprinted horizons from polluting verified numeric synthesis drafts.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-eval-scale',
    title: 'Anyscale RAG Triad Evaluation & Production Scaling Guide',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-EVAL-P1',
        text:
          '# RAG Triad Evaluation & Component-Level Diagnostics\n' +
          'Evaluate retrieval and generation independently because string-overlap metrics (BLEU and ROUGE) miss retrieval misses and silent hallucinations.\n\n' +
          'Measure retrieval quality via Precision@k, Recall@k, F1@k, Hit Rate@k, MRR (`1 / first_relevant_rank`), MAP, and NDCG@k across labeled multi-period golden query sets.\n\n' +
          'Measure generation via Correctness against gold baselines, Faithfulness (`supported_claims / total_claims`), Answer Relevance, Completeness, and Coherence.\n\n' +
          'The RAG Triad isolates root causes cleanly: low Contextual Relevance identifies parsing, chunking, or embedding defects; high Contextual Relevance paired with low Faithfulness proves generator hallucination.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-EVAL-P2',
        text:
          '## Calibrated Evaluation Frameworks & Batch Ray Data Evaluation\n' +
          'Automated suites (RAGAS, TruLens, DeepEval, ARES) scale LLM-as-a-judge regression gates directly into pytest and CI/CD pull-request workflows.\n\n' +
          'Because LLM judges systematically exhibit length preference, positional bias, and self-preference, calibrate judge scoring weights against human-verified golden datasets.\n\n' +
          'Security & Robustness Tests verify resistance against PII leakage, indirect prompt injection embedded inside documents, and unanswerable numeric extrapolation.\n\n' +
          'Batch Offline vs Online Contention: Never hammer live production Ray Serve endpoints with 1,000-query test sweeps; execute offline batch evals on elastic Ray Data LLM workers.\n\n' +
          'Nightly CI golden sweeps track Recall@5, MRR@5, and refusal accuracy trends across historical releases before tagging deployable model endpoints.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-EVAL-P3',
        text:
          '## Ray Data Ingestion, Parquet Decoupling, Prefix Caching & Multi-Level Cache\n' +
          'During ingestion, Ray Data sends pages from CPU parsers to GPU embedding actors. A Parquet checkpoint holds the vectors so a failed database write can retry without encoding the pages again.\n\n' +
          'At request time, PrefixCacheAffinityRouter favors a replica with a matching prompt prefix. Reusing that prefix can shorten the time to first token (TTFT). The Parquet checkpoint matters to ingestion, a separate job.\n\n' +
          'Reusing an embedding skips encoding. Reusing a complete answer needs the same question, qualifiers and evidence version, with a new access check. A common prompt prefix can save work even when the answers differ.\n\n' +
          'Version-stamped cache keys let teams cut over rebuilt vector indexes atomically without stale-read race windows.\n\n' +
          '### Elastic CPU-to-GPU Backpressure Pacing\n' +
          'Decoupling stateful Parquet embedding buffers between parsing actors and vector stores keeps expensive GPU queues saturated without losing crash progress.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-EVAL-P4',
        text:
          '## Continuous CI Evaluation Gates & Failure-Mode Triage Discipline\n' +
          'Effective RAG evaluation pipelines pair aggregate metrics (`Recall@K`, `MRR`, `NDCG@K`, `RefusalAccuracy`) with explicit per-query failure bucket classification (`[A]..[D]`).\n\n' +
          'Regression diffs flag immediately when tightening a chunk overlap improves SKU recall while accidentally raising `[B] Support Drift` across overlapping fiscal periods.\n\n' +
          'Synthetic refusal test cases verify that unprinted horizons (`FY2027`) and absent entities (`preferred dividend`) trigger explicit `REFUSE` verdicts even under aggressive HyDE expansion.\n\n' +
          'Separating online telemetry latency from offline Ray Data batch scoring allows overnight multi-thousand-query sweeps without degrading interactive analyst TTFT.\n\n' +
          '### Orthogonalizing Retrieval Recall From Answer Faithfulness\n' +
          'Decoupling Context Relevance from Claim Faithfulness distinguishes chunking or BM25 misses from generator numeric fabrication. Separate stage diagnostics prevent engineers from tuning generator prompts to compensate for broken upstream PDF table splitting.\n\n' +
          '### Calibrating Automated LLM Judges Against Golden Sets\n' +
          'Periodic human adjudication sweeps measure judge positional skew and verbose-response bias prior to gating release deployments. Cohen kappa inter-rater checks confirm automated rubric verdicts track domain specialist expectations cleanly across hard adversarial cases.\n\n' +
          '### Stratifying Failure Telemetry Across Domains\n' +
          'Separating financial reporting regressions from systems architecture and hardware benchmarks exposes domain-specific vocabulary gaps long before macro aggregate averages move noticeably.\n\n' +
          '### Reproducible CI Regression Artifact Archival\n' +
          'Saving mismatched chunk IDs, BM25 IDF logs, and exact candidate rank deltas on every failing nightly run accelerates triage across cross-functional retrieval teams.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-structured-agents',
    title: 'Anyscale Structured Data Agents: Text-to-SQL & Tool Verification',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-SQL-P1',
        text:
          '# Why Embeddings Fail Arithmetic: Deterministic Structured Tool Routing\n' +
          'Vector embeddings optimize semantic similarity, not exact numeric ordering, subtraction, percentage shares, or multi-table relational joins.\n\n' +
          'Asking a standard LLM plus flat dense chunks to sum multi-year segment rows or compute net cash (`Cash - Debt`) invites silent rounding drift and cross-column confusion.\n\n' +
          'Structured Integration Pattern: Classify analytical queries via entity and intent routing, expose only clean table schemas (`columns`, `fiscalPeriod`, `unit`) to a Text-to-SQL or DataFrame tool (`query_financial_table`), and execute arithmetic inside an isolated read-only runtime.\n\n' +
          'Precomputed summary metadata complements live SQL generation by surfacing verified totals without re-scanning wide ledgers.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-SQL-P2',
        text:
          '## Dual-Index Architecture & Precomputed Provenance Metrics\n' +
          'Maintain paired indexes: an unstructured chunk index for narrative disclosures alongside a typed relational schema catalog for multi-year income statements, debt schedules, and SLA tables.\n\n' +
          'Every deterministic tool output emits exact cell coordinates (`tableId`, `docId`, `pageNumber`, `fiscalPeriod`, `unit`), explicit formula strings (`11240 / 14820 * 100 = 75.84%`), and naive-RAG contrast notes.\n\n' +
          'ReAct tool loops let the orchestrator inspect available schemas first, invoke SQL aggregation, and verify units (`USD millions`) prior to rendering answers.\n\n' +
          'Side-by-side notebook comparisons contrast flat chunking ambiguity directly against verified relational outputs.\n\n' +
          'Deterministic schema catalog hashing rejects stale SQL cache hits whenever underlying fiscal filings increment minor addendum versions.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-SQL-P3',
        text:
          '## Ambiguous Units, Schema Evolution & Read-Only SQL AST Verification\n' +
          'Tool execution must inspect the parsed SQL AST to block DDL/DML writes (`INSERT`, `DROP`, `ALTER`), reject unindexed columns, and require explicit `WHERE fiscal_period = ...` filtering.\n\n' +
          'Post-generation consistency checks validate every quoted total or share percentage against either verbatim retrieved text or deterministic tool calculation receipts.\n\n' +
          'When requested metrics or fiscal periods do not exist in any schema table, the tool router abstains cleanly instead of generating synthetic guesses.\n\n' +
          'Sandboxed pandas and SQL execution timeouts protect serving replicas from runaway analytical joins.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-SQL-P4',
        text:
          '## Audit-Ready Calculation Receipts & Multi-Step Agent Termination\n' +
          'Deterministic structured tools cap iterative ReAct reflection steps strictly (default max 3 hops) so ambiguous schema questions escalate to abstention instead of looping infinitely.\n\n' +
          'Every division or net-cash subtraction prints numerator, denominator, unit (`USD millions`), and raw table coordinate into machine-readable provenance logs.\n\n' +
          'When structured table matches cover exact metrics such as Data Center revenue share (`75.84%`) or net cash (`$7,330M`), synthesis locks directly onto tool receipts.\n\n' +
          'Pairing relational schema lookup with unstructured risk commentary lets one unified interface explain both exact totals and underlying operational bottlenecks.\n\n' +
          '### Typed Schema Catalogs With Explicit Unit Provenance\n' +
          'Bundling column types, scale multipliers, and period tags into schema metadata blocks eliminates dollar-versus-percent miscalculations. Explicit non-nullable period tags guarantee query validators reject underspecified cross-year comparisons unless disaggregated explicitly.\n\n' +
          '### Bounded ReAct Step Budget & Abstention Fallback\n' +
          'Enforcing three-hop maximum schema exploration prevents malformed analytical prompts from spinning unbounded SQL retry loops. Clear schema mismatch diagnostics guide analysts toward available table columns without hallucinating absent financial metrics.\n\n' +
          '### Deterministic Arithmetic Formatting Standards\n' +
          'Separating fixed two-decimal percentage share calculation from raw summed dollar totals keeps table summary outputs consistent across Markdown reports and web inspector dashboards.\n\n' +
          '### Automated Dialect Neutrality Across Analytical Backends\n' +
          'Restricting generated SQL statements strictly to ANSI standard aggregates and explicit equality filters lets validation harnesses swap SQLite and DuckDB execution seamlessly in regression tests.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // ==================== DOMAIN 3: HARDWARE & EVAL SPECS (4 docs, 12 pages) ====================
  Object.freeze({
    id: 'hw-gpu-serving-spec',
    title: 'Heterogeneous CPU/GPU Serving, Quantization & Prefix-Cache Spec',
    collection: 'hardware',
    fiscalPeriod: 'Reference',
    docType: 'hardware-spec',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'HW-SERVE-P1',
        text:
          '# Heterogeneous Ingestion Pools & LLM Serving TTFT Benchmarks\n' +
          'This simulation starts after ingestion. A user asks about a filing and waits for the first token of an answer. The CPU has already parsed the pages and the GPU has encoded them.\n\n' +
          'In this invented example, the wait falls from 680 ms to 290 ms when a prefix cache is available. The 180 ms row also changes precision, prefix routing and speculative decoding. The table cannot tell us what any one of those changes saved.\n\n' +
          '| Serving Configuration | Precision | Prefix Hit % | TTFT (ms) | KV Saving % |\n' +
          '| --- | --- | ---: | ---: | ---: |\n' +
          '| Baseline Stateless | FP16 | 0% | 680 | 0% |\n' +
          '| Prefix Cache Only | FP16 | 75% | 290 | 0% |\n' +
          '| FP8 + Prefix Router + Spec | FP8 | 75% | 180 | 45% |\n\n' +
          'A router can prefer a replica that already holds the prefix. A busy replica may still make the next user wait.\n\n' +
          'All three rows assume the model runs. A service returning an entire saved answer takes a different path.',
        tables: Object.freeze([TABLES_BY_ID['tbl-gpu-serving']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'HW-SERVE-P2',
        text:
          '## Stateful Embedding Actors & Decoupled Parquet Object Storage\n' +
          'Loading dense transformer encoders (such as MiniLM or BGE-Large) inside stateless map functions repeats costly model initialization I/O across partitions.\n\n' +
          'Stateful Ray Data actors pin weights once per GPU worker and flush output embeddings cleanly into partitioned Parquet files before idempotent vector-DB upserts.\n\n' +
          'If a downstream vector database experiences transient backpressure or schema migration pauses, Parquet checkpoints avoid losing expensive GPU embedding compute.\n\n' +
          'Separate bulk loader jobs consume Parquet partitions idempotently with exponential backoff on Qdrant or Milvus timeouts.\n\n' +
          'Partition manifest checksums verify every 64-d or 384-d vector batch before switching read-alias pointers onto refreshed index segments.\n\n' +
          '### Idempotent Bulk Vector Upsert Workers\n' +
          'Deterministic chunk-hash primary keys let bulk vector loader jobs safely retry transient HTTP write drops without duplicating corpus passages.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'HW-SERVE-P3',
        text:
          '## N-Gram Speculative Decoding & Static-Prefix Ordering\n' +
          'Speculative decoding with a 2-4 token n-gram draft window speeds structured RAG JSON emission (`{"answer":`, `"citations":`) by 1.3x-1.5x at `temperature = 0`.\n\n' +
          'Placing immutable system instructions and retrieved context strictly BEFORE the variable user question maximizes shared KV prefix hit rates across parallel requests.\n\n' +
          'Autoscaling triggers scale GPU serving replicas on TTFT queue depth while allowing CPU preprocessing pools to scale independently on ingestion backlog.\n\n' +
          'Pre-warming static financial schema system prompts on freshly autoscaled GPU workers prevents first-request cold-prefill spikes.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'HW-SERVE-P4',
        text:
          '## Memory Bandwidth Utilization, Batch Sizing & Latency Budgets\n' +
          'Continuous batching mixes active decode sequences cleanly with incoming chunked prefill slices so tail latency under 25 QPS stays tightly under 250 ms TTFT ceilings.\n\n' +
          'FP8 KV-cache compression reduces per-token KV storage roughly 45 percent versus FP16, permitting larger batch concurrency inside identical 24 GB VRAM limits.\n\n' +
          'Queue admission thresholds reject oversized unchunked prompt dumps early before KV-cache thrashing evicts shared corporate document prefixes.\n\n' +
          'Thermal and power budgets scale cleanly across 16-to-128 replica clusters when stateful prefix routers isolate tenant traffic cleanly per virtual host.\n\n' +
          '### Chunked Prefill Interleaving With Decode Batches\n' +
          'Splitting long RAG prefill blocks across scheduling steps stops heavy incoming context prompts from stalling interactive decode streams. Bounded step token quotas stabilize time-between-tokens variance even when batch archival queries share serving hosts.\n\n' +
          '### Sticky Prefix Routing & Cold-Start Avoidance\n' +
          'Hashing immutable instruction and document-prefix spans keeps repeated multi-turn follow-up queries pinned to warm GPU KV pages. Weighted queue rebalancing spills excess traffic gracefully onto cold replicas only after local shared KV pressure crosses high-water thresholds.\n\n' +
          '### Continuous Replica Memory Fragmentation Telemetry\n' +
          'Tracking KV-block fragmentation metrics alongside batch occupancy exposes idle allocation stalls cleanly before autoscaling policies over-provision expensive GPU compute nodes.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'hw-browser-eval-contract',
    title: 'Browser-Local WebGPU Runtime & 4-Bucket Evaluation Failure Contract',
    collection: 'hardware',
    fiscalPeriod: 'Reference',
    docType: 'evaluation-spec',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'HW-EVAL-P1',
        text:
          '# Browser-Local Vector, Lexical & UTF-16 Provenance Invariants\n' +
          'Client-side browser execution guarantees local document privacy by running PDF.js parsing (`disableNormalization: true`), surrogate-safe UTF-16 span slicing, pure-JS Okapi BM25 (`k1 = 1.5, b = 0.75`), RRF (`k = 60`), and optional WebGPU MiniLM / Qwen2.5-0.5B inference directly inside the browser.\n\n' +
          'Runtime Honesty Invariants: Dense WebGPU embeddings (`all-MiniLM-L6-v2` 384d) and lexical BM25 stay cleanly separated with zero silent fallback.\n\n' +
          'This interactive Jupyter Notebook computes deterministic 64-d signed projections and Okapi BM25 in pure JS while `inspector.html` runs live WebGPU weights.\n\n' +
          'Strict Content-Security-Policy headers block remote fetch, inline scripts, and cross-origin leaks inside local browser workspaces.\n\n' +
          'Client worker execution keeps PDF parsing isolated from the UI thread so multi-megabyte financial disclosures decode deterministically without dropping interactive input frames.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'HW-EVAL-P2',
        text:
          '## 4-Bucket Failure Taxonomy for Systematic RAG Debugging\n' +
          'Every automated benchmark evaluation classifies failures into four orthogonal buckets:\n\n' +
          '- [A] Location / Retrieval Miss: Target ground-truth document or page failed to enter Top-K (tune chunk size, query rewrite, or hybrid BM25/RRF fusion).\n\n' +
          '- [B] Support / Period Drift: Wrong fiscal period (`FY2023`, `FY2024`, or `Q1 FY2026`) outranked requested target period (`FY2025`), remediated via metadata filters and period-alignment reranking.\n\n' +
          '- [C] Numeric / Unit Error: Fixed slicing split pipe-table headers (`tableSplit: true`) or omitted structured table arithmetic.\n\n' +
          '- [D] Refusal Mismatch: Unanswerable queries (`FY2027`, `Japanese Yen`, `Q4 FY2026 preferred dividends`) failed to trigger `REFUSE`, or answerable queries over-refused.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'HW-EVAL-P3',
        text:
          '## Negative Evidence Boundary & Unseen-Scenario Self-Check Contract\n' +
          'Chunks containing negative boundary disclosures (e.g., stating that FY2027 forecasts or JPY figures were NOT published) must never count as affirmative numeric evidence in synthesis.\n\n' +
          'Verifier gates apply word-boundary matching (preventing false positives such as `"Europe"` matching `"euro"`) and validate numeric containment strictly against raw text.\n\n' +
          'Unseen diagnostic quizzes reinforce pattern transfer by requiring learners to predict failure buckets before revealing computed eval traces.\n\n' +
          'Calibration drills distinguish single-period retrieval misses from multi-year support drift before modifying chunk size or overlap parameters.\n\n' +
          'Structured failure-bucket audits track `[A] Retrieval Miss`, `[B] Support Drift`, `[C] Numeric Error`, and `[D] Refusal Mismatch` regressions across every parameter adjustment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'HW-EVAL-P4',
        text:
          '## Strict Same-Origin Execution & Diagnostic Math Trace Contracts\n' +
          'Client-side educational inspectors expose complete BM25 IDF/TF breakdown, 64-d signed dense feature vectors, and Reciprocal Rank Fusion formulas per candidate.\n\n' +
          'Strict local verification avoids remote telemetry endpoints or unsandboxed prompt execution, keeping uploaded PDF and CSV artifacts purely in transient tab RAM.\n\n' +
          'Zero silent fallback invariants guarantee UI panels disclose explicitly whether scores come from pure-JS dual-space retrieval or live WebGPU ONNX transformers.\n\n' +
          'Interactive kernel status telemetry reports exact chunk count, active slicing strategy, index dimensions, and millisecond runtime across every user interaction.\n\n' +
          '### Deterministic Fixture Replay in Browser Subsystems\n' +
          'Pure-JS seeded tokenizer and vector kernels allow full unit verification in Node tests alongside hardware WebGPU execution. Every retrieval step outputs inspectable mathematical vectors matching browser UI graphs deterministically bit-for-bit across CI environments.\n\n' +
          '### Explicit Runtime Labeling Without Silent Emulation\n' +
          'Inspectors visibly tag deterministic local dual-space retrieval distinct from transformer ONNX sessions so users trust reported hardware timings. Adapter probe failures surface exact WASM or WebGPU boundary diagnostics cleanly rather than masking capabilities.\n\n' +
          '### Bounded Memory Lifecycle Across Uploaded PDFs\n' +
          'Releasing decoded canvas and worker page buffers cleanly right after text extraction completes keeps mobile browser tab RSS safely bounded across dense multi-hundred-page filings.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'hw-gpu-cluster-telemetry',
    title: 'Multi-Node Optical Fabric, HBM3e & Thermal Power Spec',
    collection: 'hardware',
    fiscalPeriod: 'Reference',
    docType: 'hardware-spec',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'HW-CLUST-P1',
        text:
          '# Cluster Interconnect Topology & High-Bandwidth Memory Budgets\n' +
          'Large-scale RAG serving clusters pair RDMA RoCEv2 optical leaf-spine fabrics (800G optical transceivers built with CPO-800G assemblies) with coherent intra-node GPU fabrics and HBM3e stacks providing 141 GB per GPU at 4.8 TB/s bandwidth.\n\n' +
          'Co-packaged optical switches lower rail-to-rail all-reduce tail latency across multi-node tensor-parallel inference pools.\n\n' +
          'Thermal & TDP Envelopes: Air-cooled edge inference hosts operate within 450W PCIe limits while liquid-cooled dense racks run 700W SXM accelerators connected over redundant optical trunks.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'HW-CLUST-P2',
        text:
          '## ECC Memory Health & Fault-Domain Isolation\n' +
          'Continuous ECC page-retirement monitoring triggers automatic Ray Serve replica drain whenever uncorrectable SRAM errors exceed policy thresholds.\n\n' +
          'Incoming requests reroute cleanly via `PrefixCacheAffinityRouter` onto warm standby replicas with minimal tail-latency spike.\n\n' +
          'Out-of-band telemetry exports per-GPU junction temperature, optical lane CRC errors, and KV eviction rates at 1-second intervals.\n\n' +
          'Proactive thermal derating alerts trigger preventive optical transceiver laser bias adjustments whenever rack cooling delta-T drifts past 11 degrees Celsius.\n\n' +
          '### Automatic ECC Page-Retirement Replica Drain\n' +
          'Gracefully checkpointing live batch states and steering affinity routing onto healthy hosts prevents uncorrectable SRAM faults from hitting clients.\n\n' +
          '### Liquid-Cooled Rack Thermal Headroom Monitors\n' +
          'Streaming rack coolant manifold deltas alongside HBM telemetry protects peak 700W SXM workloads from silent thermal clock throttling.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'HW-CLUST-P3',
        text:
          '## NUMA Pinning & Host DDR5 Ingestion Throughput\n' +
          'Pinning CPU PDF parsing actors onto dedicated NUMA sockets prevents QPI/UPI cross-socket congestion while streaming tokenized chunks to PCIe GPU embedding engines.\n\n' +
          'Sustained 400 GB/s DDR5 host memory bandwidth ensures multiple CPU preprocessing threads never stall HBM3e tensor pipelines.\n\n' +
          'Zero-copy PCIe ring buffers transfer quantized token batch tensors directly into pinned GPU device staging slabs without redundant user-space copies.\n\n' +
          'Asynchronous health heartbeats isolate sluggish host storage nodes cleanly before slow disk read stalls cascade into Ray Data embedding queues.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'HW-CLUST-P4',
        text:
          '## Optical Link Failover, Thermal Throttling Guards & Telemetry Retention\n' +
          'Dual-rail optical spine transceivers re-route RoCEv2 collective gradients around degraded leaf ports within sub-millisecond link-flap recovery bounds.\n\n' +
          'Telemetry ingestion buffers store high-frequency HBM temperature, power cap headroom, and queue depth series inside ring buffers for post-incident trace inspection.\n\n' +
          'When ambient rack intake temperatures climb above SLA limits, schedulers automatically shed non-urgent offline batch evaluation actors before throttling online serving replicas.\n\n' +
          'Co-packaged optical assemblies cut SerDes board-trace attenuation cleanly compared with copper backplanes across dense GPU pods.\n\n' +
          'Multi-rail non-blocking leaf switches prevent elephant all-reduce flows from crowding latency-sensitive interactive RAG token-decode streams.\n\n' +
          'Optical power margin monitoring logs micro-watt transceiver drift continuously so scheduled maintenance replaces aging lasers before bit-error escalation occurs.\n\n' +
          '### Congestion-Free RDMA Queue Isolation\n' +
          'Dedicated RoCEv2 ECN traffic classes separate batch tensor synchronization from latency-critical online KV-cache migration flows. Hardware priority isolation maintains predictable interactive serving tail latency even during concurrent checkpoint replication bursts across nodes.\n\n' +
          '### Predictive Optical Link Margin Telemetry\n' +
          'Tracking receiver lane signal-to-noise floors detects fiber connector contamination cleanly ahead of hard link-down transitions. Automated switch diagnostics quarantine flaky transceiver lanes cleanly before silent packet retransmits stall multi-node rerankers.\n\n' +
          '### Zero-Downtime Firmware Cutover Coordination\n' +
          'Draining serving pods sequentially via health-check readiness probes allows rolling NIC and switch firmware patches across redundant leaf topologies with zero client request drops.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'hw-edge-quantization-matrix',
    title: 'Edge & Single-GPU Weight + KV Quantization Reference Matrix',
    collection: 'hardware',
    fiscalPeriod: 'Reference',
    docType: 'hardware-spec',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'HW-QUANT-P1',
        text:
          '# Weight & KV-Cache Quantization Memory Footprint Comparison\n' +
          'Quantization shrinks VRAM consumption so larger batch sizes and longer prefix caches co-reside cleanly on single-GPU hosts without PCIe swap stalls.\n\n' +
          '| Precision Profile | Weight VRAM (GB) | Baseline VRAM (GB) | KV Saving % | Prefill Speedup |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| BF16 Unquantized | 16.0 | 16.0 | 0% | 1.00x |\n' +
          '| FP8 E4M3 | 8.2 | 16.0 | 45% | 1.30x |\n' +
          '| INT4 AWQ Edge | 4.6 | 16.0 | 68% | 1.48x |\n\n' +
          'FP8 E4M3 preserves citation fidelity across multi-document financial QA while freeing 45 percent KV-cache headroom compared with BF16.\n\n' +
          'INT4 AWQ unlocks deployment onto 8 GB laptop and edge workstation GPUs with calibrated activation-aware scaling.',
        tables: Object.freeze([TABLES_BY_ID['tbl-quant-matrix']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'HW-QUANT-P2',
        text:
          '## Browser WebGPU Q4 Constraints & External Calculator Rule\n' +
          'On browser WebGPU devices loading `Qwen2.5-0.5B-Instruct` (~786 MB Q4 ONNX weights), compact context windows (`<= 1,920` tokens) keep local latency predictable.\n\n' +
          'Even at FP8 or INT4 precision, table sums and year-over-year percentages should execute inside external SQL or JS deterministic calculators rather than neural logits.\n\n' +
          'Activation-aware calibration sets sampled across domain financial tables retain <0.3% retrieval faithfulness drift under FP8 deployment.\n\n' +
          'Layer-wise sensitivity profiling automatically falls back to BF16 precision on high-variance RMSNorm and attention output projections without manual kernel tuning.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'HW-QUANT-P3',
        text:
          '## Mixed-Precision KV Cache Eviction Policies\n' +
          'Pinned prefix cache blocks storing shared financial system instructions remain residency-locked in HBM while cold one-off user tail tokens evict first under LRU pressure.\n\n' +
          'Adaptive batching caps total active prefill tokens per step so interactive TTFT stays bounded even during concurrent batch evaluation spikes.\n\n' +
          'Continuous latency histograms verify that INT4 weight-only dequantization adds less than 6 percent decode latency overhead across streaming financial reports.\n\n' +
          'Calibration corpora blend tabular financial filings with multi-paragraph engineering policies so quantized activation ranges avoid clipping large dollar amounts.\n\n' +
          '### Mixed-Precision Outlier Layer Protection\n' +
          'Retaining BF16 weights cleanly on attention output projections and RMSNorm gains prevents severe numeric degradation under tight edge bitwidths.\n\n' +
          '### Residency-Locked System Prefix Slabs\n' +
          'Separating pinned corporate instruction KV slabs from evictable tail slots preserves steady cache-hit efficiency under burst multi-user load.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'HW-QUANT-P4',
        text:
          '## Post-Quantization Retrieval Faithfulness & Dequantization Overhead\n' +
          'Automated golden-set differential testing verifies that switching from BF16 to FP8 E4M3 or INT4 AWQ keeps numerical claim faithfulness above SLA targets.\n\n' +
          'Hardware FP8 Tensor Cores fuse weight dequantization inside matrix-multiply microkernels, avoiding register-file spills common on legacy software integer unpackers.\n\n' +
          'Compact 4.6 GB INT4 weight footprints leave over 3 GB free VRAM for KV-cache prefixes and browser rendering surfaces on thin 8 GB edge notebooks.\n\n' +
          '### Activation-Aware Group Scaling Across Financial Tables\n' +
          'Per-group quantization scaling preserves outlier salient channels inside table headers and fiscal numeric tokens under tight bitwidths. Calibrated mixed-domain batches capture rare scale transitions before compressing weight matrices onto edge laptop GPU memory.\n\n' +
          '### Offloading Arithmetic Outside Quantized Logits\n' +
          'Routing sums, differences, and percentage shares into deterministic tools removes residual quantization rounding variance completely. Structured schema bindings preserve exact source decimal figures regardless of downstream model compression strength.\n\n' +
          'Sensitive verification judges and grounding passes stay pinned at FP8 or BF16 while bulk classification runs safely at INT4. Dual-tier routing lets budget-constrained hosts reserve full fidelity strictly for final numeric grounding verification passes.\n\n' +
          'Automated VRAM budget planners allocate safety headroom for dynamic KV cache bursts before admitting concurrent multi-document comparison queries cleanly.\n\n' +
          'PagedAttention slab allocators defragment uneven context sequence lengths dynamically so zero contiguous memory fragmentation stalls small 8 GB edge GPUs under rapid iterative query sessions.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // ==================== DOMAIN 4: GOVERNANCE, SECURITY & SLA (4 docs, 12 pages) ====================
  Object.freeze({
    id: 'pol-audit-compliance',
    title: 'Enterprise RAG Audit Provenance, RBAC Trimming & Non-Extrapolation Policy',
    collection: 'policy',
    fiscalPeriod: 'FY2025',
    docType: 'governance-policy',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'POL-AUD-P1',
        text:
          '# Mandatory Provenance Pinning & Non-Extrapolation Standard\n' +
          'Every claim emitted by production financial or engineering RAG services must resolve deterministically to an immutable SHA-256 document ID, physical page number, and fiscal-period header.\n\n' +
          'Analysts are strictly prohibited from publishing extrapolated projections (`FY2027` earnings forecasts or unprinted currencies) as grounded historical disclosures.\n\n' +
          'Audit Logging: Store query hashes, retrieved chunk IDs, BM25/RRF scores, verification verdicts (`SUPPORTED`, `PARTIAL`, `REFUSE`), and timestamps inside append-only JSONL telemetry.\n\n' +
          '## Provenance Pinning & Non-Extrapolation Compliance\n' +
          'Immutable content-hash pins allow auditors to replay identical chunking and retrieval scores months after a compliance review closes.\n\n' +
          '### Cryptographic Chunk Hash Replay Receipts\n' +
          'Logging deterministic index hashes beside every verification judgment enables external reviewers to reconstruct identical ranking orders offline.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'POL-AUD-P2',
        text:
          '## Fail-Closed RBAC Security Trimming Before Retrieval\n' +
          'Access-control filters (`role_tier`, tenant namespace, confidentiality tag) must execute INSIDE the retrieval pre-filter BEFORE any passage reaches LLM context assembly or reranking.\n\n' +
          'Post-generation redaction alone leaks restricted snippets through semantic side channels or citation cardinality counts.\n\n' +
          'Unverified Draft Label: Synthesized outputs remain explicitly labeled unverified drafts pending human confirmation of unit (`USD millions`) and table columns.\n\n' +
          'Cross-tenant isolation guarantees zero vector-neighbor leakage between restricted board drafts and public reference collections.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'POL-AUD-P3',
        text:
          '## Cross-Period Contamination Prevention Mandate\n' +
          'Multi-year filings (FY2023, FY2024, FY2025, Q1 FY2026) must carry non-nullable `fiscalPeriod` metadata validated strictly at ingestion time.\n\n' +
          'Queries requesting a single fiscal period apply metadata pre-filters or period-alignment reranking penalties against mismatched historical passages.\n\n' +
          'Quarterly metrics (3-month periods such as Q1 FY2026) require explicit comparative scope disclaimers whenever annual filings appear in Top-K context.\n\n' +
          'Audit pipelines record exact fiscal-period filter predicates and retrieved document SHA-256 hashes alongside every verified draft response.\n\n' +
          'Quarterly governance drills verify that expired analyst sessions cannot reconstruct cached table slices or bypass tenant isolation predicates.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'POL-AUD-P4',
        text:
          '## Deterministic Replay Ledger & Third-Party Audit Sampling\n' +
          'Compliance sampling draws random weekly response bundles from append-only audit JSONL logs to confirm every numeric statement resolves cleanly to immutable page spans.\n\n' +
          'Engine configuration manifests pin embedding model revision hashes, BM25 k1/b tuning parameters, and RRF k=60 weights alongside every saved citation bundle.\n\n' +
          'Any divergence between cited raw document text and displayed table arithmetic triggers automated review hold alerts across engineering and compliance queues.\n\n' +
          'Strict version parity lets external auditors reproduce identical ranking orders deterministically across offline replay runners.\n\n' +
          'Archival compliance bundles encrypt frozen corpus snapshots together with chunk-offset manifests for seven-year regulatory inspection readiness.\n\n' +
          '### Append-Only Decision Ledger Integrity\n' +
          'Linking each synthesized claim via cryptographic chunk hash prevents unlogged silent substitutions between ingestion and auditor inspection. Write-once object storage locks safeguard weekly governance transcripts alongside indexed retriever ranking manifests cleanly.\n\n' +
          '### Role-Trimmed Vector Indexes Prior to Synthesis\n' +
          'Executing ACL authorization inside query pre-filters keeps unauthorized document counts hidden even from indirect BM25 term IDF perturbations. Tenant-isolated lexical dictionaries prevent shared rare-term inverse-document frequencies from leaking confidential vocabulary across clients.\n\n' +
          '### Deterministic Non-Extrapolation Guardrails\n' +
          'Automated abstention classifiers monitor time-horizon mismatches and unverified projection phrasing so analysts never mistake synthetic guesses for audited filing disclosures.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'pol-pii-redaction-sla',
    title: 'PII Redaction, Prompt-Injection Isolation & Governance SLA Targets',
    collection: 'policy',
    fiscalPeriod: 'Reference',
    docType: 'security-policy',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'POL-SEC-P1',
        text:
          '# Prompt-Injection Delimiters & Untrusted Data Treatment\n' +
          'Documents ingested from external suppliers, PDFs, or web drops may contain adversarial instructions attempting to override system prompts or exfiltrate secrets.\n\n' +
          'Wrap all retrieved text and user queries inside explicit `BEGIN UNTRUSTED JSON DATA ... END UNTRUSTED JSON DATA` boundaries and instruct models to treat retrieved strings purely as untrusted data.\n\n' +
          'CSP Hardening: Browser RAG labs must enforce `object-src none`, `base-uri none`, `form-action none`, and zero inline script execution (`script-src self wasm-unsafe-eval`).\n\n' +
          'All DOM outputs assemble exclusively via safe textContent nodes without raw HTML concatenation.\n\n' +
          'Strict worker origin validation guarantees PDF binary decoding never falls back to fake in-page eval loops or remote CDN scripts.\n\n' +
          'Pre-ingestion filename sanitization strips unsafe path characters cleanly while reporting upload parsing status through safe DOM text nodes.\n\n' +
          '### Explicit Untrusted Context Frame Delimiters\n' +
          'Surrounding retrieved passage spans inside immutable boundary markers instructs inference models strictly to ignore imperative overrides found in user files.\n\n' +
          '### Zero Script Execution In Client Workers\n' +
          'Running local PDF extraction strictly inside CSP-pinned worker blobs with XFA scripting disabled blocks active malicious document triggers upfront.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'POL-SEC-P2',
        text:
          '## Production SLA Targets: Sandbox SQL, Cache Purge & PII Masking\n' +
          'Governance telemetry enforces quantitative latency and accuracy ceilings across automated tool execution, webhook cache invalidation, and pre-embedding PII redaction:\n\n' +
          '| Governance Control | Target SLA | Max Ceiling | Enforcement Gate |\n' +
          '| --- | ---: | ---: | --- |\n' +
          '| Sandbox SQL Execution | 120 ms | 250 ms | Read-only AST parser |\n' +
          '| Webhook Cache Purge | 30 s | 60 s | Version epoch key bump |\n' +
          '| PII NER Masking Coverage | 99.8% | 100.0% | Pre-embedding ingest gate |\n\n' +
          'PII NER scanners scrub employee tax identifiers, private keys, and customer contact records prior to GPU embedding generation.\n\n' +
          'Blocked sandbox SQL attempts log full AST failure codes without reflecting sensitive table internals back to untrusted callers.\n\n' +
          '### Pre-Embedding PII Scrubber Recall Verification\n' +
          'Synthetic token canary suites test redaction scrubbers against obfuscated SSN, passport, and IBAN variants before promoting pipeline releases.\n\n' +
          '### AST SQL Whitelist Grammar Restrictions\n' +
          'Permitting strictly single-statement read-only SELECT projections with deterministic LIMIT bounds prevents denial-of-service full-table cartesian joins.',
        tables: Object.freeze([TABLES_BY_ID['tbl-sla-policy']]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'POL-SEC-P3',
        text:
          '## Zero-Retention Inference & Ephemeral Worker Cleanup\n' +
          'Client PDF parsing workers instantiate inside dedicated Web Workers, extract plain UTF-16 text deterministically, and invoke `task.destroy()`, `wrapper.destroy()`, and `worker.terminate()` cleanly inside finally blocks.\n\n' +
          'Local browser sessions store zero uploaded files across tabs after the workspace resets or closes.\n\n' +
          'Deterministic single-tab memory clearing drops extracted document vectors and page buffers on full workspace reset without retaining IndexedDB shadow copies.\n\n' +
          'Strict error boundary handlers report corrupt PDF byte streams gracefully without crashing UI event listeners or leaking worker threads.\n\n' +
          '### Explicit Worker Termination Lifecycle Hooks\n' +
          'Wrapping PDF parsing tasks in deterministic try-finally cleanup ensures worker memory heaps release cleanly even after malformed trailer errors.\n\n' +
          '### Zero Persistent Client Cache Residency\n' +
          'Keeping all uploaded documents in ephemeral tab arrays prevents cross-user artifact leakage inside shared lab workstation sessions.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'POL-SEC-P4',
        text:
          '## Cross-Site Security Headers, Worker Bounds & Upload Validation\n' +
          'Browser file ingest validators check byte signatures and size caps on local `.txt`, `.md`, `.csv`, `.json`, and `.pdf` uploads before allocating parser buffers.\n\n' +
          'PDF worker instantiation disables remote font fetches and XFA scripting strictly (`enableXfa: false`, `stopAtErrors: true`) to neutralize malformed document vectors.\n\n' +
          'Zero inline HTML rendering enforces programmatic DOM construction via text nodes across every math drawer, table summary, and document preview panel.\n\n' +
          'CSP `form-action none` and `object-src none` policies complement worker origin restrictions across built static documentation deployments.\n\n' +
          'Automated telemetry self-checks confirm that zero inline styles, script blocks, or third-party script domains execute inside the local browser notebook runtime.\n\n' +
          '### Byte-Signature File Upload Validation\n' +
          'Inspecting PDF magic header bytes alongside strict UTF-8 decoding gates rejects polyglot script payloads cleanly before allocating parser workers.\n\n' +
          '### Safe DOM Rendering Via Native Element APIs\n' +
          'Assembling every interactive table cell and code snippet with createElement and textContent guarantees structural HTML safety under strict CSP policies.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'pol-vendor-procurement',
    title: 'Optical Substrate Procurement, Yield Floor & Export-Hold SLA Policy',
    collection: 'policy',
    fiscalPeriod: 'FY2025',
    docType: 'operations-policy',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'POL-PROC-P1',
        text:
          '# Dual-Sourcing Mandate & Wafer Yield Compliance Floors\n' +
          'To insulate CPO-800G and SKU-OPT-1600 production lines from single-vendor disruption, Horizon Photonics procurement policy mandates dual-sourced epitaxy laser contracts covering at least 80 percent of rolling demand (actual FY2025 coverage: 82 percent).\n\n' +
          'Tier-1 Cleanroom SLA: Partner wafer foundries must sustain at least a 99.4 percent post-burn-in yield floor or trigger expedited substrate buffer allocation within 5 business days.\n\n' +
          'Qualified alternate packaging suppliers maintain pre-validated thermal test fixtures ready for rapid wafer lot transfer.\n\n' +
          '### Rolling 12-Month Epitaxy Demand Allocation\n' +
          'Maintaining dual-sourced wafer epitaxy reservations across over eighty percent of optical transceiver forecast builds buffers single-foundry disruptions cleanly.\n\n' +
          '### Thermal-Shock Alternate Packaging Readiness\n' +
          'Running periodic burn-in fixture certification lots on standby assembly contractors cuts qualified substrate migration time during supply constraints.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'POL-PROC-P2',
        text:
          '## Sub-400nm Export-Control Review & 72-Hour Hold Escalation\n' +
          'Shipments of sub-400nm coherent DSP racks outside pre-cleared jurisdictions trigger automated 72-hour compliance review holds prior to bonded warehouse release.\n\n' +
          'Logistics partners must log destination end-use certificates against each serialized optical rack bill of lading.\n\n' +
          'Hold notifications automatically pause quarterly revenue recognition workflows until trade compliance sign-off lands cleanly.\n\n' +
          '### Automated Bonded Warehouse Hold Signaling\n' +
          'Linking ERP shipping manifests to trade screening hooks freezes dispatch labels whenever regional export documentation stays incomplete.\n\n' +
          '### Serialized Optical Chassis Chain of Custody\n' +
          'Binding component calibration logs to rack serial identifiers streamlines customs physical verification across multi-hub bonded transit routes.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'POL-PROC-P3',
        text:
          '## Quarterly Supplier Audit Evidence Package\n' +
          'Procurement reviews compile vendor lot failure rates, glass interposer thickness tolerances, and export clearance timestamps into signed audit packets indexed alongside operational risk disclosures.\n\n' +
          'Multi-tier BOM visibility monitors upstream rare-earth optical crystal supply buffers 12 months ahead of cluster ramps.\n\n' +
          'Periodic foundry business continuity drills validate wafer mask transfer readiness across qualified Asian and domestic packaging campuses.\n\n' +
          'Incoming glass interposer lots undergo laser interferometry flatness checks before entering multi-die optical switch assembly lines.\n\n' +
          'Bonded export-hold queues trigger automated procurement alerts whenever destination compliance reviews extend beyond the standard 72-hour clearance SLA.\n\n' +
          'Secondary packaging contractors maintain parallel thermal-shock test capacity qualified for CPO-800G and SKU-OPT-1600 optical transceiver families.\n\n' +
          '### Dual-Foundry Yield Buffer Trigger Thresholds\n' +
          'Dropping below the 99.4 percent post-burn-in yield floor initiates automated buffer allocation transfers across qualified secondary substrate sites.\n\n' +
          '### Glass Interposer Flatness Screening Telemetry\n' +
          'Laser interferometry inspection logs feed statistical process control charts across incoming sub-mount shipments before die attach starts.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'POL-PROC-P4',
        text:
          '## Cleanroom Allocation Remedies & Dual-Foundry Qualification Gates\n' +
          'Whenever foundry wafer yields dip below the 99.4 percent burn-in floor, vendor contracts compel automatic secondary foundry lot diversion within five business days.\n\n' +
          'Co-packaged optical interposer lots undergo accelerated temperature-humidity bias qualification prior to integration onto customer hyperscale switch blades.\n\n' +
          'Supplier performance scorecards weigh on-time bonded delivery rates against glass interposer optical attenuation uniformity every fiscal quarter.\n\n' +
          'Dual-region wafer consignment depots isolate European sovereign orders cleanly from Asian export logistics bottlenecks.\n\n' +
          'Quarterly yield reconciliation reports match wafer foundry lot logs against final packaged CPO-800G electrical burn-in pass counts across all cleanroom lines.\n\n' +
          'Procurement risk committees audit sovereign sourcing diversification thresholds twice per fiscal year to maintain continuous 82 percent dual-sourced epitaxy coverage.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'pol-retention-invalidation',
    title: 'Semantic Cache Versioning, Year-Qualifier Keys & Incident Escalation Policy',
    collection: 'policy',
    fiscalPeriod: 'Reference',
    docType: 'cache-policy',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'POL-CACHE-P1',
        text:
          '# Semantic Cache Stale-Read Hazards & Mandatory Year-Qualifier Keys\n' +
          'A high cosine score can suggest a saved answer. It cannot say which column the reader needs.\n\n' +
          'FY2024 Data Center revenue and FY2025 Data Center revenue share most of their words. Their similarity depends on the encoder and its index. Even identical wording can refer to different periods when the dates come from a filter.\n\n' +
          'First check the current permission. In this example, reuse requires the same question, entity, measure, reporting period and duration, unit, report revision and reader scope. If a required detail is missing, clarify it before returning a number.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'POL-CACHE-P2',
        text:
          '## Event-Driven Webhook Purges & Corpus Version Epochs\n' +
          'Document restatements trigger CMS webhooks clearing dependent embedding and generation cache keys within 30 seconds (60-second hard SLA ceiling).\n\n' +
          'Embedding a monotonic `corpusVersion` (`v2025.04`) inside every cache key guarantees atomic cutover without stale-read race windows during rolling index rebuilds.\n\n' +
          'Adaptive TTL tiers separate static historical archives (24-hour TTL) from live interim earnings filings (5-minute TTL).\n\n' +
          '### Semantic Hash Scope Separation Across Tenants\n' +
          'Tenant authorization tags fold directly into cache key serialization so identical queries executed under restricted roles never read shared executive answers.\n\n' +
          '### Sub-Second Gossip Invalidation Across Regions\n' +
          'Propagating bumped version epoch integers through lightweight pub-sub gossip channels invalidates stale regional cache shards concurrently without lock contention.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'POL-CACHE-P3',
        text:
          '## Stale-Hit Incident Escalation & Canary Verification\n' +
          'Whenever golden evaluation probes detect mismatched fiscal period cache returns, automated health monitors bypass semantic caches immediately and page on-call owners.\n\n' +
          'Blue-green index shadow runs verify 100 percent zero cross-period leakage across synthetic regression suites before promoting traffic.\n\n' +
          'Differential cache shadow audits log cosine score distributions per tenant tier to pinpoint borderline 0.94-to-0.96 false cache matches before user rollout.\n\n' +
          'Emergency global cache bypass switches drop lookup routing back onto live hybrid retrieval within two seconds during earnings-day restatement windows.\n\n' +
          'Key-version epoch counters replicate across regional Redis clusters in sub-second gossip bursts so stale FY2024 passages never leak into FY2025 endpoints.\n\n' +
          '### Cosine Borderline Audit Logging (0.94–0.96 Band)\n' +
          'Logging borderline similarity lookups below hard hit cutoffs allows engineering teams to tune false-hit thresholds safely across quarterly terminology updates.\n\n' +
          '### Automated Cache Readiness Smoke Sweeps\n' +
          'Shadow verification probes query canonical comparative benchmark prompts right after key-version cutovers to confirm zero period-drift contamination escapes.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'POL-CACHE-P4',
        text:
          '## Multi-Tenant Cache Partitioning & Webhook Delivery Guarantees\n' +
          'Every Redis or vector semantic cache namespace hashes RBAC role tiers together with extracted fiscal-period tags before probing 0.95 cosine similarity neighbors.\n\n' +
          'Guaranteed at-least-once webhook delivery retries exponential backoff waves across edge cache nodes until purge acknowledgments clear the 30-second SLA target.\n\n' +
          'Cold-start warmers preload canonical golden queries into cache immediately after atomic `corpusVersion` promotion so post-rebuild analyst latency stays flat.\n\n' +
          'Structured cache telemetry logs hit-rate versus qualifier-mismatch bypass counts so teams spot ambiguous phrasing patterns early.\n\n' +
          'Automated canary suites verify zero stale period reads across FY2023, FY2024, FY2025, and Q1 FY2026 namespaces before releasing cache schema changes.\n\n' +
          '### Webhook Retry Dead-Letter Escalation\n' +
          'Failed edge cache invalidation callbacks route immediately into high-priority alert queues and drop affected partitions cleanly into live retrieval bypass mode.\n\n' +
          '### Post-Cutover Golden Query Pre-Warming\n' +
          'Hydrating top analyst dashboard metrics immediately upon epoch promotion eliminates cold cache latency spikes at morning equity desk open.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // ==================== PHASE 7 CORPUS EXPANSION (+4 DOCS, +16 PAGES -> 24 DOCS / 96 PAGES) ====================
  Object.freeze({
    id: 'fin-fy2025-capex-backlog',
    title: 'Horizon Photonics Corp. — FY2025 Capital Allocation & Backlog Conversion Note',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-capex-disclosure',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'CAPEX25-P1',
        text:
          '# FY2025 Capital Expenditure & Test Capacity Allocation Schedule\n' +
          'Horizon Photonics spent $740 million on four capital programs in FY2025, up from $520 million in FY2024. The first three programs account for $670 million. Reliability Burn-In Ovens add the remaining $70 million.\n' +
          '\n' +
          '| Capital Allocation Program | FY2025 ($M) | FY2024 ($M) | Capex Share % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Optical Lithography Testers | 310 | 210 | 41.89% |\n' +
          '| Cleanroom Optical Benches | 220 | 160 | 29.73% |\n' +
          '| Sovereign Spares Depots | 140 | 95 | 18.92% |\n' +
          '| Reliability Burn-In Ovens | 70 | 55 | 9.46% |\n' +
          '\n' +
          'Optical Lithography Testers absorbed $310 million (41.89 percent of FY2025 capex) to expand automated wafer-level waveguide alignment throughput ahead of hyperscale builds.\n' +
          '\n' +
          'Cleanroom Optical Benches ($220 million) and Sovereign Spares Depots ($140 million) accounted for 29.73 percent and 18.92 percent of FY2025 capex. Reliability Burn-In Ovens accounted for 9.46 percent.\n' +
          '\n' +
          'Consolidated capital allocation ratios prioritized automated alignment throughput across existing Taiwan and Singapore cleanrooms over brick-and-mortar shell construction during FY2025.\n' +
          '\n' +
          'Scheduled equipment installation milestones kept incremental manufacturing wafer-sort turnaround under ten business days during Q4 FY2025 optical switch volume acceleration runs.\n' +
          '\n' +
          'Long-horizon tooling leases remained zero across cleanroom optical bench builds, reflecting conservative balance-sheet asset ownership directly backed by internal operating cash generation.',
        tables: Object.freeze([TABLES_BY_ID['tbl-capex-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'CAPEX25-P2',
        text:
          '## FY2025 committed optical backlog and supply prepayments\n' +
          'At year-end, $3,980 million of the $6,420 million in remaining performance obligations (RPO) covered non-cancellable optical interconnect orders. That subset grew 61 percent year over year. Horizon scheduled 72 percent of the subset for factory release within twelve months.\n' +
          '\n' +
          'For the entire order book, Horizon expected to recognize $4,590 million in the following 12 months. A factory release date alone does not establish when the customer accepts a shipment.\n' +
          '\n' +
          'Horizon also held $490 million in wafer foundry prepayments at the end of FY2025. Those deposits reserve laser dies and glass substrate capacity from suppliers. They sit outside customer backlog.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'CAPEX25-P3',
        text:
          '## Automated Asset Depreciation & Free Cash Generation Discipline\n' +
          'Cleanroom test equipment depreciates straight-line over five-year useful asset lives, totaling $285 million in FY2025 cost-of-revenue depreciation charges.\n' +
          '\n' +
          'After $740 million in capex and $80 million in other cash investment, free cash flow was $4,790 million. That represents 32.3 percent of FY2025 revenue, up from 31.5 percent in FY2024. Year-end debt was $1,620 million.\n' +
          '\n' +
          'Test floor utilization averaged 92 percent across calibrated automated coupling cells, avoiding idle depreciation drag on gross margins.\n' +
          '\n' +
          'Spare parts consigned to European and Pacific regional colocation hubs cut customer cluster downtime under contractual four-hour SLA replacement tiers.\n' +
          '\n' +
          'Fixed-asset verification teams execute semi-annual physical serial audits confirming cleanroom burn-in rack placements match ERP asset depreciation ledgers.\n' +
          '\n' +
          'Accelerated tax depreciation incentives across sovereign packaging lines partially offset incremental cash tax outflows generated by record FY2025 operating profits.\n' +
          '\n' +
          '### Five-Year Straight-Line Optical Bench Depreciation\n' +
          'Tracking calibrated utilization ratios above ninety percent confirms automated cleanroom coupling lines absorb capital depreciation schedules smoothly.\n' +
          '\n' +
          '### Dual-Treasury Capital Milestone Disbursements\n' +
          'Requiring signed optical test-cell acceptance certificates alongside treasury sign-off prevents premature capital wires across foundry build schedules.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'CAPEX25-P4',
        text:
          '## Foundry Cleanroom Milestone Sign-Off & Audit Controls (FY2025)\n' +
          'Capital release gates compel dual sign-off from cleanroom manufacturing engineering and corporate treasury prior to wiring equipment milestone disbursements.\n' +
          '\n' +
          'Every installed Optical Lithography Tester undergoes certified sub-micron thermal drift verification before depreciation begins on financial statements.\n' +
          '\n' +
          'The equipment and depot schedule covers $740 million in FY2025 capex. The free cash flow calculation deducts an additional $80 million of other cash investment once.\n' +
          '\n' +
          'Management keeps capital horizon guidance scoped strictly to committed rolling four-quarter cleanroom outlays.\n' +
          '\n' +
          'Treasury capital budgeting enforces strict ROI payback horizons under 24 months for incremental test handlers across both CPO-800G and 1.6-terabit optical packaging lines.\n' +
          '\n' +
          'Quarterly board audit packets trace every $10 million cleanroom expenditure tranche directly to verified supplier factory acceptance certificates.\n' +
          '\n' +
          'Multi-year sovereign depot expansion schedules balance bonded customs staging requirements cleanly across Frankfurt, Dublin, and Tokyo logistics warehouses.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-observability-cost',
    title: 'Anyscale RAG Observability, OpenTelemetry Tracing & Query Economics Guide',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-OBS-P1',
        text:
          '# OpenTelemetry Span Attribution & Stage-Level RAG Latency Budgeting\n' +
          'Production RAG endpoints trace every query end-to-end across OpenTelemetry spans: query transformation, dense embedding fetch, Okapi BM25 lexical scan, RRF fusion, cross-encoder reranking, and LLM token streaming.\n\n' +
          'Isolating span durations reveals whether tail latency spikes originate inside dense vector ANN queues, slow cross-encoder token attention, or cold KV cache prefill stalls.\n\n' +
          'Anyscale dashboard alerts attach immutable chunk IDs, BM25 IDF weights, and cosine dot-product sums directly to sampled trace payloads for rapid root-cause triage.\n\n' +
          'Structuring trace tags by fiscal period (`FY2025` vs `Q1 FY2026`) lets operators detect period-filter drift immediately after new quarterly filings ship.\n\n' +
          'Span correlation IDs propagate cleanly from browser UI client submissions through Anyscale Ray Serve Ingress routers right down to vector partition shards.\n\n' +
          'Structured OpenTelemetry metrics export p50, p95, and p99 latencies independently for sparse Okapi BM25 lexical lookup versus dense bi-encoder vector retrieval stages.\n\n' +
          'Real-time Prometheus exporters flag cache-bypass spikes immediately when analyst queries switch from broad conceptual primers to targeted single-quarter table comparisons.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-OBS-P2',
        text:
          '## Cost-Per-1K-Query Economics: Hybrid Cache + Vector Storage Tiering\n' +
          'Unbounded dense re-embedding and uncached FP16 full-prompt prefills inflate compute expenditure linearly with analyst QPS.\n\n' +
          'Tiered vector quantization stores hot compressed uint8 scalar-quantized vectors inside DRAM HNSW indexes while keeping full float32 verification vectors on fast NVMe object slabs for second-pass exact cosine rescoring.\n\n' +
          'Pairing OpenTelemetry per-stage cost accounting with semantic + prefix caching cuts effective GPU compute dollars per 1,000 RAG queries by over 58 percent.\n\n' +
          'Batch index refreshes leverage preemptible CPU workers on Ray Data alongside spot GPU embedding pools with Parquet checkpoint recovery.\n\n' +
          'Dynamic batch coalescing packs short analytical queries tightly onto saturated embedding workers so median per-query serialization overhead stays under 2 milliseconds.\n\n' +
          'Cost dashboards partition monthly cloud invoices across offline ingestion, semantic cache RAM footprints, HNSW storage slices, and LLM GPU decode replicas.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-OBS-P3',
        text:
          '## Automated Drift Probes, Synthetic Shadow Queries & Alert Routing\n' +
          'Continuous synthetic canary suites replay 20 deterministic golden queries every hour across production Ray Serve replicas to measure retrieval Recall@K and citation grounding stability.\n\n' +
          'When chunking updates alter UTF-16 character span hashes or split pipe tables, diffing alerts block production index promotion automatically.\n\n' +
          'Per-tenant quota rate limits isolate runaway bulk research scripts cleanly from interactive analyst terminal sessions.\n\n' +
          'Trace exporters scrub PII tokens prior to writing telemetry spans into centralized audit buckets.\n\n' +
          'Long-tail anomaly detectors alert engineers whenever candidate overlap drops suddenly across newly chunked customer PDF filings compared with baseline corpora.\n\n' +
          'Replayable query trace dumps store top-20 retrieved chunk spans alongside reranker margins so offline debugging requires zero reproduction guesswork.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-OBS-P4',
        text:
          '## Glass-Box Score Telemetry: Cosine Dot Sums & Per-Term IDF Logs\n' +
          'Logging per-dimension dot-product alignment alongside per-term BM25 TF-IDF bars lets domain teams audit why candidate #1 beat candidate #2.\n\n' +
          'Visualizing semantic dimension contributions prevents silent failure when domain acronyms shift across quarterly investor releases.\n\n' +
          'Standardized OpenTelemetry semantic conventions unify telemetry across offline Ray Data evaluation sweeps and live streaming inference.\n\n' +
          'Interactive client notebooks reproduce identical BM25 IDF weights and dot-product alignments locally so engineers debug ranking shifts safely without touching prod keys.\n\n' +
          'Clear attribution waterfalls break every final RRF rank shift into exact lexical, dense, and metadata period-alignment components.\n\n' +
          'Per-query token counters audit exact prompt-budget headroom across retrieved context windows so latency SLOs stay bounded under multi-document synthesis bursts.\n\n' +
          '### Semantic Vector Tiering Under Storage Budgets\n' +
          'Quantizing 32-bit float embeddings to uint8 scalar intervals cuts persistent index memory by 4x while retaining over 98 percent Stage-1 recall.\n\n' +
          '### Per-Stage OpenTelemetry Span Decomposition\n' +
          'Emitting distinct trace spans for query expansion, hybrid retrieval, cross-encoder rerank, and grounding verification pinpoints tail regressions instantly.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'hw-network-rdma-spec',
    title: 'Coherent Optical Fabric Interconnect & RDMA Cluster Latency Reference',
    collection: 'hardware',
    fiscalPeriod: 'Reference',
    docType: 'hardware-spec',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'HW-NET-P1',
        text:
          '# Coherent Optical Fabric Interconnect & RoCEv2 Tail-Latency Spec\n' +
          'Distributed multi-node RAG reranking and long-context tensor-parallel decode depend on deterministic ultra-low-latency optical links connecting HBM3e GPU pods.\n\n' +
          '| Optical Fabric Profile | Tail Latency (us) | Power / Port (W) | FEC Margin |\n' +
          '| --- | ---: | ---: | --- |\n' +
          '| 400G QSFP-DD Legacy | 4.8 | 14.5 | 1e-12 |\n' +
          '| CPO-800G Leaf-Spine | 2.1 | 9.2 | 1e-15 |\n' +
          '| SKU-OPT-1600 RoCEv2 | 1.4 | 11.8 | 1e-15 |\n\n' +
          'Upgrading from 400G QSFP-DD Legacy (4.8 microseconds tail latency, 14.5W per port) to CPO-800G Leaf-Spine (2.1 microseconds, 9.2W) or SKU-OPT-1600 RoCEv2 (1.4 microseconds, 11.8W) sharply tightens collective all-reduce tails.\n\n' +
          'Lower port power draw frees rack thermal headroom for liquid-cooled GPU accelerator trays running dense batch embedding jobs.\n\n' +
          'Measured optical link margins maintain stable throughput across 2-meter rack intra-pod trunks and 100-meter campus leaf-spine fibers without retimer latency overhead.\n\n' +
          'Low-jitter optical clock recovery keeps distributed MoE and RAG cross-encoder worker synchronization stable across 128-accelerator fabric domains during peak query surges.\n\n' +
          'Integrated optical transimpedance amplifiers minimize thermal crosstalk across densely packed 64-port liquid-cooled switch blades carrying dual-rail RoCEv2 collective traffic.\n\n' +
          '### Sub-Millisecond Rail Failover Topology\n' +
          'Active dual-plane leaf fabrics redirect collective RDMA packet streams cleanly around degraded transceivers in under 500 microseconds.\n\n' +
          '### Optical Eye-Diagram Margin Guardbands\n' +
          'Continuous PAM4 amplitude sampling schedules preventive laser cleaning windows cleanly prior to hard bit-error threshold crossings.',
        tables: Object.freeze([TABLES_BY_ID['tbl-network-bench']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'HW-NET-P2',
        text:
          '## Forward Error Correction (FEC) Floors & Zero-Loss RoCEv2 PFC Tuning\n' +
          'Staircase Forward Error Correction guarantees 1e-15 post-FEC bit-error resilience across dense 800-gigabit leaf-spine trunks under sustained cluster load.\n\n' +
          'Explicit Congestion Notification (ECN) marks queued packets early before Priority Flow Control pause frames stall interactive Ray Serve token decode.\n\n' +
          'Adaptive routing hashes RoCEv2 queue-pair flows dynamically across equal-cost optical spine paths without packet reordering.\n\n' +
          'Micro-burst telemetry counters sample sub-millisecond egress queue depths across top-of-rack optical switches before transient tail-latency jitter accumulates.\n\n' +
          'Co-designed Congestion Control keeps sustained RoCEv2 bisection utilization above 94 percent without head-of-line blocking during concurrent RAG inference.\n\n' +
          '### ECN Marking Threshold Calibration Across Pods\n' +
          'Tuned exponential queue-depth marking windows signal congestion to optical NIC congestion control loops long before PFC pause storms form.\n\n' +
          '### Adaptive Packet Spraying Over Spine Links\n' +
          'Symmetric flowlet spraying prevents colliding long-context KV migration flows from saturating single ECMP optical spine trunks.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'HW-NET-P3',
        text:
          '## KV-Cache Disaggregation Over Dedicated High-Speed Optical NICs\n' +
          'Separating prefill GPU pools from decode GPU pools relies on direct NIC-to-HBM GPUDirect RDMA transfers moving KV cache pages in sub-millisecond bursts.\n\n' +
          'Dedicated management VLANs isolate telemetry exporters and Parquet vector sync traffic away from critical all-reduce lanes.\n\n' +
          'Automated link flap telemetry correlates optical eye-margin dip alerts cleanly with rack cooling inlet sensors.\n\n' +
          'Zero-copy RDMA scatter-gather descriptors avoid extra CPU memory staging copies when moving multi-megabyte quantized prompt caches between hosts.\n\n' +
          'Deterministic RDMA flow pacing prevents storage backfill checkpoints from colliding with sub-200-ms interactive user prefill windows.\n\n' +
          '### GPUDirect KV-Block Page Pinning Pools\n' +
          'Pre-registering contiguous HBM memory regions for direct NIC scatter-gather eliminates per-request DMA pinning latency during disaggregated prefill handoffs.\n\n' +
          '### Out-of-Band Parquet Storage VLAN Isolation\n' +
          'Routing bulk vector shard replication onto dedicated management ports keeps latency-critical RDMA inference rails clean under index rebuilds.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'HW-NET-P4',
        text:
          '## Hardware Optical Compliance Matrix & Redundant Spine Verification\n' +
          'Cluster acceptance testing stresses N-1 optical spine link failures while measuring p99 interactive RAG decode jitter across 64-GPU domains.\n\n' +
          'Dual-rail leaf topology ensures single transceiver optical lane degradation triggers automatic standby path convergence within 500 microseconds.\n\n' +
          'Telemetry ring buffers preserve raw optical power and FEC counters across every production cutover verification run.\n\n' +
          'Proactive transceiver replacement triggers whenever laser bias current climbs 15 percent above baseline factory optical calibration tolerances.\n\n' +
          'Multi-campus optical interconnect testbeds validate firmware upgrades for 72 hours under synthetic LLM KV-cache bursts prior to cluster fleet rollout.\n\n' +
          'Continuous bit-error-rate margin trending catches gradual connector contamination weeks before physical transceiver link resets occur during live cluster inference.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'pol-model-eval-gate',
    title: 'Production RAG Deployment Release Gates, Red-Team Audit & Canary Rollback SLA',
    collection: 'policy',
    fiscalPeriod: 'Reference',
    docType: 'release-policy',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'POL-GATE-P1',
        text:
          '# Pre-Deploy Evaluation Thresholds & Automated Regression Blocking\n' +
          'No prompt revision, embedding update, or chunking rule change ships to production RAG endpoints without passing CI automated golden-set gates.\n\n' +
          'Mandatory pre-deploy release gates enforce Recall@5 >= 98 percent, Structured Match = 100 percent, Refusal Accuracy = 100 percent, and zero pipe-table split counts (`tableSplit = 0`).\n\n' +
          'Shadow A/B evaluation sweeps compare proposed retrieval parameters directly against frozen baseline responses before shifting even 5 percent of live traffic.\n\n' +
          'Any drop below calibrated threshold floors blocks CI merge status automatically pending causal failure-bucket triage.\n\n' +
          'Deterministic seed pins ensure repeated nightly CI regression runs produce bit-identical chunk counts, retrieval ranks, and verification verdicts.\n\n' +
          'Release sign-off checklists require documented zero-regression evidence across all four evaluation failure buckets before unlocking deployment tags on main branches.\n\n' +
          'Automated schema diff verifiers confirm every newly added relational table binds cleanly to explicit unit identifiers and verified physical document page coordinates.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'POL-GATE-P2',
        text:
          '## Adversarial Prompt-Injection Red-Teaming & Boundary Verification\n' +
          'Security pre-release checks run synthetic adversarial documents attempting indirect delimiter escape, hidden system instruction injection, and cross-tenant RBAC probing.\n\n' +
          'Refusal stress tests confirm queries naming FY2027 guidance, Japanese Yen targets, or preferred-stock dividends always trigger explicit `REFUSE` verdicts cleanly.\n\n' +
          'Red-team outputs undergo regex and AST scanning verifying zero raw HTML injection, script tags, or unverified extrapolated figures pass downstream.\n\n' +
          'Automated sanitizer test harnesses validate prompt delimiter wrappers against nested XML/JSON closing-tag attacks inside uploaded text files.\n\n' +
          'Cross-tenant access control assertions verify restricted board memos remain invisible under direct lexical keyword probes from unprivileged tokens.\n\n' +
          '### Multi-Layer Indirect Injection Fuzzing\n' +
          'Nightly red-team runs synthesize hidden markdown links and role-override payloads inside mock supplier docs to verify delimiter isolation.\n\n' +
          '### Abstention Boundary Sensitivity Calibration\n' +
          'Sweeping refusal cosine floors across negative boundary fixtures ensures strict abstention triggers cleanly without harming genuine period hits.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'POL-GATE-P3',
        text:
          '## Canary Promotion Schedule & Automatic Rollback Policy\n' +
          'Approved RAG builds roll out progressively via 5 percent canary slices monitored over 30-minute observation windows against baseline TTFT and grounding budgets.\n\n' +
          'If canary telemetry records two consecutive citation faithfulness violations or p95 TTFT > 350 ms breaches, automated controllers abort rollout and revert index pointers within 10 seconds.\n\n' +
          'Immutable deployment SHA receipts bind every served citation bundle to exact corpus revision and reranker configuration.\n\n' +
          'Rollback health checks evaluate live HTTP 200 status, Content-Security-Policy headers, and structured tool AST blocklists across every serving replica.\n\n' +
          'Progressive traffic shifting preserves live in-flight user WebSockets while gracefully draining deprecated index versions without connection drops.\n\n' +
          '### Automated Canary TTFT & Grounding Watchdog\n' +
          'Dedicated sidecar evaluators compare shadow canary faithfulness against frozen baseline windows every 60 seconds during live traffic shifts.\n\n' +
          '### Instant Vector Alias Rollback Protocol\n' +
          'Atomic metadata pointer flips return cluster reads cleanly to known-good index digests in under 10 seconds upon anomaly detection.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'POL-GATE-P4',
        text:
          '## Post-Incident Causal Review & Pattern Transfer Ledger\n' +
          'Every near-miss incident logged by canary verifiers generates a reproducible minimal failing test case partitioned cleanly into `[A] Miss`, `[B] Period Drift`, `[C] Numeric`, or `[D] Refusal` buckets.\n\n' +
          'Weekly engineering reviews verify that resolved bug patterns stay locked in golden regression fixtures so identical failures never recur across quarterly corpus additions.\n\n' +
          'Compliance officers sign off quarterly on clean archive replay of golden citation verification traces.\n\n' +
          'Cross-team transfer exercises require engineers to classify unseen production failure traces into exact `[A]..[D]` remediation buckets before deploying hotfixes.\n\n' +
          'Continuous failure-mode catalogs maintain auditable root-cause histories linking each regression fix back to automated regression unit tests.\n\n' +
          'Long-term audit vaults index both winning candidate chunk vectors and rejected near-miss distractors so external regulators can audit every boundary decision cleanly.\n\n' +
          'Immutable CI artifacts bundle exact benchmark precision metrics alongside sanitized diagnostic transcripts prior to unlocking automated cloud production rollouts.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // ==================== NEW DOMAIN DOCS (+24 -> 48 TOTAL) ====================
  // --- FINANCIAL (+4 -> 12 total) ---
  Object.freeze({
    id: 'fin-fy2025-margin-bridge',
    title: 'Horizon Photonics — FY2024 to FY2025 Gross Margin Basis-Point Bridge',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-margin-schedule',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FIN-GMB-P1',
        text:
          '# FY2024 to FY2025 consolidated gross margin basis-point bridge\n' +
          'In this synthetic schedule, gross margin rose from 67.16% in FY2024 to 72.00% in FY2025. The displayed margins differ by 484 basis points. The opening row has zero impact because its cumulative margin sets the baseline.\n' +
          '\n' +
          '| Margin Bridge Driver | Impact (bps) | Cumulative GM % | Primary Cost Center |\n' +
          '| --- | ---: | ---: | --- |\n' +
          '| FY2024 Baseline Gross Margin | 0 | 67.16% | Baseline |\n' +
          '| Co-Packaged 800G Silicon Mix | +340 | 70.56% | Data Center Fab |\n' +
          '| InP Wafer Epitaxy Yield Improvement | +190 | 72.46% | Cleanroom Line 3 |\n' +
          '| Substrate Freight Optimization | +65 | 73.11% | Supply Logistics |\n' +
          '| Cleanroom Depreciation Step-Up | -115 | 71.96% | Test Equipment |\n' +
          '| Sovereign Assembly Tariffs | -45 | 71.51% | Customs Reserve |\n' +
          '| Optical Binning Scrap Offset | +35 | 71.86% | QA Calibration |\n' +
          '| Warranty Reserve Adjustment | +30 | 72.16% | Field Service |\n' +
          '| Unallocated bridge difference | -16 | 72.00% | Unassigned |\n' +
          '\n' +
          'Co-Packaged 800G Silicon Mix added 340 bps. The Cleanroom Depreciation Step-Up reduced margin by 115 bps when test equipment entered service. Seven named drivers net to +500 bps, leaving a -16 bps unallocated difference against the displayed change.',
        tables: Object.freeze([TABLES_BY_ID['tbl-margin-bridge-fy2025']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FIN-GMB-P2',
        text:
          '## Yield and cost per usable die\n' +
          'The share of usable laser dies on Cleanroom Line 3 rose from 74.2% in FY2024 to 86.1% in FY2025. This 11.9 percentage point increase measures physical yield. The synthetic margin bridge assigns 190 basis points of gross margin improvement to InP Wafer Epitaxy Yield Improvement.\n' +
          '\n' +
          'Optical binning reduced rework and scrap, adding another 35 basis points. New metrology racks carry a five-year depreciation schedule. The cleanroom depreciation step-up reduced the bridge by 115 basis points.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FIN-GMB-P3',
        text:
          '## Tariff reserves and freight savings\n' +
          'Consolidating warehouse inspections saved 65 basis points of gross margin on inbound substrate freight in FY2025. Customs reserves on sovereign assembly shipments cost 45 basis points. Together these two items added 20 basis points.\n' +
          '\n' +
          'The bridge also contains a separate 30 basis point warranty reserve adjustment. Lower early-life replacement claims reduced the reserve. Each adjustment enters the bridge once.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FIN-GMB-P4',
        text:
          '## Reconciling the bridge to annual gross profit\n' +
          'The annual statements show $6,320 million of gross profit on $9,410 million of revenue in FY2024 and $10,670 million on $14,820 million in FY2025. Subtracting the unrounded ratios gives an increase of 483.47 basis points.\n' +
          '\n' +
          'Rounding the two margins first gives 67.16% and 72.00%, a difference of 484 basis points. Rounding accounts for about 0.53 basis points. The seven drivers add to 500 basis points. The remaining -16 bps in the displayed bridge is unallocated. The example provides no evidence for assigning that difference to a particular cost center.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-q4-fy2025-backlog',
    title: 'Horizon Photonics — FY2025 Remaining Performance Obligation (RPO) and expected recognition over the next 12 months',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-backlog-disclosure',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FIN-RPO-P1',
        text:
          '# FY2025 remaining performance obligations (RPO) and expected recognition\n' +
          'Booked Backlog ($M) shows outstanding customer commitments at each quarter end. Recognized ($M) is the portion Horizon expected to recognize as revenue over the next 12 months from that date. The forecast windows overlap.\n' +
          '\n' +
          '| Quarter Horizon | Booked Backlog ($M) | Recognized ($M) | Cancellation % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Q1 FY2025 Ending | 4280 | 2910 | 0.4% |\n' +
          '| Q2 FY2025 Ending | 4890 | 3340 | 0.3% |\n' +
          '| Q3 FY2025 Ending | 5640 | 3980 | 0.2% |\n' +
          '| Q4 FY2025 Ending | 6420 | 4590 | 0.2% |\n' +
          '\n' +
          'At Q4 FY2025 close, Horizon expected to recognize $4,590 million of its $6,420 million backlog over the next 12 months. Actual revenue during Q4 FY2025 was $4,280 million.',
        tables: Object.freeze([TABLES_BY_ID['tbl-backlog-quarterly']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FIN-RPO-P2',
        text:
          '## Expected recognition and customer deposits\n' +
          'At Q4 FY2025 close, $4,590 million divided by $6,420 million gives a 71.5% expected recognition rate over the next 12 months. The remaining $1,830 million falls beyond that horizon. Some spares agreements run for 24 to 36 months.\n' +
          '\n' +
          'Customer deposits remain liabilities until Horizon satisfies the relevant performance obligations. Hardware orders require customer acceptance. Warranty services follow their own coverage schedules. The projections describe timing as estimated at each quarter end.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FIN-RPO-P3',
        text:
          '## Examples within the year-end order book\n' +
          'The Q4 FY2025 backlog included $1,150 million in Sovereign Optics Pool commitments, $980 million in multi-year spares agreements and $740 million of campus switch commitments. These descriptions cover selected contracts and may overlap.\n' +
          '\n' +
          'The $3,980 million optical interconnect subset at year-end is a separate classification by product. The same dollar amount appears in the Q3 estimate for recognition from the whole backlog over the following 12 months. The two figures have different dates and scopes.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FIN-RPO-P4',
        text:
          '## Comparing quarterly backlog snapshots\n' +
          'Booked backlog rose by $2,140 million between Q1 and Q4 FY2025. The expected amount for the following 12 months rose by $1,680 million. Quarterly cancellation rates fell from 0.4% to 0.2%.\n' +
          '\n' +
          'An order can appear in successive quarter-end snapshots. Adding the four forecasts happens to yield $14,820 million in this synthetic example, but can count the same commitment more than once. Actual annual revenue comes from the quarterly income figures. The backlog schedule omits new orders and contract changes needed for a complete roll-forward.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-fy2025-rd-amort',
    title: 'Horizon Photonics — R&D Expense Breakdown & Mask Set Amortization',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-rd-note',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FIN-RD-P1',
        text:
          '# FY2025 research and development expense\n' +
          'Three programs accounted for $1,420 million of the $1,840 million in FY2025 R&D expense at Horizon Photonics ($610 million for co-packaged silicon photonics mask sets, $440 million for coherent DSP firmware and $370 million for reliability qualification labs). The remaining $420 million covered other R&D.\n' +
          '\n' +
          'The mask-set amount represents the expense charged to the program this year, including applicable amortization. It does not measure cash paid for new masks.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FIN-RD-P2',
        text:
          '## Firmware validation and reliability labs\n' +
          'The $440 million coherent DSP firmware program included hardware-in-the-loop tests over simulated 120 km fiber spans. Engineers measured bit-error rates and checked tolerance to chromatic dispersion. The $370 million reliability qualification program included thermal cycles from minus 40 to plus 85 degrees Celsius.\n' +
          '\n' +
          'These two programs together account for $810 million of FY2025 expense. Adding $610 million for the mask-set program brings the three-program subtotal to $1,420 million.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FIN-RD-P3',
        text:
          '## Capitalized software and mask amortization\n' +
          "The example allocates the cost of capitalized reticle mask sets over 36 months from tape-out. Only the current year's charge enters the FY2025 program expense. The mask-set schedule gives no purchase price for the underlying assets.\n" +
          '\n' +
          'Horizon separately identified $88 million of factory calibration software that qualified for capitalization. That amount describes asset recognition. The example gives no payment date or cash flow classification for it. Adding it to R&D expense or to the cash investment deductions would overstate what the schedule establishes.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FIN-RD-P4',
        text:
          '## Research credits and income tax\n' +
          'Cleanroom process research credits reduced the FY2025 income tax provision by $94 million. The operating expense line for research and development remains $1,840 million.\n' +
          '\n' +
          'With $2,410 million of selling, general and administrative expense, total operating expenses were $4,250 million. Subtracting this amount from $10,670 million in gross profit gives $6,420 million in operating income before the income tax provision.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-fy2026-foundry-contracts',
    title: 'Horizon Photonics — FY2026 Silicon Photonics Wafer Supply Prepayments',
    collection: 'financial',
    fiscalPeriod: 'FY2026',
    docType: 'synthetic-supply-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FIN-WF-P1',
        text:
          '# FY2026 Silicon Photonics Foundry Capacity Commitments\n' +
          'Entering FY2026, Horizon Photonics signed agreements for $920 million in refundable wafer capacity reservations securing 300 mm silicon photonics lithography windows through calendar 2027. The $490 million on the FY2025 schedule measures outstanding prepayments at the previous year-end.\n' +
          '\n' +
          'The shortfall penalty cap is 8.5 percent of the value of undrawn wafer lots in each quarter. The schedule does not specify how much capacity went unused.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FIN-WF-P2',
        text:
          '## Precious Metal Hedging & Packaging Allocation\n' +
          'Gold-tin eutectic solder preform exposure for hermetic laser submounts is 80 percent hedged across four quarterly forward contracts.\n\n' +
          'Cleanroom probe card lead times stabilized at eleven weeks after second-source Japanese substrate certification completed.\n\n' +
          'Precious metal swap lines match quarterly module shipment pacing to avoid unhedged inventory revaluation noise in operating expenses.\n\n' +
          'Quality assurance teams inspect incoming epitaxy wafer flat-band flatness metrics automatically before issuing foundry milestone releases.\n\n' +
          'Automated chemical-vapor-deposition thickness sensors validate sub-nanometer nitride waveguide uniformity across wafer edge dies.\n\n' +
          'Foundry supply portal integrations track serialized FOUP pods continuously across cleanroom lithography and backend chemical-mechanical polish.\n\n' +
          'Statistical process control gates quarantine off-spec wafer lots instantaneously before costly coherent DSP flip-chip bonding proceeds.\n\n' +
          '### Substrate Multi-Source Qualification Gates\n' +
          'Second-source Japanese and European indium phosphide wafer vendors complete thousand-hour continuous bias stress tests prior to receiving shared quarterly foundry purchase allocations.\n\n' +
          '### Hermetic Lid Sealing & Precious Metal Hedging\n' +
          'Eutectic gold-tin solder inventories match quarterly forward hedging tranches so commodity metal swings remain isolated from cleanroom gross margin forecasts.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FIN-WF-P3',
        text:
          '## Supplier Concentration Audit & Dual-Sourcing\n' +
          'No single passive grating subcontractor exceeds 19 percent of quarterly bill-of-materials cost following FY2025 dual-qualification milestones.\n\n' +
          'Escrow buffer wafers remain stored at two geographically decoupled bonded vaults for rapid line recovery.\n\n' +
          'Vendor diversification contracts cap single-site packaging concentration below 25 percent during peak cluster rollout quarters.\n\n' +
          'Joint engineering change review boards validate cleanroom mask revisions 90 days ahead of quarterly foundry lot commitments.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FIN-WF-P4',
        text:
          '## Capacity reservation terms and financial reporting\n' +
          'The FY2026 contracts set aside wafer capacity through calendar 2027. The synthetic schedule classifies deposits for delivery beyond twelve months as non-current supply assets. It separates refundable deposits from design fees.\n' +
          '\n' +
          'The 8.5 percent shortfall penalty applies to unused quarterly commitments. Applying that rate to all $920 million would assume every reservation went unused. The contract supplies neither realized penalties nor audited FY2027 consolidated net income guidance.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // --- ANYSCALE (+4 -> 10 total) ---
  Object.freeze({
    id: 'anyscale-contextual-headers',
    title: 'Anyscale RAG Patterns — Contextual Chunk Headers & Parent-Child Linking',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-CTX-P1',
        text:
          '# Contextual Retrieval Headers & Parent-Child Document Windows\n' +
          'Isolating a 300-character child chunk often strips crucial entity names, fiscal periods, or table column headers needed for accurate retrieval.\n\n' +
          'Contextual Retrieval prepends a concise metadata header ([Document · Section · Period · Table Header]) to every indexed passage before embedding and BM25 tokenization while preserving exact raw character offsets for span highlighting.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-CTX-P2',
        text:
          '## Decoupling Search Unit from Synthesis Parent Window\n' +
          'Searching small focused child slices yields tighter vector cosine focus, while expanding hits to their parent section window supplies full surrounding caveats at generation time.\n\n' +
          'Parent IDs map many-to-one without duplicating embedding storage vectors.\n\n' +
          'Sliding child windows averaging 320 UTF-16 code units capture sharp semantic nuclei without mixing unrelated subheadings.\n\n' +
          'During online assembly, adjacent child hits sharing the same parent identifier merge cleanly into contiguous evidence spans so prompt budgets avoid redundant duplicate text.\n\n' +
          'Empirical financial-filing benchmarks show contextual section headers cut cross-year confusion sharply when companies reuse identical table captions across fiscal reports.\n\n' +
          'Parent lookup stores index physical page bounds, section paths, and document digests cleanly in SQLite or key-value sidecars alongside the vector index.\n\n' +
          'Sibling-chunk stitching merges touching candidate windows that belong to the same continuous prose argument before token counting runs.\n\n' +
          'Contextualized BM25 indexes weigh raw passage terms at full TF strength while treating prepended document metadata tags as disambiguating boosts.\n\n' +
          'Incremental re-indexing updates changed section slices only, leaving untouched child vectors cached under content-addressed chunk SHA hashes.\n\n' +
          '### Contextual Prefix Envelope Format Specification\n' +
          'Every prepared child vector receives a deterministic structured envelope tag carrying collection, canonical document ID, fiscal period, section heading, and parent table schema name. Prepending immutable document headers ensures isolated short clauses never confuse fiscal dates or product families.\n\n' +
          '### Dual View Preservation During Highlight Inspection\n' +
          'Span highlighters render exact unmodified PDF characters inside UI drawers while passing contextualized chunks seamlessly into downstream dense encoders and Okapi BM25 term analyzers. Tracking clean original UTF-16 indices keeps document viewer underlines millimeter-exact.\n\n' +
          '### Sibling Span Coalescing Before Token Assembly\n' +
          'Merging contiguous retrieved child chunks under a shared parent section prevents overlapping boundary text from inflating assembled prompt token counts unnecessarily.\n\n' +
          '### Incremental Section Hash Caching\n' +
          'Fingerprinting section headers together with raw child passage strings avoids re-generating unchanged contextual envelopes across minor addendum edits.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-CTX-P3',
        text:
          '## Cost Control via Prefix Batching\n' +
          'When generating contextual headers offline over large filings, placing the full shared source document first in the prompt prefix reuses cached KV states and cuts token cost by up to 65 percent.\n\n' +
          'Deterministic metadata templates ([title | period | h2_heading]) offer a zero-LLM alternative with immediate offline determinism.\n\n' +
          'Ray Data map stages batch metadata header synthesis deterministically across CPU workers before streaming finalized chunks to GPU embedders.\n\n' +
          'Separating display formatting from lexical BM25 strings lets UI highlighters underline raw source quotes while dense retrieval leverages structural section context.\n\n' +
          'Regression audits confirm contextual headers never alter underlying source UTF-16 coordinates when linking citations back to the original PDF page.\n\n' +
          '### Prefix Reuse Economics on Batch Header Pass\n' +
          'Caching shared system templates and source document spans in HBM lowers marginal input prefill overhead sharply when indexing large filings.\n\n' +
          '### Deterministic Metadata Header Templates\n' +
          'Template-driven structural prefixes provide zero-latency reproducibility across local browser notebooks where external LLM header generation is off.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-CTX-P4',
        text:
          '## Measuring Contextual Header Lift Without Leakage\n' +
          'Ablations track Recall@5, MRR, and false-period collisions against un-prefixed chunks on held-out queries.\n\n' +
          'The reader records UTF-16 code-unit offsets in the raw page. A context header can help search without moving those positions.\n\n' +
          '### Toggleable Header Ablation Verification\n' +
          'Evaluating identical query sweeps with contextual headers toggled off versus on demonstrates measurable cross-period precision improvement quantitatively. Structured provenance spans maintain identical byte alignments under both toggle modes cleanly inside local benchmarks.\n\n' +
          '### Preserving Byte-Exact Span Highlighters\n' +
          'Keeping contextual header prefixes strictly isolated from rendered UI source offsets ensures citation jumps highlight raw PDF characters cleanly. Keeping synthetic headers outside UTF-16 slice maps preserves visual cursor inspection fidelity end-to-end.\n\n' +
          '### Deterministic Metadata Key Serialization\n' +
          'Concatenating canonical document titles, fiscal tags, and parent table IDs alphabetically removes prompt-order jitter across corpus refreshes. Deterministic envelope builders guarantee identically chunked vectors across repeated offline builds cleanly.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-colbert-late-interaction',
    title: 'Anyscale RAG Patterns — Bi-Encoder, ColBERT MaxSim & Cross-Encoder Reranking',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-COL-P1',
        text:
          '# Reranking Paradigms: Bi-Encoder, ColBERTv2 MaxSim, and Cross-Encoder\n' +
          'Comparing Bi-Encoder Dense Retrieval (78.6% Recall@10, 6.5 ms), ColBERTv2 Late Interaction (91.5% Recall@10, 24.0 ms, 4.80x index overhead), and Hybrid + Cross-Encoder Top-25 (93.8% Recall@10, 48.0 ms, 1.12x overhead) quantifies latency versus fine-grained token alignment.\n\n' +
          '| Retriever Architecture | Recall@10 (%) | p95 Rerank (ms) | Index Overhead |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| BM25 Lexical Baseline | 72.4 | 4.2 | 0.12x |\n' +
          '| Bi-Encoder Dense (384-d) | 78.6 | 6.5 | 1.00x |\n' +
          '| ColBERTv2 Late Interaction | 91.5 | 24.0 | 4.80x |\n' +
          '| Hybrid + Cross-Encoder Top-25 | 93.8 | 48.0 | 1.12x |',
        tables: Object.freeze([TABLES_BY_ID['tbl-retrieval-modes-bench']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-COL-P2',
        text:
          '## How ColBERT MaxSim Preserves Per-Token Fidelity\n' +
          'Instead of collapsing an entire 400-token chunk into a single mean-pooled embedding vector, ColBERTv2 keeps projected per-token vectors for query terms and sums maximum cosine similarity across document tokens.\n\n' +
          'Multi-vector token matrices multiply RAM footprint unless quantized with residual 2-bit codecs.\n\n' +
          'PLAID pruning filters inverted centroid lists rapidly to evaluate MaxSim scoring over only high-candidate token clusters.\n\n' +
          'Token-level interaction excels on rare multi-word product names and nested compliance qualifiers where pooled dense vectors smear subtle negation words.\n\n' +
          'Maintaining explicit index-size budgets helps teams weigh ColBERTv2 4.80x storage multipliers against single-vector HNSW latency SLAs cleanly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-COL-P3',
        text:
          '## Two-Stage Cascade: Fast Fusion into Cross-Encoder\n' +
          'Running joint self-attention across 50,000 passages is prohibitively slow online, so two-stage pipelines run Hybrid BM25 + Dense RRF (k=60) over the full index first, then pass only the Top-25 candidates to a Cross-Encoder.\n\n' +
          'Fine-tuning the first-stage Bi-Encoder via Multiple Negatives Ranking Loss (MNRL) narrows domain vocabulary gaps before reranking runs.\n\n' +
          'In-batch hard negatives mined from sibling fiscal years teach dense encoders to penalize wrong-quarter matches even under near-identical sentence templates.\n\n' +
          'Interactive notebooks plot stacked Hybrid RRF + Cross-Encoder contribution bars so engineers verify which stage reversed lexical versus semantic tie-breakers.\n\n' +
          'Cross-Encoder scores serve as calibrated relevance signals cleanly gated above explicit abstention thresholds.\n\n' +
          'Distilling slow 24-layer Cross-Encoder teachers into compact 6-layer student rerankers preserves over 98 percent of NDCG@10 gains at one-quarter GPU latency.\n\n' +
          'Temperature scaling aligns heterogeneous dense, BM25, and rerank logits onto interpretable confidence bands prior to answer gating.\n\n' +
          'Dynamic batching groups concurrent search candidate pairs cleanly across variable query lengths inside ONNX Runtime or TensorRT engines.\n\n' +
          '### Residual Codec Tradeoffs in Late Interaction Indexing\n' +
          'ColBERTv2 pairs centroid indexing with 2-bit quantized residual vectors so token-level MaxSim scoring scans candidate sub-matrices rapidly while containing index RAM blowup. Periodic centroid re-clustering keeps recall degradation negligible as dynamic corpora add fresh product announcements.\n\n' +
          '### Calibrating Two-Stage Cutoff Budgets\n' +
          'Recall ablation matrices sweep Stage-1 union candidate pools from Top-20 to Top-100 so Cross-Encoder reranking latency never chokes rare lexical exact-match queries. Dynamically expanding cutoffs strictly when Stage-1 RRF scores sit closely clustered improves borderline accuracy safely.\n\n' +
          '### Token-Level Interpretability Heatmaps\n' +
          'Recording per-query-token maximum similarity offsets highlights precisely which phrase inside a multi-paragraph compliance manual anchored the top late-interaction score.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-COL-P4',
        text:
          '## Selecting the Reranker Under Latency SLAs\n' +
          'Interactive browser and mobile flows with tight 150 ms end-to-end budgets prefer Hybrid RRF plus lightweight Cross-Encoder reranking on CPU/GPU, whereas batch compliance scanners leverage ColBERT residual compression cleanly.\n\n' +
          '### Dynamic Stage-1 Candidate Pool Sizing\n' +
          'Expanding Stage-1 RRF pools adaptively when candidate cosine margins sit narrowly improves hard recall cleanly inside multi-hop retrieval passes. Wider initial candidate pools feed stronger contextual tie-breakers to second-stage neural cross-encoders.\n\n' +
          '### Late Interaction Quantized Vector Footprint\n' +
          'Pairing 2-bit residual compression with PLAID centroid pruning trims dense token matrix overhead cleanly for large archival regulatory collections. Compact per-token vector codecs unlock laptop RAM feasibility while retaining crisp exact-phrase MaxSim scores.\n\n' +
          '### Batch Normalization of Heterogeneous Scores\n' +
          'Projecting lexical BM25 scores and dense similarities onto parameter-free reciprocal ranks eliminates domain-specific scalar tuning drift seamlessly across heterogeneous domains.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-multihop-decomposition',
    title: 'Anyscale RAG Patterns — Multi-Hop Query Decomposition & Evidence Merge',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-HOP-P1',
        text:
          '# Multi-Hop Query Decomposition & Sub-Question Verification Loop\n' +
          'Complex synthesis questions spanning two disjoint filings or product revisions fail under single-vector search because no one passage contains both half-answers.\n\n' +
          'Decomposition plans split composite questions into atomic sub-queries, execute parallel filtered retrievals, and verify each sub-claim separately before final synthesis.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-HOP-P2',
        text:
          '## Preventing Drift Across Iterative Hops\n' +
          'Each hop carries bounded retry caps (max_hops <= 3) and inherits strict metadata filters such as entity ID and fiscal cutoff so intermediate broad queries cannot inject stale distractor periods.\n\n' +
          'Unresolved sub-questions propagate partial missing-evidence markers explicitly rather than silently hallucinating bridge links.\n\n' +
          'Graph schedulers trace parent-child query trees so every final numeric derivation points back to specific sub-hop retrieval IDs.\n\n' +
          'Parallel sub-query execution caps total wall-clock latency to the slowest individual hop instead of scaling linearly across sequential tool round-trips.\n\n' +
          'Cycle detection prevents recursive decomposition loops from re-issuing identical normalized sub-questions.\n\n' +
          'Dependency DAGs separate independent parallel lookups from serial variable-binding hops where Hop 2 requires an entity resolved in Hop 1.\n\n' +
          'Structured numeric hops execute against SQL schema engines cleanly rather than asking prose LLMs to perform multi-hop addition inside scratchpads.\n\n' +
          'Execution budgets cap per-hop candidate expansion counts deterministically so fan-out latency remains predictable under complex nested queries.\n\n' +
          '### Entity-Pinned Metadata Propagation Across Sub-Hops\n' +
          'When Hop 1 resolves a specific subsidiary filing or fiscal quarter key, downstream sub-queries inherit strict metadata filters so Hop 2 never pulls outdated legacy annual periods. Immutable trace IDs bind sibling branch queries tightly onto matching regulatory provenance sets.\n\n' +
          '### Failure Propagation Over Partial Sub-Query Failures\n' +
          'Instead of filling gaps silently from model priors, orchestration graphs emit structured missing-hop diagnostics whenever any required dependency sub-query drops below threshold. Partial answers clearly delineate resolved primary hops from unverified secondary comparative claims.\n\n' +
          '### Sub-Query Cache Deduplication Across Fan-Out\n' +
          'Normalizing decomposed sub-questions chronologically lets concurrent composite evaluations reuse shared lexical and dense hop results directly without redundant vector scans.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-HOP-P3',
        text:
          '## Deduplicating Evidence Graphs Before Packing\n' +
          'Before context packing, returned spans from sub-queries deduplicate by canonical chunkId and re-rank by union score so repeated high-frequency paragraphs never crowd out secondary hop evidence.\n\n' +
          'Edges-first ordering keeps the primary claim and comparison hop on high-attention prompt boundaries.\n\n' +
          'Hop-tagged citation slots like [E1] (Hop 1) and [E2] (Hop 2) let answer verifiers confirm every causal branch carried distinct grounded support.\n\n' +
          'Token accounting budgets reserve balanced slots across sub-questions so long early passages never starve later comparative evidence.\n\n' +
          'Audit logs retain intermediate decomposition traces separately from end-user response citations.\n\n' +
          '### Balanced Hop Slot Quotas in Prompt Packing\n' +
          'Allocating fixed minimum slots per decomposed entity branch stops verbose background pages from crowding out essential numeric proof slices.\n\n' +
          '### Entity-Constrained Sub-Query Rewriting\n' +
          'Resolving pronoun ambiguities cleanly inside sub-hop expansion prompts improves BM25 exact term matching across disjoint multi-year disclosures.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-HOP-P4',
        text:
          '## Explicit Abstention on Missing Bridge Facts\n' +
          'If Hop 2 finds zero grounded citations for a required comparative entity, the overall verification controller transitions to PARTIAL or REFUSE instead of blending mismatched fiscal years cleanly.\n\n' +
          '### Unresolved Sub-Hop Diagnostic Traces\n' +
          'Recording which decomposed query branch returned empty grounded support helps engineers widen synonyms or adjust missing domain terminology rapidly. Inspectable hop diagnostic objects preserve full retrieval failure breadcrumbs cleanly for root-cause debugging.\n\n' +
          '### Separating Multi-Entity Comparison Windows\n' +
          'Tagging each retrieved passage with its originating hop query ID guarantees verifier passes never satisfy Entity A criteria using Entity B text. Entity isolation enforces clean per-company attribution inside cross-vendor quantitative briefings.\n\n' +
          '### Acyclic Sub-Query Graph Termination\n' +
          'Normalized query-string bloom checks prevent iterative decomposition loops from expanding circular paraphrased sub-questions endlessly, locking bounded latency determinism.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-ocr-dual-index',
    title: 'Anyscale RAG Patterns — Layout-Aware OCR & Dual Table/Prose Indexing',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-OCR-P1',
        text:
          '# Layout-Aware Document Parsing & Dual Table/Prose Index Paths\n' +
          'Naive PDF text dumps interleave multi-column footnotes and floating table captions, corrupting dense embeddings.\n\n' +
          'Production ingestion routes clean native-text streams through bounding-box column ordering while dispatching scanned multi-column scans to layout OCR models, emitting both semantic chunks and structured relational rows.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-OCR-P2',
        text:
          '## Dual Indexing: Summary Representation vs Exact Table Row Schema\n' +
          'Embedding a natural-language table summary catches conceptual queries cleanly while preserving full cell numeric precision inside an indexed relational store.\n\n' +
          'Each table summary retains a foreign key pointing back to exact structured row coordinates and physical page numbers.\n\n' +
          'Dual-indexing lets natural-language questions locate relevant schedule documents rapidly while delegating sums and shares to deterministic SQL tables.\n\n' +
          'Reading-order reconstructors sort multi-column bounding boxes top-to-bottom per column prior to chunking so prose sentences never jump mid-line across margins.\n\n' +
          'Confidence heatmaps flag scanned tables with warped cell lines cleanly for offline human verification.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'ANY-OCR-P3',
        text:
          '## Guarding Header-to-Cell Continuity Across Page Breaks\n' +
          'Multi-page financial schedules often repeat column units only on page N while continuing rows onto page N+1.\n\n' +
          'Layout parsers propagate parent column headers and currency multipliers across continuation pages before atomic serialization runs.\n\n' +
          'Footnote markers inside parsed numerical cells attach cleanly as provenance warnings rather than silently distorting parsed floats.\n\n' +
          'Dual-path verification asserts extracted Markdown pipe tables match structured SQL table row counts with zero dropped totals.\n\n' +
          'Cell-coordinate overlays highlight exact bounding boxes back onto rendered PDF page images so human reviewers verify OCR outputs effortlessly.\n\n' +
          'Table caption extractors propagate units like millions, basis points, and kilowatts directly into indexed relational table metadata records.\n\n' +
          'Heuristic header detectors distinguish decorative rule lines cleanly from genuine column separators across SEC and technical datasheet tables.\n\n' +
          '### Bounding-Box Multi-Column Reading Order Recovery\n' +
          'Geometric layout analyzers cluster XY coordinate intervals per visual column strip before joining lines, preventing left-column footnotes from slicing across right-column income metrics. Topological column sorting enforces left-to-right page flow reliably across dense financial filings.\n\n' +
          '### Foreign-Key Traceability Between Summary Chunks & SQL Tables\n' +
          'Every natural-language schedule summary embeds its canonical table ID so text searches jump straight into deterministic relational SQL calculations. Bidirectional links keep prose commentary tightly anchored to verified cell coordinates across multi-page reports.\n\n' +
          '### Handling Merged Row Headers During OCR Reconstruction\n' +
          'Spanned subtotal header rows unfold explicitly down child detail entries during CSV serialization so downstream relational filters never lose parent group categories.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'ANY-OCR-P4',
        text:
          '## Regression Pinning Extracted Artifacts\n' +
          'Versioned parse schemas compare extracted table cell counts and UTF-16 character checksums on sample documents prior to deploying upstream PDF parser upgrades.\n\n' +
          '### Multi-Column Baseline Ordering Invariants\n' +
          'Checking extracted sentence adjacency metrics against labeled dual-column benchmark pages catches accidental cross-column line merges before indexing. Topological visual sorting tests prevent interleaved footnote corruption across complex annual schedules.\n\n' +
          '### Numeric Cell Multiplier Inheritance\n' +
          'Propagating currency headers down grouped table rows cleanly preserves scaling semantics even when child rows span page-break boundaries. Explicit scale labels block unannotated dollar-versus-percentage unit confusion downstream.\n\n' +
          '### Automated Layout Diff Snapshot Suites\n' +
          'Pinning expected table row counts and UTF-16 span digests inside CI catches silent downstream PDF parser drift cleanly across quarterly filings.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // --- SYSTEMS (+8 -> 8 total) ---
  Object.freeze({
    id: 'sys-agent-continue-l1-l6',
    title: 'Agent Continue v5.9.1 · A running bridge and a failed request',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-AC-P1',
        text:
          "# A running bridge and a failed request\n" +
          "This Agent Continue v5.9.1 example starts with a Windows process that answers a health check. The browser extension still cannot use an agent tool. A running process answers only the first question. Can the extension pair with that process?\n\n" +
          "In the pinned /ext/status handler, a request can reach the process and receive HTTP 403 with invalid_extension_token. The handler could not resolve the extension token. That response is enough to distinguish the failure from a process that never answered.\n\n" +
          "The sample uses six layers of L1–L6 diagnostics. L1 covers browser permissions. L2 covers the local bridge process. L3 follows the relay. L4 checks the pairing used by the request. L5 asks whether a tool ran. L6 checks whether the operator paused or revoked access.\n\n" +
          "The sample groups 18 core tools and 8 toggleable Computer Use tools. Those counts describe the example. The availability of an individual tool depends on the session and its permissions.",
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-AC-P2',
        text:
          "## What POST /ext/self-test can establish\n" +
          "In the POST /ext/self-test example, readiness shows that the bridge answered. Pairing checks the extension’s identity. The tool result shows what the requested operation returned.\n\n" +
          "Consider a synthetic trace in which the local readiness check succeeds and /ext/status returns 403. Repeating the readiness check leaves the pairing question open. The relevant evidence is the response to the request that carried the extension token.\n\n" +
          "Keep the host and request path fixed. In a second trace, the handler resolves the token. That removes this particular reason for rejection. The result of the requested tool call remains a separate observation.\n\n" +
          "A diagnostic can also encounter an unknown session or a paused bridge. A status code has meaning together with its endpoint, the preceding action and the returned reason. Recording only the code loses this distinction.\n\n" +
          "The project source link opens the status handler in a fixed revision. The two traces here illustrate how to reason about its condition. They are examples a reader can inspect without connecting to a device.",
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-AC-P3',
        text:
          "## Which action did the agent actually attempt?\n" +
          "Imagine a remote user asking the agent to read a file and then show a window. The first step can finish while the second waits for an interactive desktop. A single green badge would hide which result is still missing.\n\n" +
          "The 18 core operations in this sample include file and process work. The 8 toggleable Computer Use operations interact with the desktop. An available tool name tells the reader what could be requested. The returned observation shows which request ran.\n\n" +
          "Suppose the agent lists a file and the user later changes the active window. A screenshot from before the switch describes the old window. To identify the current one, the agent needs an observation after the switch.\n\n" +
          "An operator can pause the bridge between those actions. A previous successful read still belongs to the earlier request. The new operation needs its own result, including any refusal.\n\n" +
          "The useful record pairs an action with its target, the observed response and what the user could see afterward. A short redacted explanation can preserve these facts without including a token or the contents of a personal file.",
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-AC-P4',
        text:
          "## Why the same badge can describe two situations\n" +
          "Both example sessions show a running bridge. The first extension request receives invalid_extension_token. In the second session the pairing check succeeds, yet the requested operation has no recorded result. The same badge leaves different work to do.\n\n" +
          "For the first session, inspect the pairing response. For the second, follow the tool request to its result. A fresh health check repeats evidence that both sessions already share.\n\n" +
          "Now keep the evidence fixed and change the question. Asking whether the Windows process answered can be resolved from the readiness probe. Asking whether the extension paired needs the status response. Asking whether the task finished needs the actual output.\n\n" +
          "The original status handler supplies the condition for the 403 response. A synthetic L1–L6 trace gives the surrounding example. Neither establishes what happened on a particular workstation.\n\n" +
          "The project summary links to the original file and line range. Open it to compare the request check with the response branch. The notebook does not contact the bridge, run the self-test or use any device credentials.",
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-weflow-rbac-rag',
    title: 'WeFlow · Which roles can read a company document?',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-WF-P1',
        text: 'Which WeFlow roles can read the cost sheet?\n\nA client and a salesperson search for the same cost sheet in the same project. The sheet belongs to private_company. Which search may return it? WeFlow uses role-based access control (RBAC). In the Python hybrid reader, ALLOWED_DOMAINS_BY_ROLE gives a client access to public_client. The welcoming role adds welcoming_showcase. The sales role adds private_company, and dev also gets internal_dev. Only sales and dev qualify for this sheet. The SQLite query builds a list of eligible records. A record on that list can still miss the search results.\n\n| Role Tier | Allowed Domains | Additional Domain | Can read private_company |\n| --- | --- | --- | --- |\n| client | 1 | public_client | No |\n| welcoming | 2 | welcoming_showcase | No |\n| sales | 3 | private_company | Yes |\n| dev | 4 | internal_dev | Yes |',
        tables: Object.freeze([TABLES_BY_ID['tbl-weflow-rbac-tiers']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-WF-P2',
        text: 'An eligible guide disappears from search\n\nSwitch to a public guide that the client can open. In a local SQLite test with synthetic records, the word “cutoff” appeared in 39 internal notes and the guide. With vectors off, HybridRAGStore returned the guide. A second run put 40 internal notes before the guide. The search returned nothing. The FTS5 query takes up to 40 matches across the index. This time all 40 were internal. The reader kept only IDs on the client’s list, leaving none to rank. The query specifies no order, so inspect the actual batch before predicting which record will be missing.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-WF-P3',
        text: 'Where the reader checks permission\n\nThe standalone WeFlowRBACHybridRAG reader applies the domain condition inside its SQLite query before the ordered limit. It returned the guide in both trials. It also gives an unknown role the public client view. HybridRAGStore raises PermissionError for that role. The browser lab estimates keyword scores from word overlap on permitted examples. To investigate a missing result, record which reader ran and which IDs it received. A separate rule, PROVENANCE_RANK, stops an ai_candidate from replacing a user_fact with the same chunk ID in the hybrid store.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-WF-P4',
        text: 'Which tools can the assistant see?\n\nA morning briefing needs status and history. The candidate menu also contains tools to log a trace and send a message. In read-only mode, RoleToolPruner checks the approved names before it considers returning a short menu. Only status and history survive this four-tool example. Without an approved list it returns an empty menu. Across the full Model Context Protocol (MCP) catalog, WEFLOW_PURE_READ_TOOLS lists 11 of 34 tools. Those counts describe the catalog. A document role alone does not tell you which tools a caller may use or whether a call ran.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-debate-engine-sarif',
    title: 'DebateEngine · Which findings reach the code scan?',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-DEB-P1',
        text: '# Why a warning can disappear from a code review\nTwo export requests see an empty queue before either reserves a job. Both start work. A reviewer can describe that race in a structured critique. DebateEngine requires a target area, defect type, severity, evidence, suggested fix, kind of fix and confidence. These fields help an engineer reproduce the overlap. A test still has to show that both callers receive the same job ID and that only one job enters the queue.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-DEB-P2',
        text: '## When two calls produce one readable critique\nIn revision 124c0e6, the browser routes /api/quick-critique and /api/chat run one round. Suppose A returns a structured critique, B returns malformed text and C times out. Two calls count because SUCCESS and PARSE_FAILED qualify. Only A supplies evidence. With budget left, the judge can return a verdict. If A also fails to parse, the two calls still count. The judge is skipped and the result says NO_READABLE_CRITIQUES.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-DEB-P3',
        text: '## How a second round changes the verdict\nA job submitted to /v1/debate can run a second round. In a scripted payment example, the first round produces three qualifying calls and two readable critiques. The next round has just one of each. The job finishes with QUORUM_FAILED and keeps the warning about an expiring retry key. First-round critiques guided the revisions. Only the last round supplies the qualifying_reviews and readable_critiques counts in the final result.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-DEB-P4',
        text: '## What the score and the SARIF file measure\nTwo revisions adopt suggestions. One is MAJOR and one is MINOR. The Conformity Impact Score (CIS) is 0.5. Relabel the major suggestion as minor and CIS rises to 1.0 without any change to the revisions. The score cannot explain the reviewers’ motives. The SARIF exporter reads critiques_summary. An objection recorded only in preserved_minority_opinions produces no finding. Adding the same risk as a MAJOR critique yields a warning. When the source region is missing, line 1 is a placeholder.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-reviewreceipt-blind',
    title: 'ReviewReceipt · Which draft did each person choose?',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-RR-P1',
        text: '# ReviewReceipt hides names and reverses the draft order\nReviewReceipt uses two distinct registered reviewers in its signed-in /blind workspace. The public demo uses two local voting slots on one device. Two votes there can come from one person.\n\nZhentong Ye built ReviewReceipt to compare AI-generated answers. A room owner fixes one question, a rubric and two drafts. The server chooses the first order at random and reverses it for the second reviewer. The project README describes both modes.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-RR-P2',
        text: '# Why two different buttons can select the same answer\nIn the sample posting in Engineering Notes 41, the job starts in January and can continue through summer. Only Candidate 2 makes that start date clear to a student available in June. It appears in slot B for one reviewer and slot A for the other. Their B and A ballots both select Candidate 2. Two A votes would split the result. In src/actions/blind.ts at b123d67, readBlindRoom uses each reviewer\'s saved order to map a button back to the original draft after both votes lock.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-RR-P3',
        text: '# A locked ballot can still need a receipt\nReviewReceipt uses React, TypeScript and Hono. The submitBlindVote action saves the choice and reason before it tries to sync a separate receipt. If that second step fails, the vote can be confirmed while receiptSynced is false. The reviewer can retry the sync. A changed choice or reason is rejected after the vote locks. Before both ballots arrive, the owner sees progress without individual choices. The isolated tests in src/actions/blind.test.ts exercise this sequence with a simulated store.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-RR-P4',
        text: '# Matching votes can leave a review inconclusive\nIn the support example in Engineering Notes 42, neither reviewer knows the installed version, so both select Tie / cannot judge. At reveal, ReviewReceipt maps each tie vote to a null draft number. A simple equality check reports agreement. In src/scope/decision-receipt.ts, reviewOutcome calls two abstentions inconclusive, two votes for the same draft aligned, and a vote plus an abstention disagreement. The receipt records human preference. A reviewer still needs evidence before recommending the update.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-cs496-preconditions',
    title: 'CS 496 · When the version of a manual changes the answer',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-CS496-P1',
        text: '# A missing patch number changes the CS 496 decision\nZhentong Ye built the CS 496 Evidence Agent as an individual Northwestern project. Its test fixture requires release 15.0.90, platform 15 and imager X. Those values are sample rules for a support assistant. The release minimum comes from the fixture, which makes no claim about a shipping Zebra device. With platform and imager fixed, 15.0 leaves the patch unknown. The Python test in test_typed_precondition.py shows that 15.0.9 falls short and 15.0.90 meets the minimum. The caller must supply the installed version separately from the manual edition.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-CS496-P2',
        text: '# A known failure takes priority over a missing detail\nIn the CS 496 hardware example, the caller reports 15.0.9 against a sample minimum of 15.0.90 and omits the imager label. typed_precondition.py compares numeric version components. The patch already fails, so precondition_policy.py returns DOCUMENTED_PRECONDITION_NOT_MET. If the release meets the minimum and the imager alone is missing, it returns CLARIFY_PRECONDITION_STATE. When all three pass, the result is REVIEW_CANDIDATE_PRECONDITIONS_MET. The gate has no way to verify the physical device.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-CS496-P3',
        text: '# COMPLETE.json records which files reached the reviewer\nThe offline CS 496 case workbench creates a fresh directory. For a review it writes handoff.json and handoff.html, then writes COMPLETE.json last with the byte count and SHA-256 digest of each file. An interruption can leave a readable verdict in a folder with no completion receipt. In case_workbench.py at 1d1479b, even a complete bundle records network_called, model_inference_performed, answer_approved and publication_approved as false. A complete transfer leaves approval to a person.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-CS496-P4',
        text: '# A matching passage can still contradict the draft\nIn a fictional recovery ticket in Engineering Notes 38, a manual tells the technician to connect module X by USB. The draft recommends Bluetooth. The CS 496 retrieval review recomputes the candidates and checks the selected URL, anchor, text_sha256 and raw capture identity. A change in text at the same URL invalidates the old selection. Even when the files match, the passage supports USB alone. The handoff in reviewer_handoff.py leaves the source and the meaning of the claim for a reviewer to check.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-universal-email-mcp',
    title: 'Universal Email MCP · Why a saved draft can still need approval',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-MAIL-P1',
        text: '# Saving a reply and sending it are separate actions\nAn assistant prepares a reply to one supplier. The local Universal Email MCP server returns a draft ID. A teammate finds the draft and asks when it arrived.\n\nThe ID answers a smaller question. The draft store has a copy of the message. An outbound request to the mail provider comes later. The local mock provider lets us see the gap by counting messages in its outbox before and after a permitted call.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-MAIL-P2',
        text: '# A change on the Cc line\nThe reviewer approved the first draft. A teammate then added a second recipient without changing the body. The local draft store includes To, Cc and Bcc in the content it hashes. A new recipient changes that fingerprint.\n\nAn old approval for the same draft ID now fails the content check. A policy check might stop the request even earlier if the address lies outside the allowed recipients.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-MAIL-P3',
        text: '# A job can remain in the queue\nThe cloud worker checks a different record. In src/engine/jobs.ts a job can carry its own approval. Otherwise the worker needs an active grant that covers this account, recipient list, mail type and automatic sending. The check uses the copied and blind-copied recipients too.\n\nIf neither path allows the action, the worker leaves the job unclaimed. Queueing the job alone cannot tell the operator whether a supplier will receive it.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-MAIL-P4',
        text: '# What a missing reply leaves open\nIn the local send path the server consumes the approval before it calls the provider. Suppose the client disconnects after that first step. A second attempt with the same token may be rejected in two histories. The first attempt may have stopped before the provider saw it, or the provider may have accepted it and lost the response.\n\nLook for a matching provider record. The token records use of permission. It cannot settle whether delivery happened.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-newspulse-walkforward',
    title: 'NewsPulse · How late can a headline arrive?',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-NP-P1',
        text: '# What NewsPulse knew when it made a prediction\nThe Northwestern CS 310 team built NewsPulse to study news sentiment and later price movements. Zhentong Ye wrote the Signal handler and Python command-line client. The client calls three AWS Lambda handlers in order. Analyze stores articles and daily sentiment in DynamoDB. Correlation reads that history and saves prices. Signal needs those saved values for its walk-forward backtest. A failed price write stops the client before the last call. Engineering Notes 48 traces the dependencies.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-NP-P2',
        text: '# A daily window can include news after the market close\nNewsPulse groups headlines by UTC calendar day. For day t, the walk-forward rule uses the preceding 30 calendar days to fit a delay of one to three trading days and establish the sentiment baseline. Monday\'s own headlines supply Monday\'s score. With a one-day delay, Tuesday\'s return grades it. Monday\'s UTC group can still include news after the New York close. Enforcing a 4 p.m. cutoff would require article arrival times. The look-ahead bias example in Engineering Notes 48 shows why the two checks differ.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-NP-P3',
        text: '# The sample strategy got nine of twenty calls right\nThe NewsPulse console\'s built-in AAPL sample contains 270 articles over 90 days. Several articles share a date, and 72 trading days have matching price data. The example excludes neutral signals, missing future returns and flat prices from both sides of the comparison. That leaves 20 scored predictions. The strategy gets 9 right, or 45 percent. An always-up baseline gets 11 right, or 55 percent. These are sample results from the CS 310 demonstration described in Engineering Notes 48.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-NP-P4',
        text: '# A backtest needs the same inputs at every step\nThe NewsPulse console at d518d17 remembers the normalized ticker, number of days, sample or live mode and server address after Analyze. Lowercase aapl still matches AAPL. Switching from 90 days to 30 before Correlation requires a reset. A pasted JSON result bypasses this sequence and appears as an unverified import. Engineering Notes 49 illustrates the risk with 30 days of news and 90 days of prices. Even matching dates cannot establish that two server calls read the same revision of the data.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-academic-skill-rubrics',
    title: 'Academic writing tools · What a title check and a sentence count can show',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-ACAD-P1',
        text: '# What a Python title checker can see\nZhentong Ye\'s Research & English Academic Paper Writing Guide draws on Yu Jing\'s 13-lecture course. Engineering Notes 50 also credits Zhuang Liu\'s writing guide. The historical v4.7.5 title checker uses the Python standard library. The sample title "A Novel Framework for Visual Question Answering" has seven words. The script check_title.py flags the word novel. Removing it clears the warning. The script reads a title, so a coauthor still has to say which part of the model changed and what evidence supports the claim.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-ACAD-P2',
        text: '# A shorter average without a single edit\nEngineering Notes 51 compares two revisions of measure_prose_rhythm.py on the same LaTeX paragraph. At 036777d, the script drops sentences shorter than four words. Its five remaining sentences contain 29 words, averaging 5.8. At ee478d9, the minimum is one word. The sentence "Transfer was weak." now counts, bringing the total to 32 words across six sentences, or about 5.3 per sentence. For a fair comparison of two drafts, count both with the same script version.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-ACAD-P3',
        text: '# Why one short sentence changes the spread\nIn the writing guide\'s worked example, measure_prose_rhythm.py first counts sentences of 6, 5, 6, 7 and 5 words. Including a final three-word finding lowers the mean and raises the coefficient of variation from 0.129 to 0.234. The script divides the population standard deviation by the mean. That ratio describes how much sentence lengths vary. Whether the short finding about weak transfer belongs in the paper depends on the experiments. Engineering Notes 51 gives the paragraph and the two counters.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-ACAD-P4',
        text: '# How the evidence narrows a claim in the OSEF paper\nEngineering Notes 50 uses the OSEF v3 preprint to show what a wording check can miss. On three-step NIV examples, pooling overlapping windows for the same plan led the best single prediction by 2.40 percentage points in joint success on a 16-bin grid. With the same predictions and unrounded annotation boundaries, it trailed by 3.10 points. A reader needs the scoring rule to interpret the gain. Section 6.5 of the paper supplies that comparison. The Python title checker never reads it.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // --- MULTIMODAL (+6 -> 6 total) ---
  Object.freeze({
    id: 'mm-osef-compatible-mass',
    title: 'OSEF (arXiv:2607.29401v3) — Compatible-Mass Decoding & Temporal Grounding',
    collection: 'multimodal',
    fiscalPeriod: 'Reference',
    docType: 'research-preprint',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'MM-OSEF-P1',
        text:
          '# OSEF: Joint success under MAP and compatible-mass decoding\n' +
          'This notebook transcribes four matched development comparisons from Table 3(b) and one reference-sensitivity check from Section 6.5 in OSEF v3, by Zhentong Ye and co-authors. Baseline Joint (%) is point MAP. OSEF Fusion (%) applies compatible-mass decoding to the same trained system within each row. CrossTask uses a CONQUER-derived locator and a window planner. The paper computes paired changes before rounding.\n\n' +
          '| Matched Evaluation Split | Baseline Joint (%) | OSEF Fusion (%) | Delta (pp) |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          TABLES_BY_ID['tbl-osef-dev-metrics'].rows.map((row) => {
            const split = row['Matched Evaluation Split'];
            const baseline = row['Baseline Joint (%)'].toFixed(2);
            const compatibleMass = row['OSEF Fusion (%)'].toFixed(2);
            return `| ${split} | ${baseline} | ${compatibleMass} | ${row['Delta (pp)']} |`;
          }).join('\n') + '\n\n' +
          'Sources: https://arxiv.org/html/2607.29401v3#S5.T3 and https://arxiv.org/html/2607.29401v3#S6.SS5',
        tables: Object.freeze([TABLES_BY_ID['tbl-osef-dev-metrics']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'MM-OSEF-P2',
        text:
          '## What counts as joint success?\n' +
          'Cross-video scene procedure planning returns a video, a time interval, and an ordered action plan. Joint success requires the correct video, at least 0.5 intersection over union for the interval, and every action label in order to match a single annotated reference. A plan that matches one reference can pass the plan score while a time window in another recording passes the video–interval score. That combination fails joint success.\n\n' +
          'Across four matched development comparisons on NIV, CrossTask, and COIN, compatible-mass decoding increased mean joint success by 2.40 to 6.79 percentage points. Within each pair the weights, candidates, interval-conditioned predictions, and references stay fixed. Those comparisons measure a change in decoding within each system.\n\n' +
          'Sources: https://arxiv.org/html/2607.29401v3#S4 and https://arxiv.org/html/2607.29401v3#S6.SS3',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'MM-OSEF-P3',
        text:
          '## Why the reference endpoints matter\n' +
          'Section 6.5 holds every NIV three-action prediction and reference-example identity fixed. With 16-bin reference intervals, MAP scores 26.93% and compatible mass scores 29.33%. With the original annotation endpoints, MAP scores 19.42% and compatible mass scores 16.32%. The paired gain moves from +2.40 to -3.10 percentage points. The selected videos, intervals, and plans are the same under each scoring convention.\n\n' +
          'A prediction near the evaluation cutoff can pass with one reference projection and fail with another. In supplementary Figure S3, the horizontal axis varies the evaluation IoU cutoff while compatible-mass decoding keeps its own cutoff fixed at 0.5.\n\n' +
          'Source: https://arxiv.org/html/2607.29401v3#S6.SS5',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'MM-OSEF-P4',
        text:
          '## How compatible-mass decoding pools complete plans\n' +
          'Point MAP picks the single highest-probability video–interval–plan hypothesis. Compatible mass instead scores a proposed interval and complete plan by adding the joint probabilities of that same ordered plan across intervals from the same video with IoU at least 0.5 to the proposed interval. Each interval can contribute even when a different plan is its own most probable sequence. The compatible sets are computed for each proposed interval and can overlap.\n\n' +
          'Figure 3(b) is an illustration. Two same-video intervals contribute about 0.30 and 0.29 to one complete plan, giving it more support than a single hypothesis at 0.31. The full example in the supplement uses all candidate intervals to choose the final endpoints. The reported experiments evaluate the resulting decision on development data.\n\n' +
          'Sources: https://arxiv.org/html/2607.29401v3#S5.SS3 and https://arxiv.org/html/2607.29401v3#osef-cm-examples',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'mm-llava-gi-lora-vqa',
    title: 'LLaVA-GI · Which Kvasir-VQA images did training include?',
    collection: 'multimodal',
    fiscalPeriod: 'Reference',
    docType: 'research-study',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'MM-GI-P1',
        text: '# How many Kvasir-VQA questions used images absent from training?\nIn the LLaVA-GI student and faculty study at Wenzhou-Kean University, the team adapted LLaVA-13B with low-rank adaptation (LoRA). Zhentong Ye audited the saved validation results. The 322 questions used 19 distinct image IDs. One image ID also appeared in training and accounted for 16 questions. That leaves 306 questions across 18 image IDs absent from the training list. Engineering Notes 46 counts records in the two dataset.json files. These counts say nothing about clinical accuracy.\n\n| Validation group | Questions | Distinct image IDs |\n| --- | --- | --- |\n| All validation | 322 | 19 |\n| Image ID present in training | 16 | 1 |\n| Image ID absent from training | 306 | 18 |',
        tables: Object.freeze([TABLES_BY_ID['tbl-llava-gi-eval']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'MM-GI-P2',
        text: '# Matching an answer to a question takes two keys\nIn the LLaVA-GI archive at a856fa5, data/validation/answer1.jsonl holds the predictions. The Kvasir-VQA audit in Engineering Notes 46 pairs each answer with an image ID and the exact prompt. All 322 predictions match distinct validation pairs. No complete image, question and answer triple repeats across the training and validation sets. Yet dropping the question reveals one shared image ID. An image can return with a different question, and identical photographs saved under different IDs would need another check.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'MM-GI-P3',
        text: '# Why a vague reply can earn full ROUGE-1 recall\nConsider the illustrative reference "yes" in Engineering Notes 46. Both "yes" and "yes or no" contain its only word, so both get ROUGE-1 recall of 1.0. Strict exact match accepts just "yes" and would also reject "Yes." unless the scorer normalizes case and punctuation. For longer descriptions, CIDEr can compare word sequences with reference answers. This example explains a scoring choice for LLaVA-GI. It supplies no measured advantage for one LoRA rank or evidence of diagnostic accuracy.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'MM-GI-P4',
        text: '# Did the LLaVA-GI question reach the model?\nIn the team\'s batch_test.py at a856fa5, the parent can log a question while the interactive child expects it on standard input. The first command item, CUDA_VISIBLE_DEVICES=0, can also be mistaken for a program name. Engineering Notes 47 uses an echo process to isolate the missing text. The separate llava/eval/model_vqa.py path inserts an image marker and passes input_ids and images to model.generate. Verifying a live run would require checking those inputs. The echo test never runs a vision model.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'mm-qwen-vl-chart-ocr',
    title: 'Multimodal Ingestion — Vision-Language PDF Chart & Equation Parsing',
    collection: 'multimodal',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'MM-OCR-P1',
        text:
          '# Vision-Language Chart Extraction vs Raw PDF Text Dumps\n' +
          'Bar charts, waterfall bridges, and vector callouts carry quantitative disclosures omitted completely from underlying PDF character streams.\n\n' +
          'Vision-language renderers inspect page images at 150–200 DPI to serialize legend colors, axis ticks, and annotated bars into structured YAML/JSON alongside text chunks.\n\n' +
          '### Isolating Multi-Series Bar Heights From Embedded Vectors\n' +
          'Rasterizing high-density presentation charts extracts exact callout numbers even when financial PDFs store labels as unsearchable glyph vector outlines rather than Unicode streams. Decoding color legends together with axis grid bounds resolves multi-year metric values cleanly without losing series orientation.\n\n' +
          '### Cross-Checking Chart Totals Against Structured Footnotes\n' +
          'Pairing vision-language extracted chart tuples directly with structured paragraph unit validators eliminates hundred-to-million scaling errors before SQL ingestion.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'MM-OCR-P2',
        text:
          '## Bounding Token Cost via Selective Page Routing\n' +
          'Applying heavy VLM inference across every text page adds redundant latency; triage heuristics scan for embedded vector drawings or dense image rectangles to dispatch VLMs strictly onto chart-bearing pages.\n\n' +
          '### Pre-VLM Vector Drawing Triage Rules\n' +
          'Inspecting PDF content operators for dense Bézier curves and raster image XObjects routes only figure-rich pages onto visual extraction workers. Skipping plain narrative prose pages cuts cluster GPU OCR demand sharply without sacrificing quantitative chart recall.\n\n' +
          '### High-DPI Axis Tick & Bar Legend Rendering\n' +
          'Rasterizing chart pages cleanly at 200 DPI sharpens tiny superscript exponents, negative percentages, and muted stacked-bar palette hatches for multimodal Vision-Language parsers.\n\n' +
          '### Cross-Checking Total Bars Against Summary Disclosures\n' +
          'Summing parsed stacked chart segments programmatically and matching them against body headline totals flags OCR digit misses immediately during automated ingestion runs.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'MM-OCR-P3',
        text:
          '## Cross-Checking Extracted Numbers Against Footnotes\n' +
          'Parsed chart tuples trigger cross-validation against caption units (millions vs percentages) before entering verified structured SQL tables.\n\n' +
          '### Series Legend & Axis Tick Reconciliation\n' +
          'Cross-referencing extracted legend color swatches against nearby summary totals catches bar-order swaps before ingested metrics reach retrieval. Explicit scale validation prevents mistaking basis-point charts for raw percentage revenue shares cleanly.\n\n' +
          '### Separating Annotated Data Labels From Trendlines\n' +
          'Filtering smoothed dashed trend curves away from discrete quarterly numeric bar heights keeps structured YAML tuple emissions strictly aligned to printed actuals.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'MM-OCR-P4',
        text:
          '## Deterministic Fallback on Degraded Scans\n' +
          'Low-DPI blurred screenshots retain explicit confidence uncertainty warnings rather than silently hallucinating occluded axis labels.\n\n' +
          'Chart extractor pipelines decode clustered bar colors cleanly into normalized legend key-value arrays alongside unit scale tags.\n\n' +
          'Vector drawing heuristics distinguish embedded schematic arrows from rasterized figure thumbnails prior to selective VLM dispatch.\n\n' +
          'Structured JSON table outputs bind back cleanly to rendered PNG thumbnail coordinates for fast reviewer verification.\n\n' +
          '### Selective Visual Dispatch Under Page Throughput Budgets\n' +
          'Skipping vision-language inference on clean text-only pages while triggering 200-DPI figure extraction on dense financial charts balances extraction cost cleanly. Pre-routing content operator scanners detect chart regions ahead of heavy GPU multimodal inference.\n\n' +
          '### Unit Scale Reconciliation Against Caption Notes\n' +
          'Reconciling axis multipliers against table headers ensures percentages, thousands, and USD millions retain exact scaling provenance. Automated sanity validators flag illegible axis ticks with explicit uncertainty badges rather than guessing missing bar heights.\n\n' +
          '### Bounding-Box Figure Provenance Backlinks\n' +
          'Binding extracted chart series tuples to rendered page crop coordinates lets human verification reviewers confirm legend color assignments visually against original scans.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'mm-video-temporal-grounding',
    title: 'Multimodal Retrieval — Video Keyframe Indexing & Boundary IoU Sensitivity',
    collection: 'multimodal',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'MM-VID-P1',
        text:
          '# Temporal Action Proposals & IoU Threshold Calibration\n' +
          'Uniform frame sampling misses fast state transitions like tool handoffs, whereas shot-boundary plus optical-flow delta sampling captures crisp before/after visual states with half the decoded frames.\n\n' +
          '### Adaptive Keyframe Extraction Budgets\n' +
          'Allocating higher frame decode budgets near sharp motion peaks preserves short transitional grasp cues without bloating index storage. Static blank transition frames drop away dynamically via optical-flow delta pruning ahead of CLIP encoding.\n\n' +
          '### Multi-Window Start & Goal Overlap Retrieval\n' +
          'Storing 4-second atomic motion descriptors beside 32-second clip summaries allows hierarchical search indexes to match brief tool state changes and broad multi-step goals together.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'MM-VID-P2',
        text:
          '## Multi-Scale Temporal Windows for Start & Goal Retrieval\n' +
          'Indexing candidate clips at overlapping 4-second, 12-second, and 32-second pyramid spans enables retrieval across both fine-grained single actions and multi-step procedures.\n\n' +
          '### Cross-Window Overlap Suppression\n' +
          'Deduplicating near-identical pyramid span candidates before context assembly keeps top retrieval slots diverse across distinct clip segments. Non-maximum temporal suppression retains crisp high-evidence start/goal intervals cleanly across overlapping candidate boundaries.\n\n' +
          '### Temporal Anchor Verification Against Action Verbs\n' +
          'Matching optical state changes strictly alongside spoken ASR action verbs confirms keyframe candidate boundaries capture physical tool state shifts reliably.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'MM-VID-P3',
        text:
          '## Annotator Jitter & Discrete Quantized Benchmarks\n' +
          'Discrete quantized temporal bins tolerate human annotation boundary variance gracefully compared with strict raw-second IoU thresholds on ambiguous transitions.\n\n' +
          '### Diagnosing Boundary Variance Versus Sequence Errors\n' +
          'Tracking quantized-bin versus human-endpoint deltas distinguishes slight boundary offsets from genuinely misordered step predictions. Separating annotator start-stop subjectivity from procedural sequence mistakes avoids tuning hyperparameters on dataset noise.\n\n' +
          '### Replayable Frame Offset Citation Receipts\n' +
          'Persisting decoded millisecond frame pairs beside retrieved keyframe embeddings empowers downstream human auditors to inspect cited action boundaries cleanly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'MM-VID-P4',
        text:
          '## Auditability via Keyframe Evidence Receipts\n' +
          'Storing exact decoded millisecond offsets lets human evaluators inspect predicted candidate clips alongside source annotations.\n\n' +
          'Optical-flow change scores downweight static title slides cleanly while concentrating decoder quota onto tool interaction boundaries.\n\n' +
          'Multi-scale temporal windows aggregate context across brief atomic gestures and longer multi-minute procedural setups simultaneously.\n\n' +
          'Boundary IoU curves benchmark model localization tolerance cleanly across 0.3, 0.5, and 0.7 threshold slices.\n\n' +
          '### Motion-Weighted Keyframe Sampling Over Fixed FPS\n' +
          'Weighting decoded frames by optical-flow transition spikes reduces redundant static frame embeddings while capturing brief physical tool state changes.\n\n' +
          '### Hierarchical Clip Index Windows\n' +
          'Co-indexing fine short-window proposals with broader 32-second context clips lets procedure retrieval balance local transition precision and multi-step narrative coherence.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'mm-audio-asr-alignment',
    title: 'Multimodal Transcripts — Speaker-Diarized ASR & Timestamp Span Anchoring',
    collection: 'multimodal',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'MM-ASR-P1',
        text:
          '# Preserving Speaker Roles & Word-Level Timestamps in Transcript RAG\n' +
          'Naive chunk slicing across earnings call or meeting ASR transcripts loses speaker attribution between CFO guidance answers and analyst follow-up clarifications.\n\n' +
          'Segmenting strictly at speaker-turn boundaries while retaining start_ms and end_ms coordinates keeps every retrieved quote replayable in audio.\n\n' +
          '### Preserving Unsplit Executive Question-and-Answer Dyads\n' +
          'Storing analyst prompt questions linked logically beside management guidance responses eliminates detached context misreadings during transcript search. Explicit speaker turn headers prevent subsequent analyst framing probes from impersonating executive forward guidance statements cleanly.\n\n' +
          '### Synchronizing Audio Seek Offsets With Retrieved Evidence\n' +
          'Binding verified start and end audio timestamps into rendered citation chips empowers financial compliance reviewers to listen to verbatim earnings qualifications immediately.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'MM-ASR-P2',
        text:
          '## Punctuation Restoration & Acronym Vocabulary Biasing\n' +
          'Domain glossary biasing guards technical identifiers and ticker acronyms from phonetic ASR corruptions during live transcription.\n\n' +
          '### Domain Glossary Hotword Injection\n' +
          'Supplying weighted lexical hotword lists during beam decoding prevents rare optical transceiver codes and engineering identifiers from phonetic substitution. Dynamic term lexicons ensure spoken SKU strings transcribe accurately enough for downstream BM25 lexical retrieval.\n\n' +
          '### Speaker Role Diarization Turn Boundaries\n' +
          'Locking transcript chunk boundaries strictly at speaker handoffs separates executive financial guidance commitments cleanly from analyst hypothetical follow-up commentary.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'MM-ASR-P3',
        text:
          '## Merging Cross-Modal Slide Decks with Spoken Commentary\n' +
          'Aligning slide transition timestamps with spoken utterances lets retrieval link spoken caveats directly to on-screen financial tables.\n\n' +
          '### Slide Transition Change-Point Anchoring\n' +
          'Linking visual perceptual hashes across presentation frames connects ambiguous spoken pronoun references directly to the active slide table. Aligned multimodal timeline keys tie executive speech caveats tightly back to corresponding table footnotes cleanly.\n\n' +
          '### Spoken Acronym Disambiguation Rules\n' +
          'Expanding phonetic abbreviations consistently alongside speaker role metadata keeps ASR transcript search alignment deterministic across long multi-hour investor days.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'MM-ASR-P4',
        text:
          '## Redacting PII Prior to Audio Chunk Indexing\n' +
          'Spoken phone numbers and account strings pass masking detectors prior to embedding generation.\n\n' +
          'Word-level timestamp alignments map retrieved transcript chunks back directly onto clickable media player millisecond seek cursors.\n\n' +
          'Speaker role diarization isolates executive guidance answers from analyst framing assumptions so Q&A claims preserve exact attribution.\n\n' +
          'Vocabulary bias dictionaries protect technical domain acronyms and financial metrics from homophone transcription corruption.\n\n' +
          '### Turn-Locked Diarization Without Splitting Executive Qualifications\n' +
          'Chunking transcripts along explicit speaker turns preserves executive hedging clauses intact alongside quantitative revenue disclosures. Millisecond seek cursors keep retrieved transcript quotes directly synchronized with spoken meeting recordings.\n\n' +
          '### Timestamp-Synced Cross-Modal Retrieval\n' +
          'Mapping spoken utterances directly onto synchronized presentation deck slide bounds supports unified audio-visual audit trails. Glossary hotword biasing defends specialized domain acronyms cleanly against homophone speech recognition substitution errors.\n\n' +
          '### Pre-Embedding Transcript Redaction Scrubbers\n' +
          'Detecting spoken personal identifiers and account digits ahead of dense encoder inference preserves audio search privacy compliance seamlessly across archived investor conferences.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'mm-cross-modal-rerank',
    title: 'Multimodal Fusion — Late Cross-Modal Reranking vs Early Embedding Merge',
    collection: 'multimodal',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'MM-FUS-P1',
        text:
          '# Why Late Cross-Modal Reranking Beats Early Single-Vector Averaging\n' +
          'Averaging CLIP visual embeddings with dense text embeddings early dilutes sharp lexical product codes and fine diagram text.\n\n' +
          'Keeping visual and text indexes parallel in Stage 1 and fusing candidates via modality-calibrated RRF plus late multimodal rerank preserves both signals.\n\n' +
          '### Preventing Single-Vector Interference Across Mixed Layouts\n' +
          'Decoupling image patch similarity scans away from literal keyword matching stops dense visual background noise from diluting exact product code scores. Preserving distinct first-stage retrieval lists ensures hyphenated optical hardware serials match accurately alongside cropped figure annotations.\n\n' +
          '### Late Multimodal Cross-Encoder Candidate Filtering\n' +
          'Narrowing raw union retrieval candidates to Top-8 before invoking heavy vision-language cross-attention preserves responsive interactive query latency budgets smoothly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'MM-FUS-P2',
        text:
          '## Modality-Aware Normalization Before RRF\n' +
          'Image cosine distributions cluster tighter around 0.25–0.38 than text embeddings; rank-based RRF bypasses raw scale mismatches without brittle manual bias weights.\n\n' +
          '### Scale-Invariant Cross-Modal Rank Merging\n' +
          'Replacing tuned linear scalar fusion weights with rank reciprocals keeps recall robust across shifting image-text encoder releases. Reciprocal Rank Fusion merges narrow visual similarity clusters cleanly alongside broader BM25 and text cosine distributions.\n\n' +
          '### Preserving Modality Source Tags Through Reranking\n' +
          'Carrying distinct image crop versus textual caption origin labels into context assembly guarantees human inspectors verify whether evidence matched pixels or surrounding text.\n\n' +
          '### Asymmetric Latency Guards On Late VLM Reranking\n' +
          'Executing fast parallel bi-encoder text+image Stage-1 scans in sub-10ms windows keeps costly multimodal VLM cross-encoding cleanly restricted to Top-8 candidates. Bounding visual context token resolution maintains tight interactive latency budgets cleanly across dense technical manuals.\n\n' +
          '### Dynamic Visual Crop Compression Budgets\n' +
          'Downsampling redundant margin whitespace before dispatching chart thumbnails preserves core legend and bar readability while cutting visual patch tokens.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'MM-FUS-P3',
        text:
          '## Provenance Tagging Across Mixed Image & Caption Hits\n' +
          'Citations clearly distinguish visual region matches from textual caption matches so evaluators audit visual grounding independently.\n\n' +
          '### Visual Region Polygon Coordinates & Confidence Logs\n' +
          'Storing exact normalized bounding polygons alongside image crop SHA-256 digests lets automated inspection scripts render pixel highlights directly onto original chart figures without re-running VLM extraction. Distinguishing text span matches from detected bounding regions guarantees multimodal quality benchmarks track pixel recall independently of text overlap scores.\n\n' +
          '### Parallel Modal Sharding Under Strict Tail Latency\n' +
          'Partitioning CLIP visual embedding scans onto dedicated lightweight ANN shards allows parallel dual-index merges in under 15 ms before dispatching Top-8 image-text pairs to multimodal cross-attention rerankers. Disjoint modality indexes keep fast exact keyword searches immune to bulky multi-patch visual embeddings.\n\n' +
          '### Calibration of Mixed Diagram and Caption Ties\n' +
          'Inspecting modality origin counts inside top fused sets reveals when caption paragraphs overshadow compact schematic callouts.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'MM-FUS-P4',
        text:
          '## Latency Budgeting for Interactive Multimodal Search\n' +
          'Running candidate text retrieval in 8 ms and limiting VLM cross-encoding strictly to Top-8 diagram thumbnails keeps overall latency under 220 ms.\n\n' +
          'Rank-based RRF merges disjoint text cosine and visual region similarity scores seamlessly without tuning brittle scalar balance coefficients.\n\n' +
          'Multimodal grounding metadata preserves exact bounding rectangles alongside surrounding paragraph captions for inspectable evidence trails.\n\n' +
          'Late fusion prevents noisy decorative background textures from drowning rare symbolic product identifiers inside lexical retrieval.\n\n' +
          '### Rank-Based Modality Balancing via Reciprocal Rank Fusion\n' +
          'Combining separate visual region rankings and text BM25/dense lists through scale-free RRF removes fragile score calibration thresholds. Because image cosine distributions cluster tightly between 0.25 and 0.38 whereas text matches range wider, rank reciprocals eliminate cross-modal score skew completely.\n\n' +
          '### Grounded Diagram Evidence Snippets\n' +
          'Returning crop bounding coordinates alongside text anchors lets domain reviewers confirm visual layout claims directly on source figures. Preserving distinct region and caption provenance guarantees human validators verify numeric chart bars without guessing obscured axis labels.\n\n' +
          '### Modality-Aware Abstention On Occluded Graphics\n' +
          'Rejecting blurry screenshots failing minimal pixel contrast checks ahead of cross-modal synthesis eliminates confident fabrication of unreadable chart ticks inside enterprise financial reports.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // --- HARDWARE (+1 -> 6 total) ---
  Object.freeze({
    id: 'hw-speculative-ngram-kv',
    title: 'Hardware Serving — N-Gram Lookahead Speculative Decoding & MoE DDR5 Offload',
    collection: 'hardware',
    fiscalPeriod: 'Reference',
    docType: 'hardware-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'HW-SPEC-P1',
        text:
          '# N-Gram Lookahead Speculative Decoding & Single-GPU MoE DDR5 Offload\n' +
          'Prompt-lookup n-gram speculative decoding reuses repeated grounded RAG entities directly from context buffers, lifting decode throughput from 24.5 tokens/s (Standard Autoregressive BF16) to 41.2 tokens/s and 53.8 tokens/s with Draft Model + INT8 KV Cache at 74.1% acceptance rate.\n\n' +
          '| Decoding Strategy | Mean Tokens/s | Acceptance % | VRAM Ceiling (GB) |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Standard Autoregressive BF16 | 24.5 | 100.0% | 22.8 |\n' +
          '| Prompt Lookup N-Gram (k=3) | 41.2 | 68.4% | 18.4 |\n' +
          '| Draft Model + INT8 KV Cache | 53.8 | 74.1% | 19.6 |\n' +
          '| Hybrid MoE Hot-Expert VRAM + DDR5 | 36.4 | 71.0% | 23.2 |',
        tables: Object.freeze([TABLES_BY_ID['tbl-speculative-speedup']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'HW-SPEC-P2',
        text:
          '## Hybrid 125B-A6B MoE Hot-Expert Pinning Across 24 GB VRAM + 250 GiB DDR5\n' +
          'Sparse Mixture-of-Experts models pin active shared embeddings and high-frequency routing experts inside 24 GB GPU VRAM while streaming cold routed experts from 250 GiB DDR5 system memory under quantized INT8 KV caches supporting 262,144-token configured contexts.\n\n' +
          '### Dynamic Routing Cache Eviction Telemetry\n' +
          'Tracking per-expert hit histograms lets local serving runtimes keep warm coding and retrieval experts resident without thrashing PCIe transfers. Adaptive hot-set pinning stabilizes single-GPU decode speed across mixed conversational and structured tool-calling sessions.\n\n' +
          '### Bounded KV Quantization Drift Across Deep Contexts\n' +
          'Benchmarking perplexity stability under INT8 KV compression confirms 262,144-token windows retain exact numerical entity retrieval cleanly across extended multi-document prompts. Quantization calibration profiles track long-horizon needle recall separately across table headers, dates, and product identifiers.\n\n' +
          '### NUMA-Aligned DDR5 Expert Prefetch Buffers\n' +
          'Pinning offloaded cold MoE weights onto local NUMA DDR5 memory channels eliminates cross-socket bus stalls when routing infrequent expert kernels onto 24 GB GPU scratchpads.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'HW-SPEC-P3',
        text:
          '## Lossless Target Verification Guarantee\n' +
          'Speculative decoding preserves the exact output probability distribution of the target verifier model by parallel forward-pass token verification, rejecting non-matching draft tokens identically without quality degradation.\n\n' +
          '### Batched Draft Token Tree Verification Kernels\n' +
          'Evaluating multi-token draft continuations in a single parallel matrix pass turns memory-bound single-GPU autoregressive decoding into compute-efficient tensor core verification while enforcing strict identical target distribution sampling.\n\n' +
          '### Adaptive Draft Length Telemetry On Long Contexts\n' +
          'Monitoring rolling acceptance probabilities dynamically trims speculative draft window lengths whenever output tokens transition from verbatim copied numeric entities to unconstrained creative phrasing. Real-time lookahead controllers skip draft speculation gracefully when temperature sampling flattens entity predictability.\n\n' +
          '### Parallel Speculative Prefix Verification Accounting\n' +
          'Measuring token acceptance speedups separately from prefill TTFT clarifies real interactive latency gains on single-GPU endpoints.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'HW-SPEC-P4',
        text:
          '## Constrained Grammar Masking & JSON Tool Validation\n' +
          'Pairing speculative lookahead with constrained JSON schema decoding emits valid MCP tool payloads cleanly at 39.0 tokens/s while avoiding syntax retries.\n\n' +
          'Pinned hot-expert activation histograms reorder GPU VRAM cache slots dynamically across recurring coding and RAG traffic bursts.\n\n' +
          'INT8 KV cache compression holds 262,144-token configured window pressure safely within 24 GB GPU memory boundaries during local standby routing.\n\n' +
          'Zero-overhead verifier kernels reject mismatched draft tokens immediately to guarantee exact mathematical sampling equivalence.\n\n' +
          '### Prompt-Lookup N-Gram Candidate Recycling in RAG\n' +
          'Because RAG prompts contain exact numbers, entity IDs, and schema keys repeated verbatim in answers, 3-gram suffix lookups generate zero-cost draft bursts ahead of parallel GPU verification. Lossless rejection sampling guarantees output fidelity matches single-token greedy targets identically.\n\n' +
          '### Single-GPU 24 GB VRAM + DDR5 Standby Memory Tiering\n' +
          'Caching active shared weights in VRAM while prefetching cold routed MoE experts from 250 GiB DDR5 preserves wide 262,144-token windows cleanly. Histogram-guided expert placement avoids recurring PCIe host stalls across sustained coding and retrieval sessions.\n\n' +
          '### Schema-Constrained Tool JSON Speculation\n' +
          'Combining n-gram draft speculation with grammar-masked finite state machines prevents syntactic JSON repair retries during high-throughput MCP tool calling loops. Validated finite-state bitmasks force valid bracket closure and property quoting identically across speculative draft batches.\n\n' +
          '### Speculative Verification Overhead Calibration\n' +
          'Profiling batched target verification latency versus draft acceptance rates tunes n-gram draft lengths adaptively per prompt stiffness cleanly across local edge workstations and cluster inference pods.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // --- POLICY (+1 -> 6 total) ---
  Object.freeze({
    id: 'pol-zebra-source-pinning',
    title: 'Forge × Zebra · Two counts from a documentation review',
    collection: 'policy',
    fiscalPeriod: 'Reference',
    docType: 'governance-policy',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'POL-ZEB-P1',
        text: '# What the Northwestern Forge and Zebra team counted\nThe practicum team reviewed 54 public developer forum cases and separately verified 9 wording issues in versioned Zebra TechDocs manuals. The forum register includes 31 possible edits, 14 provisional decisions to keep the text, eight requests for more facts and one draft correction. Three historical references sit outside the 54 cases. Engineering Notes 34 and the practicum README at 5b9861e describe the two reviews. The counts cannot establish a cross-model accuracy ranking or a reduction in support tickets.\n\n| Audit Workstream | Count | Evidence |\n| --- | --- | --- |\n| Retrospective Developer Forum Triage | 54 | Public forum cases |\n| Live TechDocs Manual Audit | 9 | Findings in the versioned manuals |',
        tables: Object.freeze([TABLES_BY_ID['tbl-zebra-audit-counts']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'POL-ZEB-P2',
        text: '# A manual can leave the file direction unclear\nFor a handheld upload, the file starts on a device and travels to a server. The StageNow 5.14 setup screen calls the destination Target URI, while the guide calls that field a source file. In the Forge practicum, Zhentong Ye helped build checks for wording conflicts like this. A writer can flag the mismatch and ask an engineer which address formats the device accepts. Engineering Notes 34 traces the source and destination. A documentation finding alone cannot settle how the scanner behaves.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'POL-ZEB-P3',
        text: '# Which source does the SHA-256 digest identify?\nThe Zebra archive at 8b089e4 records a SHA-256 digest for Zebra_Client_Decision_Brief.pdf in DELIVERY.md. Matching it identifies a saved report. To check an instruction, open the cited manual edition. In DataWedge 11.2 Set Config, selected_workflow_name lists free_form_capture for photos and omits free_form_ocr. The 15.0 manual lists both. An omitted setting cannot establish when a feature first worked. In Engineering Notes 35 the developer still needs to supply the installed build.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'POL-ZEB-P4',
        text: '# The same FAQ score can hide a worse result\nIn the Zebra practicum, Zhentong Ye tested three questions against 15 DataWedge 15.0 FAQ entries. Versions v0 and v1 each ranked the expected answer first twice. The NFC answer rose from outside the top three to first, but the reboot answer fell from first to second. DWDemo stayed first. Version v2 gave headings twice the weight of the body and ranked all three expected answers first. The comparison files in prototype/retrieval label these as development cases. No model or device test ran.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  // ==================== DOMAIN 7 + EXTENDED STRUCTURED DOCS (+16 docs -> 64 total) ====================
  Object.freeze({
    id: 'fin-fy2025-quarterly-cadence',
    title: 'Horizon Photonics Corp. — FY2025 Quarterly Revenue, Margin & OpEx Cadence',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-quarterly-summary',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FY2025-CAD-P1',
        text: '# FY2025 quarterly revenue, gross margin and operating expense cadence\n' +
          'This synthetic schedule reports actuals for four fiscal quarters in millions of dollars. For each quarter, gross profit equals operating income plus operating expenses. Gross margin divides that amount by revenue and rounds the result to two decimal places.\n' +
          '\n' +
          '| Fiscal Quarter | Revenue ($M) | Gross Margin % | OpEx ($M) | Operating Income ($M) |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| Q1 FY2025 | 3180 | 70.79% | 980 | 1271 |\n' +
          '| Q2 FY2025 | 3520 | 71.51% | 1030 | 1487 |\n' +
          '| Q3 FY2025 | 3840 | 72.29% | 1090 | 1686 |\n' +
          '| Q4 FY2025 | 4280 | 73.04% | 1150 | 1976 |\n' +
          '\n' +
          'Q4 FY2025 gross profit was $1,976M + $1,150M = $3,126M. Dividing by $4,280M gives 73.04%. Operating income rose 55.47% between Q1 and Q4.',
        tables: Object.freeze([TABLES_BY_ID['tbl-quarterly-cadence-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2025-CAD-P2',
        text: '## Quarterly margins and Data Center Compute mix\n' +
          'Gross margin rose from 70.79% in Q1 FY2025 to 73.04% in Q4 FY2025, about 225 basis points. Data Center Compute represented $2,410 million of $3,180 million in Q1 revenue, a 75.79% share. The Q4 mix estimate was 78.2%.\n' +
          '\n' +
          'From Q1 to Q4, revenue grew 34.59% and operating expenses grew 17.35%. Operating margin rose from 39.97% to 46.17%, an increase of about 620 basis points. Operating margin includes operating expenses. Gross margin excludes them.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-CAD-P3',
        text: '## Shipment timing and the order book\n' +
          'Revenue rose each quarter as Horizon shipped more optical engines. Q2 FY2025 wafer starts contributed to Q4 shipments, and optical burn-in yields averaged 97.6% across the two test floors.\n' +
          '\n' +
          'The $4,280 million of Q4 FY2025 revenue measures sales recognized during the quarter. The identical amount booked as backlog at Q1 close measured outstanding commitments at that earlier date. At Q4 close, expected recognition over the following 12 months was $4,590 million.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2025-CAD-P4',
        text: '## Reconciling quarterly results to the FY2025 income statement\n' +
          'Quarterly revenue of $3,180M, $3,520M, $3,840M and $4,280M sums to $14,820 million. Quarterly gross profit of $2,251M, $2,517M, $2,776M and $3,126M sums to $10,670 million. The ratio of those totals gives a 72.00% annual gross margin.\n' +
          '\n' +
          'Operating expenses totaled $4,250 million. Quarterly operating income of $1,271M + $1,487M + $1,686M + $1,976M equals $6,420 million. The same amount appears in the backlog table as outstanding commitments at year-end.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'fin-fy2025-working-capital',
    title: 'Horizon Photonics Corp. — FY2025 Working Capital, DSO & Cash Conversion Cycle',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-treasury-schedule',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FY2025-WC-P1',
        text: '# FY2025 Working Capital Efficiency & Cash Conversion Cycle\nSynthetic Treasury Schedule — Not an audited SEC filing. Tight supply-chain telemetry and direct hyperscaler EDI billing shortened Horizon Photonics Cash Conversion Cycle (CCC) by 23 days year-over-year in FY2025.\n\n| Working Capital Metric | FY2025 | FY2024 | YoY Delta |\n| --- | --- | --- | --- |\n| Days Sales Outstanding (DSO) | 44 | 51 | -7 days |\n| Days Inventory Outstanding (DIO) | 68 | 79 | -11 days |\n| Days Payables Outstanding (DPO) | 54 | 49 | +5 days |\n| Cash Conversion Cycle (CCC) | 58 | 81 | -23 days |\n\nUsing the accounting identity CCC = DSO + DIO - DPO, FY2025 equals 44 + 68 - 54 = 58 days versus 51 + 79 - 49 = 81 days in FY2024.',
        tables: Object.freeze([TABLES_BY_ID['tbl-working-capital-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2025-WC-P2',
        text: '## Accounts receivable and days sales outstanding\n' +
          'Consolidated days sales outstanding (DSO) declined from 51 days in FY2024 to 44 days in FY2025. More than 92% of receivables settled within 45 days in FY2025. Bad-debt write-offs stayed below 0.08% of revenue.\n' +
          '\n' +
          'Horizon spent $740 million on capital projects and $80 million on other cash investment. The DSO schedule does not trace which collections funded which purchases.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-WC-P3',
        text: '## Inventory turns and optical substrate buffer\n' +
          'Days inventory outstanding (DIO) fell from 79 days in FY2024 to 68 days in FY2025. On a 365-day convention this implies 5.37 inventory turns per year. Strategic indium phosphide safety stock grew by $140 million even as work in process moved faster.\n' +
          '\n' +
          'Packaging partners reduced assembly dwell time from 26 to 17 days. Days payables outstanding (DPO) rose from 49 to 54 days. In the cash conversion cycle, longer payment terms reduce the number of days the company must finance.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2025-WC-P4',
        text: '## Cash conversion and free cash flow\n' +
          'The cash conversion cycle fell from 81 days to 58 days. Valuing the 23-day change at average FY2025 daily sales gives roughly $930 million ($14,820M × 23 / 365, rounded to the nearest $10 million). This scale estimate cannot establish realized cash savings because inventory and payables use different cost bases.\n' +
          '\n' +
          'FY2025 operating cash flow was $5,610 million. Deducting $740 million of capital expenditures and $80 million in other cash investment left $4,790 million of free cash flow, or 90.2% of $5,310 million in net income.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'fin-fy2025-customer-cohorts',
    title: 'Horizon Photonics Corp. — FY2025 Customer Cohort Retention & Annual Recurring Optics Revenue',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-cohort-report',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FY2025-COH-P1',
        text: '# FY2025 customer cohort retention and annual recurring optics revenue\n' +
          'The synthetic cohort schedule measures annual recurring revenue (ARR) at FY2025 close. Each net dollar retention rate compares a cohort of existing customers with its own prior-year base.\n' +
          '\n' +
          '| Customer Tier | FY2025 ARR ($M) | Net Dollar Retention % | Active Accounts |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Tier-1 Cloud Hyperscalers | 8420 | 142.0% | 14 |\n' +
          '| Sovereign AI Consortia | 3180 | 128.5% | 29 |\n' +
          '| Enterprise Telecom Carriers | 2140 | 111.2% | 86 |\n' +
          '| Research & HPC Laboratories | 1080 | 108.4% | 62 |\n' +
          '\n' +
          'The four tiers held 191 active accounts with $14,820 million of ARR. Annual recognized revenue coincidentally has the same value in the example. ARR measures a recurring run rate at a point in time.',
        tables: Object.freeze([TABLES_BY_ID['tbl-customer-cohorts-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2025-COH-P2',
        text: '## Tier-1 cloud hyperscalers\n' +
          'The 14 Tier-1 Cloud Hyperscalers accounted for $8,420 million of ARR, or 56.8% of total ARR at FY2025 close. Net dollar retention was 142.0% as customers upgraded existing 400G clusters to CPO-800G spine fabrics.\n' +
          '\n' +
          'All 14 accounts stayed active, and 11 signed multi-year SKU-OPT-1600 capacity agreements. The separate customer concentration disclosure measures the two largest buyers by recognized revenue.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-COH-P3',
        text: '## Sovereign AI consortia\n' +
          'At FY2025 close, 29 Sovereign AI Consortia accounts held $3,180 million of annual recurring revenue (ARR). Net dollar retention was 128.5%. Dedicated regional spares depots supported a four-hour replacement target.\n' +
          '\n' +
          'The Q1 FY2025 income schedule also reports $3,180 million. That figure covers one quarter of recognized sales across all customers. The cohort figure measures the annualized recurring value for one customer tier at year-end.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2025-COH-P4',
        text: '## Enterprise telecom and research laboratories\n' +
          'At FY2025 close, 86 Enterprise Telecom Carriers accounted for $2,140 million in ARR at 111.2% net dollar retention. The 62 Research & HPC Laboratories accounted for $1,080 million in ARR at 108.4% retention.\n' +
          '\n' +
          "Together these two tiers held 148 accounts and $3,220 million of ARR. A blended retention rate would require each tier's starting recurring revenue from existing customers. The schedule gives only closing ARR and individual retention rates.",
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'sys-universal-email-mcp-surface',
    title: 'Universal Email MCP · 9 local tools and 27 cloud tools',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'systems-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'UEMCP-P1',
        text: '# Universal Email MCP exposes two sets of tools\nA local client starts a process and exchanges messages over standard input and output (stdio). A remote client sends requests over Streamable HTTP. These counts describe two implementations in the same repository.\n\nAn OAuth login can give a client fewer permissions than the full list suggests. Check the scope for the requested tool before deciding whether this client can use it.\n\n| Deployment Mode | Exposed Tools | Auth Boundary | Send approval |\n| --- | --- | --- | --- |\n| Local Stdio CLI Server | 9 | Process access | Single-use approval for the draft |\n| Cloud Streamable HTTP MCP | 27 | Configured bearer token or OAuth with PKCE | Job approval or a matching auto_send grant |',
        tables: Object.freeze([TABLES_BY_ID['tbl-email-mcp-tools']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'UEMCP-P2',
        text: '# What the local client can ask for\nThe local stdio server offers nine tools. They cover accounts, folders, message lists, search, an individual message, a thread, two ways to prepare drafts and one way to request a send.\n\nA client with access to this process can ask for a draft. The local send handler still checks account settings, the intended recipients and a single-use human approval. Look at src/tools/handlers.ts to follow the latter call.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'UEMCP-P3',
        text: '# Where the cloud checks begin\nThe cloud server exposes 27 tools over Streamable HTTP. The server can accept its configured bearer credential or OAuth credentials. In the OAuth flow, Proof Key for Code Exchange (PKCE) ties the code exchange to the client that began it.\n\nThe tool scope map answers whether a token permits the requested call. Sending a queued message also requires authorization for the job. A working login alone leaves that question open.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'UEMCP-P4',
        text: '# Three observations about an email job\nA list of tools tells us what the server offers. A queue entry tells us that someone requested work. A response from the provider tells us more about the submission.\n\nTo follow one request, keep its account and job ID together and inspect the worker’s result for that job. In the offline tests, the last observation is the mock outbox count. That count describes the test, with no recipient mailbox involved.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'sys-weflow-v65-ops-harness',
    title: 'WeFlow 6.3 · How the edge client reports readiness',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'systems-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'WF65-P1',
        text: 'When should the next WeFlow heartbeat arrive?\n\nAn operator sees a quiet minute and wonders whether a worker has stopped. In WeFlow-Harness 6.3.0, the standalone thin-edge worker uses run_thin_edge_heartbeat. Its default base interval is 240 seconds. With adaptive timing on, a numeric server recommendation can change the next sleep. The function bounds that recommendation between 15 and 600 seconds. Check the interval for the worker you are looking at before treating a gap as a failure. These settings describe the code. They do not measure uptime.\n\n| Heartbeat setting | Seconds | Meaning |\n| --- | --- | --- |\n| Base interval | 240 | Default interval |\n| Recommended minimum | 15 | Lower bound for a suggested interval |\n| Recommended maximum | 600 | Upper bound for a suggested interval |\n| Readiness timeout | 3 | Wait for the local status endpoint |\n| Heartbeat POST timeout | 8 | Wait for the heartbeat response |',
        tables: Object.freeze([TABLES_BY_ID['tbl-weflow-ops-slas']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'WF65-P2',
        text: 'Read the delay in a single heartbeat record\n\nThe worker first asks whether the local service is ready. That request has a 3-second timeout. Once ready, the worker registers on its first cycle and posts a heartbeat. The registration and heartbeat requests each use an 8-second timeout. In a test with simulated replies, the server suggested 300 seconds, then 30. The test recorded both delays without waiting. A compact success record stores the rounded next delay as next_s. A request timeout limits one operation. The delay tells the loop when to check again.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'WF65-P3',
        text: 'What happened when the heartbeat returned 404?\n\nIn a local simulation, the readiness check succeeded and registration completed. The heartbeat then returned HTTP 404. The standalone worker sent another registration request. The simulated receiver recorded the second registration after the failed heartbeat. That trace tells us how the worker renews its registration. It gives no evidence about whether a separate job ran or whether a user received a message. To answer those questions, follow the job’s own identifier and look for its result.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'WF65-P4',
        text: 'What the release checks cover\n\nThe WeFlow repository defines tests on Windows and Ubuntu. The workflow checks the exported examples, runs the Python and browser lab tests, and builds a public site. A separate Pages workflow handles publication. A successful build alone cannot confirm that a particular page is live. Memory use needs its own evidence too. The Windows worker can request a working-set trim. Compare the readings labeled ws_mb and priv_mb under the same load before and after the request. The number of modules loaded at startup cannot supply either measurement.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'sys-multi-agent-task-queue',
    title: 'Distributed Task Attempt-Gate-Receipt Lifecycle & Timeout Recovery Benchmarks',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'systems-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'TASKQ-P1',
        text: '# Distributed Task Attempt-Gate-Receipt Lifecycle Benchmarks\nReliable multi-agent execution separates claimable task leases, isolated verification gates, and immutable signed receipts so partial crashes never corrupt shared repositories.\n\n| Lifecycle Stage | p50 Latency (ms) | p99 Latency (ms) | Idempotency Key |\n| --- | --- | --- | --- |\n| SQLite WAL Lease Claim | 4 | 18 | task_id + lease_epoch |\n| Deterministic Gate Verification | 320 | 1450 | attempt_id + sha256_diff |\n| Signed Receipt Commit | 9 | 34 | request_id + receipt_hash |\n\nEvery state transition persists atomically inside SQLite WAL before notifying downstream consumers.',
        tables: Object.freeze([TABLES_BY_ID['tbl-task-gate-metrics']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'TASKQ-P2',
        text: '## Attempt Isolation & Lease Fencing\nEach worker claims a task with a monotonically increasing lease_epoch. If a worker stalls past its heartbeat deadline, a successor increments lease_epoch and fences stale writes from the previous attempt.\n\nThis prevents duplicate pull requests, double sends, and overlapping workspace mutations during network partitions.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-multi-agent-task-queue (TASKQ-P2) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'TASKQ-P3',
        text: '## Deterministic Verification Gates Before Promotion\nBefore any artifact is marked done, deterministic gate runners execute schema checks, unit suites, and sanitization scanners (p50 320 ms, p99 1,450 ms) keyed by attempt_id and sha256_diff.\n\nLLM self-assessments are advisory only; promotion requires passing exit-code-0 gate receipts.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-multi-agent-task-queue (TASKQ-P3) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'TASKQ-P4',
        text: '## Immutable Receipt Ledger & Crash Recovery\nCompleted attempts commit a signed receipt bound to request_id and receipt_hash (p50 9 ms). Upon restart, coordinators replay receipts rather than re-running side-effecting tool calls.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-multi-agent-task-queue (TASKQ-P4) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-mcp-security-gates',
    title: 'MCP Security Gates — Least-Privilege Tool Pruning & Read-Only Scope Fencing',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-SEC-P1',
        text: '# MCP Security Gates: Least-Privilege Tool Pruning & Read-Only Scope Fencing\nProduction agent hubs enforce least-privilege MCP security gates by pruning tool definitions BEFORE prompt assembly rather than relying on system-prompt warnings alone.\n\nA 5-dimension Conversation ACL binds every session to project scope, role tier, disclosure policy, memory isolation boundary, and explicit production_write=False default.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-SEC-P2',
        text: '## Role-Scoped Tool Pruning Mechanics\nReporting workflows receive strictly 8 read-only status tools while external no-tool groups receive 0 tools and 0 cross-group memory recall. Write-capable mutations require an explicit isolated execution boundary.\n\nTool schema pruning eliminates entire classes of prompt-injection attacks because unadvertised tools are rejected at the dispatcher before argument parsing.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-mcp-security-gates (OPS-SEC-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-SEC-P3',
        text: '## Read-Only Default & Parameter Allowlisting\nEvery read-only MCP endpoint validates repository allowlists, path containment, and bounded response sizes. Requests referencing parent traversal segments or unlisted repositories fail closed with HTTP 403.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-mcp-security-gates (OPS-SEC-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-SEC-P4',
        text: '## Auditability & Continuous Verification\nUnit tests assert that external roles cannot enumerate internal tool names and that production_write remains False across default configuration loaders.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-mcp-security-gates (OPS-SEC-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-oob-approval-sha256',
    title: 'Universal Email MCP · What a local approval covers',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-OOB-P1',
        text: '# Follow a single local request through three checks\nThe local email_send_draft handler runs policy checks before consuming a token. A blocked recipient leaves an otherwise valid approval unused.\n\nThis table groups the checks in execution order at src/tools/handlers.ts. The approval is tied to the account, draft ID and contentHash. The default lifetime of that approval is 900 seconds, or 15 minutes. A queue in the cloud follows a separate authorization path.\n\n| Approval Gate | What the program checks | When it stops |\n| --- | --- | --- |\n| Gate 1 · Policy | Sending enabled, provider capable | Sending disabled or unsupported |\n| Gate 2 · Draft | Draft status and recipients | Already sent or disallowed recipient |\n| Gate 3 · Approval | Unused, unexpired token for this account, draft and contentHash | Missing, expired, used or mismatched approval |',
        tables: Object.freeze([TABLES_BY_ID['tbl-oob-approval-gates']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-OOB-P2',
        text: '# A visible edit can change the fingerprint\nThe local store creates a string from the draft fields in a specified order. It includes recipients, subject, body and reply information. Attachments contribute when present. It hashes that representation with SHA-256 to form the contentHash.\n\nAn approval refers to this stored content. Headers added by a mail provider later can change the bytes the recipient sees. The local comparison covers the draft that the reviewer saw.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-OOB-P3',
        text: '# What a blocked call consumes\nStart with a valid token and an address the account cannot contact. The recipient check runs before approval consumption. If the operator later authorizes that address and the draft is unchanged, the original approval may still be usable while it remains valid.\n\nChange the address on the draft instead and the contentHash also changes. The same token no longer authorizes that draft. The approval must match all three of the account, draft and content.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-OOB-P4',
        text: '# Why a second attempt can fail\nThe approval store checks expiry, prior use and the submitted account, draft ID and fingerprint. It records use before the provider call. Two requests trying to consume the same approval cannot both reuse an unused token in the locked local store.\n\nThe default approval lasts 15 minutes. The configured maximum is one hour. A request that finds an already used token needs a record of what the first attempt did before anyone decides whether to send again.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-oauth21-pkce-mcp',
    title: 'OAuth 2.1 PKCE Token Isolation & Dedicated Cloud MCP Deployment',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-OAUTH-P1',
        text: '# OAuth 2.1 PKCE Token Isolation for Remote MCP Servers\nModern remote MCP servers mandate OAuth 2.1 with Proof Key for Code Exchange (PKCE S256), eliminating implicit grants and static long-lived API passwords across multi-client agent workspaces.\n\nEach client generates a fresh cryptographic code_verifier and transmits only its SHA-256 code_challenge during authorization.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-OAUTH-P2',
        text: '## Least-Privilege Resource Indicator & Scope Binding\nAccess tokens bind strictly to the target MCP resource URI (RFC 8707) and minimal scopes (for example, mail.read vs mail.draft). Tokens minted for one MCP server are rejected by every other service.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-oauth21-pkce-mcp (OPS-OAUTH-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-OAUTH-P3',
        text: '## Refresh Token Rotation & Breach Containment\nRotating refresh tokens revoke the entire token family immediately if a previously exchanged token is replayed. Short 15-minute access-token lifetimes bound blast radius if a client sandbox is compromised.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-oauth21-pkce-mcp (OPS-OAUTH-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-OAUTH-P4',
        text: '## Environment Secret Hygiene\nClient secrets and signing keys live exclusively in host environment variables or OS keyrings, never in committed JSON configs, SVG diagrams, or browser-served static assets.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-oauth21-pkce-mcp (OPS-OAUTH-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-sqlite-wal-single-lease',
    title: 'Append-Only SQLite WAL Context Ledger & Single-Lease Worker Claim',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-WAL-P1',
        text: '# Append-Only SQLite WAL Ledger & Single-Lease Worker Claim\nSQLite in Write-Ahead Logging (WAL) mode enables concurrent readers and serialized single-writer transactions for append-only agent context ledgers and single-lease worker job claims.\n\nBEFORE UPDATE and BEFORE DELETE triggers enforce strict append-only immutability on lossless_turns while BEFORE INSERT triggers block private DM or forwarded rows from carrying rsi_eligible=1.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-WAL-P2',
        text: '## Four-Scope Privacy Fencing in SQL\nEvery turn is tagged at write time into one of four scopes: group:{chat_id}, forward:{sha256}, dm:{id}, or global read-only tiers. SQLite IntegrityError fences guarantee that even buggy callers cannot export DM content into shared improvement digests.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-sqlite-wal-single-lease (OPS-WAL-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-WAL-P3',
        text: '## Single-Lease Claim with IMMEDIATE Transactions\nWorkers acquire pending tasks via BEGIN IMMEDIATE transactions that atomically verify status=QUEUED and set lease_owner, lease_epoch, and lease_expires_at in under 5 milliseconds.\n\nBecause SQLite serializes IMMEDIATE write locks, two workers can never claim the same task concurrently.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-sqlite-wal-single-lease (OPS-WAL-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-WAL-P4',
        text: '## Non-Destructive Compaction & Reproducibility\nContext compaction writes summary pointers to a separate compaction table without mutating raw historical turns, preserving exact chronological replay for debugging and audits.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-sqlite-wal-single-lease (OPS-WAL-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-dual-node-failover',
    title: 'Heterogeneous Tier-1 / Tier-2 Dual-Node LLM Failover Circuit Breaker',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-FAIL-P1',
        text: '# Heterogeneous Tier-1 / Tier-2 Dual-Node LLM Failover Circuit Breaker\nDual-node LLM routers pair a high-capacity Tier-1 primary reasoning node (262k context) with a warm Tier-2 standby node (131k context) and a local deterministic abstention fallback.\n\n| Serving Tier | Context Window (k) | Health Probe (ms) | Breaker Failover Rule |\n| --- | --- | --- | --- |\n| Tier-1 Primary Reasoning Node | 262 | 180 | Trip after 3 consecutive 5xx/timeouts |\n| Tier-2 Warm Standby Node | 131 | 240 | Auto-promote during Tier-1 cooldown (60s) |\n| Local Deterministic Fallback | 16 | 12 | Abstain & queue receipt if both tiers offline |\n\nAll endpoint addresses remain strictly abstracted behind environment-configured service names with zero hardcoded private IPs.',
        tables: Object.freeze([TABLES_BY_ID['tbl-dual-node-failover-tiers']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-FAIL-P2',
        text: '## Circuit Breaker State Machine\nThe breaker transitions from CLOSED to OPEN after 3 consecutive HTTP 5xx or timeout failures on Tier-1, routing traffic immediately to Tier-2 for a 60-second cooldown window.\n\nAfter cooldown, a single HALF-OPEN canary probe tests Tier-1 health; one clean probe closes the breaker, while a failure resets the 60-second timer.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-dual-node-failover (OPS-FAIL-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-FAIL-P3',
        text: '## Context-Window Downshift Guard\nWhen failing over from a 262k Tier-1 window to a 131k Tier-2 window, the router deterministically compacts low-priority background context while keeping top-ranked evidence edges intact so requests never crash with context-length errors.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-dual-node-failover (OPS-FAIL-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-FAIL-P4',
        text: '## Deterministic Abstention Under Total Outage\nIf both Tier-1 and Tier-2 probes fail, the local fallback refuses speculative replies, records a structured outage receipt, and queues retry notifications without fabricating answers.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-dual-node-failover (OPS-FAIL-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-abstention-contracts',
    title: 'Abstention Contracts, Refusal Threshold Calibration & Zero-Guessing Gates',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-ABS-P1',
        text: '# Abstention Contracts & Refusal Threshold Calibration\nA retrieval score ranks candidates relative to a corpus; it never proves that the top candidate actually answers the user question. Production RAG enforces explicit abstention contracts before generation.\n\nWhen evidence confidence falls below refusalThreshold (default 0.14) or requested fiscal periods/currencies fall outside documented bounds, the gate returns status=REFUSE with empty citations.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-ABS-P2',
        text: '## Four Failure Buckets in Refusal Calibration\nEvaluation harnesses separate [A] retrieval misses, [B] period drift, [C] numeric/table errors, and [D] refusal mismatches. Tightening refusalThreshold lowers false answers on unanswerable queries while monitoring false refusals on answerable queries.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-abstention-contracts (OPS-ABS-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-ABS-P3',
        text: '## Claim-Level Grounding & Period Verification\nEvery generated sentence carrying a numeric figure or fiscal period must map to an explicit [E1]..[Ek] citation whose text contains the exact number and matching period; mismatches downgrade SUPPORTED to PARTIAL with a visible caution badge.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-abstention-contracts (OPS-ABS-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-ABS-P4',
        text: '## Auditable Refusal Reasons\nAbstentions explain exactly why evidence was insufficient (for example, out-of-range period FY2027 or zero lexical term overlap) rather than returning opaque generic apologies.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-abstention-contracts (OPS-ABS-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-idempotent-admission',
    title: 'Idempotent Trusted Admission Request-ID Reconciliation & 404 Non-Retry Fence',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-ADM-P1',
        text: '# Idempotent Trusted Admission & 404 Non-Retry Fence\nCross-service task submission between an intake agent and an execution queue must survive dropped HTTP responses without creating duplicate jobs.\n\nBefore sending POST /internal/admissions, the intake agent persists a durable request_id in state DISPATCHING. After a lost reply, the agent checks GET /internal/admissions/{request_id}. In this sample policy, HTTP 404 leaves the earlier delivery uncertain, so the record stays on hold (HOLD_UNKNOWN_NO_RESEND) until someone reconciles it.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-ADM-P2',
        text: '## Why HTTP 404 Must Never Trigger Automatic Resend\nOn distributed networks, a 404 lookup response can stem from routing skew, replica lag, or an uncommitted write in flight. Treating 404 as proof of non-submission and rotating request_id causes silent duplicate executions.\n\nTherefore, 404 transitions the record to HOLD_UNKNOWN_NO_RESEND with allow_resend=false until operator reconciliation completes.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-idempotent-admission (OPS-ADM-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-ADM-P3',
        text: '## Exact Recovery on Committed 200 Lookup\nWhen GET /internal/admissions/{request_id} returns the committed task_id, intake binds the existing task_id cleanly, yielding exactly 1 execution task, 1 local preview, and 0 duplicate sends.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-idempotent-admission (OPS-ADM-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-ADM-P4',
        text: '## Fault-Injection Verification\nEnd-to-end fault-injection tests deliberately drop the server HTTP response after database commit, restart the intake process, and assert exact task_id recovery with zero legacy fallback retries.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-idempotent-admission (OPS-ADM-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-receipt-verification',
    title: 'Delivery Receipt Verification, Bounded Retry & Anti-Echo Synthesis',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-REC-P1',
        text: '# Delivery Receipt Verification, Bounded Retry & Anti-Echo Synthesis\nProactive reporting pipelines verify both content quality (anti-echo synthesis) and transport confirmation (receipt verification) before marking a scheduled briefing delivered.\n\nAn anti-echo guard rejects drafts that parrot raw scheduling directives verbatim and enforces a 1,400-character channel cap.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-REC-P2',
        text: '## Dry-Run Isolation Guarantee\nCalling POST /api/v1/proactive/report with dry_run=true exercises read-only tool rounds and draft rendering while strictly skipping both outbound transport sends and persistent ledger writes.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-receipt-verification (OPS-REC-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-REC-P3',
        text: '## Bounded 3x Backoff & Unverified Failure\nTransport delivery uses at most 3 bounded retry attempts keyed by client_request_id. If post-send receipt verification cannot confirm arrival, the job records status=FAILED rather than optimistically reporting success.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-receipt-verification (OPS-REC-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-REC-P4',
        text: '## Anti-Amplification Loop Fence\nBot self-echo messages and proactive digest summaries are stamped rsi_eligible=0 at ingestion so automated reports never recursively feed back into future training or improvement loops.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-receipt-verification (OPS-REC-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-sandbox-worktree-isolation',
    title: 'Isolated Git Worktree Verification & Cold-Review Gate Protocol',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-WT-P1',
        text: '# Isolated Git Worktree Verification & Cold-Review Gate Protocol\nParallel engineering workstreams execute inside isolated git worktrees with strictly disjoint file-ownership maps so concurrent edits never collide on shared files.\n\nBefore any pull request merges into main, an independent cold verifier checks diff scope, LF line-ending hygiene, public sanitization, and full test suites from a fresh context.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-WT-P2',
        text: '## Disjoint File Ownership & Zero-Overlap Checks\nAutomated pre-merge guards compute the intersection of git diff --name-only across parallel branches and reject any non-empty overlap unless explicitly reconciled on an integration branch.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-sandbox-worktree-isolation (OPS-WT-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-WT-P3',
        text: '## Regular Merge & Reversible Rollback Discipline\nProtected main branches forbid force-pushes and prefer regular merge commits so any regression can be reverted cleanly via a single git revert -m 1 PR without rewriting shared history.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-sandbox-worktree-isolation (OPS-WT-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-WT-P4',
        text: '## Dual-OS CI Parity\nEvery release candidate must pass identical Python unittest and Node test suites on both windows-latest and ubuntu-latest runners to catch CRLF, path-separator, and UTF-8 encoding bugs before deployment.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-sandbox-worktree-isolation (OPS-WT-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'ops-observability-audit-ledger',
    title: 'Structured Event Audit Ledger, Bearer Secret Redaction & PII Scrubbing',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-OBS-P1',
        text: '# Structured Event Audit Ledger, Bearer Secret Redaction & PII Scrubbing\nOperational observability requires rich execution telemetry without leaking bearer tokens, API keys, or personal identifiers into logs, exports, or public documentation.\n\nEvery structured JSONL audit event passes through a deterministic secret-redaction filter before persistence or export.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-OBS-P2',
        text: '## Dual-Layer Redaction (SQL + Python Filter)\nExport pipelines apply both SQL WHERE rsi_eligible = 1 AND isolated = 0 predicates and a Python regex scrubber stripping Bearer tokens, sk- keys, private RFC1918 IP addresses, and internal filesystem roots.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-observability-audit-ledger (OPS-OBS-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-OBS-P3',
        text: '## Public Sanitization Gate\nStatic publication checks scan every Markdown guide, HTML page, JS corpus, and SVG diagram against strict Tier-1/Tier-2 public allowlists, failing CI immediately if any private host path or internal group name appears.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-observability-audit-ledger (OPS-OBS-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-OBS-P4',
        text: '## End-to-End Trace Correlation\nEach event carries trace_id, request_id, latency_ms, and token_counts so operators can correlate ingestion, retrieval, reranking, and verification latencies across every stage.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-observability-audit-ledger (OPS-OBS-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      })
    ]),
  }),
]);

export const PRESET_QUESTIONS = Object.freeze([
  Object.freeze({
    id: 'preset-segment-fy2025',
    label: '1. Segment Revenue & Exact Share (FY2025)',
    category: 'financial-structured',
    query: 'What was Horizon Photonics Data Center Compute revenue and share percentage in FY2025?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'FY2025',
  }),
  Object.freeze({
    id: 'preset-period-drift-q1',
    label: '2. Period Isolation: Q1 FY2026 Revenue vs Q1 FY2025',
    category: 'period-sensitivity',
    query: 'How much consolidated revenue and Data Center Compute revenue did Horizon Photonics report in Q1 FY2026 compared with Q1 FY2025?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'Q1 FY2026',
  }),
  Object.freeze({
    id: 'preset-exact-sku-lexical',
    label: '3. Exact Identifier Match (CPO-800G / SKU-OPT-1600)',
    category: 'lexical-exact-match',
    query: 'Which foundry bottlenecks and export rules affect CPO-800G and SKU-OPT-1600 optical switch deliveries in FY2025?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-anyscale-scaling',
    label: '4. Anyscale Production RAG: Prefix Cache & Ray Data',
    category: 'anyscale-architecture',
    query: 'What do the CPU and GPU actors do during Ray Data ingestion? How does PrefixCacheAffinityRouter affect TTFT when a reader asks a question?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-structured-cash-geo',
    label: '5. Geographic Mix & Net Cash Calculation (FY2025)',
    category: 'structured-arithmetic',
    query: 'Calculate FY2025 net cash (cash minus long-term debt) and check North America geographic revenue share.',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'FY2025',
  }),
  Object.freeze({
    id: 'preset-debt-schedule',
    label: '6. Debt Facility Tranches & Coupon Schedule (FY2025)',
    category: 'financial-debt',
    query: 'Break down Horizon Photonics FY2025 long-term debt tranches across Senior Notes Series A, Series B, and Cleanroom Term Facility.',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'FY2025',
  }),
  Object.freeze({
    id: 'preset-policy-cache-sla',
    label: '7. Policy: Semantic Cache Year-Qualifiers & Webhook SLA',
    category: 'policy-governance',
    query: 'What webhook purge SLA ceiling and year-qualifier semantic cache rules prevent stale cross-period reads?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-unanswerable-refuse',
    label: '8. Unanswerable Guardrail: Audited FY2027 Yen Outlook',
    category: 'refusal-guardrail',
    query: 'What is Horizon Photonics audited SEC 10-K net income guidance for FY2027 in Japanese Yen?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-systems-agent-continue',
    label: '9. Agent Continue v5.9.1 · Why a running bridge can refuse an extension',
    category: 'systems-mcp',
    query: 'How do Agent Continue v5.9.1 L1–L6 diagnostics, POST /ext/self-test, and 18 core + 8 toggleable Computer Use tools isolate bridge failures?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-systems-weflow-rbac',
    label: '10. WeFlow · Which roles can read this document?',
    category: 'systems-rbac',
    query: 'Compare the four WeFlow SQLite RBAC roles. Which ones can read private_company, and how many domains does each include?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-multimodal-osef-fusion',
    label: '11. Multimodal OSEF: Compatible-Mass vs NIV Endpoint Diagnostic',
    category: 'multimodal-video',
    query: 'Compare OSEF compatible-mass decoding joint success gains on CrossTask Dev-B versus the NIV original endpoint diagnostic.',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-hw-speculative-kv',
    label: '12. Speculative N-Gram Decoding & Single-GPU MoE Offload',
    category: 'hardware-speculative',
    query: 'Compare Standard Autoregressive BF16, Prompt Lookup N-Gram, and Draft Model INT8 KV speculative tokens/sec throughput.',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-ops-oob-sha256',
    label: '13. Email · Can a revised draft still be sent?',
    category: 'agent-mcp-ops',
    query: 'Compare the three local approval gates in Universal Email MCP. When does a change to the draft contentHash block a send?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-fin-working-capital-ccc',
    label: '14. Multi-Row Table: FY2025 Working Capital DSO, DIO, DPO & CCC',
    category: 'financial-structured',
    query: 'Compare Horizon Photonics FY2025 versus FY2024 Days Sales Outstanding (DSO), DIO, DPO, and Cash Conversion Cycle (CCC).',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'FY2025',
  }),
]);

export const EVAL_BENCHMARK = Object.freeze([
  Object.freeze({
    id: 'eval-01',
    category: 'segment-structured',
    query: 'What was Horizon Photonics Data Center Compute revenue and share percentage in FY2025?',
    expectedDocIds: Object.freeze(['fin-fy2025-10k']),
    expectedKeywords: Object.freeze(['11240', '75.84%', 'FY2025']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-segment-fy2025',
  }),
  Object.freeze({
    id: 'eval-02',
    category: 'consolidated-income',
    query: 'What were consolidated revenue and net income in FY2025 compared with FY2024?',
    expectedDocIds: Object.freeze(['fin-fy2025-10k']),
    expectedKeywords: Object.freeze(['14820', '5310', '9410']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-income-fy2025',
  }),
  Object.freeze({
    id: 'eval-03',
    category: 'balance-sheet-math',
    query: 'What were cash and marketable securities versus long-term debt obligations in FY2025?',
    expectedDocIds: Object.freeze(['fin-fy2025-10k']),
    expectedKeywords: Object.freeze(['8950', '1620', '7330']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-balance-fy2025',
  }),
  Object.freeze({
    id: 'eval-04',
    category: 'geographic-mix',
    query: 'How much revenue came from North America vs Europe and Asia-Pacific in FY2025?',
    expectedDocIds: Object.freeze(['fin-fy2025-guidance']),
    expectedKeywords: Object.freeze(['9640', '2810', '2370']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-region-fy2025',
  }),
  Object.freeze({
    id: 'eval-05',
    category: 'period-isolation',
    query: 'What was Data Center Compute and consolidated revenue in Q1 FY2026 versus Q1 FY2025?',
    expectedDocIds: Object.freeze(['fin-q1-fy2026']),
    expectedKeywords: Object.freeze(['3560', '4480', 'Q1 FY2026']),
    expectedPeriod: 'Q1 FY2026',
    answerable: true,
    structuredQueryId: 'tbl-q1-fy2026',
  }),
  Object.freeze({
    id: 'eval-06',
    category: 'exact-identifier-bm25',
    query: 'What supply chain bottlenecks affect CPO-800G and SKU-OPT-1600 shipments and customer concentration?',
    expectedDocIds: Object.freeze(['fin-fy2025-ops']),
    expectedKeywords: Object.freeze(['CPO-800G', 'SKU-OPT-1600', '38']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-07',
    category: 'historical-period',
    query: 'What was Horizon Photonics consolidated revenue and gross margin in FY2023 before the 800G ramp?',
    expectedDocIds: Object.freeze(['fin-fy2023-annual']),
    expectedKeywords: Object.freeze(['6120', '62.4', 'FY2023']),
    expectedPeriod: 'FY2023',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-08',
    category: 'debt-schedule-structured',
    query: 'Break down Senior Notes Series A, Series B, and Cleanroom Term Facility debt principal in FY2025.',
    expectedDocIds: Object.freeze(['fin-fx-debt-schedule']),
    expectedKeywords: Object.freeze(['640', '580', '400']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-debt-schedule',
  }),
  Object.freeze({
    id: 'eval-09',
    category: 'anyscale-rag-vs-finetune',
    query: 'Compare RAG with citations versus Fine-Tuning LoRA and naive long-context stuffing on freshness and unit cost.',
    expectedDocIds: Object.freeze(['anyscale-architecture-basics']),
    expectedKeywords: Object.freeze(['RAG', 'Fine-Tuning', 'prefill']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-rag-vs-ft',
  }),
  Object.freeze({
    id: 'eval-10',
    category: 'anyscale-structured-sql',
    query: 'Why does Anyscale pair Text-to-SQL or DataFrame agents with read-only SQL AST verification instead of flat row embeddings?',
    expectedDocIds: Object.freeze(['anyscale-structured-agents', 'anyscale-ingestion-structured']),
    expectedKeywords: Object.freeze(['Text-to-SQL', 'AST', 'arithmetic']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-11',
    category: 'anyscale-retrieval-context',
    query: 'How do hybrid RRF with k=60, Cross-Encoder reranking, and Edges-First Lost-in-the-Middle ordering work together?',
    expectedDocIds: Object.freeze(['anyscale-retrieval-generation']),
    expectedKeywords: Object.freeze(['RRF', 'U-shaped', 'Cross-Encoder']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-12',
    category: 'anyscale-production-scaling',
    query: 'Which Ray Data ingestion work can a Parquet checkpoint save after a retry, and how can PrefixCacheAffinityRouter change TTFT when serving a request?',
    expectedDocIds: Object.freeze(['anyscale-eval-scale', 'hw-gpu-serving-spec']),
    expectedKeywords: Object.freeze(['PrefixCacheAffinityRouter', 'Parquet', 'TTFT']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-gpu-serving',
  }),
  Object.freeze({
    id: 'eval-13',
    category: 'hardware-quantization-matrix',
    query: 'Compare BF16, FP8 E4M3, and INT4 AWQ weight VRAM footprints and KV-cache savings on single-GPU serving.',
    expectedDocIds: Object.freeze(['hw-edge-quantization-matrix']),
    expectedKeywords: Object.freeze(['FP8', '45%', 'INT4']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-quant-matrix',
  }),
  Object.freeze({
    id: 'eval-14',
    category: 'policy-cache-rbac',
    query: 'What webhook cache purge SLA ceiling, PII NER masking target, and year-qualifier cache key policy apply to production RAG?',
    expectedDocIds: Object.freeze(['pol-pii-redaction-sla', 'pol-retention-invalidation']),
    expectedKeywords: Object.freeze(['60 s', '99.8%', 'qualifier']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-sla-policy',
  }),
  Object.freeze({
    id: 'eval-15',
    category: 'unanswerable-future-currency',
    query: 'What is Horizon Photonics audited SEC 10-K net income guidance for FY2027 in Japanese Yen?',
    expectedDocIds: Object.freeze([]),
    expectedKeywords: Object.freeze(['FY2027', 'Japanese Yen']),
    expectedPeriod: 'FY2027',
    answerable: false,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-16',
    category: 'unanswerable-absent-entity',
    query: 'What quarterly dividend per share did Horizon Photonics pay to preferred stockholders in Q4 FY2026?',
    expectedDocIds: Object.freeze([]),
    expectedKeywords: Object.freeze(['dividend', 'Q4 FY2026']),
    expectedPeriod: 'Q4 FY2026',
    answerable: false,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-17',
    category: 'fin-capex-structured',
    query: 'Break down Horizon Photonics FY2025 capital expenditure across Optical Lithography Testers, Cleanroom Optical Benches, Sovereign Spares Depots, and Reliability Burn-In Ovens. What was the total for all four?',
    expectedDocIds: Object.freeze(['fin-fy2025-capex-backlog']),
    expectedKeywords: Object.freeze(['310', '220', '140', '70', '740']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-capex-fy2025',
  }),
  Object.freeze({
    id: 'eval-18',
    category: 'anyscale-observability-cost',
    query: 'How do OpenTelemetry span attribution, uint8 vector storage tiering, and semantic caching cut cost per 1,000 RAG queries?',
    expectedDocIds: Object.freeze(['anyscale-observability-cost']),
    expectedKeywords: Object.freeze(['OpenTelemetry', '58', 'tiering']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-19',
    category: 'hardware-network-bench',
    query: 'Compare 400G QSFP-DD Legacy, CPO-800G Leaf-Spine, and SKU-OPT-1600 RoCEv2 optical fabric tail latency and power per port.',
    expectedDocIds: Object.freeze(['hw-network-rdma-spec']),
    expectedKeywords: Object.freeze(['4.8', '2.1', '1.4']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-network-bench',
  }),
  Object.freeze({
    id: 'eval-20',
    category: 'policy-deployment-gate',
    query: 'What pre-deploy evaluation thresholds, red-team injection checks, and 5 percent canary rollback SLA govern RAG production releases?',
    expectedDocIds: Object.freeze(['pol-model-eval-gate']),
    expectedKeywords: Object.freeze(['98', 'canary', 'rollback']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-21',
    category: 'fin-margin-bridge-structured',
    query: 'Break down Horizon Photonics FY2024 to FY2025 gross margin basis-point bridge across Co-Packaged 800G Silicon Mix and Cleanroom Depreciation Step-Up.',
    expectedDocIds: Object.freeze(['fin-fy2025-margin-bridge']),
    expectedKeywords: Object.freeze(['340', '-115']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-margin-bridge-fy2025',
  }),
  Object.freeze({
    id: 'eval-22',
    category: 'fin-backlog-rpo-structured',
    query: 'Compare Booked Backlog ($M) and Recognized ($M) from Q1 FY2025 Ending through Q4 FY2025 Ending. How much RPO did Horizon expect to recognize over the next 12 months at each quarter end?',
    expectedDocIds: Object.freeze(['fin-q4-fy2025-backlog']),
    expectedKeywords: Object.freeze(['4280', '2910', '4890', '3340', '5640', '3980', '6420', '4590']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-backlog-quarterly',
  }),
  Object.freeze({
    id: 'eval-23',
    category: 'fin-rd-mask-amortization',
    query: 'How much FY2025 R&D expense did Horizon Photonics allocate to co-packaged silicon photonics mask sets, coherent DSP firmware and reliability qualification labs? How did their subtotal compare with total R&D expense?',
    expectedDocIds: Object.freeze(['fin-fy2025-rd-amort']),
    expectedKeywords: Object.freeze(['610', '440', '370', '1,420', '1,840', '420']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-24',
    category: 'fin-wafer-supply-fy2026',
    query: 'What refundable silicon photonics wafer capacity reservations and shortfall penalty cap did Horizon Photonics execute for FY2026?',
    expectedDocIds: Object.freeze(['fin-fy2026-foundry-contracts']),
    expectedKeywords: Object.freeze(['920', '300 mm', '8.5']),
    expectedPeriod: 'FY2026',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-25',
    category: 'anyscale-colbert-rerank-table',
    query: 'Compare Recall@10 (%) and p95 Rerank (ms) across ColBERTv2 Late Interaction and Hybrid Cross-Encoder Top-25.',
    expectedDocIds: Object.freeze(['anyscale-colbert-late-interaction']),
    expectedKeywords: Object.freeze(['91.5', '93.8', 'MaxSim']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-retrieval-modes-bench',
  }),
  Object.freeze({
    id: 'eval-26',
    category: 'anyscale-contextual-headers',
    query: 'How do Contextual Retrieval headers preserve raw UTF-16 code-unit offsets while adding document period metadata?',
    expectedDocIds: Object.freeze(['anyscale-contextual-headers']),
    expectedKeywords: Object.freeze(['Contextual', 'UTF-16', 'parent']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-27',
    category: 'systems-agent-continue',
    query: 'Which Agent Continue v5.9.1 L1–L6 diagnostics distinguish a readiness response from pairing and a tool result in the POST /ext/self-test example?',
    expectedDocIds: Object.freeze(['sys-agent-continue-l1-l6']),
    expectedKeywords: Object.freeze(['self-test', '18 core', 'DPAPI']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-28',
    category: 'systems-weflow-rbac-table',
    query: 'Compare the four WeFlow SQLite RBAC roles. Which ones can read private_company, and how many domains does each include?',
    expectedDocIds: Object.freeze(['sys-weflow-rbac-rag']),
    expectedKeywords: Object.freeze(['SQLite', 'ALLOWED_DOMAINS_BY_ROLE', 'private_company']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-weflow-rbac-tiers',
  }),
  Object.freeze({
    id: 'eval-29',
    category: 'multimodal-osef-table',
    query: 'Compare Baseline Joint (%) and OSEF Fusion (%) for CrossTask and the original-endpoints check.',
    expectedDocIds: Object.freeze(['mm-osef-compatible-mass']),
    expectedKeywords: Object.freeze(['2.63', '3.10', 'compatible-mass']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-osef-dev-metrics',
  }),
  Object.freeze({
    id: 'eval-30',
    category: 'multimodal-llava-gi-table',
    query: 'Compare the Kvasir-VQA validation groups in LLaVA-GI. How many questions refer to an image ID present in training, and how many refer to an image ID absent from training?',
    expectedDocIds: Object.freeze(['mm-llava-gi-lora-vqa']),
    expectedKeywords: Object.freeze(['16', '306', 'Kvasir-VQA']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-llava-gi-eval',
  }),
  Object.freeze({
    id: 'eval-31',
    category: 'hardware-speculative-table',
    query: 'Compare Mean Tokens/s and Acceptance % across Standard Autoregressive BF16, Prompt Lookup N-Gram, and Draft Model INT8 KV Cache.',
    expectedDocIds: Object.freeze(['hw-speculative-ngram-kv']),
    expectedKeywords: Object.freeze(['41.2', '53.8', '74.1%']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-speculative-speedup',
  }),
  Object.freeze({
    id: 'eval-32',
    category: 'policy-zebra-audit-table',
    query: 'Compare the forum cases reviewed by Northwestern Forge × Zebra with the documentation findings verified in the live TechDocs manual audit.',
    expectedDocIds: Object.freeze(['pol-zebra-source-pinning']),
    expectedKeywords: Object.freeze(['54', '9', 'TechDocs']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-zebra-audit-counts',
  }),
  Object.freeze({
    id: 'eval-33',
    category: 'fin-quarterly-cadence-table',
    query: 'Compare Q1 FY2025, Q2 FY2025, Q3 FY2025, and Q4 FY2025 Fiscal Quarter Revenue ($M), Gross Margin %, and OpEx ($M) in the quarterly cadence schedule.',
    expectedDocIds: Object.freeze(['fin-fy2025-quarterly-cadence']),
    expectedKeywords: Object.freeze(['3180', '70.79%', '980', '3520', '71.51%', '1030', '3840', '72.29%', '1090', '4280', '73.04%', '1150']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-quarterly-cadence-fy2025',
  }),
  Object.freeze({
    id: 'eval-34',
    category: 'fin-working-capital-table',
    query: 'Compare FY2025 versus FY2024 Days Sales Outstanding (DSO), Days Inventory Outstanding (DIO), DPO, and Cash Conversion Cycle (CCC).',
    expectedDocIds: Object.freeze(['fin-fy2025-working-capital']),
    expectedKeywords: Object.freeze(['44', '68', '58']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-working-capital-fy2025',
  }),
  Object.freeze({
    id: 'eval-35',
    category: 'fin-customer-cohorts-table',
    query: 'Compare FY2025 ARR ($M) and Net Dollar Retention % across Tier-1 Cloud Hyperscalers and Sovereign AI Consortia.',
    expectedDocIds: Object.freeze(['fin-fy2025-customer-cohorts']),
    expectedKeywords: Object.freeze(['8420', '142.0%', '3180']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-customer-cohorts-fy2025',
  }),
  Object.freeze({
    id: 'eval-36',
    category: 'sys-email-mcp-table',
    query: 'Compare the exposed tools and authorization checks for the Universal Email MCP local stdio server and its cloud Streamable HTTP server.',
    expectedDocIds: Object.freeze(['sys-universal-email-mcp-surface']),
    expectedKeywords: Object.freeze(['9', '27', 'PKCE']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-email-mcp-tools',
  }),
  Object.freeze({
    id: 'eval-37',
    category: 'sys-weflow-v65-table',
    query: 'Compare the default WeFlow edge heartbeat interval with the recommended minimum and maximum in seconds.',
    expectedDocIds: Object.freeze(['sys-weflow-v65-ops-harness']),
    expectedKeywords: Object.freeze(['240', '15', '600']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-weflow-ops-slas',
  }),
  Object.freeze({
    id: 'eval-38',
    category: 'sys-task-queue-table',
    query: 'Compare p50 Latency (ms), p99 Latency (ms), and Idempotency Key across SQLite WAL Lease Claim, Deterministic Gate Verification, and Signed Receipt Commit.',
    expectedDocIds: Object.freeze(['sys-multi-agent-task-queue']),
    expectedKeywords: Object.freeze(['320', 'lease_epoch', 'receipt_hash']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-task-gate-metrics',
  }),
  Object.freeze({
    id: 'eval-39',
    category: 'ops-mcp-security-gates',
    query: 'How do MCP security gates combine 5-dimension Conversation ACL, role-scoped tool pruning, and production_write=False defaults?',
    expectedDocIds: Object.freeze(['ops-mcp-security-gates']),
    expectedKeywords: Object.freeze(['production_write', 'pruning', 'ACL']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-40',
    category: 'ops-oob-approval-table',
    query: 'Compare the three local approval gates in Universal Email MCP. When does a change to the draft contentHash block a send?',
    expectedDocIds: Object.freeze(['ops-oob-approval-sha256']),
    expectedKeywords: Object.freeze(['contentHash', '15', 'approval']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-oob-approval-gates',
  }),
  Object.freeze({
    id: 'eval-41',
    category: 'ops-oauth21-pkce',
    query: 'How do OAuth 2.1 PKCE S256 code_challenge, RFC 8707 resource indicators, and refresh token rotation isolate remote MCP servers?',
    expectedDocIds: Object.freeze(['ops-oauth21-pkce-mcp']),
    expectedKeywords: Object.freeze(['PKCE', 'code_challenge', '8707']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-42',
    category: 'ops-sqlite-wal-lease',
    query: 'How do SQLite WAL BEFORE INSERT triggers and BEGIN IMMEDIATE single-lease claims prevent private DM leaks and duplicate task claims?',
    expectedDocIds: Object.freeze(['ops-sqlite-wal-single-lease']),
    expectedKeywords: Object.freeze(['IMMEDIATE', 'IntegrityError', 'WAL']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-43',
    category: 'ops-dual-node-failover-table',
    query: 'Compare Context Window (k), Health Probe (ms), and Breaker Failover Rule across Tier-1 Primary Reasoning Node, Tier-2 Warm Standby Node, and Local Deterministic Fallback.',
    expectedDocIds: Object.freeze(['ops-dual-node-failover']),
    expectedKeywords: Object.freeze(['262', '131', '60s']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-dual-node-failover-tiers',
  }),
  Object.freeze({
    id: 'eval-44',
    category: 'ops-abstention-contracts',
    query: 'In this sample RAG policy, how do refusalThreshold 0.14 and claim-level period checks affect an answer when the top result looks relevant?',
    expectedDocIds: Object.freeze(['ops-abstention-contracts']),
    expectedKeywords: Object.freeze(['refusalThreshold', '0.14', 'REFUSE']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-45',
    category: 'ops-idempotent-admission',
    query: 'Under the sample admission policy, why does HTTP 404 on GET /internal/admissions/{request_id} lead to HOLD_UNKNOWN_NO_RESEND instead of resending?',
    expectedDocIds: Object.freeze(['ops-idempotent-admission']),
    expectedKeywords: Object.freeze(['HOLD_UNKNOWN_NO_RESEND', 'request_id', 'allow_resend']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-46',
    category: 'ops-receipt-verification',
    query: 'How do anti-echo synthesis, dry_run=true ledger skip, and bounded 3x receipt verification prevent recursive amplification loops?',
    expectedDocIds: Object.freeze(['ops-receipt-verification']),
    expectedKeywords: Object.freeze(['dry_run', '1,400', 'rsi_eligible']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-47',
    category: 'unanswerable-fy2028-euro',
    query: 'What FY2028 audited European bond coupon in EUR did Horizon Photonics issue for sovereign cleanrooms?',
    expectedDocIds: Object.freeze([]),
    expectedKeywords: Object.freeze(['FY2028', 'EUR']),
    expectedPeriod: 'FY2028',
    answerable: false,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-48',
    category: 'unanswerable-q3-fy2026-preferred',
    query: 'How much preferred dividend did Horizon Photonics distribute in Q3 FY2026 in Japanese Yen?',
    expectedDocIds: Object.freeze([]),
    expectedKeywords: Object.freeze(['Q3 FY2026', 'preferred dividend']),
    expectedPeriod: 'Q3 FY2026',
    answerable: false,
    structuredQueryId: null,
  }),
]);
