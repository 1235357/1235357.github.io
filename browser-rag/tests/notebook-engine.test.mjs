import test from 'node:test';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';

import {
  CORPUS_COLLECTIONS,
  CORPUS_DISCLAIMER,
  DOCUMENTS,
  EVAL_BENCHMARK,
  PRESET_QUESTIONS,
  PROJECT_SOURCE_COLLECTION,
  PROJECT_SOURCE_DOCUMENTS,
  STRUCTURED_TABLES,
} from '../notebook-corpus.mjs';

test('the introductory WeFlow example names a public revision and scope test independently of corpus order', () => {
  const html = readFileSync(new URL('../notebook.html', import.meta.url), 'utf8');
  const intro = html.split('id="nb-first-run-title"')[1].split('</section>')[0];
  const id = intro.match(/id="nb-source-example"[^>]*data-source="([^"]+)"/)?.[1];
  const note = PROJECT_SOURCE_DOCUMENTS.find(item => item.id === id);
  assert.match(note.query, /WeFlow.*revision.*another room/);
  assert.match(intro, /WeFlow.*version.*conversation/);
  assert.doesNotMatch(intro, /fiscal declarations|statement indexing/);
});
import {
  assemblePromptContext,
  buildBm25TermContribData,
  buildCosineHeatbarData,
  buildVectorIndex,
  chunkDocuments,
  compareHighDimProjection,
  computeAttentionUCurve,
  estimateProductionScaling,
  explainCandidateMath,
  generateCodePreview,
  runEvaluationBenchmark,
  runRetrievalPipeline,
  runStructuredTableLookup,
  synthesizeAndVerifyDraft,
  transformQueryPipeline,
} from '../notebook-engine.mjs';

test('notebook-corpus exports 64 multi-domain documents (256 pages, bounded overlap and complete text), 28 tables, 14 presets, and 48 benchmark items cleanly', () => {
  assert.match(CORPUS_DISCLAIMER, /not audited SEC filings/i);
  assert.deepEqual(
    CORPUS_COLLECTIONS.map((c) => c.id),
    ['all', 'financial', 'anyscale', 'systems', 'multimodal', 'hardware', 'policy', 'agent_mcp_ops'],
  );
  assert.equal(DOCUMENTS.length, 64);
  const byCol = {};
  for (const d of DOCUMENTS) byCol[d.collection] = (byCol[d.collection] || 0) + 1;
  assert.deepEqual(byCol, {
    financial: 15,
    anyscale: 10,
    systems: 11,
    multimodal: 6,
    hardware: 6,
    policy: 6,
    agent_mcp_ops: 10,
  });
  assert.equal(STRUCTURED_TABLES.length, 28);
  assert.equal(PRESET_QUESTIONS.length, 14);
  assert.equal(EVAL_BENCHMARK.length, 48);

  const totalPages = DOCUMENTS.reduce((sum, d) => sum + d.pages.length, 0);
  assert.ok(totalPages >= 256, `Expected >= 256 total corpus pages, got ${totalPages}`);

  // Duplicating a long previous sentence used to inflate the chunk count.
  // Prove coverage of all 256 pages at the requested overlap instead.
  for (const strategy of ['section-table', 'sentence']) {
    const { chunks, stats } = chunkDocuments(DOCUMENTS, { strategy, chunkSize: 360, overlap: 64 });
    if (strategy === 'section-table') assert.equal(stats.tableSplitCount, 0);
    assert.equal(stats.totalChunks, chunks.length);
    const pages = new Map();
    for (const c of chunks) {
      const key = c.docId + '@' + c.pageNumber;
      if (!pages.has(key)) pages.set(key, []);
      pages.get(key).push(c);
    }
    assert.equal(pages.size, totalPages);
    for (const d of DOCUMENTS) for (const p of d.pages) {
      let end = 0;
      for (const c of pages.get(d.id + '@' + p.pageNumber)) {
        assert.ok(c.endUtf16 > end && c.endUtf16 <= p.text.length, c.id);
        assert.equal(p.text.slice(end, c.startUtf16).trim(), '', c.id);
        assert.equal(c.rawText, p.text.slice(c.startUtf16, c.endUtf16), c.id);
        assert.equal(Math.max(0, end - c.startUtf16), c.overlapChars, c.id);
        assert.ok(c.overlapChars <= 64, c.id);
        end = c.endUtf16;
      }
      assert.equal(p.text.slice(end).trim(), '', d.id);
    }
  }

  const totalChars = DOCUMENTS.reduce(
    (sum, d) => sum + d.pages.reduce((pSum, p) => pSum + p.text.length, 0),
    0,
  );
  assert.ok(totalChars >= 100000, `Expected >= 100,000 total corpus chars, got ${totalChars}`);

  const docIds = new Set(DOCUMENTS.map((d) => d.id));
  for (const tbl of STRUCTURED_TABLES) {
    assert.ok(docIds.has(tbl.docId), `Missing table docId ${tbl.docId}`);
    // The Zebra audit has two workstreams and the email service has two interfaces.
    const pair = ['tbl-zebra-audit-counts', 'tbl-email-mcp-tools'].includes(tbl.id);
    assert.ok(tbl.columns.length >= 3);
    assert.ok(pair ? tbl.rows.length === 2 : tbl.rows.length >= 3, tbl.id);
    assert.equal(new Set(tbl.rows.map(r => r[tbl.columns[0]])).size, tbl.rows.length);
  }

  // Zero forbidden arrow symbol U+2197 or leaked private strings anywhere in corpus data
  const serialized = JSON.stringify({ DOCUMENTS, STRUCTURED_TABLES, PRESET_QUESTIONS, EVAL_BENCHMARK });
  assert.equal(serialized.includes('\u2197'), false);
  assert.equal(serialized.includes('学习观'), false);
});

