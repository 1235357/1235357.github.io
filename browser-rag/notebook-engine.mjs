// Pure-JS interactive RAG pipeline engine backing browser-rag/notebook.html.
// Zero DOM dependencies. Imports only ./bm25-retrieval.mjs and ./notebook-corpus.mjs.

import {
  DEFAULT_BM25_B,
  DEFAULT_BM25_K1,
  DEFAULT_RRF_K,
  computeReciprocalRankFusion,
  rankBm25Candidates,
  tokenizeLexical,
} from './bm25-retrieval.mjs';
import {
  DOCUMENTS as DEFAULT_DOCUMENTS,
  EVAL_BENCHMARK as DEFAULT_EVAL_BENCHMARK,
  STRUCTURED_TABLES as DEFAULT_STRUCTURED_TABLES,
} from './notebook-corpus.mjs';

const VECTOR_DIM = 64;
const PIPE_ROW_RE = /^\s*\|.*\|\s*$/;
const PIPE_SEP_RE = /^\s*\|(?:\s*:?-{2,}:?\s*\|)+\s*$/;

// 16 explicit semantic anchor subspaces (dims 0..15) paired with
// 32 unigram signed hash buckets (dims 16..47) and 16 char-trigram/bigram buckets (dims 48..63).
const CONCEPT_GROUPS = Object.freeze([
  ['c00:revenue-sales', ['revenue', 'sales', 'consolidated', 'total', 'growth', 'yoy', 'quarterly']],
  ['c01:compute-dc', ['compute', 'datacenter', 'data', 'center', 'cluster', 'hyperscale', 'sovereign']],
  ['c02:profit-margin', ['income', 'profit', 'margin', 'gross', 'operating', 'eps', 'earnings']],
  ['c03:cash-liquidity', ['cash', 'debt', 'liquidity', 'balance', 'free', 'flow', 'capex', 'securities']],
  ['c04:fiscal-period', ['fy2023', 'fy2024', 'fy2025', 'fy2026', 'q1', 'q4', 'annual', 'quarter', 'period']],
  ['c05:risk-supply', ['risk', 'bottleneck', 'foundry', 'wafer', 'substrate', 'export', 'concentration', 'backlog']],
  ['c06:chunking-ocr', ['chunk', 'chunking', 'ocr', 'paddleocr', 'deepseek', 'utf16', 'overlap', 'split', 'layout']],
  ['c07:bm25-hybrid-rrf', ['bm25', 'rrf', 'reciprocal', 'hybrid', 'lexical', 'rerank', 'colbert', 'cross', 'hyde']],
  ['c08:context-attention', ['context', 'attention', 'middle', 'lost', 'edges', 'prompt', 'token', 'budget', 'order']],
  ['c09:structured-sql', ['table', 'sql', 'dataframe', 'structured', 'schema', 'arithmetic', 'share', 'sum', 'row']],
  ['c10:eval-triad', ['eval', 'evaluation', 'triad', 'faithfulness', 'recall', 'precision', 'mrr', 'ndcg', 'ragas', 'deepeval']],
  ['c11:ray-scaling-cache', ['ray', 'actor', 'parquet', 'serve', 'prefix', 'prefixcacheaffinityrouter', 'ttft', 'cache', 'semantic']],
  ['c12:gpu-quant-kv', ['gpu', 'cpu', 'vram', 'kv', 'fp8', 'int4', 'bf16', 'quantization', 'speculative', 'vllm']],
  ['c13:optical-sku', ['cpo', '800g', '1600', 'sku', 'opt', 'optical', 'photonics', 'transceiver', 'switch']],
  ['c14:refusal-verify', ['refuse', 'refusal', 'verify', 'verification', 'citation', 'hallucination', 'abstain', 'yen', 'fy2027']],
  ['c15:geo-segment', ['north', 'america', 'europe', 'asia', 'pacific', 'edge', 'campus', 'region', 'segment']],
]);

const QUERY_SYNONYMS = Object.freeze({
  dc: ['data', 'center'],
  datacenter: ['data', 'center'],
  rev: ['revenue'],
  fy25: ['fy2025'],
  fy24: ['fy2024'],
  fy26: ['fy2026'],
  q1: ['quarterly', 'three', 'months'],
  ttft: ['time', 'first', 'token', 'prefill', 'prefix'],
  rrf: ['reciprocal', 'rank', 'fusion'],
  bm25: ['lexical', 'keyword', 'okapi'],
  ocr: ['paddleocr', 'layout', 'extraction'],
  cpo: ['packaged', 'optical', 'switch'],
  sku: ['identifier', 'transceiver'],
  bottleneck: ['foundry', 'substrate', 'wafer', 'cleanroom'],
  bottlenecks: ['foundry', 'substrate', 'wafer', 'cleanroom'],
  cash: ['marketable', 'securities', 'liquidity'],
  net: ['cash', 'debt'],
  share: ['percentage', 'consolidated'],
  geographic: ['region', 'north', 'america', 'europe', 'asia'],
  scaling: ['ray', 'workers', 'parquet', 'replicas'],
});

const UNANSWERABLE_REGEX =
  /\b(?:fy\s*2027|fy\s*2028|japanese\s+yen|jpy|euro|euros|eur|preferred\s+stockholders?|preferred\s+dividend|q4\s*fy\s*2026|q3\s*fy\s*2026)\b/i;

function matchUnanswerableMarkers(query) {
  const m = String(query || '').match(new RegExp(UNANSWERABLE_REGEX.source, 'gi'));
  return m ? Array.from(new Set(m.map((s) => s.trim()))) : [];
}

function clamp(value, lo, hi, fallback) {
  const n = Number(value);
  if (!Number.isFinite(n)) return fallback;
  return Math.min(hi, Math.max(lo, n));
}

function insideSurrogatePair(text, offset) {
  if (offset <= 0 || offset >= text.length) return false;
  const hi = text.charCodeAt(offset - 1);
  const lo = text.charCodeAt(offset);
  return hi >= 0xd800 && hi <= 0xdbff && lo >= 0xdc00 && lo <= 0xdfff;
}

function adjustBoundary(text, offset, stepForward = false) {
  if (!insideSurrogatePair(text, offset)) return offset;
  return stepForward ? Math.min(text.length, offset + 1) : Math.max(0, offset - 1);
}

