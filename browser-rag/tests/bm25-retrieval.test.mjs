import test from 'node:test';
import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
import * as pdfjs from '../node_modules/pdfjs-dist/legacy/build/pdf.mjs';
import { extractPdf } from '../pdf-source.mjs';
import { chunkSource } from '../chunking.mjs';
import { createSampleFinancialPdfFile } from '../sample-financial-pdf.mjs';
import {
  BM25_ALGORITHM_ID,
  Bm25RetrievalError,
  DEFAULT_BM25_B,
  DEFAULT_BM25_K1,
  DEFAULT_RRF_K,
  computeReciprocalRankFusion,
  rankBm25Candidates,
  tokenizeLexical,
} from '../bm25-retrieval.mjs';

const pdfHooks = registerHooks({
  resolve(specifier, context, next) {
    if (context.parentURL?.endsWith('/pdf-app.mjs') && specifier === './vendor/build/pdf.mjs') {
      return { url: 'data:text/javascript,export const version="6.4.299";', shortCircuit: true };
    }
    return next(specifier, context);
  },
});
const { mountPdfApp } = await import('../pdf-app.mjs');
pdfHooks.deregister();

const SHA = 'b'.repeat(64);
const ALT_SHA = 'c'.repeat(64);

function makeChunkArtifact(texts) {
  return {
    schemaVersion: 1,
    source: { sha256: SHA, fileName: 'synthetic.pdf' },
    chunks: texts.map((text, idx) => ({
      id: `${SHA}/pdfjs-6.4.299/text-items-v1/page-parser-order-v1/m512/o64/p${idx + 1}/u16-0-${text.length}`,
      physicalPageNumber: idx + 1,
      pageLabel: String(idx + 1),
      startUtf16: 0,
      endUtf16: text.length,
      text,
    })),
  };
}

test('tokenizeLexical normalizes case, strips digit commas, and handles non-strings loudly', () => {
  assert.deepEqual(
    [...tokenizeLexical('Consolidated FY2025 revenue was $14,820 million (Co-Packaged)!')],
    ['consolidated', 'fy2025', 'revenue', 'was', '14820', 'million', 'co', 'packaged'],
  );
  assert.deepEqual([...tokenizeLexical('--- ...')], []);
  assert.throws(() => tokenizeLexical(null), (err) => err instanceof Bm25RetrievalError && err.code === 'INVALID_TEXT');
});

test('rankBm25Candidates computes exact Okapi BM25 attribution with k1=1.5 and b=0.75', () => {
  const artifact = makeChunkArtifact([
    'net income rose cleanly in fy2025',
    'net income net income margin operating',
    'customer concentration risk hyperscale buyers',
  ]);
  const res = rankBm25Candidates(artifact, 'net income', { topK: 3 });

  assert.equal(res.algorithmId, BM25_ALGORITHM_ID);
  assert.equal(res.parameters.k1, DEFAULT_BM25_K1);
  assert.equal(res.parameters.b, DEFAULT_BM25_B);
  assert.equal(res.parameters.documentCount, 3);
  assert.equal(res.matchedChunkCount, 2);
  assert.equal(res.returnedCount, 2);
  assert.equal(res.candidates.length, 2);

  // Verify exact Okapi math for doc 1 ('net' tf=2, 'income' tf=2, dl=6, avgdl=(6+6+5)/3=17/3)
  const N = 3;
  const avgdl = 17 / 3;
  const normDoc2 = 1 - 0.75 + 0.75 * (6 / avgdl);
  const idf = Math.log(1 + (N - 2 + 0.5) / (2 + 0.5));
  const termScore = idf * ((2 * 2.5) / (2 + 1.5 * normDoc2));
  const expectedTop = termScore * 2;
  assert.equal(res.candidates[0].ordinal, 1);
  assert.ok(Math.abs(res.candidates[0].score - expectedTop) < 1e-12);
  assert.equal(res.candidates[0].matchedTerms.length, 2);
  assert.equal(res.candidates[0].matchedTerms[0].tf, 2);
  assert.ok(res.candidates[1].score < res.candidates[0].score);
  assert.equal(res.ranked[2].score, 0);
  assert.throws(() => {
    res.candidates[0].score = 999;
  }, TypeError);
});

test('rankBm25Candidates breaks ties deterministically by ordinal and excludes 0-score chunks from candidates', () => {
  const artifact = makeChunkArtifact(['alpha beta', 'gamma delta', 'alpha beta']);
  const res = rankBm25Candidates(artifact, 'alpha', { topK: 5 });
  assert.equal(res.candidates.length, 2);
  assert.equal(res.candidates[0].ordinal, 0);
  assert.equal(res.candidates[1].ordinal, 2);
  assert.equal(res.candidates[0].score, res.candidates[1].score);

  const zeroMatch = rankBm25Candidates(artifact, 'unseen_token', { topK: 3 });
  assert.equal(zeroMatch.matchedChunkCount, 0);
  assert.equal(zeroMatch.returnedCount, 0);
  assert.deepEqual(zeroMatch.candidates, []);
  assert.equal(zeroMatch.ranked.length, 3);
});

