// Pure deterministic computation engines + safe DOM API renderer for
// browser-rag/systems-lab.html (Multi-System Glass-Box Computation Workbench).
// Zero external dependencies; Node-testable via exported compute functions.

const SVG_NS = 'http://www.w3.org/2000/svg';

const CONTEXT_EXAMPLE = Object.freeze([
  { id: 'P1', project: 'Packaging', text: 'The release window moved to Thursday. Approval is pending.' },
  { id: 'P2', project: 'Packaging', text: 'The rollback owner will review the migration.' },
  { id: 'T1', project: 'Training', text: '# Release window\nTuesday is reserved for onboarding.' },
]);

export function compareContextSearch(query, projectHint, roomScope, bonus = 2) {
  const tokens = query.toLowerCase().split(/[\s,，、;；]+/u).filter(Boolean);
  const matches = CONTEXT_EXAMPLE.map(record => {
    const [first, ...rest] = record.text.toLowerCase().split('\n');
    const heading = first.startsWith('# ') ? first.slice(2) : '';
    const body = heading ? rest.join('\n') : record.text.toLowerCase();
    // Each query term contributes once, at its strongest matching location.
    const hits = [...new Set(tokens)].map(term => ({
      term, points: heading.includes(term) ? 3 : body.includes(term) ? 1 : 0,
    })).filter(hit => hit.points);
    const base = hits.reduce((sum, hit) => sum + hit.points, 0);
    return { ...record, matched: hits.map(hit => hit.term), hits, base };
  }).filter(row => row.base > 0);

  return {
    preferred: matches.map(row => {
      const multiplier = row.project === projectHint ? bonus : 1;
      return { ...row, multiplier, score: row.base * multiplier };
    })
      .sort((a, b) => b.score - a.score),
    scoped: matches.filter(row => row.project === roomScope).sort((a, b) => b.base - a.base),
  };
}

// ==================== CELL 1: 4-TIER SQL RBAC + PROVENANCE_RANK RRF ====================
export const RBAC_ALLOWED_DOMAINS = Object.freeze({
  public_client: Object.freeze(['public_docs']),
  project_member: Object.freeze(['public_docs', 'project_internal']),
  ops_reviewer: Object.freeze(['public_docs', 'project_internal', 'ops_audit']),
  owner: Object.freeze(['public_docs', 'project_internal', 'ops_audit', 'owner_private']),
});

export const PROVENANCE_RANK = Object.freeze({
  user_fact: 3,
  verified: 2,
  ai_candidate: 1,
});

const RBAC_CORPUS_CHUNKS = Object.freeze([
  Object.freeze({ id: 'chk-pub-01', title: 'API request limit', domain: 'public_docs', provenance: 'verified', bm25Rank: 3, denseRank: 4, snippet: 'Public API rate limit is 120 req/min with OAuth 2.1 PKCE tokens.' }),
  Object.freeze({ id: 'chk-pub-02', title: 'Service guarantee', domain: 'public_docs', provenance: 'user_fact', bm25Rank: 4, denseRank: 3, snippet: 'Published SLA guarantees 99.9% uptime on read-only endpoints.' }),
  Object.freeze({ id: 'chk-prj-01', title: 'Release checklist', domain: 'project_internal', provenance: 'verified', bm25Rank: 2, denseRank: 2, snippet: 'Internal Q2 rollout checklist requires dual-OS CI green before tag.' }),
  Object.freeze({ id: 'chk-ops-01', title: 'Outage report', domain: 'ops_audit', provenance: 'user_fact', bm25Rank: 1, denseRank: 2, snippet: 'Ops audit: failover circuit breaker trips after 3 consecutive 5xx.' }),
  Object.freeze({ id: 'chk-own-01', title: 'Pricing notes', domain: 'owner_private', provenance: 'user_fact', bm25Rank: 1, denseRank: 1, snippet: 'Owner-only billing contract & unreleased pricing negotiation notes.' }),
  Object.freeze({ id: 'chk-own-02', title: 'Draft staff review', domain: 'owner_private', provenance: 'ai_candidate', bm25Rank: 2, denseRank: 3, snippet: 'Draft AI synthesis of private personnel review (unverified).' }),
]);

export function computeRbacRrf({ role = 'public_client', mode = 'pre_filter', rrfK = 60 } = {}) {
  const allowed = RBAC_ALLOWED_DOMAINS[role] || RBAC_ALLOWED_DOMAINS.public_client;
  const allowedSet = new Set(allowed);
  const k = Math.max(1, Number(rrfK) || 60);

  const pool = mode === 'pre_filter'
    ? RBAC_CORPUS_CHUNKS.filter(c => allowedSet.has(c.domain))
    : [...RBAC_CORPUS_CHUNKS];

  const scored = pool.map(c => {
    const rrf = (1 / (k + c.bm25Rank)) + (1 / (k + c.denseRank));
    const provWeight = PROVENANCE_RANK[c.provenance] ?? 1;
    const composite = rrf * (1 + 0.08 * provWeight);
    const leaked = !allowedSet.has(c.domain);
    return {
      ...c,
      rrfScore: Number(rrf.toFixed(6)),
      provenanceRank: provWeight,
      compositeScore: Number(composite.toFixed(6)),
      leaked,
    };
  });

  scored.sort((a, b) => b.compositeScore - a.compositeScore || b.provenanceRank - a.provenanceRank);
  const existenceLeaks = scored.filter(r => r.leaked).length;
  const sqlPredicate = mode === 'pre_filter'
    ? `SELECT id, domain, provenance, text FROM chunks WHERE domain IN (${allowed.map(d => `'${d}'`).join(', ')});`
    : `SELECT id, domain, provenance, text FROM chunks; -- No access check`;

  return {
    role,
    mode,
    rrfK: k,
    allowedDomains: [...allowed],
    scannedChunks: pool.length,
    totalCorpusChunks: RBAC_CORPUS_CHUNKS.length,
    existenceLeaks,
    sqlPredicate,
    ranked: scored,
  };
}

