// Synthetic & educational 64-document 7-domain reference corpus for the
// interactive 8-cell Jupyter-style Browser RAG Notebook.
// Zero DOM dependencies. Not audited SEC filings.

export const CORPUS_DISCLAIMER =
  'Synthetic & educational multi-document reference corpus for interactive RAG inspection — not audited SEC filings.';

export const CORPUS_COLLECTIONS = Object.freeze([
  Object.freeze({
    id: 'all',
    label: 'All Collections (64 Docs)',
    description:
      'Complete 64-document reference corpus spanning Horizon Photonics filings, Anyscale production RAG guides, multi-agent systems, multimodal VQA/video grounding, GPU specs, governance policies, and agent MCP operations.',
  }),
  Object.freeze({
    id: 'financial',
    label: 'Horizon Photonics Filings (15)',
    description:
      'Synthetic multi-year financial filings (FY2023 to FY2026 contracts), margin bridges, backlog reconciliations, debt covenants, and FY2025 capex schedules.',
  }),
  Object.freeze({
    id: 'anyscale',
    label: 'Anyscale RAG Guides (10)',
    description:
      'Production RAG guides covering lifecycles, contextual headers, OCR dual-indexing, ColBERT late interaction, multi-hop decomposition, hybrid RRF, SQL tools, eval triad, and Ray scaling.',
  }),
  Object.freeze({
    id: 'systems',
    label: 'Agent & MCP Systems (11)',
    description:
      'Sanitized system architectures covering L1–L6 diagnostics, SQL RBAC pre-filtering, DebateEngine SARIF critique, blind /blind adjudication, precondition gates, and MCP routers.',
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
      'Heterogeneous CPU/GPU serving sizing, n-gram speculative decoding, quantization tradeoffs, cluster telemetry, RDMA fabric benchmarks, and browser WebGPU contracts.',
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
      'Production agent operational contracts: least-privilege MCP tool fencing, 3-gate out-of-band SHA-256 approval, OAuth 2.1 PKCE isolation, SQLite WAL single-lease claims, dual-node LLM failover, and abstention gates.',
  }),
]);

