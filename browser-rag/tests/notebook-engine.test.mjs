import test from 'node:test';
import assert from 'node:assert/strict';

import {
  CORPUS_COLLECTIONS,
  CORPUS_DISCLAIMER,
  DOCUMENTS,
  EVAL_BENCHMARK,
  PRESET_QUESTIONS,
  STRUCTURED_TABLES,
} from '../notebook-corpus.mjs';
import {
  assemblePromptContext,
  buildVectorIndex,
  chunkDocuments,
  estimateProductionScaling,
  runEvaluationBenchmark,
  runRetrievalPipeline,
  runStructuredTableLookup,
  synthesizeAndVerifyDraft,
} from '../notebook-engine.mjs';

test('notebook-corpus exports 12 multi-domain documents (>=30k chars), 6 tables, 6 presets, and 12 benchmark items cleanly', () => {
  assert.match(CORPUS_DISCLAIMER, /not audited SEC filings/i);
  assert.deepEqual(
    CORPUS_COLLECTIONS.map((c) => c.id),
    ['all', 'financial', 'anyscale', 'hardware'],
  );
  assert.equal(DOCUMENTS.length, 12);
  assert.equal(STRUCTURED_TABLES.length, 6);
  assert.equal(PRESET_QUESTIONS.length, 6);
  assert.equal(EVAL_BENCHMARK.length, 12);

  const totalChars = DOCUMENTS.reduce(
    (sum, d) => sum + d.pages.reduce((pSum, p) => pSum + p.text.length, 0),
    0,
  );
  assert.ok(totalChars >= 30000, `Expected >= 30,000 total corpus chars, got ${totalChars}`);

  const docIds = new Set(DOCUMENTS.map((d) => d.id));
  for (const tbl of STRUCTURED_TABLES) {
    assert.ok(docIds.has(tbl.docId), `Missing table docId ${tbl.docId}`);
    assert.ok(tbl.columns.length >= 3 && tbl.rows.length >= 3);
  }

  // Zero forbidden arrow symbol U+2197 anywhere in corpus data
  const serialized = JSON.stringify({ DOCUMENTS, STRUCTURED_TABLES, PRESET_QUESTIONS, EVAL_BENCHMARK });
  assert.equal(serialized.includes('\u2197'), false);
});

test('chunkDocuments keeps tables atomic under section-table while detecting splits under fixed slicing', () => {
  const fixed = chunkDocuments(DOCUMENTS, { strategy: 'fixed', chunkSize: 360, overlap: 64 });
  const sentence = chunkDocuments(DOCUMENTS, { strategy: 'sentence', chunkSize: 360, overlap: 64 });
  const structured = chunkDocuments(DOCUMENTS, { strategy: 'section-table', chunkSize: 360, overlap: 64 });

  assert.ok(fixed.stats.tableSplitCount > 0, 'Fixed slicing should trigger table splits on multi-line pipe tables');
  assert.equal(structured.stats.tableSplitCount, 0, 'Section/table-aware chunking must keep every table intact');
  assert.ok(structured.stats.tableCount >= 6);
  assert.ok(sentence.chunks.length > 0);

  for (const res of [fixed, sentence, structured]) {
    const binSum = res.histogramBins.reduce((s, b) => s + b.count, 0);
    assert.equal(binSum, res.stats.totalChunks);
    assert.ok(res.stats.minLength > 0 && res.stats.maxLength >= res.stats.minLength);
  }

  // Surrogate-pair safe UTF-16 boundary check
  const surrogateDoc = [{
    id: 'surrogate-doc',
    title: 'Emoji UTF-16 boundary test',
    collection: 'hardware',
    fiscalPeriod: 'Reference',
    docType: 'test',
    pages: [{
      pageNumber: 1,
      label: 'p.1',
      text: `${'A'.repeat(119)}🚀${'B'.repeat(140)}`,
      tables: [],
    }],
  }];
  const sliced = chunkDocuments(surrogateDoc, { strategy: 'fixed', chunkSize: 120, overlap: 20 });
  for (const ch of sliced.chunks) {
    assert.equal(ch.text.includes('\uFFFD'), false);
    // Verify no lone surrogate at start or end of slice
    const first = ch.text.charCodeAt(0);
    const last = ch.text.charCodeAt(ch.text.length - 1);
    assert.equal(first >= 0xdc00 && first <= 0xdfff, false);
    assert.equal(last >= 0xd800 && last <= 0xdbff, false);
  }
});