// ==================== CELL 2: STRATA HETEROGENEOUS MOE + 262K KV + MTP-4 ====================
export function computeStrataMoe({
  contextK = 262,
  hotExpertSlots = 192,
  kvDtype = 'INT8',
  mtpAcceptPct = 72,
} = {}) {
  const ctxK = Math.max(8, Math.min(262, Number(contextK) || 262));
  const hotSlots = Math.max(32, Math.min(256, Number(hotExpertSlots) || 192));
  const dtype = kvDtype === 'FP16' ? 'FP16' : 'INT8';
  const mtpRate = Math.max(0.3, Math.min(0.95, (Number(mtpAcceptPct) || 72) / 100));

  const vramBudgetMiB = 24564;
  const baseActiveWeightsMiB = 6420;
  const expertSlotMiB = 62;
  const hotExpertsMiB = Math.round(hotSlots * expertSlotMiB);
  const residentKvK = Math.min(ctxK, 32);
  const kvPerKMiB = dtype === 'INT8' ? 74 : 148;
  const residentKvMiB = Math.round(residentKvK * kvPerKMiB);
  const ddr5KvGiB = Number((((ctxK - residentKvK) * kvPerKMiB) / 1024).toFixed(2));
  const overheadMiB = 880;
  const totalVramMiB = baseActiveWeightsMiB + hotExpertsMiB + residentKvMiB + overheadMiB;
  const fitsVram = totalVramMiB <= vramBudgetMiB;

  const hotHitRate = Math.min(0.97, 0.56 + (hotSlots / 256) * 0.40);
  const coldMissPenaltyMs = Number(((1 - hotHitRate) * 14.5).toFixed(2));
  const baseDecodeTps = 112 / (1 + coldMissPenaltyMs / 16);
  const mtpMultiplier = 1 + 3 * mtpRate * 0.48;
  const strataTps = Number((baseDecodeTps * mtpMultiplier).toFixed(1));
  const llamaCppTps = Number((69.1 * (dtype === 'FP16' ? 0.78 : 1.0) * (ctxK > 64 ? 0.88 : 1.0)).toFixed(1));
  const ttftSavedPct = Number(Math.min(78, 32 + (dtype === 'INT8' ? 24 : 8) + (ctxK >= 128 ? 16 : 6)).toFixed(1));

  return {
    contextK: ctxK,
    hotExpertSlots: hotSlots,
    kvDtype: dtype,
    mtpAcceptPct: Math.round(mtpRate * 100),
    vramBudgetMiB,
    breakdownMiB: {
      baseActiveWeightsMiB,
      hotExpertsMiB,
      residentKvMiB,
      overheadMiB,
      totalVramMiB,
    },
    fitsVram,
    cacheTokensK: { gpu: residentKvK, host: ctxK - residentKvK },
    hostCacheMiB: (ctxK - residentKvK) * kvPerKMiB,
    ddr5KvGiB,
    rateSource: fitsVram ? 'illustrative assumptions' : 'unavailable: budget exceeded',
    hotHitRatePct: Number((hotHitRate * 100).toFixed(1)),
    coldMissPenaltyMs,
    strataTps: fitsVram ? strataTps : null,
    llamaCppTps: fitsVram ? llamaCppTps : null,
    speedupRatio: fitsVram ? Number((strataTps / Math.max(1, llamaCppTps)).toFixed(2)) : null,
    ttftSavedPct: fitsVram ? ttftSavedPct : null,
  };
}

// ==================== CELL 3: WEFLOW 34->11 TOOL PRUNER + SHA-256 DRAFT GATE ====================
const ROLE_TOOL_PROFILES = Object.freeze({
  researcher: Object.freeze({
    exposedCount: 11,
    prefixHitPct: 86.4,
    tools: Object.freeze([
      'search_docs', 'read_passage', 'sql_query_ro', 'inspect_receipt',
      'list_threads_ro', 'read_email_ro', 'draft_preview', 'verify_citations',
      'check_heartbeat', 'read_metrics', 'export_json_ro',
    ]),
  }),
  reviewer: Object.freeze({
    exposedCount: 16,
    prefixHitPct: 79.2,
    tools: Object.freeze([
      'search_docs', 'read_passage', 'sql_query_ro', 'inspect_receipt',
      'list_threads_ro', 'read_email_ro', 'draft_preview', 'verify_citations',
      'check_heartbeat', 'read_metrics', 'export_json_ro', 'diff_patch_ro',
      'run_unit_gate', 'audit_sanitization', 'sign_review_note', 'inspect_lease',
    ]),
  }),
  ops_admin: Object.freeze({
    exposedCount: 34,
    prefixHitPct: 54.0,
    tools: Object.freeze([
      'search_docs', 'read_passage', 'sql_query_ro', 'inspect_receipt',
      'send_email_gated', 'merge_pr_gated', 'rotate_oauth_token', 'pause_edge_queue',
      'promote_staging_swap', 'reconcile_admission', '(+24 admin & write tools)',
    ]),
  }),
});

