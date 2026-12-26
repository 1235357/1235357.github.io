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

// 16 explicit semantic anchor subspaces (dims 0-15) paired with
// 32 unigram signed hash buckets (dims 16-47) and 16 char-trigram/bigram buckets (dims 48-63).
const CONCEPT_GROUPS = Object.freeze([
  ['c00:revenue-sales', ['revenue', 'sales', 'consolidated', 'total', 'growth', 'yoy', 'quarterly']],
  ['c01:compute-dc', ['compute', 'datacenter', 'data', 'center', 'cluster', 'hyperscale', 'sovereign']],
  ['c02:profit-margin', ['income', 'profit', 'margin', 'gross', 'operating', 'eps', 'earnings']],
  ['c03:cash-debt', ['cash', 'debt', 'liquidity', 'balance', 'free', 'flow', 'capex', 'notes', 'tranche', 'coupon']],
  ['c04:fiscal-period', ['fy2023', 'fy2024', 'fy2025', 'fy2026', 'q1', 'q4', 'annual', 'quarter', 'period']],
  ['c05:risk-supply', ['risk', 'bottleneck', 'foundry', 'wafer', 'substrate', 'export', 'concentration', 'backlog']],
  ['c06:chunking-ocr', ['chunk', 'chunking', 'ocr', 'paddleocr', 'deepseek', 'utf16', 'overlap', 'split', 'parent', 'child']],
  ['c07:bm25-hybrid-rrf', ['bm25', 'rrf', 'reciprocal', 'hybrid', 'lexical', 'rerank', 'colbert', 'cross', 'hyde']],
  ['c08:context-attention', ['context', 'attention', 'middle', 'lost', 'edges', 'prompt', 'token', 'budget', 'order']],
  ['c09:structured-sql', ['table', 'sql', 'dataframe', 'structured', 'schema', 'arithmetic', 'share', 'sum', 'ast']],
  ['c10:eval-triad', ['eval', 'evaluation', 'triad', 'faithfulness', 'recall', 'precision', 'mrr', 'ndcg', 'ragas', 'deepeval']],
  ['c11:ray-scaling-cache', ['ray', 'actor', 'parquet', 'serve', 'prefix', 'prefixcacheaffinityrouter', 'ttft', 'cache', 'semantic']],
  ['c12:gpu-quant-kv', ['gpu', 'cpu', 'vram', 'kv', 'fp8', 'int4', 'bf16', 'quantization', 'speculative', 'vllm', 'hbm3e']],
  ['c13:optical-sku', ['cpo', '800g', '1600', 'sku', 'opt', 'optical', 'photonics', 'transceiver', 'switch']],
  ['c14:policy-sla-pii', ['policy', 'sla', 'pii', 'redaction', 'rbac', 'purge', 'webhook', 'qualifier', 'ner', 'compliance', 'canary', 'rollback', 'red-team']],
  ['c15:geo-segment', ['north', 'america', 'europe', 'asia', 'pacific', 'edge', 'campus', 'region', 'segment', 'backlog', 'rpo', 'margin']],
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
  debt: ['senior', 'notes', 'tranches', 'maturity', 'coupon'],
  share: ['percentage', 'consolidated'],
  geographic: ['region', 'north', 'america', 'europe', 'asia'],
  scaling: ['ray', 'workers', 'parquet', 'replicas'],
  pii: ['redaction', 'ner', 'masking'],
  sla: ['ceiling', 'purge', 'webhook'],
  quantization: ['bf16', 'fp8', 'int4', 'vram'],
  rbac: ['sqlite', 'allowed_domains_by_role', 'roletoolpruner', 'provenance_rank'],
  weflow: ['rbac', 'allowed_domains_by_role', 'roletoolpruner', 'fts5'],
  osef: ['compatible-mass', 'interval', 'crosstask', 'niv', 'coin'],
  llava: ['kvasir-vqa', 'lora', 'rouge-1', 'cider'],
});

const UNANSWERABLE_REGEX =
  /\b(?:fy\s*2027|fy\s*2028|japanese\s+yen|jpy|euro|euros|eur|preferred\s+stockholders?|preferred\s+dividend|q4\s*fy\s*2026|q3\s*fy\s*2026)\b/i;

const QUERY_STOPWORDS = Object.freeze(new Set([
  'a', 'an', 'and', 'are', 'as', 'at', 'be', 'been', 'by', 'can', 'compared', 'could',
  'did', 'do', 'does', 'for', 'from', 'how', 'in', 'into', 'is', 'it', 'its', 'many',
  'much', 'of', 'on', 'or', 'should', 'than', 'that', 'the', 'these', 'this', 'those',
  'to', 'versus', 'vs', 'was', 'were', 'what', 'when', 'where', 'which', 'who', 'why',
  'will', 'with', 'would', 'about',
]));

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
      if (start > tbl.start || end < tbl.end) {
        split = true;
      }
    }
  }
  return { hasTable: intersects || hasPipe, tableSplit: split };
}

function splitLineSentences(lineText) {
  const spans = [];
  let segStart = 0;
  for (let i = 0; i < lineText.length; i++) {
    const ch = lineText[i];
    if (ch !== '.' && ch !== '!' && ch !== '?') continue;
    const next = lineText[i + 1];
    // Never break inside decimals ($2.41, 1.6-terabit), abbreviations (Corp., Inc.), or list markers (1. Foo)
    if (ch === '.') {
      if (next !== undefined && next !== '' && !/\s/.test(next)) continue;
      const before = lineText.slice(segStart, i).trim();
      if (/^\d{1,2}$/.test(before) || /\b(?:Corp|Inc|vs|e\.g|i\.e|No|Fig|p)$/i.test(before)) {
        continue;
      }
    }
    let endPunct = i + 1;
    while (endPunct < lineText.length && '.!?'.includes(lineText[endPunct])) endPunct++;
    if (endPunct < lineText.length && !/\s/.test(lineText[endPunct])) continue;
    const raw = lineText.slice(segStart, endPunct);
    const lead = raw.search(/\S/);
    if (lead >= 0) {
      spans.push({ start: segStart + lead, end: endPunct });
    }
    segStart = endPunct;
    i = endPunct - 1;
  }
  if (segStart < lineText.length) {
    const tail = lineText.slice(segStart);
    const lead = tail.search(/\S/);
    if (lead >= 0) {
      spans.push({ start: segStart + lead, end: segStart + tail.trimEnd().length });
    }
  }
  return spans;
}