test('buildVectorIndex produces L2-normalized 64-d Map vectors, dfMap, and 2D PCA coordinates', () => {
  const { chunks } = chunkDocuments(DOCUMENTS, { strategy: 'section-table', chunkSize: 360, overlap: 64 });
  const index = buildVectorIndex(chunks);

  assert.equal(index.dim, 64);
  assert.equal(index.featureNames.length, 64);
  assert.equal(index.chunks.length, chunks.length);
  assert.equal(index.vocabSize, index.dfMap.size);
  assert.ok(index.vocabSize > 500);
  assert.ok(index.avgdl > 10);
  assert.ok(index.vectors instanceof Map);
  assert.equal(index.vectors.size, chunks.length);
  assert.equal(index.pca2d.length, chunks.length);

  for (const ch of chunks) {
    const vec = index.vectors.get(ch.id);
    assert.equal(vec.length, 64);
    const norm = Math.sqrt(vec.reduce((s, v) => s + v * v, 0));
    assert.ok(Math.abs(norm - 1) < 1e-6, `Expected unit L2 norm for ${ch.id}, got ${norm}`);
  }
  for (const pt of index.pca2d) {
    assert.ok(Number.isFinite(pt.x) && Number.isFinite(pt.y));
    assert.ok(pt.chunkId && pt.collection);
  }
});

test('runRetrievalPipeline computes Okapi BM25 term attribution, RRF rank shifts, and metadata filtering', () => {
  const { chunks } = chunkDocuments(DOCUMENTS, { strategy: 'section-table', chunkSize: 360, overlap: 64 });
  const index = buildVectorIndex(chunks);

  // Exact SKU lexical boost beats dense-only on CPO-800G / SKU-OPT-1600
  const skuRes = runRetrievalPipeline(
    index,
    'Which foundry bottlenecks affect CPO-800G and SKU-OPT-1600 optical switch deliveries?',
    { mode: 'hybrid-rerank', topK: 5, queryRewrite: true },
  );
  assert.equal(skuRes.selectedCandidates[0].docId, 'fin-fy2025-ops');
  assert.ok(skuRes.selectedCandidates[0].rankDeltaFromDense >= 0);
  assert.ok(skuRes.expandedTerms.length > 0);
  assert.ok(skuRes.queryPca2d && Number.isFinite(skuRes.queryPca2d.x));

  // Verify exact math terms expected by notebook-app.mjs renderMathProofs (line 803)
  const topMatched = skuRes.selectedCandidates[0].matchedTerms;
  assert.ok(topMatched.length > 0);
  for (const m of topMatched) {
    assert.ok(Number.isFinite(m.tf) && Number.isFinite(m.df) && Number.isFinite(m.idf));
    assert.ok(Number.isFinite(m.tfNorm) && Number.isFinite(m.score));
    assert.ok(Math.abs(m.idf * m.tfNorm - m.score) < 1e-9);
  }

  // Query rewrite disabled keeps rewrittenQuery equal to trimmed original
  const noRewrite = runRetrievalPipeline(index, 'What is dc rev in fy25?', { queryRewrite: false });
  assert.equal(noRewrite.expandedTerms.length, 0);
  assert.equal(noRewrite.rewrittenQuery, 'What is dc rev in fy25?');

  // Period filter isolates Q1 FY2026 chunks strictly
  const q1Only = runRetrievalPipeline(index, 'Data Center Compute revenue', {
    mode: 'hybrid',
    periodFilter: 'Q1 FY2026',
    topK: 5,
  });
  assert.ok(q1Only.filteredCount > 0);
  assert.ok(q1Only.selectedCandidates.every((c) => c.fiscalPeriod === 'Q1 FY2026'));

  // Empty query degrades gracefully without throwing
  const empty = runRetrievalPipeline(index, '   ', { mode: 'dense' });
  assert.deepEqual(empty.selectedCandidates, []);
});

