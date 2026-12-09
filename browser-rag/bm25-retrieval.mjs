// Pure-JS Okapi BM25 lexical retrieval and Reciprocal Rank Fusion (RRF).
// Explicit opt-in lexical path: never used as a silent fallback for dense WebGPU.

export const BM25_ALGORITHM_ID = 'okapi-bm25-v1';
export const RRF_ALGORITHM_ID = 'reciprocal-rank-fusion-v1';
export const DEFAULT_BM25_K1 = 1.5;
export const DEFAULT_BM25_B = 0.75;
export const DEFAULT_RRF_K = 60;

export class Bm25RetrievalError extends Error {
  constructor(code, message) {
    super(message || code);
    this.name = 'Bm25RetrievalError';
    this.code = code;
  }
}

const SHA256_RE = /^[0-9a-f]{64}$/;

const deepFreeze = (value) => {
  if (value === null || typeof value !== 'object' || Object.isFrozen(value)) {
    return value;
  }
  if (Array.isArray(value)) {
    for (const item of value) deepFreeze(item);
  } else {
    for (const val of Object.values(value)) deepFreeze(val);
  }
  return Object.freeze(value);
};

export function tokenizeLexical(text) {
  if (typeof text !== 'string') {
    throw new Bm25RetrievalError('INVALID_TEXT', 'Lexical tokenization expects a string.');
  }
  // Remove digit-grouping commas inside numbers ($14,820 -> $14820) so comma-formatted
  // and plain numeric queries share the exact lexical token while preserving words.
  const normalized = text.toLowerCase().replace(/(?<=\d),(?=\d{3}\b)/g, '');
  const tokens = normalized.match(/[\p{L}\p{N}]+/gu) ?? [];
  return Object.freeze(tokens);
}

function validateChunkArtifact(chunkArtifact) {
  if (
    !chunkArtifact ||
    typeof chunkArtifact !== 'object' ||
    !Array.isArray(chunkArtifact.chunks) ||
    chunkArtifact.chunks.length === 0
  ) {
    throw new Bm25RetrievalError('INVALID_CHUNKS', 'A non-empty chunk artifact is required for BM25 ranking.');
  }
  const sourceSha256 = chunkArtifact.source?.sha256 ?? null;
  if (sourceSha256 !== null && (typeof sourceSha256 !== 'string' || !SHA256_RE.test(sourceSha256))) {
    throw new Bm25RetrievalError('INVALID_CHUNKS', 'Chunk artifact source.sha256 is malformed.');
  }
  for (let i = 0; i < chunkArtifact.chunks.length; i++) {
    const ch = chunkArtifact.chunks[i];
    if (!ch || typeof ch.id !== 'string' || !ch.id || typeof ch.text !== 'string') {
      throw new Bm25RetrievalError('INVALID_CHUNKS', `Chunk at ordinal ${i} is missing valid id or text.`);
    }
    if (!Number.isInteger(ch.physicalPageNumber) || ch.physicalPageNumber < 1) {
      throw new Bm25RetrievalError('INVALID_CHUNKS', `Chunk "${ch.id}" has an invalid physicalPageNumber.`);
    }
  }
  return sourceSha256;
}