// A separate collection preserves the original synthetic corpus and benchmark inputs.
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
    title: 'Ray Serve LLM & Prefix Cache TTFT Benchmarks (24 GB GPU Profile)',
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
      Object.freeze({ 'Margin Bridge Driver': 'FY2024 Baseline Gross Margin', 'Impact (bps)': 6640, 'Cumulative GM %': '66.40%', 'Primary Cost Center': 'Baseline baseline' }),
      Object.freeze({ 'Margin Bridge Driver': 'Co-Packaged 800G Silicon Mix', 'Impact (bps)': 340, 'Cumulative GM %': '69.80%', 'Primary Cost Center': 'Data Center Fab' }),
      Object.freeze({ 'Margin Bridge Driver': 'InP Wafer Epitaxy Yield Improvement', 'Impact (bps)': 190, 'Cumulative GM %': '71.70%', 'Primary Cost Center': 'Cleanroom Line 3' }),
      Object.freeze({ 'Margin Bridge Driver': 'Substrate Freight Optimization', 'Impact (bps)': 65, 'Cumulative GM %': '72.35%', 'Primary Cost Center': 'Supply Logistics' }),
      Object.freeze({ 'Margin Bridge Driver': 'Cleanroom Depreciation Step-Up', 'Impact (bps)': -115, 'Cumulative GM %': '71.20%', 'Primary Cost Center': 'Test Equipment' }),
      Object.freeze({ 'Margin Bridge Driver': 'Sovereign Assembly Tariffs', 'Impact (bps)': -45, 'Cumulative GM %': '70.75%', 'Primary Cost Center': 'Customs Reserve' }),
      Object.freeze({ 'Margin Bridge Driver': 'Optical Binning Scrap Offset', 'Impact (bps)': 35, 'Cumulative GM %': '71.10%', 'Primary Cost Center': 'QA Calibration' }),
      Object.freeze({ 'Margin Bridge Driver': 'Warranty Reserve Adjustment', 'Impact (bps)': 30, 'Cumulative GM %': '71.40%', 'Primary Cost Center': 'Field Service' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-backlog-quarterly',
    title: 'Remaining Performance Obligation (RPO) & Shipped Backlog Progression',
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
      Object.freeze({ 'Quarter Horizon': 'Spares Multi-Year Tranche', 'Booked Backlog ($M)': 980, 'Recognized ($M)': 240, 'Cancellation %': '0.1%' }),
      Object.freeze({ 'Quarter Horizon': 'Edge Switch Commitment', 'Booked Backlog ($M)': 740, 'Recognized ($M)': 510, 'Cancellation %': '0.5%' }),
      Object.freeze({ 'Quarter Horizon': 'Sovereign Optics Pool', 'Booked Backlog ($M)': 1150, 'Recognized ($M)': 620, 'Cancellation %': '0.0%' }),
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
      Object.freeze({ 'Retriever Architecture': 'Hybrid RRF (k=60)', 'Recall@10 (%)': 86.2, 'p95 Rerank (ms)': 9.8, 'Index Overhead': '1.12x' }),
      Object.freeze({ 'Retriever Architecture': 'ColBERTv2 Late Interaction', 'Recall@10 (%)': 91.5, 'p95 Rerank (ms)': 24.0, 'Index Overhead': '4.80x' }),
      Object.freeze({ 'Retriever Architecture': 'Hybrid + Cross-Encoder Top-25', 'Recall@10 (%)': 93.8, 'p95 Rerank (ms)': 48.0, 'Index Overhead': '1.12x' }),
      Object.freeze({ 'Retriever Architecture': 'Hybrid + ColBERT + Cross-Enc', 'Recall@10 (%)': 94.9, 'p95 Rerank (ms)': 58.5, 'Index Overhead': '4.80x' }),
      Object.freeze({ 'Retriever Architecture': 'Naive Long-Context Full Scan', 'Recall@10 (%)': 68.0, 'p95 Rerank (ms)': 890.0, 'Index Overhead': '0.00x' }),
      Object.freeze({ 'Retriever Architecture': 'Fine-Tuned Bi-Encoder MNRL', 'Recall@10 (%)': 88.9, 'p95 Rerank (ms)': 6.8, 'Index Overhead': '1.00x' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-weflow-rbac-tiers',
    title: 'WeFlow-Harness 4-Tier SQL RBAC Domain Matrix & MCP Tool Surface',
    docId: 'sys-weflow-rbac-rag',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'domain count / tool ceiling',
    columns: Object.freeze(['Role Tier', 'Allowed Domains', 'Allowed MCP Tools', 'Provenance Ceiling']),
    rows: Object.freeze([
      Object.freeze({ 'Role Tier': 'client', 'Allowed Domains': 1, 'Allowed MCP Tools': 6, 'Provenance Ceiling': 'public_client' }),
      Object.freeze({ 'Role Tier': 'welcoming', 'Allowed Domains': 2, 'Allowed MCP Tools': 11, 'Provenance Ceiling': 'welcoming_showcase' }),
      Object.freeze({ 'Role Tier': 'sales', 'Allowed Domains': 3, 'Allowed MCP Tools': 19, 'Provenance Ceiling': 'private_company' }),
      Object.freeze({ 'Role Tier': 'dev', 'Allowed Domains': 4, 'Allowed MCP Tools': 34, 'Provenance Ceiling': 'internal_dev' }),
      Object.freeze({ 'Role Tier': 'verifier_ro', 'Allowed Domains': 4, 'Allowed MCP Tools': 11, 'Provenance Ceiling': 'WEFLOW_PURE_READ_TOOLS' }),
      Object.freeze({ 'Role Tier': 'edge_adapter', 'Allowed Domains': 1, 'Allowed MCP Tools': 0, 'Provenance Ceiling': 'zero-import boundary' }),
      Object.freeze({ 'Role Tier': 'audit_ledger', 'Allowed Domains': 4, 'Allowed MCP Tools': 3, 'Provenance Ceiling': 'user_fact immutable' }),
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
    title: 'LLaVA-GI LoRA Adaptation Metrics Across Kvasir-VQA Research Splits',
    docId: 'mm-llava-gi-lora-vqa',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'ROUGE-1 / CIDEr / BLEU-4',
    columns: Object.freeze(['Model Checkpoint Regime', 'ROUGE-1', 'CIDEr', 'Template Drift Risk']),
    rows: Object.freeze([
      Object.freeze({ 'Model Checkpoint Regime': 'Zero-Shot LLaVA-13B Base', 'ROUGE-1': 0.284, 'CIDEr': 0.412, 'Template Drift Risk': 'High generic hedge' }),
      Object.freeze({ 'Model Checkpoint Regime': 'Prompted Few-Shot Base', 'ROUGE-1': 0.341, 'CIDEr': 0.568, 'Template Drift Risk': 'Moderate boilerplate' }),
      Object.freeze({ 'Model Checkpoint Regime': 'LoRA r=16 Vision Frozen', 'ROUGE-1': 0.592, 'CIDEr': 1.840, 'Template Drift Risk': 'Low spatial grounding' }),
      Object.freeze({ 'Model Checkpoint Regime': 'LoRA r=32 Projector Tuned', 'ROUGE-1': 0.648, 'CIDEr': 2.310, 'Template Drift Risk': 'Balanced entity match' }),
      Object.freeze({ 'Model Checkpoint Regime': 'LoRA r=64 Full Attention', 'ROUGE-1': 0.664, 'CIDEr': 2.450, 'Template Drift Risk': 'Short-phrase overfit watch' }),
      Object.freeze({ 'Model Checkpoint Regime': 'Polyp Counting Subset', 'ROUGE-1': 0.618, 'CIDEr': 2.120, 'Template Drift Risk': 'Non-clinical research only' }),
      Object.freeze({ 'Model Checkpoint Regime': 'Tool/Instrument Localization', 'ROUGE-1': 0.671, 'CIDEr': 2.510, 'Template Drift Risk': 'Non-clinical research only' }),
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
      Object.freeze({ 'Decoding Strategy': 'Constrained JSON Grammar Decode', 'Mean Tokens/s': 39.0, 'Acceptance %': '100.0%', 'VRAM Ceiling (GB)': 18.9 }),
      Object.freeze({ 'Decoding Strategy': 'Medusa Multi-Head Speculative', 'Mean Tokens/s': 49.5, 'Acceptance %': '72.3%', 'VRAM Ceiling (GB)': 21.1 }),
      Object.freeze({ 'Decoding Strategy': 'Cold Fallback CPU Only', 'Mean Tokens/s': 6.8, 'Acceptance %': '100.0%', 'VRAM Ceiling (GB)': 0.0 }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-zebra-audit-counts',
    title: 'Northwestern Forge × Zebra Source-Pinned Documentation Audit Partition',
    docId: 'pol-zebra-source-pinning',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'audit cases / SHA receipts',
    columns: Object.freeze(['Audit Workstream', 'Verified Cases', 'Source Pinned', 'Leaderboard Claimed']),
    rows: Object.freeze([
      Object.freeze({ 'Audit Workstream': 'Retrospective Developer Forum Triage', 'Verified Cases': 54, 'Source Pinned': 'Forum threads', 'Leaderboard Claimed': 'Withheld' }),
      Object.freeze({ 'Audit Workstream': 'Live TechDocs Manual Audit', 'Verified Cases': 9, 'Source Pinned': 'SHA-256 TechDocs', 'Leaderboard Claimed': 'Withheld' }),
      Object.freeze({ 'Audit Workstream': 'Device OS Version Mismatches', 'Verified Cases': 14, 'Source Pinned': 'SDK Release Notes', 'Leaderboard Claimed': 'Withheld' }),
      Object.freeze({ 'Audit Workstream': 'Deprecated API Parameter Checks', 'Verified Cases': 11, 'Source Pinned': 'REST Reference v4', 'Leaderboard Claimed': 'Withheld' }),
      Object.freeze({ 'Audit Workstream': 'CS 496 Precondition Gate Tests', 'Verified Cases': 18, 'Source Pinned': 'COMPLETE.json', 'Leaderboard Claimed': 'No LLM inference' }),
      Object.freeze({ 'Audit Workstream': 'Permission & Intent Regression', 'Verified Cases': 8, 'Source Pinned': 'Android 14 Guide', 'Leaderboard Claimed': 'Withheld' }),
      Object.freeze({ 'Audit Workstream': 'Cross-Model Accuracy Ranking', 'Verified Cases': 0, 'Source Pinned': 'Out of scope', 'Leaderboard Claimed': 'Intentionally excluded' }),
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
      Object.freeze({ 'Fiscal Quarter': 'Q1 FY2025', 'Revenue ($M)': 3180, 'Gross Margin %': '70.80%', 'OpEx ($M)': 980, 'Operating Income ($M)': 1271 }),
      Object.freeze({ 'Fiscal Quarter': 'Q2 FY2025', 'Revenue ($M)': 3520, 'Gross Margin %': '71.50%', 'OpEx ($M)': 1030, 'Operating Income ($M)': 1487 }),
      Object.freeze({ 'Fiscal Quarter': 'Q3 FY2025', 'Revenue ($M)': 3840, 'Gross Margin %': '72.30%', 'OpEx ($M)': 1090, 'Operating Income ($M)': 1686 }),
      Object.freeze({ 'Fiscal Quarter': 'Q4 FY2025', 'Revenue ($M)': 4280, 'Gross Margin %': '73.10%', 'OpEx ($M)': 1150, 'Operating Income ($M)': 1976 }),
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
    title: 'Universal Email MCP Tool Surface & Authentication Isolation Matrix',
    docId: 'sys-universal-email-mcp-surface',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'tools / auth contract',
    columns: Object.freeze(['Deployment Mode', 'Exposed Tools', 'Auth Boundary', 'Default Write Gate']),
    rows: Object.freeze([
      Object.freeze({ 'Deployment Mode': 'Local Stdio CLI Server', 'Exposed Tools': 9, 'Auth Boundary': 'OS Keyring + Local IMAP/SMTP', 'Default Write Gate': 'Draft-only unless confirm flag' }),
      Object.freeze({ 'Deployment Mode': 'Cloud Streamable HTTP MCP', 'Exposed Tools': 27, 'Auth Boundary': 'OAuth 2.1 PKCE + Scoped Bearer', 'Default Write Gate': '3-Gate SHA-256 Out-of-Band' }),
      Object.freeze({ 'Deployment Mode': 'Read-Only Triage Profile', 'Exposed Tools': 11, 'Auth Boundary': 'Read-Only OAuth Scope', 'Default Write Gate': 'Send & delete tools pruned' }),
    ]),
  }),

  Object.freeze({
    id: 'tbl-weflow-ops-slas',
    title: 'WeFlow-Harness v6.5.0 Single-Main Runtime Operations & Heartbeat SLA Profile',
    docId: 'sys-weflow-v65-ops-harness',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'seconds / MB / status',
    columns: Object.freeze(['Operational Guard', 'Target Budget', 'Timeout / Ceiling', 'Fail-Closed Behavior']),
    rows: Object.freeze([
      Object.freeze({ 'Operational Guard': 'Edge Heartbeat Watchdog', 'Target Budget': 15, 'Timeout / Ceiling': 45, 'Fail-Closed Behavior': 'Mark edge stale; pause outbound' }),
      Object.freeze({ 'Operational Guard': 'Edge Bridge RAM Envelope', 'Target Budget': 1, 'Timeout / Ceiling': 4, 'Fail-Closed Behavior': 'No full-history DOM mirror' }),
      Object.freeze({ 'Operational Guard': 'Single-Main Schema Parity Check', 'Target Budget': 2, 'Timeout / Ceiling': 10, 'Fail-Closed Behavior': 'Block deploy on drift' }),
      Object.freeze({ 'Operational Guard': 'Admission 404 Reconcile Fence', 'Target Budget': 1, 'Timeout / Ceiling': 5, 'Fail-Closed Behavior': 'HOLD_UNKNOWN_NO_RESEND' }),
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
    title: '3-Gate Out-of-Band Approval & SHA-256 Draft Binding Protocol',
    docId: 'ops-oob-approval-sha256',
    pageNumber: 1,
    fiscalPeriod: 'Reference',
    unit: 'gate order / cryptographic check',
    columns: Object.freeze(['Approval Gate', 'Required Artifact', 'Tamper Check', 'Max TTL (min)']),
    rows: Object.freeze([
      Object.freeze({ 'Approval Gate': 'Gate 1: Deterministic Draft Render', 'Required Artifact': 'Canonical UTF-8 preview + recipients', 'Tamper Check': 'Compute draft_sha256 digest', 'Max TTL (min)': 30 }),
      Object.freeze({ 'Approval Gate': 'Gate 2: Out-of-Band Human Sign-Off', 'Required Artifact': 'Operator approval token outside LLM chat', 'Tamper Check': 'Verify signer identity & nonce', 'Max TTL (min)': 15 }),
      Object.freeze({ 'Approval Gate': 'Gate 3: Pre-Send Digest Re-Hash', 'Required Artifact': 'Final outbound payload bytes', 'Tamper Check': 'Require final_sha256 === draft_sha256', 'Max TTL (min)': 5 }),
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
          'Fiscal Year Ended January 29, 2023 (Synthetic Reference Filing — Not an audited SEC report).\n\n' +
          'During FY2023, Horizon Photonics generated consolidated revenue of $6,120 million as initial 400-gigabit optical modules entered volume deployment across regional cloud providers and telecom aggregation sites.\n\n' +
          'Consolidated cost of revenue totaled $2,300 million, yielding gross profit of $3,820 million and a consolidated gross margin of 62.4 percent (up 240 basis points from FY2022) on cleaner laser packaging yield.\n\n' +
          'Operating expenses reflected disciplined SG&A scaling at $820 million while full-year operating income rose 55.7 percent to $2,040 million and net income closed at $1,680 million.\n\n' +
          'Engineering headcount expanded by 19 percent in FY2023 as teams taped out first-generation silicon modulators and coherent DSP reference boards ahead of the 800G transition.\n\n' +
          '| Line Item | FY2023 ($M) | FY2022 ($M) | YoY Change |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Consolidated revenue | 6120 | 4480 | +36.6% |\n' +
          '| Gross profit | 3820 | 2690 | +42.0% |\n' +
          '| Research and development | 960 | 740 | +29.7% |\n' +
          '| Operating income | 2040 | 1310 | +55.7% |\n' +
          '| Net income | 1680 | 1090 | +54.1% |\n\n' +
          'Note: This FY2023 historical baseline precedes the 800G Data Center Compute ramp of FY2024 and FY2025.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2023-P2',
        text:
          '## FY2023 Operating Segment Revenue & Liquidity\n' +
          'In FY2023, Data Center Compute revenue reached $3,840 million (62.7 percent of consolidated revenue), Edge and Campus Networking contributed $1,510 million (24.7 percent), and Sovereign Cloud Systems delivered $770 million (12.6 percent).\n\n' +
          'Edge and Campus deployments in FY2023 centered on pluggable SR4 and DR4 modules connecting regional enterprise campuses to hybrid storage clusters.\n\n' +
          'Operating cash flow stood at $1,940 million in FY2023, ending the fiscal year with $3,310 million in cash and marketable securities against $2,120 million in long-term debt obligations ($1,190 million net cash).\n\n' +
          'Capital expenditures totaled $390 million primarily for wafer test fixtures, automated optical coupling stations, and thermal chamber qualification benches.\n\n' +
          'Period Verification Rule: FY2023 filings share nearly identical line-item vocabulary with FY2024 and FY2025 filings, creating lexical similarity traps. Retriever pipelines must verify the FY2023 header before quoting $6,120 million or 62.4 percent margin.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2023-P3',
        text:
          '## FY2023 Backlog, Regional Mix & Foundry Baseline\n' +
          'Backlog exiting FY2023 stood at $2,140 million for 400G optical engines across 14 regional cloud customers spanning North America, Western Europe, and Japan telecom carriers.\n\n' +
          'Weighted average selling prices declined 4.2 percent sequentially as high-volume manufacturing shifted onto automated fiber-array assembly benches with dual-lane optical alignment.\n\n' +
          'Research spending in FY2023 prioritized low-power CMOS laser drivers and wafer-level burn-in fixtures ahead of the FY2024 Data Center Compute inflection.\n\n' +
          'Gross working capital days improved by 6 days sequentially following shorter foundry cycle times on mature 28nm analog laser controller wafers.\n\n' +
          'Audited comparison baseline checks confirmed zero unamortized substrate prepayments outside recurring quarterly wafer reservation deposits in FY2023.',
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
          'Fiscal Year Ended January 28, 2024 (Synthetic Reference Filing — Not an audited SEC report).\n\n' +
          'Consolidated revenue expanded to $9,410 million in FY2024 (+53.8 percent compared with $6,120 million in FY2023), reflecting early volume shipments of 800G optical engines to AI training clusters.\n\n' +
          'Cost of revenue was $3,090 million, producing gross profit of $6,320 million and expanding consolidated gross margin to 67.2 percent across multi-tenant data center builds.\n\n' +
          'Research and development investment increased to $1,380 million, while operating income reached $3,650 million and net income totaled $3,020 million ($2.41 diluted EPS).\n\n' +
          'Effective tax rate stabilized at 16.8 percent in FY2024 while weighted average diluted shares stood at 1,253 million following routine employee RSU settlement.\n\n' +
          '| Consolidated Metric | FY2024 ($M) | FY2023 ($M) | YoY Change |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Consolidated revenue | 9410 | 6120 | +53.8% |\n' +
          '| Cost of revenue | 3090 | 2300 | +34.3% |\n' +
          '| Gross profit | 6320 | 3820 | +65.4% |\n' +
          '| Research and development | 1380 | 960 | +43.8% |\n' +
          '| Operating income | 3650 | 2040 | +78.9% |\n' +
          '| Net income | 3020 | 1680 | +79.8% |\n\n' +
          'Comparative Note: FY2024 statements pair FY2024 alongside FY2023 only; FY2025 filings later revise comparative tables cleanly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2024-P2',
        text:
          '## FY2024 Segment Mix & Balance Sheet\n' +
          'Segment revenue in FY2024 comprised Data Center Compute at $6,530 million (69.4 percent share), Edge and Campus Networking at $1,810 million (19.2 percent share), and Sovereign Cloud Systems at $1,070 million (11.4 percent share).\n\n' +
          'Cash and marketable securities ended FY2024 at $5,420 million against $1,890 million of long-term debt ($3,530 million net cash), generating $3,480 million in operating cash flow and $2,960 million in free cash flow.\n\n' +
          'Debt principal reductions of $230 million lowered annual interest burden ahead of multi-region sovereign cloud backlog expansion.\n\n' +
          'Customer concentration across the top two hyperscale cloud buyers measured 31 percent of FY2024 revenue (19 percent and 12 percent respectively).\n\n' +
          'Wrong-Period Decoy Notice: Dense embeddings routinely assign high similarity to FY2024 passages when a user asks about FY2025 Data Center Compute or consolidated revenue. Never substitute FY2024 ($6,530M / $9,410M) for FY2025 ($11,240M / $14,820M).',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2024-P3',
        text:
          '## FY2024 Inventory, Regional Split & Gross Margin Drivers\n' +
          'Finished-goods inventory rose to $980 million at FY2024 year-end to support 800-gigabit optical ramps ahead of lead customer cluster turn-ups.\n\n' +
          'Gross margin expansion from 62.4 percent in FY2023 to 67.2 percent in FY2024 stemmed from higher silicon photonics die yield and improved test-floor utilization across North American packaging facilities.\n\n' +
          'Regional revenue in FY2024 reached $5,980 million in North America, $1,890 million in Europe & UK, and $1,540 million across Asia-Pacific deployments.\n\n' +
          'Accounts receivable collections remained healthy at 38 days sales outstanding with zero material credit write-offs recorded across FY2024.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2024-P4',
        text:
          '## FY2024 Co-Packaged Optics Transition & Quality Yield Progression\n' +
          'Pilot production of first-generation 800G optical switch modules scaled from 12,000 units in Q1 FY2024 to over 68,000 units per quarter by Q4 FY2024.\n\n' +
          'Cleanroom automated test yield improved 420 basis points year over year in FY2024 after replacing manual optical splice stations with robotic laser welding.\n\n' +
          'Operating expenses included $540 million of customer application engineering supporting liquid-cooled hyperscale switch blade integration across five cloud regions.\n\n' +
          'Capital expenditures of $520 million funded high-density wafer burn-in ovens ahead of FY2025 Data Center Compute expansion.',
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
          'Fiscal Year Ended January 26, 2025 (Synthetic Reference Filing — Not an official SEC 10-K).\n\n' +
          'Horizon Photonics designs photonic interconnects and compute acceleration modules. Consolidated revenue in FY2025 climbed to $14,820 million, up 57.49 percent from $9,410 million in FY2024, driven by Co-Packaged Optical Switch Assemblies across partner foundries.\n\n' +
          'Consolidated gross profit rose to $10,670 million and consolidated gross margin expanded to 72.0 percent in FY2025 from 67.2 percent in FY2024, with diluted net income per share reaching $4.18 (versus $2.41 in FY2024).\n\n' +
          'Operating income rose 75.89 percent to $6,420 million while full-year GAAP net income climbed to $5,310 million (+75.83 percent year over year), converting 35.8 percent of consolidated revenue into bottom-line profit.\n\n' +
          'Research and development expense grew 33.33 percent to $1,840 million as optical designers completed first-pass tape-outs of 1.6-terabit coherent transceivers.\n\n' +
          '| Line Item | FY2025 ($M) | FY2024 ($M) | YoY % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Consolidated revenue | 14820 | 9410 | +57.49% |\n' +
          '| Cost of revenue | 4150 | 3090 | +34.30% |\n' +
          '| Gross profit | 10670 | 6320 | +68.83% |\n' +
          '| Research and development | 1840 | 1380 | +33.33% |\n' +
          '| Operating income | 6420 | 3650 | +75.89% |\n' +
          '| Net income | 5310 | 3020 | +75.83% |\n\n' +
          'Note that comparative FY2025 ($14,820 million) and FY2024 ($9,410 million) columns share one table structure; structural chunking preserves column bindings.',
        tables: Object.freeze([TABLES_BY_ID['tbl-income-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2025-P2',
        text:
          '## FY2025 Operating Segment Revenue Breakdown\n' +
          'In FY2025, Data Center Compute revenue reached $11,240 million (+72.13 percent year over year from $6,530 million in FY2024), representing a 75.84 percent share of consolidated revenue ($14,820 million).\n\n' +
          'Edge and Campus Networking delivered $2,190 million (+20.99 percent YoY from $1,810 million, 14.78 percent share), and Sovereign Cloud Systems added $1,390 million (+29.91 percent YoY from $1,070 million, 9.38 percent share).\n\n' +
          'Sovereign Cloud Systems demand stemmed from national supercomputing center interconnects across European and allied Pacific research agencies.\n\n' +
          '| Operating Segment | FY2025 ($M) | FY2024 ($M) | YoY % | Revenue Share % |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| Data Center Compute | 11240 | 6530 | +72.13% | 75.84% |\n' +
          '| Edge and Campus Networking | 2190 | 1810 | +20.99% | 14.78% |\n' +
          '| Sovereign Cloud Systems | 1390 | 1070 | +29.91% | 9.38% |\n\n' +
          'Scope rule: Data Center Compute ($11,240 million) is the largest individual operating segment, whereas consolidated revenue equals the exact three-segment sum ($11,240M + $2,190M + $1,390M = $14,820 million).\n\n' +
          'Data Center Compute adoption accelerated behind 800-gigabit optical transceiver racks, liquid-cooled switch trays, and initial qualification deliveries of next-generation 1.6-terabit optical interconnect modules.',
        tables: Object.freeze([TABLES_BY_ID['tbl-segment-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-P3',
        text:
          '## FY2025 Liquidity, Balance Sheet & Cash Flow Disclosures\n' +
          'Horizon Photonics ended FY2025 with $8,950 million in cash and marketable securities and $1,620 million in long-term debt obligations, resulting in net cash of $7,330 million ($8,950M minus $1,620M, up from $3,530M in FY2024).\n\n' +
          'Operating cash flow rose 61.21 percent to $5,610 million and free cash flow reached $4,790 million in FY2025 after $820 million in capital and test-facility investments.\n\n' +
          'Treasury yields earned $290 million in interest income on short-duration government money-market instruments, offsetting fixed coupon payments comfortably.\n\n' +
          '| Balance Sheet & Cash Flow Item | FY2025 ($M) | FY2024 ($M) | YoY % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Cash and marketable securities | 8950 | 5420 | +65.13% |\n' +
          '| Long-term debt obligations | 1620 | 1890 | -14.29% |\n' +
          '| Operating cash flow | 5610 | 3480 | +61.21% |\n' +
          '| Free cash flow | 4790 | 2960 | +61.82% |\n\n' +
          'Structured Arithmetic Audit: Net cash ($7,330M) is computed directly via deterministic subtraction (`Cash - LongTermDebt`) rather than unconstrained text generation.',
        tables: Object.freeze([TABLES_BY_ID['tbl-balance-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2025-P4',
        text:
          '## FY2025 Risk Summary, Segment Unit Economics & Shareholder Returns\n' +
          'Consolidated gross margin expansion to 72.0 percent in FY2025 reflected stronger 800-gigabit optical mix shift and automated wafer burn-in throughput gains.\n\n' +
          'Stock-based compensation across optical architecture and embedded firmware engineering teams totaled $410 million during FY2025 (2.8 percent of consolidated revenue).\n\n' +
          'Horizon Photonics repurchased $1,120 million of common equity in FY2025 under its authorized buyback program while maintaining $8,950 million cash liquidity.\n\n' +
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
          'Horizon Photonics ships two flagship optical interconnect product families inside Data Center Compute: Co-Packaged Optical Switch Assemblies (CPO-800G) and 1.6-terabit silicon photonics transceivers (SKU-OPT-1600).\n\n' +
          'Exact SKU strings rarely tokenize cleanly inside generic sentence embeddings, making lexical BM25 plus hybrid RRF indispensable for hardware part lookup across multi-year technical disclosures.\n\n' +
          'Foundry Bottlenecks in FY2025: Deliveries of CPO-800G and SKU-OPT-1600 depend on two specialized manufacturing bottlenecks: (1) high-density glass substrate interposer yield at partner wafer foundries, and (2) coherent digital signal processor (DSP) die allocation capped by advanced-packaging cleanroom slots.\n\n' +
          'Partner wafer start reservations increased by 35 percent entering late FY2025 to relieve interposer backlogs on multi-reticle optical switch substrates.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS2025-P2',
        text:
          '## Export Controls and Customer Concentration Risk (FY2025)\n' +
          'Export-licensing rules governing sub-400nm coherent optical DSPs require destination-specific end-use verification for CPO-800G and SKU-OPT-1600 rack deliveries outside Tier-1 jurisdictions.\n\n' +
          'Regulatory review shifts or bonded customs holds can defer recognized shipments across fiscal quarters even when factory acceptance testing has passed.\n\n' +
          'Customer Concentration Risk: Two hyperscale cloud infrastructure buyers accounted for 38 percent of synthetic consolidated FY2025 revenue (22 percent and 16 percent individually), rising sharply from 31 percent combined concentration in FY2024.\n\n' +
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
          'Capital expenditures in FY2025 totaled $740 million (5.0 percent of consolidated revenue), concentrated in automated photonic wafer burn-in testers, cleanroom optical coupling benches, and sovereign assembly lines.\n\n' +
          'SG&A expense remained disciplined at $2,410 million, enabling operating margin to expand from 38.8 percent in FY2024 to 43.3 percent in FY2025.\n\n' +
          'Free cash flow conversion reached 90.2 percent of net income, funding expanded regional spares depots without increasing gross debt principal.\n\n' +
          'Headcount additions stayed tightly weighted toward optical verification engineering and cleanroom test automation.\n\n' +
          'Regional customer-support engineering hubs expanded spare optical module inventory across Europe and Asia-Pacific colocation depots throughout FY2025 to shorten replacement SLAs.\n\n' +
          'Warranty return claims remained under 0.5 percent of shipped transceiver units across all three geographical sales territories during FY2025 following dual-lane optical testing.\n\n' +
          'Long-horizon power and rack cooling allocations inside North American colocation campuses supported multi-year AI fabric expansions without cleanroom installation delays.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'GEO2025-P3',
        text:
          '## Disclosure Boundaries & Unreported Horizon Bounds\n' +
          'Management did not publish audited FY2027 financial guidance, preferred-stock Q4 FY2026 dividend schedules, or Japanese Yen (JPY) denominated earnings targets anywhere in the FY2025 synthetic filings.\n\n' +
          'Forward capital frameworks span rolling 4-quarter equipment commitments only, excluding speculative 24-month bottom-line profit forecasts.\n\n' +
          'Retrieval and synthesis verification suites must refuse unanswerable questions asking for FY2027 figures or foreign-currency earnings not printed in tables.\n\n' +
          'Audit review controls cross-check quarterly capital release authorizations against committed equipment vendor milestone schedules before capital deployment across cleanroom test facilities.\n\n' +
          'Quarterly capital expenditure budget reviews prioritize automated wafer burn-in and optical alignment capacity ahead of discretionary general facility expansion projects.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'GEO2025-P4',
        text:
          '## Working Capital Conversion & Sovereign Deployment Economics (FY2025)\n' +
          'Regional collection terms averaged 38 days sales outstanding in North America versus 51 days across sovereign European research procurement frameworks.\n\n' +
          'Consolidated cash conversion benefited from milestone prepayments attached to multi-quarter optical switch rack commitments spanning North America and Asia-Pacific.\n\n' +
          'Disciplined working capital management preserved zero short-term commercial paper borrowings across all four fiscal quarters of FY2025.\n\n' +
          'Incremental depreciation from cleanroom optical testers remained evenly absorbed through expanding Data Center Compute gross margins.\n\n' +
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
          'Three Months Ended April 27, 2025 (Q1 FY2026 Synthetic Filing — Distinct from 12-month FY2025).\n\n' +
          'In Q1 FY2026, Horizon Photonics posted consolidated quarterly revenue of $4,480 million (+40.88 percent YoY versus $3,180 million in Q1 FY2025).\n\n' +
          'Quarterly Data Center Compute revenue reached $3,560 million (79.46 percent of Q1 revenue, up 47.72 percent from $2,410 million in Q1 FY2025), while Edge and Campus Networking contributed $560 million and Sovereign Cloud Systems delivered $360 million.\n\n' +
          'Sequential shipments across hyperscale fabrics benefited from reduced cleanroom queuing compared with Q4 FY2025 year-end maintenance.\n\n' +
          '| Q1 Segment | Q1 FY2026 ($M) | Q1 FY2025 ($M) | YoY % | Q1 Share % |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| Data Center Compute | 3560 | 2410 | +47.72% | 79.46% |\n' +
          '| Edge and Campus Networking | 560 | 490 | +14.29% | 12.50% |\n' +
          '| Sovereign Cloud Systems | 360 | 280 | +28.57% | 8.04% |\n\n' +
          'Period Warning: Q1 FY2026 ($4,480 million consolidated, $3,560 million Data Center Compute) covers one 3-month quarter and must never be conflated with 12-month FY2025 totals ($14,820 million consolidated, $11,240 million compute).',
        tables: Object.freeze([TABLES_BY_ID['tbl-q1-fy2026']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'Q1FY26-P2',
        text:
          '## Q1 FY2026 Profitability & Cash Position\n' +
          'Q1 FY2026 consolidated gross margin reached 73.4 percent ($3,288 million gross profit) on improved wafer sort yields and automated test binning.\n\n' +
          'R&D investment totaled $510 million for the quarter, operating income reached $2,020 million (45.1 percent operating margin), and quarterly net income reached $1,690 million.\n\n' +
          'Cash and marketable securities rose to $9,520 million at quarter-end while long-term debt declined slightly to $1,580 million ($7,940 million net cash).\n\n' +
          'Diluted quarterly earnings per share rose to $1.34 versus $0.92 in Q1 FY2025.\n\n' +
          'Operating leverage across Q1 FY2026 lifted non-manufacturing EBITDA margin cleanly behind disciplined G&A expense scaling and zero debt issuance.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'Q1FY26-P3',
        text:
          '## Q1 FY2026 Working Capital & Product Ramp Disclosure\n' +
          'Volume shipments of SKU-OPT-1600 began contributing 14 percent of Data Center Compute revenue in Q1 FY2026 following lead hyperscaler qualification closure.\n\n' +
          'Operating cash flow for the three-month period reached $1,540 million against $210 million in capital expenditures, producing $1,330 million in quarterly free cash flow.\n\n' +
          'Inventory turns accelerated to 5.4x annualized run-rate as silicon photonics transceiver trays cleared final burn-in.\n\n' +
          'Quarterly filings contain no Q4 FY2026 preferred-stock dividend declarations or audited FY2027 targets.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'Q1FY26-P4',
        text:
          '## Q1 FY2026 Customer Mix, Backlog & Cleanroom Utilization\n' +
          'Top-three hyperscale infrastructure buyers represented 41 percent of Q1 FY2026 quarterly bookings as cluster expansions shifted cleanly from 800G to 1.6T optical lanes.\n\n' +
          'Fab and optical cleanroom utilization held steady at 91 percent during Q1 FY2026 following scheduled holiday calibration turnarounds completed cleanly in January.\n\n' +
          'Warranty reserve ratios stayed under 0.6 percent of hardware sales thanks to stricter wafer-level optical burn-in screening implemented prior to volume release.\n\n' +
          'Management reiterated that three-month Q1 FY2026 run-rates reflect early-year cluster commissioning and should not be summed blindly with full-year FY2025 ledgers.\n\n' +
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
          'Total long-term debt obligations at FY2025 fiscal year-end stood at $1,620 million across three fixed-rate instruments, down $270 million from $1,890 million in FY2024 through scheduled principal prepayments.\n\n' +
          '| Debt Facility | Principal ($M) | Prior Year ($M) | Coupon % | Maturity Year |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| Senior Notes Series A | 640 | 740 | 4.10% | 2027 |\n' +
          '| Senior Notes Series B | 580 | 650 | 4.45% | 2029 |\n' +
          '| Cleanroom Term Facility | 400 | 500 | 5.20% | 2028 |\n\n' +
          'Weighted average coupon across the $1,620 million debt stack measured 4.50 percent, with Senior Notes Series A ($640 million) representing 39.51 percent of total debt.\n\n' +
          'Senior Notes Series B ($580 million due 2029) and the Cleanroom Term Facility ($400 million due 2028) carry zero call penalties past 2026.',
        tables: Object.freeze([TABLES_BY_ID['tbl-debt-schedule']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'DEBT2025-P2',
        text:
          '## Interest Covenants & Revolving Credit Liquidity (FY2025)\n' +
          'Revolving credit covenants require net cash to remain above zero and interest coverage to exceed 8.0x operating income; Horizon Photonics closed FY2025 at 98x interest coverage with $7,330 million net cash.\n\n' +
          'Unfunded revolving liquidity commitments added $750 million in undrawn investment-grade credit capacity maturing in FY2029 across four banking syndicates.\n\n' +
          'Semi-annual interest disbursements remained fixed-rate without floating SOFR exposure across any long-term note tranche.\n\n' +
          'Prepayment flexibility allows Horizon Photonics to retire Cleanroom Term Facility balances early without triggering make-whole yield penalties after mid-2026.\n\n' +
          'Cross-currency working capital lines provide instantaneous settlement liquidity in USD, EUR, and GBP while keeping unhedged foreign balance-sheet translation variance minimal.\n\n' +
          'Annual covenant compliance certificates filed with lending syndicates confirmed zero event-of-default waivers or debt-ratio amendments across all four FY2025 quarters.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'DEBT2025-P3',
        text:
          '## Foreign-Exchange Billing Mix & Hedging Guardrail (FY2025)\n' +
          'Currency Exposure: 94 percent of FY2025 consolidated billings settled in USD ($13,931 million) directly matching domestic foundry contracts.\n\n' +
          'The remaining 6 percent ($889 million) settled in EUR and GBP under rolling 90-day forward currency collars covering sovereign European research builds.\n\n' +
          'Zero percent settled in Japanese Yen (JPY), and management issued zero Yen-denominated profit targets in any FY2025 disclosure.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'DEBT2025-P4',
        text:
          '## Scheduled Principal Amortization & Investment-Grade Rating Profile (FY2025)\n' +
          'No scheduled bond maturity falls due before FY2027, giving treasury operations multi-year cash allocation flexibility across wafer reservations and cleanroom expansion.\n\n' +
          'Interest income earned on $8,950 million of cash and short-term Treasury securities exceeded gross interest expense on the $1,620 million debt stack throughout FY2025.\n\n' +
          'Treasury policy limits counterparty money-market concentration to A-1/P-1 sovereign and short-duration U.S. government obligations under daily mark-to-market oversight.\n\n' +
          'Leverage metrics closed FY2025 at 0.25x gross debt to operating income, maintaining investment-grade covenant headroom across all reporting periods.\n\n' +
          'Treasury derivative disclosures confirm zero speculative currency positions outside 90-day forecasted EUR and GBP billing settlements.',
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
          'Heterogeneous Ray Data Pipelines stream elastic CPU parsing actors into stateful GPU embedding actors, saving Parquet checkpoints before idempotent bulk vector-DB ingestion so transient DB errors never waste GPU hours.\n\n' +
          'Serving TTFT Optimization combines vLLM automatic prefix caching, static-before-dynamic prompt ordering, Ray Serve `PrefixCacheAffinityRouter`, FP8 quantization, and 2-4 token n-gram speculative decoding.\n\n' +
          'Multi-Level Caching layers an Embedding Cache, Semantic Cache (`cos > 0.95` — always include fiscal years such as 2024 vs 2025 in cache keys!), and Generation Cache with CMS webhook purges.\n\n' +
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
          'Balanced RAG cluster sizing matches each stage to its compute bottleneck: CPU workers execute PDF decoding, OCR layout parsing, table serialization, and chunking (3-4 CPU workers per stateful GPU embedding actor prevents GPU idle stalls).\n\n' +
          'On a 24 GB GPU + DDR5 host serving 1,500-2,048 token RAG prompts at 25 QPS, combining FP8 quantization (45 percent KV-cache memory saving vs FP16), stateful `PrefixCacheAffinityRouter` at 75 percent prefix hit rate, and 20 percent semantic bypass cuts Time To First Token (TTFT) from 680 ms down to 180 ms.\n\n' +
          '| Serving Configuration | Precision | Prefix Hit % | TTFT (ms) | KV Saving % |\n' +
          '| --- | --- | ---: | ---: | ---: |\n' +
          '| Baseline Stateless | FP16 | 0% | 680 | 0% |\n' +
          '| Prefix Cache Only | FP16 | 75% | 290 | 0% |\n' +
          '| FP8 + Prefix Router + Spec | FP8 | 75% | 180 | 45% |\n\n' +
          'Prefix affinity routing eliminates redundant KV recomputation across replicas when concurrent analysts inspect shared FY2025 filings.\n\n' +
          'PagedAttention blocks share system-prompt and corpus-evidence prefixes cleanly across concurrent analyst WebSockets without copying memory.',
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
          'Semantic caching matches new user queries against stored embeddings when cosine similarity exceeds 0.95.\n\n' +
          'However, queries differing only by a single qualifier—such as "FY2024 Data Center revenue" versus "FY2025 Data Center revenue"—exceed 0.97 embedding similarity while demanding completely different answers.\n\n' +
          'Mandatory Qualifier Rule: Any semantic cache key MUST include extracted fiscal periods, region filters, and RBAC tenant scope hashes, OR bypass semantic cache completely when temporal qualifiers differ.\n\n' +
          'High semantic cache thresholds never compensate for mismatched fiscal period metadata or outdated document revisions.',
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
          'Horizon Photonics deployed $740 million of capital expenditures across cleanroom metrology, optical test capacity, and regional sovereign spares depots during FY2025 (up from $520 million in FY2024).\n\n' +
          '| Capital Allocation Program | FY2025 ($M) | FY2024 ($M) | Capex Share % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Optical Lithography Testers | 310 | 210 | 41.89% |\n' +
          '| Cleanroom Optical Benches | 220 | 160 | 29.73% |\n' +
          '| Sovereign Spares Depots | 140 | 95 | 18.92% |\n' +
          '| Reliability Burn-In Ovens | 70 | 55 | 9.46% |\n\n' +
          'Optical Lithography Testers absorbed $310 million (41.89 percent of FY2025 capex) to expand automated wafer-level waveguide alignment throughput ahead of hyperscale builds.\n\n' +
          'Cleanroom Optical Benches ($220 million, 29.73 percent) and Sovereign Spares Depots ($140 million, 18.92 percent) scaled assembly capacity while keeping Reliability Burn-In Ovens disciplined at $70 million.\n\n' +
          'Consolidated capital allocation ratios prioritized automated alignment throughput across existing Taiwan and Singapore cleanrooms over brick-and-mortar shell construction during FY2025.\n\n' +
          'Scheduled equipment installation milestones kept incremental manufacturing wafer-sort turnaround under ten business days during Q4 FY2025 optical switch volume acceleration runs.\n\n' +
          'Long-horizon tooling leases remained zero across cleanroom optical bench builds, reflecting conservative balance-sheet asset ownership directly backed by internal operating cash generation.',
        tables: Object.freeze([TABLES_BY_ID['tbl-capex-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'CAPEX25-P2',
        text:
          '## Committed Backlog Conversion & Multi-Quarter Prepayments (FY2025)\n' +
          'Committed non-cancellable optical interconnect backlog exiting FY2025 totaled $3,980 million across Tier-1 cloud operators and sovereign research campuses, up 61 percent year over year.\n\n' +
          'Long-term wafer foundry capacity prepayments stood at $490 million at FY2025 fiscal close, reserving epitaxy laser dies and glass substrate capacity across partner cleanrooms.\n\n' +
          'Backlog conversion models schedule 72 percent of closing commitments for physical factory release inside the following twelve calendar months.\n\n' +
          'Prepayment amortization reduces per-unit Data Center Compute wafer costs proportionally as committed volume thresholds clear monthly audit milestones.\n\n' +
          'Contractual backlog covenants enforce quarterly take-or-pay cancellation fees protecting booked wafer substrate inventory against sudden customer hyperscale delivery deferrals.\n\n' +
          'Sovereign research customers increased multi-year spare transceiver commitments by 44 percent during late FY2025 as national GPU centers locked in optical delivery windows.\n\n' +
          '### Rolling 12-Month Factory Conversion Reconciliation\n' +
          'Financial controllers compare scheduled cleanroom substrate lot releases weekly against committed non-cancellable purchase order schedules.\n\n' +
          '### Regional Consignment Spares Replacement Compliance\n' +
          'Forward-deployed optical transceiver spares stored inside European and Asian colocation cages ensure hardware replacements clear contractual latency windows.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'CAPEX25-P3',
        text:
          '## Automated Asset Depreciation & Free Cash Generation Discipline\n' +
          'Cleanroom test equipment depreciates straight-line over five-year useful asset lives, totaling $285 million in FY2025 cost-of-revenue depreciation charges.\n\n' +
          'Even after funding $740 million of capital intensity, Horizon Photonics expanded free cash flow margin while keeping total gross balance-sheet debt at $1,620 million.\n\n' +
          'Test floor utilization averaged 92 percent across calibrated automated coupling cells, avoiding idle depreciation drag on gross margins.\n\n' +
          'Spare parts consigned to European and Pacific regional colocation hubs cut customer cluster downtime under contractual four-hour SLA replacement tiers.\n\n' +
          'Fixed-asset verification teams execute semi-annual physical serial audits confirming cleanroom burn-in rack placements match ERP asset depreciation ledgers.\n\n' +
          'Accelerated tax depreciation incentives across sovereign packaging lines partially offset incremental cash tax outflows generated by record FY2025 operating profits.\n\n' +
          '### Five-Year Straight-Line Optical Bench Depreciation\n' +
          'Tracking calibrated utilization ratios above ninety percent confirms automated cleanroom coupling lines absorb capital depreciation schedules smoothly.\n\n' +
          '### Dual-Treasury Capital Milestone Disbursements\n' +
          'Requiring signed optical test-cell acceptance certificates alongside treasury sign-off prevents premature capital wires across foundry build schedules.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'CAPEX25-P4',
        text:
          '## Foundry Cleanroom Milestone Sign-Off & Audit Controls (FY2025)\n' +
          'Capital release gates compel dual sign-off from cleanroom manufacturing engineering and corporate treasury prior to wiring equipment milestone disbursements.\n\n' +
          'Every installed Optical Lithography Tester undergoes certified sub-micron thermal drift verification before depreciation begins on financial statements.\n\n' +
          'FY2025 capex disclosures reconcile cleanly against the $740 million consolidated cash flow statement investing line without off-balance-sheet leases.\n\n' +
          'Management keeps capital horizon guidance scoped strictly to committed rolling four-quarter cleanroom outlays.\n\n' +
          'Treasury capital budgeting enforces strict ROI payback horizons under 24 months for incremental test handlers across both CPO-800G and 1.6-terabit optical packaging lines.\n\n' +
          'Quarterly board audit packets trace every $10 million cleanroom expenditure tranche directly to verified supplier factory acceptance certificates.\n\n' +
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
          '# FY2024 to FY2025 Consolidated Gross Margin Basis-Point Bridge\n' +
          'Consolidated GAAP gross margin expanded 500 basis points from 66.40% in FY2024 to 71.40% in FY2025, driven primarily by Co-Packaged 800G Silicon Mix (+340 bps) and InP Wafer Epitaxy Yield Improvement (+190 bps).\n\n' +
          '| Margin Bridge Driver | Impact (bps) | Cumulative GM % | Primary Cost Center |\n' +
          '| --- | ---: | ---: | --- |\n' +
          '| FY2024 Baseline Gross Margin | 6640 | 66.40% | Baseline |\n' +
          '| Co-Packaged 800G Silicon Mix | +340 | 69.80% | Data Center Fab |\n' +
          '| InP Wafer Epitaxy Yield Improvement | +190 | 71.70% | Cleanroom Line 3 |\n' +
          '| Cleanroom Depreciation Step-Up | -115 | 71.20% | Test Equipment |\n' +
          '| Sovereign Assembly Tariffs | -45 | 70.75% | Customs Reserve |\n\n' +
          'Cleanroom depreciation stepped up by -115 bps as metrology racks entered service in Q2 FY2025, partially offset by +65 bps of substrate freight consolidation.',
        tables: Object.freeze([TABLES_BY_ID['tbl-margin-bridge-fy2025']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FIN-GMB-P2',
        text:
          '## Overhead Absorption & Fab Scrap Control\n' +
          'Cleanroom Line 3 increased usable laser die per indium phosphide wafer from 74.2% in FY2024 to 86.1% across FY2025 production lots, capturing 190 basis points of margin uplift.\n\n' +
          'Higher optical binning yields trimmed rework labor hours per shipment lot and lowered variable resin scrap expenses across domestic and European cleanroom sites.\n\n' +
          'Test socket wear rates improved 18% after thermal chuck redesigns, reducing consumables variance per tested module cleanly within budgeted manufacturing overhead bands.\n\n' +
          'Cleanroom wafer cassette tracking logs every die-sort bin transition inside immutable ERP work-order ledgers linked to physical lot barcodes.\n\n' +
          'Reconciling overhead absorption across multiple cleanroom lines isolates fixed depreciation charges from variable packaging chemical consumption per shipped unit.\n\n' +
          'Supervisory engineering reviews audit scrape-recovery yields weekly to verify margin basis-point gains trace cleanly back to hardware yield telemetry.\n\n' +
          'Precision wafer-probe voltage binning isolates high-speed 224G PAM4 optical lanes before substrate ball-grid-array attachment locks die onto organic interposers.\n\n' +
          'Cleanroom environmental particle counters gate sub-micron alignment benches automatically whenever differential HEPA pressure slips below ISO Class 4 thresholds.\n\n' +
          'Standard cost accounting rolls quarterly precious-metal scrap credits directly into packaging variance accounts using weighted FIFO inventory valuation.\n\n' +
          'Capital depreciation models schedule 60-month straight-line write-downs across automated burn-in chambers and deterministic bit-error-rate test racks.\n\n' +
          '### Epitaxy Lot Reconciliation & Yield Variance Controls\n' +
          'Automated metrology benches log wafer bow, lattice strain, and active laser threshold current across every boule slice before cleaving optical waveguides. Statistical outlier lots trigger quarantined optical burn-in sampling while engineering teams isolate chamber gas flow drift across epitaxy reactors cleanly.\n\n' +
          '### Cleanroom Scrap Credit & Absorption Reconciliations\n' +
          'Weighted FIFO ERP scrap credits reconcile physical precious-metal reclamation receipts against budgeted submount rework rates across every fiscal close without co-mingling non-recurring tooling write-offs.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FIN-GMB-P3',
        text:
          '## Tariff Reserve & Logistics Optimization\n' +
          'Sovereign customs reserve accruals reduced gross margin by 45 basis points during second-half shipments as bonded assembly transit routes shifted toward direct air charter corridors.\n\n' +
          'Consolidated regional warehousing eliminated duplicate cold-chain re-inspections and contributed 65 basis points of inbound substrate freight savings during FY2025.\n\n' +
          'Finance reconciles every manufacturing cost variance ledger against physical ERP bill-of-material lot receipts on a locked fiscal cutoff calendar.\n\n' +
          'Bonded corridor transit telemetry tracks customs hold duration across regional hubs so tariff accrual estimates match actual commercial invoice clearing dates.\n\n' +
          'Long-horizon ocean freight hedges dampen seasonal spot-rate swings on passive aluminum optical housing deliveries entering regional assembly centers.\n\n' +
          'Treasury controllers segregate duty-drawback recoverables from quarterly GAAP gross margin schedules until foreign export verification closes.\n\n' +
          'Air-charter slot hedging reserves priority temperature-controlled pallet capacity across peak hyperscale quarter-end shipment waves.\n\n' +
          'Inbound ceramic ferrule suppliers certify lot optical flatness interference maps electronically before bonded warehouse gates release payment triggers.\n\n' +
          'Customs tariff audits verify harmonized schedule codes across coherent digital signal processors versus passive fiber patch cords cleanly.\n\n' +
          '### Customs Harmonized Coding & Bonded Freight Settlement\n' +
          'Cross-border customs filings segregate high-speed coherent DSP modules from passive stainless-steel bulkhead optics cleanly so tariff reserve accruals reflect exact port inspection rates per quarterly shipping manifest. Reconciling bonded warehouse clearing timestamps prevents duplicate accrued customs reserve entries across quarter cutoffs.\n\n' +
          '### Forward Logistic Capacity Reservation Ledger\n' +
          'Cold-chain air freight slot allocations lock temperature stability within two degrees Celsius across peak quarter-end cloud cluster handoffs while capping emergency courier expedite surcharges. Weekly finance audits match contracted pallet slot utilization against physical charter departure receipts.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FIN-GMB-P4',
        text:
          '## Margin Variance Audit Controls\n' +
          'Quarterly warranty reserve accruals remained bounded at +30 bps net reversal due to lower early-life transceiver field replacement claims.\n\n' +
          'Gross margin bridge reconciliations explicitly keep FY2024 baseline figures isolated from FY2025 drivers to prevent cross-period numerator distortion in automated table retrieval.\n\n' +
          'Internal financial reporting policies mandate dual-sign-off on any cumulative basis-point bridge restatement affecting product-mix or depreciation buckets.\n\n' +
          'Structured reporting tables pin exact unit identifiers (basis points vs percentage margin) alongside column headers so deterministic SQL tools compute exact deltas without rounding drift.\n\n' +
          '### Isolating Mix Gains From Process Depreciation\n' +
          'Maintaining distinct basis-point waterfall lines guarantees analyst automation never confuses recurring silicon mix tailwinds with temporary depreciation adjustments.\n\n' +
          '### Automated Reconciliation Against Cost-of-Revenue Ledgers\n' +
          'Batch close validation runs sum individual basis-point bridge contributors cleanly back to headline GAAP margin expansion within 1 bp tolerance.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'fin-q4-fy2025-backlog',
    title: 'Horizon Photonics — FY2025 Remaining Performance Obligation (RPO) & Backlog',
    collection: 'financial',
    fiscalPeriod: 'FY2025',
    docType: 'synthetic-backlog-disclosure',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'FIN-RPO-P1',
        text:
          '# Remaining Performance Obligation (RPO) & Shipped Backlog Progression\n' +
          'Remaining Performance Obligation (RPO) ended Q4 FY2025 at $6,420 million, up from $4,280 million at Q1 FY2025, with quarterly cancellation rates declining from 0.4% to 0.2%.\n\n' +
          '| Quarter Horizon | Booked Backlog ($M) | Recognized ($M) | Cancellation % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Q1 FY2025 Ending | 4280 | 2910 | 0.4% |\n' +
          '| Q2 FY2025 Ending | 4890 | 3340 | 0.3% |\n' +
          '| Q3 FY2025 Ending | 5640 | 3980 | 0.2% |\n' +
          '| Q4 FY2025 Ending | 6420 | 4590 | 0.2% |\n\n' +
          'Sovereign Optics Pool multi-year frame commitments represented $1,150 million of ending backlog with zero scheduled cancellations.',
        tables: Object.freeze([TABLES_BY_ID['tbl-backlog-quarterly']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FIN-RPO-P2',
        text:
          '## Recognition Timing & Customer Deposit Schedules\n' +
          'Approximately 71.5% of ending Q4 FY2025 RPO converts into recognized shipments within twelve months, while long-lead cleanroom test spares amortize over 24 to 36 months.\n\n' +
          'Customer capacity deposits sit within deferred liabilities until factory acceptance sign-off transfers control cleanly under revenue recognition policy.\n\n' +
          'Recognition cutoff controls verify signed shipping bills of lading and optical calibration certificates before releasing quarterly revenue entries from RPO buckets.\n\n' +
          'Multi-year spares tranche obligations carry explicit calendar delivery windows mapped across quarterly service fulfillment schedules.\n\n' +
          'Deferred warranty contract balances recognize ratably across 36-month field-replacement SLA coverage terms after customer hardware commission sign-off.\n\n' +
          'Enterprise billing ledgers match shipped chassis serial barcodes directly against milestone acceptance receipts inside Oracle ERP sub-ledgers.\n\n' +
          'Quarterly revenue assurance auditors sample top-twenty shipments to confirm contract terms carry zero unapproved side-letter price protection clauses.\n\n' +
          '### Multi-Quarter Performance Obligation Release Schedule\n' +
          'Factory witness inspection packets verify loopback receiver sensitivity and bit-error-rate margins prior to converting customer deposits from balance-sheet deferred liabilities into recognized quarter shipments.\n\n' +
          '### Contract Modification & Swap Allocation Accounting\n' +
          'Schedule pull-forward addenda require reciprocal treasury credit reviews and formal ERP amendment versioning before pulling committed silicon wafer capacity ahead of prior baseline customer slots.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FIN-RPO-P3',
        text:
          '## Tranche Breakdown & Delivery Covenants\n' +
          'Non-cancellable multi-year spares agreements reached $980 million backed by minimum quarterly draw-down covenants and standby letters of credit.\n\n' +
          'Regional enterprise campus switch commitments accounted for $740 million of scheduled backlog across distribution partners.\n\n' +
          'Letters of credit backing multi-year Sovereign Optics Pool schedules require annual collateral review by treasury risk committees.\n\n' +
          'Distributor sell-through telemetry reconciles hub inventory drawdowns separately from factory-direct hyperscale cluster build deliveries.\n\n' +
          '### Distributor Inventory Audit & Sell-Through Visibility\n' +
          'Channel portal telemetry matches downstream campus reseller activation keys with quarterly warehouse replenishment deliveries to enforce strict sell-through rather than channel-stuffing revenue cutoffs.\n\n' +
          '### Sovereign Optics Standby Reserve Tranches\n' +
          'Long-horizon sovereign optics pools maintain pre-tested warm spares inside bonded regional vaults under multi-year availability covenants backed by quarterly standby service billings.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FIN-RPO-P4',
        text:
          '## Backlog Quality & De-Booking Guardrails\n' +
          'Every quarterly RPO ledger separates signed binding purchase orders from conditional framework letters of intent so retrieval queries never confuse pipeline interest with contracted backlog.\n\n' +
          'Canceled slots require formal officer write-off before quarter close and appear directly in backlog variance schedules.\n\n' +
          'Historical quarter comparisons across Q1 through Q4 FY2025 track backlog conversion velocity without mixing tentative uncontracted forecasts into recognized receipts.\n\n' +
          'Automated audit assertions compare cumulative booked backlog changes against shipped revenue totals every fiscal period close.\n\n' +
          'Rescheduling requests exceeding ninety days shift orders cleanly out of current-year RPO buckets into long-term deferred commitments.\n\n' +
          'Customer credit limit utilization reviews run automatically prior to allocating constrained 800G cleanroom assembly bays.\n\n' +
          'Backlog waterfall footnotes keep currency translation impacts isolated in constant-dollar USD millions so quarter comparisons never blur FX noise.',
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
          '# FY2025 Research & Development Engineering Programs\n' +
          'Research and development outlays totaled $1,420 million in FY2025, allocating $610 million to co-packaged silicon photonics mask sets, $440 million to coherent DSP firmware, and $370 million to reliability qualification labs.\n\n' +
          'Reticle mask sets reaching tape-out freeze amortize ratably over 36 months across shipped wafer volume rather than immediate expensing upon delivery.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FIN-RD-P2',
        text:
          '## Firmware Validation & Cryogenic Reliability Labs\n' +
          'Coherent DSP error-correction firmware teams automated bit-error-rate sweeps over simulated 120 km fiber spans using hardware-in-the-loop emulators.\n\n' +
          'Third-party compliance chambers validate optical thermal cycling stability from minus 40 to plus 85 degrees Celsius prior to volume qualification.\n\n' +
          'DSP link simulation traces verify chromatic dispersion tolerance and FEC overhead budgets under worst-case multi-vendor fiber plant impairments.\n\n' +
          'Engineering reliability reports catalog mean-time-between-failure distributions across accelerated aging burn-in racks before tape-out sign-off.\n\n' +
          'Automated electro-optical eye-diagram regression testers archive Eye-Width and TDECQ pass margins across every silicon stepping revision.\n\n' +
          'Cryogenic chamber telemetry streams vibration and laser wavelength drift metrics to automated anomaly detectors during thousand-hour soak windows.\n\n' +
          'Firmware continuous integration enforces deterministic static analysis across low-level DSP equalization register configuration tables.\n\n' +
          '### Automated Chromatic Dispersion & Link Margin Regression\n' +
          'Hardware-in-the-loop optical benches inject calibrated polarization-mode dispersion across 120 km fiber spools every nightly firmware build to catch numerical equalization overflow before silicon tape-out.\n\n' +
          '### Mask Reticle Engineering Change Control\n' +
          'Formal lithography mask revision sign-offs tie serialized GDSII checksums cleanly to capitalized reticle depreciation schedules across multi-year optical wafer ramps.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FIN-RD-P3',
        text:
          '## Capitalized Engineering Software & Test Infrastructure\n' +
          'Internal factory-calibration control suites totaling $88 million met capitalization milestones after architectural feasibility sign-off.\n\n' +
          'Routine production test fixture calibration remains classified as period manufacturing engineering support without balance-sheet deferral.\n\n' +
          'Amortization schedules map capitalized mask sets across exact shipped wafer production runs, reviewing residual useful life quarterly.\n\n' +
          'Internal software engineering ledgers separate new-architecture firmware prototypes from ongoing production defect-triage tickets cleanly.\n\n' +
          'Reticle mask depreciation schedules align amortization tranches directly with projected 300 mm silicon wafer tape-out useful volumes.\n\n' +
          'Third-party certification laboratory fees accrue cleanly by milestone test batch upon issuance of Telcordia optical compliance dossiers.\n\n' +
          'Lab equipment spare laser sources capitalize under machinery accounts once installation calibration meets factory tolerance bands.\n\n' +
          '### Cleanroom Lab Depreciation & Process Tax Credits\n' +
          'Sub-micron probe stations and tunable external-cavity laser racks depreciate strictly along linear capital schedules separate from variable chemical process R&D tax credit filings.\n\n' +
          '### Inter-Segment Engineering Transfer Pricing\n' +
          'Shared coherent transceiver IP libraries allocate engineering hours transparently across Data Center Compute and Sovereign Optics business units using auditable engineering timecard ledgers.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FIN-RD-P4',
        text:
          '## Tax Credit Offsets & Patent Escrow\n' +
          'Domestic cleanroom process research credits reduced statutory income tax provision by $94 million during FY2025.\n\n' +
          'Cross-licensing patent escrows remain segregated cleanly from recurring hardware royalty receipts.\n\n' +
          'Statutory tax credit filings document cleanroom process chemistry milestones with timestamped laboratory validation notebooks.\n\n' +
          'Research allocation disclosures align product family expense totals identically across segment footnotes and R&D functional line items.',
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
          'Entering FY2026, Horizon Photonics executed $920 million in refundable wafer capacity reservations securing dedicated 300 mm silicon photonics lithography windows through calendar 2027.\n\n' +
          'Shortfall take-or-pay penalty exposure caps strictly at 8.5 percent of undrawn quarterly wafer lots if cluster ramp schedules shift.',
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
          '## Financial Statement Presentation Distinction\n' +
          'Capacity prepayments classify under non-current supply assets when wafer delivery windows extend beyond twelve fiscal months.\n\n' +
          'Note that FY2026 supply contracts cover wafer reservations only and do not establish audited FY2027 consolidated net income guidance.\n\n' +
          'Prepayment roll-forward schedules track cumulative draws against minimum quarterly volume commitments cleanly across balance-sheet footnotes.\n\n' +
          'Refusal gates rely on explicit contractual boundaries so supply reservations are never extrapolated into unauthorized forward revenue guidance.\n\n' +
          'Balance-sheet disclosures separate refundable supplier capacity deposits from non-refundable tooling design fees cleanly.\n\n' +
          'Working capital reviews track inventory turns across finished optical modules versus strategic raw indium phosphide wafer stockpiles.\n\n' +
          'Long-term purchase obligation maturity tables bucket cash commitments across twelve-month fiscal bands through FY2028.\n\n' +
          '### Shortfall Penalty Bounds & Capacity Utilization Telemetry\n' +
          'Contracted take-or-pay exposure floors cap maximum quarterly undrawn capacity penalties at 8.5 percent while preserving priority cleanroom lithography rescheduling rights.\n\n' +
          '### Separation of Supply Commitments from Revenue Forecasts\n' +
          'Accounting reviewers verify that capacity prepayments under non-current supply assets never leak into unsubstantiated forward income guidance claims inside RAG retrieval stores.',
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
          'Strict provenance spans continue referencing raw source UTF-16 byte offsets rather than counting synthetic header prefix characters.\n\n' +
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
    title: 'Agent Continue v5.9.1 — 6-Layer L1–L6 Bridge & Bounded Self-Test',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-AC-P1',
        text:
          '# Agent Continue v5.9.1: L1–L6 Health Matrix & Bounded /ext/self-test\n' +
          'Agent Continue connects browser MV3 automation across ChatGPT, OpenAI Your Dot (ChatGPT\'s cloud desktop agent), Gemini, and Claude to a loopback Windows host exposing 18 core PowerShell/file/PTY/SSH tools plus 8 toggleable Computer Use UIA tools (26 total).\n\n' +
          'Additive L1–L6 status diagnostics separate browser extension permissions (L1), Task Scheduler bridge state (L2), persistent Cloudflare Workers or OpenAI Tunnel relays (L3), OAuth/pairing tokens (L4), 26-tool MCP execution (L5), and Kill Switch/revocation gates (L6).',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-AC-P2',
        text:
          '## Bounded <5s Loopback Self-Test & Targeted Reboot Recovery\n' +
          'One-click POST /ext/self-test validates 401 unauth denial, live echo + windows_status MCP execution, 404 unknown session ID rejection, public endpoint probe, revoked-token denial, and 423 BRIDGE_PAUSED lock checks within five seconds.\n\n' +
          'Targeted reboot probes distinguish readyz 200 paired-token 401 (re-pair only) from tunnel drops and Task Scheduler stalls before recommending reinstalls.\n\n' +
          'Concurrent loopback port checks across 39140..39150 complete under 450 ms so Connect Hub paints exact L1–L6 layer health pills instead of vague offline badges.\n\n' +
          'Revoking tokens cascades cleanly across linked refresh families in OAuth 2.1 DCR storage.\n\n' +
          'Stateless MCP compatibility preserves seamless handoffs while rejecting unknown non-empty Mcp-Session-Id headers with deterministic HTTP 404 errors.\n\n' +
          'Watchdog scheduled tasks recover local loopback bindings cleanly across Windows logon sessions without demanding interactive UAC elevation prompts.\n\n' +
          'OAuth 2.1 Dynamic Client Registration enforces strict client count bounds and per-minute rate limits against loopback registration floods.\n\n' +
          'Redacted JSONL execution audit trails log every tool call principal, bounded timing receipt, and denied file-path boundary check safely.\n\n' +
          '### Layer Isolation Between Local Bridge Daemon & Workers Relay\n' +
          'Separating L2 Task Scheduler bridge readiness probes from L3 Cloudflare Workers OAuth 2.1 transport and L4 pairing checks lets operators repair single broken links without wiping local device secrets.\n\n' +
          '### Constrained Consent & Tool Surface Boundaries\n' +
          'Keeping 18 core headless shell/file/PTY/SSH tools strictly separated from 8 unlock-required UI Automation Computer Use tools guarantees safe headless operation even when display sessions lock.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-AC-P3',
        text:
          '## Paired-Button Gemini Consent Guard & Fake-IP Diagnosis\n' +
          'Content script consent matching enforces visible paired Deny + Allow siblings on gem-banner and remy-confirmation-card surfaces alongside highRiskActionOptionPattern deny precedence.\n\n' +
          'Defaulting remote transport to persistent Cloudflare Workers OAuth 2.1 relays eliminates ephemeral reboot URL churn while flagging TUN proxy Fake-IP DNS interception.\n\n' +
          'Both HTTP relay handlers and OpenAI Tunnel stdio dispatch route cleanly through the unified mcp-security.mjs policy and Kill Switch guard.\n\n' +
          'When PAUSED === true, tool invocations fail closed immediately with HTTP 423 BRIDGE_PAUSED without leaking secrets or partially executing commands.\n\n' +
          'Computer Use UIA tools remain explicitly toggleable separate from the 18 core headless PowerShell, file, PTY, and OpenSSH tools.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-AC-P4',
        text:
          '## DPAPI Credential Isolation & SSH Agent Forwarding\n' +
          'All bridge credentials reside protected under Windows DPAPI ProtectedData locally with zero plaintext keys persisted inside Chrome extension storage.\n\n' +
          'Private Linux GPU nodes stay strictly off public ports, reached cleanly over Windows OpenSSH ssh-agent forwarding and ~/.ssh/config jump aliases.\n\n' +
          '### Dual-Transport Health Checks & Auto-Reconnection\n' +
          'Separate local tunnel and cloud relay heartbeats run independently so a sleeping edge workstation recovers automatically once local daemons resume. Exponential backoff timers include jitter bounds so reconnecting workers never flood authentication gateways simultaneously.\n\n' +
          '### Bounded JSON Schema Input & Output Telemetry\n' +
          'Strict MCP payload limits reject runaway command outputs and protect UI extension popups from unbounded stream buffers. Truncated terminal tails record exact byte offsets cleanly so operators inspect remaining remote logs interactively on demand.\n\n' +
          '### Isolated Layer L1–L6 Fault Attribution\n' +
          'Separating extension runtime checks from local HTTP health probes pinpoints broken host bridges versus expired OAuth sessions instantaneously during live triage sessions.\n\n' +
          '### Read-Only Preflight Confirmation Before State Mutations\n' +
          'Verification tools execute read-only environment probes ahead of mutating workspace files so partially broken remote SSH tunnels never strand incomplete edits.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-weflow-rbac-rag',
    title: 'WeFlow-Harness — 4-Tier SQLite RBAC Hybrid RAG & RoleToolPruner',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-WF-P1',
        text:
          '# WeFlow-Harness: SQL-Level 4-Tier RBAC Hybrid Retrieval & Tool Pruning\n' +
          'WeFlow-Harness enforces 4-tier SQLite RBAC via ALLOWED_DOMAINS_BY_ROLE (`client`, `welcoming`, `sales`, `dev`) across Allowed Domains and Allowed MCP Tools.\n\n' +
          'Rather than filtering search hits after vector scoring—which leaks restricted existence via rank gaps—WeFlow injects ALLOWED_DOMAINS_BY_ROLE directly into SQLite FTS5 WHERE clauses before BM25 and dense RRF fusion.\n\n' +
          'Each tier strictly bounds visibility: `client` accesses 1 Allowed Domain and 6 Allowed MCP Tools; `welcoming` accesses 2 domains and 11 tools; `sales` accesses 3 domains and 19 tools; `dev` accesses 4 domains and 34 Allowed MCP Tools.\n\n' +
          '| Role Tier | Allowed Domains | Allowed MCP Tools | Provenance Ceiling |\n' +
          '| --- | ---: | ---: | --- |\n' +
          '| client | 1 | 6 | public_client |\n' +
          '| welcoming | 2 | 11 | welcoming_showcase |\n' +
          '| sales | 3 | 19 | private_company |\n' +
          '| dev | 4 | 34 | internal_dev |',
        tables: Object.freeze([TABLES_BY_ID['tbl-weflow-rbac-tiers']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-WF-P2',
        text:
          '## Monotonic Provenance Rank & Lossless Context Ledger\n' +
          'PROVENANCE_RANK strictly orders ai_candidate (1) < verified_system (2) < user_fact (3), ensuring lower-trust unverified drafts can never overwrite explicit human-confirmed user facts.\n\n' +
          'Symmetric two-way inbound and outbound scope allowlists keep private personal chats structurally decoupled from enterprise workspaces.\n\n' +
          'SQLite WAL journaling pairs deterministic FTS5 lexical matching with serialized provenance rank tags.\n\n' +
          'Calibrated 0-token abstention halts generation immediately whenever eligible role-filtered rows fall empty, refusing cross-domain leakage cleanly.\n\n' +
          'Role context envelopes carry immutable session signatures verified before every storage read.\n\n' +
          '### Pre-Fusion Role Partitioning in FTS5 Queries\n' +
          'Filtering candidate documents inside SQLite index scans guarantees disallowed internal notes never enter RRF rank normalization pools. Executing authorization inside the physical storage index prevents side-channel rank inference attacks across tenant boundaries completely.\n\n' +
          '### Deterministic Session Capability Masking\n' +
          'Synchronizing role capability tokens across retrieval views and MCP tool execution ensures unprivileged workers receive matching scope constraints consistently end-to-end.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-WF-P3',
        text:
          '## RoleToolPruner & Zero-Import Edge Adapters\n' +
          'RoleToolPruner strips write-capable MCP tools outside a worker role before JSON-RPC serialization, exposing 11 WEFLOW_PURE_READ_TOOLS cleanly for auditors.\n\n' +
          'PEP 562 lazy module resolution keeps edge adapter cold imports below 85 modules across Windows and Linux CI matrices.\n\n' +
          '### Read-Only Audit Tool Surface Enforcement\n' +
          'Disabling state-mutating tool descriptors before capability negotiation guarantees auditor roles cannot accidentally invoke write commands.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-WF-P4',
        text:
          '## AST Cross-File Merge Gates & Parity Lab\n' +
          'Concurrent worker edits pass deterministic AST symbol import validation before branch integration.\n\n' +
          'A standalone zero-dependency ES module browser showcase mirrors every RBAC, Scope Matrix, and Tool Pruner invariant interactively.\n\n' +
          'Deterministic role regression fixtures prove client queries never uncover welcoming, sales, or dev document counts via indirect IDF score leaks.\n\n' +
          'Commit guards reject diffs touching protected policy modules unless accompanying AST symbol graphs confirm clean contract invariants.\n\n' +
          'Structured JSON-RPC schemas expose exact error codes for denied tool invocations without leaking internal filesystem paths.\n\n' +
          '### Zero-Import Edge Isolation & SQLite WAL Concurrency\n' +
          'Decoupling platform UI automation drivers behind strict PEP 562 lazy loaders ensures core retrieval tests boot instantaneously with fewer than 85 loaded Python modules. SQLite write-ahead logging lets simultaneous read queries execute lock-free beside append-only telemetry writes.\n\n' +
          '### Provenance Ledger Append-Only Verification\n' +
          'Attempting to downgrade confirmed user_fact records with weaker ai_candidate entries raises deterministic invariant rejection errors inside harness merge verification suites. Monotonic trust lattice rules guarantee verified institutional corrections outrank noisy inferred hypotheses.\n\n' +
          '### Cross-Channel Context Isolation Matrices\n' +
          'Dedicated inbound and outbound allowlists ensure confidential direct messages never bridge inadvertently into public client demonstrations or shared retrieval shards.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-debate-engine-sarif',
    title: 'DebateEngine v0.2.0 — Pydantic v2 Cross-Critique, CIS & CI SARIF',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-DEB-P1',
        text:
          '# DebateEngine v0.2.0: Preventing Multi-Agent Sycophancy with Typed SARIF Gates\n' +
          'Unconstrained LLM debate loops rapidly collapse into verbose agreement that hides concrete software defects.\n\n' +
          'DebateEngine enforces Pydantic v2 typed claim schemas requiring file path, line evidence, severity, and falsification conditions across rotated Devil’s Advocate critique rounds.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-DEB-P2',
        text:
          '## Conformity Impact Score (CIS) & Dissent Preservation\n' +
          'The Conformity Impact Score measures how often isolated critics flip toward majority opinion without new evidentiary citations.\n\n' +
          'Even after judge consensus synthesis, surviving minority high-severity critiques remain preserved inside structured consensus artifacts so reviewers never lose valid edge warnings.\n\n' +
          'Rotating explicit Devil’s Advocate duties every round prevents fixed-persona stagnation and uncovers brittle concurrency or schema edge cases early.\n\n' +
          'Quorum rules require structured counter-arguments backed by repository paths before any critic revises its initial severity score upward or downward.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-DEB-P3',
        text:
          '## Deterministic SARIF v2.1.0 Export for Pull-Request Diffs\n' +
          'DebateEngine compiles verified risk entries directly into standard SARIF v2.1.0 JSON consumed by GitHub Code Scanning pull-request annotations.\n\n' +
          'Schema validation drops malformed findings missing file locations cleanly before CI gate posting.\n\n' +
          'Mapping Pydantic v2 issue IDs onto SARIF rule descriptors provides clickable GitHub Security alerts anchored to exact diff lines.\n\n' +
          'Traceability logs archive every round proposal, rebuttal, and dissent delta deterministically as reproducible evaluation fixtures.\n\n' +
          '### Blind Cross-Critic Identity Anonymization\n' +
          'Stripping provider tags prior to multi-round adjudication prevents consensus scorers from deferring to perceived flagship model reputations.\n\n' +
          '### Automated Regression Survival Telemetry\n' +
          'Recording whether planted security bugs survive Stage-1 critiques measures true adversarial verification recall independently of consensus verbosity.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-DEB-P4',
        text:
          '## Identity Stripping & Interactive Demo Walkthrough\n' +
          'Critic identities are stripped prior to consensus aggregation so judge prompts cannot anchor on specific model family names.\n\n' +
          'Seven quantitative evaluation metrics benchmark dissent survival alongside precision against seeded defect suites.\n\n' +
          'Structured verdict summaries force the final adjudicator to cite explicit surviving line numbers from both majority reviewers and the Devil’s Advocate.\n\n' +
          'Deterministic prompt-budget caps prevent verbose low-signal debates from diluting critical security findings across multi-file diffs.\n\n' +
          'SARIF category descriptors integrate natively into pull-request check annotations with zero manual parsing scripts.\n\n' +
          '### Measuring Conformity Collapse via CIS Telemetry\n' +
          'Tracking Conformity Impact Score deltas across critique rounds quantifies whether adversarial Devil’s Advocate prompts genuinely prevent peer sycophancy on subtle security regressions. Isolated blind critiques catch silent premature consensus across homogeneous model reviewers cleanly.\n\n' +
          '### Dissent Serialization Inside Final Consensus Artifacts\n' +
          'Retaining unresolved minority risk objects inside output envelopes ensures human reviewers inspect conflicting evidence directly instead of seeing flattened consensus summaries. Every dissenting objection preserves referenced file paths and line numbers for rapid PR triage.\n\n' +
          '### Structured SARIF Rule Anchoring\n' +
          'Translating verified consensus findings deterministically into GitHub Code Scanning SARIF entries links automated adversarial audits cleanly to pull-request inline annotations. Normalized SARIF location regions highlight exact vulnerable AST blocks across multi-file Git diffs cleanly.\n\n' +
          '### Bounded Critique Round Token Budgets\n' +
          'Applying crisp per-round character caps keeps multi-model adversarial debates sharp and focused cleanly on actionable regression diffs rather than generic stylistic commentary. Pruning redundant boilerplate greetings frees adjudicator attention slots strictly for concrete regression traces and dissenting failure evidence.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-reviewreceipt-blind',
    title: 'ReviewReceipt — Order-Masked /blind AI Comparison & Locked Ballot Receipts',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-RR-P1',
        text:
          '# ReviewReceipt (/blind): Neutralizing Position and Brand Bias in Human Eval\n' +
          'Side-by-side LLM evaluations frequently suffer from position bias (favoring left column A) and brand priors when model names remain visible.\n\n' +
          'ReviewReceipt assigns complementary presentation permutations (order1 !== order2) across paired human raters in /blind adjudication rooms and masks vendor identity until both ballots lock.\n\n' +
          '### Eliminating Systematic Brand Anchoring In Preference Suites\n' +
          'Masking vendor model strings alongside exact complementary A/B slot flipping removes twin confounding variables from human preference adjudication, yielding reliable paired preference distributions.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-RR-P2',
        text:
          '## Ballot Locking & Canonical Permutation Inversion\n' +
          'Only after ballots.length === 2 does the Hono backend invert per-rater permutation masks to map A/B/tie votes back onto true candidate identities.\n\n' +
          'Locked adjudication rooms become immutable and emit tamper-evident JSON audit receipts.\n\n' +
          'Permuted pairs defeat habitual first-column clicking across long evaluation batches without degrading reviewer speed.\n\n' +
          'Database constraints block partial identity leaks so neither reviewer nor frontend polling endpoints can decode blind labels prematurely.\n\n' +
          '### Complementary Column Order Inversion Proofs\n' +
          'Verifying order1 !== order2 strictly at room creation ensures left-hand bias cancels mathematically when aggregating paired rater verdicts. Deterministic seed pairs track complementary permutation assignments transparently across room state restarts.\n\n' +
          '### Tamper-Evident Double-Ballot Cryptographic Receipts\n' +
          'Hashing revealed provider identities together with timestamped rater choices produces portable JSON adjudication records safe for public audit. External verifiers inspect locked JSON digests to confirm neither judge saw unmasked candidate identities prior to submission.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-RR-P3',
        text:
          '## React + Hono Lightweight State Integrity\n' +
          'Frontend components isolate blind room views from owner configuration tabs so raters cannot peek at underlying provider strings via DOM state inspection.\n\n' +
          'Receipt hashes summarize tie rates, inter-rater agreement, and per-order skew audits.\n\n' +
          '### Strictly Masked Blind Evaluation Endpoints\n' +
          'Omitting underlying provider tags from client API polling payloads prevents curious reviewers from bypassing blind column masking via browser DevTools. Server-enforced response redaction holds candidate vendor metadata isolated completely until double ballot locking completes cleanly.\n\n' +
          '### Inter-Rater Order Bias Audit Metrics\n' +
          'Comparing paired ballot tie and flip rates side-by-side highlights position skew cleanly before archiving preference benchmark bundles. Measuring per-position agreement exposes rater fatigue early across multi-prompt evaluation sessions.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-RR-P4',
        text:
          '## Honest Separation from Automated Ground-Truth Testing\n' +
          'Human preference ballots record masked subjective comparison outcomes cleanly and never substitute for deterministic factual regression suites.\n\n' +
          'Complementary randomization paired across reviewer seats ensures identical prompt pairs cannot bias left-versus-right preference tallies.\n\n' +
          'Immutable room audit exports log exact permutation seeds alongside timestamped lock hashes for independent meta-evaluation reviews.\n\n' +
          'Minimal Hono TypeScript middleware validates session auth cookies before releasing blinded candidate responses.\n\n' +
          '### Deterministic Order Permutation & Replay Hashes\n' +
          'Complementary presentation seeds pair every candidate response identically across opposing display slots, neutralizing systematic human preference toward left-hand answers. Separating display permutation hashes from underlying provider strings prevents accidental brand framing.\n\n' +
          '### Audit Separation Between Preference Voting & Factual Truth\n' +
          'Sealed preference ballots record blind human judgment strictly within tested prompt pairs without claiming broad out-of-distribution superiority. Grounded factual correctness remains gated separately by automated numeric and unit regression tests.\n\n' +
          '### Immutable Double-Ballot Lock Enforcement\n' +
          'Server endpoints freeze room mutations atomically the instant both blinded raters submit ballots, returning tamper-evident verification hashes cleanly before unblinding candidate identities. Persisting locked room snapshots blocks retroactive rater ballot edits cleanly across audit exports.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-cs496-preconditions',
    title: 'CS 496 Evidence Agent — Hardware Precondition Gates & COMPLETE.json',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-CS496-P1',
        text:
          '# CS 496 Evidence Agent: Deterministic OS & Hardware Precondition Gates\n' +
          'Enterprise SDK support assistants hallucinate fluently when retrieval returns steps meant for incompatible Android API levels or scanner hardware models.\n\n' +
          'Before any LLM call, CS 496 evaluates typed product, OS, and SDK precondition predicates to trigger targeted clarification on missing inputs or fail-closed refusal on violated constraints.\n\n' +
          '### Deterministic Hardware Compatibility Matrix Guardrails\n' +
          'Running boolean precondition gates directly over structured hardware-OS compatibility catalogs rejects deprecated SDK API transitions cleanly at sub-millisecond inference cost before vector queries touch retrieval pools. Separating precondition enforcement from embedding retrieval saves expensive generation tokens on invalid device combinations.\n\n' +
          '### Structured Missing-Field Clarification Prompts\n' +
          'Emitting concise targeted questions requesting specific scanner build numbers keeps human operators out of endless guess-and-check troubleshooting loops cleanly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-CS496-P2',
        text:
          '## Immutable Case Workbench Bundles (network_called=False)\n' +
          'Offline inspection mode serializes every prerequisite check into an exclusive directory writing COMPLETE.json last with explicit network_called=False and answer_approved=False flags.\n\n' +
          'Partial failures never emit misleading COMPLETE.json markers.\n\n' +
          'Exclusive directory creation guarantees stale artifacts from earlier runs can never contaminate newly written review bundles.\n\n' +
          'Schema assertions verify exact operating system tags, kernel build constraints, and hardware SKU flags before enabling semantic candidate scoring.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-CS496-P3',
        text:
          '## Version-Scoped Passage Eligibility Filtering\n' +
          'Only passages matching resolved major SDK versions enter candidate ranking pools, stopping popular deprecated forum snippets from winning cosine ties.\n\n' +
          'Human sign-off remains mandatory before external customer publication.\n\n' +
          '### Deterministic Version Matrix Exclusion Rules\n' +
          'Comparing extracted firmware strings against active device support catalogs drops outdated setup advice deterministically before hybrid scoring begins.\n\n' +
          '### Mandatory Human Reviewer Publication Sign-Off\n' +
          'Blocking automated external posting ensures calibrated domain specialists validate final technical remediation packets ahead of customer delivery.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-CS496-P4',
        text:
          '## Shared Provenance Audit Lesson\n' +
          'Deterministic precondition checks catch known structural mismatches cleanly at zero inference cost prior to expensive generation calls.\n\n' +
          'Audit receipts capture resolved hardware SKU identifiers alongside rejected incompatible firmware version tags cleanly.\n\n' +
          'Clarification responders ask targeted single-field prompts rather than guessing missing device family parameters on critical setup instructions.\n\n' +
          'Offline bundle verifiers re-check JSON receipt checksums before accepting review packages across air-gapped environments.\n\n' +
          '### Deterministic Clarification Loops Before Context Ranking\n' +
          'Whenever target scanner firmware or host OS constraints remain ambiguous, structured clarification questions fire before retrieval runs so mismatched procedural docs never pollute context.\n\n' +
          '### Exclusive Output Directory & Network-Off Flags\n' +
          'Writing COMPLETE.json atomically at the close of offline case inspection guarantees partial crashes leave zero ambiguous half-verified workbench bundles.\n\n' +
          '### Zero-Inference Precondition Validation Savings\n' +
          'Catching deprecated protocol paths cleanly through deterministic rule predicates avoids expensive generative tokens on invalid configurations. Short-circuiting structural mismatches before vector ranking cuts spurious citation hallucinations cleanly across multi-device documentation.\n\n' +
          '### Reproducible Offline Review Exports\n' +
          'Storing matched rule identifiers beside rejected snippet provenance lets technical writers audit automated filtering decisions offline. Checksum-verified COMPLETE.json manifests guarantee air-gapped verification bundles carry unbroken execution records.\n\n' +
          '### Targeted Single-Field Clarification Prompts\n' +
          'Prompting human operators for ambiguous hardware revisions or operating-system build targets keeps retrieval candidate spaces scoped safely prior to procedural instruction synthesis.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-universal-email-mcp',
    title: 'Universal Email MCP — Unified Provider Routing & Outbound Confirmation Fence',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-MAIL-P1',
        text:
          '# Universal Email MCP: Schema Parity & Non-Destructive Outbound Fences\n' +
          'Agents interacting with email require consistent schemas whether connected via Gmail APIs or standard IMAP/SMTP servers.\n\n' +
          'Universal Email MCP exposes uniform JSON-RPC read, search, draft, and send semantics while gating irreversible outbound dispatch behind explicit human confirmation boundaries.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-MAIL-P2',
        text:
          '## Bounded Snippet Windows & MIME Attachment Safety\n' +
          'Folder listing and thread inspection enforce strict message window sizes and plain-text snippet bounds so runaway promotional threads cannot exhaust agent context windows.\n\n' +
          'Binary attachments report content type and size metadata before explicit selective extraction.\n\n' +
          'Normalizing IMAP UIDNEXT state alongside Gmail thread history IDs lets agents query recent unread alerts deterministically without duplicating processed threads.\n\n' +
          'Idempotency tokens protect draft updates and outbound queues against accidental double-dispatch during agent retry loops.\n\n' +
          '### Provider-Agnostic Thread & Label Mapping\n' +
          'Normalizing Gmail labels and IMAP hierarchical folder paths under uniform JSON-RPC message envelopes simplifies cross-provider agent workflows.\n\n' +
          '### Draft-First Non-Destructive Default Policy\n' +
          'Persisting composed messages strictly inside remote drafts folders until explicit send confirmation prevents unsupervised automated mailouts cleanly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-MAIL-P3',
        text:
          '## Idempotent Draft Creation vs Confirmed Send Dispatch\n' +
          'Agent workflows default to creating inspectable server drafts carrying exact recipient and subject headers, leaving final send dispatch clearly isolated from silent autonomous loops.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-MAIL-P4',
        text:
          '## Credential Encapsulation Inside Local MCP Host\n' +
          'OAuth refresh tokens and SMTP app credentials reside strictly inside local MCP host environment configuration rather than LLM conversation prompts.\n\n' +
          'Outbound dispatch fences emit structured recipient previews containing domain verification and body diff summaries prior to execution confirmation.\n\n' +
          'MIME parser guards clamp oversized base64 binary blobs cleanly so inbox scanning never stalls agent context allocation.\n\n' +
          'Uniform folder abstraction maps Gmail labels and hierarchical IMAP mailboxes consistently under normalized message schemas.\n\n' +
          '### Human Review Preview Envelopes Before Send Dispatch\n' +
          'Confirming recipient headers, thread subject anchors, and attachment MIME hashes before committing outbound mail prevents silent misaddressed sends by autonomous agents.\n\n' +
          '### Bounded Plain-Text Snippet Extraction\n' +
          'Stripping nested HTML styling and clamping long quoted reply chains cleanly keeps thread summaries compact without overflowing LLM context windows.\n\n' +
          '### IMAP UIDNEXT & Gmail History Checkpointing\n' +
          'Tracking normalized incremental mailbox cursors lets polling workflows fetch only newly arrived correspondence safely across restarts. Separating thread-level synchronization offsets from raw folder listings avoids duplicate alert triggers during temporary network interruptions.\n\n' +
          '### Isolated Secret Storage Out of Context Prompts\n' +
          'Keeping OAuth tokens and SMTP passwords inside local MCP server process state guarantees raw credentials never reach model token streams. Explicit outbound dispatch gates require interactive user preview approval prior to committing permanent remote mail delivery.\n\n' +
          '### Size-Bounded Attachment Metadata Headers\n' +
          'Exposing MIME type and byte footprint ahead of binary decoding lets retrieval workflows skip heavyweight logs cleanly while extracting compact PDF specification sheets on demand.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-newspulse-walkforward',
    title: 'NewsPulse CS 310 — Walk-Forward News-to-Signal Temporal Bounds',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-NP-P1',
        text:
          '# NewsPulse CS 310: Preventing Look-Ahead Leakage via Strict Walk-Forward Bounds\n' +
          'Financial headline pipelines frequently achieve inflated offline accuracy by fitting sentiment-to-return thresholds on full historical datasets including future days.\n\n' +
          'NewsPulse separates Sentiment, Correlation, and Signal stages across stateless serverless handlers enforcing strict t < prediction_time training cutoffs.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-NP-P2',
        text:
          '## Same-Day Publication Cutoff & Baseline Comparisons\n' +
          'Any headline timestamped after market close maps strictly to subsequent tradable session windows and excludes overlapping target returns during walk-forward parameter calibration.\n\n' +
          'Signals are benchmarked explicitly against naive always-up baselines before claiming predictive edge.\n\n' +
          'Walk-forward sliding windows freeze OLS/ridge parameters strictly over [t-W, t-1] observations prior to scoring day t sentiment aggregates.\n\n' +
          'JSON envelopes validated across all three serverless stages preserve timestamp monotonicity and catch missing quote prices cleanly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-NP-P3',
        text:
          '## Synthetic Offline Inspector vs Caller API Mode\n' +
          'The zero-dependency frontend inspector isolates deterministic synthetic JSON demonstrations from live caller-supplied AWS API Gateway endpoints without storing keys.\n\n' +
          '### Client-Only Ephemeral API Header Handling\n' +
          'Keeping optional caller endpoint credentials strictly inside transient browser memory prevents cross-session token persistence in local storage.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-NP-P4',
        text:
          '## Educational Scope & Contract Clarity\n' +
          'Separating ingest, correlation math, and baseline metrics yields transparent causal audit trails for every timestamped signal.\n\n' +
          'Synthetic offline payloads preserve realistic earnings volatility clustering and sector dispersion for reproducible UI contract testing.\n\n' +
          'Automated CLI harnesses assert strict temporal ordering invariants before deploying serverless Python zip bundles onto AWS Lambda.\n\n' +
          'Zero-storage browser demos keep caller gateway keys strictly ephemeral inside memory across diagnostic runs.\n\n' +
          '### Strictly Causal Walk-Forward Calibration Windows\n' +
          'Partitioning daily sentiment indices cleanly ahead of trading return windows prevents look-ahead contamination across backtest evaluation epochs. Timestamp boundary guards reject misordered news headline timestamps cleanly during serverless ingestion runs.\n\n' +
          '### Baseline-Relative Precision & Volatility Accounting\n' +
          'Benchmarking active signal accuracy directly against constant naive baselines ensures synthetic demo patterns avoid spurious backtest confidence. Volatility-adjusted confidence bands expose noisy headline regimes cleanly beside rolling return windows.\n\n' +
          '### Stateless Lambda Bundle Verification\n' +
          'Automated CLI invariant tests validate serialization schemas, monotonic window alignment, and empty-feed safety locally before pushing lightweight Python deployment artifacts.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'sys-academic-skill-rubrics',
    title: 'Academic Writing Skill v4.7.5 — Zero-Dependency Python Claim Diagnostics',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'system-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'SYS-ACAD-P1',
        text:
          '# Research & Academic Writing Skill: Claim-Evidence Alignment Rubrics\n' +
          'Packaging 13 research writing lectures into deterministic Python diagnostics catches passive hedge clusters, vague claim verbs, over-long titles, and unanchored metric comparisons across LaTeX manuscripts.\n\n' +
          'Diagnostic scripts run cleanly offline with zero external dependencies, separating claim verification from prose tightening.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'SYS-ACAD-P2',
        text:
          '## Guarding Numerical Grounding During Polishing\n' +
          'Polishing rules explicitly forbid rewriting or interpolating empirical benchmark numbers not backed by supplied experiment logs.\n\n' +
          'Venue-aware abstract structure checks inspect problem gap, concrete mechanism, quantitative proof, and honest scope bounds.\n\n' +
          'Diagnostic regex passes flag inflated causal overclaims, missing baseline denominators, and bloated introductory hedging before peer review.\n\n' +
          'Separating textual style coaching from experiment-claim verification keeps manuscript revisions strictly faithful to recorded empirical logs.\n\n' +
          '### Pre-Submission Claim Grounding Discipline\n' +
          'Cross-checking comparative speedups and percentile numbers strictly against provided experiment tables blocks accidental hallucinated improvements during editing.\n\n' +
          '### Deterministic Passive-Voice & Hedge Counters\n' +
          'Scanning TeX paragraphs without external NLP libraries highlights weak nominalized verbs directly with reproducible exact line-number citations.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'SYS-ACAD-P3',
        text:
          '## Deterministic CLI Output for Human Co-Authors\n' +
          'Diagnostics emit structured line-referenced warnings pointing authors straight to passive overuse, nominalizations, and uncited comparative adjectives.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'SYS-ACAD-P4',
        text:
          '## Open-Source Adoption & Reproducibility\n' +
          'Versioned skill manifests keep editorial checklists reproducible across collaborative conference submission workflows.\n\n' +
          'Regex diagnostic tables flag weak verb-nominalization patterns and unquantified superiority claims directly inside target manuscript line ranges.\n\n' +
          'Venue exemplars encode structural paragraph move expectations across empirical systems, ML methodology, and NLP application venues.\n\n' +
          'Claim-evidence verification runs strictly ahead of stylistic sentence compression so safety caveats never drop under page budgets.\n\n' +
          '### Zero-Dependency Static Manuscript Analyzers\n' +
          'Lightweight Python AST and regex checks inspect LaTeX files offline to surface vague verb claims, undefined acronyms, and title hierarchy drift instantaneously. Separating stylistic lint diagnostics from empirical data tables prevents inadvertent rewriting of experimental results.\n\n' +
          '### Venue-Calibrated Structural Move Exemplars\n' +
          'Modular exemplar cards document abstract, introduction, and evaluation presentation patterns across systems conferences without inventing missing experimental data. Claim-evidence audit trails keep co-authored technical revisions strictly traceable to concrete benchmark logs.\n\n' +
          '### Compression Guardrails Under Page Limits\n' +
          'Checking protected claim caveats and numerical table precision prior to prose trimming ensures strict page budget edits never strip vital threat-to-validity caveats.',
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
    title: 'LLaVA-GI — LoRA Adaptation of LLaVA-13B on Kvasir-VQA (Non-Clinical Research)',
    collection: 'multimodal',
    fiscalPeriod: 'Reference',
    docType: 'research-study',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'MM-GI-P1',
        text:
          '# Fine-Tuning LLaVA-GI for Gastrointestinal Endoscopy Visual QA\n' +
          'LoRA adapter tuning (r=32, projector unlocked) lifts LLaVA-13B on Kvasir-VQA from zero-shot ROUGE-1 0.284 / CIDEr 0.412 up to ROUGE-1 0.648 / CIDEr 2.310 under strictly non-clinical academic boundaries.\n\n' +
          '| Model Checkpoint Regime | ROUGE-1 | CIDEr | Template Drift Risk |\n' +
          '| --- | ---: | ---: | --- |\n' +
          '| Zero-Shot LLaVA-13B Base | 0.284 | 0.412 | High generic hedge |\n' +
          '| LoRA r=16 Vision Frozen | 0.592 | 1.840 | Low spatial grounding |\n' +
          '| LoRA r=32 Projector Tuned | 0.648 | 2.310 | Balanced entity match |\n' +
          '| LoRA r=64 Full Attention | 0.664 | 2.450 | Short-phrase overfit watch |',
        tables: Object.freeze([TABLES_BY_ID['tbl-llava-gi-eval']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'MM-GI-P2',
        text:
          '## Detecting Template Drift Beyond ROUGE Overlap\n' +
          'Short clinical VQA phrases can inflate unigram ROUGE-1 scores simply by echoing common structural templates.\n\n' +
          'Pairing ROUGE-1 with TF-IDF weighted CIDEr penalizes generic hedges and rewards distinctive anatomical and surgical instrument descriptors.\n\n' +
          '### Balanced Dual-Metric Checkpoint Selection\n' +
          'Selecting model checkpoints on combined ROUGE-1 plus CIDEr prevents overfit adapters that repeat high-frequency generic disclaimers cleanly. Downweighting high-frequency template stop phrases isolates genuine spatial endoscopic classification improvements clearly across diverse held-out benchmark prompts.\n\n' +
          '### Auditing Generic Hedged Responses On Held-Out Prompts\n' +
          'Inspecting lowest-CIDEr validation slices exposes repetitive boilerplate answers early before overfitting small biomedical VQA splits. Manual inspection of worst-scoring domain terminology predictions guides projector learning rate scheduling across adaptation runs.\n\n' +
          '### Structured Attribution Across Academic Collaboration\n' +
          'Synchronizing open benchmark evaluation splits and LoRA model repository metadata keeps multi-author academic reproducibility seamless from checkpoint release through paper inspection.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'MM-GI-P3',
        text:
          '## Non-Clinical Boundary & Public Attribution\n' +
          'All experiments evaluate public Kvasir-VQA benchmarks for academic multimodal research only, with public repository and Hugging Face artifacts led with collaborator Lareina2441 and zero clinical deployment claims.\n\n' +
          '### Explicit Research Scope Card Enforcement\n' +
          'Bundled artifact cards mandate academic dataset citation headers and non-diagnostic boundary disclosures alongside released LoRA weight configs. Public model metadata makes zero clinical advisory claims and restricts benchmark evaluation cleanly to public research data.\n\n' +
          '### Surgical Instrument Vocabulary Precision Audit\n' +
          'Evaluating domain terminology coverage separately from boilerplate transition words isolates genuine domain visual adaptation cleanly from superficial fluency tricks. Strict academic provenance guarantees downstream readers inspect open Kvasir-VQA split hygiene directly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'MM-GI-P4',
        text:
          '## Projection Alignment Under Low-Rank Constraints\n' +
          'Unfreezing the multimodal linear projector alongside r=32 LoRA attention layers aligns visual CLIP tokens with medical VQA terminology at a fraction of full parameter fine-tuning VRAM.\n\n' +
          'Curated question-answer templates guard against hallucinating anatomical attributes absent from Kvasir-VQA endoscopic frames.\n\n' +
          'Dual-metric reporting tracks ROUGE-1 recall alongside IDF-weighted CIDEr so subtle domain precision improvements stand apart from repetitive answer phrasing.\n\n' +
          'Collaborative checkpoints maintain strict academic attribution and explicit non-clinical usage boundaries on public model cards.\n\n' +
          '### Low-Rank Attention & Projector Adaptation Sizing\n' +
          'Pairing r=32 LoRA adapter weights across vision-language projection blocks cuts trainable memory footprint dramatically while tuning endoscopic instrument terminology. Unlocking linear cross-modal projection matrices aligns visual spatial embeddings sharply with technical phrasing.\n\n' +
          '### Countering VQA Short-Answer Template Shortcuts\n' +
          'Joint tracking of CIDEr alongside unigram ROUGE-1 exposes generic hedged phrasing that would otherwise inflate naive overlap metrics. Explicit non-clinical academic attribution cards document dataset limits transparently beside released model adapters.',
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
    title: 'Governance & Audit — Source-Pinned TechDocs Verification & Non-Leaderboard Policy',
    collection: 'policy',
    fiscalPeriod: 'Reference',
    docType: 'governance-policy',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'POL-ZEB-P1',
        text:
          '# Source-Pinned Documentation Audits & Keeping Forum Reviews Separate\n' +
          'Northwestern Forge × Zebra separated 54 retrospective developer forum pattern reviews from 9 human-verified live TechDocs discrepancies pinned by capture timestamp and SHA-256 hash.\n\n' +
          '| Audit Workstream | Verified Cases | Source Pinned | Leaderboard Claimed |\n' +
          '| --- | ---: | --- | --- |\n' +
          '| Retrospective Developer Forum Triage | 54 | Forum threads | Withheld |\n' +
          '| Live TechDocs Manual Audit | 9 | SHA-256 TechDocs | Withheld |\n' +
          '| Cross-Model Accuracy Ranking | 0 | Out of scope | Intentionally excluded |',
        tables: Object.freeze([TABLES_BY_ID['tbl-zebra-audit-counts']].filter(Boolean)),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'POL-ZEB-P2',
        text:
          '## Why Synthetic Cross-Model Percentage Leaderboards Stay Withheld\n' +
          'Vendor technical portals shift continuously as firmware guides update; computing synthetic win percentages without frozen adjudicated test suites overstates reliability.\n\n' +
          '### Separating Live Source Verification From Forum Pattern Triage\n' +
          'Categorizing empirical developer friction separately from canonical live specification discrepancies keeps audit deliverables clean and defensible. Public project summaries withhold unpinned synthetic percentage leaderboards whenever underlying official portals change asynchronously.\n\n' +
          '### Immutable Capture Digests Across Documentation Portals\n' +
          'Storing canonical TechDocs page URLs paired with UTC acquisition timestamps and SHA-256 checksums allows external verifiers to trace every reported manual discrepancy back to exact source wording.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'POL-ZEB-P3',
        text:
          '## SHA-256 Content Pinning for Reproducible Evidence Audits\n' +
          'Archiving captured source DOM snapshots alongside cryptographic SHA-256 hashes guarantees future reviewers see exact version boundaries evaluated during practicum delivery.\n\n' +
          '### Immutable HTML Snapshot Acquisition Pipeline\n' +
          'Capturing timestamped raw vendor DOM bundles cleanly ahead of markdown extraction allows external auditors to verify wording updates even when public manuals revise quietly overnight. Timestamped provenance folders bind archived source views directly to audited release reports.\n\n' +
          '### Offline Digest Manifest Verification Suites\n' +
          'Automated integrity checks recompute SHA-256 hashes across archived HTML snapshots before allowing compliance verification scripts to emit final audit receipts. Reproducible validation fails closed immediately whenever captured disk files diverge from immutable SHA manifests.\n\n' +
          '### Separating Transient Portal Shifts From Confirmed Findings\n' +
          'Explicit version tags bind each discrepancy note to a frozen vendor manual snapshot so post-publication portal updates never obscure empirical delivery timing cleanly across documentation reviews.\n\n' +
          '### Open Vendor Manual Canonical Links\n' +
          'Every archived verification item resolves cleanly back to its public vendor documentation URI with zero private internal links or opaque screenshot references.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'POL-ZEB-P4',
        text:
          '## Plain-English Public Disclosure Standards\n' +
          'Every public finding pairs plain-language discrepancy summaries with canonical vendor documentation URLs rather than publishing sensitive private customer logs.\n\n' +
          'Retrospective developer forum analysis surfaces recurring configuration friction independently from verified live TechDocs discrepancies.\n\n' +
          'SHA-256 archived HTML snapshots preserve immutable audit state even when vendor documentation portals receive silent overnight updates.\n\n' +
          'Honest exhibition reports explicitly separate documented findings from out-of-scope commercial cross-model accuracy claims.\n\n' +
          '### Cryptographic Snapshot Provenance Across Dynamic Docs\n' +
          'Pinning vendor HTML captures by UTC timestamp and SHA-256 digest guarantees reproducible auditability long after upstream documentation portals update. Archiving verbatim page headers preserves authoritative revision traceability independently of vendor CMS deploys.\n\n' +
          '### Structured Taxonomy Separation of Retrospective vs Live Findings\n' +
          'Isolating 54 retrospective forum troubleshooting patterns from 9 live TechDocs verification findings avoids conflating anecdotal user issues with audited vendor defects. Clear provenance boundaries keep public technical exhibits accountable strictly to documented reproducible captures.\n\n' +
          '### Non-Leaderboard Empirical Disclosure Discipline\n' +
          'Withholding speculative cross-model percentage comparisons prevents public readers from mistaking fluid portal evaluations for frozen statistically stratified benchmark rankings.',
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
        text: '# FY2025 Quarterly Revenue, Gross Margin & Operating Expense Cadence\nSynthetic Reference Schedule — Not an audited SEC filing. Horizon Photonics accelerated sequentially every quarter in FY2025 as 800G co-packaged optical engines scaled from pilot fabs to full cleanroom lines.\n\n| Fiscal Quarter | Revenue ($M) | Gross Margin % | OpEx ($M) | Operating Income ($M) |\n| --- | --- | --- | --- | --- |\n| Q1 FY2025 | 3180 | 70.80% | 980 | 1271 |\n| Q2 FY2025 | 3520 | 71.50% | 1030 | 1487 |\n| Q3 FY2025 | 3840 | 72.30% | 1090 | 1686 |\n| Q4 FY2025 | 4280 | 73.10% | 1150 | 1976 |\n\nFull-year quarterly revenue summed cleanly to $14,820 million with operating income expanding from $1,271 million in Q1 FY2025 to $1,976 million in Q4 FY2025 (+55.47% intra-year expansion).',
        tables: Object.freeze([TABLES_BY_ID['tbl-quarterly-cadence-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2025-CAD-P2',
        text: '## Sequential Margin Expansion Drivers\nGross margin climbed 230 basis points from 70.80% in Q1 FY2025 to 73.10% in Q4 FY2025. Yield improvements on silicon-photonics waveguides reduced scrap loss by 140 basis points while higher-margin Data Center Compute switches rose from 73.1% to 78.2% of quarterly mix.\n\nOperating expense grew more slowly than revenue (+17.35% Q1 to Q4 vs +34.59% revenue growth), creating 620 basis points of operating leverage across the fiscal year. Engineering headcount scaled primarily in automated wafer testing and firmware verification rather than manual assembly.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-quarterly-cadence (FY2025-CAD-P2, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-CAD-P3',
        text: '## Seasonality & Backlog Conversion Timing\nUnlike legacy telecom hardware cycles that dip in Q3, hyperscaler AI cluster buildouts drove uninterrupted quarter-over-quarter shipment expansion across all four FY2025 quarters.\n\nCleanroom wafer starts scheduled in Q2 FY2025 converted directly into Q4 FY2025 recognized revenue of $4,280 million with zero unscheduled line stoppages. Optical engine burn-in yields averaged 97.6% across both primary test floors.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-quarterly-cadence (FY2025-CAD-P3, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2025-CAD-P4',
        text: '## Reconciliation to Consolidated Income Statement\nSumming quarterly Operating Income ($1,271M + $1,487M + $1,686M + $1,976M) yields $6,420 million, matching the Consolidated Statements of Income exactly.\n\nRetrieval systems must keep the 4-quarter pipe table atomic in one chunk so Q1 FY2025 ($3,180M) and Q4 FY2025 ($4,280M) are never severed across adjacent slices.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-quarterly-cadence (FY2025-CAD-P4, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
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
        text: '## Accounts Receivable & DSO Compression\nAutomated milestone invoicing on 800G leaf-spine cluster deliveries lowered Days Sales Outstanding (DSO) from 51 days in FY2024 to 44 days in FY2025. Over 92% of receivables settled within 45 days with bad-debt write-offs below 0.08% of consolidated revenue.\n\nShorter collection latency directly funded $820 million in cleanroom tooling without tapping the revolving credit facility.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-working-capital (FY2025-WC-P2, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-WC-P3',
        text: '## Inventory Turns & Optical Substrate Buffer\nDays Inventory Outstanding (DIO) declined 11 days from 79 days to 68 days (5.37 annual inventory turns) even while strategic indium-phosphide laser die safety stock expanded by $140 million.\n\nPull-based Kanban assembly on CPO-800G optical engines reduced work-in-process dwell time from 26 days to 17 days across both packaging partners.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-working-capital (FY2025-WC-P3, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2025-WC-P4',
        text: '## Free Cash Flow Conversion Impact\nCompressing the Cash Conversion Cycle by 23 days released approximately $930 million of incremental operating cash flow, pushing FY2025 Free Cash Flow to $4,790 million (90.2% conversion of Net Income).\n\nStructured table extraction prevents text-only models from mistakenly summing DSO + DIO + DPO instead of subtracting DPO.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-working-capital (FY2025-WC-P4, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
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
        text: '# FY2025 Customer Cohort Retention & Annual Recurring Optics Revenue\nSynthetic Cohort Report — Not an audited SEC filing. Multi-year optical fabric refresh agreements and telemetry software attach rates lifted blended Net Dollar Retention across all four customer tiers in FY2025.\n\n| Customer Tier | FY2025 ARR ($M) | Net Dollar Retention % | Active Accounts |\n| --- | --- | --- | --- |\n| Tier-1 Cloud Hyperscalers | 8420 | 142.0% | 14 |\n| Sovereign AI Consortia | 3180 | 128.5% | 29 |\n| Enterprise Telecom Carriers | 2140 | 111.2% | 86 |\n| Research & HPC Laboratories | 1080 | 108.4% | 62 |\n\nTotal FY2025 customer cohort revenue reconciled to $14,820 million across 191 active institutional accounts.',
        tables: Object.freeze([TABLES_BY_ID['tbl-customer-cohorts-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2025-COH-P2',
        text: '## Tier-1 Hyperscaler Expansion Mechanics\nThe 14 Tier-1 Cloud Hyperscalers generated $8,420 million (56.8% of total revenue) with 142.0% Net Dollar Retention as existing 400G clusters upgraded in-place to CPO-800G spine fabrics.\n\nZero Tier-1 hyperscaler accounts churned in FY2025, and 11 of 14 signed multi-year SKU-OPT-1600 forward capacity addenda.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-customer-cohorts (FY2025-COH-P2, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-COH-P3',
        text: '## Sovereign AI Consortia & Regional Diversification\nSovereign AI Consortia expanded to 29 active accounts generating $3,180 million at 128.5% Net Dollar Retention across Europe, Asia-Pacific, and North American national compute centers.\n\nDedicated regional spares depots shortened mean-time-to-replace optical transceivers under sovereign SLAs to 4 hours.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-customer-cohorts (FY2025-COH-P3, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'FY2025-COH-P4',
        text: '## Enterprise Telecom & Research Laboratory Stability\nEnterprise Telecom Carriers (86 accounts, $2,140M, 111.2% NDR) and Research & HPC Laboratories (62 accounts, $1,080M, 108.4% NDR) provide counter-cyclical gross-margin stability with 5-year maintenance renewals.\n\nCohort tables must remain intact during chunking so account counts (14 vs 86) are never misattributed across customer tiers.\n\n### Treasury & Filing Audit Trail\nReference schedule fin-fy2025-customer-cohorts (FY2025-COH-P4, fiscal window FY2025) binds every quarterly dollar figure and percentage change to audited internal ledger workpapers with consistent USD millions unit normalization. Controller sign-off reconciles subsidiary sub-ledgers against consolidated reporting rollups before investor release.\n\n### Multi-Period Comparability Notes\nManagement evaluates sequential operating leverage, working-capital velocity, and cohort expansion across constant reporting boundaries so one-time tooling commitments never distort recurring optical hardware economics.\n\n### Quarterly Reconciliation Checkpoints\nTreasury analysts verify gross profit bridges, segment totals, and cash-flow conversion ratios against board-approved guidance packages prior to filing certification.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'sys-universal-email-mcp-surface',
    title: 'Universal Email MCP — 9 Local Stdio + 27 Cloud HTTP Tools & OAuth 2.1 PKCE Isolation',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'systems-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'UEMCP-P1',
        text: '# Universal Email MCP: Dual-Surface Tool Architecture & OAuth 2.1 PKCE Isolation\nUniversal Email MCP cleanly separates a lightweight 9-tool local stdio server from a 27-tool cloud Streamable HTTP MCP server deployed on an isolated serverless project with OAuth 2.1 PKCE authentication.\n\n| Deployment Mode | Exposed Tools | Auth Boundary | Default Write Gate |\n| --- | --- | --- | --- |\n| Local Stdio CLI Server | 9 | OS Keyring + Local IMAP/SMTP | Draft-only unless confirm flag |\n| Cloud Streamable HTTP MCP | 27 | OAuth 2.1 PKCE + Scoped Bearer | 3-Gate SHA-256 Out-of-Band |\n| Read-Only Triage Profile | 11 | Read-Only OAuth Scope | Send & delete tools pruned |\n\nEvery inbound tool call validates scope claims before touching mailbox state, preventing prompt-injected emails from escalating into outbound sends.',
        tables: Object.freeze([TABLES_BY_ID['tbl-email-mcp-tools']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'UEMCP-P2',
        text: '## Local Stdio 9-Tool Surface vs Cloud 27-Tool Surface\nThe 9 local stdio tools cover mailbox listing, folder search, thread reading, attachment metadata inspection, MIME draft creation, and explicit confirmation-gated dispatch.\n\nThe 27 cloud HTTP tools add multi-provider OAuth 2.1 PKCE handshakes, label routing, contact lookup, scheduled send queues, webhook sync cursors, and structured audit receipts verified by 323 automated tests.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-universal-email-mcp-surface (UEMCP-P2) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'UEMCP-P3',
        text: '## Prompt-Injection Defense for Untrusted Email Bodies\nRaw HTML and plaintext email payloads are wrapped in untrusted-content envelopes with sanitized headers. Read-only triage profiles physically prune send, forward, and delete tools from the JSON schema advertised to the LLM.\n\nEven if an attacker embeds instructions inside an invoice attachment, the model cannot invoke write tools that do not exist in its pruned schema.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-universal-email-mcp-surface (UEMCP-P3) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'UEMCP-P4',
        text: '## Deployment & Token Isolation Guarantees\nCloud MCP runs on a dedicated isolated deployment project with per-tenant encrypted refresh tokens and short-lived PKCE access tokens. Zero mailbox credentials are ever written into git repositories, prompt transcripts, or static documentation.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-universal-email-mcp-surface (UEMCP-P4) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
        tables: Object.freeze([]),
      })
    ]),
  }),

  Object.freeze({
    id: 'sys-weflow-v65-ops-harness',
    title: 'WeFlow-Harness v6.5.0 — Single-Main Runtime Operations, Heartbeat & Drift Guards',
    collection: 'systems',
    fiscalPeriod: 'Reference',
    docType: 'systems-architecture',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'WF65-P1',
        text: '# WeFlow-Harness v6.5.0: Single-Main Runtime Operations & Drift Guards\nWeFlow-Harness v6.5.0 unifies Edge heartbeat watchdogs, Single-Main schema parity checks, and idempotent admission reconciliation into one deterministic operational harness.\n\n| Operational Guard | Target Budget | Timeout / Ceiling | Fail-Closed Behavior |\n| --- | --- | --- | --- |\n| Edge Heartbeat Watchdog | 15 | 45 | Mark edge stale; pause outbound |\n| Edge Bridge RAM Envelope | 1 | 4 | No full-history DOM mirror |\n| Single-Main Schema Parity Check | 2 | 10 | Block deploy on drift |\n| Admission 404 Reconcile Fence | 1 | 5 | HOLD_UNKNOWN_NO_RESEND |\n\nEach guard emits machine-verifiable status receipts and fails closed whenever edge connectivity or schema parity degrades.',
        tables: Object.freeze([TABLES_BY_ID['tbl-weflow-ops-slas']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'WF65-P2',
        text: '## Edge Heartbeat Watchdog & Under-1-MB RAM Envelope\nThe edge heartbeat daemon pings the central control plane every 15 seconds while keeping resident memory under 1 MB by streaming incremental delta frames instead of mirroring full conversation DOM trees.\n\nIf three consecutive heartbeats miss the 45-second ceiling, outbound dispatch queues freeze automatically until edge health recovers.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-weflow-v65-ops-harness (WF65-P2) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'WF65-P3',
        text: '## Single-Main Topology & Zero-Drift Releases\nProduction hosts track a single protected main branch rather than ad-hoc feature worktrees. Pre-deploy parity checks verify tool registries, RBAC tables, and contract tests within a 2-second target budget before promoting releases.\n\nFigure 08 documents the exact single-main promotion lane and fail-closed rollback boundary.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-weflow-v65-ops-harness (WF65-P3) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'WF65-P4',
        text: '## Admission 404 Non-Retry Contract\nWhen an edge submission drops before its HTTP receipt is persisted, reconciliation queries GET /internal/admissions/{request_id}. A 404 response is never treated as proof of non-delivery; the harness transitions to HOLD_UNKNOWN_NO_RESEND with allow_resend=false.\n\n### Deployment Contract & Telemetry Checkpoints\nArchitecture specification sys-weflow-v65-ops-harness (WF65-P4) records machine-verifiable latency budgets, authentication scopes, and schema invariants checked continuously in automated integration pipelines. Every service boundary isolates transport handling from stateful ledger writes so partial network drops remain deterministically recoverable.\n\n### Rollout & Regression Guardrails\nRelease verification compares live tool manifests, heartbeat ceilings, and contract fixtures across both Windows and Linux runners before promoting builds to production.\n\n### Service Boundary Ownership\nEach runtime layer exposes narrow typed endpoints with explicit timeout budgets and structured error codes so upstream callers never guess whether an action committed.',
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
    title: '3-Gate Out-of-Band Approval & SHA-256 Draft Binding Contract',
    collection: 'agent_mcp_ops',
    fiscalPeriod: 'Reference',
    docType: 'mcp-ops-contract',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'OPS-OOB-P1',
        text: '# 3-Gate Out-of-Band Approval & SHA-256 Draft Binding Contract\nHigh-impact outbound actions (emails, customer replies, production releases) require a 3-gate out-of-band approval pipeline cryptographically bound to the exact draft_sha256 digest.\n\n| Approval Gate | Required Artifact | Tamper Check | Max TTL (min) |\n| --- | --- | --- | --- |\n| Gate 1: Deterministic Draft Render | Canonical UTF-8 preview + recipients | Compute draft_sha256 digest | 30 |\n| Gate 2: Out-of-Band Human Sign-Off | Operator approval token outside LLM chat | Verify signer identity & nonce | 15 |\n| Gate 3: Pre-Send Digest Re-Hash | Final outbound payload bytes | Require final_sha256 === draft_sha256 | 5 |\n\nIf even a single byte of recipient list, subject, or body changes between human approval and dispatch, Gate 3 aborts the send immediately.',
        tables: Object.freeze([TABLES_BY_ID['tbl-oob-approval-gates']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS-OOB-P2',
        text: '## Why In-Chat Confirmations Are Insufficient\nPrompt injections embedded inside retrieved documents can spoof conversational yes-proceed text inside the LLM context window. Moving Gate 2 approval out-of-band (signed operator webhook or local CLI token) decouples human authorization from untrusted model context.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-oob-approval-sha256 (OPS-OOB-P2) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'OPS-OOB-P3',
        text: '## Canonical Serialization & Replay Protection\nDraft payloads are serialized with sorted JSON keys and normalized LF line endings prior to SHA-256 hashing. Each approval nonce is single-use and expires after 15 minutes to prevent replay attacks.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-oob-approval-sha256 (OPS-OOB-P3) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'OPS-OOB-P4',
        text: '## Fail-Closed Audit Receipt\nEvery Gate 3 pass or abort writes an immutable ledger entry containing draft_sha256, approver_id, gate_latency_ms, and final dispatch outcome without storing raw secrets.\n\n### Operational Enforcement & Audit Evidence\nRunbook record ops-oob-approval-sha256 (OPS-OOB-P4) codifies deterministic precondition checks, immutable execution logs, and strict fail-closed status transitions so automated workers never silently retry unsafe side effects. Operators inspect cryptographically hashed receipts to confirm exact payload integrity across approval and dispatch boundaries.\n\n### Incident Containment & Recovery Playbook\nWhenever downstream probes report degraded health or ambiguous lookup responses, the control plane halts outbound side effects cleanly and surfaces structured diagnostic state for operator review.\n\n### Continuous Policy Verification\nAutomated pre-merge checks validate redaction rules, scope isolation, and bounded retry ceilings on every change before deployment.',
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
        text: '# Idempotent Trusted Admission & 404 Non-Retry Fence\nCross-service task submission between an intake agent and an execution queue must survive dropped HTTP responses without creating duplicate jobs.\n\nBefore sending POST /internal/admissions, the intake agent persists a durable request_id in state DISPATCHING. If the network drops before the HTTP 200 response arrives, restart recovery queries GET /internal/admissions/{request_id}.',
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
    query: 'How do Ray Data heterogeneous CPU GPU actors and PrefixCacheAffinityRouter optimize RAG ingestion and TTFT?',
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
    label: '9. Agent Continue v5.9.1: L1–L6 Probes & 26 Tools (18+8)',
    category: 'systems-mcp',
    query: 'How do Agent Continue v5.9.1 L1–L6 diagnostics, POST /ext/self-test, and 18 core + 8 toggleable Computer Use tools isolate bridge failures?',
    recommendedMode: 'hybrid-rerank',
    recommendedStrategy: 'section-table',
    recommendedOrdering: 'edges-first',
    periodFilter: 'all',
  }),
  Object.freeze({
    id: 'preset-systems-weflow-rbac',
    label: '10. WeFlow-Harness: 4-Tier SQL RBAC & Provenance Rank',
    category: 'systems-rbac',
    query: 'Compare the 4 role tiers in WeFlow-Harness SQLite RBAC Allowed Domains and MCP tool ceilings.',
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
    label: '13. Agent MCP Ops: 3-Gate Out-of-Band SHA-256 Draft Binding',
    category: 'agent-mcp-ops',
    query: 'How does the 3-Gate Out-of-Band approval protocol bind draft_sha256 across Gate 1, Gate 2, and Gate 3?',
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
    query: 'How do Ray Data heterogeneous CPU GPU actors, Parquet decoupling, and PrefixCacheAffinityRouter cut TTFT?',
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
    query: 'Break down Horizon Photonics FY2025 capital expenditure allocation across Optical Lithography Testers, Cleanroom Optical Benches, and Sovereign Spares Depots.',
    expectedDocIds: Object.freeze(['fin-fy2025-capex-backlog']),
    expectedKeywords: Object.freeze(['310', '220', '740']),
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
    expectedKeywords: Object.freeze(['340', '71.40%', '190']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-margin-bridge-fy2025',
  }),
  Object.freeze({
    id: 'eval-22',
    category: 'fin-backlog-rpo-structured',
    query: 'Compare Booked Backlog ($M) and Recognized ($M) progression from Q1 FY2025 Ending through Q4 FY2025 Ending.',
    expectedDocIds: Object.freeze(['fin-q4-fy2025-backlog']),
    expectedKeywords: Object.freeze(['6420', '4280', '4590']),
    expectedPeriod: 'FY2025',
    answerable: true,
    structuredQueryId: 'tbl-backlog-quarterly',
  }),
  Object.freeze({
    id: 'eval-23',
    category: 'fin-rd-mask-amortization',
    query: 'How much did Horizon Photonics allocate to co-packaged silicon photonics mask sets and coherent DSP firmware in FY2025 R&D?',
    expectedDocIds: Object.freeze(['fin-fy2025-rd-amort']),
    expectedKeywords: Object.freeze(['1,420', '610', '440']),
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
    query: 'How do Contextual Retrieval headers preserve raw UTF-16 byte offsets while adding document period metadata?',
    expectedDocIds: Object.freeze(['anyscale-contextual-headers']),
    expectedKeywords: Object.freeze(['Contextual', 'UTF-16', 'parent']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-27',
    category: 'systems-agent-continue',
    query: 'How do Agent Continue v5.9.1 L1–L6 diagnostics and bounded POST /ext/self-test validate 18 core + 8 toggleable Computer Use tools?',
    expectedDocIds: Object.freeze(['sys-agent-continue-l1-l6']),
    expectedKeywords: Object.freeze(['self-test', '18 core', 'DPAPI']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-28',
    category: 'systems-weflow-rbac-table',
    query: 'Compare Allowed Domains and Allowed MCP Tools across client, welcoming, sales, and dev tiers in WeFlow-Harness.',
    expectedDocIds: Object.freeze(['sys-weflow-rbac-rag']),
    expectedKeywords: Object.freeze(['ALLOWED_DOMAINS_BY_ROLE', '34', 'SQLite']),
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
    query: 'Compare ROUGE-1 and CIDEr across Zero-Shot LLaVA-13B Base and LoRA r=32 Projector Tuned on Kvasir-VQA.',
    expectedDocIds: Object.freeze(['mm-llava-gi-lora-vqa']),
    expectedKeywords: Object.freeze(['0.648', '2.310', 'Kvasir-VQA']),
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
    query: 'Compare Verified Cases across Retrospective Developer Forum Triage and Live TechDocs Manual Audit in Northwestern Forge × Zebra.',
    expectedDocIds: Object.freeze(['pol-zebra-source-pinning']),
    expectedKeywords: Object.freeze(['54', '9', 'SHA-256']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-zebra-audit-counts',
  }),
  Object.freeze({
    id: 'eval-33',
    category: 'fin-quarterly-cadence-table',
    query: 'Compare Q1 FY2025, Q2 FY2025, Q3 FY2025, and Q4 FY2025 Fiscal Quarter Revenue ($M), Gross Margin %, and OpEx ($M) in the quarterly cadence schedule.',
    expectedDocIds: Object.freeze(['fin-fy2025-quarterly-cadence']),
    expectedKeywords: Object.freeze(['3180', '4280', '73.10%']),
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
    query: 'Compare Exposed Tools and Auth Boundary across Local Stdio CLI Server, Cloud Streamable HTTP MCP, and Read-Only Triage Profile in Universal Email MCP.',
    expectedDocIds: Object.freeze(['sys-universal-email-mcp-surface']),
    expectedKeywords: Object.freeze(['9', '27', 'PKCE']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-email-mcp-tools',
  }),
  Object.freeze({
    id: 'eval-37',
    category: 'sys-weflow-v65-table',
    query: 'Compare Target Budget and Fail-Closed Behavior for Edge Heartbeat Watchdog, Edge Bridge RAM Envelope, and Admission 404 Reconcile Fence in WeFlow-Harness v6.5.0.',
    expectedDocIds: Object.freeze(['sys-weflow-v65-ops-harness']),
    expectedKeywords: Object.freeze(['15', 'HOLD_UNKNOWN_NO_RESEND', '45']),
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
    query: 'Compare Required Artifact, Tamper Check, and Max TTL (min) across Gate 1 Deterministic Draft Render, Gate 2 Out-of-Band Human Sign-Off, and Gate 3 Pre-Send Digest Re-Hash.',
    expectedDocIds: Object.freeze(['ops-oob-approval-sha256']),
    expectedKeywords: Object.freeze(['draft_sha256', '15', 'final_sha256']),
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
    query: 'Why does production RAG enforce abstention contracts with refusalThreshold 0.14 and claim-level period verification instead of trusting top-1 cosine scores?',
    expectedDocIds: Object.freeze(['ops-abstention-contracts']),
    expectedKeywords: Object.freeze(['refusalThreshold', '0.14', 'REFUSE']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-45',
    category: 'ops-idempotent-admission',
    query: 'Why must HTTP 404 on GET /internal/admissions/{request_id} transition to HOLD_UNKNOWN_NO_RESEND instead of rotating request_id and resending?',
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