test('rankBm25Candidates validates inputs and rejects malformed options or queries loudly', () => {
  const artifact = makeChunkArtifact(['alpha beta']);
  assert.throws(() => rankBm25Candidates({ chunks: [] }, 'alpha'), (e) => e.code === 'INVALID_CHUNKS');
  assert.throws(() => rankBm25Candidates(artifact, '   '), (e) => e.code === 'INVALID_QUERY');
  assert.throws(() => rankBm25Candidates(artifact, '???'), (e) => e.code === 'EMPTY_QUERY_TOKENS');
  assert.throws(() => rankBm25Candidates(artifact, 'alpha', { topK: 0 }), (e) => e.code === 'INVALID_OPTIONS');
  assert.throws(() => rankBm25Candidates(artifact, 'alpha', { b: 1.5 }), (e) => e.code === 'INVALID_OPTIONS');
  assert.throws(() => rankBm25Candidates(artifact, 'alpha', { k1: -1 }), (e) => e.code === 'INVALID_OPTIONS');
});

test('computeReciprocalRankFusion computes 1/(k+rank) across BM25 and Dense lists with chunkId tie-break', () => {
  const chunkA = `${SHA}/p1/chunkA`;
  const chunkB = `${SHA}/p2/chunkB`;
  const chunkC = `${SHA}/p3/chunkC`;

  const bm25 = {
    sourceSha256: SHA,
    candidates: [
      { chunkId: chunkB, ordinal: 1, physicalPageNumber: 2, score: 3.2, matchedTerms: [{ term: 'compute' }] },
      { chunkId: chunkC, ordinal: 2, physicalPageNumber: 3, score: 1.4, matchedTerms: [{ term: 'compute' }] },
    ],
  };
  const dense = {
    sourceSha256: SHA,
    candidates: [
      { chunkId: chunkA, ordinal: 0, score: 0.72 },
      { chunkId: chunkB, ordinal: 1, score: 0.65 },
    ],
  };

  const rrf = computeReciprocalRankFusion(bm25, dense, DEFAULT_RRF_K);
  assert.equal(rrf.k, 60);
  assert.equal(rrf.results.length, 3);
  assert.equal(rrf.results[0].chunkId, chunkB);
  assert.equal(rrf.results[0].bm25Rank, 1);
  assert.equal(rrf.results[0].denseRank, 2);
  assert.equal(rrf.results[0].inBothLists, true);
  assert.ok(Math.abs(rrf.results[0].rrfScore - (1 / 61 + 1 / 62)) < 1e-12);
  assert.equal(rrf.results[0].formulaBreakdown, '1/(60+1) + 1/(60+2)');

  // chunkA (rank 1 in dense -> 1/61) beats chunkC (rank 2 in bm25 -> 1/62)
  assert.equal(rrf.results[1].chunkId, chunkA);
  assert.equal(rrf.results[2].chunkId, chunkC);
});

test('computeReciprocalRankFusion rejects mismatched SHA-256 sources and duplicate IDs', () => {
  const valid = { sourceSha256: SHA, candidates: [{ chunkId: 'id-1', score: 1 }] };
  const other = { sourceSha256: ALT_SHA, candidates: [{ chunkId: 'id-2', score: 0.8 }] };
  assert.throws(() => computeReciprocalRankFusion(valid, other), (e) => e.code === 'INCOMPATIBLE_SOURCES');

  const dup = { sourceSha256: SHA, candidates: [{ chunkId: 'id-1', score: 1 }, { chunkId: 'id-1', score: 0.5 }] };
  assert.throws(() => computeReciprocalRankFusion(dup, valid), (e) => e.code === 'DUPLICATE_CHUNK_ID');
});

test('end-to-end pure-JS BM25 over synthetic-financial-demo.pdf requires zero WebGPU or network', async () => {
  const file = createSampleFinancialPdfFile();
  const doc = await extractPdf(file, {
    pdfjs: {
      version: pdfjs.version,
      getDocument: (args) => pdfjs.getDocument({ ...args, disableWorker: true, verbosity: 0 }),
      PDFWorker: { create: () => ({ destroy() {} }) },
    },
    workerFactory: () => {
      const p = new EventTarget();
      p.postMessage = () => {};
      p.terminate = () => {};
      queueMicrotask(() =>
        p.dispatchEvent(
          new MessageEvent('message', {
            data: { sourceName: 'worker', targetName: 'main', action: 'ready', data: new Uint8Array() },
          }),
        ),
      );
      return p;
    },
    assetBaseUrl: 'http://localhost/browser-rag/vendor/',
  });
  const chunkArtifact = chunkSource(doc);

  const q1 = rankBm25Candidates(chunkArtifact, 'Data Center Compute revenue 11240', { topK: 3 });
  assert.equal(q1.candidates[0].physicalPageNumber, 2);
  assert.ok(q1.candidates[0].text.includes('$11,240'));

  const q2 = rankBm25Candidates(chunkArtifact, 'Customer Concentration Risk 38 percent', { topK: 3 });
  assert.equal(q2.candidates[0].physicalPageNumber, 3);
  assert.ok(q2.candidates[0].text.includes('38 percent'));
});

