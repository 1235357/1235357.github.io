// Independent expectations for the shipped questions. Keep these values
// separate from lookup, passage text and table rows. Edit only after checking
// the sample on the stated page or the corresponding project source.
// A passing row says nothing about the rest of the generated text.
const EXPECTED = {
  'eval-01': {
    origin: 'synthetic', table: 'tbl-segment-fy2025',
    doc: 'fin-fy2025-10k', page: 2, rowHeader: "Operating Segment",
    cells: [
      ["Data Center Compute", "FY2025 ($M)", 11240],
      ["Edge and Campus Networking", "FY2025 ($M)", 2190],
      ["Sovereign Cloud Systems", "FY2025 ($M)", 1390],
    ],
    metrics: [["Sum of FY2025 ($M)", "$14,820M"], ["Data Center Compute Share (FY2025)", "75.84%"]],
  },
  'eval-02': {
    origin: 'synthetic', table: 'tbl-income-fy2025',
    doc: 'fin-fy2025-10k', page: 1, rowHeader: "Line Item",
    cells: [
      ["Consolidated revenue", "FY2025 ($M)", 14820],
      ["Consolidated revenue", "FY2024 ($M)", 9410],
      ["Net income", "FY2025 ($M)", 5310],
      ["Net income", "FY2024 ($M)", 3020],
    ],
  },
  'eval-03': {
    origin: 'synthetic', table: 'tbl-balance-fy2025',
    doc: 'fin-fy2025-10k', page: 3, rowHeader: "Balance Sheet & Cash Flow Item",
    cells: [
      ["Cash and marketable securities", "FY2025 ($M)", 8950],
      ["Long-term debt obligations", "FY2025 ($M)", 1620],
    ],
    metrics: [["Net Cash (FY2025)", "$7,330M"]],
  },
  'eval-04': {
    origin: 'synthetic', table: 'tbl-region-fy2025',
    doc: 'fin-fy2025-guidance', page: 1, rowHeader: "Region",
    cells: [
      ["North America", "FY2025 ($M)", 9640],
      ["Europe & UK", "FY2025 ($M)", 2810],
      ["Asia-Pacific", "FY2025 ($M)", 2370],
    ],
    metrics: [["Sum of FY2025 ($M)", "$14,820M"]],
  },
  'eval-05': {
    origin: 'synthetic', table: 'tbl-q1-fy2026',
    doc: 'fin-q1-fy2026', page: 1, rowHeader: "Q1 Segment",
    cells: [
      ["Data Center Compute", "Q1 FY2026 ($M)", 3560],
      ["Data Center Compute", "Q1 FY2025 ($M)", 2410],
      ["Edge and Campus Networking", "Q1 FY2026 ($M)", 560],
      ["Edge and Campus Networking", "Q1 FY2025 ($M)", 490],
      ["Sovereign Cloud Systems", "Q1 FY2026 ($M)", 360],
      ["Sovereign Cloud Systems", "Q1 FY2025 ($M)", 280],
    ],
    metrics: [["Sum of Q1 FY2026 ($M)", "$4,480M"], ["Sum of Q1 FY2025 ($M)", "$3,180M"],
      ["Data Center Compute Share (Q1 FY2026)", "79.46%"], ["Data Center Compute YoY Growth", "+47.72%"]],
  },
  'eval-08': {
    origin: 'synthetic', table: 'tbl-debt-schedule',
    doc: 'fin-fx-debt-schedule', page: 1, rowHeader: "Debt Facility",
    cells: [
      ["Senior Notes Series A", "Principal ($M)", 640],
      ["Senior Notes Series B", "Principal ($M)", 580],
      ["Cleanroom Term Facility", "Principal ($M)", 400],
    ],
    metrics: [["Total Debt Principal (FY2025)", "$1,620M"], ["Senior Notes Series A Share", "39.51%"]],
  },
  'eval-09': {
    origin: 'synthetic', table: 'tbl-rag-vs-ft',
    doc: 'anyscale-architecture-basics', page: 2, rowHeader: "Architecture Option",
    cells: [
      ["RAG (Hybrid + Citations)", "Freshness Speed", "Minutes (re-index)"],
      ["RAG (Hybrid + Citations)", "Unit Cost at Scale", "Low (Top-K only)"],
      ["Fine-Tuning (LoRA / Full)", "Freshness Speed", "Hours-Days (retrain)"],
      ["Fine-Tuning (LoRA / Full)", "Unit Cost at Scale", "High training GPU"],
      ["Naive Long-Context Stuffing", "Freshness Speed", "Immediate"],
      ["Naive Long-Context Stuffing", "Unit Cost at Scale", "Quadratic prefill TTFT"],
    ],
  },
  'eval-12': {
    origin: 'synthetic', table: 'tbl-gpu-serving',
    doc: 'hw-gpu-serving-spec', page: 1, rowHeader: "Serving Configuration",
    cells: [
      ["Baseline Stateless", "TTFT (ms)", 680],
      ["Prefix Cache Only", "TTFT (ms)", 290],
      ["FP8 + Prefix Router + Spec", "TTFT (ms)", 180],
    ],
    metrics: [["Time to first token with FP8, prefix routing and speculation", "73.5% less time (3.78x)"]],
  },
  'eval-13': {
    origin: 'synthetic', table: 'tbl-quant-matrix',
    doc: 'hw-edge-quantization-matrix', page: 1, rowHeader: "Precision Profile",
    cells: [
      ["BF16 Unquantized", "Weight VRAM (GB)", 16],
      ["BF16 Unquantized", "KV Saving %", "0%"],
      ["FP8 E4M3", "Weight VRAM (GB)", 8.2],
      ["FP8 E4M3", "KV Saving %", "45%"],
      ["INT4 AWQ Edge", "Weight VRAM (GB)", 4.6],
      ["INT4 AWQ Edge", "KV Saving %", "68%"],
    ],
    metrics: [["FP8 Weight VRAM Reduction", "48.8% saved"], ["INT4 Weight VRAM Reduction", "71.3% saved"]],
  },
  'eval-14': {
    origin: 'synthetic', table: 'tbl-sla-policy',
    doc: 'pol-pii-redaction-sla', page: 2, rowHeader: "Governance Control",
    cells: [
      ["Webhook Cache Purge", "Max Ceiling", "60 s"],
      ["PII NER Masking Coverage", "Target SLA", "99.8%"],
    ],
  },
  'eval-17': {
    origin: 'synthetic', table: 'tbl-capex-fy2025',
    doc: 'fin-fy2025-capex-backlog', page: 1, rowHeader: "Capital Allocation Program",
    cells: [
      ["Optical Lithography Testers", "FY2025 ($M)", 310],
      ["Cleanroom Optical Benches", "FY2025 ($M)", 220],
      ["Sovereign Spares Depots", "FY2025 ($M)", 140],
      ["Reliability Burn-In Ovens", "FY2025 ($M)", 70],
    ],
    metrics: [["Total FY2025 Capital Expenditures", "$740M"], ["Optical Lithography Testers Share", "41.89%"]],
  },
  'eval-19': {
    origin: 'synthetic', table: 'tbl-network-bench',
    doc: 'hw-network-rdma-spec', page: 1, rowHeader: "Optical Fabric Profile",
    cells: [
      ["400G QSFP-DD Legacy", "Tail Latency (us)", 4.8],
      ["400G QSFP-DD Legacy", "Power / Port (W)", 14.5],
      ["CPO-800G Leaf-Spine", "Tail Latency (us)", 2.1],
      ["CPO-800G Leaf-Spine", "Power / Port (W)", 9.2],
      ["SKU-OPT-1600 RoCEv2", "Tail Latency (us)", 1.4],
      ["SKU-OPT-1600 RoCEv2", "Power / Port (W)", 11.8],
    ],
    metrics: [["Tail Latency Speedup (1600G RoCEv2 vs 400G)", "3.43x lower (1.4 us)"]],
  },
  'eval-21': {
    origin: 'synthetic', table: 'tbl-margin-bridge-fy2025',
    doc: 'fin-fy2025-margin-bridge', page: 1, rowHeader: "Margin Bridge Driver",
    cells: [
      ["Co-Packaged 800G Silicon Mix", "Impact (bps)", 340],
      ["Cleanroom Depreciation Step-Up", "Impact (bps)", -115],
    ],
  },
  'eval-22': {
    origin: 'synthetic', table: 'tbl-backlog-quarterly',
    doc: 'fin-q4-fy2025-backlog', page: 1, rowHeader: "Quarter Horizon",
    cells: [
      ["Q1 FY2025 Ending", "Booked Backlog ($M)", 4280],
      ["Q1 FY2025 Ending", "Recognized ($M)", 2910],
      ["Q2 FY2025 Ending", "Booked Backlog ($M)", 4890],
      ["Q2 FY2025 Ending", "Recognized ($M)", 3340],
      ["Q3 FY2025 Ending", "Booked Backlog ($M)", 5640],
      ["Q3 FY2025 Ending", "Recognized ($M)", 3980],
      ["Q4 FY2025 Ending", "Booked Backlog ($M)", 6420],
      ["Q4 FY2025 Ending", "Recognized ($M)", 4590],
    ],
  },
  'eval-25': {
    origin: 'synthetic', table: 'tbl-retrieval-modes-bench',
    doc: 'anyscale-colbert-late-interaction', page: 1, rowHeader: "Retriever Architecture",
    cells: [
      ["ColBERTv2 Late Interaction", "Recall@10 (%)", 91.5],
      ["ColBERTv2 Late Interaction", "p95 Rerank (ms)", 24],
      ["Hybrid + Cross-Encoder Top-25", "Recall@10 (%)", 93.8],
      ["Hybrid + Cross-Encoder Top-25", "p95 Rerank (ms)", 48],
    ],
  },
  'eval-28': {
    origin: 'project', table: 'tbl-weflow-rbac-tiers',
    doc: 'sys-weflow-rbac-rag', page: 1, rowHeader: "Role Tier",
    cells: [
      ["client", "Allowed Domains", 1],
      ["client", "Can read private_company", "No"],
      ["welcoming", "Allowed Domains", 2],
      ["welcoming", "Can read private_company", "No"],
      ["sales", "Allowed Domains", 3],
      ["sales", "Can read private_company", "Yes"],
      ["dev", "Allowed Domains", 4],
      ["dev", "Can read private_company", "Yes"],
    ],
  },
  'eval-29': {
    origin: 'project', table: 'tbl-osef-dev-metrics',
    doc: 'mm-osef-compatible-mass', page: 1, rowHeader: "Matched Evaluation Split",
    cells: [
      ["CrossTask 3-action (locator + window planner)", "Baseline Joint (%)", 24.62],
      ["CrossTask 3-action (locator + window planner)", "OSEF Fusion (%)", 27.25],
      ["NIV 3-action (original endpoints)", "Baseline Joint (%)", 19.42],
      ["NIV 3-action (original endpoints)", "OSEF Fusion (%)", 16.32],
    ],
    metrics: [["CrossTask 3-action (locator + window planner) · Published compatible-mass gain", "+2.63 pp"], ["NIV 3-action (original endpoints) · Published compatible-mass gain", "-3.10 pp"]],
  },
  'eval-30': {
    origin: 'project', table: 'tbl-llava-gi-eval',
    doc: 'mm-llava-gi-lora-vqa', page: 1, rowHeader: "Validation group",
    cells: [
      ["Image ID present in training", "Questions", 16],
      ["Image ID absent from training", "Questions", 306],
    ],
  },
  'eval-31': {
    origin: 'synthetic', table: 'tbl-speculative-speedup',
    doc: 'hw-speculative-ngram-kv', page: 1, rowHeader: "Decoding Strategy",
    cells: [
      ["Standard Autoregressive BF16", "Mean Tokens/s", 24.5],
      ["Standard Autoregressive BF16", "Acceptance %", "100.0%"],
      ["Prompt Lookup N-Gram (k=3)", "Mean Tokens/s", 41.2],
      ["Prompt Lookup N-Gram (k=3)", "Acceptance %", "68.4%"],
      ["Draft Model + INT8 KV Cache", "Mean Tokens/s", 53.8],
      ["Draft Model + INT8 KV Cache", "Acceptance %", "74.1%"],
    ],
  },
  'eval-32': {
    origin: 'project', table: 'tbl-zebra-audit-counts',
    doc: 'pol-zebra-source-pinning', page: 1, rowHeader: "Audit Workstream",
    cells: [
      ["Retrospective Developer Forum Triage", "Count", 54],
      ["Live TechDocs Manual Audit", "Count", 9],
    ],
  },
  'eval-33': {
    origin: 'synthetic', table: 'tbl-quarterly-cadence-fy2025',
    doc: 'fin-fy2025-quarterly-cadence', page: 1, rowHeader: "Fiscal Quarter",
    cells: [
      ["Q1 FY2025", "Revenue ($M)", 3180],
      ["Q1 FY2025", "Gross Margin %", "70.79%"],
      ["Q1 FY2025", "OpEx ($M)", 980],
      ["Q2 FY2025", "Revenue ($M)", 3520],
      ["Q2 FY2025", "Gross Margin %", "71.51%"],
      ["Q2 FY2025", "OpEx ($M)", 1030],
      ["Q3 FY2025", "Revenue ($M)", 3840],
      ["Q3 FY2025", "Gross Margin %", "72.29%"],
      ["Q3 FY2025", "OpEx ($M)", 1090],
      ["Q4 FY2025", "Revenue ($M)", 4280],
      ["Q4 FY2025", "Gross Margin %", "73.04%"],
      ["Q4 FY2025", "OpEx ($M)", 1150],
    ],
  },
  'eval-34': {
    origin: 'synthetic', table: 'tbl-working-capital-fy2025',
    doc: 'fin-fy2025-working-capital', page: 1, rowHeader: "Working Capital Metric",
    cells: [
      ["Days Sales Outstanding (DSO)", "FY2025", 44],
      ["Days Sales Outstanding (DSO)", "FY2024", 51],
      ["Days Inventory Outstanding (DIO)", "FY2025", 68],
      ["Days Inventory Outstanding (DIO)", "FY2024", 79],
      ["Days Payables Outstanding (DPO)", "FY2025", 54],
      ["Days Payables Outstanding (DPO)", "FY2024", 49],
      ["Cash Conversion Cycle (CCC)", "FY2025", 58],
      ["Cash Conversion Cycle (CCC)", "FY2024", 81],
    ],
  },
  'eval-35': {
    origin: 'synthetic', table: 'tbl-customer-cohorts-fy2025',
    doc: 'fin-fy2025-customer-cohorts', page: 1, rowHeader: "Customer Tier",
    cells: [
      ["Tier-1 Cloud Hyperscalers", "FY2025 ARR ($M)", 8420],
      ["Tier-1 Cloud Hyperscalers", "Net Dollar Retention %", "142.0%"],
      ["Sovereign AI Consortia", "FY2025 ARR ($M)", 3180],
      ["Sovereign AI Consortia", "Net Dollar Retention %", "128.5%"],
    ],
  },
  'eval-36': {
    origin: 'project', table: 'tbl-email-mcp-tools',
    doc: 'sys-universal-email-mcp-surface', page: 1, rowHeader: "Deployment Mode",
    cells: [
      ["Local Stdio CLI Server", "Exposed Tools", 9],
      ["Local Stdio CLI Server", "Auth Boundary", "Process access"],
      ["Local Stdio CLI Server", "Send approval", "Single-use approval for the draft"],
      ["Cloud Streamable HTTP MCP", "Exposed Tools", 27],
      ["Cloud Streamable HTTP MCP", "Auth Boundary", "Configured bearer token or OAuth with PKCE"],
      ["Cloud Streamable HTTP MCP", "Send approval", "Job approval or a matching auto_send grant"],
    ],
  },
  'eval-37': {
    origin: 'project', table: 'tbl-weflow-ops-slas',
    doc: 'sys-weflow-v65-ops-harness', page: 1, rowHeader: "Heartbeat setting",
    cells: [
      ["Base interval", "Seconds", 240],
      ["Recommended minimum", "Seconds", 15],
      ["Recommended maximum", "Seconds", 600],
    ],
  },
  'eval-38': {
    origin: 'synthetic', table: 'tbl-task-gate-metrics',
    doc: 'sys-multi-agent-task-queue', page: 1, rowHeader: "Lifecycle Stage",
    cells: [
      ["SQLite WAL Lease Claim", "p50 Latency (ms)", 4],
      ["SQLite WAL Lease Claim", "p99 Latency (ms)", 18],
      ["SQLite WAL Lease Claim", "Idempotency Key", "task_id + lease_epoch"],
      ["Deterministic Gate Verification", "p50 Latency (ms)", 320],
      ["Deterministic Gate Verification", "p99 Latency (ms)", 1450],
      ["Deterministic Gate Verification", "Idempotency Key", "attempt_id + sha256_diff"],
      ["Signed Receipt Commit", "p50 Latency (ms)", 9],
      ["Signed Receipt Commit", "p99 Latency (ms)", 34],
      ["Signed Receipt Commit", "Idempotency Key", "request_id + receipt_hash"],
    ],
  },
  'eval-40': {
    origin: 'project', table: 'tbl-oob-approval-gates',
    doc: 'ops-oob-approval-sha256', page: 1, rowHeader: "Approval Gate",
    cells: [
      ["Gate 1 · Policy", "What the program checks", "Sending enabled, provider capable"],
      ["Gate 1 · Policy", "When it stops", "Sending disabled or unsupported"],
      ["Gate 2 · Draft", "What the program checks", "Draft status and recipients"],
      ["Gate 2 · Draft", "When it stops", "Already sent or disallowed recipient"],
      ["Gate 3 · Approval", "What the program checks", "Unused, unexpired token for this account, draft and contentHash"],
      ["Gate 3 · Approval", "When it stops", "Missing, expired, used or mismatched approval"],
    ],
  },
  'eval-43': {
    origin: 'synthetic', table: 'tbl-dual-node-failover-tiers',
    doc: 'ops-dual-node-failover', page: 1, rowHeader: "Serving Tier",
    cells: [
      ["Tier-1 Primary Reasoning Node", "Context Window (k)", 262],
      ["Tier-1 Primary Reasoning Node", "Health Probe (ms)", 180],
      ["Tier-1 Primary Reasoning Node", "Breaker Failover Rule", "Trip after 3 consecutive 5xx/timeouts"],
      ["Tier-2 Warm Standby Node", "Context Window (k)", 131],
      ["Tier-2 Warm Standby Node", "Health Probe (ms)", 240],
      ["Tier-2 Warm Standby Node", "Breaker Failover Rule", "Auto-promote during Tier-1 cooldown (60s)"],
      ["Local Deterministic Fallback", "Context Window (k)", 16],
      ["Local Deterministic Fallback", "Health Probe (ms)", 12],
      ["Local Deterministic Fallback", "Breaker Failover Rule", "Abstain & queue receipt if both tiers offline"],
    ],
  },
};

