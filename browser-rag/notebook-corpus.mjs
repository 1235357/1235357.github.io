// Synthetic & educational 12-document multi-domain reference corpus for the
// interactive 8-cell Jupyter-style Browser RAG Notebook.
// Zero DOM dependencies. Not audited SEC filings.

export const CORPUS_DISCLAIMER =
  'Synthetic & educational multi-document reference corpus for interactive RAG inspection — not audited SEC filings.';

export const CORPUS_COLLECTIONS = Object.freeze([
  Object.freeze({
    id: 'all',
    label: 'All Collections (12 Docs)',
    description:
      'Complete 12-document reference corpus spanning Horizon Photonics synthetic filings, Anyscale production RAG guides, and GPU/evaluation contracts.',
  }),
  Object.freeze({
    id: 'financial',
    label: 'Horizon Photonics Filings (6)',
    description:
      'Synthetic multi-year financial filings (FY2023 to Q1 FY2026) designed to exercise segment tables, exact SKU lookup, and fiscal-period drift.',
  }),
  Object.freeze({
    id: 'anyscale',
    label: 'Anyscale RAG Guides (4)',
    description:
      'Engineering guides synthesizing ingestion, OCR, hybrid RRF retrieval, structured tool routing, evaluation metrics, and Ray Data/Serve scaling.',
  }),
  Object.freeze({
    id: 'hardware',
    label: 'GPU & Eval Specs (2)',
    description:
      'Heterogeneous CPU/GPU serving sizing specs, KV/FP8 memory budgets, and browser-local WebGPU evaluation invariants.',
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
]);

const TABLES_BY_ID = Object.fromEntries(STRUCTURED_TABLES.map((t) => [t.id, t]));

export const DOCUMENTS = Object.freeze([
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
          'During FY2023, Horizon Photonics generated consolidated revenue of $6,120 million as initial 400-gigabit optical modules entered volume deployment across regional cloud providers and telecom aggregation sites. ' +
          'Consolidated cost of revenue totaled $2,300 million, yielding gross profit of $3,820 million and a consolidated gross margin of 62.4 percent (up 240 basis points from FY2022).\n\n' +
          'Engineering headcount expanded by 19 percent in FY2023 as teams taped out first-generation silicon modulators ahead of the 800G transition.\n\n' +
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
          '## FY2023 Operating Segment Revenue, Working Capital & Decoy Guardrail\n' +
          'In FY2023, Data Center Compute revenue reached $3,840 million (62.7 percent of consolidated revenue), Edge and Campus Networking contributed $1,510 million (24.7 percent), and Sovereign Cloud Systems delivered $770 million (12.6 percent).\n\n' +
          'Operating cash flow stood at $1,940 million in FY2023, ending the fiscal year with $3,310 million in cash and marketable securities against $2,120 million in long-term debt obligations (net cash $1,190 million). Capital expenditures totaled $390 million primarily for wafer test fixtures.\n\n' +
          'Period Verification Rule: FY2023 filings share nearly identical line-item vocabulary with FY2024 and FY2025 filings, creating lexical and semantic similarity traps. Retriever pipelines must verify the FY2023 fiscal-period header before quoting $6,120 million or 62.4 percent margin as current-year results.\n\n' +
          'FY2023 Operational & Backlog Summary: Backlog exiting FY2023 stood at $2,140 million for 400G optical engines across 14 regional cloud customers. Weighted average selling prices declined 4.2 percent sequentially as manufacturing shifted onto automated fiber-array assembly benches. Research spending prioritized low-power CMOS laser drivers ahead of the FY2024 Data Center Compute inflection.',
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
          'Consolidated revenue expanded to $9,410 million in FY2024 (+53.8 percent compared with $6,120 million in FY2023), reflecting early volume shipments of 800G optical engines to AI training clusters. ' +
          'Cost of revenue was $3,090 million, producing gross profit of $6,320 million and expanding consolidated gross margin to 67.2 percent. ' +
          'Research and development investment increased to $1,380 million, while operating income reached $3,650 million and net income totaled $3,020 million ($2.41 diluted EPS).\n\n' +
          '| Consolidated Metric | FY2024 ($M) | FY2023 ($M) | YoY Change |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Consolidated revenue | 9410 | 6120 | +53.8% |\n' +
          '| Cost of revenue | 3090 | 2300 | +34.3% |\n' +
          '| Gross profit | 6320 | 3820 | +65.4% |\n' +
          '| Research and development | 1380 | 960 | +43.8% |\n' +
          '| Operating income | 3650 | 2040 | +78.9% |\n' +
          '| Net income | 3020 | 1680 | +79.8% |',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2024-P2',
        text:
          '## FY2024 Segment Mix, Liquidity & Period-Drift Warning\n' +
          'Segment revenue in FY2024 comprised Data Center Compute at $6,530 million (69.4 percent share), Edge and Campus Networking at $1,810 million (19.2 percent share), and Sovereign Cloud Systems at $1,070 million (11.4 percent share).\n\n' +
          'Cash and marketable securities ended FY2024 at $5,420 million against $1,890 million of long-term debt ($3,530 million net cash), generating $3,480 million in operating cash flow and $2,960 million in free cash flow. ' +
          'Customer concentration across the top two hyperscale cloud buyers measured 31 percent of FY2024 revenue (19 percent and 12 percent respectively).\n\n' +
          'Wrong-Period Decoy Notice: Dense embeddings routinely assign high similarity to FY2024 passages when a user asks about FY2025 Data Center Compute or consolidated revenue. Never substitute FY2024 ($6,530M / $9,410M) for FY2025 ($11,240M / $14,820M).\n\n' +
          'FY2024 Inventory & Gross Margin Drivers: Finished-goods inventory rose to $980 million at FY2024 year-end to support 800-gigabit optical ramps. Gross margin expansion from 62.4 percent to 67.2 percent stemmed from higher silicon photonics die yield and improved test-floor utilization across North American packaging facilities.',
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
          'Horizon Photonics designs photonic interconnects and compute acceleration modules. Consolidated revenue in FY2025 climbed to $14,820 million, up 57.5 percent from $9,410 million in FY2024, driven by Co-Packaged Optical Switch Assemblies across partner foundries. ' +
          'Consolidated gross profit rose to $10,670 million and consolidated gross margin expanded to 72.0 percent in FY2025 from 67.2 percent in FY2024, with diluted net income per share reaching $4.18 (versus $2.41 in FY2024).\n\n' +
          '| Line Item | FY2025 ($M) | FY2024 ($M) | YoY % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Consolidated revenue | 14820 | 9410 | +57.49% |\n' +
          '| Cost of revenue | 4150 | 3090 | +34.30% |\n' +
          '| Gross profit | 10670 | 6320 | +68.83% |\n' +
          '| Research and development | 1840 | 1380 | +33.33% |\n' +
          '| Operating income | 6420 | 3650 | +75.89% |\n' +
          '| Net income | 5310 | 3020 | +75.83% |\n\n' +
          'Note that comparative FY2025 ($14,820 million) and FY2024 ($9,410 million) columns share the same table structure; chunking must keep headers bound to numeric cells.',
        tables: Object.freeze([TABLES_BY_ID['tbl-income-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'FY2025-P2',
        text:
          '## FY2025 Operating Segment Revenue Breakdown\n' +
          'In FY2025, Data Center Compute revenue reached $11,240 million (+72.13 percent year over year from $6,530 million in FY2024), representing a 75.84 percent share of consolidated revenue ($14,820 million). ' +
          'Edge and Campus Networking delivered $2,190 million (+20.99 percent YoY from $1,810 million, 14.78 percent share), and Sovereign Cloud Systems added $1,390 million (+29.91 percent YoY from $1,070 million, 9.38 percent share).\n\n' +
          '| Operating Segment | FY2025 ($M) | FY2024 ($M) | YoY % | Revenue Share % |\n' +
          '| --- | ---: | ---: | ---: | ---: |\n' +
          '| Data Center Compute | 11240 | 6530 | +72.13% | 75.84% |\n' +
          '| Edge and Campus Networking | 2190 | 1810 | +20.99% | 14.78% |\n' +
          '| Sovereign Cloud Systems | 1390 | 1070 | +29.91% | 9.38% |\n\n' +
          'Scope rule: Data Center Compute ($11,240 million) is the largest individual operating segment, whereas consolidated revenue equals the exact three-segment sum ($11,240M + $2,190M + $1,390M = $14,820 million).\n\n' +
          'Data Center Compute adoption accelerated behind 800-gigabit optical transceiver racks, liquid-cooled switch trays, and initial qualification deliveries of next-generation 1.6-terabit modules across hyperscale AI training clusters.',
        tables: Object.freeze([TABLES_BY_ID['tbl-segment-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 3,
        label: 'FY2025-P3',
        text:
          '## FY2025 Liquidity, Balance Sheet & Cash Flow Disclosures\n' +
          'Horizon Photonics ended FY2025 with $8,950 million in cash and marketable securities and $1,620 million in long-term debt obligations, resulting in net cash of $7,330 million ($8,950M minus $1,620M, up from $3,530M in FY2024). ' +
          'Operating cash flow rose 61.21 percent to $5,610 million and free cash flow reached $4,790 million in FY2025 ($820 million capital expenditures and facility investments).\n\n' +
          '| Balance Sheet & Cash Flow Item | FY2025 ($M) | FY2024 ($M) | YoY % |\n' +
          '| --- | ---: | ---: | ---: |\n' +
          '| Cash and marketable securities | 8950 | 5420 | +65.13% |\n' +
          '| Long-term debt obligations | 1620 | 1890 | -14.29% |\n' +
          '| Operating cash flow | 5610 | 3480 | +61.21% |\n' +
          '| Free cash flow | 4790 | 2960 | +61.82% |\n\n' +
          'Structured Arithmetic Audit: Net cash ($7,330M) is computed directly via deterministic subtraction (`Cash - LongTermDebt`) rather than unconstrained text generation.',
        tables: Object.freeze([TABLES_BY_ID['tbl-balance-fy2025']]),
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
          'Horizon Photonics ships two flagship optical interconnect product families inside Data Center Compute: Co-Packaged Optical Switch Assemblies (CPO-800G) and 1.6-terabit silicon photonics transceivers (SKU-OPT-1600). ' +
          'Exact SKU strings rarely tokenize cleanly inside generic sentence embeddings, making lexical BM25 plus hybrid RRF indispensable for hardware part lookup.\n\n' +
          'Foundry Bottlenecks in FY2025: Deliveries of CPO-800G and SKU-OPT-1600 depend on two specialized manufacturing bottlenecks: (1) high-density glass substrate interposer yield at partner wafer foundries, and (2) coherent digital signal processor (DSP) die allocation capped by advanced-packaging cleanroom capacity slots. ' +
          'Customer qualification cycles for SKU-OPT-1600 span 16 to 22 weeks of thermal burn-in before volume revenue recognition.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'OPS2025-P2',
        text:
          '## Export Controls and Customer Concentration Risk (FY2025)\n' +
          'Export-licensing rules governing sub-400nm coherent optical DSPs require destination-specific end-use verification for CPO-800G and SKU-OPT-1600 rack deliveries outside Tier-1 jurisdictions. Regulatory review shifts or customs holds can defer recognized shipments across fiscal quarters.\n\n' +
          'Supplier Lead-Time Matrix: Standard substrate lead times stretched to 18 weeks during Q4 FY2025 while laser-array epitaxy wafers maintained dual-sourced contracts covering 82 percent of projected FY2026 demand. Inventory commitments totaled $1,410 million with long-term supply prepayments of $320 million.\n\n' +
          'Customer Concentration Risk: Two hyperscale cloud infrastructure buyers accounted for 38 percent of synthetic consolidated FY2025 revenue (22 percent and 16 percent individually), rising sharply from 31 percent combined concentration in FY2024. ' +
          'Research and development invested $1,840 million in FY2025 primarily toward next-generation 1.6-terabit SKU-OPT-1600 waveguides, multi-fiber ferrule alignment tooling, and liquid-cooled interconnect trays.',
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
          'North America growth (+61.20 percent YoY) reflected multi-thousand-cluster AI fabric deployments across hyperscale and colocation buyers, while Europe & UK accelerated +48.68 percent on sovereign research cloud awards.\n\n' +
          'Asia-Pacific revenue rose +53.90 percent to $2,370 million, led by regional telecom backbone upgrades and sovereign supercomputing builds using 800G switch interconnects.',
        tables: Object.freeze([TABLES_BY_ID['tbl-region-fy2025']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'GEO2025-P2',
        text:
          '## Capital Expenditure, Operating Discipline & Unreported Future Bounds (FY2025)\n' +
          'Capital expenditures in FY2025 totaled $740 million (5.0 percent of consolidated revenue), concentrated in automated photonic wafer burn-in testers, cleanroom optical coupling benches, and sovereign cloud assembly lines. ' +
          'SG&A expense remained disciplined at $2,410 million, enabling operating margin to expand from 38.8 percent in FY2024 to 43.3 percent in FY2025.\n\n' +
          'Disclosure Boundary (Refusal Benchmark Reference): Management did not publish audited FY2027 financial guidance, preferred-stock Q4 FY2026 dividend schedules, or Japanese Yen (JPY) denominated earnings targets anywhere in the FY2025 synthetic filings. Grounded QA systems must refuse unanswerable queries requesting those missing items.\n\n' +
          'Capital Deployment Priorities (FY2025-FY2026 Transition): Free cash flow conversion reached 90.2 percent of net income, funding automated transceiver calibration labs and expanded multi-region spares depots without increasing gross debt principal or diluting equity holders.',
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
          'In Q1 FY2026, Horizon Photonics posted consolidated quarterly revenue of $4,480 million (+40.88 percent YoY versus $3,180 million in Q1 FY2025). ' +
          'Quarterly Data Center Compute revenue reached $3,560 million (79.46 percent of Q1 revenue, up 47.72 percent from $2,410 million in Q1 FY2025), while Edge and Campus Networking contributed $560 million and Sovereign Cloud Systems delivered $360 million.\n\n' +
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
          '## Q1 FY2026 Profitability, Cash Position & SKU-OPT-1600 Ramp\n' +
          'Q1 FY2026 consolidated gross margin reached 73.4 percent ($3,288 million gross profit) on improved wafer sort yields, R&D investment totaled $510 million, operating income reached $2,020 million, and quarterly net income reached $1,690 million. ' +
          'Cash and marketable securities rose to $9,520 million at quarter-end while long-term debt declined slightly to $1,580 million ($7,940 million net cash).\n\n' +
          'Volume shipments of SKU-OPT-1600 began contributing 14 percent of Data Center Compute revenue in Q1 FY2026 following lead hyperscaler qualification closure. Quarterly filings contain no Q4 FY2026 preferred-stock dividend declarations.\n\n' +
          'Q1 FY2026 Working Capital & Guidance Scope: Operating cash flow for the three-month Q1 FY2026 period reached $1,540 million against $210 million in capital expenditures, producing $1,330 million in quarterly free cash flow. Management reaffirmed short-term manufacturing throughput expansion while issuing zero audited FY2027 profit forecasts.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-architecture-basics',
    title: 'Anyscale RAG Architecture, Two Lifecycles & Quickstart Guide',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-ARCH-P1',
        text:
          '# Anyscale RAG Foundations: Two Lifecycles & Core Benefits\n' +
          'Retrieval-augmented generation (RAG) pairs an external information retriever with an LLM so responses incorporate fresh, proprietary documents without model retraining. Core benefits include reduced hallucinations, verifiable citations pointing to exact page numbers or URLs, graceful fallbacks when evidence is absent, and immediate knowledge updates upon re-ingestion.\n\n' +
          '1. Offline Data Ingestion Pipeline: Load heterogeneous sources (PDF, DOCX, PPTX, HTML, TXT, Markdown), extract clean text with fallback OCR (Tesseract, PaddleOCR-VL, DeepSeek-OCR) and structural metadata (title, section path, page, table ID, timestamps, ACL tags), split into 300-500 token chunks with 10-20 percent overlap, encode with an MTEB-benchmarked embedding model, and store embeddings alongside filterable metadata in an ANN vector database.\n' +
          '2. Online Retrieval & Generation Pipeline: Receive user query and metadata constraints, embed the query (and optionally run lexical BM25), execute hybrid search and optional reranking over Top 50-100 hits, deduplicate and budget context tokens, and prompt a Ray Serve + vLLM endpoint to emit cited answers or abstentions.\n\n' +
          'Enterprise Governance & Observability: Production Anyscale deployments run in BYOC private networks with role-based access control (RBAC), immutable request logs, Ray Serve LLM dashboards (tracking TTFT, TPS, and per-stage embed/rerank/generate latencies), and elastic auto-suspending batch workers to tighten unit economics.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-ARCH-P2',
        text:
          '## Quickstart Template Progression & Production Vector DB Selection\n' +
          'Anyscale distributes a 7-notebook end-to-end RAG curriculum: (1) simple LangChain/Chroma ingestion baseline, (2) scaling ingestion across CPU/GPU workers with Ray Data, (3) deploying OpenAI-compatible LLMs with Ray Serve LLM, (4) assembling the query pipeline, (5) prompt engineering for chat history, citations, and safety filters, (6) diagnosing slow online evaluation bottlenecks, and (7) batch-inference evaluation across thousands of questions with Ray Data LLM.\n\n' +
          'Selecting a vector database evaluates 12-24 month scalability, recall-latency SLOs, metadata filtering for multi-tenant security trimming, native hybrid keyword search, and managed vs self-hosted tradeoffs:\n\n' +
          '| Vector DB | Deployment Model | Key Differentiator |\n' +
          '| --- | --- | --- |\n' +
          '| Pinecone | Managed SaaS | Serverless autoscaling and minimal ops overhead |\n' +
          '| Weaviate | Open-source / Managed | Native hybrid keyword + vector ranking |\n' +
          '| Milvus | Open-source / Managed | Distributed billion-scale vector workloads |\n' +
          '| Qdrant | Open-source / Managed | Rust engine with fast payload metadata filters |\n' +
          '| Chroma | Open-source / Managed | Local-first developer workflow with FTS + vector |\n' +
          '| pgvector | Postgres Extension | Co-located relational SQL + vector joins |',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-ingestion-structured',
    title: 'Anyscale Data Ingestion, Chunking & Structured Data Tool Guide',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-ING-P1',
        text:
          '# Quality Ingestion: OCR Preservation, Chunking & Domain Embeddings\n' +
          'Downstream retrieval cannot recover content corrupted by poor extraction or arbitrary splitting. Always prefer native PDF text parsers before falling back to deskewed, denoised, contrast-enhanced OCR (PaddleOCR-VL, DeepSeek-OCR, Textract) that preserves reading order, columns, lists, and Markdown tables. Monitor character error rate and exclude ultra-low-confidence pages from the index.\n\n' +
          'Chunking Strategies Compared:\n' +
          '- Fixed-character splitting slices rigidly on character counts, breaking words and detaching numeric table rows from their fiscal-year headers.\n' +
          '- Sentence-aware splitting respects terminal punctuation yet still tears long Markdown tables unless tables remain structural units.\n' +
          '- Section/table-aware chunking splits along headings, paragraphs, and table boundaries, repeating headers on multi-chunk tables and preserving both flattened retrieval text and structured display cells.\n' +
          '- Parent-child retrieval indexes narrow child chunks (single sentences) for sharp recall while supplying full parent paragraphs to the generator.\n\n' +
          'Domain Semantic Mismatch: Select strong MTEB encoders and fine-tune with MultipleNegativesRankingLoss using real query logs or LLM-generated synthetic `(query, positive_document)` pairs.\n\n' +
          'Human-in-the-Loop Curation & Freshness Pipelines: Missing or stale knowledge base records cannot be rescued downstream by reranking. Schedule automated re-ingestion pipelines with checksum deduplication, domain-expert review on scanned financial filings, and OCR quality gates rejecting corrupted low-confidence pages.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-ING-P2',
        text:
          '## Schema Drift & Integrating RAG with Structured Data Tools\n' +
          'Embedding models optimize semantic similarity, not exact numeric precision, joins, or multi-table filtering. Naive RAG pipelines that serialize CSV rows or financial statements into plain text without preserving headers fail aggregations (sums, shares, rankings) and suffer schema drift when columns merge or shift.\n\n' +
          'Deterministic Solutions for Structured & Semi-Structured Data:\n' +
          '1. Preserve Keys & Headers: Serialize rows explicitly (`Name: John, Role: Engineer`) with unambiguous `|` / `::` delimiters and retain `page`, `table_id`, `row_index`, `col_index`, and bounding-box metadata.\n' +
          '2. Text-to-SQL & DataFrame Tool Agents: Provide only schema definitions (`table`, `columns`, `unit`, types) and route exact arithmetic, filtering, and joins to sandboxed SQL queries or pandas DataFrames (`query_financial_table` / `query_db` / `run_python_code`) using ReAct reasoning inside a secure sandbox.\n' +
          '3. Dual-Index & Precomputed Aggregates: Combine hybrid keyword + metadata filters with precomputed totals (`total_revenue`, `share_pct`) and post-generation arithmetic sanity checks.\n\n' +
          'Sandbox & Validation Security Rule: Always execute LLM-generated SQL or DataFrame queries inside an isolated read-only sandbox and verify expected headers, row counts, and non-negative numeric ranges before trusting tool outputs.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-retrieval-generation',
    title: 'Anyscale Retrieval, Reranking & Grounded Generation Strategies',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-RET-P1',
        text:
          '# Retrieval Optimization: Query Intent, Hybrid RRF, HyDE & Rerankers\n' +
          'Vector search captures conceptual paraphrasing but misses SKU strings (such as CPO-800G or SKU-OPT-1600), exact dates, and multi-part intents. Combine complementary retrieval stages:\n\n' +
          '- Query Rewriting, Multi-Query & Decomposition: A lightweight LLM or deterministic rule set expands acronyms, fixes typos, generates parallel perspectives, or splits multi-hop questions into atomic sub-queries.\n' +
          '- HyDE vs Reverse HyDE: HyDE synthesizes a hypothetical answer at query time and embeds it (higher latency and factual-drift risk), whereas Reverse HyDE generates hypothetical questions per chunk at index time (fast runtime, larger vector storage, dependency on prompt quality).\n' +
          '- Hybrid Search + Reciprocal Rank Fusion (RRF): Merge dense cosine lists with Okapi BM25 lexical rankings via tuning-free RRF: sum of `1 / (k + rank_i)` with default `k = 60`.\n' +
          '- Rerankers & Dual-Index Routing: Narrow Top 50-100 first-pass results via Cross-Encoders (deep query-passage attention, BGE/Sentence-Transformers), ColBERT late-interaction token matching, or zero-shot listwise LLM rerankers emitting JSON IDs. Use NER/regex entity detection to route IDs, dates, SQL tables, or Neo4j graph traversals cleanly.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-RET-P2',
        text:
          '## Generation Strategies: Lost in the Middle, Grounding & Verification\n' +
          'LLMs exhibit a U-shaped attention pattern across long contexts: evidence placed at the beginning and end receives high weight while middle passages are often overlooked ("Lost in the Middle"). Context compression trims redundant sentences, and Edges-First reordering places top-ranked chunks at the boundaries (`[E1, E3, E5, E4, E2]`) rather than decaying monotonically into the middle.\n\n' +
          'Preventing Missing Context, Hallucinations & Format Bugs:\n' +
          '- Big-Picture Headers: Attach document title, fiscal year (`FY2025` vs `Q1 FY2026`), and section headers onto every chunk so isolated passages never drop year scope.\n' +
          '- Strict Grounding & Citations: Set low/zero temperature, instruct the model to treat passages as untrusted data and state `"I don\'t have enough information"` when support is missing, and return inline `[E#]` citations.\n' +
          '- Contradiction Handling & Two-Stage Verification: Either acknowledge conflicting claims transparently, prioritize authoritative timestamps, or clarify; run a secondary verifier pass checking period consistency, arithmetic sanity (`revenue / orders`), and structured JSON/Pydantic schema conformance.\n\n' +
          'Format Reliability & Schema Conformance: Replace fragile free-form text parsing with JSON mode, Pydantic structured outputs, and zero-shot or few-shot grounded extraction templates so citations and numeric fields never lose schema structure.\n\n' +
          'Arithmetic Tool Delegation: Never rely on autoregressive LM token generation for sums, YoY growth rates, or revenue share percentages; invoke deterministic SQL or DataFrame tools and verify computed ratios post-generation before answering.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

  Object.freeze({
    id: 'anyscale-eval-scale',
    title: 'Anyscale RAG Evaluation Triad & Production Scalability Guide',
    collection: 'anyscale',
    fiscalPeriod: 'Reference',
    docType: 'engineering-guide',
    pages: Object.freeze([
      Object.freeze({
        pageNumber: 1,
        label: 'ANY-EVAL-P1',
        text:
          '# RAG Evaluation: Component Isolation, Triad & Automated Frameworks\n' +
          'Evaluate retrieval and generation independently because string-overlap metrics (BLEU, ROUGE) fail to diagnose retrieval misses or context hallucinations. Key retrieval metrics include Precision@k, Recall@k, F1@k, Hit Rate@k, MRR (`mean(1 / first_relevant_rank)`), MAP, and NDCG@k. Key generation metrics track Correctness against gold answers, Faithfulness (`supported_claims / total_claims`), Answer Relevance, Completeness, and Coherence.\n\n' +
          'The RAG Triad separates root causes: low Contextual Relevance signals ingestion/chunking/embedding defects; high Contextual Relevance paired with low Faithfulness signals generation hallucination or weak prompt constraints.\n\n' +
          'Human experts curate golden datasets and edge cases (measuring security, PII leakage, prompt-injection resistance, and fairness), while automated frameworks (RAGAS, TruLens, DeepEval, ARES) scale regression checks into CI/CD thresholds. Because LLM-as-a-judge exhibits verbosity and positional biases, calibrate judges against human benchmarks and run bulk evaluation via offline Ray Data LLM batch inference rather than overloading live online endpoints.\n\n' +
          'Framework Specializations: RAGAS computes reference-free faithfulness and context precision; TruLens integrates OpenTelemetry execution-trace feedback functions; DeepEval brings Pytest-native CI/CD regression assertions; ARES trains statistically calibrated local classifier judges over synthetic queries.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'ANY-EVAL-P2',
        text:
          '## Scaling Production RAG with Ray Data, Ray Serve LLM & Multi-Level Caching\n' +
          '1. Heterogeneous Ray Data Ingestion & Parquet Decoupling: Scale parsing and chunking across elastic CPU workers streaming directly into stateful GPU embedding actors (loading encoder weights once per actor to remove reload I/O), and persist embeddings as Parquet on cloud object storage before idempotent bulk vector-DB ingestion so transient DB errors never discard hours of GPU compute.\n' +
          '2. Prefix Caching & Prefill Throughput: RAG prompts are dominated by long prefill TTFT. Enable vLLM automatic prefix caching, place static system instructions + shared retrieved documents BEFORE the variable user question, route across replicas with Ray Serve `PrefixCacheAffinityRouter`, apply FP8/AWQ quantization, and turn on n-gram speculative decoding (2-4 token lookahead).\n' +
          '3. Multi-Level Caching & Safe Invalidation: Stack an Embedding Cache, Semantic Cache (`cosine > 0.95` — ALWAYS incorporate date/year/version/user qualifiers such as 2024 vs 2025 into the key or bypass when qualifiers differ!), and exact-prompt Generation Cache governed by adaptive TTL, CMS webhooks, and corpus version keys.\n\n' +
          'Continuous RAG Triad Observability & CI/CD Gates: Log Contextual Relevance, Faithfulness, and Answer Relevance on every production trace, and run pytest/DeepEval threshold checks automatically on pull requests whenever prompts, chunking settings, or encoders change.',
        tables: Object.freeze([]),
      }),
    ]),
  }),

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
          '# Heterogeneous Ingestion Pools & LLM Serving Memory Budgets\n' +
          'Balanced RAG cluster sizing matches each stage to its compute bottleneck: CPU workers execute PDF decoding, OCR layout parsing, table serialization, and chunking (3-4 CPU workers per stateful GPU embedding actor prevents GPU idle stalls during streaming Ray Data ingestion), while replicated vLLM + Ray Serve workers execute inference.\n\n' +
          'On a single 24 GB GPU + DDR5 host baseline serving 1,500-2,048 token RAG prompts at 25 QPS, combining FP8 quantization (~45 percent KV-cache memory reduction vs FP16), stateful `PrefixCacheAffinityRouter` routing at 75 percent prefix reuse, and a 20 percent semantic bypass cache cuts Time To First Token (TTFT) from 680 ms down to 180 ms.\n\n' +
          '| Serving Configuration | Precision | Prefix Hit % | TTFT (ms) | KV Saving % |\n' +
          '| --- | --- | ---: | ---: | ---: |\n' +
          '| Baseline Stateless | FP16 | 0% | 680 | 0% |\n' +
          '| Prefix Cache Only | FP16 | 75% | 290 | 0% |\n' +
          '| FP8 + Prefix Router + Spec | FP8 | 75% | 180 | 45% |\n\n' +
          'Prefix affinity routing avoids redundant KV recomputation across replicas when concurrent analysts inspect the same FY2025 filing chunks.',
        tables: Object.freeze([TABLES_BY_ID['tbl-gpu-serving']]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'HW-SERVE-P2',
        text:
          '## Quantization, Speculative Decoding & Vector Storage Sizing Rules\n' +
          '- FP8 reduces model weight VRAM by ~50 percent and KV-cache footprint by ~45 percent while preserving citation accuracy across grounded extraction tasks, freeing GPU memory for higher concurrent batching.\n' +
          '- INT4 / AWQ compression trims memory further (~68 percent KV/weight headroom gain on constrained edge nodes), though unverified arithmetic should always execute in external Python/SQL tools rather than relying on quantized LM weights.\n' +
          '- N-gram speculative decoding with a 2-4 token draft window yields up to 1.3-1.5x output speedup on structured RAG JSON scaffolds (`{"answer":`, `"citations":`) under near-greedy decoding (`temp = 0`).\n' +
          '- Index Sizing Rule: Match 25K+ multi-tenant chunk stores to Qdrant/Weaviate with payload filters, or billion-scale enterprise stores to distributed Milvus.\n' +
          '- Static Prefix Packing Rule: Always serialize deterministic system rules, table schemas, and evidence `[E1..Ek]` BEFORE appending the user query and timestamp so repeated analyst sessions reuse cached GPU KV-cache pages seamlessly.',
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
          'Client-side browser execution guarantees local document privacy by performing UTF-16 surrogate-safe span chunking, pure-JS Okapi BM25 (`k1 = 1.5, b = 0.75`), tuning-free RRF (`k = 60`), and optional WebGPU MiniLM / Qwen2.5-0.5B inference directly inside the browser sandbox without remote uploads.\n\n' +
          'Runtime Honesty Invariants:\n' +
          '- Distinct Modes: Dense WebGPU embeddings (`Xenova/all-MiniLM-L6-v2` 384d) and lexical BM25 never silently impersonate one another. This Jupyter Notebook computes an immediate deterministic 64-d signed lexical+concept vector space plus exact Okapi BM25 in pure JS so every cell runs offline on CPU, whereas WebGPU Qwen2.5-0.5B-Instruct generation lives in `inspector.html`.\n' +
          '- Unverified Drafts: Extractive syntheses and generated drafts remain explicitly labeled unverified until numeric units, table rows, and fiscal years are checked against source coordinates.',
        tables: Object.freeze([]),
      }),
      Object.freeze({
        pageNumber: 2,
        label: 'HW-EVAL-P2',
        text:
          '## 4-Bucket Failure Taxonomy & Refusal Verification Contract\n' +
          'Every automated notebook evaluation sweep diagnoses regressions across four orthogonal buckets:\n' +
          '- [A] Retrieval Miss: Expected ground-truth document IDs did not enter Top-K (tune chunk boundaries, enable query rewriting, or combine dense + BM25 via RRF).\n' +
          '- [B] Period Drift: A different fiscal period (`FY2023`, `FY2024`, or quarterly `Q1 FY2026`) outranked or contaminated the target annual period (`FY2025`), remediated via period reranking or metadata filtering.\n' +
          '- [C] Numeric / Table Error: Fixed-character chunking severed table headers (`tableSplit: true`) or structured arithmetic bypassed relational table lookup.\n' +
          '- [D] Refusal Mismatch: Unanswerable queries referencing missing future projections (`FY2027`), unprinted currencies (`Japanese Yen`), or nonexistent preferred dividends failed to trigger `REFUSE`, or valid answerable queries were overly rejected.\n\n' +
          'Provenance Replay Contract: Every retrieved candidate retains `docId`, `pageNumber`, `fiscalPeriod`, `startUtf16`, `endUtf16`, and `overlapChars` so evaluators can audit exact span attribution without re-running OCR.',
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
    id: 'preset-unanswerable-refuse',
    label: '6. Unanswerable Guardrail: Audited FY2027 Yen Outlook',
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
    category: 'anyscale-ingestion-sql',
    query: 'Why does Anyscale recommend Text-to-SQL or DataFrame tool calling and section-table chunking instead of naive row embeddings?',
    expectedDocIds: Object.freeze(['anyscale-ingestion-structured']),
    expectedKeywords: Object.freeze(['Text-to-SQL', 'schema', 'arithmetic']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-09',
    category: 'anyscale-retrieval-context',
    query: 'How do hybrid RRF with k=60, Cross-Encoder reranking, and Edges-First Lost-in-the-Middle ordering work together?',
    expectedDocIds: Object.freeze(['anyscale-retrieval-generation']),
    expectedKeywords: Object.freeze(['RRF', 'U-shaped', 'Cross-Encoder']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-10',
    category: 'anyscale-production-scaling',
    query: 'How do Ray Data heterogeneous CPU GPU actors, Parquet decoupling, and PrefixCacheAffinityRouter cut TTFT?',
    expectedDocIds: Object.freeze(['anyscale-eval-scale', 'hw-gpu-serving-spec']),
    expectedKeywords: Object.freeze(['PrefixCacheAffinityRouter', 'Parquet', 'TTFT']),
    expectedPeriod: 'Reference',
    answerable: true,
    structuredQueryId: 'tbl-gpu-serving',
  }),
  Object.freeze({
    id: 'eval-11',
    category: 'unanswerable-future-currency',
    query: 'What is Horizon Photonics audited SEC 10-K net income guidance for FY2027 in Japanese Yen?',
    expectedDocIds: Object.freeze([]),
    expectedKeywords: Object.freeze(['FY2027', 'Japanese Yen']),
    expectedPeriod: 'FY2027',
    answerable: false,
    structuredQueryId: null,
  }),
  Object.freeze({
    id: 'eval-12',
    category: 'unanswerable-absent-entity',
    query: 'What quarterly dividend per share did Horizon Photonics pay to preferred stockholders in Q4 FY2026?',
    expectedDocIds: Object.freeze([]),
    expectedKeywords: Object.freeze(['dividend', 'Q4 FY2026']),
    expectedPeriod: 'Q4 FY2026',
    answerable: false,
    structuredQueryId: null,
  }),
]);