test('mountPdfApp syncs ?accent=, localStorage.portfolioAccent, postMessage auto-height, and BM25 controls', () => {
  const REQUIRED_IDS = [
    'pdf-file', 'page-select', 'items', 'status-title', 'status-detail', 'operation-progress',
    'pipeline-steps', 'computation-notebook', 'cancel', 'clear', 'build-chunks', 'embed-chunks',
    'run-query', 'assemble-context', 'generate-answer', 'clear-query', 'question-input',
    'query-top-k', 'trace', 'receipt', 'embedding-receipt', 'query-receipt', 'context-detail',
    'context-meta', 'context-title', 'context-caption', 'generation-detail', 'generation-meta',
    'generation-contract', 'generation-guidance', 'header-stage', 'candidate-results',
    'candidate-meta', 'question-original', 'question-resolved', 'question-encoder',
    'query-embedding-detail', 'query-embedding-meta', 'chunk-select', 'chunk-detail',
    'chunk-meta', 'chunks-previous', 'chunks-next', 'embedding-detail', 'embedding-meta',
    'items-range', 'items-first', 'items-previous', 'items-next', 'page-meta',
    'source-cell-lookup', 'retrieval-calculation-view', 'load-sample-pdf', 'run-bm25-query',
    'bm25-comparison',
  ];

  const nodes = new Map();
  const makeEl = (tag, id = null) => {
    const el = {
      tagName: tag.toUpperCase(),
      id,
      className: '',
      textContent: '',
      value: id === 'query-top-k' ? '5' : '',
      disabled: false,
      hidden: false,
      open: false,
      max: 1,
      files: [],
      children: [],
      listeners: new Map(),
      attrs: new Map(),
      style: {},
      setAttribute(k, v) { this.attrs.set(k, v); },
      removeAttribute(k) { this.attrs.delete(k); },
      addEventListener(type, fn) {
        const list = this.listeners.get(type) ?? [];
        list.push(fn);
        this.listeners.set(type, list);
      },
      dispatch(type, evt = {}) {
        for (const fn of this.listeners.get(type) ?? []) fn({ target: this, ...evt });
      },
      append(...items) { this.children.push(...items); },
      replaceChildren(...items) { this.children = [...items]; },
      focus() {},
    };
    if (id) nodes.set(id, el);
    return el;
  };
  for (const id of REQUIRED_IDS) makeEl(id === 'question-input' ? 'textarea' : 'div', id);

  const posted = [];
  const winListeners = new Map();
  const docEl = { dataset: {}, scrollHeight: 912 };
  const fakeWindow = {
    location: { search: '?accent=emerald', origin: 'https://example.test' },
    localStorage: { getItem: () => 'coral' },
    self: {},
    top: {},
    parent: { postMessage: (payload, origin) => posted.push({ payload, origin }) },
    requestAnimationFrame: (fn) => fn(),
    ResizeObserver: class { observe() {} },
    addEventListener(type, fn) {
      const list = winListeners.get(type) ?? [];
      list.push(fn);
      winListeners.set(type, list);
    },
  };
  const fakeDoc = {
    documentElement: docEl,
    body: { scrollHeight: 912 },
    defaultView: fakeWindow,
    createElement: (tag) => makeEl(tag),
    querySelector: (sel) => (sel.startsWith('#') ? nodes.get(sel.slice(1)) ?? null : null),
    addEventListener() {},
  };

  mountPdfApp({ document: fakeDoc, root: fakeDoc });

  assert.equal(docEl.dataset.theme, 'light');
  assert.equal(docEl.dataset.accent, undefined);
  assert.equal(nodes.get('load-sample-pdf').disabled, false);
  assert.equal(nodes.get('run-bm25-query').disabled, true);
  assert.ok(posted.some((m) => m.payload?.type === 'portfolio-frame-height' && m.payload.height === 912 && m.origin === 'https://example.test'));

  // Singular light palette ignores legacy accent storage or postMessage overrides
  for (const fn of winListeners.get('storage') ?? []) {
    fn({ key: 'portfolioAccent', newValue: 'violet' });
  }
  assert.equal(docEl.dataset.accent, undefined);

  for (const fn of winListeners.get('message') ?? []) {
    fn({ origin: 'https://example.test', data: { type: 'portfolio-accent', accent: 'coral' } });
  }
  assert.equal(docEl.dataset.accent, undefined);
});