function fnv1a32(str) {
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

function findLineSpans(text) {
  const lines = [];
  let pos = 0;
  while (pos < text.length) {
    const nl = text.indexOf('\n', pos);
    const end = nl === -1 ? text.length : nl;
    const raw = text.slice(pos, end);
    lines.push({ start: pos, end, text: raw });
    pos = nl === -1 ? text.length : nl + 1;
  }
  return lines;
}

function findTableSpans(text) {
  const lines = findLineSpans(text);
  const spans = [];
  let i = 0;
  while (i < lines.length) {
    if (
      PIPE_ROW_RE.test(lines[i].text) &&
      i + 1 < lines.length &&
      PIPE_SEP_RE.test(lines[i + 1].text)
    ) {
      const start = lines[i].start;
      const headerEnd = lines[i + 1].end;
      let j = i + 2;
      while (j < lines.length && PIPE_ROW_RE.test(lines[j].text)) {
        j++;
      }
      const end = lines[j - 1].end;
      spans.push({ start, end, headerEnd });
      i = j;
    } else {
      i++;
    }
  }
  return spans;
}

function evaluateTableCoverage(start, end, slice, tableSpans) {
  const hasPipe = PIPE_ROW_RE.test(slice) || /\|\s*[^|\n]+\s*\|/.test(slice);
  if (!tableSpans.length) {
    return { hasTable: hasPipe, tableSplit: false };
  }
  let intersects = false;
  let split = false;
  for (const tbl of tableSpans) {
    if (start < tbl.end && end > tbl.start) {
      intersects = true;
      // If chunk begins mid-table after header or cuts before table ends, table row integrity broke.
      if (start > tbl.start || end < tbl.end) {
        split = true;
      }
    }
  }
  return { hasTable: intersects || hasPipe, tableSplit: split };
}

function findSentenceSpans(text) {
  const lines = findLineSpans(text);
  const units = [];
  for (const line of lines) {
    if (!line.text.trim()) continue;
    // Keep table lines and markdown headings intact as line units; split long prose sentences cleanly.
    if (PIPE_ROW_RE.test(line.text) || PIPE_SEP_RE.test(line.text) || /^\s*#/.test(line.text)) {
      units.push({ start: line.start, end: line.end, text: line.text, isProse: false });
      continue;
    }
    const re = /[^.!?]+(?:[.!?]+(?=\s|$)|$)/g;
    let match;
    let pushed = false;
    while ((match = re.exec(line.text)) !== null) {
      const rawSeg = match[0];
      const lead = rawSeg.search(/\S/);
      if (lead < 0) continue;
      const absStart = line.start + match.index + lead;
      const trimmedEnd = match.index + rawSeg.trimEnd().length;
      const absEnd = line.start + trimmedEnd;
      if (absEnd > absStart) {
        units.push({ start: absStart, end: absEnd, text: text.slice(absStart, absEnd), isProse: true });
        pushed = true;
      }
    }
    if (!pushed) {
      units.push({ start: line.start, end: line.end, text: line.text, isProse: true });
    }
  }
  return units;
}

function slicePageFixed(pageText, chunkSize, overlap) {
  const tableSpans = findTableSpans(pageText);
  const out = [];
  let start = 0;
  let prevEnd = 0;
  while (start < pageText.length) {
    let end = Math.min(start + chunkSize, pageText.length);
    end = adjustBoundary(pageText, end, false);
    if (end <= start) end = Math.min(pageText.length, start + 1);
    const slice = pageText.slice(start, end);
    const overlapChars = out.length > 0 && prevEnd > start ? prevEnd - start : 0;
    const { hasTable, tableSplit } = evaluateTableCoverage(start, end, slice, tableSpans);
    out.push({ startUtf16: start, endUtf16: end, overlapChars, text: slice, hasTable, tableSplit });
    prevEnd = end;
    if (end >= pageText.length) break;
    let next = end - overlap;
    next = adjustBoundary(pageText, next, true);
    start = next > start ? next : end;
  }
  return out;
}

function slicePageSentence(pageText, chunkSize, overlap) {
  const tableSpans = findTableSpans(pageText);
  const units = findSentenceSpans(pageText);
  if (!units.length) return [];
  const out = [];
  let idx = 0;
  let prevEnd = 0;
  let prevCarryUnits = [];

  while (idx < units.length) {
    const startUnits = [];
    let overlapChars = 0;

    if (out.length > 0 && overlap > 0 && prevCarryUnits.length) {
      // Carry trailing units whose total fits within overlap budget (without exceeding 45% of chunkSize).
      let acc = 0;
      const maxOv = Math.min(overlap, Math.floor(chunkSize * 0.45));
      for (let k = prevCarryUnits.length - 1; k >= 0; k--) {
        const u = prevCarryUnits[k];
        if (acc + u.text.length > maxOv && startUnits.length > 0) break;
        if (u.text.length <= maxOv) {
          startUnits.unshift(u);
          acc += u.text.length + 1;
        }
      }
      if (startUnits.length) {
        overlapChars = prevEnd - startUnits[0].start;
      }
    }

    const active = [...startUnits];
    const baseStart = active.length ? active[0].start : units[idx].start;
    while (idx < units.length) {
      const nextU = units[idx];
      const proposedEnd = nextU.end;
      if (active.length > startUnits.length && proposedEnd - baseStart > chunkSize) {
        break;
      }
      active.push(nextU);
      idx++;
      if (proposedEnd - baseStart >= chunkSize) break;
    }

    const startUtf16 = active[0].start;
    const endUtf16 = active[active.length - 1].end;
    const slice = pageText.slice(startUtf16, endUtf16);
    const { hasTable, tableSplit } = evaluateTableCoverage(startUtf16, endUtf16, slice, tableSpans);
    out.push({
      startUtf16,
      endUtf16,
      overlapChars: Math.max(0, Math.min(overlapChars, slice.length)),
      text: slice,
      hasTable,
      tableSplit,
    });
    prevEnd = endUtf16;
    prevCarryUnits = active.filter((u) => u.isProse);
  }
  return out;
}

function slicePageSectionTable(pageText, chunkSize, overlap) {
  const tableSpans = findTableSpans(pageText);
  const blocks = [];
  let cursor = 0;

  for (const tbl of tableSpans) {
    if (tbl.start > cursor) {
      const prose = pageText.slice(cursor, tbl.start);
      if (prose.trim()) blocks.push({ kind: 'prose', start: cursor, end: tbl.start, text: prose });
    }
    blocks.push({ kind: 'table', start: tbl.start, end: tbl.end, text: pageText.slice(tbl.start, tbl.end) });
    cursor = tbl.end;
  }
  if (cursor < pageText.length) {
    const tail = pageText.slice(cursor);
    if (tail.trim()) blocks.push({ kind: 'prose', start: cursor, end: pageText.length, text: tail });
  }

  const out = [];
  for (const blk of blocks) {
    if (blk.kind === 'table') {
      // Keep every Markdown/pipe table intact with its header so zero table rows get orphaned.
      const trimmedLead = blk.text.search(/\S/);
      const trimmedEnd = blk.text.trimEnd().length;
      const startUtf16 = blk.start + Math.max(0, trimmedLead);
      const endUtf16 = blk.start + trimmedEnd;
      const slice = pageText.slice(startUtf16, endUtf16);
      out.push({ startUtf16, endUtf16, overlapChars: 0, text: slice, hasTable: true, tableSplit: false });
      continue;
    }

    // Sub-slice prose blocks on sentence/section boundaries, adding overlap strictly inside the prose block.
    const units = findSentenceSpans(blk.text);
    if (!units.length) continue;
    let ui = 0;
    let prevLocalEnd = 0;
    let prevCarry = [];
    while (ui < units.length) {
      const prefix = [];
      let ovChars = 0;
      if (prevCarry.length && overlap > 0) {
        const maxOv = Math.min(overlap, Math.floor(chunkSize * 0.4));
        let acc = 0;
        for (let k = prevCarry.length - 1; k >= 0; k--) {
          const u = prevCarry[k];
          if (acc + u.text.length > maxOv && prefix.length > 0) break;
          if (u.text.length <= maxOv) {
            prefix.unshift(u);
            acc += u.text.length + 1;
          }
        }
        if (prefix.length) ovChars = prevLocalEnd - prefix[0].start;
      }

      const active = [...prefix];
      const baseStart = active.length ? active[0].start : units[ui].start;
      while (ui < units.length) {
        const nu = units[ui];
        if (active.length > prefix.length && nu.end - baseStart > chunkSize) break;
        active.push(nu);
        ui++;
        if (nu.end - baseStart >= chunkSize) break;
      }
      const startUtf16 = blk.start + active[0].start;
      const endUtf16 = blk.start + active[active.length - 1].end;
      const slice = pageText.slice(startUtf16, endUtf16);
      out.push({
        startUtf16,
        endUtf16,
        overlapChars: Math.max(0, Math.min(ovChars, slice.length)),
        text: slice,
        hasTable: false,
        tableSplit: false,
      });
      prevLocalEnd = active[active.length - 1].end;
      prevCarry = active;
    }
  }
  return out;
}

function buildHistogramBins(lengths, chunkSize) {
  if (!lengths.length) return [];
  const minL = Math.min(...lengths);
  const maxL = Math.max(...lengths, minL + 1, chunkSize);
  const numBins = 6;
  const step = Math.max(20, Math.ceil((maxL - minL + 1) / numBins));
  const bins = [];
  for (let i = 0; i < numBins; i++) {
    const lo = minL + i * step;
    const hi = lo + step - 1;
    const count = lengths.filter((len) =>
      len >= lo && (i === numBins - 1 ? len <= maxL + step : len <= hi),
    ).length;
    bins.push({ label: `${lo}-${hi}`, minLen: lo, maxLen: hi, count });
  }
  return bins;
}

export function chunkDocuments(documents = DEFAULT_DOCUMENTS, options = {}) {
  const docs = Array.isArray(documents) ? documents : DEFAULT_DOCUMENTS;
  const rawStrategy = options?.strategy ?? 'section-table';
  const strategy = ['fixed', 'sentence', 'section-table'].includes(rawStrategy)
    ? rawStrategy
    : 'section-table';
  const chunkSize = Math.round(clamp(options?.chunkSize, 120, 2000, 360));
  const overlap = Math.min(chunkSize - 20, Math.round(clamp(options?.overlap, 0, 500, 64)));

  const chunks = [];
  let ordinal = 0;
  let tableCount = 0;
  let tableSplitCount = 0;

  for (const doc of docs) {
    if (!doc || !Array.isArray(doc.pages)) continue;
    for (const page of doc.pages) {
      const pageText = typeof page?.text === 'string' ? page.text : '';
      if (!pageText.trim()) continue;
      const pageNumber = Number.isInteger(page.pageNumber) ? page.pageNumber : 1;
      const pageLabel = page.label ?? `p.${pageNumber}`;

      let slices;
      if (strategy === 'fixed') {
        slices = slicePageFixed(pageText, chunkSize, overlap);
      } else if (strategy === 'sentence') {
        slices = slicePageSentence(pageText, chunkSize, overlap);
      } else {
        slices = slicePageSectionTable(pageText, chunkSize, overlap);
      }

      for (const s of slices) {
        if (!s.text.trim()) continue;
        const id = `${doc.id}::p${pageNumber}::u16-${s.startUtf16}-${s.endUtf16}`;
        if (s.hasTable) tableCount++;
        if (s.tableSplit) tableSplitCount++;
        chunks.push({
          id,
          chunkId: id,
          ordinal: ordinal++,
          docId: doc.id,
          docTitle: doc.title ?? doc.id,
          collection: doc.collection ?? 'custom',
          fiscalPeriod: doc.fiscalPeriod ?? 'Reference',
          docType: doc.docType ?? 'reference',
          pageNumber,
          pageLabel,
          startUtf16: s.startUtf16,
          endUtf16: s.endUtf16,
          overlapChars: s.overlapChars,
          length: s.text.length,
          text: s.text,
          hasTable: s.hasTable,
          tableSplit: s.tableSplit,
        });
      }
    }
  }

  const lengths = chunks.map((c) => c.length);
  const totalChunks = chunks.length;
  const avgLength = totalChunks ? lengths.reduce((a, b) => a + b, 0) / totalChunks : 0;
  const minLength = totalChunks ? Math.min(...lengths) : 0;
  const maxLength = totalChunks ? Math.max(...lengths) : 0;

  return {
    strategy,
    chunkSize,
    overlap,
    chunks,
    stats: {
      totalChunks,
      avgLength: Number(avgLength.toFixed(1)),
      minLength,
      maxLength,
      tableCount,
      tableSplitCount,
    },
    histogramBins: buildHistogramBins(lengths, chunkSize),
  };
}

// Build fast lookup from normalized token -> list of semantic concept indices [0..15]
const TOKEN_CONCEPTS = (() => {
  const map = new Map();
  CONCEPT_GROUPS.forEach(([, terms], idx) => {
    for (const term of terms) {
      const list = map.get(term) ?? [];
      list.push(idx);
      map.set(term, list);
    }
  });
  return map;
})();

function safeLexicalTokens(text) {
  if (typeof text !== 'string' || !text.trim()) return [];
  try {
    return [...tokenizeLexical(text)];
  } catch {
    return [];
  }
}

function l2Normalize(arr) {
  let sumSq = 0;
  for (let i = 0; i < arr.length; i++) sumSq += arr[i] * arr[i];
  if (sumSq <= 0) return arr;
  const inv = 1 / Math.sqrt(sumSq);
  for (let i = 0; i < arr.length; i++) arr[i] *= inv;
  return arr;
}

function projectTextVector(text, dfMap, totalDocs) {
  const vec = new Array(VECTOR_DIM).fill(0);
  const tokens = safeLexicalTokens(text);
  if (!tokens.length) return vec;

  const tfMap = new Map();
  for (const tok of tokens) tfMap.set(tok, (tfMap.get(tok) ?? 0) + 1);
  const N = Math.max(1, totalDocs);

  for (const [tok, tf] of tfMap.entries()) {
    const df = dfMap.get(tok) ?? 0;
    const idf = Math.log(1 + (N - df + 0.5) / (df + 0.5));
    const weight = (1 + Math.log(tf)) * idf;

    // 1. Concept channels (dims 0..15)
    const concepts = TOKEN_CONCEPTS.get(tok);
    if (concepts) {
      for (const ci of concepts) {
        vec[ci] += weight * 1.15;
      }
    }

    // 2. Signed unigram hash subspace (dims 16..47)
    const h = fnv1a32(tok);
    const bucket = 16 + (h % 32);
    const sign = (h & 32) === 0 ? 1 : -1;
    vec[bucket] += sign * weight;

    // 3. Signed char trigram subspace (dims 48..63), length-normalized so long unseen tokens do not swamp unigrams
    if (tok.length >= 3) {
      const triCount = tok.length - 2;
      const triWeight = (weight * 0.18) / Math.sqrt(triCount);
      for (let i = 0; i <= tok.length - 3; i++) {
        const tri = tok.slice(i, i + 3);
        const th = fnv1a32(tri);
        const tb = 48 + (th % 16);
        const ts = (th & 16) === 0 ? 1 : -1;
        vec[tb] += ts * triWeight;
      }
    }
  }

  // Bigram phrase coupling into trigram/phrase dims (48..63)
  for (let i = 0; i < tokens.length - 1; i++) {
    const bg = `${tokens[i]}_${tokens[i + 1]}`;
    const bh = fnv1a32(bg);
    const bb = 48 + (bh % 16);
    const bs = (bh & 16) === 0 ? 1 : -1;
    vec[bb] += bs * 0.45;
  }

  return l2Normalize(vec);
}

function powerIterationEigenvector(cov, seedInit, iterations = 36) {
  const d = cov.length;
  const v = l2Normalize([...seedInit]);
  for (let it = 0; it < iterations; it++) {
    const next = new Array(d).fill(0);
    for (let i = 0; i < d; i++) {
      let s = 0;
      const row = cov[i];
      for (let j = 0; j < d; j++) s += row[j] * v[j];
      next[i] = s;
    }
    l2Normalize(next);
    for (let i = 0; i < d; i++) v[i] = next[i];
  }
  // Rayleigh quotient eigenvalue estimate
  let eigenVal = 0;
  for (let i = 0; i < d; i++) {
    let rowDot = 0;
    for (let j = 0; j < d; j++) rowDot += cov[i][j] * v[j];
    eigenVal += v[i] * rowDot;
  }
  return { vector: v, eigenvalue: Math.max(0, eigenVal) };
}

function computePca2d(rawVectors, chunks) {
  const n = rawVectors.length;
  const d = VECTOR_DIM;
  const mean = new Array(d).fill(0);
  if (n === 0) {
    return {
      basis: { mean, pc1: new Array(d).fill(0), pc2: new Array(d).fill(0) },
      points: [],
    };
  }

  for (const vec of rawVectors) {
    for (let j = 0; j < d; j++) mean[j] += vec[j];
  }
  for (let j = 0; j < d; j++) mean[j] /= n;

  const centered = rawVectors.map((vec) => vec.map((val, j) => val - mean[j]));
  const cov = Array.from({ length: d }, () => new Array(d).fill(0));
  for (const row of centered) {
    for (let i = 0; i < d; i++) {
      const ri = row[i];
      if (ri === 0) continue;
      for (let j = i; j < d; j++) {
        cov[i][j] += ri * row[j];
      }
    }
  }
  for (let i = 0; i < d; i++) {
    for (let j = i; j < d; j++) {
      cov[i][j] /= n;
      cov[j][i] = cov[i][j];
    }
  }

  const seed1 = Array.from({ length: d }, (_, j) => Math.sin(j + 1) + 0.35);
  const { vector: pc1, eigenvalue: lam1 } = powerIterationEigenvector(cov, seed1);

  const cov2 = cov.map((row, i) => row.map((val, j) => val - lam1 * pc1[i] * pc1[j]));
  const seed2 = Array.from({ length: d }, (_, j) => Math.cos((j + 1) * 1.7) - 0.2);
  // Orthogonalize initial seed against pc1
  let dot12 = 0;
  for (let j = 0; j < d; j++) dot12 += seed2[j] * pc1[j];
  for (let j = 0; j < d; j++) seed2[j] -= dot12 * pc1[j];
  const { vector: pc2 } = powerIterationEigenvector(cov2, seed2);

  const project = (vec) => {
    let x = 0;
    let y = 0;
    for (let j = 0; j < d; j++) {
      const c = vec[j] - mean[j];
      x += c * pc1[j];
      y += c * pc2[j];
    }
    return { x: Number(x.toFixed(5)), y: Number(y.toFixed(5)) };
  };

  const points = chunks.map((ch, idx) => {
    const coords = project(rawVectors[idx]);
    return {
      chunkId: ch.id,
      docId: ch.docId,
      collection: ch.collection,
      fiscalPeriod: ch.fiscalPeriod,
      x: coords.x,
      y: coords.y,
    };
  });

  return { basis: { mean, pc1, pc2 }, points };
}

export function buildVectorIndex(chunksInput) {
  const chunks = Array.isArray(chunksInput)
    ? chunksInput
    : Array.isArray(chunksInput?.chunks)
      ? chunksInput.chunks
      : [];

  const dfMap = new Map();
  let totalTokens = 0;
  for (const ch of chunks) {
    const toks = safeLexicalTokens(ch.text ?? '');
    totalTokens += toks.length;
    const seen = new Set(toks);
    for (const tok of seen) dfMap.set(tok, (dfMap.get(tok) ?? 0) + 1);
  }

  const avgdl = chunks.length > 0 ? totalTokens / chunks.length : 0;
  const vectors = new Map();
  const rawList = [];
  for (const ch of chunks) {
    const vec = projectTextVector(ch.text ?? '', dfMap, chunks.length);
    vectors.set(ch.id, vec);
    rawList.push(vec);
  }

  const { basis, points } = computePca2d(rawList, chunks);
  const featureNames = [
    ...CONCEPT_GROUPS.map(([name]) => name),
    ...Array.from({ length: 32 }, (_, i) => `u${16 + i}`),
    ...Array.from({ length: 16 }, (_, i) => `tri${48 + i}`),
  ];

  return {
    dim: VECTOR_DIM,
    chunks,
    vocabSize: dfMap.size,
    avgdl: Number(avgdl.toFixed(2)),
    dfMap,
    vectors,
    pca2d: points,
    pcaBasis: basis,
    featureNames,
  };
}

function detectExplicitPeriodMention(query) {
  const q = String(query || '').toLowerCase();
  const matches = [];
  if (/\bq1[\s-]*fy\s*2026\b/i.test(q)) matches.push('Q1 FY2026');
  if (/\bq1[\s-]*fy\s*2025\b/i.test(q)) matches.push('Q1 FY2025');
  if (/\bfy\s*2027\b/i.test(q)) matches.push('FY2027');
  if (/\bfy\s*2025\b/i.test(q) && !/\bq1[\s-]*fy\s*2025\b/i.test(q)) matches.push('FY2025');
  if (/\bfy\s*2024\b/i.test(q)) matches.push('FY2024');
  if (/\bfy\s*2023\b/i.test(q)) matches.push('FY2023');
  return matches;
}

function rewriteQueryText(query, enableRewrite) {
  const original = String(query || '').trim();
  if (!enableRewrite || !original) {
    return { originalQuery: original, rewrittenQuery: original, expandedTerms: [] };
  }
  const baseTokens = safeLexicalTokens(original);
  const seen = new Set(baseTokens);
  const expanded = [];
  for (const tok of baseTokens) {
    const syns = QUERY_SYNONYMS[tok];
    if (!syns) continue;
    for (const s of syns) {
      if (!seen.has(s)) {
        seen.add(s);
        expanded.push(s);
      }
    }
  }
  const rewrittenQuery = expanded.length ? `${original} ${expanded.join(' ')}` : original;
  return { originalQuery: original, rewrittenQuery, expandedTerms: expanded };
}

function computeRerankBoost(chunk, originalQuery, rewrittenQuery) {
  const qLower = originalQuery.toLowerCase();
  const cLower = String(chunk.text || '').toLowerCase();
  let boost = 0;

  // 1. Period alignment signal (+0.008 match, -0.006 wrong financial period decoy)
  const mentionedPeriods = detectExplicitPeriodMention(qLower);
  if (mentionedPeriods.length && chunk.fiscalPeriod && chunk.fiscalPeriod !== 'Reference') {
    if (mentionedPeriods.includes(chunk.fiscalPeriod)) {
      boost += 0.008;
    } else if (/^FY\d{4}|^Q\d/.test(chunk.fiscalPeriod)) {
      boost -= 0.006;
    }
  }

  // 2. Exact hyphenated SKU / alphanumeric code or phrase hit boost
  const exactCodes = originalQuery.match(/\b[A-Za-z]{2,}-\d+[A-Za-z0-9-]*\b|\bPrefixCacheAffinityRouter\b/gi) ?? [];
  for (const code of exactCodes) {
    if (cLower.includes(code.toLowerCase())) boost += 0.009;
  }

  // 3. Adjacent query bigram coverage
  const qToks = safeLexicalTokens(originalQuery);
  let bigramHits = 0;
  let bigramTotal = 0;
  for (let i = 0; i < qToks.length - 1; i++) {
    const bg = `${qToks[i]} ${qToks[i + 1]}`;
    bigramTotal++;
    if (cLower.includes(bg)) bigramHits++;
  }
  if (bigramTotal > 0 && bigramHits > 0) {
    boost += 0.005 * (bigramHits / bigramTotal);
  }

  // 4. Table integrity adjustment when query seeks structured figures
  if (/\b(revenue|income|margin|share|cash|debt|table|ttft|fp8)\b/i.test(rewrittenQuery)) {
    if (chunk.hasTable && !chunk.tableSplit) boost += 0.003;
    if (chunk.tableSplit) boost -= 0.004;
  }

  return Number(boost.toFixed(6));
}

export function runRetrievalPipeline(indexResult, query, options = {}) {
  const index = indexResult && Array.isArray(indexResult.chunks) ? indexResult : buildVectorIndex([]);
  const rawMode = options?.mode ?? 'hybrid-rerank';
  const mode = ['dense', 'bm25', 'hybrid', 'hybrid-rrf', 'hybrid-rerank'].includes(rawMode)
    ? (rawMode === 'hybrid-rrf' ? 'hybrid' : rawMode)
    : 'hybrid-rerank';
  const topK = Math.round(clamp(options?.topK, 1, 50, 5));
  const k1 = clamp(options?.k1, 0, 5, DEFAULT_BM25_K1);
  const b = clamp(options?.b, 0, 1, DEFAULT_BM25_B);
  const rrfK = clamp(options?.rrfK, 1, 200, DEFAULT_RRF_K);
  const queryRewrite = options?.queryRewrite !== false;
  const periodFilter = options?.periodFilter ?? 'all';
  const collectionFilter = options?.collectionFilter ?? 'all';

  const { originalQuery, rewrittenQuery, expandedTerms } = rewriteQueryText(query, queryRewrite);

  const filteredChunks = index.chunks.filter((ch) => {
    if (collectionFilter && collectionFilter !== 'all' && ch.collection !== collectionFilter) return false;
    if (periodFilter && periodFilter !== 'all' && ch.fiscalPeriod !== periodFilter) return false;
    return true;
  });

  const rewrittenTokens = safeLexicalTokens(rewrittenQuery);
  const queryTf = new Map();
  for (const t of rewrittenTokens) queryTf.set(t, (queryTf.get(t) ?? 0) + 1);
  const totalN = Math.max(1, index.chunks.length);
  const queryTokens = [];
  for (const [term, tf] of queryTf.entries()) {
    const df = index.dfMap?.get?.(term) ?? 0;
    const idf = Math.log(1 + (totalN - df + 0.5) / (df + 0.5));
    queryTokens.push({ term, tf, df, idf: Number(idf.toFixed(4)) });
  }

  const queryVector = projectTextVector(rewrittenQuery, index.dfMap ?? new Map(), totalN);
  let queryPca2d = { x: 0, y: 0 };
  if (index.pcaBasis) {
    const { mean, pc1, pc2 } = index.pcaBasis;
    let qx = 0;
    let qy = 0;
    for (let j = 0; j < VECTOR_DIM; j++) {
      const c = queryVector[j] - (mean[j] ?? 0);
      qx += c * (pc1[j] ?? 0);
      qy += c * (pc2[j] ?? 0);
    }
    queryPca2d = { x: Number(qx.toFixed(5)), y: Number(qy.toFixed(5)) };
  }

  if (!filteredChunks.length || !rewrittenTokens.length) {
    return {
      originalQuery,
      rewrittenQuery,
      expandedTerms,
      queryTokens,
      queryVector,
      queryPca2d,
      filteredCount: filteredChunks.length,
      denseRanking: [],
      bm25Ranking: [],
      hybridRanking: [],
      selectedCandidates: [],
    };
  }

  // 1. Dense Cosine Similarity
  const denseScored = filteredChunks.map((ch, idx) => {
    const cVec = index.vectors?.get?.(ch.id) ?? [];
    let dot = 0;
    for (let j = 0; j < VECTOR_DIM; j++) dot += (queryVector[j] ?? 0) * (cVec[j] ?? 0);
    return { chunk: ch, denseScore: Number(dot.toFixed(6)), localOrdinal: idx };
  });
  denseScored.sort((a, c) => (c.denseScore !== a.denseScore ? c.denseScore - a.denseScore : a.localOrdinal - c.localOrdinal));

  const denseInfoById = new Map();
  denseScored.forEach((entry, rankIdx) => {
    denseInfoById.set(entry.chunk.id, { denseScore: entry.denseScore, rankDense: rankIdx + 1 });
  });

  // 2. Pure-JS Okapi BM25 via ./bm25-retrieval.mjs
  const adapterArtifact = {
    schemaVersion: 1,
    source: { sha256: null, fileName: 'notebook-corpus' },
    chunks: filteredChunks.map((ch) => ({
      id: ch.id,
      physicalPageNumber: ch.pageNumber,
      pageLabel: ch.pageLabel,
      startUtf16: ch.startUtf16,
      endUtf16: ch.endUtf16,
      text: ch.text,
    })),
  };
  const bm25Out = rankBm25Candidates(adapterArtifact, rewrittenQuery, {
    topK: filteredChunks.length,
    k1,
    b,
  });

  const bm25InfoById = new Map();
  bm25Out.ranked.forEach((entry, rankIdx) => {
    const mappedTerms = entry.matchedTerms.map((m) => ({
      term: m.term,
      tf: m.tf,
      df: m.df,
      idf: m.idf,
      docLength: m.docLength,
      normFactor: m.normFactor,
      tfNorm: m.idf > 0 ? m.termScore / m.idf : 0,
      score: m.termScore,
      termScore: m.termScore,
    }));
    bm25InfoById.set(entry.chunkId, {
      bm25Score: Number(entry.score.toFixed(6)),
      rankBm25: rankIdx + 1,
      docLength: entry.docLength,
      matchedTerms: mappedTerms,
    });
  });

  // 3. RRF Fusion via computeReciprocalRankFusion (non-zero matched lists)
  const bm25NonZero = {
    sourceSha256: null,
    candidates: bm25Out.candidates.map((c) => ({ ...c })),
  };
  const denseForRrf = {
    sourceSha256: null,
    candidates: denseScored
      .filter((d) => d.denseScore > 0)
      .slice(0, Math.max(topK * 3, 18))
      .map((d) => ({ chunkId: d.chunk.id, ordinal: d.chunk.ordinal, score: d.denseScore })),
  };
  const rrfOut = computeReciprocalRankFusion(bm25NonZero, denseForRrf, { k: rrfK });
  const rrfById = new Map();
  for (const r of rrfOut.results) {
    rrfById.set(r.chunkId, { rrfScore: r.rrfScore, formulaBreakdown: r.formulaBreakdown });
  }

  // 4. Unified candidate records & Hybrid+Rerank ranking
  const hybridAll = filteredChunks.map((ch) => {
    const dInfo = denseInfoById.get(ch.id) ?? { denseScore: 0, rankDense: filteredChunks.length };
    const bInfo = bm25InfoById.get(ch.id) ?? {
      bm25Score: 0,
      rankBm25: filteredChunks.length,
      docLength: 0,
      matchedTerms: [],
    };
    const rInfo = rrfById.get(ch.id) ?? { rrfScore: 0, formulaBreakdown: '' };
    const rerankBoost = mode === 'hybrid-rerank' ? computeRerankBoost(ch, originalQuery, rewrittenQuery) : 0;
    const hybridScore = Number((rInfo.rrfScore + rerankBoost).toFixed(6));

    return {
      ...ch,
      denseScore: dInfo.denseScore,
      bm25Score: bInfo.bm25Score,
      rrfScore: Number(rInfo.rrfScore.toFixed(6)),
      rerankBoost,
      finalScore: hybridScore,
      rankDense: dInfo.rankDense,
      rankBm25: bInfo.rankBm25,
      rankHybrid: 0,
      rankDeltaFromDense: 0,
      matchedTerms: bInfo.matchedTerms,
      docLength: bInfo.docLength,
      rrfFormula: rInfo.formulaBreakdown,
    };
  });

  hybridAll.sort((a, c) => (c.finalScore !== a.finalScore ? c.finalScore - a.finalScore : a.ordinal - c.ordinal));
  hybridAll.forEach((item, idx) => {
    item.rankHybrid = idx + 1;
    item.rankDeltaFromDense = item.rankDense - item.rankHybrid;
  });

  const byId = new Map(hybridAll.map((item) => [item.id, item]));
  const denseRanking = denseScored.map((d) => ({
    ...byId.get(d.chunk.id),
    finalScore: d.denseScore,
  }));
  const bm25Ranking = bm25Out.ranked.map((r) => ({
    ...byId.get(r.chunkId),
    finalScore: Number(r.score.toFixed(6)),
  }));
  const hybridRanking = hybridAll.map((item) => ({ ...item }));

  let activeList;
  if (mode === 'dense') activeList = denseRanking;
  else if (mode === 'bm25') activeList = bm25Ranking.filter((c) => c.bm25Score > 0);
  else activeList = hybridRanking;

  const selectedCandidates = activeList.slice(0, topK);

  return {
    originalQuery,
    rewrittenQuery,
    expandedTerms,
    queryTokens,
    queryVector,
    queryPca2d,
    filteredCount: filteredChunks.length,
    denseRanking,
    bm25Ranking,
    hybridRanking,
    selectedCandidates,
  };
}

function estimateTokens(text) {
  const s = String(text || '');
  return Math.max(1, Math.ceil(s.length / 4));
}

export function assemblePromptContext(selectedCandidates = [], query = '', options = {}) {
  const candidates = Array.isArray(selectedCandidates) ? selectedCandidates : [];
  const rawOrder = options?.ordering ?? 'edges-first';
  const ordering = ['edges-first', 'score-desc'].includes(rawOrder) ? rawOrder : 'edges-first';
  const maxTokens = Math.round(clamp(options?.maxTokens, 200, 8000, 1200));

  const tagged = candidates.map((cand, idx) => ({
    ...cand,
    citationId: cand.citationId || `E${idx + 1}`,
    sourceRank: idx + 1,
    estTokens: estimateTokens(cand.text || '') + 14,
  }));

  const systemPrompt =
    'System: Use only retrieved evidence below. Verify fiscal period, segment scope, and currency units. ' +
    'Cite sources as [E1]..[Ek]. If support is missing, state insufficient evidence cleanly.';
  const systemTokens = estimateTokens(systemPrompt);
  const questionTokens = estimateTokens(query) + 12;

  // Budget-select in relevance order (#1, #2, ...) BEFORE edge reordering so tight budgets never drop #2 before #5.
  const kept = [];
  const droppedIds = [];
  let evidenceTokens = 0;

  for (const item of tagged) {
    if (systemTokens + questionTokens + evidenceTokens + item.estTokens <= maxTokens) {
      kept.push(item);
      evidenceTokens += item.estTokens;
    } else {
      droppedIds.push(item.id || item.chunkId);
    }
  }

  let ordered;
  if (ordering === 'edges-first' && kept.length >= 3) {
    // Interleave edges-first: [E1, E3, E5, ..., E4, E2]
    const left = [];
    const right = [];
    for (let i = 0; i < kept.length; i++) {
      if (i % 2 === 0) left.push(kept[i]);
      else right.unshift(kept[i]);
    }
    ordered = [...left, ...right];
  } else {
    ordered = [...kept];
  }

  const n = ordered.length;
  const orderedEvidence = ordered.map((item, idx) => {
    const u = n <= 1 ? 0 : idx / (n - 1);
    const attentionWeight = Number((0.35 + 0.62 * Math.pow(2 * (u - 0.5), 2)).toFixed(3));
    return {
      ...item,
      contextSlot: idx + 1,
      attentionWeight,
    };
  });

  const attentionProfile = orderedEvidence.map((ev) => ({
    slot: ev.contextSlot,
    citationId: ev.citationId,
    attentionWeight: ev.attentionWeight,
  }));

  const totalTokens = systemTokens + evidenceTokens + questionTokens;
  const utilizationPct = Number(((totalTokens / maxTokens) * 100).toFixed(1));

  const evidenceBlock = orderedEvidence.length
    ? orderedEvidence
        .map(
          (ev) =>
            `[${ev.citationId}] (${ev.docId} p.${ev.pageNumber}, ${ev.fiscalPeriod}, slot=${ev.contextSlot})\n${ev.text}`,
        )
        .join('\n\n')
    : '[No evidence slots within token budget]';

  const renderedPrompt = `${systemPrompt}\n\nBEGIN EVIDENCE (${ordering})\n${evidenceBlock}\nEND EVIDENCE\n\nQuestion: ${query}`;

  return {
    orderedEvidence,
    attentionProfile,
    tokenBreakdown: {
      system: systemTokens,
      evidence: evidenceTokens,
      question: questionTokens,
      total: totalTokens,
      maxTokens,
      utilizationPct,
      droppedIds,
    },
    renderedPrompt,
  };
}

function extractNumericVal(cell) {
  if (typeof cell === 'number' && Number.isFinite(cell)) return cell;
  if (typeof cell !== 'string') return null;
  const cleaned = cell.replace(/[$,%+\s]/g, '').replace(/,/g, '');
  if (!cleaned || !/^-?\d+(\.\d+)?$/.test(cleaned)) return null;
  const num = Number(cleaned);
  return Number.isFinite(num) ? num : null;
}

export function runStructuredTableLookup(tables = DEFAULT_STRUCTURED_TABLES, query = '') {
  const tableList = Array.isArray(tables) ? tables : DEFAULT_STRUCTURED_TABLES;
  const q = String(query || '').trim();
  const qLower = q.toLowerCase();

  const defaultRisk =
    'Naive RAG embeds flattened table lines without locking column headers to fiscal periods; arithmetic sums, percentage shares, and cross-year comparisons frequently drift.';

  const unanswerableMatches = matchUnanswerableMarkers(q);
  if (!q || unanswerableMatches.length > 0) {
    return {
      matched: false,
      tableId: null,
      tableTitle: null,
      docId: null,
      pageNumber: null,
      fiscalPeriod: null,
      unit: null,
      sqlEquivalent: '-- Abstained: unprinted fiscal period, foreign currency, or schema outside verified tables',
      matchedRows: [],
      computedMetrics: [],
      naiveRagRisk: defaultRisk,
    };
  }

  const qTokens = new Set(safeLexicalTokens(qLower));
  const mentionedPeriods = detectExplicitPeriodMention(qLower);

  let bestTable = null;
  let bestScore = 0;

  for (const tbl of tableList) {
    if (!tbl || !Array.isArray(tbl.rows) || !tbl.rows.length) continue;
    let score = 0;
    const textParts = [tbl.title || '', tbl.fiscalPeriod || '', ...(tbl.columns || [])];
    for (const row of tbl.rows) {
      if (Array.isArray(row)) textParts.push(row.join(' '));
      else if (row && typeof row === 'object') textParts.push(Object.values(row).join(' '));
    }
    const tblTokens = new Set(safeLexicalTokens(textParts.join(' ')));
    for (const qt of qTokens) {
      if (tblTokens.has(qt)) score += 1;
    }

    if (mentionedPeriods.length && tbl.fiscalPeriod) {
      if (mentionedPeriods.includes(tbl.fiscalPeriod)) score += 4;
      else if (tbl.fiscalPeriod !== 'Reference' && tbl.fiscalPeriod !== 'Custom') score -= 3;
    }

    // Extra disambiguation between FY2025 segment vs consolidated income vs balance vs geography
    if (tbl.id === 'tbl-segment-fy2025' && /\b(segment|share|compute|edge|sovereign)\b/i.test(qLower)) score += 4;
    if (tbl.id === 'tbl-income-fy2025' && /\b(net income|gross profit|cost of revenue|operating income|consolidated)\b/i.test(qLower)) score += 3;
    if (tbl.id === 'tbl-balance-fy2025' && /\b(cash|debt|liquidity|free cash flow|net cash)\b/i.test(qLower)) score += 5;
    if (tbl.id === 'tbl-region-fy2025' && /\b(north america|europe|asia|geographic|region|mix)\b/i.test(qLower)) score += 5;
    if (tbl.id === 'tbl-q1-fy2026' && /\bq1\b/i.test(qLower)) score += 5;
    if (tbl.id === 'tbl-gpu-serving' && /\b(ttft|fp8|kv|prefix|vram|serving)\b/i.test(qLower)) score += 4;

    if (score > bestScore) {
      bestScore = score;
      bestTable = tbl;
    }
  }

  // Require clear structured overlap (skip pure qualitative Anyscale prose queries)
  const asksStructured = /\b(revenue|income|profit|cash|debt|share|percent|segment|region|north america|ttft|fp8|kv|how much|calculate|sum|compare)\b/i.test(qLower);
  if (!bestTable || bestScore < 3 || !asksStructured) {
    return {
      matched: false,
      tableId: null,
      tableTitle: null,
      docId: null,
      pageNumber: null,
      fiscalPeriod: null,
      unit: null,
      sqlEquivalent: '-- Qualitative/conceptual query routed to unstructured hybrid retrieval rather than relational table tool',
      matchedRows: [],
      computedMetrics: [],
      naiveRagRisk: defaultRisk,
    };
  }

  const cols = bestTable.columns || [];
  const labelCol = cols[0];
  const valCol1 = cols[1];
  const valCol2 = cols[2];

  // Deterministic row filtering + full table sums for share calculations
  const allRows = bestTable.rows;
  const numericVals1 = allRows.map((r) => extractNumericVal(Array.isArray(r) ? r[1] : r[valCol1]));
  const totalCol1 = numericVals1.every((v) => v !== null)
    ? numericVals1.reduce((a, b) => a + b, 0)
    : null;

  const matchedRows = allRows.filter((row) => {
    const labelVal = String(Array.isArray(row) ? row[0] : row[labelCol] ?? '').toLowerCase();
    const labelToks = safeLexicalTokens(labelVal);
    return labelToks.some((t) => t.length >= 3 && qTokens.has(t));
  });
  const selectedRows = matchedRows.length ? matchedRows : allRows;

  const computedMetrics = [];
  if (bestTable.id === 'tbl-balance-fy2025') {
    const cashRow = allRows.find((r) => String(r[labelCol]).toLowerCase().includes('cash and'));
    const debtRow = allRows.find((r) => String(r[labelCol]).toLowerCase().includes('debt'));
    const cash = cashRow ? extractNumericVal(cashRow[valCol1]) : null;
    const debt = debtRow ? extractNumericVal(debtRow[valCol1]) : null;
    if (cash !== null && debt !== null) {
      computedMetrics.push({
        label: 'Net Cash (FY2025)',
        value: `$${(cash - debt).toLocaleString('en-US')}M`,
        formula: `${cash} - ${debt} = ${cash - debt} USD millions`,
      });
    }
  } else if (bestTable.id === 'tbl-gpu-serving') {
    const baseRow = allRows[0];
    const optRow = allRows[allRows.length - 1];
    const baseTtft = extractNumericVal(baseRow['TTFT (ms)']);
    const optTtft = extractNumericVal(optRow['TTFT (ms)']);
    if (baseTtft && optTtft) {
      const speedup = (baseTtft / optTtft).toFixed(2);
      const pctCut = (((baseTtft - optTtft) / baseTtft) * 100).toFixed(1);
      computedMetrics.push({
        label: 'TTFT Reduction (FP8 + Prefix Router)',
        value: `${pctCut}% faster (${speedup}x)`,
        formula: `(${baseTtft} - ${optTtft}) / ${baseTtft} = ${pctCut}%`,
      });
    }
  } else {
    // Segment, geographic, or quarterly segment sums + share % + YoY %
    if (
      ['tbl-segment-fy2025', 'tbl-region-fy2025', 'tbl-q1-fy2026'].includes(bestTable.id) &&
      totalCol1 !== null
    ) {
      computedMetrics.push({
        label: `Sum of ${valCol1}`,
        value: `$${totalCol1.toLocaleString('en-US')}M`,
        formula: numericVals1.join(' + ') + ` = ${totalCol1}`,
      });
    }

    const focus = selectedRows[0];
    if (focus) {
      const fLabel = Array.isArray(focus) ? focus[0] : focus[labelCol];
      const v1 = extractNumericVal(Array.isArray(focus) ? focus[1] : focus[valCol1]);
      const v2 = extractNumericVal(Array.isArray(focus) ? focus[2] : focus[valCol2]);
      if (v1 !== null && totalCol1 && totalCol1 > 0 && ['tbl-segment-fy2025', 'tbl-region-fy2025', 'tbl-q1-fy2026'].includes(bestTable.id)) {
        const sharePct = ((v1 / totalCol1) * 100).toFixed(2);
        computedMetrics.push({
          label: `${fLabel} Share (${bestTable.fiscalPeriod})`,
          value: `${sharePct}%`,
          formula: `(${v1} / ${totalCol1}) * 100 = ${sharePct}%`,
        });
      }
      if (v1 !== null && v2 !== null && v2 !== 0) {
        const yoy = (((v1 - v2) / v2) * 100).toFixed(2);
        computedMetrics.push({
          label: `${fLabel} YoY Growth`,
          value: `${Number(yoy) >= 0 ? '+' : ''}${yoy}%`,
          formula: `((${v1} - ${v2}) / ${v2}) * 100 = ${yoy}%`,
        });
      }
    }
  }

  const sqlEquivalent =
    `SELECT "${cols.join('", "')}"\n` +
    `FROM ${bestTable.id.replace(/-/g, '_')}\n` +
    `WHERE fiscal_period = '${bestTable.fiscalPeriod}'` +
    (selectedRows.length < allRows.length
      ? `\n  AND "${labelCol}" IN (${selectedRows.map((r) => `'${Array.isArray(r) ? r[0] : r[labelCol]}'`).join(', ')});`
      : ';');

  return {
    matched: true,
    tableId: bestTable.id,
    tableTitle: bestTable.title,
    docId: bestTable.docId,
    pageNumber: bestTable.pageNumber,
    fiscalPeriod: bestTable.fiscalPeriod,
    unit: bestTable.unit,
    sqlEquivalent,
    matchedRows: selectedRows,
    computedMetrics,
    naiveRagRisk:
      bestTable.id === 'tbl-q1-fy2026'
        ? 'Naive text lookup frequently confuses 3-month Q1 FY2026 ($4,480M / $3,560M) with full-year FY2025 ($14,820M / $11,240M).'
        : defaultRisk,
  };
}

function formatTableChunkSummary(text) {
  const lines = String(text || '')
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter((l) => l.startsWith('|') && !PIPE_SEP_RE.test(l));
  if (lines.length < 2) return '';
  const parseCells = (row) =>
    row
      .replace(/^\|/, '')
      .replace(/\|$/, '')
      .split('|')
      .map((c) => c.trim());
  const headers = parseCells(lines[0]);
  const dataLines = lines.slice(1, 3).map((line) => {
    const cells = parseCells(line);
    const label = cells[0] || '';
    const pairs = headers
      .slice(1)
      .map((h, i) => (cells[i + 1] !== undefined ? `${h} ${cells[i + 1]}` : ''))
      .filter(Boolean)
      .join(', ');
    return label && pairs ? `${label} (${pairs})` : cells.join(', ');
  });
  return dataLines.length ? `Structured table records: ${dataLines.join('; ')}.` : '';
}

function firstCleanSentence(text) {
  const withoutTablesOrHeadings = String(text || '')
    .replace(/\|[^\n]+/g, ' ')
    .replace(/^\s*#+\s+[^\n]*\n?/gm, ' ');
  const cleaned = withoutTablesOrHeadings.replace(/\s+/g, ' ').trim();
  const sentences = cleaned.split(/(?<=[.!?])\s+/).filter((s) => s.length > 24 && !s.startsWith('|'));
  if (sentences.length) return sentences[0].trim();
  const tableSummary = formatTableChunkSummary(text);
  if (tableSummary) return tableSummary;
  return String(text || '').replace(/^#+\s*/gm, '').replace(/\s+/g, ' ').trim().slice(0, 200);
}

export function synthesizeAndVerifyDraft(orderedEvidence = [], structuredResult = null, query = '', options = {}) {
  const evList = Array.isArray(orderedEvidence) ? orderedEvidence : [];
  const q = String(query || '').trim();
  const qLower = q.toLowerCase();
  const refusalThreshold = clamp(options?.refusalThreshold, 0, 1, 0.14);

  const unanswerableMatches = matchUnanswerableMarkers(q);
  const hasExplicitUnanswerable = unanswerableMatches.length > 0;
  const queryLex = safeLexicalTokens(qLower).filter((t) => t.length >= 3);

  // Measure normalized support strength (never treat negative "did not publish..." sentences as positive proof!)
  let maxConfidence = 0;
  let totalTermOverlap = 0;
  for (const ev of evList) {
    const evTokens = new Set(safeLexicalTokens(ev.text || ''));
    const overlapCount = queryLex.filter((t) => evTokens.has(t)).length;
    const overlapRatio = queryLex.length ? overlapCount / queryLex.length : 0;
    totalTermOverlap = Math.max(totalTermOverlap, overlapCount);
    const bm25Norm = Math.min(1, Number(ev.bm25Score || 0) / 5.5);
    const denseRaw = Math.max(0, Number(ev.denseScore || 0));
    const localConf =
      overlapCount === 0 && bm25Norm === 0
        ? denseRaw * 0.15
        : Math.max(denseRaw * (0.35 + 0.65 * overlapRatio), bm25Norm, overlapRatio * 0.72);
    maxConfidence = Math.max(maxConfidence, localConf);
  }

  if (
    !q ||
    hasExplicitUnanswerable ||
    !evList.length ||
    totalTermOverlap === 0 ||
    maxConfidence < refusalThreshold
  ) {
    const reason = hasExplicitUnanswerable
      ? `The query requests data outside documented filing bounds (${unanswerableMatches.join(', ')}).`
      : `Top evidence confidence (${maxConfidence.toFixed(3)}) fell below threshold (${refusalThreshold.toFixed(2)}) or lacked lexical support.`;
    return {
      status: 'REFUSE',
      draftText: `Insufficient verified evidence to answer safely. ${reason} Abstained cleanly without guessing.`,
      citations: [],
      claimChecks: [
        {
          claim: q || '(empty query)',
          citationId: '-',
          periodOk: false,
          numericOk: false,
          verdict: 'REFUSE',
          note: reason,
        },
      ],
    };
  }

  const mentionedPeriods = detectExplicitPeriodMention(qLower);
  const topByRank = [...evList].sort((a, b) => (a.sourceRank ?? 99) - (b.sourceRank ?? 99)).slice(0, 3);

  const citations = [];
  const claimChecks = [];
  const draftSentences = [];
  let anyPeriodMismatch = false;

  for (const ev of topByRank) {
    const snippet = firstCleanSentence(ev.text);
    const cite = ev.citationId || `E${citations.length + 1}`;
    const periodOk =
      !mentionedPeriods.length ||
      ev.fiscalPeriod === 'Reference' ||
      mentionedPeriods.includes(ev.fiscalPeriod);
    if (!periodOk) anyPeriodMismatch = true;

    const nums = snippet.match(/\d+(?:,\d{3})*(?:\.\d+)?/g) ?? [];
    const numericOk = nums.every((num) => (ev.text || '').includes(num));

    citations.push({
      citationId: cite,
      chunkId: ev.id || ev.chunkId,
      docId: ev.docId,
      pageNumber: ev.pageNumber,
      fiscalPeriod: ev.fiscalPeriod,
    });

    claimChecks.push({
      claim: snippet.slice(0, 140),
      citationId: cite,
      periodOk,
      numericOk,
      verdict: periodOk && numericOk ? 'VERIFIED' : 'CAUTION',
      note: periodOk
        ? `Grounded in ${ev.docId} p.${ev.pageNumber} (${ev.fiscalPeriod}).`
        : `Period mismatch: retrieved ${ev.fiscalPeriod} vs requested ${mentionedPeriods.join('/')}.`,
    });

    draftSentences.push(`${snippet} [${cite}]`);
  }

  if (structuredResult?.matched && Array.isArray(structuredResult.computedMetrics) && structuredResult.computedMetrics.length) {
    const topCite = topByRank[0]?.citationId || 'E1';
    const metricLine = structuredResult.computedMetrics
      .map((m) => `${m.label}: ${m.value} (${m.formula})`)
      .join('; ');
    draftSentences.push(`Deterministic table verification (${structuredResult.tableTitle}): ${metricLine} [${topCite}].`);
    const periodOk = !mentionedPeriods.length || mentionedPeriods.includes(structuredResult.fiscalPeriod);
    if (!periodOk) anyPeriodMismatch = true;
    claimChecks.push({
      claim: metricLine.slice(0, 140),
      citationId: topCite,
      periodOk,
      numericOk: true,
      verdict: periodOk ? 'VERIFIED' : 'CAUTION',
      note: `Computed from ${structuredResult.tableId} (${structuredResult.unit}).`,
    });
  }

  const status = anyPeriodMismatch || maxConfidence < refusalThreshold + 0.08 ? 'PARTIAL' : 'SUPPORTED';
  return {
    status,
    draftText: draftSentences.join(' '),
    citations,
    claimChecks,
  };
}

export function runEvaluationBenchmark(
  documents = DEFAULT_DOCUMENTS,
  tables = DEFAULT_STRUCTURED_TABLES,
  benchmark = DEFAULT_EVAL_BENCHMARK,
  config = {},
) {
  const docs = Array.isArray(documents) ? documents : DEFAULT_DOCUMENTS;
  const tbls = Array.isArray(tables) ? tables : DEFAULT_STRUCTURED_TABLES;
  const items = Array.isArray(benchmark) ? benchmark : DEFAULT_EVAL_BENCHMARK;

  const chunked = chunkDocuments(docs, {
    strategy: config?.strategy ?? 'section-table',
    chunkSize: config?.chunkSize ?? 360,
    overlap: config?.overlap ?? 64,
  });
  const index = buildVectorIndex(chunked.chunks);
  const topK = Math.round(clamp(config?.topK, 1, 20, 5));

  let recallSum = 0;
  let precisionSum = 0;
  let mrrSum = 0;
  let ndcgSum = 0;
  let answerableCount = 0;

  let structuredTargetCount = 0;
  let structuredHitCount = 0;
  let refusalCorrectCount = 0;

  const failureBuckets = {
    A_retrieval_miss: 0,
    B_period_drift: 0,
    C_numeric_error: 0,
    D_refusal_mismatch: 0,
  };

  const perQuestionResults = [];

  for (const q of items) {
    // Evaluate over full corpus ('all') so cross-period & cross-collection distractors test retrieval honestly.
    const retrieval = runRetrievalPipeline(index, q.query, {
      mode: config?.mode ?? 'hybrid-rerank',
      topK,
      k1: config?.k1 ?? DEFAULT_BM25_K1,
      b: config?.b ?? DEFAULT_BM25_B,
      rrfK: config?.rrfK ?? DEFAULT_RRF_K,
      queryRewrite: config?.queryRewrite !== false,
      periodFilter: 'all',
      collectionFilter: 'all',
    });

    const selected = retrieval.selectedCandidates || [];
    const context = assemblePromptContext(selected, q.query, {
      ordering: config?.ordering ?? 'edges-first',
      maxTokens: config?.maxTokens ?? 1200,
    });
    const structured = runStructuredTableLookup(tbls, q.query);
    const verified = synthesizeAndVerifyDraft(context.orderedEvidence, structured, q.query, {
      refusalThreshold: config?.refusalThreshold ?? 0.14,
    });

    let failureBucket = 'none';
    let passed = true;

    if (q.answerable) {
      answerableCount++;
      const expectedDocs = new Set(q.expectedDocIds || []);
      const retrievedDocs = selected.map((c) => c.docId);
      const uniqueHitDocs = new Set(retrievedDocs.filter((id) => expectedDocs.has(id)));
      const relFlags = selected.map((c) => (expectedDocs.has(c.docId) ? 1 : 0));

      const qRecall = expectedDocs.size ? uniqueHitDocs.size / expectedDocs.size : 1;
      const qPrecision = selected.length ? relFlags.reduce((a, b) => a + b, 0) / selected.length : 0;
      const firstHitIdx = relFlags.findIndex((f) => f === 1);
      const qMrr = firstHitIdx >= 0 ? 1 / (firstHitIdx + 1) : 0;

      let dcg = 0;
      for (let i = 0; i < relFlags.length; i++) {
        if (relFlags[i]) dcg += 1 / Math.log2(i + 2);
      }
      const idealHits = Math.min(selected.length, relFlags.filter(Boolean).length || 1);
      let idcg = 0;
      for (let i = 0; i < idealHits; i++) idcg += 1 / Math.log2(i + 2);
      const qNdcg = idcg > 0 && firstHitIdx >= 0 ? dcg / idcg : 0;

      recallSum += qRecall;
      precisionSum += qPrecision;
      mrrSum += qMrr;
      ndcgSum += qNdcg;

      let structuredOk = true;
      if (q.structuredQueryId) {
        structuredTargetCount++;
        structuredOk = Boolean(structured.matched && structured.tableId === q.structuredQueryId);
        if (structuredOk) structuredHitCount++;
      }

      const refusalOk = verified.status !== 'REFUSE';
      if (refusalOk) refusalCorrectCount++;

      const topPeriod = selected[0]?.fiscalPeriod ?? null;
      const periodDrifted =
        q.expectedPeriod &&
        q.expectedPeriod !== 'Reference' &&
        topPeriod &&
        topPeriod !== q.expectedPeriod;
      const splitTableHit = selected.some((c) => c.hasTable && c.tableSplit);

      if (!refusalOk) {
        passed = false;
        failureBucket = 'D_refusal_mismatch';
        failureBuckets.D_refusal_mismatch++;
      } else if (qRecall < 1) {
        passed = false;
        failureBucket = 'A_retrieval_miss';
        failureBuckets.A_retrieval_miss++;
      } else if (periodDrifted) {
        passed = false;
        failureBucket = 'B_period_drift';
        failureBuckets.B_period_drift++;
      } else if (!structuredOk || (q.structuredQueryId && splitTableHit)) {
        passed = false;
        failureBucket = 'C_numeric_error';
        failureBuckets.C_numeric_error++;
      }

      perQuestionResults.push({
        id: q.id,
        category: q.category,
        query: q.query,
        expectedPeriod: q.expectedPeriod,
        answerable: true,
        recallAtK: Number(qRecall.toFixed(3)),
        precisionAtK: Number(qPrecision.toFixed(3)),
        mrr: Number(qMrr.toFixed(3)),
        ndcgAtK: Number(qNdcg.toFixed(3)),
        verificationStatus: verified.status,
        passed,
        failureBucket,
      });
    } else {
      const refusalOk = verified.status === 'REFUSE';
      if (refusalOk) {
        refusalCorrectCount++;
      } else {
        passed = false;
        failureBucket = 'D_refusal_mismatch';
        failureBuckets.D_refusal_mismatch++;
      }
      perQuestionResults.push({
        id: q.id,
        category: q.category,
        query: q.query,
        expectedPeriod: q.expectedPeriod,
        answerable: false,
        recallAtK: null,
        precisionAtK: null,
        mrr: null,
        ndcgAtK: null,
        verificationStatus: verified.status,
        passed,
        failureBucket,
      });
    }
  }

  const metrics = {
    recallAtK: answerableCount ? Number((recallSum / answerableCount).toFixed(4)) : 0,
    precisionAtK: answerableCount ? Number((precisionSum / answerableCount).toFixed(4)) : 0,
    mrr: answerableCount ? Number((mrrSum / answerableCount).toFixed(4)) : 0,
    ndcgAtK: answerableCount ? Number((ndcgSum / answerableCount).toFixed(4)) : 0,
    structuredMatch: structuredTargetCount ? Number((structuredHitCount / structuredTargetCount).toFixed(4)) : 1,
    refusalAccuracy: items.length ? Number((refusalCorrectCount / items.length).toFixed(4)) : 1,
  };

  return {
    metrics,
    failureBuckets,
    perQuestionResults,
  };
}

export function estimateProductionScaling({
  corpusDocs = 5000,
  qps = 25,
  prefixCacheHitRate = 0.75,
  semanticCacheHitRate = 0.2,
  quantization = 'FP8',
} = {}) {
  const docs = clamp(corpusDocs, 100, 10000000, 5000);
  const targetQps = clamp(qps, 1, 5000, 25);
  const prefixHit = clamp(prefixCacheHitRate, 0, 0.99, 0.75);
  const semanticHit = clamp(semanticCacheHitRate, 0, 0.95, 0.2);
  const quant = ['FP8', 'INT4', 'BF16', 'FP16'].includes(String(quantization).toUpperCase())
    ? String(quantization).toUpperCase()
    : 'FP8';

  const cpuIngestionWorkers = Math.max(2, Math.ceil(docs / 1250));
  const gpuEmbedWorkers = Math.max(1, Math.ceil(cpuIngestionWorkers / 3));

  let quantSpeedFactor = 1.3;
  let kvMemorySavingsPct = 45;
  if (quant === 'INT4') {
    quantSpeedFactor = 1.48;
    kvMemorySavingsPct = 68;
  } else if (quant === 'BF16' || quant === 'FP16') {
    quantSpeedFactor = 1.0;
    kvMemorySavingsPct = 0;
  }

  const uncachedServeQps = targetQps * (1 - semanticHit);
  const capacityPerReplica = 10 * quantSpeedFactor * (1 + 0.85 * prefixHit);
  const gpuServingReplicas = Math.max(1, Math.ceil(uncachedServeQps / capacityPerReplica));

  const baselineTtftMs = 680;
  const prefillSavedRatio = 1 - 0.66 * prefixHit;
  const effectiveTtft = Math.round(
    Math.max(45, (baselineTtftMs * prefillSavedRatio / quantSpeedFactor) * (1 - 0.35 * semanticHit)),
  );
  const p95LatencyMs = Math.round(effectiveTtft * 1.9 + 115);
  const cacheSavingsPct = Math.round((1 - (1 - semanticHit) * (1 - 0.66 * prefixHit)) * 100);

  let recommendedVectorDb;
  if (docs >= 250000) {
    recommendedVectorDb = 'Milvus cluster (billion-scale partitioned ANN + Parquet bulk upsert)';
  } else if (docs >= 20000) {
    recommendedVectorDb = 'Qdrant or Weaviate (native hybrid sparse/dense + payload metadata filter)';
  } else {
    recommendedVectorDb = 'Chroma / pgvector (local-first hybrid FTS + vector with SQL joins)';
  }

  const notes =
    `Ray Data streams ${cpuIngestionWorkers} CPU parsing actors into ${gpuEmbedWorkers} stateful GPU embedding actors, persisting Parquet before vector-DB load. ` +
    `Ray Serve PrefixCacheAffinityRouter + ${quant} (${kvMemorySavingsPct}% KV savings) handles ${uncachedServeQps.toFixed(1)} uncached QPS after ${Math.round(semanticHit * 100)}% semantic cache bypass (enforce year/period keys on semantic cache!).`;

  return {
    cpuIngestionWorkers,
    gpuEmbedWorkers,
    gpuServingReplicas,
    baselineTtftMs,
    optimizedTtftMs: effectiveTtft,
    p95LatencyMs,
    kvMemorySavingsPct,
    cacheSavingsPct,
    recommendedVectorDb,
    notes,
  };
}