function findOnly(items, predicate) {
  const hits = Array.isArray(items) ? items.filter(item => item && predicate(item)) : [];
  return hits.length === 1 ? hits[0] : null;
}

export function checkSelectedValues(questionId, result) {
  if (!Object.hasOwn(EXPECTED, questionId)) return null;
  const { table, doc, page, rowHeader, origin, cells, metrics = [] } = EXPECTED[questionId];
  const cols = result?.selectedColumns ?? [];
  const routed = Boolean(result?.matched && result.tableId === table);
  const source = routed && result.docId === doc && result.pageNumber === page &&
    Array.isArray(cols) && cols[0] === rowHeader && new Set(cols).size === cols.length;
  const failures = [];
  for (const [name, col, expected] of cells) {
    const get = (row, key) => Array.isArray(row) ? row[cols.indexOf(key)] : row?.[key];
    const row = findOnly(result?.matchedRows ?? [], item => get(item, rowHeader) === name);
    const actual = source && row && cols.includes(col) ? get(row, col) : null;
    if (actual !== expected) failures.push({ row: name, column: col, expected, actual: actual ?? null });
  }
  for (const [name, expected] of metrics) {
    const metric = findOnly(result?.computedMetrics ?? [], item => item.label === name);
    const actual = source ? metric?.value : null;
    if (actual !== expected) failures.push({ calculation: name, expected, actual: actual ?? null });
  }
  return { source, routed, origin, checked: cells.length + metrics.length,
    passed: source && !failures.length, failures };
}