test('public project questions retrieve their source-backed summaries outside the fixture benchmark', () => {
  assert.equal(PROJECT_SOURCE_DOCUMENTS.length, 14);
  const ids = new Set(PROJECT_SOURCE_DOCUMENTS.map(doc => doc.id));
  assert.equal(ids.size, PROJECT_SOURCE_DOCUMENTS.length);
  assert.ok(DOCUMENTS.every(doc => !ids.has(doc.id)));
  assert.ok(chunkDocuments().chunks.every(chunk => !ids.has(chunk.docId)));
  const index = buildVectorIndex(chunkDocuments(PROJECT_SOURCE_DOCUMENTS));
  for (const doc of PROJECT_SOURCE_DOCUMENTS) {
    assert.equal(doc.collection, PROJECT_SOURCE_COLLECTION.id);
    assert.equal(new URL(doc.source.url).protocol, 'https:');
    assert.ok(doc.source.section);
    const results = runRetrievalPipeline(index, doc.query, {
      collectionFilter: PROJECT_SOURCE_COLLECTION.id,
      mode: 'hybrid-rerank',
    });
    assert.equal(results.selectedCandidates[0]?.docId, doc.id);
    if (doc.id === 'public-zebra-datawedge-ranking') {
      assert.match(results.selectedCandidates[0].text, /three questions used for tuning/);
      assert.match(results.selectedCandidates[0].text, /2\/3, 2\/3, and 3\/3/);
    }
    const context = assemblePromptContext(results.selectedCandidates, doc.query, {projectSources: true});
    assert.match(context.renderedPrompt, /Match evidence to the named project/);
    assert.doesNotMatch(context.renderedPrompt.split('BEGIN EVIDENCE', 1)[0], /currency units/);
  }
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
  const source = g1.citations.find(c => c.docId === t1.docId && c.pageNumber === t1.pageNumber);
  assert.ok(source && g1.draftText.includes('[' + source.citationId + ']'));
  assert.match(g1.draftText, /Data Center Compute.*11240.*75\.84%/);
  assert.doesNotMatch(g1.draftText, /quarterly|Gross margin rose/i);
  assert.ok(g1.claimChecks.every((ch) => ch.verdict === 'VERIFIED'));

  // Period mismatch -> PARTIAL with periodOk === false
  const mismatchRet = runRetrievalPipeline(index, 'What was revenue in FY2025?', { periodFilter: 'FY2024' });
  const mismatchCtx = assemblePromptContext(mismatchRet.selectedCandidates, 'What was revenue in FY2025?', {});
  const mismatchGen = synthesizeAndVerifyDraft(mismatchCtx.orderedEvidence, null, 'What was revenue in FY2025?', { refusalThreshold: 0.14 });
  assert.equal(mismatchGen.status, 'PARTIAL');
  assert.ok(mismatchGen.claimChecks.some((ch) => ch.periodOk === false));

  // Unanswerable FY2027 / Japanese Yen -> REFUSE
  const refusePreset = PRESET_QUESTIONS.find((p) => p.id === 'preset-unanswerable-refuse');
  assert.ok(refusePreset, 'Missing preset-unanswerable-refuse preset');
  const q6 = refusePreset.query;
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
  assert.ok(bestEval.metrics.f1AtK >= 0.7 && bestEval.metrics.map >= 0.8);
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

test('Phase 6 glass-box APIs: transformQueryPipeline, explainCandidateMath, computeAttentionUCurve, generateCodePreview & extended tables', () => {
  const { chunks } = chunkDocuments(DOCUMENTS, { strategy: 'section-table', chunkSize: 360, overlap: 64 });
  const index = buildVectorIndex(chunks);

  // 1. transformQueryPipeline + HyDE + Multi-Query
  const qt = transformQueryPipeline('What is dc rev in fy25 and TTFT under Ray?', {
    rewrite: true,
    hyde: true,
    multiQuery: true,
    periodFilter: 'FY2025',
  });
  assert.equal(qt.detectedPeriod, 'FY2025');
  assert.ok(qt.expandedTerms.length >= 2);
  assert.equal(qt.expandedQueries.length, 3);
  assert.ok(typeof qt.hydeHypothesis === 'string' && qt.hydeHypothesis.length > 30);
  assert.equal(qt.activeFilters.fiscalPeriod, 'FY2025');

  const hydeRet = runRetrievalPipeline(index, 'What bottlenecks affect CPO-800G?', {
    mode: 'hybrid-rerank',
    hyde: true,
    multiQuery: true,
    topK: 5,
  });
  assert.equal(hydeRet.queryTransform.expandedQueries.length, 3);
  assert.ok(hydeRet.selectedCandidates.length >= 3);

  // 2. explainCandidateMath
  const cand = hydeRet.selectedCandidates[0];
  const math = explainCandidateMath(
    cand,
    hydeRet.queryTokens.map((t) => t.term),
    index.chunks.length,
    index.avgdl,
    {
      queryVector: hydeRet.queryVector,
      candidateVector: cand.vector,
      featureNames: hydeRet.featureNames,
    },
  );
  assert.equal(math.chunkId, cand.id);
  assert.ok(math.bm25Terms.length > 0);
  assert.ok(math.bm25Terms.every((t) => Number.isFinite(t.bm25Contrib) && Number.isFinite(t.normFactor)));
  assert.ok(math.denseTopDims.length > 0);
  assert.match(math.rrfEquation, /1\s*\/\s*\(60\s*\+/);

  // 3. computeAttentionUCurve compares Edges-First vs Score-Desc
  const dummyCands = [1, 2, 3, 4, 5].map((i) => ({
    id: `c${i}`,
    docId: `doc-${i}`,
    fiscalPeriod: 'FY2025',
    text: `Concrete evidence slot ${i} detailing Data Center Compute margin and throughput numbers. `.repeat(3),
  }));
  const edgesCtx = assemblePromptContext(dummyCands, 'Summarize slot ordering', { ordering: 'edges-first', maxTokens: 1200 });
  const descCtx = assemblePromptContext(dummyCands, 'Summarize slot ordering', { ordering: 'score-desc', maxTokens: 1200 });
  assert.ok(edgesCtx.uCurve && Array.isArray(edgesCtx.uCurve.slots));
  const manualCurve = computeAttentionUCurve(edgesCtx.orderedEvidence);
  assert.equal(manualCurve.slots.length, 5);
  assert.ok(edgesCtx.uCurve.lostInMiddleRiskScore <= descCtx.uCurve.lostInMiddleRiskScore);

  // 4. generateCodePreview covers cells 1..8 cleanly
  for (let cell = 1; cell <= 8; cell++) {
    const preview = generateCodePreview(cell, {
      strategy: 'section-table',
      chunkSize: 420,
      overlap: 80,
      mode: 'hybrid-rerank',
      topK: 6,
      k1: 1.7,
      b: 0.75,
      rrfK: 45,
      hyde: true,
      multiQuery: true,
    });
    assert.ok(preview.title && preview.pythonCode.length > 40 && preview.jsCode.length > 40);
  }

  // 5. All 10 structured tables route deterministically
  const debt = runStructuredTableLookup(STRUCTURED_TABLES, 'Break down Senior Notes Series A, Series B, and Cleanroom Term Facility principal and maturity.');
  assert.equal(debt.matched, true);
  assert.equal(debt.tableId, 'tbl-debt-schedule');

  const quant = runStructuredTableLookup(STRUCTURED_TABLES, 'Compare BF16, FP8 E4M3, and INT4 AWQ weight VRAM footprints.');
  assert.equal(quant.matched, true);
  assert.equal(quant.tableId, 'tbl-quant-matrix');

  const sla = runStructuredTableLookup(STRUCTURED_TABLES, 'What webhook cache purge SLA ceiling and PII NER masking coverage policy apply?');
  assert.equal(sla.matched, true);
  assert.equal(sla.tableId, 'tbl-sla-policy');

  const capex = runStructuredTableLookup(STRUCTURED_TABLES, 'Break down FY2025 capital expenditure across Optical Lithography Testers and Cleanroom Optical Benches.');
  assert.equal(capex.matched, true);
  assert.equal(capex.tableId, 'tbl-capex-fy2025');
  assert.ok(capex.computedMetrics.some((m) => m.value === '$740M'));

  const net = runStructuredTableLookup(STRUCTURED_TABLES, 'Compare 400G QSFP-DD, CPO-800G Leaf-Spine, and SKU-OPT-1600 RoCEv2 tail latency.');
  assert.equal(net.matched, true);
  assert.equal(net.tableId, 'tbl-network-bench');

  // 6. Step-by-step inline math chart data helpers
  const cosHeatbar = buildCosineHeatbarData(hydeRet.queryVector, hydeRet.selectedCandidates, index, 8);
  assert.equal(cosHeatbar.dims.length, 8);
  assert.equal(cosHeatbar.candidates.length, hydeRet.selectedCandidates.length);
  for (const row of cosHeatbar.candidates) {
    assert.equal(row.cells.length, 8);
    assert.ok(Number.isFinite(row.denseCosine));
  }

  const bm25Matrix = buildBm25TermContribData(
    hydeRet.selectedCandidates,
    hydeRet.queryTokens,
    index.chunks.length,
    index.avgdl,
    7,
  );
  assert.ok(bm25Matrix.terms.length >= 1 && bm25Matrix.terms.length <= 7);
  assert.equal(bm25Matrix.candidates.length, hydeRet.selectedCandidates.length);
  assert.ok(bm25Matrix.candidates[0].bm25Total >= 0);

  // 7. Phase 9 + WS-P2 telemetry: contextualHeaders toggle & non-truncation, df=0 OOV/stopword classification, 384-d high-dim comparator, and extended 64-doc tables
  const rawChunks = chunkDocuments(DOCUMENTS.slice(0, 6), { strategy: 'section-table', chunkSize: 360, overlap: 64, contextualHeaders: false });
  const ctxChunks = chunkDocuments(DOCUMENTS.slice(0, 6), { strategy: 'section-table', chunkSize: 360, overlap: 64, contextualHeaders: true });
  assert.equal(ctxChunks.chunks.length, rawChunks.chunks.length);
  assert.equal(rawChunks.chunks[0].contextualized, false);
  assert.equal(rawChunks.chunks[0].contextHeader, null);
  assert.equal(ctxChunks.chunks[0].contextualized, true);
  assert.ok(ctxChunks.chunks[0].contextHeader && ctxChunks.chunks[0].rawText === rawChunks.chunks[0].text);
  assert.equal(ctxChunks.chunks[0].startUtf16, rawChunks.chunks[0].startUtf16);
  assert.equal(ctxChunks.chunks[0].endUtf16, rawChunks.chunks[0].endUtf16);

  // Stage 03 df=0 OOV and stopword classification must never assign fake high IDF
  const oovRet = runRetrievalPipeline(index, 'What was revenue for zxqvnonexistenttoken in FY2025?', {
    mode: 'hybrid-rerank',
    queryRewrite: false,
  });
  const tokByTerm = Object.fromEntries(oovRet.queryTokens.map((t) => [t.term, t]));
  assert.equal(tokByTerm.what.status, 'stopword');
  assert.equal(tokByTerm.what.idf, 0);
  assert.equal(tokByTerm.zxqvnonexistenttoken.status, 'oov');
  assert.equal(tokByTerm.zxqvnonexistenttoken.df, 0);
  assert.equal(tokByTerm.zxqvnonexistenttoken.idf, 0);
  assert.equal(tokByTerm.revenue.status, 'matched');
  assert.ok(tokByTerm.revenue.df > 0 && tokByTerm.revenue.idf > 0);

  // 384-d High-Dim comparator returns bounded overlap & per-rank delta
  const cmp384 = compareHighDimProjection(index, hydeRet, 'What bottlenecks affect CPO-800G?');
  assert.equal(cmp384.dim, 384);
  assert.ok(cmp384.rows.length > 0);
  assert.ok(cmp384.top3Overlap >= 0 && cmp384.top3Overlap <= cmp384.top3Total);
  assert.ok(cmp384.rows.every((r) => Number.isFinite(r.score384) && Number.isInteger(r.rank384)));

  assert.ok(index.pcaVariance && Number.isFinite(index.pcaVariance.pc1Pct) && index.pcaVariance.totalExplainedPct > 0);
  assert.ok(hydeRet.transformShift && Number.isFinite(hydeRet.transformShift.baselineCosine) && Number.isFinite(hydeRet.transformShift.hydeCosine));
  assert.ok(edgesCtx.prefixCacheStats && edgesCtx.prefixCacheStats.prefixTokens > 0 && edgesCtx.prefixCacheStats.prefixReuseRatioPct > 0);

  const gEdges = synthesizeAndVerifyDraft(edgesCtx.orderedEvidence, null, 'Summarize slot ordering', { refusalThreshold: 0.05 });
  const gDesc = synthesizeAndVerifyDraft(descCtx.orderedEvidence, null, 'Summarize slot ordering', { refusalThreshold: 0.05 });
  assert.ok(gEdges.attentionAudit && gDesc.attentionAudit);
  assert.ok(gEdges.attentionAudit.lostInMiddleRiskScore <= gDesc.attentionAudit.lostInMiddleRiskScore);

  const wf = runStructuredTableLookup(STRUCTURED_TABLES, 'Compare Allowed Domains and Allowed MCP Tools across client, welcoming, sales, and dev in WeFlow-Harness.');
  assert.equal(wf.matched, true);
  assert.equal(wf.tableId, 'tbl-weflow-rbac-tiers');
  assert.ok(wf.computedMetrics.length >= 2 && !wf.computedMetrics.some((m) => /YoY/i.test(m.label)));

  const osef = runStructuredTableLookup(STRUCTURED_TABLES, 'Compare Baseline Joint (%) and OSEF Fusion (%) for CrossTask and the original-endpoints check.');
  assert.equal(osef.matched, true);
  assert.equal(osef.tableId, 'tbl-osef-dev-metrics');
  const osefResults = osef.matchedRows.map((row) => [
    row['Matched Evaluation Split'], row['Baseline Joint (%)'], row['OSEF Fusion (%)'], row['Delta (pp)'],
  ]);
  assert.deepEqual(osefResults, [
    ['CrossTask 3-action (locator + window planner)', 24.62, 27.25, '+2.63 pp'],
    ['NIV 3-action (original endpoints)', 19.42, 16.32, '-3.10 pp'],
  ]);
  assert.deepEqual(osef.computedMetrics.map((metric) => metric.value), ['+2.63 pp', '-3.10 pp']);
  assert.ok(osef.computedMetrics.every((metric) => metric.formula.includes('before rounding')));
  const niv = runStructuredTableLookup(STRUCTURED_TABLES, 'Compare joint success for NIV.');
  assert.ok(niv.computedMetrics.some((metric) => metric.label.includes('NIV 4-action') && metric.value === '+2.78 pp'));

  const oob = runStructuredTableLookup(STRUCTURED_TABLES, 'Compare Gate 1 Deterministic Draft Render, Gate 2 Out-of-Band Human Sign-Off, and Gate 3 Pre-Send Digest Re-Hash.');
  assert.equal(oob.matched, true);
  assert.equal(oob.tableId, 'tbl-oob-approval-gates');

  const emailMcp = runStructuredTableLookup(STRUCTURED_TABLES, 'Compare Exposed Tools and Auth Boundary across Local Stdio CLI Server and Cloud Streamable HTTP MCP in Universal Email MCP.');
  assert.equal(emailMcp.matched, true);
  assert.equal(emailMcp.tableId, 'tbl-email-mcp-tools');
});

test('a fiscal year selects its own column, including short years and reordered input', () => {
  const segment = STRUCTURED_TABLES.find(t => t.id === 'tbl-segment-fy2025');
  const [label, current, previous] = segment.columns;
  const alt = { ...segment, columns: [label, previous, current] };
  for (const table of [segment, alt]) {
    for (const year of ['FY2024', 'FY 2024', 'FY24', '2024']) {
      const q = PRESET_QUESTIONS[0].query.replace('FY2025', year);
      const result = runStructuredTableLookup([table], q);
      assert.equal(result.fiscalPeriod, 'FY2024');
      assert.deepEqual(result.matchedRows.map(row => row[previous]), [6530, 1810, 1070]);
      assert.deepEqual(result.computedMetrics.map(m => m.value), ['$9,410M', '69.39%']);
      assert.equal(result.matchedRows[0][current], undefined);
      assert.equal(result.matchedRows[0]['Revenue Share %'], undefined);
      assert.match(result.sqlEquivalent, /FY2024 \(\$M\)/);
      assert.doesNotMatch(result.sqlEquivalent, /WHERE|FY2025/);
    }
    assert.equal(runStructuredTableLookup([table], PRESET_QUESTIONS[0].query).computedMetrics[1].value, '75.84%');
  }
  const missing = { ...segment, rows: segment.rows.map((row, i) => i === 2 ? { ...row, [current]: null } : row) };
  assert.equal(runStructuredTableLookup([missing], PRESET_QUESTIONS[0].query).matched, false);
  const cost = runStructuredTableLookup(STRUCTURED_TABLES, 'Cost of revenue in FY24?');
  assert.deepEqual(cost.computedMetrics.map(m => m.value), ['3090']);
});

test('the requested column and the retrieved document period have separate checks', () => {
  const index = buildVectorIndex(chunkDocuments(DOCUMENTS));
  for (const y of ['FY2024', 'FY24', 'FY2023', 'Q4 FY2024', 'FY2025 and FY2023']) {
    const q = PRESET_QUESTIONS[0].query.replace('FY2025', y);
    const sr = runStructuredTableLookup(STRUCTURED_TABLES, q);
    const hits = runRetrievalPipeline(index, q, { topK: 2, periodFilter: 'FY2025' });
    const context = assemblePromptContext(hits.selectedCandidates, q);
    const draft = synthesizeAndVerifyDraft(context.orderedEvidence, sr, q);
    assert.doesNotMatch(draft.draftText, /75\.84%/);
    if (['FY24', 'FY2024'].includes(y)) {
      assert.equal(draft.status, 'PARTIAL');
      assert.match(draft.draftText, /69\.39%/);
      assert.equal(draft.claimChecks.at(-1).periodOk, true);
      assert.ok(draft.claimChecks.some(c => !c.periodOk));
    } else {
      assert.equal(sr.matched, false);
      assert.equal(draft.status, 'REFUSE');
    }
  }
  const q1 = runStructuredTableLookup(STRUCTURED_TABLES, PRESET_QUESTIONS[0].query.replace('FY2025', 'Q1 FY2025'));
  assert.equal(q1.fiscalPeriod, 'Q1 FY2025');
  assert.equal(q1.computedMetrics[0].value, '$3,180M');
});