test('assemblePromptContext supports edges-first [E1,E3,E5,E4,E2] ordering and budget truncation', () => {
  const dummyCands = [1, 2, 3, 4, 5].map((i) => ({
    id: `c${i}`,
    chunkId: `c${i}`,
    docId: `doc-${i}`,
    pageNumber: i,
    fiscalPeriod: 'FY2025',
    text: `Evidence snippet ${i} with concrete factual content repeated cleanly for token estimation. `.repeat(4),
  }));

  const edges = assemblePromptContext(dummyCands, 'How is context ordered?', {
    ordering: 'edges-first',
    maxTokens: 1200,
  });
  assert.deepEqual(
    edges.orderedEvidence.map((e) => e.citationId),
    ['E1', 'E3', 'E5', 'E4', 'E2'],
  );
  // Edges have strictly higher attention weights than middle slot E5
  assert.ok(edges.orderedEvidence[0].attentionWeight > edges.orderedEvidence[2].attentionWeight);
  assert.ok(edges.orderedEvidence[4].attentionWeight > edges.orderedEvidence[2].attentionWeight);
  assert.equal(
    edges.tokenBreakdown.system + edges.tokenBreakdown.evidence + edges.tokenBreakdown.question,
    edges.tokenBreakdown.total,
  );

  const scoreDesc = assemblePromptContext(dummyCands, 'How is context ordered?', {
    ordering: 'score-desc',
    maxTokens: 1200,
  });
  assert.deepEqual(
    scoreDesc.orderedEvidence.map((e) => e.citationId),
    ['E1', 'E2', 'E3', 'E4', 'E5'],
  );

  // Tight budget drops lower-priority ranks (#5/#4) before #2
  const tight = assemblePromptContext(dummyCands, 'How is context ordered?', {
    ordering: 'edges-first',
    maxTokens: 320,
  });
  assert.ok(tight.tokenBreakdown.droppedIds.length > 0);
  const keptIds = new Set(tight.orderedEvidence.map((e) => e.citationId));
  assert.ok(keptIds.has('E1'));
  if (tight.orderedEvidence.length >= 2) assert.ok(keptIds.has('E2'));
});

test('runStructuredTableLookup performs deterministic arithmetic and handles Europe without Euro false positive', () => {
  const seg = runStructuredTableLookup(
    STRUCTURED_TABLES,
    'What was Horizon Photonics Data Center Compute revenue and share percentage in FY2025?',
  );
  assert.equal(seg.matched, true);
  assert.equal(seg.tableId, 'tbl-segment-fy2025');
  assert.ok(seg.computedMetrics.some((m) => m.value === '$14,820M'));
  assert.ok(seg.computedMetrics.some((m) => m.value === '75.84%'));
  assert.ok(seg.sqlEquivalent.includes('SELECT'));

  const cash = runStructuredTableLookup(
    STRUCTURED_TABLES,
    'Calculate FY2025 net cash (cash minus long-term debt)',
  );
  assert.equal(cash.matched, true);
  assert.equal(cash.tableId, 'tbl-balance-fy2025');
  assert.ok(cash.computedMetrics.some((m) => m.value === '$7,330M'));

  // Regression guard: "Europe" must never trigger the "euro" currency refusal marker
  const europe = runStructuredTableLookup(
    STRUCTURED_TABLES,
    'How much revenue came from North America vs Europe and Asia-Pacific in FY2025?',
  );
  assert.equal(europe.matched, true);
  assert.equal(europe.tableId, 'tbl-region-fy2025');

  const future = runStructuredTableLookup(
    STRUCTURED_TABLES,
    'What is FY2027 guidance in Japanese Yen?',
  );
  assert.equal(future.matched, false);

  // Supports array-row custom tables produced by notebook-app.mjs parseMarkdownTables
  const customTable = [{
    id: 'custom-t1',
    title: 'Q2 Cloud Segment Mix',
    docId: 'custom-1',
    pageNumber: 1,
    fiscalPeriod: 'Q2 FY2026',
    unit: 'USD millions',
    columns: ['Product', 'Q2 FY2026 ($M)', 'Q2 FY2025 ($M)'],
    rows: [
      ['Optical Switch', '2400', '1600'],
      ['Laser Modules', '600', '400'],
    ],
  }];
  const customLookup = runStructuredTableLookup(customTable, 'Calculate Q2 Optical Switch revenue');
  assert.equal(customLookup.matched, true);
  assert.ok(Array.isArray(customLookup.matchedRows[0]));
});