export function rankBm25Candidates(chunkArtifact, queryText, options = {}) {
  const sourceSha256 = validateChunkArtifact(chunkArtifact);
  if (typeof queryText !== 'string' || queryText.trim().length === 0) {
    throw new Bm25RetrievalError('INVALID_QUERY', 'Enter a non-empty question for BM25 ranking.');
  }
  if (!options || typeof options !== 'object' || Array.isArray(options)) {
    throw new Bm25RetrievalError('INVALID_OPTIONS', 'BM25 options must be a plain object.');
  }

  const topK = options.topK === undefined ? 5 : options.topK;
  const k1 = options.k1 === undefined ? DEFAULT_BM25_K1 : options.k1;
  const b = options.b === undefined ? DEFAULT_BM25_B : options.b;

  if (!Number.isInteger(topK) || topK < 1) {
    throw new Bm25RetrievalError('INVALID_OPTIONS', 'topK must be an integer >= 1.');
  }
  if (typeof k1 !== 'number' || !Number.isFinite(k1) || k1 < 0) {
    throw new Bm25RetrievalError('INVALID_OPTIONS', 'BM25 k1 must be a finite number >= 0.');
  }
  if (typeof b !== 'number' || !Number.isFinite(b) || b < 0 || b > 1) {
    throw new Bm25RetrievalError('INVALID_OPTIONS', 'BM25 b must be a finite number in [0, 1].');
  }

  const rawQueryTokens = tokenizeLexical(queryText);
  if (rawQueryTokens.length === 0) {
    throw new Bm25RetrievalError('EMPTY_QUERY_TOKENS', 'Question contains no searchable alphanumeric tokens.');
  }

  // Deduplicate query terms preserving first occurrence order.
  const queryTerms = [];
  const seenQueryTerms = new Set();
  for (const term of rawQueryTokens) {
    if (!seenQueryTerms.has(term)) {
      seenQueryTerms.add(term);
      queryTerms.push(term);
    }
  }

  const chunks = chunkArtifact.chunks;
  const N = chunks.length;
  const tokenizedDocs = new Array(N);
  let totalLength = 0;

  for (let i = 0; i < N; i++) {
    const tokens = tokenizeLexical(chunks[i].text);
    const tfMap = new Map();
    for (const tok of tokens) {
      tfMap.set(tok, (tfMap.get(tok) ?? 0) + 1);
    }
    tokenizedDocs[i] = { length: tokens.length, tfMap };
    totalLength += tokens.length;
  }

  const avgdl = totalLength > 0 ? totalLength / N : 1;

  // Compute document frequency and non-negative Lucene/Robertson-Sparck Jones IDF per query term.
  const termStats = queryTerms.map((term) => {
    let df = 0;
    for (let i = 0; i < N; i++) {
      if (tokenizedDocs[i].tfMap.has(term)) {
        df++;
      }
    }
    const idf = Math.log(1 + (N - df + 0.5) / (df + 0.5));
    return { term, df, idf };
  });

  const scored = chunks.map((chunk, ordinal) => {
    const doc = tokenizedDocs[ordinal];
    const dl = doc.length;
    const normFactor = 1 - b + b * (dl / avgdl);
    let score = 0;
    const matchedTerms = [];

    for (const { term, df, idf } of termStats) {
      const tf = doc.tfMap.get(term) ?? 0;
      if (tf === 0) continue;
      const denom = tf + k1 * normFactor;
      const termScore = denom > 0 ? idf * ((tf * (k1 + 1)) / denom) : 0;
      score += termScore;
      matchedTerms.push({
        term,
        tf,
        df,
        idf,
        docLength: dl,
        normFactor,
        termScore,
      });
    }

    return {
      rank: 0, // populated after sorting
      chunkId: chunk.id,
      ordinal,
      physicalPageNumber: chunk.physicalPageNumber,
      pageLabel: chunk.pageLabel ?? null,
      startUtf16: chunk.startUtf16 ?? null,
      endUtf16: chunk.endUtf16 ?? null,
      docLength: dl,
      score,
      matchedTerms,
      text: chunk.text,
    };
  });

  scored.sort((a, c) => (c.score !== a.score ? c.score - a.score : a.ordinal - c.ordinal));
  for (let i = 0; i < scored.length; i++) {
    scored[i].rank = i + 1;
  }

  const nonzero = scored.filter((item) => item.score > 0);
  const candidates = nonzero.slice(0, topK);

  return deepFreeze({
    schemaVersion: 1,
    status: 'lexical-candidates-only',
    algorithmId: BM25_ALGORITHM_ID,
    scoreSemantic: 'lexical-bm25-not-dense-cosine-or-probability',
    sourceSha256,
    queryText,
    queryTerms,
    termDocumentFrequencies: termStats,
    parameters: {
      k1,
      b,
      requestedTopK: topK,
      documentCount: N,
      averageDocumentLength: avgdl,
    },
    matchedChunkCount: nonzero.length,
    returnedCount: candidates.length,
    candidates,
    ranked: scored,
  });
}