// Pure synchronous RFC-compliant SHA-256 over UTF-8 (works identically in browser & Node).
export function sha256Hex(message) {
  const bytes = new TextEncoder().encode(String(message ?? ''));
  const K = new Uint32Array([
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
  ]);
  const H = new Uint32Array([
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
    0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
  ]);
  const bitLen = bytes.length * 8;
  const padLen = ((bytes.length + 9 + 63) & ~63);
  const buf = new Uint8Array(padLen);
  buf.set(bytes);
  buf[bytes.length] = 0x80;
  const view = new DataView(buf.buffer);
  view.setUint32(padLen - 8, Math.floor(bitLen / 0x100000000), false);
  view.setUint32(padLen - 4, bitLen >>> 0, false);

  const W = new Uint32Array(64);
  const rotr = (x, n) => (x >>> n) | (x << (32 - n));
  for (let off = 0; off < padLen; off += 64) {
    for (let i = 0; i < 16; i++) W[i] = view.getUint32(off + i * 4, false);
    for (let i = 16; i < 64; i++) {
      const s0 = rotr(W[i - 15], 7) ^ rotr(W[i - 15], 18) ^ (W[i - 15] >>> 3);
      const s1 = rotr(W[i - 2], 17) ^ rotr(W[i - 2], 19) ^ (W[i - 2] >>> 10);
      W[i] = (W[i - 16] + s0 + W[i - 7] + s1) >>> 0;
    }
    let [a, b, c, d, e, f, g, h] = H;
    for (let i = 0; i < 64; i++) {
      const S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
      const ch = (e & f) ^ (~e & g);
      const t1 = (h + S1 + ch + K[i] + W[i]) >>> 0;
      const S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      h = g; g = f; f = e; e = (d + t1) >>> 0;
      d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    H[0] = (H[0] + a) >>> 0; H[1] = (H[1] + b) >>> 0; H[2] = (H[2] + c) >>> 0; H[3] = (H[3] + d) >>> 0;
    H[4] = (H[4] + e) >>> 0; H[5] = (H[5] + f) >>> 0; H[6] = (H[6] + g) >>> 0; H[7] = (H[7] + h) >>> 0;
  }
  return Array.from(H).map(x => x.toString(16).padStart(8, '0')).join('');
}

export const CANONICAL_APPROVED_DRAFT = Object.freeze({
  to: 'finance-ops@example.org',
  subject: 'Q1 FY2026 Audit Package Ready',
  body: 'Approved canonical summary attached. Zero unverified figures included.',
});

export function computePrunerAndSha256Gate({
  role = 'researcher',
  approvedDraft = CANONICAL_APPROVED_DRAFT,
  outboundDraft = CANONICAL_APPROVED_DRAFT,
} = {}) {
  const totalTools = 34;
  const tokensPerTool = 185;
  const profile = ROLE_TOOL_PROFILES[role] || ROLE_TOOL_PROFILES.researcher;
  const prunedCount = totalTools - profile.exposedCount;
  const fullSchemaTokens = totalTools * tokensPerTool;
  const prunedSchemaTokens = profile.exposedCount * tokensPerTool;
  const savedTokens = fullSchemaTokens - prunedSchemaTokens;

  const canonicalOf = d => `${String(d?.to ?? '').trim()}|${String(d?.subject ?? '').trim()}|${String(d?.body ?? '').replace(/\r\n/g, '\n')}`;
  const approvedSha256 = sha256Hex(canonicalOf(approvedDraft));
  const outboundSha256 = sha256Hex(canonicalOf(outboundDraft));
  const hashMatches = approvedSha256 === outboundSha256;

  return {
    role,
    totalTools,
    exposedCount: profile.exposedCount,
    prunedCount,
    fullSchemaTokens,
    prunedSchemaTokens,
    savedTokens,
    prefixHitPct: profile.prefixHitPct,
    tools: [...profile.tools],
    approvedSha256,
    outboundSha256,
    hashMatches,
    httpStatus: hashMatches ? 200 : 403,
    gateVerdict: hashMatches ? 'PASS_DISPATCH_ALLOWED' : '403 DRAFT_HASH_MISMATCH',
  };
}

// ==================== CELL 4: OSEF COMPATIBLE-MASS INTERVAL LATTICE ====================
export function computeIntervalIoU(a, b) {
  const inter = Math.max(0, Math.min(a.end, b.end) - Math.max(a.start, b.start));
  const union = Math.max(a.end, b.end) - Math.min(a.start, b.start);
  return union > 0 ? Number((inter / union).toFixed(4)) : 0;
}

export function computeOsefCompatibleMass({
  tau = 0.50,
  massV1A = 0.30,
  massV1B = 0.29,
  massV2 = 0.31,
} = {}) {
  const t = Math.max(0.1, Math.min(0.95, Number(tau) || 0.50));
  const intervals = [
    { id: 'V1-A', video: 'V1', start: 10, end: 22, mass: Number(massV1A) || 0.30 },
    { id: 'V1-B', video: 'V1', start: 12, end: 24, mass: Number(massV1B) || 0.29 },
    { id: 'V2', video: 'V2', start: 34, end: 46, mass: Number(massV2) || 0.31 },
  ];

  const iouV1AB = computeIntervalIoU(intervals[0], intervals[1]);
  const v1Compatible = iouV1AB >= t;

  const cmScores = intervals.map(cand => {
    let pooled = 0;
    const members = [];
    for (const other of intervals) {
      if (other.video !== cand.video) continue;
      const iou = computeIntervalIoU(cand, other);
      if (iou >= t) {
        pooled += other.mass;
        members.push(other.id);
      }
    }
    return { ...cand, compatibleMass: Number(pooled.toFixed(4)), pooledMembers: members };
  });

  const naiveMapWinner = [...intervals].sort((a, b) => b.mass - a.mass)[0];
  const cmWinner = [...cmScores].sort((a, b) => b.compatibleMass - a.compatibleMass)[0];
  const videoScores = ['V1', 'V2'].map(video => {
    const clips = cmScores.filter(i => i.video === video);
    return { video, single: Math.max(...clips.map(i => i.mass)),
      // A pair that supports both candidates still counts only once.
      pooled: Math.max(...clips.map(i => i.compatibleMass)) };
  });
  const top = key => {
    const [a, b] = videoScores;
    return a[key] === b[key] ? null : a[key] > b[key] ? a.video : b.video;
  };
  const single = top('single');
  const pooled = top('pooled');
  const winnerFlipped = !!(single && pooled && single !== pooled);
  let verdict;
  if (!single && !pooled) verdict = 'Both methods tie V1 and V2.';
  else if (!pooled) verdict = 'Pooling ties V1 and V2.';
  else if (!single) verdict = `The clips tie. Pooling picks ${pooled}.`;
  else if (winnerFlipped) verdict = `Pooling changes the pick from ${single} to ${pooled}.`;
  else verdict = `Both methods pick ${pooled}.`;

  return {
    tau: t,
    iouV1AB,
    v1Compatible,
    singleLeader: single, pooledLeader: pooled, videoScores, verdict,
    naiveMapWinner: single && { id: naiveMapWinner.id, video: naiveMapWinner.video, mass: naiveMapWinner.mass },
    cmWinner: pooled && { id: cmWinner.id, video: cmWinner.video, compatibleMass: cmWinner.compatibleMass },
    winnerFlipped,
    intervals: cmScores,
  };
}

// ==================== DOM INITIALIZATION (GUARDED FOR NODE TESTS) ====================
if (typeof document !== 'undefined') {
  const state = {
    execCounter: 0,
    activeCell: 1,
    rbacRole: 'public_client',
    rbacMode: 'pre_filter',
    contextK: 262,
    hotExpertSlots: 192,
    kvDtype: 'INT8',
    mtpAcceptPct: 72,
    prunerRole: 'researcher',
    tau: 0.50,
    massV1A: 0.30,
    massV1B: 0.29,
    massV2: 0.31,
  };

  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  };
  const svgEl = (tag, attrs = {}, text = null) => {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
    if (text !== null && text !== undefined) node.textContent = String(text);
    return node;
  };
  const chip = (text, tone = '') => el('span', tone ? `sl-chip ${tone}` : 'sl-chip', text);

  function syncEmbedHeight() {
    if (window.self === window.top || !window.location.origin || window.location.origin === 'null') return;
    window.parent.postMessage({ type: 'portfolio-frame-height', height: Math.ceil(document.documentElement.scrollHeight) }, window.location.origin);
  }

  function markDone(num, ms) {
    state.execCounter += 1;
    const p = document.getElementById(`sl-prompt-${num}`);
    if (p) p.textContent = `In [${state.execCounter}]:`;
    const b = document.getElementById(`sl-exec-${num}`);
    if (b) {
      b.textContent = `Out [${state.execCounter}] · ${ms.toFixed(1)} ms`;
      b.classList.add('is-done');
    }
  }

  function writeJson(num, data) {
    const pre = document.getElementById(`sl-json-${num}`);
    if (pre) pre.textContent = JSON.stringify(data, null, 2);
  }

  // Keep one data table. On narrow screens each row carries its own labels.
  function labelResults(table) {
    table.setAttribute('role', 'table');
    const fields = Array.from(table.tHead.rows[0].cells, cell => cell.textContent);
    for (const group of [table.tHead, ...table.tBodies]) {
      group.setAttribute('role', 'rowgroup');
      for (const row of group.rows) {
        row.setAttribute('role', 'row');
        for (const cell of row.cells) {
          if (group === table.tHead) {
            cell.scope = 'col';
            cell.setAttribute('role', 'columnheader');
          } else if (cell.scope === 'row') {
            cell.setAttribute('role', 'rowheader');
          } else {
            cell.setAttribute('role', 'cell');
            const key = el('span', 'sl-mobile-label', fields[cell.cellIndex]);
            key.setAttribute('aria-hidden', 'true');
            cell.prepend(key);
          }
        }
      }
    }
    table.classList.add('sl-labelled');
  }

  function renderContextSearch() {
    const form = document.getElementById('sl-context-form');
    const { preferred, scoped } = compareContextSearch(form.elements.term.value, form.elements.hint.value, form.elements.scope.value, Number(form.elements.bonus.value));
    const table = document.getElementById('sl-context-scores');
    const status = document.getElementById('sl-context-summary');
    status.textContent = preferred.length
      ? `Project preference: ${preferred.map(row => row.project + ' (' + row.id + ')').join(' → ')}. Room scope: ${scoped.map(row => row.id).join(' → ') || 'no eligible match'}.`
      : 'Neither search found a matching passage.';
    const scopeRanks = new Map(scoped.map((row, index) => [row.id, index + 1]));
    table.replaceChildren(...preferred.map(row => {
      const tr = el('tr');
      const source = el('th', '', `${row.id} · ${row.project}`);
      source.scope = 'row';
      const scopedResult = scopeRanks.has(row.id) ? `#${scopeRanks.get(row.id)} · score ${row.base}` : 'Outside the allowed room';
      tr.append(source, el('td', 'sl-context-passage', row.text), el('td', '', row.hits.map(hit => hit.term + ' +' + hit.points).join(', ')),
        el('td', '', `${row.base} × ${row.multiplier} = ${row.score}`), el('td', '', scopedResult));
      return tr;
    }));
    labelResults(table.closest('table'));
  }

  function runCell1() {
    const t0 = performance.now();
    document.querySelectorAll('[data-rbac-role]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.rbacRole === state.rbacRole)));
    document.querySelectorAll('[data-rbac-mode]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.rbacMode === state.rbacMode)));
    const res = computeRbacRrf({ role: state.rbacRole, mode: state.rbacMode });

    const kpis = document.getElementById('sl-rbac-kpis');
    const visible = res.ranked.length - res.existenceLeaks;
    kpis.replaceChildren(
      chip(visible + ' of ' + res.totalCorpusChunks + ' allowed', 'sl-chip-ikb'),
      chip(
        res.existenceLeaks === 0 ? 'Only allowed messages appear' :
          res.existenceLeaks + (res.existenceLeaks === 1 ? ' restricted result' : ' restricted results'),
        res.existenceLeaks === 0 ? 'sl-chip-ok' : 'sl-chip-danger',
      ),
    );
    const preview = document.getElementById('sl-rbac-preview');
    preview?.replaceChildren(...res.ranked.map((row, index) => {
      const item = el('li', row.leaked ? 'sl-restricted' : '');
      item.append(el('span', '', String(index + 1)),
        el('strong', '', row.leaked ? 'Private message' : row.title),
        el('small', '', row.leaked ? 'Restricted' : 'Allowed'));
      return item;
    }));
    document.getElementById('sl-rbac-sql').textContent = res.sqlPredicate;

    const tblHost = document.getElementById('sl-rbac-table');
    const tbl = el('table', 'sl-table');
    const thead = el('thead');
    const hr = el('tr');
    for (const h of ['Message', 'Chunk ID', 'Domain', 'Source (rank)', 'RRF sum', 'Weighted score', 'Access']) hr.append(el('th', '', h));
    thead.append(hr);
    const tbody = el('tbody');
    res.ranked.forEach((row, idx) => {
      const tr = el('tr', row.leaked ? 'sl-row-leak' : '');
      const source = el('th', '', `#${idx + 1} · ${row.leaked ? 'Private message' : row.title}`);
      source.scope = 'row';
      tr.append(source);
      for (const val of [
        row.id, row.domain, `${row.provenance} (${row.provenanceRank})`,
        row.rrfScore.toFixed(5), row.compositeScore.toFixed(5), row.leaked ? 'Restricted' : 'Allowed',
      ]) tr.append(el('td', '', val));
      tbody.append(tr);
    });
    tbl.append(thead, tbody);
    labelResults(tbl);
    tblHost.replaceChildren(tbl);

    renderContextSearch();
    writeJson(1, res);
    markDone(1, performance.now() - t0);
  }

  function runCell2() {
    const t0 = performance.now();
    document.querySelectorAll('[data-kv-dtype]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.kvDtype === state.kvDtype)));
    const res = computeStrataMoe({
      contextK: state.contextK,
      hotExpertSlots: state.hotExpertSlots,
      kvDtype: state.kvDtype,
      mtpAcceptPct: state.mtpAcceptPct,
    });

    const { gpu, host } = res.cacheTokensK;
    const bar = (key, count) => {
      document.getElementById(key).style.width = (count / 262 * 100) + '%';
    };
    bar('sl-cache-device', gpu);
    bar('sl-cache-host', host);
    const amount = value => value.toLocaleString('en-US');
    document.getElementById('sl-cache-one').textContent = 'GPU · ' + gpu + 'K tokens';
    document.getElementById('sl-cache-two').textContent = 'System memory · ' + (host ? host + 'K' : '0') + ' tokens';
    const left = res.vramBudgetMiB - res.breakdownMiB.totalVramMiB;
    document.getElementById('sl-strata-kpis').replaceChildren(
      chip(amount(Math.abs(left)) + (left < 0 ? ' MiB over budget' : ' MiB left on GPU'), res.fitsVram ? 'sl-chip-ok' : 'sl-chip-danger'),
      chip('Cache in system memory · ' + (res.hostCacheMiB < 1024 ? res.hostCacheMiB + ' MiB' : res.ddr5KvGiB + ' GiB'), 'sl-chip-ikb'),
    );

    const vHost = document.getElementById('sl-strata-vram-svg');
    const W = 520, H = 66;
    const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Strata VRAM budget breakdown' });
    svg.append(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));
    const segs = [
      { label: 'Base weights', val: res.breakdownMiB.baseActiveWeightsMiB, fill: '#002fa7' },
      { label: 'Active experts', val: res.breakdownMiB.hotExpertsMiB, fill: '#ff6b35' },
      { label: 'GPU cache', val: res.breakdownMiB.residentKvMiB, fill: '#4a6400' },
      { label: 'Overhead', val: res.breakdownMiB.overheadMiB, fill: '#737370' },
    ];
    const scale = (W - 24) / Math.max(res.vramBudgetMiB, res.breakdownMiB.totalVramMiB);
    let x = 12;
    segs.forEach(s => {
      const bw = Math.max(2, s.val * scale);
      svg.append(svgEl('rect', { x: x.toFixed(1), y: 20, width: bw.toFixed(1), height: 28, fill: s.fill }));
      x += bw;
    });
    const limX = 12 + res.vramBudgetMiB * scale;
    svg.append(svgEl('line', { x1: limX.toFixed(1), y1: 12, x2: limX.toFixed(1), y2: 56, stroke: '#b91c1c', 'stroke-width': 2, 'stroke-dasharray': '4 3' }));
    document.getElementById('sl-vram-caption').textContent =
      amount(res.breakdownMiB.totalVramMiB) + ' MiB needed. The dashed line marks the limit.';
    vHost.replaceChildren(svg);
    const pairs = segs.flatMap(({ label, val, fill }) => {
      const key = document.createElement('dt');
      key.textContent = label;
      key.style.borderInlineStart = '.7em solid ' + fill;
      const value = document.createElement('dd');
      value.textContent = amount(val) + ' MiB';
      return [key, value];
    });
    document.getElementById('sl-memory-parts').replaceChildren(...pairs);
    const tHost = document.getElementById('sl-strata-tps-svg');
    const rates = [
      ['With draft tokens', res.strataTps],
      ['Example baseline', res.llamaCppTps],
    ];
    if (res.fitsVram) {
      tHost.replaceChildren(...rates.map(([name, value]) => {
        const row = document.createElement('div');
        row.textContent = name + ' · ' + value + ' tokens/s';
        const gauge = document.createElement('progress');
        gauge.setAttribute('aria-hidden', 'true');
        gauge.max = Math.max(250, res.strataTps, res.llamaCppTps);
        gauge.value = value;
        row.append(gauge);
        return row;
      }));
    } else {
      tHost.textContent = 'Reduce the number of expert slots. These settings exceed the GPU budget.';
    }
    writeJson(2, res);
    markDone(2, performance.now() - t0);
  }

  function runCell3() {
    const t0 = performance.now();
    document.querySelectorAll('[data-pruner-role]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.prunerRole === state.prunerRole)));
    const outboundDraft = {
      to: document.getElementById('sl-draft-to')?.value ?? CANONICAL_APPROVED_DRAFT.to,
      subject: document.getElementById('sl-draft-subject')?.value ?? CANONICAL_APPROVED_DRAFT.subject,
      body: document.getElementById('sl-draft-body')?.value ?? CANONICAL_APPROVED_DRAFT.body,
    };
    const res = computePrunerAndSha256Gate({
      role: state.prunerRole,
      approvedDraft: CANONICAL_APPROVED_DRAFT,
      outboundDraft,
    });

    document.getElementById('sl-pruner-kpis').replaceChildren(
      chip(`Role: ${res.role}`, 'sl-chip-ikb'),
      chip(`Tools: ${res.exposedCount}/${res.totalTools} (pruned ${res.prunedCount})`, 'sl-chip-ok'),
      chip(`Schema Tokens Saved: ${res.savedTokens} tok`),
      chip(`Modeled prefix reuse: ${res.prefixHitPct}%`, 'sl-chip-ikb'),
      chip(`Gate 3: ${res.gateVerdict}`, res.hashMatches ? 'sl-chip-ok' : 'sl-chip-danger'),
    );

    const toolsHost = document.getElementById('sl-pruner-tools');
    toolsHost.replaceChildren(...res.tools.map(t => chip(t, t.includes('gated') ? 'sl-chip-warn' : 'sl-chip-ikb')));

    const hashBox = document.getElementById('sl-hash-result');
    hashBox.className = `sl-hash-box ${res.hashMatches ? 'is-pass' : 'is-reject'}`;
    hashBox.textContent =
      `HTTP ${res.httpStatus} · ${res.gateVerdict}\n` +
      `approved_sha256: ${res.approvedSha256}\n` +
      `outbound_sha256: ${res.outboundSha256}`;

    writeJson(3, res);
    markDone(3, performance.now() - t0);
  }

  function runCell4() {
    const t0 = performance.now();
    const res = computeOsefCompatibleMass({
      tau: state.tau,
      massV1A: state.massV1A,
      massV1B: state.massV1B,
      massV2: state.massV2,
    });

    const relation = res.v1Compatible ? '≥' : '<';
    document.getElementById('sl-osef-kpis').replaceChildren(
      el('strong', 'sl-outcome', res.verdict),
      el('span', 'sl-overlap', `Overlap ${res.iouV1AB.toFixed(2)} ${relation} ${res.tau.toFixed(2)}. ${res.v1Compatible ? 'A and B add up.' : 'A and B stand alone.'}`),
    );

    // Keep the labels as real text. Only the bars shrink on a phone.
    const host = document.getElementById('sl-osef-svg');
    const timeline = el('div', 'sl-timebars');
    timeline.append(el('h3', '', 'Clips in each video'));
    for (const iv of res.intervals) {
      const row = el('div', 'sl-timebar');
      const track = svgEl('svg', { viewBox: '0 0 50 7', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
      track.append(svgEl('rect', { x: 0, y: 0, width: 50, height: 7, class: 'sl-track' }));
      track.append(svgEl('rect', { x: iv.start, y: 0, width: iv.end - iv.start, height: 7,
        class: iv.video === 'V1' ? 'sl-blue-bar' : 'sl-clay-bar' }));
      for (const x of [10, 20, 30, 40]) track.append(svgEl('path', { d: `M${x} 0v7`, class: 'sl-tick' }));
      row.append(el('strong', '', iv.id), track, el('span', '', `${iv.start}–${iv.end} s`));
      timeline.append(row);
    }

    const tally = el('div', 'sl-tallies');
    for (const [key, title, lead] of [['single', 'Best clip', res.singleLeader], ['pooled', 'After pooling', res.pooledLeader]]) {
      const block = el('div', 'sl-tally');
      block.append(el('h3', '', title));
      for (const score of res.videoScores) {
        const row = el('div', 'sl-valuebar' + (lead === score.video ? ' sl-lead' : ''));
        const track = svgEl('svg', { viewBox: '0 0 100 6', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
        track.append(svgEl('rect', { x: 0, y: 0, width: 100, height: 6, class: 'sl-track' }));
        const id = score.video === 'V1' ? 'sl-blue-bar' : 'sl-clay-bar';
        if (key === 'pooled' && score.video === 'V1' && res.v1Compatible) {
          const cut = res.intervals[0].mass * 100;
          track.append(svgEl('rect', { x: 0, y: 0, width: cut, height: 6, class: id }),
            svgEl('rect', { x: cut, y: 0, width: res.intervals[1].mass * 100, height: 6, class: 'sl-added-bar' }),
            svgEl('path', { d: `M${cut} 0v6`, class: 'sl-cut' }));
        } else {
          track.append(svgEl('rect', { x: 0, y: 0, width: score[key] * 100, height: 6, class: id }));
        }
        row.append(el('span', '', score.video), track, el('span', '', score[key].toFixed(2)));
        block.append(row);
      }
      tally.append(block);
    }
    host.replaceChildren(timeline, tally);

    writeJson(4, res);
    markDone(4, performance.now() - t0);
  }

  function runAll() {
    const t0 = performance.now();
    runCell1();
    runCell2();
    runCell3();
    runCell4();
    const st = document.getElementById('sl-kernel-status');
    if (st) st.textContent = `4 cells ready · ${(performance.now() - t0).toFixed(1)} ms`;
    syncEmbedHeight();
  }

  document.addEventListener('DOMContentLoaded', () => {
    const params = new URLSearchParams(window.location.search);
    if (params.get('embed') === '1' || window.self !== window.top) document.body.classList.add('embedded-lab');

    const cellIds = ['sl-cell-rbac', 'sl-cell-strata', 'sl-cell-pruner', 'sl-cell-osef'];
    const runners = { 1: runCell1, 2: runCell2, 3: runCell3, 4: runCell4 };
    const focusCell = num => {
      state.activeCell = num;
      cellIds.forEach((id, i) => document.getElementById(id)?.classList.toggle('is-focused', i + 1 === num));
    };
    cellIds.forEach((id, i) => {
      const node = document.getElementById(id);
      if (!node) return;
      node.addEventListener('focusin', () => focusCell(i + 1));
      node.addEventListener('click', () => focusCell(i + 1));
    });

    document.getElementById('sl-run-all')?.addEventListener('click', runAll);
    const contextForm = document.getElementById('sl-context-form');
    contextForm.querySelector('[data-compare-dates]')?.addEventListener('click', () => {
      contextForm.elements.term.value = 'Tuesday Thursday';
      renderContextSearch();
      syncEmbedHeight();
    });
    contextForm.addEventListener('submit', event => {
      event.preventDefault();
      renderContextSearch();
      syncEmbedHeight();
    });
    document.getElementById('sl-reset')?.addEventListener('click', () => {
      contextForm.reset();
      state.rbacRole = 'public_client'; state.rbacMode = 'pre_filter';
      state.contextK = 262; state.hotExpertSlots = 192; state.kvDtype = 'INT8'; state.mtpAcceptPct = 72;
      state.prunerRole = 'researcher';
      state.tau = 0.50; state.massV1A = 0.30; state.massV1B = 0.29; state.massV2 = 0.31;
      document.getElementById('sl-ctx').value = '262'; document.getElementById('sl-ctx-val').textContent = '262';
      document.getElementById('sl-experts').value = '192'; document.getElementById('sl-experts-val').textContent = '192';
      document.getElementById('sl-mtp').value = '72'; document.getElementById('sl-mtp-val').textContent = '72';
      document.getElementById('sl-tau').value = '0.50'; document.getElementById('sl-tau-val').textContent = '0.50';
      document.getElementById('sl-m1a').value = '0.30'; document.getElementById('sl-m1a-val').textContent = '0.30';
      document.getElementById('sl-m1b').value = '0.29'; document.getElementById('sl-m1b-val').textContent = '0.29';
      document.getElementById('sl-m2').value = '0.31'; document.getElementById('sl-m2-val').textContent = '0.31';
      document.getElementById('sl-draft-to').value = CANONICAL_APPROVED_DRAFT.to;
      document.getElementById('sl-draft-subject').value = CANONICAL_APPROVED_DRAFT.subject;
      document.getElementById('sl-draft-body').value = CANONICAL_APPROVED_DRAFT.body;
      runAll();
    });

    document.querySelectorAll('[data-run-cell]').forEach(btn => {
      btn.addEventListener('click', () => { const n = Number(btn.dataset.runCell); focusCell(n); runners[n]?.(); syncEmbedHeight(); });
    });
    document.querySelectorAll('.sl-json-drawer').forEach(drawer => drawer.addEventListener('toggle', syncEmbedHeight));
    document.querySelectorAll('[data-rbac-role]').forEach(btn => btn.addEventListener('click', () => { state.rbacRole = btn.dataset.rbacRole; runCell1(); syncEmbedHeight(); }));
    document.querySelectorAll('[data-rbac-mode]').forEach(btn => btn.addEventListener('click', () => { state.rbacMode = btn.dataset.rbacMode; runCell1(); syncEmbedHeight(); }));
    document.querySelectorAll('[data-kv-dtype]').forEach(btn => btn.addEventListener('click', () => { state.kvDtype = btn.dataset.kvDtype; runCell2(); syncEmbedHeight(); }));
    document.querySelectorAll('[data-pruner-role]').forEach(btn => btn.addEventListener('click', () => { state.prunerRole = btn.dataset.prunerRole; runCell3(); syncEmbedHeight(); }));

    const bind = (id, valId, fn) => document.getElementById(id)?.addEventListener('input', e => {
      document.getElementById(valId).textContent = Number(e.target.step) < 1 && e.target.step
        ? Number(e.target.value).toFixed(2) : e.target.value;
      fn(Number(e.target.value));
      syncEmbedHeight();
    });
    bind('sl-ctx', 'sl-ctx-val', v => { state.contextK = v; runCell2(); });
    bind('sl-experts', 'sl-experts-val', v => { state.hotExpertSlots = v; runCell2(); });
    bind('sl-mtp', 'sl-mtp-val', v => { state.mtpAcceptPct = v; runCell2(); });
    bind('sl-tau', 'sl-tau-val', v => { state.tau = v; runCell4(); });
    bind('sl-m1a', 'sl-m1a-val', v => { state.massV1A = v; runCell4(); });
    bind('sl-m1b', 'sl-m1b-val', v => { state.massV1B = v; runCell4(); });
    bind('sl-m2', 'sl-m2-val', v => { state.massV2 = v; runCell4(); });

    ['sl-draft-to', 'sl-draft-subject', 'sl-draft-body'].forEach(id => {
      document.getElementById(id)?.addEventListener('input', () => { runCell3(); syncEmbedHeight(); });
    });
    document.getElementById('sl-tamper-btn')?.addEventListener('click', () => {
      const bodyEl = document.getElementById('sl-draft-body');
      bodyEl.value = bodyEl.value.endsWith('!') ? bodyEl.value.slice(0, -1) : `${bodyEl.value}!`;
      runCell3();
      syncEmbedHeight();
    });
    document.getElementById('sl-restore-draft-btn')?.addEventListener('click', () => {
      document.getElementById('sl-draft-to').value = CANONICAL_APPROVED_DRAFT.to;
      document.getElementById('sl-draft-subject').value = CANONICAL_APPROVED_DRAFT.subject;
      document.getElementById('sl-draft-body').value = CANONICAL_APPROVED_DRAFT.body;
      runCell3();
      syncEmbedHeight();
    });

    document.addEventListener('keydown', ev => {
      if (!ev.shiftKey || ev.key !== 'Enter') return;
      const host = document.activeElement?.closest?.('.sl-cell');
      const idx = host ? cellIds.indexOf(host.id) + 1 : state.activeCell;
      const cellNum = idx >= 1 && idx <= 4 ? idx : 1;
      ev.preventDefault();
      runners[cellNum]?.();
      const next = Math.min(4, cellNum + 1);
      focusCell(next);
      document.getElementById(cellIds[next - 1])?.focus({ preventScroll: true });
      syncEmbedHeight();
    });

    function initPaperVariantToggle() {
      const STORAGE_KEY = 'sunlit-paper-variant';
      const root = document.documentElement;
      if (!root?.dataset) return;
      const getVariant = () => (root.dataset.paper === 'forest' ? 'forest' : 'klein');
      const syncButtons = variant => {
        const isForest = variant === 'forest';
        const meta = document.querySelector('meta[name="theme-color"]');
        if (meta) meta.setAttribute('content', isForest ? '#f8f9f5' : '#fbfaf8');
        for (const btn of document.querySelectorAll('.paper-variant-btn, [data-paper-toggle]')) {
          btn.setAttribute('aria-pressed', String(isForest));
          const label = btn.querySelector('.paper-label');
          if (label) label.textContent = isForest ? 'Klein ink' : 'Forest ink';
        }
      };
      const applyVariant = (variant, persist = true) => {
        const next = variant === 'forest' ? 'forest' : 'klein';
        if (next === 'forest') root.dataset.paper = 'forest';
        else delete root.dataset.paper;
        if (persist) { try { localStorage.setItem(STORAGE_KEY, next); } catch {} }
        syncButtons(next);
        window.dispatchEvent(new CustomEvent('sunlit:paperchange', { detail: { variant: next } }));
      };
      try {
        const stored = localStorage.getItem(STORAGE_KEY);
        if (stored === 'forest') root.dataset.paper = 'forest';
        else if (stored === 'klein') delete root.dataset.paper;
      } catch {}
      syncButtons(getVariant());
      if (!window.__sunlitPaperBound) {
        window.__sunlitPaperBound = true;
        document.addEventListener('click', event => {
          const btn = event.target?.closest?.('.paper-variant-btn, [data-paper-toggle]');
          if (!btn) return;
          applyVariant(getVariant() === 'forest' ? 'klein' : 'forest');
        });
        window.addEventListener('storage', event => {
          if (event.key === STORAGE_KEY) applyVariant(event.newValue === 'forest' ? 'forest' : 'klein', false);
        });
      }
    }
    initPaperVariantToggle();

    runAll();
  });
}