function findSentenceSpans(text) {
  const lines = findLineSpans(text);
  const units = [];
  for (const line of lines) {
    if (!line.text.trim()) continue;
    if (PIPE_ROW_RE.test(line.text) || PIPE_SEP_RE.test(line.text) || /^\s*#/.test(line.text)) {
      units.push({ start: line.start, end: line.end, text: line.text, isProse: false });
      continue;
    }
    const localSpans = splitLineSentences(line.text);
    for (const sp of localSpans) {
      const absStart = line.start + sp.start;
      const absEnd = line.start + sp.end;
      if (absEnd > absStart) {
        units.push({ start: absStart, end: absEnd, text: text.slice(absStart, absEnd), isProse: true });
      }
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

function findParagraphSections(proseText, baseOffset) {
  const sections = [];
  const re = /\n\s*\n+/g;
  let last = 0;
  let match;
  while ((match = re.exec(proseText)) !== null) {
    const raw = proseText.slice(last, match.index);
    if (raw.trim()) {
      const lead = raw.search(/\S/);
      const endTrim = raw.trimEnd().length;
      sections.push({
        start: baseOffset + last + lead,
        end: baseOffset + last + endTrim,
        text: proseText.slice(last + lead, last + endTrim),
      });
    }
    last = match.index + match[0].length;
  }
  if (last < proseText.length) {
    const raw = proseText.slice(last);
    if (raw.trim()) {
      const lead = raw.search(/\S/);
      const endTrim = raw.trimEnd().length;
      sections.push({
        start: baseOffset + last + lead,
        end: baseOffset + last + endTrim,
        text: proseText.slice(last + lead, last + endTrim),
      });
    }
  }
  return sections;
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
      const trimmedLead = blk.text.search(/\S/);
      const trimmedEnd = blk.text.trimEnd().length;
      const startUtf16 = blk.start + Math.max(0, trimmedLead);
      const endUtf16 = blk.start + trimmedEnd;
      const slice = pageText.slice(startUtf16, endUtf16);
      out.push({ startUtf16, endUtf16, overlapChars: 0, text: slice, hasTable: true, tableSplit: false });
      continue;
    }

    // Group section paragraphs cleanly on blank lines while capping each section slice at chunkSize.
    const rawSections = findParagraphSections(blk.text, blk.start);
    const mergedSections = [];
    for (const sec of rawSections) {
      const prev = mergedSections[mergedSections.length - 1];
      const isStubTitle = prev && prev.text.length < 150 && (sec.end - prev.start) <= chunkSize;
      if (isStubTitle) {
        mergedSections[mergedSections.length - 1] = {
          start: prev.start,
          end: sec.end,
          text: pageText.slice(prev.start, sec.end),
        };
      } else {
        mergedSections.push(sec);
      }
    }

    let prevCarry = null;
    for (const sec of mergedSections) {
      if (sec.text.length <= chunkSize) {
        out.push({
          startUtf16: sec.start,
          endUtf16: sec.end,
          overlapChars: 0,
          text: sec.text,
          hasTable: false,
          tableSplit: false,
        });
        prevCarry = sec.text;
        continue;
      }

      // Split long paragraph on sentence boundaries with overlap strictly inside the section.
      const units = findSentenceSpans(sec.text);
      if (!units.length) continue;
      let ui = 0;
      let prevLocalEnd = 0;
      let prevUnits = [];
      while (ui < units.length) {
        const prefix = [];
        let ovChars = 0;
        if (prevUnits.length && overlap > 0) {
          const maxOv = Math.min(overlap, Math.floor(chunkSize * 0.4));
          let acc = 0;
          for (let k = prevUnits.length - 1; k >= 0; k--) {
            const u = prevUnits[k];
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
        const startUtf16 = sec.start + active[0].start;
        const endUtf16 = sec.start + active[active.length - 1].end;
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
        prevUnits = active;
      }
      void prevCarry;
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
  const contextualHeaders = Boolean(options?.contextualHeaders);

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
      const sectionHeading = (pageText.match(/^#{1,3}\s+(.+)$/m)?.[1] ?? '').trim();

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
        const tableHeaderMatch = s.hasTable ? (s.text.match(/^\s*\|([^|\n]+(?:\|[^|\n]+)*)\|/m)?.[1] ?? '').trim() : '';
        const headerParts = [doc.title ?? doc.id, pageLabel, doc.fiscalPeriod ?? 'Reference'];
        if (sectionHeading) headerParts.push(sectionHeading);
        if (tableHeaderMatch) headerParts.push(`Table: ${tableHeaderMatch.replace(/\|/g, ' · ')}`);
        const fullContextHeader = `[${headerParts.join(' · ')}]`;
        const contextHeader = contextualHeaders ? fullContextHeader : null;
        const effectiveText = contextualHeaders ? `${fullContextHeader}\n${s.text}` : s.text;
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
          contextHeader,
          contextualized: contextualHeaders,
          rawText: s.text,
          text: effectiveText,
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

    const concepts = TOKEN_CONCEPTS.get(tok);
    if (concepts) {
      for (const ci of concepts) {
        vec[ci] += weight * 1.15;
      }
    }

    const h = fnv1a32(tok);
    const bucket = 16 + (h % 32);
    const sign = (h & 32) === 0 ? 1 : -1;
    vec[bucket] += sign * weight;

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
      pcaVariance: { pc1Pct: 0, pc2Pct: 0, totalExplainedPct: 0 },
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
  let dot12 = 0;
  for (let j = 0; j < d; j++) dot12 += seed2[j] * pc1[j];
  for (let j = 0; j < d; j++) seed2[j] -= dot12 * pc1[j];
  const { vector: pc2, eigenvalue: lam2 } = powerIterationEigenvector(cov2, seed2);

  let traceCov = 0;
  for (let j = 0; j < d; j++) traceCov += Math.max(0, cov[j][j]);
  const denomVar = traceCov > 1e-9 ? traceCov : 1;
  const pc1Pct = Number(Math.min(100, (lam1 / denomVar) * 100).toFixed(1));
  const pc2Pct = Number(Math.min(100 - pc1Pct, (lam2 / denomVar) * 100).toFixed(1));
  const pcaVariance = {
    pc1Pct,
    pc2Pct,
    totalExplainedPct: Number((pc1Pct + pc2Pct).toFixed(1)),
  };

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

  return { basis: { mean, pc1, pc2 }, points, pcaVariance };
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

  const { basis, points, pcaVariance } = computePca2d(rawList, chunks);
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
    pcaVariance,
    featureNames,
  };
}

function detectExplicitPeriodMention(query) {
  // Capture the quarter and year together so Q1 FY25 never counts as a full year too.
  const pattern = /\b(?:(q[1-4])[\s-]*)?(?:fy[\s-]*(20\d{2}|\d{2})|(20\d{2}))\b/gi;
  const periods = new Set();
  for (const [, quarter, fy, year] of String(query || '').matchAll(pattern)) {
    const digits = fy || year;
    periods.add((quarter ? quarter.toUpperCase() + ' ' : '') + 'FY' + (digits.length === 2 ? '20' + digits : digits));
  }
  return [...periods];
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

export function transformQueryPipeline(
  query = '',
  { rewrite = true, hyde = false, multiQuery = false, periodFilter = 'all' } = {},
) {
  const originalQuery = String(query || '').trim();
  const { rewrittenQuery: resolvedQuery, expandedTerms } = rewriteQueryText(originalQuery, rewrite);
  const mentioned = detectExplicitPeriodMention(rewrite ? resolvedQuery : originalQuery);
  const detectedPeriod = mentioned[0] ?? null;

  let intent = 'architecture-synthesis';
  if (matchUnanswerableMarkers(originalQuery).length > 0) {
    intent = 'unanswerable-out-of-bounds';
  } else if (/\b(cpo-800g|sku-opt-1600|prefixcacheaffinityrouter|bf16|fp8|int4)\b/i.test(originalQuery)) {
    intent = 'exact-identifier';
  } else if (/\b(policy|sla|purge|webhook|rbac|pii|redaction|compliance|covenant|export)\b/i.test(originalQuery)) {
    intent = 'policy-governance';
  } else if (/\b(calculate|sum|share|net cash|revenue|income|debt|tranches|matrix|compare|breakdown)\b/i.test(originalQuery)) {
    intent = 'structured-arithmetic';
  } else if (mentioned.length > 1 || /\b(vs|versus|compared|historical|before)\b/i.test(originalQuery)) {
    intent = 'period-comparison';
  }

  const expandedQueries = resolvedQuery ? [resolvedQuery] : [];
  if (multiQuery && originalQuery) {
    const coreToks = safeLexicalTokens(originalQuery).filter((t) => t.length >= 3).slice(0, 6);
    const periodTag = detectedPeriod ?? (periodFilter !== 'all' ? periodFilter : 'source metadata');
    expandedQueries.push(`${coreToks.join(' ')} ${periodTag} exact metrics table`.trim());
    expandedQueries.push(`${coreToks.join(' ')} tradeoffs verification audit boundaries`.trim());
  }

  let hydeHypothesis = null;
  if (hyde && originalQuery) {
    const scopeText = detectedPeriod ? `during ${detectedPeriod}` : 'across reference documentation';
    const focusTerms = safeLexicalTokens(resolvedQuery).slice(0, 8).join(', ');
    hydeHypothesis =
      `[Synthetic HyDE Hypothesis — retrieval signal only]: Source passages ${scopeText} addressing ` +
      `${focusTerms || 'domain metrics'} state exact table headers, page coordinates, fiscal period scope, ` +
      `and provenance constraints without assuming missing disclosures.`;
  }

  return {
    originalQuery,
    resolvedQuery,
    expandedTerms,
    intent,
    detectedPeriod,
    expandedQueries,
    hydeHypothesis,
    activeFilters: {
      periodFilter,
      fiscalPeriod: periodFilter,
      detectedPeriod,
      rewrite: Boolean(rewrite),
      hyde: Boolean(hyde),
      multiQuery: Boolean(multiQuery),
    },
  };
}

function computeRerankBoost(chunk, originalQuery, rewrittenQuery) {
  const qLower = originalQuery.toLowerCase();
  const cLower = String(chunk.text || '').toLowerCase();
  let boost = 0;

  const mentionedPeriods = detectExplicitPeriodMention(qLower);
  if (mentionedPeriods.length && chunk.fiscalPeriod && chunk.fiscalPeriod !== 'Reference') {
    if (mentionedPeriods.includes(chunk.fiscalPeriod)) {
      boost += 0.008;
    } else if (/^FY\d{4}|^Q\d/.test(chunk.fiscalPeriod)) {
      boost -= 0.006;
    }
  }

  const exactCodes = originalQuery.match(/\b[A-Za-z]{2,}-\d+[A-Za-z0-9-]*\b|\bPrefixCacheAffinityRouter\b/gi) ?? [];
  for (const code of exactCodes) {
    if (cLower.includes(code.toLowerCase())) boost += 0.009;
  }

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

  if (/\b(revenue|income|margin|share|cash|debt|table|ttft|fp8|bf16|int4|sla|tranches|matrix)\b/i.test(rewrittenQuery)) {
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
  const hyde = Boolean(options?.hyde);
  const multiQuery = Boolean(options?.multiQuery);
  const periodFilter = options?.periodFilter ?? 'all';
  const collectionFilter = options?.collectionFilter ?? 'all';

  const queryTransform = transformQueryPipeline(query, {
    rewrite: queryRewrite,
    hyde,
    multiQuery,
    periodFilter,
  });
  const { originalQuery, resolvedQuery: rewrittenQuery, expandedTerms } = queryTransform;

  const effectiveSearchQuery = multiQuery
    ? queryTransform.expandedQueries.join(' ')
    : rewrittenQuery;

  const filteredChunks = index.chunks.filter((ch) => {
    if (collectionFilter && collectionFilter !== 'all' && ch.collection !== collectionFilter) return false;
    if (periodFilter && periodFilter !== 'all' && ch.fiscalPeriod !== periodFilter) return false;
    return true;
  });

  const rewrittenTokens = safeLexicalTokens(effectiveSearchQuery);
  const queryTf = new Map();
  for (const t of rewrittenTokens) queryTf.set(t, (queryTf.get(t) ?? 0) + 1);
  const totalN = Math.max(1, index.chunks.length);
  const queryTokens = [];
  for (const [term, tf] of queryTf.entries()) {
    const isStopword = QUERY_STOPWORDS.has(term);
    const df = index.dfMap?.get?.(term) ?? 0;
    const isOov = !isStopword && df === 0;
    const status = isStopword ? 'stopword' : isOov ? 'oov' : 'matched';
    const idf = status === 'matched'
      ? Number(Math.log(1 + (totalN - df + 0.5) / (df + 0.5)).toFixed(4))
      : 0;
    queryTokens.push({ term, tf, df, idf, isStopword, isOov, status });
  }

  let queryVector = projectTextVector(effectiveSearchQuery, index.dfMap ?? new Map(), totalN);
  if (hyde && queryTransform.hydeHypothesis) {
    const hydeVec = projectTextVector(queryTransform.hydeHypothesis, index.dfMap ?? new Map(), totalN);
    const blended = queryVector.map((v, i) => 0.78 * v + 0.22 * hydeVec[i]);
    queryVector = l2Normalize(blended);
  }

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
      queryTransform,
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
  const bm25Out = rankBm25Candidates(adapterArtifact, effectiveSearchQuery, {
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

  const bm25NonZero = {
    sourceSha256: null,
    candidates: bm25Out.candidates.map((c) => ({ ...c })),
  };
  const denseForRrf = {
    sourceSha256: null,
    candidates: denseScored
      .filter((d) => d.denseScore > 0)
      .slice(0, Math.max(topK * 8, 60))
      .map((d) => ({ chunkId: d.chunk.id, ordinal: d.chunk.ordinal, score: d.denseScore })),
  };
  const rrfOut = computeReciprocalRankFusion(bm25NonZero, denseForRrf, { k: rrfK });
  const rrfById = new Map();
  for (const r of rrfOut.results) {
    rrfById.set(r.chunkId, { rrfScore: r.rrfScore, formulaBreakdown: r.formulaBreakdown });
  }

  const hybridAll = filteredChunks.map((ch) => {
    const dInfo = denseInfoById.get(ch.id) ?? { denseScore: 0, rankDense: filteredChunks.length };
    const bInfo = bm25InfoById.get(ch.id) ?? {
      bm25Score: 0,
      rankBm25: filteredChunks.length,
      docLength: 0,
      matchedTerms: [],
    };
    const rInfo = rrfById.get(ch.id) ?? { rrfScore: 0, formulaBreakdown: '' };
    const rerankBoost = mode === 'hybrid-rerank' ? computeRerankBoost(ch, originalQuery, effectiveSearchQuery) : 0;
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
      rrfK,
      k1,
      b,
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

  // Measure query-transformation vector shift against Top-1 active chunk (for In [2]/In [4] visual)
  const topChunkVec = selectedCandidates[0] ? (index.vectors?.get?.(selectedCandidates[0].id) ?? null) : null;
  const vecDot = (va, vb) => {
    if (!va || !vb) return 0;
    let s = 0;
    for (let j = 0; j < VECTOR_DIM; j++) s += (va[j] ?? 0) * (vb[j] ?? 0);
    return Number(s.toFixed(4));
  };
  const rawVec = projectTextVector(originalQuery, index.dfMap ?? new Map(), totalN);
  const rwVec = projectTextVector(transformQueryPipeline(originalQuery, { rewrite: true, hyde: false, multiQuery: false }).resolvedQuery, index.dfMap ?? new Map(), totalN);
  const mqInfo = transformQueryPipeline(originalQuery, { rewrite: true, hyde: false, multiQuery: true, periodFilter });
  const mqVec = projectTextVector(mqInfo.expandedQueries.join(' '), index.dfMap ?? new Map(), totalN);
  const hyInfo = transformQueryPipeline(originalQuery, { rewrite: true, hyde: true, multiQuery: false, periodFilter });
  const hyBaseVec = projectTextVector(hyInfo.resolvedQuery, index.dfMap ?? new Map(), totalN);
  const hyHypVec = hyInfo.hydeHypothesis ? projectTextVector(hyInfo.hydeHypothesis, index.dfMap ?? new Map(), totalN) : hyBaseVec;
  const hyBlendVec = l2Normalize(hyBaseVec.map((v, i) => 0.78 * v + 0.22 * hyHypVec[i]));
  const transformShift = {
    baselineCosine: vecDot(rawVec, topChunkVec),
    rewriteCosine: vecDot(rwVec, topChunkVec),
    multiQueryCosine: vecDot(mqVec, topChunkVec),
    hydeCosine: vecDot(hyBlendVec, topChunkVec),
    activeCosine: vecDot(queryVector, topChunkVec),
  };

  return {
    originalQuery,
    rewrittenQuery,
    expandedTerms,
    queryTransform,
    queryTokens,
    queryVector,
    queryPca2d,
    transformShift,
    filteredCount: filteredChunks.length,
    denseRanking,
    bm25Ranking,
    hybridRanking,
    selectedCandidates,
    featureNames: index.featureNames,
  };
}

export function explainCandidateMath(
  candidate,
  queryTerms = [],
  totalDocs = 1,
  avgdl = 1,
  extras = {},
) {
  if (!candidate || typeof candidate !== 'object') {
    return {
      chunkId: null,
      bm25Terms: [],
      bm25Total: 0,
      denseCosine: 0,
      denseTopDims: [],
      rrfEquation: 'No candidate selected.',
      rerankDelta: { boost: 0, finalScore: 0, rankDeltaFromDense: 0 },
    };
  }

  const N = Math.max(1, Number(totalDocs) || 1);
  const meanDl = Math.max(1, Number(avgdl) || 1);
  const k1 = Number(candidate.k1 ?? DEFAULT_BM25_K1);
  const b = Number(candidate.b ?? DEFAULT_BM25_B);
  const rrfK = Number(candidate.rrfK ?? DEFAULT_RRF_K);

  const matchedByTerm = new Map();
  for (const m of candidate.matchedTerms || []) {
    matchedByTerm.set(m.term, m);
  }

  const chunkToks = safeLexicalTokens(candidate.text || '');
  const docLen = Number(candidate.docLength || chunkToks.length || 1);
  const normFactor = 1 - b + b * (docLen / meanDl);

  const rawQueryTerms = Array.isArray(queryTerms) && queryTerms.length
    ? queryTerms
    : Array.from(matchedByTerm.values());

  const bm25Terms = rawQueryTerms.map((qt) => {
    const term = typeof qt === 'string' ? qt : qt.term;
    const matched = matchedByTerm.get(term);
    if (matched) {
      const contrib = Number(matched.termScore ?? matched.score ?? matched.idf * matched.tfNorm ?? 0);
      return {
        term,
        tf: matched.tf,
        df: matched.df,
        idf: Number(matched.idf.toFixed(4)),
        normFactor: Number((matched.normFactor ?? normFactor).toFixed(4)),
        tfNorm: Number((matched.tfNorm ?? (matched.idf > 0 ? contrib / matched.idf : 0)).toFixed(4)),
        bm25Contrib: Number(contrib.toFixed(4)),
      };
    }
    const df = typeof qt === 'object' && Number.isFinite(qt.df) ? qt.df : 0;
    const idf = typeof qt === 'object' && Number.isFinite(qt.idf)
      ? qt.idf
      : Math.log(1 + (N - df + 0.5) / (df + 0.5));
    return {
      term,
      tf: 0,
      df,
      idf: Number(idf.toFixed(4)),
      normFactor: Number(normFactor.toFixed(4)),
      tfNorm: 0,
      bm25Contrib: 0,
    };
  });

  const bm25Total = Number(bm25Terms.reduce((s, t) => s + t.bm25Contrib, 0).toFixed(4));
  const denseCosine = Number(Number(candidate.denseScore || 0).toFixed(4));

  const qVec = extras?.queryVector;
  const cVec = extras?.candidateVector;
  const fNames = extras?.featureNames;
  const denseTopDims = [];
  if (Array.isArray(qVec) && Array.isArray(cVec) && qVec.length === cVec.length) {
    const contribs = qVec.map((qv, dimIdx) => ({
      dim: dimIdx,
      label: fNames?.[dimIdx] ?? `d${dimIdx}`,
      queryVal: Number(qv.toFixed(4)),
      chunkVal: Number(cVec[dimIdx].toFixed(4)),
      dotContrib: Number((qv * cVec[dimIdx]).toFixed(5)),
    }));
    contribs.sort((a, c) => Math.abs(c.dotContrib) - Math.abs(a.dotContrib));
    denseTopDims.push(...contribs.slice(0, 6));
  } else {
    // Deterministic fallback concept contribution summary when vectors are omitted
    const matchedConcepts = [];
    const seenIdx = new Set();
    for (const tok of chunkToks) {
      const cis = TOKEN_CONCEPTS.get(tok);
      if (!cis) continue;
      for (const ci of cis) {
        if (!seenIdx.has(ci)) {
          seenIdx.add(ci);
          matchedConcepts.push({
            dim: ci,
            label: CONCEPT_GROUPS[ci]?.[0] ?? `c${ci}`,
            queryVal: null,
            chunkVal: null,
            dotContrib: null,
          });
        }
      }
    }
    denseTopDims.push(...matchedConcepts.slice(0, 5));
  }

  const rD = candidate.rankDense;
  const rB = candidate.rankBm25;
  const rrfTermB = candidate.bm25Score > 0 && Number.isFinite(rB) ? `1/(${rrfK}+${rB})` : '0 (miss)';
  const rrfTermD = candidate.denseScore > 0 && Number.isFinite(rD) ? `1/(${rrfK}+${rD})` : '0';
  const rrfEquation = `${rrfTermB} + ${rrfTermD} = ${Number(candidate.rrfScore || 0).toFixed(6)}`;

  return {
    chunkId: candidate.id || candidate.chunkId,
    docId: candidate.docId,
    fiscalPeriod: candidate.fiscalPeriod,
    pageNumber: candidate.pageNumber,
    docLength: docLen,
    avgdl: Number(meanDl.toFixed(2)),
    totalDocs: N,
    bm25Terms,
    bm25Total,
    denseCosine,
    denseTopDims,
    rrfEquation,
    rerankDelta: {
      boost: Number(candidate.rerankBoost || 0),
      finalScore: Number(candidate.finalScore || 0),
      rankDense: rD ?? null,
      rankBm25: rB ?? null,
      rankHybrid: candidate.rankHybrid ?? null,
      rankDeltaFromDense: candidate.rankDeltaFromDense ?? 0,
    },
  };
}

export function buildCosineHeatbarData(
  queryVector = [],
  candidates = [],
  indexResult = null,
  maxDims = 8,
) {
  const qVec = Array.isArray(queryVector) ? queryVector : [];
  const candList = Array.isArray(candidates) ? candidates.slice(0, 5) : [];
  if (!qVec.length || !candList.length) {
    return { dims: [], candidates: [] };
  }

  const fNames = indexResult?.featureNames || [];
  const resolveVec = (c) => {
    if (Array.isArray(c?.vector)) return c.vector;
    const cid = c?.id || c?.chunkId;
    if (!cid || !indexResult?.vectors) return null;
    if (typeof indexResult.vectors.get === 'function') return indexResult.vectors.get(cid) || null;
    return null;
  };

  const candWithVecs = candList
    .map((c) => ({ cand: c, vec: resolveVec(c) }))
    .filter((entry) => Array.isArray(entry.vec) && entry.vec.length === qVec.length);

  if (!candWithVecs.length) {
    return { dims: [], candidates: [] };
  }

  const dimImpact = qVec.map((qv, dIdx) => {
    let absSum = Math.abs(qv);
    for (const { vec } of candWithVecs) {
      absSum += Math.abs(qv * (vec[dIdx] || 0)) * 4;
    }
    return {
      dim: dIdx,
      label: fNames[dIdx] || `d${dIdx}`,
      queryVal: Number(qv.toFixed(4)),
      absSum,
    };
  });
  dimImpact.sort((a, b) => b.absSum - a.absSum);
  const topDims = dimImpact.slice(0, Math.max(4, Math.min(12, Number(maxDims) || 8)));

  const candidateRows = candWithVecs.map(({ cand, vec }, idx) => {
    let fullDot = 0;
    for (let i = 0; i < qVec.length; i++) fullDot += qVec[i] * (vec[i] || 0);
    return {
      rank: idx + 1,
      chunkId: cand.id || cand.chunkId,
      docId: cand.docId,
      fiscalPeriod: cand.fiscalPeriod,
      denseCosine: Number(Number(cand.denseScore ?? fullDot).toFixed(4)),
      cells: topDims.map((td) => {
        const chunkVal = Number((vec[td.dim] || 0).toFixed(4));
        const dotContrib = Number((qVec[td.dim] * (vec[td.dim] || 0)).toFixed(5));
        return {
          dim: td.dim,
          label: td.label,
          queryVal: td.queryVal,
          chunkVal,
          dotContrib,
        };
      }),
    };
  });

  return {
    dims: topDims.map(({ dim, label, queryVal }) => ({ dim, label, queryVal })),
    candidates: candidateRows,
  };
}

export function buildBm25TermContribData(
  candidates = [],
  queryTerms = [],
  totalDocs = 1,
  avgdl = 1,
  maxTerms = 7,
) {
  const candList = Array.isArray(candidates) ? candidates.slice(0, 5) : [];
  if (!candList.length) {
    return { terms: [], candidates: [] };
  }

  const explained = candList.map((c) => explainCandidateMath(c, queryTerms, totalDocs, avgdl));
  const termAgg = new Map();
  for (const row of explained) {
    for (const t of row.bm25Terms || []) {
      const prev = termAgg.get(t.term) || { term: t.term, idf: t.idf, totalContrib: 0 };
      prev.totalContrib += t.bm25Contrib;
      if (t.idf > prev.idf) prev.idf = t.idf;
      termAgg.set(t.term, prev);
    }
  }

  const sortedTerms = Array.from(termAgg.values())
    .sort((a, b) => b.totalContrib - a.totalContrib || b.idf - a.idf)
    .slice(0, Math.max(3, Math.min(10, Number(maxTerms) || 7)));

  const candidateRows = explained.map((ex, idx) => {
    const byTerm = new Map((ex.bm25Terms || []).map((t) => [t.term, t]));
    return {
      rank: idx + 1,
      chunkId: ex.chunkId,
      docId: ex.docId,
      fiscalPeriod: ex.fiscalPeriod,
      bm25Total: ex.bm25Total,
      terms: sortedTerms.map((st) => {
        const hit = byTerm.get(st.term);
        return {
          term: st.term,
          tf: hit?.tf ?? 0,
          idf: hit?.idf ?? st.idf,
          tfNorm: hit?.tfNorm ?? 0,
          bm25Contrib: hit?.bm25Contrib ?? 0,
        };
      }),
    };
  });

  return {
    terms: sortedTerms.map((t) => ({
      term: t.term,
      idf: Number(t.idf.toFixed(4)),
      totalContrib: Number(t.totalContrib.toFixed(4)),
    })),
    candidates: candidateRows,
  };
}

function estimateTokens(text) {
  const s = String(text || '');
  return Math.max(1, Math.ceil(s.length / 4));
}

export function computeAttentionUCurve(contextChunks = []) {
  const list = Array.isArray(contextChunks) ? contextChunks : [];
  const n = list.length;
  if (n === 0) {
    return {
      slots: [],
      meanAttention: 0,
      edgeMeanAttention: 0,
      middleMinAttention: 0,
      lostInMiddleRiskScore: 0,
      summary: 'No evidence slots packed in prompt context.',
    };
  }

  const slots = list.map((item, idx) => {
    const posNorm = n <= 1 ? 0 : idx / (n - 1);
    const attentionWeight = Number((0.35 + 0.62 * Math.pow(2 * (posNorm - 0.5), 2)).toFixed(3));
    const citationId = item.citationId || `E${idx + 1}`;
    const sourceRank = item.sourceRank ?? (Number(String(citationId).replace(/^E/, '')) || idx + 1);
    const isGoldCitation = sourceRank <= 2;
    const lostInMiddleRisk = Boolean(n >= 4 && isGoldCitation && posNorm >= 0.25 && posNorm <= 0.75);
    return {
      contextSlot: item.contextSlot ?? idx + 1,
      citationId,
      docId: item.docId ?? 'doc',
      fiscalPeriod: item.fiscalPeriod ?? 'Reference',
      sourceRank,
      posNorm: Number(posNorm.toFixed(3)),
      attentionWeight,
      isGoldCitation,
      lostInMiddleRisk,
    };
  });

  const meanAttention = Number((slots.reduce((s, x) => s + x.attentionWeight, 0) / n).toFixed(3));
  const edgeMeanAttention = n >= 2
    ? Number(((slots[0].attentionWeight + slots[n - 1].attentionWeight) / 2).toFixed(3))
    : slots[0].attentionWeight;
  const middleMinAttention = Number(Math.min(...slots.map((s) => s.attentionWeight)).toFixed(3));
  const riskyGold = slots.filter((s) => s.lostInMiddleRisk).length;
  const goldCount = Math.max(1, slots.filter((s) => s.isGoldCitation).length);
  const lostInMiddleRiskScore = Number((riskyGold / goldCount).toFixed(2));

  const summary = riskyGold > 0
    ? `Lost-in-the-Middle alert: ${riskyGold} top-2 citation slot(s) sit in the low-attention center trough (att ${middleMinAttention}). Switch to Edges-First to move [E2] to slot ${n}.`
    : `Edges-First anchored: top evidence sits on high-attention boundaries (edge mean ${edgeMeanAttention} vs trough ${middleMinAttention}).`;

  return {
    slots,
    meanAttention,
    edgeMeanAttention,
    middleMinAttention,
    lostInMiddleRiskScore,
    summary,
  };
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

  const scopeCheck = options.projectSources
    ? 'Match evidence to the named project and its stated conditions. '
    : 'Verify fiscal period, segment scope, and currency units. ';
  const systemPrompt = `System: Use only retrieved evidence below. ${scopeCheck}` +
    'Cite sources as [E1]..[Ek]. If support is missing, state insufficient evidence cleanly.';
  const systemTokens = estimateTokens(systemPrompt);
  const questionTokens = estimateTokens(query) + 12;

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

  const uCurve = computeAttentionUCurve(ordered);
  const orderedEvidence = ordered.map((item, idx) => ({
    ...item,
    contextSlot: idx + 1,
    attentionWeight: uCurve.slots[idx]?.attentionWeight ?? 0.97,
  }));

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
  const prefixTokens = systemTokens + Math.round(evidenceTokens * 0.65);
  const prefixReuseRatioPct = totalTokens > 0 ? Number(((prefixTokens / totalTokens) * 100).toFixed(1)) : 0;
  const estTtftSavedMs = Math.round(prefixReuseRatioPct * 4.2);

  return {
    orderedEvidence,
    attentionProfile,
    uCurve,
    tokenBreakdown: {
      system: systemTokens,
      evidence: evidenceTokens,
      question: questionTokens,
      total: totalTokens,
      maxTokens,
      utilizationPct,
      droppedIds,
    },
    prefixCacheStats: {
      prefixTokens,
      dynamicTokens: Math.max(0, totalTokens - prefixTokens),
      prefixReuseRatioPct,
      estTtftSavedMs,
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
  const decline = (reason) => {
    return {
      matched: false,
      tableId: null,
      tableTitle: null,
      docId: null,
      pageNumber: null,
      fiscalPeriod: null,
      unit: null,
      refusalReason: reason,
      sqlEquivalent: '-- ' + reason,
      matchedRows: [],
      computedMetrics: [],
      naiveRagRisk: defaultRisk,
    };
  };
  if (!q || unanswerableMatches.length > 0) return decline('No matching period, currency or field in this table.');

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

    // Rank the subject first. A year cannot turn a missing segment into another table.
    const periodHeaders = (tbl.columns || []).slice(1).flatMap(detectExplicitPeriodMention);
    if (mentionedPeriods.length && (periodHeaders.length || /^FY|^Q[1-4]/.test(tbl.fiscalPeriod))) {
      if (mentionedPeriods.every(p => periodHeaders.includes(p) || (!periodHeaders.length && tbl.fiscalPeriod === p))) score += 2;
    }

    if (tbl.id === 'tbl-segment-fy2025' && /\b(segment|share|compute|edge|sovereign)\b/i.test(qLower)) score += 4;
    if (tbl.id === 'tbl-income-fy2025' && /\b(net income|gross profit|cost of revenue|operating income|consolidated)\b/i.test(qLower)) score += 3;
    if (tbl.id === 'tbl-balance-fy2025' && /\b(cash|net cash|debt obligations|free cash flow|liquidity)\b/i.test(qLower)) score += 5;
    if (tbl.id === 'tbl-region-fy2025' && /\b(north america|europe|asia|geographic|region|mix)\b/i.test(qLower)) score += 5;
    if (tbl.id === 'tbl-q1-fy2026' && /\bq1\b/i.test(qLower) && !/\b(net income|gross profit|cash|debt|cost of revenue)\b/i.test(qLower)) score += 6;
    if (tbl.id === 'tbl-debt-schedule' && /\b(tranches?|senior notes|series [ab]|cleanroom term|maturity|coupon|debt)\b/i.test(qLower)) score += 6;
    if (tbl.id === 'tbl-rag-vs-ft' && /\b(fine-tuning|lora|long-context|freshness|rag vs)\b/i.test(qLower)) score += 6;
    if (tbl.id === 'tbl-gpu-serving' && /\b(ttft|prefix cache|prefix router|serving|ray)\b/i.test(qLower)) score += 4;
    if (tbl.id === 'tbl-quant-matrix' && /\b(bf16|fp8|int4|awq|vram|quantization)\b/i.test(qLower)) score += 6;
    if (tbl.id === 'tbl-sla-policy' && /\b(sla|purge|webhook|pii|ner|sandbox sql|ceiling)\b/i.test(qLower)) score += 6;
    if (tbl.id === 'tbl-capex-fy2025' && /\b(capex|capital expenditure|lithography|benches|spares depots?|burn-in)\b/i.test(qLower)) score += 6;
    if (tbl.id === 'tbl-network-bench' && /\b(400g|qsfp|rocev2|tail latency|fec|power \/ port|power per port)\b/i.test(qLower)) score += 6;
    if (tbl.id === 'tbl-margin-bridge-fy2025' && /\b(margin bridge|basis-point|bps|cumulative gm|depreciation step-up)\b/i.test(qLower)) score += 7;
    if (tbl.id === 'tbl-backlog-quarterly' && /\b(backlog|rpo|recognized|cancellation|booked backlog)\b/i.test(qLower)) score += 7;
    if (tbl.id === 'tbl-retrieval-modes-bench' && /\b(colbert|maxsim|recall@10|p95 rerank|bi-encoder|cross-encoder)\b/i.test(qLower)) score += 7;
    if (tbl.id === 'tbl-weflow-rbac-tiers' && /\b(weflow|allowed domains|allowed mcp tools|role tier|welcoming|rbac)\b/i.test(qLower)) score += 7;
    if (tbl.id === 'tbl-osef-dev-metrics' && /\b(osef|compatible-mass|baseline joint|crosstask|niv|coin)\b/i.test(qLower)) score += 7;
    if (tbl.id === 'tbl-llava-gi-eval' && /\b(llava-gi|kvasir-vqa|rouge-1|cider|lora r=)\b/i.test(qLower)) score += 7;
    if (tbl.id === 'tbl-speculative-speedup' && /\b(speculative|tokens\/s|acceptance|lookahead|n-gram|autoregressive bf16)\b/i.test(qLower)) score += 7;
    if (tbl.id === 'tbl-zebra-audit-counts' && /\b(zebra|forge|forum triage|verified cases|techdocs manual)\b/i.test(qLower)) score += 7;

    if (score > bestScore) {
      bestScore = score;
      bestTable = tbl;
    }
  }

  const asksStructured =
    /\b(revenue|income|profit|cash|debt|tranches?|coupon|maturity|share|percent|segment|region|north america|ttft|fp8|bf16|int4|kv|vram|quantization|sla|ceiling|purge|webhook|pii|fine-tuning|lora|capex|capital expenditure|lithography|spares|tail latency|power|rocev2|400g|margin|bridge|bps|backlog|rpo|recognized|colbert|maxsim|recall@10|rerank|weflow|rbac|domains|mcp tools|osef|joint|crosstask|niv|llava|rouge-1|cider|speculative|tokens\/s|acceptance|zebra|forge|verified cases|forum triage|techdocs|how much|calculate|sum|compare|break down)\b/i.test(qLower);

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

  const originalCols = bestTable.columns || [];
  const labelCol = originalCols[0];
  const periodColumns = originalCols.slice(1).filter(col => detectExplicitPeriodMention(col).length === 1);
  const isFinancial = /^(FY|Q[1-4])/.test(bestTable.fiscalPeriod);
  const requested = mentionedPeriods.length ? mentionedPeriods : [bestTable.fiscalPeriod];
  let cols = originalCols;
  let allRows = bestTable.rows;
  const rowDates = isFinancial ? allRows.map(row => detectExplicitPeriodMention(
    Array.isArray(row) ? row[0] : row[labelCol],
  )) : [];
  const byYear = isFinancial && periodColumns.length > 0;
  if (byYear) {
    const matches = requested.map(p => periodColumns.filter(col => detectExplicitPeriodMention(col)[0] === p));
    if (matches.some(list => list.length !== 1)) {
      return decline(`Check the year and quarter. This table has columns for ${periodColumns.join(' and ')}.`);
    }
    // Keep the original labels and values together. Precomputed share and growth
    // cells refer to the report year and would be misleading for a prior year.
    cols = [labelCol, ...matches.flat()];
    allRows = bestTable.rows.map(row => Object.fromEntries(cols.map(col => [
      col, Array.isArray(row) ? row[originalCols.indexOf(col)] : row[col],
    ])));
    if (allRows.some(row => cols.slice(1).some(col => extractNumericVal(row[col]) === null))) {
      return decline('A requested column has an empty or nonnumeric cell. Check the original table.');
    }
  } else if (isFinancial && requested.some(p => p !== bestTable.fiscalPeriod && !rowDates.some(periods => periods.includes(p)))) {
    return decline(`This table covers ${bestTable.fiscalPeriod}. Check the period before using its figures.`);
  }
  const fiscalPeriod = byYear ? requested[0] : bestTable.fiscalPeriod;
  const valCol1 = cols[1];
  const valCol2 = cols[2];

  const numericVals1 = allRows.map((r) => extractNumericVal(Array.isArray(r) ? r[1] : r[valCol1]));
  const totalCol1 = numericVals1.every((v) => v !== null)
    ? numericVals1.reduce((a, b) => a + b, 0)
    : null;

  const matchedRows = allRows.filter((row) => {
    const labelVal = String(Array.isArray(row) ? row[0] : row[labelCol] ?? '').toLowerCase();
    const labelToks = safeLexicalTokens(labelVal);
    return labelToks.some((t) => t.length >= 3 && !['and', 'the', 'for', 'with'].includes(t) && qTokens.has(t));
  });
  const exactRows = allRows.filter(row => {
    const name = String(Array.isArray(row) ? row[0] : row[labelCol] ?? '').toLowerCase();
    return name && qLower.includes(name);
  });
  const selectedRows = exactRows.length ? exactRows : matchedRows.length ? matchedRows : allRows;

  const computedMetrics = [];
  if (['tbl-income-fy2025', 'tbl-working-capital-fy2025'].includes(bestTable.id)) {
    // Income and cost are different line items. Adding them would double-count.
    for (const row of selectedRows) {
      for (const col of cols.slice(1)) {
        computedMetrics.push({ label: `${row[labelCol]} · ${col}`, value: String(row[col]), formula: 'Reported value' });
      }
    }
  } else if (bestTable.id === 'tbl-balance-fy2025') {
    const cashRow = allRows.find((r) => String(r[labelCol]).toLowerCase().includes('cash and'));
    const debtRow = allRows.find((r) => String(r[labelCol]).toLowerCase().includes('debt'));
    const cash = cashRow ? extractNumericVal(cashRow[valCol1]) : null;
    const debt = debtRow ? extractNumericVal(debtRow[valCol1]) : null;
    if (cash !== null && debt !== null) {
      computedMetrics.push({
        label: `Net Cash (${fiscalPeriod})`,
        value: `$${(cash - debt).toLocaleString('en-US')}M`,
        formula: `${cash} - ${debt} = ${cash - debt} USD millions`,
      });
    }
  } else if (bestTable.id === 'tbl-debt-schedule' && totalCol1 !== null) {
    computedMetrics.push({
      label: 'Total Debt Principal (FY2025)',
      value: `$${totalCol1.toLocaleString('en-US')}M`,
      formula: `${numericVals1.join(' + ')} = ${totalCol1} USD millions`,
    });
    const seriesA = allRows[0];
    const pA = extractNumericVal(seriesA?.[valCol1]);
    if (pA !== null && totalCol1 > 0) {
      const share = ((pA / totalCol1) * 100).toFixed(2);
      computedMetrics.push({
        label: 'Senior Notes Series A Share',
        value: `${share}%`,
        formula: `(${pA} / ${totalCol1}) * 100 = ${share}%`,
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
  } else if (bestTable.id === 'tbl-quant-matrix') {
    const bf16 = extractNumericVal(allRows[0]['Weight VRAM (GB)']);
    const fp8 = extractNumericVal(allRows[1]['Weight VRAM (GB)']);
    const int4 = extractNumericVal(allRows[2]['Weight VRAM (GB)']);
    if (bf16 && fp8 && int4) {
      computedMetrics.push({
        label: 'FP8 Weight VRAM Reduction',
        value: `${(((bf16 - fp8) / bf16) * 100).toFixed(1)}% saved`,
        formula: `(${bf16} - ${fp8}) / ${bf16} = ${(((bf16 - fp8) / bf16) * 100).toFixed(1)}%`,
      });
      computedMetrics.push({
        label: 'INT4 Weight VRAM Reduction',
        value: `${(((bf16 - int4) / bf16) * 100).toFixed(1)}% saved`,
        formula: `(${bf16} - ${int4}) / ${bf16} = ${(((bf16 - int4) / bf16) * 100).toFixed(1)}%`,
      });
    }
  } else if (bestTable.id === 'tbl-sla-policy') {
    computedMetrics.push({
      label: 'Webhook Cache Purge Ceiling',
      value: '60 s max (30 s target)',
      formula: 'Strict TTL <= 60 s across CMS webhook handlers',
    });
    computedMetrics.push({
      label: 'PII Masking Coverage Floor',
      value: '99.8% target',
      formula: 'Pre-embedding NER scrubber gate',
    });
  } else if (bestTable.id === 'tbl-rag-vs-ft') {
    computedMetrics.push({
      label: 'Attribution Guarantee',
      value: 'RAG = Exact chunk & page ID',
      formula: 'External retrieval index vs weight-implicit fine-tuning',
    });
  } else if (bestTable.id === 'tbl-capex-fy2025' && totalCol1 !== null) {
    computedMetrics.push({
      label: `Total ${fiscalPeriod} Capital Expenditures`,
      value: `$${totalCol1.toLocaleString('en-US')}M`,
      formula: `${numericVals1.join(' + ')} = ${totalCol1} USD millions`,
    });
    const testers = extractNumericVal(allRows[0]?.[valCol1]);
    if (testers !== null && totalCol1 > 0) {
      const share = ((testers / totalCol1) * 100).toFixed(2);
      computedMetrics.push({
        label: 'Optical Lithography Testers Share',
        value: `${share}%`,
        formula: `(${testers} / ${totalCol1}) * 100 = ${share}%`,
      });
    }
  } else if (bestTable.id === 'tbl-network-bench') {
    const legLat = extractNumericVal(allRows[0]?.['Tail Latency (us)']);
    const optLat = extractNumericVal(allRows[allRows.length - 1]?.['Tail Latency (us)']);
    if (legLat && optLat) {
      const ratio = (legLat / optLat).toFixed(2);
      computedMetrics.push({
        label: 'Tail Latency Speedup (1600G RoCEv2 vs 400G)',
        value: `${ratio}x lower (${optLat} us)`,
        formula: `${legLat} / ${optLat} = ${ratio}x`,
      });
    }
  } else if (bestTable.id === 'tbl-osef-dev-metrics') {
    for (const row of selectedRows) {
      computedMetrics.push({
        label: `${row[labelCol]} · Published compatible-mass gain`,
        value: row['Delta (pp)'],
        formula: 'Paper reports the paired difference before rounding the displayed rates',
      });
    }
  } else {
    if (
      ['tbl-segment-fy2025', 'tbl-region-fy2025', 'tbl-q1-fy2026'].includes(bestTable.id) &&
      totalCol1 !== null
    ) {
      computedMetrics.push({
        label: `Sum of ${valCol1}`,
        value: `$${totalCol1.toLocaleString('en-US')}M`,
        formula: numericVals1.join(' + ') + ` = ${totalCol1}`,
      });
    } else if (totalCol1 !== null && valCol1) {
      const avgVal = (totalCol1 / Math.max(numericVals1.length, 1)).toFixed(2);
      const minVal = Math.min(...numericVals1);
      const maxVal = Math.max(...numericVals1);
      computedMetrics.push({
        label: `${valCol1} (Sum / Range across ${allRows.length} rows)`,
        value: `Sum ${totalCol1.toLocaleString('en-US')} · Min ${minVal} · Max ${maxVal} · Mean ${avgVal}`,
        formula: `sum(${valCol1})=${totalCol1}, count=${allRows.length}, mean=${avgVal}`,
      });
    } else {
      computedMetrics.push({
        label: `Matched / Total Rows (${bestTable.fiscalPeriod || 'Index'})`,
        value: `${selectedRows.length} / ${allRows.length} rows`,
        formula: `SELECT * FROM ${bestTable.id} (${cols.length} columns)`,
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
          label: `${fLabel} Share (${fiscalPeriod})`,
          value: `${sharePct}%`,
          formula: `(${v1} / ${totalCol1}) * 100 = ${sharePct}%`,
        });
      } else if (v1 !== null && totalCol1 && totalCol1 > 0) {
        const sharePct = ((v1 / totalCol1) * 100).toFixed(1);
        computedMetrics.push({
          label: `${fLabel} · ${valCol1}`,
          value: `${v1.toLocaleString('en-US')} (${sharePct}% of total)`,
          formula: `(${v1} / ${totalCol1}) * 100 = ${sharePct}%`,
        });
      }
      if (v1 !== null && v2 !== null && v2 !== 0) {
        const isFiscalPair =
          /(?:20\d{2}|FY\s*\d{2,4}|Q[1-4])/i.test(String(valCol1)) &&
          /(?:20\d{2}|FY\s*\d{2,4}|Q[1-4])/i.test(String(valCol2));
        if (isFiscalPair && Number(fiscalPeriod.slice(-4)) === Number(detectExplicitPeriodMention(valCol2)[0]?.slice(-4)) + 1) {
          const yoy = (((v1 - v2) / v2) * 100).toFixed(2);
          computedMetrics.push({
            label: `${fLabel} YoY Growth`,
            value: `${Number(yoy) >= 0 ? '+' : ''}${yoy}%`,
            formula: `((${v1} - ${v2}) / ${v2}) * 100 = ${yoy}%`,
          });
        } else {
          const diff = Number((v1 - v2).toFixed(3));
          computedMetrics.push({
            label: `${fLabel} · ${valCol1} vs ${valCol2}`,
            value: `${v1.toLocaleString('en-US')} vs ${v2.toLocaleString('en-US')} (diff ${diff >= 0 ? '+' : ''}${diff})`,
            formula: `${valCol1} (${v1}) - ${valCol2} (${v2}) = ${diff}`,
          });
        }
      }
    }
  }

  // The denominator uses every division, even when one division is in focus.
  const displayedRows = byYear && Array.isArray(bestTable.rows[0])
    ? allRows.map(row => cols.map(col => row[col]))
    : byYear ? allRows : selectedRows;
  const sqlEquivalent = byYear
    ? `SELECT "${cols.join('", "')}"\nFROM ${bestTable.id.replace(/-/g, '_')}\n-- All ${allRows.length} source rows, in ${bestTable.unit}`
    : `SELECT "${cols.join('", "')}"\n` +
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
    fiscalPeriod,
    selectedPeriods: isFinancial ? requested : [fiscalPeriod],
    selectedColumns: cols,
    unit: bestTable.unit,
    sqlEquivalent,
    matchedRows: displayedRows,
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
  const evidence = Array.isArray(orderedEvidence) ? orderedEvidence : [];
  const q = String(query || '').trim();
  const requested = detectExplicitPeriodMention(q);
  // A report can give a consolidated amount in prose without supplying a segment table.
  // Only return a passage in the requested period. Never invent a share from that text.
  const proseOnly = structuredResult?.refusalReason && requested.length === 1 &&
    !/\b(share|percentage|ratio|sum|calculate|compare|segment|division|compute|networking|sovereign)\b/i.test(q);
  const evList = proseOnly
    ? evidence.filter(ev => ev.fiscalPeriod === requested[0] && /\d/.test(ev.text || ''))
    : evidence;
  const qLower = q.toLowerCase();
  const refusalThreshold = clamp(options?.refusalThreshold, 0, 1, 0.14);

  const unanswerableMatches = matchUnanswerableMarkers(q);
  const hasExplicitUnanswerable = unanswerableMatches.length > 0;
  const queryLex = safeLexicalTokens(qLower).filter((t) => t.length >= 3);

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
    (structuredResult?.refusalReason && !proseOnly) ||
    !evList.length ||
    totalTermOverlap === 0 ||
    maxConfidence < refusalThreshold
  ) {
    const reason = (!hasExplicitUnanswerable && structuredResult?.refusalReason) || (hasExplicitUnanswerable
      ? `The query requests data outside documented filing bounds (${unanswerableMatches.join(', ')}).`
      : `Top evidence confidence (${maxConfidence.toFixed(3)}) fell below threshold (${refusalThreshold.toFixed(2)}) or lacked lexical support.`);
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

    if (periodOk || !structuredResult?.selectedPeriods) draftSentences.push(`${snippet} [${cite}]`);
  }

  if (structuredResult?.matched && Array.isArray(structuredResult.computedMetrics) && structuredResult.computedMetrics.length) {
    const tablePage = citations.find(c => c.docId === structuredResult.docId && c.pageNumber === structuredResult.pageNumber);
    const topCite = tablePage?.citationId || `E${citations.length + 1}`;
    if (!tablePage) citations.push({ citationId: topCite, chunkId: structuredResult.tableId,
      docId: structuredResult.docId, pageNumber: structuredResult.pageNumber, fiscalPeriod: structuredResult.fiscalPeriod });
    const metricLine = structuredResult.computedMetrics
      .map((m) => `${m.label}: ${m.value} (${m.formula})`)
      .join('; ');
    draftSentences.push(`Table calculation for ${(structuredResult.selectedPeriods || [structuredResult.fiscalPeriod]).join(' and ')} (p. ${structuredResult.pageNumber}): ${metricLine} [${topCite}].`);
    const periods = structuredResult.selectedPeriods || [structuredResult.fiscalPeriod];
    const periodOk = structuredResult.fiscalPeriod === 'Reference' || mentionedPeriods.every(p => periods.includes(p));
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

  const uCurve = computeAttentionUCurve(evList);
  const status = anyPeriodMismatch || maxConfidence < refusalThreshold + 0.08 ? 'PARTIAL' : 'SUPPORTED';
  return {
    status,
    draftText: draftSentences.join(' '),
    citations,
    claimChecks,
    attentionAudit: {
      orderedSlots: evList.length,
      edgeMeanAttention: uCurve.edgeMeanAttention,
      middleMinAttention: uCurve.middleMinAttention,
      lostInMiddleRiskScore: uCurve.lostInMiddleRiskScore,
      summary: uCurve.summary,
    },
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
  let mapSum = 0;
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
    const retrieval = runRetrievalPipeline(index, q.query, {
      mode: config?.mode ?? 'hybrid-rerank',
      topK,
      k1: config?.k1 ?? DEFAULT_BM25_K1,
      b: config?.b ?? DEFAULT_BM25_B,
      rrfK: config?.rrfK ?? DEFAULT_RRF_K,
      queryRewrite: config?.queryRewrite !== false,
      hyde: Boolean(config?.hyde),
      multiQuery: Boolean(config?.multiQuery),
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
      const packed = context.orderedEvidence || [];
      const retrievedDocs = packed.map((c) => c.docId);
      const uniqueHitDocs = new Set(retrievedDocs.filter((id) => expectedDocs.has(id)));
      const relFlags = packed.map((c) => (expectedDocs.has(c.docId) ? 1 : 0));

      const qRecall = expectedDocs.size ? uniqueHitDocs.size / expectedDocs.size : 1;
      const qPrecision = packed.length ? relFlags.reduce((a, b) => a + b, 0) / packed.length : 0;
      const firstHitIdx = relFlags.findIndex((f) => f === 1);
      const qMrr = firstHitIdx >= 0 ? 1 / (firstHitIdx + 1) : 0;
      let hitRunning = 0;
      let apSum = 0;
      for (let i = 0; i < relFlags.length; i++) {
        if (relFlags[i]) {
          hitRunning++;
          apSum += hitRunning / (i + 1);
        }
      }
      const qMap = hitRunning > 0 ? apSum / hitRunning : 0;

      let dcg = 0;
      for (let i = 0; i < relFlags.length; i++) {
        if (relFlags[i]) dcg += 1 / Math.log2(i + 2);
      }
      const idealHits = Math.min(packed.length, relFlags.filter(Boolean).length || 1);
      let idcg = 0;
      for (let i = 0; i < idealHits; i++) idcg += 1 / Math.log2(i + 2);
      const qNdcg = idcg > 0 && firstHitIdx >= 0 ? dcg / idcg : 0;

      recallSum += qRecall;
      precisionSum += qPrecision;
      mrrSum += qMrr;
      mapSum += qMap;
      ndcgSum += qNdcg;

      let structuredOk = true;
      if (q.structuredQueryId) {
        structuredTargetCount++;
        structuredOk = Boolean(structured.matched && structured.tableId === q.structuredQueryId);
        if (structuredOk) structuredHitCount++;
      }

      const refusalOk = verified.status !== 'REFUSE';
      if (refusalOk) refusalCorrectCount++;

      const topPeriod = (packed[0] ?? selected[0])?.fiscalPeriod ?? null;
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

  const avgRecall = answerableCount ? recallSum / answerableCount : 0;
  const avgPrecision = answerableCount ? precisionSum / answerableCount : 0;
  const f1AtK = avgRecall + avgPrecision > 0 ? (2 * avgRecall * avgPrecision) / (avgRecall + avgPrecision) : 0;
  const metrics = {
    recallAtK: Number(avgRecall.toFixed(4)),
    precisionAtK: Number(avgPrecision.toFixed(4)),
    f1AtK: Number(f1AtK.toFixed(4)),
    mrr: answerableCount ? Number((mrrSum / answerableCount).toFixed(4)) : 0,
    map: answerableCount ? Number((mapSum / answerableCount).toFixed(4)) : 0,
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

export function generateCodePreview(cellIndex, stateSnapshot = {}) {
  const idx = Number(cellIndex) || 1;
  const strategy = stateSnapshot.strategy ?? 'section-table';
  const chunkSize = Number(stateSnapshot.chunkSize ?? 360);
  const overlap = Number(stateSnapshot.overlap ?? 64);
  const mode = stateSnapshot.mode ?? 'hybrid-rerank';
  const topK = Number(stateSnapshot.topK ?? 5);
  const k1 = Number(stateSnapshot.k1 ?? 1.5);
  const b = Number(stateSnapshot.b ?? 0.75);
  const rrfK = Number(stateSnapshot.rrfK ?? 60);
  const queryRewrite = stateSnapshot.queryRewrite !== false;
  const hyde = Boolean(stateSnapshot.hyde);
  const multiQuery = Boolean(stateSnapshot.multiQuery);
  const periodFilter = stateSnapshot.periodFilter ?? 'all';
  const ordering = stateSnapshot.ordering ?? 'edges-first';
  const maxTokens = Number(stateSnapshot.maxTokens ?? 1200);
  const threshold = Number(stateSnapshot.refusalThreshold ?? 0.14);
  const scale = stateSnapshot.scale ?? {};

  const templates = {
    1: {
      title: 'Cell [1] Corpus Loading & Local PDF/Text Ingestion',
      pythonCode:
`import ray\nfrom pathlib import Path\n\nds = ray.data.read_binary_files("./corpus/", extensions=["pdf", "md", "txt"])\nds = ds.map(extract_with_pdfjs_or_ocr, concurrency=4)\nprint(f"Loaded {len(documents)} docs cleanly with source SHA-256")`,
      jsCode:
`import { DOCUMENTS } from './notebook-corpus.mjs';\nconst active = documents.filter(d => collection === 'all' || d.collection === collection);\n// PDF drops lazy-load ./vendor/build/pdf.mjs inside try/finally Worker cleanup`,
    },
    2: {
      title: `Cell [2] Chunking (${strategy}, ${chunkSize}/${overlap})`,
      pythonCode:
`def split_doc(row):\n    return chunk_text(\n        row["text"], strategy="${strategy}",\n        chunk_size=${chunkSize}, overlap=${overlap},\n        keep_markdown_tables_atomic=True,\n    )\nchunks = ds.flat_map(split_doc)`,
      jsCode:
`import { chunkDocuments } from './notebook-engine.mjs';\nconst { chunks, stats } = chunkDocuments(activeDocs, {\n  strategy: '${strategy}', chunkSize: ${chunkSize}, overlap: ${overlap}\n});\n// stats.tableSplitCount = 0 under section-table`,
    },
    3: {
      title: 'Cell [3] 64-d L2 Vector Projection & Stateful Embedding Actors',
      pythonCode:
`class EmbedActor:\n    def __init__(self):\n        self.model = load_encoder("Xenova/all-MiniLM-L6-v2", l2_norm=True)\n    def __call__(self, batch):\n        batch["vector"] = self.model.encode(batch["text"])\n        return batch\n\nembedded = chunks.map_batches(EmbedActor, num_gpus=0.5, batch_size=64)\nembedded.write_parquet("s3://rag-index/vectors.parquet")`,
      jsCode:
`import { buildVectorIndex } from './notebook-engine.mjs';\nconst index = buildVectorIndex(chunks);\n// index.vectors: Map<chunkId, Float64Array(64)>, L2 norm == 1.0`,
    },
    4: {
      title: `Cell [4] Query Transform & ${mode} Search (topK=${topK})`,
      pythonCode:
`tx = transform_query(query, rewrite=${queryRewrite ? 'True' : 'False'}, hyde=${hyde ? 'True' : 'False'}, multi_query=${multiQuery ? 'True' : 'False'})\ndense_hits = vector_store.search(tx.resolved, filter={"period": "${periodFilter}"}, k=${topK * 4})\nbm25_hits = bm25_index.search(tx.resolved, k1=${k1}, b=${b}, k=${topK * 4})\nfused = reciprocal_rank_fusion([dense_hits, bm25_hits], k=${rrfK})[:${topK}]`,
      jsCode:
`import { runRetrievalPipeline, explainCandidateMath } from './notebook-engine.mjs';\nconst res = runRetrievalPipeline(index, query, {\n  mode: '${mode}', topK: ${topK}, k1: ${k1}, b: ${b}, rrfK: ${rrfK},\n  queryRewrite: ${queryRewrite}, hyde: ${hyde}, multiQuery: ${multiQuery}, periodFilter: '${periodFilter}'\n});`,
    },
    5: {
      title: `Cell [5] ${ordering} Prompt Packing (maxTokens=${maxTokens})`,
      pythonCode:
`packed = reorder_edges_first(fused) if "${ordering}" == "edges-first" else fused\nprompt = assemble_prompt(system_rules, packed, question, max_tokens=${maxTokens})\n# Avoids Lost-in-the-Middle drop across middle prompt slots`,
      jsCode:
`import { assemblePromptContext, computeAttentionUCurve } from './notebook-engine.mjs';\nconst ctx = assemblePromptContext(res.selectedCandidates, query, {\n  ordering: '${ordering}', maxTokens: ${maxTokens}\n});`,
    },
    6: {
      title: 'Cell [6] Deterministic Text-to-SQL / Table Tool Execution',
      pythonCode:
`table_hit = route_structured_table(schema_catalog, query)\nif table_hit.matched:\n    sql_df = sandbox_duckdb.execute(table_hit.sql_read_only)\n    receipt = verify_shares_and_sums(sql_df, unit=table_hit.unit)`,
      jsCode:
`import { runStructuredTableLookup } from './notebook-engine.mjs';\nconst sr = runStructuredTableLookup(tables, query);\n// Check the requested column before calculating a share or total`,
    },
    7: {
      title: `Cell [7] Grounded Verification & Abstention (threshold=${threshold})`,
      pythonCode:
`verdict = verify_citations_and_period(\n    ordered_evidence, table_receipt, query,\n    refusal_threshold=${threshold}, allow_extrapolation=False,\n)\n# Emits REFUSE if FY2027 / unprinted currency lacks source cells`,
      jsCode:
`import { synthesizeAndVerifyDraft } from './notebook-engine.mjs';\nconst out = synthesizeAndVerifyDraft(ctx.orderedEvidence, sr, query, {\n  refusalThreshold: ${threshold}\n});`,
    },
    8: {
      title: 'Cell [8] 48-Query Eval Sweep & Ray Serve Scaling Model',
      pythonCode:
`eval_ds = ray.data.from_items(benchmark_48)\nresults = eval_ds.map(lambda q: run_pipeline_and_classify_bucket(q))\n# Ray Serve PrefixCacheAffinityRouter + ${scale.quantization ?? 'FP8'} @ ${scale.qps ?? 25} QPS`,
      jsCode:
`import { runEvaluationBenchmark, estimateProductionScaling } from './notebook-engine.mjs';\nconst evalOut = runEvaluationBenchmark(docs, tables, benchmark, {\n  strategy: '${strategy}', mode: '${mode}', topK: ${topK}, refusalThreshold: ${threshold}\n});`,
    },
  };

  return templates[idx] || templates[1];
}

// Deterministic 384-d multi-scale semantic projection used as an instant offline
// high-dimensional comparator alongside the 64-d concept-hash index (and paired
// with optional local WebGPU ONNX MiniLM-L6-v2 when available in the browser).
function projectHighDim384(text, dfMap, totalDocs) {
  const DIM = 384;
  const vec = new Float32Array(DIM);
  const tokens = safeLexicalTokens(text);
  if (!tokens.length) return vec;
  const tfMap = new Map();
  for (const tok of tokens) {
    if (QUERY_STOPWORDS.has(tok)) continue;
    tfMap.set(tok, (tfMap.get(tok) ?? 0) + 1);
  }
  const N = Math.max(1, totalDocs);
  for (const [tok, tf] of tfMap.entries()) {
    const df = dfMap?.get?.(tok) ?? 0;
    if (df === 0) continue;
    const idf = Math.log(1 + (N - df + 0.5) / (df + 0.5));
    const w = (1 + Math.log(tf)) * idf;
    const concepts = TOKEN_CONCEPTS.get(tok);
    if (concepts) {
      for (const ci of concepts) {
        vec[ci] += w * 1.2;
        vec[16 + ci] += w * 0.6;
      }
    }
    const h1 = fnv1a32(tok);
    const h2 = fnv1a32(`${tok}#m384`);
    vec[32 + (h1 % 224)] += ((h1 & 1) === 0 ? 1 : -1) * w;
    vec[32 + (h2 % 224)] += ((h2 & 2) === 0 ? 1 : -1) * w * 0.55;
    if (tok.length >= 3) {
      const tw = (w * 0.25) / Math.sqrt(tok.length - 2);
      for (let i = 0; i <= tok.length - 3; i++) {
        const th = fnv1a32(tok.slice(i, i + 3));
        vec[256 + (th % 128)] += ((th & 4) === 0 ? 1 : -1) * tw;
      }
    }
  }
  let sumSq = 0;
  for (let i = 0; i < DIM; i++) sumSq += vec[i] * vec[i];
  if (sumSq > 0) {
    const inv = 1 / Math.sqrt(sumSq);
    for (let i = 0; i < DIM; i++) vec[i] *= inv;
  }
  return vec;
}

export function compareHighDimProjection(indexResult, retrievalResult, query, options = {}) {
  const t0 = typeof performance !== 'undefined' ? performance.now() : Date.now();
  const candidates = (retrievalResult?.selectedCandidates || []).slice(0, 8);
  const chunks = indexResult?.chunks || [];
  const dfMap = indexResult?.dfMap ?? new Map();
  const totalN = Math.max(1, chunks.length);
  const effectiveQuery = retrievalResult?.rewrittenQuery || String(query || '');
  const qVec = projectHighDim384(effectiveQuery, dfMap, totalN);

  const scored = candidates.map((cand, idx) => {
    const cVec = projectHighDim384(cand.text || '', dfMap, totalN);
    let dot = 0;
    for (let i = 0; i < 384; i++) dot += qVec[i] * cVec[i];
    return {
      chunkId: cand.id || cand.chunkId,
      docId: cand.docId,
      rank64: idx + 1,
      score64: Number(cand.denseScore || 0),
      score384: Number(dot.toFixed(4)),
    };
  });

  const by384 = [...scored].sort((a, b) => b.score384 - a.score384 || a.rank64 - b.rank64);
  const rank384Map = new Map(by384.map((row, idx) => [row.chunkId, idx + 1]));
  const rows = scored.map((row) => {
    const rank384 = rank384Map.get(row.chunkId) ?? row.rank64;
    return { ...row, rank384, rankDelta: row.rank64 - rank384 };
  });
  const top3Set64 = new Set(scored.slice(0, 3).map((r) => r.chunkId));
  const top3Overlap = by384.slice(0, 3).filter((r) => top3Set64.has(r.chunkId)).length;
  const elapsedMs = Number((((typeof performance !== 'undefined' ? performance.now() : Date.now()) - t0)).toFixed(1));

  return {
    dim: 384,
    backend: options?.backend || '384-d Multi-Scale Projection (offline MiniLM comparator)',
    elapsedMs,
    top3Overlap,
    top3Total: Math.min(3, scored.length),
    rows,
  };
}