export function computeReciprocalRankFusion(bm25Result, denseResult, kOrOptions = DEFAULT_RRF_K) {
  if (!bm25Result || typeof bm25Result !== 'object' || !Array.isArray(bm25Result.candidates)) {
    throw new Bm25RetrievalError('INVALID_RRF_INPUT', 'bm25Result with a candidates array is required for RRF.');
  }
  if (!denseResult || typeof denseResult !== 'object' || !Array.isArray(denseResult.candidates)) {
    throw new Bm25RetrievalError('INVALID_RRF_INPUT', 'denseResult with a candidates array is required for RRF.');
  }

  let k = DEFAULT_RRF_K;
  let topK = null;
  if (typeof kOrOptions === 'number') {
    k = kOrOptions;
  } else if (kOrOptions && typeof kOrOptions === 'object' && !Array.isArray(kOrOptions)) {
    if (kOrOptions.k !== undefined) k = kOrOptions.k;
    if (kOrOptions.topK !== undefined) topK = kOrOptions.topK;
  } else {
    throw new Bm25RetrievalError('INVALID_OPTIONS', 'RRF k must be a finite number > 0 or options object.');
  }

  if (typeof k !== 'number' || !Number.isFinite(k) || k <= 0) {
    throw new Bm25RetrievalError('INVALID_OPTIONS', 'RRF constant k must be a finite number > 0.');
  }
  if (topK !== null && (!Number.isInteger(topK) || topK < 1)) {
    throw new Bm25RetrievalError('INVALID_OPTIONS', 'RRF topK must be an integer >= 1.');
  }

  const bm25Sha = bm25Result.sourceSha256 ?? null;
  const denseSha = denseResult.sourceSha256 ?? null;
  if (bm25Sha && denseSha && bm25Sha !== denseSha) {
    throw new Bm25RetrievalError(
      'INCOMPATIBLE_SOURCES',
      'Cannot fuse BM25 and dense candidates derived from different PDF SHA-256 hashes.',
    );
  }
  const sourceSha256 = bm25Sha ?? denseSha ?? null;

  const byId = new Map();
  const seenBm25 = new Set();
  bm25Result.candidates.forEach((cand, idx) => {
    if (!cand || typeof cand.chunkId !== 'string' || !cand.chunkId) {
      throw new Bm25RetrievalError('INVALID_RRF_INPUT', `Invalid BM25 candidate at index ${idx}.`);
    }
    if (seenBm25.has(cand.chunkId)) {
      throw new Bm25RetrievalError('DUPLICATE_CHUNK_ID', `Duplicate chunkId "${cand.chunkId}" in BM25 candidates.`);
    }
    seenBm25.add(cand.chunkId);
    const rank = idx + 1;
    byId.set(cand.chunkId, {
      chunkId: cand.chunkId,
      ordinal: Number.isInteger(cand.ordinal) ? cand.ordinal : null,
      physicalPageNumber: Number.isInteger(cand.physicalPageNumber) ? cand.physicalPageNumber : null,
      bm25Rank: rank,
      bm25Score: typeof cand.score === 'number' ? cand.score : null,
      matchedTerms: Array.isArray(cand.matchedTerms) ? cand.matchedTerms.map((m) => m.term) : [],
      denseRank: null,
      denseScore: null,
    });
  });

  const seenDense = new Set();
  denseResult.candidates.forEach((cand, idx) => {
    if (!cand || typeof cand.chunkId !== 'string' || !cand.chunkId) {
      throw new Bm25RetrievalError('INVALID_RRF_INPUT', `Invalid dense candidate at index ${idx}.`);
    }
    if (seenDense.has(cand.chunkId)) {
      throw new Bm25RetrievalError('DUPLICATE_CHUNK_ID', `Duplicate chunkId "${cand.chunkId}" in dense candidates.`);
    }
    seenDense.add(cand.chunkId);
    const rank = idx + 1;
    const existing = byId.get(cand.chunkId);
    if (existing) {
      existing.denseRank = rank;
      existing.denseScore = typeof cand.score === 'number' ? cand.score : null;
      if (existing.ordinal === null && Number.isInteger(cand.ordinal)) existing.ordinal = cand.ordinal;
    } else {
      byId.set(cand.chunkId, {
        chunkId: cand.chunkId,
        ordinal: Number.isInteger(cand.ordinal) ? cand.ordinal : null,
        physicalPageNumber: null,
        bm25Rank: null,
        bm25Score: null,
        matchedTerms: [],
        denseRank: rank,
        denseScore: typeof cand.score === 'number' ? cand.score : null,
      });
    }
  });

  const fused = Array.from(byId.values()).map((entry) => {
    const bm25Term = entry.bm25Rank !== null ? 1 / (k + entry.bm25Rank) : 0;
    const denseTerm = entry.denseRank !== null ? 1 / (k + entry.denseRank) : 0;
    const rrfScore = bm25Term + denseTerm;
    const formulaParts = [];
    if (entry.bm25Rank !== null) formulaParts.push(`1/(${k}+${entry.bm25Rank})`);
    if (entry.denseRank !== null) formulaParts.push(`1/(${k}+${entry.denseRank})`);
    return {
      rrfRank: 0,
      chunkId: entry.chunkId,
      ordinal: entry.ordinal,
      physicalPageNumber: entry.physicalPageNumber,
      bm25Rank: entry.bm25Rank,
      bm25Score: entry.bm25Score,
      denseRank: entry.denseRank,
      denseScore: entry.denseScore,
      rrfScore,
      inBothLists: entry.bm25Rank !== null && entry.denseRank !== null,
      matchedTerms: entry.matchedTerms,
      formulaBreakdown: formulaParts.join(' + '),
    };
  });

  fused.sort((a, b) => {
    if (b.rrfScore !== a.rrfScore) return b.rrfScore - a.rrfScore;
    return a.chunkId < b.chunkId ? -1 : a.chunkId > b.chunkId ? 1 : 0;
  });

  const limited = topK === null ? fused : fused.slice(0, topK);
  for (let i = 0; i < limited.length; i++) {
    limited[i].rrfRank = i + 1;
  }

  return deepFreeze({
    schemaVersion: 1,
    algorithmId: RRF_ALGORITHM_ID,
    scoreSemantic: 'rrf-rank-sum-not-cosine-not-0.78-threshold',
    k,
    sourceSha256,
    bm25Count: bm25Result.candidates.length,
    denseCount: denseResult.candidates.length,
    returnedCount: limited.length,
    results: limited,
  });
}
