// Synthetic & educational 20-document multi-domain reference corpus for the
// interactive 8-cell Jupyter-style Browser RAG Notebook.
// Zero DOM dependencies. Not audited SEC filings.

export const CORPUS_DISCLAIMER =
  'Synthetic & educational multi-document reference corpus for interactive RAG inspection — not audited SEC filings.';

export const CORPUS_COLLECTIONS = Object.freeze([
  Object.freeze({
    id: 'all',
    label: 'All Collections (24 Docs)',
    description:
      'Complete 24-document reference corpus spanning Horizon Photonics filings, Anyscale production RAG guides, GPU/network/eval specs, and governance policies.',
  }),
  Object.freeze({
    id: 'financial',
    label: 'Horizon Photonics Filings (8)',
    description:
      'Synthetic multi-year financial filings (FY2023 to Q1 FY2026), debt covenants, and FY2025 capex schedules exercising segment tables, SKUs, and period drift.',
  }),
  Object.freeze({
    id: 'anyscale',
    label: 'Anyscale RAG Guides (6)',
    description:
      'Engineering guides covering lifecycles, RAG vs fine-tuning, OCR/chunking, hybrid RRF + reranking, structured SQL tools, eval triad, observability, and Ray scaling.',
  }),
  Object.freeze({
    id: 'hardware',
    label: 'GPU & Eval Specs (5)',
    description:
      'Heterogeneous CPU/GPU serving sizing, quantization tradeoffs, cluster telemetry, RDMA optical fabric benchmarks, and browser-local WebGPU evaluation invariants.',
  }),
  Object.freeze({
    id: 'policy',
    label: 'Governance, Security & SLA (5)',
    description:
      'Audit provenance rules, PII redaction & prompt-injection guardrails, optical procurement SLAs, semantic cache invalidation, and pre-deploy release gates.',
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
          'Zero-downtime rolling schema migrations alias live vector read endpoints cleanly while background workers backfill newly added metadata payload columns.',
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
          'Telemetry dashboards surface separate latency and error counters for parsing, chunking, retrieval fusion, reranking, and verified synthesis.',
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
          'Hierarchical section breadcrumb strings (`H1 > H2 > H3`) preserve narrative hierarchy even when narrow table notes sit three pages downstream of the opening summary.',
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
          'Incremental document ingestion records character span offsets faithfully so client highlights match exact source text across re-parses.',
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
          'Structured JSON schema enforcement guarantees three consistent output fields (`answer`, `citations`, `insufficient_evidence`) without free-form markdown hallucinations.',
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
          'Automated score explainers decompose every Top-K item into per-term BM25 weights, 64-d signed dense dimensions, and RRF rank contributions.',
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
          'Version-stamped cache keys let teams cut over rebuilt vector indexes atomically without stale-read race windows.',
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
          'Separating online telemetry latency from offline Ray Data batch scoring allows overnight multi-thousand-query sweeps without degrading interactive analyst TTFT.',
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
          'Pairing relational schema lookup with unstructured risk commentary lets one unified interface explain both exact totals and underlying operational bottlenecks.',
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
          'Partition manifest checksums verify every 64-d or 384-d vector batch before switching read-alias pointers onto refreshed index segments.',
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
          'Thermal and power budgets scale cleanly across 16-to-128 replica clusters when stateful prefix routers isolate tenant traffic cleanly per virtual host.',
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
          'Interactive kernel status telemetry reports exact chunk count, active slicing strategy, index dimensions, and millisecond runtime across every user interaction.',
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
          'Proactive thermal derating alerts trigger preventive optical transceiver laser bias adjustments whenever rack cooling delta-T drifts past 11 degrees Celsius.',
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
          'Optical power margin monitoring logs micro-watt transceiver drift continuously so scheduled maintenance replaces aging lasers before bit-error escalation occurs.',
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
          'Calibration corpora blend tabular financial filings with multi-paragraph engineering policies so quantized activation ranges avoid clipping large dollar amounts.',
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
          'Sensitive verification judges and grounding passes stay pinned at FP8 or BF16 while bulk classification runs safely at INT4.\n\n' +
          'Automated VRAM budget planners allocate safety headroom for dynamic KV cache bursts before admitting concurrent multi-document comparison queries.\n\n' +
          'PagedAttention slab allocators defragment uneven context sequence lengths dynamically so zero contiguous memory fragmentation stalls small 8 GB edge GPUs.',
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
          'Immutable content-hash pins allow auditors to replay identical chunking and retrieval scores months after a compliance review closes.',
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
          'Archival compliance bundles encrypt frozen corpus snapshots together with chunk-offset manifests for seven-year regulatory inspection readiness.',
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
          'Pre-ingestion filename sanitization strips unsafe path characters cleanly while reporting upload parsing status through safe DOM text nodes.',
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
          'Blocked sandbox SQL attempts log full AST failure codes without reflecting sensitive table internals back to untrusted callers.',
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
          'Strict error boundary handlers report corrupt PDF byte streams gracefully without crashing UI event listeners or leaking worker threads.',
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
          'Automated telemetry self-checks confirm that zero inline styles, script blocks, or third-party script domains execute inside the local browser notebook runtime.',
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
          'Qualified alternate packaging suppliers maintain pre-validated thermal test fixtures ready for rapid wafer lot transfer.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'POL-PROC-P2',
        text:
          '## Sub-400nm Export-Control Review & 72-Hour Hold Escalation\n' +
          'Shipments of sub-400nm coherent DSP racks outside pre-cleared jurisdictions trigger automated 72-hour compliance review holds prior to bonded warehouse release.\n\n' +
          'Logistics partners must log destination end-use certificates against each serialized optical rack bill of lading.\n\n' +
          'Hold notifications automatically pause quarterly revenue recognition workflows until trade compliance sign-off lands cleanly.',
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
          'Secondary packaging contractors maintain parallel thermal-shock test capacity qualified for CPO-800G and SKU-OPT-1600 optical transceiver families.',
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
          'Adaptive TTL tiers separate static historical archives (24-hour TTL) from live interim earnings filings (5-minute TTL).',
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
          'Key-version epoch counters replicate across regional Redis clusters in sub-second gossip bursts so stale FY2024 passages never leak into FY2025 endpoints.',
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
          'Automated canary suites verify zero stale period reads across FY2023, FY2024, FY2025, and Q1 FY2026 namespaces before releasing cache schema changes.',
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
          'Sovereign research customers increased multi-year spare transceiver commitments by 44 percent during late FY2025 as national GPU centers locked in optical delivery windows.',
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
          'Accelerated tax depreciation incentives across sovereign packaging lines partially offset incremental cash tax outflows generated by record FY2025 operating profits.',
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
          'Per-query token counters audit exact prompt-budget headroom across retrieved context windows so latency SLOs stay bounded under multi-document synthesis bursts.',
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
          'Integrated optical transimpedance amplifiers minimize thermal crosstalk across densely packed 64-port liquid-cooled switch blades carrying dual-rail RoCEv2 collective traffic.',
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
          'Co-designed Congestion Control keeps sustained RoCEv2 bisection utilization above 94 percent without head-of-line blocking during concurrent RAG inference.',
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
          'Deterministic RDMA flow pacing prevents storage backfill checkpoints from colliding with sub-200-ms interactive user prefill windows.',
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
          'Cross-tenant access control assertions verify restricted board memos remain invisible under direct lexical keyword probes from unprivileged tokens.',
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
          'Progressive traffic shifting preserves live in-flight user WebSockets while gracefully draining deprecated index versions without connection drops.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 4,
        label: 'POL-GATE-P4',
        text:
          '## Post-Incident Causal Review & 《学习观》 Pattern Transfer Ledger\n' +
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
]);