test('synthesizeAndVerifyDraft emits SUPPORTED citations, PARTIAL period warnings, and strict REFUSE gates', () => {
  const { chunks } = chunkDocuments(DOCUMENTS, { strategy: 'section-table', chunkSize: 360, overlap: 64 });
  const index = buildVectorIndex(chunks);

  // Preset #1 -> SUPPORTED
  const q1 = PRESET_QUESTIONS[0].query;
  const r1 = runRetrievalPipeline(index, q1, { mode: 'hybrid-rerank', periodFilter: 'FY2025' });
  const c1 = assemblePromptContext(r1.selectedCandidates, q1, { ordering: 'edges-first' });
  const t1 = runStructuredTableLookup(STRUCTURED_TABLES, q1);
  const g1 = synthesizeAndVerifyDraft(c1.orderedEvidence, t1, q1, { refusalThreshold: 0.14 });
  assert.equal(g1.status, 'SUPPORTED');
  assert.ok(g1.citations.length >= 1);
  assert.ok(g1.draftText.includes('[E1]'));
  assert.ok(g1.claimChecks.every((ch) => ch.verdict === 'VERIFIED'));

  // Period mismatch -> PARTIAL with periodOk === false
  const mismatchRet = runRetrievalPipeline(index, 'What was revenue in FY2025?', { periodFilter: 'FY2024' });
  const mismatchCtx = assemblePromptContext(mismatchRet.selectedCandidates, 'What was revenue in FY2025?', {});
  const mismatchGen = synthesizeAndVerifyDraft(mismatchCtx.orderedEvidence, null, 'What was revenue in FY2025?', { refusalThreshold: 0.14 });
  assert.equal(mismatchGen.status, 'PARTIAL');
  assert.ok(mismatchGen.claimChecks.some((ch) => ch.periodOk === false));

  // Unanswerable FY2027 / Japanese Yen -> REFUSE
  const q6 = PRESET_QUESTIONS[5].query;
  const r6 = runRetrievalPipeline(index, q6, { mode: 'hybrid-rerank' });
  const c6 = assemblePromptContext(r6.selectedCandidates, q6, {});
  const g6 = synthesizeAndVerifyDraft(c6.orderedEvidence, null, q6, { refusalThreshold: 0.14 });
  assert.equal(g6.status, 'REFUSE');
  assert.deepEqual(g6.citations, []);

  // Off-topic gibberish -> REFUSE
  const gibR = runRetrievalPipeline(index, 'purple elephants playing harpsichord on neptune', { mode: 'hybrid-rerank' });
  const gibC = assemblePromptContext(gibR.selectedCandidates, gibR.originalQuery, {});
  const gibG = synthesizeAndVerifyDraft(gibC.orderedEvidence, null, gibR.originalQuery, { refusalThreshold: 0.14 });
  assert.equal(gibG.status, 'REFUSE');
});

test('runEvaluationBenchmark and estimateProductionScaling respond accurately to pipeline and hardware knobs', () => {
  const bestEval = runEvaluationBenchmark(DOCUMENTS, STRUCTURED_TABLES, EVAL_BENCHMARK, {
    strategy: 'section-table',
    chunkSize: 360,
    overlap: 64,
    mode: 'hybrid-rerank',
    topK: 5,
    ordering: 'edges-first',
    periodFilter: 'FY2025', // Single-period UI filter must not break full-corpus eval sweep
    refusalThreshold: 0.14,
  });
  assert.equal(bestEval.metrics.recallAtK, 1);
  assert.equal(bestEval.metrics.structuredMatch, 1);
  assert.equal(bestEval.metrics.refusalAccuracy, 1);
  assert.ok(bestEval.metrics.mrr >= 0.9);
  assert.deepEqual(bestEval.failureBuckets, {
    A_retrieval_miss: 0,
    B_period_drift: 0,
    C_numeric_error: 0,
    D_refusal_mismatch: 0,
  });
  assert.equal(bestEval.perQuestionResults.length, EVAL_BENCHMARK.length);
  assert.ok(bestEval.perQuestionResults.every((r) => r.passed === true && r.failureBucket === 'none'));

  // Naive baseline exposes numeric/table splits and period drift clearly
  const naiveEval = runEvaluationBenchmark(DOCUMENTS, STRUCTURED_TABLES, EVAL_BENCHMARK, {
    strategy: 'fixed',
    chunkSize: 360,
    overlap: 64,
    mode: 'dense',
    topK: 5,
  });
  assert.ok(naiveEval.failureBuckets.C_numeric_error > 0);
  assert.ok(naiveEval.failureBuckets.B_period_drift >= 1);
  assert.ok(naiveEval.metrics.precisionAtK < bestEval.metrics.precisionAtK);

  // Production scaling math monotonicity
  const baseScale = estimateProductionScaling({ corpusDocs: 5000, qps: 25, prefixCacheHitRate: 0.75, semanticCacheHitRate: 0.2, quantization: 'FP8' });
  const coldScale = estimateProductionScaling({ corpusDocs: 5000, qps: 25, prefixCacheHitRate: 0.0, semanticCacheHitRate: 0.0, quantization: 'BF16' });
  assert.ok(baseScale.optimizedTtftMs < coldScale.optimizedTtftMs);
  assert.ok(baseScale.kvMemorySavingsPct > coldScale.kvMemorySavingsPct);
  assert.equal(typeof baseScale.notes, 'string');
  assert.ok(baseScale.notes.includes('Ray Data'));
});
