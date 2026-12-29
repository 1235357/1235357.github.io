import { checkSelectedValues } from './notebook-expectations.mjs';
import {
  CORPUS_DISCLAIMER,
  CORPUS_COLLECTIONS,
  PROJECT_SOURCE_COLLECTION,
  PROJECT_SOURCE_DOCUMENTS,
  DOCUMENTS,
  STRUCTURED_TABLES,
  PRESET_QUESTIONS,
  EVAL_BENCHMARK,
} from './notebook-corpus.mjs';

import {
  chunkDocuments,
  csvPage,
  parseMarkdownTables,
  scanMarkdownTables,
  tableRowPreview,
  buildVectorIndex,
  transformQueryPipeline,
  runRetrievalPipeline,
  compareAnswerReuse,
  explainCandidateMath,
  buildCosineHeatbarData,
  buildBm25TermContribData,
  computeAttentionUCurve,
  assemblePromptContext,
  runStructuredTableLookup,
  synthesizeAndVerifyDraft,
  runEvaluationBenchmark,
  estimateProductionScaling,
  generateCodePreview,
  compareHighDimProjection,
} from './notebook-engine.mjs';

const SVG_NS = 'http://www.w3.org/2000/svg';

const COLLECTION_COLORS = {
  financial: '#002fa7',
  anyscale: '#ff6b35',
  systems: '#4a6400',
  multimodal: '#7a5f00',
  hardware: '#001d6b',
  policy: '#7a4f0e',
  agent_mcp_ops: '#c2410c',
  project_sources: '#005b71',
  custom: '#b91c1c',
};

const state = {
  documents: [...DOCUMENTS],
  tables: [...STRUCTURED_TABLES],
  collection: 'all',
  selectedDocId: DOCUMENTS[0]?.id || '',
  selectedPageIdx: 0,
  strategy: 'section-table',
  chunkSize: 360,
  overlap: 64,
  contextualHeaders: false,
  encoderMode: 'hash64',
  encoderCompare: null,
  activeCell: 1,
  execCounter: 0,
  pinnedEvalMetrics: null,
  spanDocId: DOCUMENTS[0]?.id || '',
  query: PRESET_QUESTIONS[0]?.query || '',
  mode: PRESET_QUESTIONS[0]?.recommendedMode || 'hybrid-rerank',
  queryRewrite: true,
  hyde: false,
  multiQuery: false,
  periodFilter: PRESET_QUESTIONS[0]?.periodFilter || 'all',
  presetPeriod: true,
  topK: 5,
  k1: 1.5,
  b: 0.75,
  rrfK: 60,
  inspectedChunkId: '',
  ordering: PRESET_QUESTIONS[0]?.recommendedOrdering || 'edges-first',
  maxTokens: 1200,
  refusalThreshold: 0.14,
  scale: {
    corpusDocs: 5000,
    qps: 25,
    prefixCacheHitRate: 0.75,
    semanticCacheHitRate: 0.2,
    quantization: 'FP8',
  },
  chunkResult: null,
  indexResult: null,
  retrievalResult: null,
  contextResult: null,
  structuredResult: null,
  generationResult: null,
  evalResult: null,
  scaleResult: null,
};

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function clear(node) {
  if (node) node.replaceChildren();
}

function svgEl(tag, attrs = {}, text = null) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v !== undefined && v !== null) node.setAttribute(k, String(v));
  }
  if (text !== null && text !== undefined) node.textContent = String(text);
  return node;
}

function makeChip(text, tone = '') {
  return el('span', tone ? `nb-chip ${tone}` : 'nb-chip', text);
}

function fmtPct(v) {
  const num = Number(v);
  if (!Number.isFinite(num)) return '0%';
  const pct = num <= 1.0001 ? num * 100 : num;
  return `${pct.toFixed(1)}%`;
}

function fmtNum(v, digits = 3) {
  const num = Number(v);
  return Number.isFinite(num) ? num.toFixed(digits) : '0';
}

function updateRailMeta(num, text) {
  const meta = document.getElementById(`rail-meta-${num}`);
  if (meta && text) meta.textContent = text;
}

function markCellDone(num, msText) {
  state.execCounter += 1;
  const seq = state.execCounter;
  const promptEl = document.getElementById(`prompt-${num}`);
  if (promptEl) promptEl.textContent = `In [${seq}]:`;
  const railLinks = document.querySelectorAll('.nb-jump-rail a[data-cell-link]');
  if (railLinks[num - 1]) railLinks[num - 1].classList.add('is-done');
  const badge = document.getElementById(`exec-${num}`);
  if (!badge) return;
  badge.textContent = `Out [${seq}] · ${msText}`;
  badge.classList.add('is-done');
}

function writeJsonDrawer(cellNum, payload) {
  const pre = document.getElementById(`nb-json-${cellNum}`);
  if (!pre) return;
  try {
    pre.textContent = JSON.stringify(payload, null, 2);
  } catch {
    pre.textContent = '{}';
  }
}

async function runEncoderComparison() {
  const statusEl = document.getElementById('nb-encoder-status');
  const deltaHost = document.getElementById('nb-encoder-delta');
  document.querySelectorAll('[data-encoder]').forEach(btn => {
    btn.setAttribute('aria-pressed', String(btn.dataset.encoder === state.encoderMode));
  });
  if (!deltaHost) return;
  clear(deltaHost);

  if (state.encoderMode === 'hash64') {
    state.encoderCompare = null;
    if (statusEl) {
      statusEl.textContent = 'Active: 64-d deterministic concept/unigram/trigram L2 projection.';
    }
    return;
  }

  let backend = '384-d Multi-Scale Semantic Projection (offline MiniLM comparator)';
  try {
    const mod = await import('./embedding-runtime.mjs');
    if (mod && typeof navigator !== 'undefined' && navigator.gpu) {
      backend = '384-d Local Neural MiniLM runtime detected + deterministic comparator';
    }
  } catch {
    // Clean offline fallback without breaking browser or Node execution.
  }

  const cmp = compareHighDimProjection(state.indexResult, state.retrievalResult, state.query, { backend });
  state.encoderCompare = cmp;
  if (statusEl) {
    statusEl.textContent = `Active: ${cmp.backend} (${cmp.elapsedMs.toFixed(1)} ms).`;
  }
  deltaHost.append(
    makeChip(`64-d vs 384-d Top-3 Overlap: ${cmp.top3Overlap}/${cmp.top3Total}`, 'nb-chip-accent'),
  );
  for (const row of cmp.rows.slice(0, 4)) {
    const deltaLabel = row.rankDelta === 0 ? 'Δ0' : row.rankDelta > 0 ? `↑${row.rankDelta}` : `↓${Math.abs(row.rankDelta)}`;
    deltaHost.append(
      makeChip(`#${row.rank64}→#${row.rank384} (${deltaLabel}) ${row.docId}: 64d=${row.score64.toFixed(3)} · 384d=${row.score384.toFixed(3)}`, 'nb-chip-ikb'),
    );
  }
}

function syncEmbedHeight() {
  if (window.self === window.top) return;
  if (!window.location.origin || window.location.origin === 'null') return;
  const h = Math.ceil(document.documentElement.scrollHeight);
  window.parent.postMessage({ type: 'portfolio-frame-height', height: h }, window.location.origin);
}

function initEmbedMode() {
  const params = new URLSearchParams(window.location.search);
  if (params.get('embed') === '1' || window.self !== window.top) {
    document.body.classList.add('embedded-notebook');
  }
}

function isPublicProjectCollection() {
  return state.collection === PROJECT_SOURCE_COLLECTION.id;
}

function isLocalCollection() {
  return state.collection === 'custom';
}

function getActiveDocuments() {
  if (isPublicProjectCollection()) return PROJECT_SOURCE_DOCUMENTS;
  if (isLocalCollection()) return state.documents.filter(d => !DOCUMENTS.includes(d));
  return state.collection === 'all' ? DOCUMENTS : DOCUMENTS.filter(d => d.collection === state.collection);
}

function activeTables() {
  const ids = new Set(getActiveDocuments().map(doc => doc.id));
  return state.tables.filter(table => ids.has(table.docId));
}

function chooseDocument(docId, pageNumber = 1) {
  const docs = getActiveDocuments();
  const doc = docs.find(item => item.id === docId) || docs[0];
  state.selectedDocId = state.spanDocId = doc?.id || '';
  state.selectedPageIdx = Math.max(0, doc?.pages.findIndex(p => p.pageNumber === pageNumber) ?? 0);
}

function message(text) {
  document.getElementById('nb-reader-status').textContent = text;
}

function jumpTo(id, record = true) {
  const target = document.getElementById(id);
  if (!target) return;
  const cell = target.closest('.nb-cell');
  for (let item = target.parentElement; item; item = item.parentElement) {
    if (item.tagName === 'DETAILS') item.open = true;
  }
  if (record && location.hash !== '#' + id) history.pushState(history.state, '', '#' + id);
  document.querySelectorAll('.nb-jump-rail a').forEach(a => {
    const match = a.dataset.cellLink === (cell?.id || id);
    a.classList.toggle('is-active', match);
    if (match) a.setAttribute('aria-current', 'location');
    else a.removeAttribute('aria-current');
  });
  if (!target.matches('a, button, input, summary, textarea, [tabindex]')) target.tabIndex = -1;
  target.focus({ preventScroll: true });
  target.scrollIntoView({ behavior: 'instant', block: 'start' });
}

function goToPage(docId, pageNumber, origin) {
  history.pushState(history.state, '', '#nb-doc-preview');
  chooseDocument(docId, pageNumber);
  state.returnTo = origin;
  renderCell1();
  renderSpanViewer();
  jumpTo('nb-doc-preview');
  syncEmbedHeight();
}

function pageButton(item, origin, label) {
  const doc = getActiveDocuments().find(entry => entry.id === item.docId);
  const name = label || 'Open page ' + item.pageNumber;
  const link = el('button', 'nb-btn nb-btn-sm nb-page-link', name);
  link.type = 'button';
  link.setAttribute('aria-label', name + ' in ' + (doc?.title || item.docId));
  link.addEventListener('click', () => goToPage(item.docId, item.pageNumber, origin));
  return link;
}

function chooseLocalDocument(docId) {
  const select = document.getElementById('nb-collection');
  if (!select.querySelector('[value="custom"]')) {
    const local = el('option', '', 'My documents in this tab');
    local.value = 'custom';
    select.append(local);
  }
  state.collection = select.value = 'custom';
  document.getElementById('nb-query-input').value = state.query = '';
  state.periodFilter = 'all';
  state.returnTo = '';
  chooseDocument(docId);
  runAllCells();
}

function renderSimpleTable(columns, rows, opts = {}) {
  const wrap = el('div', 'nb-table-wrap' + (opts.evidence ? ' nb-evidence-table' : ''));
  const table = el('table', 'nb-table');
  const title = opts.caption || 'Data table';
  if (opts.caption) table.appendChild(el('caption', '', title));
  wrap.setAttribute('role', 'region');
  wrap.setAttribute('aria-label', title);
  wrap.tabIndex = 0;
  const head = table.createTHead().insertRow();
  for (const col of columns) {
    const th = el('th', '', col);
    th.scope = 'col';
    head.appendChild(th);
  }
  const highlight = (opts.highlightTokens || []).map(t => String(t).toLowerCase()).filter(t => t.length >= 2);
  const tbody = table.createTBody();
  const batch = 40;
  let shown = 0;
  const more = el('button', 'nb-btn nb-btn-sm');
  more.type = 'button';
  function showBatch() {
    const until = Math.min(rows.length, shown + batch);
    for (; shown < until; shown++) {
      const row = rows[shown];
      const tr = tbody.insertRow();
      columns.forEach((col, i) => {
        const value = String((Array.isArray(row) ? row[i] : row?.[col]) ?? '');
        const hit = highlight.some(tok => value.toLowerCase().includes(tok));
        const cell = el(opts.evidence && !i ? 'th' : 'td', hit ? 'nb-td-match' : '');
        if (cell.tagName === 'TH') cell.scope = 'row';
        if (opts.evidence) {
          const label = el('span', 'nb-field-label', col);
          label.setAttribute('aria-hidden', 'true');
          cell.appendChild(label);
        }
        if (value.trim()) cell.append(document.createTextNode(value));
        else cell.append(el('span', 'nb-empty-value', 'Empty'));
        tr.appendChild(cell);
      });
    }
    more.textContent = 'Show more rows · ' + shown + ' of ' + rows.length + ' visible';
    if (shown === rows.length) {
      if (document.activeElement === more) wrap.focus({ preventScroll: true });
      more.remove();
    }
  }
  wrap.append(table, more);
  more.addEventListener('click', () => { showBatch(); syncEmbedHeight(); });
  showBatch();
  return wrap;
}

function originalText(raw) {
  const details = el('details', 'nb-original');
  const summary = el('summary', '', 'Original text');
  const pre = el('pre', 'nb-original-text', raw);
  pre.tabIndex = 0;
  const copy = el('button', 'nb-btn nb-btn-sm', 'Copy original text');
  copy.type = 'button';
  const result = el('span', 'nb-hint');
  result.setAttribute('role', 'status');
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(raw);
      result.textContent = 'Original text copied.';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(pre);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      result.textContent = 'Original text selected. Use your device’s Copy command.';
    }
  });
  details.append(summary, copy, result, pre);
  return details;
}

function renderDocumentPage(preview, page) {
  const docText = el('div', 'nb-doc-text');
  const raw = page.text ?? '';
  const blocks = page.tableIssue ? [] : scanMarkdownTables(raw);
  let position = 0;
  if (page.tableIssue) docText.append(el('p', 'nb-source-warning', page.tableIssue + ' Showing the original text.'));
  blocks.forEach((block, i) => {
    if (block.start > position) docText.append(document.createTextNode(raw.slice(position, block.start)));
    if (block.reason) {
      docText.append(el('p', 'nb-source-warning', block.reason + ' Showing the original lines.'));
      docText.append(document.createTextNode(raw.slice(block.start, block.end)));
    } else {
      const source = page.tables?.find(t => t.startUtf16 === block.start) || page.tables?.[i];
      const title = source?.title || 'Table ' + (i + 1) + ' on page ' + page.pageNumber;
      docText.append(renderSimpleTable(block.columns, block.rows, { caption: title, evidence: true }));
    }
    position = block.end;
  });
  if (position < raw.length) docText.append(document.createTextNode(raw.slice(position)));
  preview.append(docText);
  if (!blocks.length && !page.tableIssue) {
    for (const source of page.tables || []) {
      preview.append(renderSimpleTable(source.columns, source.rows, { caption: source.title, evidence: true }));
    }
  }
  preview.append(originalText(page.sourceText ?? raw));
}

function updateKernelStatus(ms, label = 'Kernel ready') {
  const statusEl = document.getElementById('nb-kernel-status');
  if (!statusEl) return;
  const chunkCount = state.chunkResult?.chunks?.length ?? 0;
  const docCount = getActiveDocuments().length;
  const xforms = [state.queryRewrite ? 'rewrite' : '', state.hyde ? 'HyDE' : '', state.multiQuery ? 'multi-q' : '']
    .filter(Boolean)
    .join('+');
  const timing = Number.isFinite(ms) ? ` · ${Math.max(1, Math.round(ms))} ms` : '';
  statusEl.textContent = `${label} · ${docCount} docs · ${chunkCount} chunks (${state.strategy}) · ${state.mode}${xforms ? ` [${xforms}]` : ''}${timing}`;
}

function renderCodeDrawers() {
  const snapshot = {
    strategy: state.strategy,
    chunkSize: state.chunkSize,
    overlap: state.overlap,
    mode: state.mode,
    topK: state.topK,
    k1: state.k1,
    b: state.b,
    rrfK: state.rrfK,
    queryRewrite: state.queryRewrite,
    hyde: state.hyde,
    multiQuery: state.multiQuery,
    ordering: state.ordering,
    maxTokens: state.maxTokens,
    refusalThreshold: state.refusalThreshold,
    scale: state.scale,
  };
  for (let idx = 1; idx <= 8; idx++) {
    const host = document.getElementById(`nb-code-${idx}`);
    if (!host) continue;
    clear(host);
    const preview = generateCodePreview(idx, snapshot);
    const pyPane = el('div', 'nb-code-pane');
    pyPane.append(
      el('div', 'nb-code-pane-head', `${preview.title} — Python / Anyscale`),
      el('pre', '', preview.pythonCode || ''),
    );
    const jsPane = el('div', 'nb-code-pane');
    jsPane.append(
      el('div', 'nb-code-pane-head', `${preview.title} — Browser ES Module`),
      el('pre', '', preview.jsCode || ''),
    );
    host.append(pyPane, jsPane);
  }
}

/* ==================== CELL 1: CORPUS & LOCAL INGEST ==================== */
function splitTextIntoPages(rawText, docId, docTitle, fiscalPeriod) {
  const raw = String(rawText ?? '');
  if (!raw.trim()) throw new Error('The document has no readable text.');
  const pages = [];
  let start = 0;
  const addPage = end => {
    const pageNumber = pages.length + 1;
    const text = raw.slice(start, end);
    pages.push({ pageNumber, label: 'p.' + pageNumber, text,
      tables: parseMarkdownTables(text, docId, docTitle, fiscalPeriod, pageNumber) });
    start = end;
  };
  // Break only between paragraphs and keep their original separators.
  let previous = 0;
  for (const match of raw.matchAll(/(?:\r?\n){2,}/g)) {
    const end = match.index + match[0].length;
    if (end - start > 2600 && previous > start) addPage(previous);
    previous = end;
  }
  if (raw.length - start > 2600 && previous > start && previous < raw.length) addPage(previous);
  if (start < raw.length) addPage(raw.length);
  return pages;
}

async function extractPdfPagesLocal(file) {
  let pdfjs;
  let extractPdf;
  try {
    pdfjs = await import('./vendor/build/pdf.mjs');
    ({ extractPdf } = await import('./pdf-source.mjs'));
  } catch (err) {
    throw new Error(
      `PDF.js worker assets live inside built dist/browser-rag/vendor/ (${err?.message || 'missing ./vendor/build/pdf.mjs'}). Upload .txt/.md/.csv/.json here or run against built dist/.`,
    );
  }
  const result = await extractPdf(file, {
    pdfjs,
    workerFactory: workerUrl => new Worker(workerUrl, { type: 'module' }),
    assetBaseUrl: new URL('./vendor/', import.meta.url).href,
  });
  return (result.pages || []).map(p => {
    let out = '';
    for (const item of p.textItems || []) {
      const s = typeof item?.text === 'string' ? item.text : '';
      out += (out && s && !out.endsWith('\n') && !out.endsWith(' ') ? ' ' : '') + s + (item?.hasEOL ? '\n' : '');
    }
    const text = out.trim() || `(Page ${p.physicalPageNumber} has no extractable text.)`;
    return {
      pageNumber: p.physicalPageNumber,
      label: p.pageLabel || `p.${p.physicalPageNumber}`,
      text,
      tables: [],
    };
  });
}

async function ingestLocalFile(file) {
  const statusNode = document.getElementById('nb-upload-status');
  if (!file) return;
  const maxBytes = 25 * 1024 * 1024;
  if (file.size <= 0 || file.size > maxBytes) {
    statusNode.textContent = 'File must be non-empty and under 25 MB.';
    return;
  }
  const cleanName = file.name.replace(/[^\w.\- ()]+/g, '_').slice(0, 80) || 'upload';
  const ext = (cleanName.split('.').pop() || '').toLowerCase();
  statusNode.textContent = `Parsing "${cleanName}" locally…`;
  try {
    const id = `upload-${Date.now()}`;
    const collection = 'custom';
    const fiscalPeriod = 'Local Upload';
    let pages = [];
    if (ext === 'pdf') {
      pages = await extractPdfPagesLocal(file);
    } else if (ext === 'csv') {
      pages = [csvPage(await file.text(), id, cleanName, fiscalPeriod)];
    } else if (ext === 'json') {
      const parsed = JSON.parse(await file.text());
      const formatted = JSON.stringify(parsed, null, 2);
      pages = splitTextIntoPages(`# Uploaded JSON: ${cleanName}\n\n${formatted}`, id, cleanName, fiscalPeriod);
    } else if (ext === 'txt' || ext === 'md' || ext === 'markdown') {
      pages = splitTextIntoPages(await file.text(), id, cleanName, fiscalPeriod);
    } else {
      throw new Error('Unsupported file type. Choose .txt, .md, .csv, .json, or .pdf.');
    }
    const collectedTables = pages.flatMap(page => page.tables || []);
    const newDoc = {
      id,
      title: cleanName,
      collection,
      fiscalPeriod,
      docType: `local-${ext || 'file'}`,
      pages,
    };
    state.documents = [...state.documents, newDoc];
    state.tables = [...state.tables, ...collectedTables];
    chooseLocalDocument(id);
    statusNode.textContent = `Ingested "${cleanName}" (${pages.length} page(s), ${collectedTables.length} table(s)) into RAM only.`;
  } catch (err) {
    statusNode.textContent = err?.message || 'Failed to parse local file.';
  }
}

function makeOriginalSourceLink(source) {
  const link = el('a', 'nb-doc-link', source.section);
  link.href = source.url;
  link.target = '_blank';
  link.rel = 'noopener noreferrer';
  return link;
}

// Keep shareable links on the selected public collection. Never put free-form
// queries, local filenames or document contents in the address.
function samplePreset() {
  if (isPublicProjectCollection() || isLocalCollection()) return null;
  return PRESET_QUESTIONS.find(item => item.query === state.query);
}

function isStudyDocument(id) {
  return /^(?:sys-(?!multi-agent-task-queue)|mm-(?:osef|llava)|pol-zebra-|ops-oob-)/.test(id);
}

function syncPublicCollection() {
  const preset = samplePreset();
  document.getElementById('nb-preset').value = preset?.id || '';
  document.getElementById('nb-period-filter').value = state.periodFilter;
  if (!/^https?:$/.test(location.protocol)) return;
  const url = new URL(location.href);
  const set = (name, value) => value ? url.searchParams.set(name, value) : url.searchParams.delete(name);
  const projects = isPublicProjectCollection();
  const local = isLocalCollection();
  const note = projects && PROJECT_SOURCE_DOCUMENTS.find(item => item.query === state.query);
  const selected = !local && getActiveDocuments().find(d => d.id === state.selectedDocId);
  const page = selected && selected.pages[state.selectedPageIdx];
  const valid = projects || CORPUS_COLLECTIONS.some(entry => entry.id === state.collection);
  set('collection', valid && state.collection !== 'all' && state.collection);
  set('source', note?.id);
  set('preset', preset?.id);
  set('doc', selected?.id);
  set('return', !local && state.returnTo);
  set('page', page?.pageNumber > 1 && page.pageNumber);
  set('question', !local && !preset && !note && 'blank');
  set('period', !local && !projects && !state.presetPeriod &&
    (state.periodFilter !== 'all' || Boolean(preset?.periodFilter && preset.periodFilter !== 'all')) && state.periodFilter);
  set('mode', !local && state.mode !== (preset?.recommendedMode || 'hybrid-rerank') && state.mode);
  const reuse = document.getElementById('nb-reuse-change').value;
  set('reuse', reuse !== 'duration' && reuse);
  const check = document.getElementById('nb-check-change').value;
  set('check', check !== 'count' && check);
  state.publicSearch = url.search;
  if (url.href !== location.href) history.replaceState(history.state, '', url);
}

function configureSample(preset) {
  state.query = preset?.query || '';
  state.mode = preset?.recommendedMode || 'hybrid-rerank';
  state.strategy = preset?.recommendedStrategy || 'section-table';
  state.ordering = preset?.recommendedOrdering || 'edges-first';
  state.periodFilter = preset?.periodFilter || 'all';
  state.presetPeriod = state.periodFilter !== 'all';
  const selected = preset ? runStructuredTableLookup(activeTables(), state.query) : null;
  state.showFirstMatch = Boolean(preset && !selected?.matched && preset.category !== 'refusal-guardrail');
  chooseDocument(selected?.docId, selected?.pageNumber);
}

function defaultPreset() {
  if (['all', 'financial'].includes(state.collection)) return PRESET_QUESTIONS[0];
  const prefix = state.collection.replaceAll('_', '-');
  return PRESET_QUESTIONS.find(item => item.category.startsWith(prefix));
}

function openPublicBookmark(params) {
  const check = document.getElementById('nb-check-change');
  check.value = params.get('check');
  if (!check.value) check.value = 'count';
  const selection = document.getElementById('nb-reuse-change');
  selection.value = params.get('reuse');
  if (!selection.value) selection.value = 'duration';
  const initial = [...CORPUS_COLLECTIONS, PROJECT_SOURCE_COLLECTION].find(entry => entry.id === params.get('collection'));
  state.collection = initial?.id || 'all';
  state.returnTo = '';
  const back = params.get('return');
  if (['cell-structured', 'cell-chunking', 'cell-generation', 'cell-retrieval'].includes(back)) state.returnTo = back;
  const blank = params.get('question') === 'blank';
  if (isPublicProjectCollection()) {
    const note = PROJECT_SOURCE_DOCUMENTS.find(item => item.id === params.get('source')) || PROJECT_SOURCE_DOCUMENTS[0];
    state.query = blank ? '' : note.query;
    state.periodFilter = 'all';
    state.mode = 'hybrid-rerank';
    chooseDocument(note.id);
  } else {
    const preset = PRESET_QUESTIONS.find(item => item.id === params.get('preset')) || defaultPreset();
    configureSample(blank ? null : preset);
    const period = params.get('period');
    if (Array.from(document.getElementById('nb-period-filter').options).some(opt => opt.value === period)) {
      state.periodFilter = period;
      state.presetPeriod = false;
    }
  }
  const mode = params.get('mode');
  if (Array.from(document.querySelectorAll('[data-mode]')).some(btn => btn.dataset.mode === mode)) state.mode = mode;
  if (getActiveDocuments().some(doc => doc.id === params.get('doc'))) {
    state.showFirstMatch = false;
    chooseDocument(params.get('doc'), Number(params.get('page')) || 1);
  }
  document.getElementById('nb-collection').value = state.collection;
  document.getElementById('nb-query-input').value = state.query;
  runAllCells();
  if (blank) message('Free-form questions stay in the tab. Enter your question again to rerun the search.');
}

function renderReadingGuide(sourceMode) {
  const primary = document.getElementById('nb-primary-trace');
  const local = isLocalCollection();
  const textCollection = !sourceMode && !['all', 'financial'].includes(state.collection) && !(local && activeTables().length);
  const example = document.getElementById('nb-source-example');
  const handoff = PROJECT_SOURCE_DOCUMENTS.find(note => note.id === example.dataset.source);
  const weflow = sourceMode && state.query === handoff?.query;
  document.getElementById('nb-question-guide').textContent = sourceMode
    ? weflow ? 'Which saved version can the next person read when work moves to another chat?'
      : 'What would you need to see in the original project to trust this answer?'
    : 'How much of a company’s revenue came from one division? Follow a figure back to its column.';
  document.getElementById('nb-first-run-title').textContent = sourceMode ? 'Follow the evidence' : 'Trace one answer';
  document.getElementById('nb-example-guide').textContent = sourceMode
    ? weflow ? 'Start with the WeFlow handoff. Open the linked test to see what stays in the first room.'
      : 'Open a search result, then follow its link to the original file. Check the version and the surrounding lines.'
    : 'The first example uses a sample report. Open WeFlow to see which version of a conversation supports a reply.';
  document.getElementById('nb-draft-guide').textContent = sourceMode
    ? 'Compare a claim with the original file.' : 'Match the numbers to the cited rows.';
  if (textCollection) {
    document.getElementById('nb-question-guide').textContent = 'Which passage answers your question?';
    document.getElementById('nb-example-guide').textContent = 'Compare the highest ranked passages with the words in your question.';
    document.getElementById('nb-draft-guide').textContent = 'Check what the passage supports.';
  }
  if (local) {
    document.getElementById('nb-question-guide').textContent = 'Which row or passage answers your question?';
    document.getElementById('nb-example-guide').textContent = 'Ask about the documents in this tab. Reloading clears the documents and questions.';
    document.getElementById('nb-draft-guide').textContent = 'Open the original page to check the draft.';
  }
  primary.href = sourceMode || textCollection ? '#cell-retrieval' : '#cell-structured';
  primary.textContent = sourceMode || textCollection ? 'See ranked passages ↓' : 'Check the table ↓';
  example.textContent = sourceMode
    ? state.previous?.collection === 'custom' ? 'Back to my documents' : 'Back to samples'
    : 'Open WeFlow';
}

function renderCell1() {
  const sourceMode = isPublicProjectCollection();
  renderReadingGuide(sourceMode);
  document.getElementById('nb-disclaimer').textContent = sourceMode
    ? 'Public project source summaries. Follow the source links for the original evidence.'
    : isLocalCollection() ? 'This search uses only your documents in this tab. The benchmark uses the bundled samples.' : CORPUS_DISCLAIMER;
  document.getElementById('nb-collection-note').hidden = !sourceMode;
  for (const id of ['nb-period-filter', 'nb-preset']) {
    const field = document.getElementById(id);
    field.disabled = field.closest('label').hidden = sourceMode || isLocalCollection();
  }
  const t0 = performance.now();
  const docs = getActiveDocuments();
  if (!docs.some(d => d.id === state.selectedDocId)) {
    state.selectedDocId = docs[0]?.id || '';
    state.selectedPageIdx = 0;
  }

  const totalChars = docs.reduce(
    (acc, d) => acc + (d.pages || []).reduce((pAcc, p) => pAcc + (p.text || '').length, 0),
    0,
  );
  const totalPages = docs.reduce((acc, d) => acc + (d.pages || []).length, 0);
  const totalTables = state.tables.filter(t => docs.some(d => d.id === t.docId)).length;

  const statsHost = document.getElementById('nb-corpus-stats');
  clear(statsHost);
  statsHost.append(
    makeChip(`${docs.length} documents`, 'nb-chip-accent'),
    makeChip(`${totalPages} pages`),
    makeChip(`${totalChars.toLocaleString()} chars`),
    makeChip(`${totalTables} structured tables`, 'nb-chip-ikb'),
  );
  const masterCount = document.getElementById('nb-master-count');
  if (masterCount) masterCount.textContent = `${docs.length} docs`;

  const strip = document.getElementById('nb-doc-strip');
  const stripScroll = strip.scrollTop;
  clear(strip);
  for (const [index, doc] of docs.entries()) {
    const tableCount = state.tables.filter(t => t.docId === doc.id).length;
    const btn = el('button', 'nb-doc-pill');
    btn.type = 'button';
    btn.setAttribute('role', 'option');
    btn.tabIndex = doc.id === state.selectedDocId ? 0 : -1;
    btn.setAttribute('aria-selected', String(doc.id === state.selectedDocId));
    btn.append(
      el('span', 'nb-doc-pill-title', doc.title),
      el('span', 'nb-doc-pill-sub', `${doc.collection} · ${doc.fiscalPeriod || 'Ref'} · ${(doc.pages || []).length}p${tableCount ? ` · ${tableCount}t` : ''}`),
    );
    function activate(next) {
      if (!docs[next]) return;
      state.returnTo = '';
      chooseDocument(docs[next].id);
      renderCell1();
      renderSpanViewer();
      const chosen = strip.querySelector('[aria-selected="true"]');
      chosen.focus({ preventScroll: true });
      chosen.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      syncEmbedHeight();
    }
    btn.addEventListener('click', () => activate(index));
    btn.addEventListener('keydown', event => {
      const next = { ArrowDown: index + 1, ArrowUp: index - 1, Home: 0, End: docs.length - 1 }[event.key];
      if (typeof next !== 'number' || event.altKey || event.ctrlKey || event.metaKey) return;
      event.preventDefault();
      activate(next);
    });
    strip.appendChild(btn);
  }
  strip.scrollTop = stripScroll;

  const preview = document.getElementById('nb-doc-preview');
  clear(preview);
  const activeDoc = docs.find(d => d.id === state.selectedDocId) || docs[0];
  if (!activeDoc) {
    preview.appendChild(el('p', 'nb-hint', 'No documents in active collection.'));
    return;
  }

  const meta = el('div', 'nb-doc-meta');
  meta.append(
    el('strong', '', activeDoc.title),
    makeChip(activeDoc.collection, 'nb-chip-accent'),
    makeChip(activeDoc.fiscalPeriod || 'Reference', 'nb-chip-ikb'),
    makeChip(activeDoc.docType || 'reference'),
  );
  if (activeDoc.source) meta.appendChild(makeChip('Linked project source', 'nb-chip-accent'));
  else if (!isLocalCollection()) {
    const projectCase = isStudyDocument(activeDoc.id);
    meta.appendChild(makeChip(projectCase ? 'Project study · examples included' : 'Teaching example', 'nb-chip-warm'));
  }
  preview.appendChild(meta);
  if (state.returnTo) {
    const target = { 'cell-structured': 'the table', 'cell-retrieval': 'rankings', 'cell-chunking': 'passages', 'cell-generation': 'the draft' };
    const back = el('button', 'nb-btn nb-btn-sm', 'Return to ' + target[state.returnTo]);
    back.type = 'button';
    back.addEventListener('click', () => jumpTo(state.returnTo));
    preview.append(back);
  }

  const project = {
    'sys-agent-continue-l1-l6': ['public-ac-pairing-check', 'Trace the extension pairing check'],
    'sys-weflow-rbac-rag': ['public-weflow-role-retrieval', 'Trace a role through the WeFlow reader'],
    'ops-oob-approval-sha256': ['public-email-approval-binding', 'Trace approval to the reviewed email draft'],
    'mm-osef-compatible-mass': ['public-osef-reference-endpoints', 'Compare the two reference endpoints'],
    'mm-llava-gi-lora-vqa': ['public-llava-question-input', 'Follow the question and the image into the model'],
    'sys-universal-email-mcp': ['public-email-approval-binding', 'Trace the approved draft'],
    'sys-universal-email-mcp-surface': ['public-email-approval-binding', 'Trace the approved draft'],
    'sys-weflow-v65-ops-harness': ['public-weflow-versioned-handoff', 'Follow one WeFlow handoff'],
    'pol-zebra-source-pinning': ['public-zebra-datawedge-ranking', 'Inspect the DataWedge rankings'],
    'sys-cs496-preconditions': ['public-cs496-typed-prerequisites', 'Trace a prerequisite check'],
  }[activeDoc.id];
  if (project) {
    const open = el('button', 'nb-btn nb-btn-sm', project[1]);
    open.type = 'button';
    open.dataset.projectExample = project[0];
    preview.append(el('span', 'nb-hint', 'Related project source · '), open);
  }
  if (activeDoc.source) {
    const source = el('p', 'nb-hint', 'Original source · ');
    source.appendChild(makeOriginalSourceLink(activeDoc.source));
    const tryQuery = el('button', 'nb-btn nb-btn-sm', 'Try a question about this source');
    tryQuery.type = 'button';
    tryQuery.addEventListener('click', () => {
      const input = document.getElementById('nb-query-input');
      history.pushState(history.state, '', '#nb-query-input');
      state.query = activeDoc.query;
      syncPublicCollection();
      renderReadingGuide(true);
      state.inspectedChunkId = '';
      input.value = state.query;
      runFromRetrieval();
      jumpTo('nb-query-input');
    });
    preview.append(source, tryQuery);
  }

  const pages = activeDoc.pages || [];
  if (state.selectedPageIdx >= pages.length) state.selectedPageIdx = 0;

  const pageTabs = el('div', 'nb-page-tabs');
  pageTabs.setAttribute('role', 'group');
  pageTabs.setAttribute('aria-label', 'Pages in ' + activeDoc.title);
  pages.forEach((p, idx) => {
    const tab = el('button', 'nb-page-tab', `${p.label || `p.${p.pageNumber}`}`);
    tab.type = 'button';
    tab.setAttribute('aria-pressed', String(idx === state.selectedPageIdx));
    tab.setAttribute('aria-label', tab.textContent + ' · page ' + p.pageNumber + ' of ' + pages.length);
    tab.addEventListener('click', () => {
      state.selectedPageIdx = idx;
      renderCell1();
      preview.querySelector('.nb-page-tab[aria-pressed="true"]')?.focus({ preventScroll: true });
      syncEmbedHeight();
    });
    pageTabs.appendChild(tab);
  });
  preview.appendChild(pageTabs);

  const page = pages[state.selectedPageIdx];
  syncPublicCollection();
  if (page) {
    const where = activeDoc.title + ' · page ' + page.pageNumber + ' of ' + pages.length;
    preview.setAttribute('aria-label', where);
    preview.scrollTop = 0;
    message(where);
    renderDocumentPage(preview, page);
    const stripHost = el('div', 'nb-slide-strip');
    stripHost.id = 'nb-doc-slide-strip';
    preview.appendChild(stripHost);
    renderCell1ChunkStrip();
  }
  markCellDone(1, `${(performance.now() - t0).toFixed(1)} ms`);
}

function renderCell1ChunkStrip() {
  const stripHost = document.getElementById('nb-doc-slide-strip');
  if (!stripHost) return;
  clear(stripHost);
  const docs = getActiveDocuments();
  const activeDoc = docs.find(d => d.id === state.selectedDocId) || docs[0];
  const pages = activeDoc?.pages || [];
  const page = pages[state.selectedPageIdx];
  if (!activeDoc || !page) return;
  const pageChunks = (state.chunkResult?.chunks || []).filter(
    c => c.docId === activeDoc.id && c.pageNumber === page.pageNumber,
  );
  if (!pageChunks.length) return;
  stripHost.appendChild(el('span', 'nb-hint', `Page ${page.pageNumber} slice map (${state.strategy}):`));
  pageChunks.forEach((c, idx) => {
    const cls = c.tableSplit ? 'nb-slide-seg is-split' : c.hasTable ? 'nb-slide-seg is-table' : 'nb-slide-seg';
    const seg = el('span', cls, `c${idx + 1} [${c.startUtf16}..${c.endUtf16}]${c.hasTable ? (c.tableSplit ? ' SPLIT!' : ' TBL') : ''}`);
    stripHost.appendChild(seg);
  });
}

/* ==================== CELL 2: CHUNKING ==================== */
function renderHistogramSvg(host, result) {
  clear(host);
  const chunks = result?.chunks || [];
  if (!chunks.length) {
    host.appendChild(el('p', 'nb-hint', 'No chunks generated.'));
    return;
  }

  let bins = Array.isArray(result.histogramBins) && result.histogramBins.length
    ? result.histogramBins.map(b => ({
        label: b.label || b.range || `${b.min ?? ''}-${b.max ?? ''}`,
        count: Number(b.count ?? b.value ?? 0),
      }))
    : null;

  if (!bins) {
    const lengths = chunks.map(c => (c.text || '').length);
    const minL = Math.min(...lengths);
    const maxL = Math.max(...lengths, minL + 1);
    const numBins = 6;
    const step = Math.max(1, Math.ceil((maxL - minL + 1) / numBins));
    bins = Array.from({ length: numBins }, (_, i) => {
      const lo = minL + i * step;
      const hi = lo + step - 1;
      return {
        label: `${lo}..${hi}`,
        count: lengths.filter(len => len >= lo && (i === numBins - 1 ? len <= maxL : len <= hi)).length,
      };
    });
  }

  const W = 540;
  const H = 220;
  const pad = { l: 42, r: 18, t: 20, b: 42 };
  const plotW = W - pad.l - pad.r;
  const plotH = H - pad.t - pad.b;
  const maxC = Math.max(1, ...bins.map(b => b.count));

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Chunk length histogram' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  // Y gridlines
  for (let i = 0; i <= 4; i++) {
    const y = pad.t + plotH - (i / 4) * plotH;
    svg.appendChild(svgEl('line', { x1: pad.l, y1: y, x2: W - pad.r, y2: y, stroke: '#e0e0e0', 'stroke-width': 1 }));
    svg.appendChild(svgEl('text', {
      x: pad.l - 6,
      y: y + 4,
      'text-anchor': 'end',
      'font-size': 10.5,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#525252',
    }, Math.round((maxC * i) / 4)));
  }

  const slotW = plotW / bins.length;
  const barW = Math.max(14, slotW * 0.64);
  bins.forEach((b, idx) => {
    const x = pad.l + idx * slotW + (slotW - barW) / 2;
    const bh = (b.count / maxC) * plotH;
    const y = pad.t + plotH - bh;
    const rect = svgEl('rect', {
      x: x.toFixed(1),
      y: y.toFixed(1),
      width: barW.toFixed(1),
      height: Math.max(2, bh).toFixed(1),
      rx: 2,
      fill: '#002fa7',
    });
    rect.appendChild(svgEl('title', {}, `${b.label} chars: ${b.count} chunks`));
    svg.appendChild(rect);
    svg.appendChild(svgEl('text', {
      x: (x + barW / 2).toFixed(1),
      y: Math.max(13, y - 5).toFixed(1),
      'text-anchor': 'middle',
      'font-size': 11,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, b.count));
    svg.appendChild(svgEl('text', {
      x: (x + barW / 2).toFixed(1),
      y: H - 14,
      'text-anchor': 'middle',
      'font-size': 10,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#525252',
    }, b.label));
  });

  host.appendChild(svg);
}

function renderSpanViewer() {
  const viewer = document.getElementById('nb-span-viewer');
  const select = document.getElementById('nb-span-doc-select');
  if (!viewer || !select) return;

  const docs = getActiveDocuments();
  clear(select);
  for (const d of docs) {
    const opt = el('option', '', d.title);
    opt.value = d.id;
    select.appendChild(opt);
  }
  if (!docs.some(d => d.id === state.spanDocId)) {
    state.spanDocId = docs[0]?.id || '';
  }
  select.value = state.spanDocId;

  clear(viewer);
  const docChunks = (state.chunkResult?.chunks || []).filter(c => c.docId === state.spanDocId);
  if (!docChunks.length) {
    viewer.appendChild(el('p', 'nb-hint', 'No chunks in selected document.'));
    return;
  }

  docChunks.forEach((chunk, idx) => {
    const cls = ['nb-span-block', `nb-span-c${idx % 3}`];
    if (chunk.tableSplit) cls.push('nb-span-split');
    const card = el('div', cls.join(' '));

    const head = el('div', 'nb-span-head');
    head.appendChild(el('span', '', `${chunk.id} · p.${chunk.pageNumber} · [${chunk.startUtf16}..${chunk.endUtf16}] (${(chunk.rawText || chunk.text).length} raw ch)`));
    const badgeRow = el('span', 'nb-chip-row');
    if (chunk.contextualized && chunk.contextHeader) {
      badgeRow.appendChild(makeChip('Ctx Header', 'nb-chip-ikb'));
    }
    if (idx > 0 && chunk.overlapChars > 0) {
      badgeRow.appendChild(makeChip(`overlap ${chunk.overlapChars}c`, 'nb-chip-warm'));
    }
    if (chunk.tableSplit) {
      badgeRow.appendChild(makeChip('Table fragment · check the headings', 'nb-chip-coral'));
    } else if (chunk.hasTable) {
      badgeRow.appendChild(makeChip('Complete table', 'nb-chip-accent'));
    }
    head.appendChild(badgeRow);
    card.appendChild(head);

    if (chunk.contextualized && chunk.contextHeader) {
      card.appendChild(el('div', 'nb-ctx-header-preview', chunk.contextHeader));
    }

    const quote = el('div', 'nb-span-quote');
    const text = chunk.rawText || chunk.text || '';
    const formatPipeFragment = str => str.split('\n').map(line => {
      if (!/^\s*\|/.test(line)) return line;
      const cells = line.trim().replace(/^\|/, '').replace(/\|\s*$/, '').split('|').map(c => c.trim());
      if (cells.length && cells.every(c => /^:?-{3,}:?$/.test(c))) return '';
      return cells.filter(Boolean).join(' · ');
    }).filter((line, i, arr) => line !== '' || (i > 0 && arr[i - 1] !== '')).join('\n');
    const appendChunkSegment = (target, seg) => {
      const blocks = scanMarkdownTables(seg);
      let pos = 0;
      blocks.forEach(block => {
        if (block.start > pos) target.appendChild(document.createTextNode(formatPipeFragment(seg.slice(pos, block.start))));
        if (block.reason) {
          target.appendChild(document.createTextNode(formatPipeFragment(seg.slice(block.start, block.end))));
        } else {
          target.appendChild(renderSimpleTable(block.columns, block.rows, { evidence: true }));
        }
        pos = block.end;
      });
      if (pos < seg.length) target.appendChild(document.createTextNode(formatPipeFragment(seg.slice(pos))));
    };
    const ov = idx > 0 ? Math.min(text.length, Number(chunk.overlapChars || 0)) : 0;
    if (ov > 0) {
      const ovSpan = el('span', 'nb-overlap-text');
      ovSpan.title = 'Overlapped prefix carried from prior chunk';
      appendChunkSegment(ovSpan, text.slice(0, ov));
      quote.appendChild(ovSpan);
      appendChunkSegment(quote, text.slice(ov));
    } else {
      appendChunkSegment(quote, text);
    }
    card.appendChild(quote);
    if (chunk.hasTable || text.includes('|')) {
      const original = el('button', 'nb-btn nb-btn-sm', 'Open page ' + chunk.pageNumber + ' with headings');
      original.type = 'button';
      original.addEventListener('click', () => goToPage(chunk.docId, chunk.pageNumber, 'cell-chunking'));
      card.append(original);
    }
    viewer.appendChild(card);
  });
}

function runCell2() {
  const t0 = performance.now();
  const docs = getActiveDocuments();
  state.chunkResult = chunkDocuments(docs, {
    strategy: state.strategy,
    chunkSize: state.chunkSize,
    overlap: state.overlap,
    contextualHeaders: state.contextualHeaders,
  });

  renderCell1ChunkStrip();

  document.querySelectorAll('[data-strategy]').forEach(btn => {
    btn.setAttribute('aria-pressed', String(btn.dataset.strategy === state.strategy));
  });

  const stats = state.chunkResult.stats || {};
  const statsHost = document.getElementById('nb-chunk-stats');
  clear(statsHost);
  statsHost.append(
    makeChip(`${stats.totalChunks ?? state.chunkResult.chunks.length} chunks`, 'nb-chip-accent'),
    makeChip(`avg ${Math.round(stats.avgLength || 0)} chars`),
    makeChip(`min..max ${stats.minLength ?? 0}..${stats.maxLength ?? 0}`),
    makeChip(`tables w/ chunks: ${stats.tableCount ?? 0}`, 'nb-chip-ikb'),
    makeChip(
      stats.tableSplitCount ? `Table Splits: ${stats.tableSplitCount}!` : '0 Table Splits',
      stats.tableSplitCount ? 'nb-chip-coral' : 'nb-chip-accent',
    ),
  );

  renderHistogramSvg(document.getElementById('nb-chunk-hist'), state.chunkResult);
  renderSpanViewer();
  writeJsonDrawer(1, {
    collection: state.collection,
    activeDocuments: docs.length,
    totalPages: docs.reduce((s, d) => s + (d.pages?.length || 0), 0),
    selectedDocId: state.selectedDocId,
    structuredTables: state.tables.length,
  });
  writeJsonDrawer(2, {
    strategy: state.strategy,
    chunkSize: state.chunkSize,
    overlap: state.overlap,
    contextualHeaders: state.contextualHeaders,
    stats: state.chunkResult.stats,
    sampleChunks: (state.chunkResult.chunks || []).slice(0, 4).map(c => ({
      id: c.id,
      docId: c.docId,
      pageNumber: c.pageNumber,
      spanUtf16: [c.startUtf16, c.endUtf16],
      overlapChars: c.overlapChars,
      contextualized: c.contextualized,
      contextHeader: c.contextHeader,
      hasTable: c.hasTable,
      tableSplit: c.tableSplit,
    })),
  });
  markCellDone(2, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== CELL 3 & CELL 4: VECTORS + RETRIEVAL ==================== */
function renderVectorHeatmapSvg(host, indexResult, retrievalResult) {
  clear(host);
  const qVec = retrievalResult?.queryVector;
  const top3 = (retrievalResult?.selectedCandidates || []).slice(0, 3);
  if (!qVec || !indexResult?.vectors) {
    host.appendChild(el('p', 'nb-hint', 'Run retrieval to visualize 64-d vectors.'));
    return;
  }

  const chunkVecOf = chunkId => {
    const idx = indexResult.chunks.findIndex(c => c.id === chunkId);
    if (idx < 0) return null;
    const raw = indexResult.vectors[idx] || indexResult.vectors.get?.(chunkId);
    return raw?.vector || raw;
  };

  const rows = [{ label: 'Query ★', vec: qVec }];
  for (const c of top3) {
    const vec = chunkVecOf(c.id || c.chunkId);
    if (vec) rows.push({ label: `${c.id || c.chunkId}`, vec });
  }

  const dim = qVec.length || 64;
  const cellW = 7.4;
  const rowH = 28;
  const labelW = 224;
  const W = labelW + dim * cellW + 18;
  const H = 46 + rows.length * rowH + 30;

  const svg = svgEl('svg', { viewBox: `0 0 ${W.toFixed(0)} ${H}`, role: 'img', 'aria-label': '64-d normalized vector heatmap' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  const bands = [
    { label: 'Concept 0-15', start: 0, end: 16, col: '#4a6400' },
    { label: 'Unigram 16-47', start: 16, end: 48, col: '#002fa7' },
    { label: 'Trigram 48-63', start: 48, end: 64, col: '#c2410c' },
  ];
  bands.forEach(b => {
    const bx = labelW + b.start * cellW;
    const bw = (b.end - b.start) * cellW - 2;
    svg.appendChild(svgEl('line', { x1: bx.toFixed(1), y1: 20, x2: (bx + bw).toFixed(1), y2: 20, stroke: b.col, 'stroke-width': 2 }));
    svg.appendChild(svgEl('text', {
      x: (bx + bw / 2).toFixed(1),
      y: 15,
      'text-anchor': 'middle',
      'font-size': 11.5,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: b.col,
    }, b.label));
  });

  const colorFor = v => {
    const clamp = Math.max(-0.5, Math.min(0.5, v));
    const norm = Math.abs(clamp) / 0.5;
    if (clamp >= 0) {
      const r = Math.round(255 - norm * 255);
      const g = Math.round(255 - norm * (255 - 47));
      const b = Math.round(255 - norm * (255 - 167));
      return `rgb(${r},${g},${b})`;
    }
    const r = Math.round(255 - norm * (255 - 194));
    const g = Math.round(255 - norm * (255 - 65));
    const b = Math.round(255 - norm * (255 - 12));
    return `rgb(${r},${g},${b})`;
  };

  const featNames = indexResult?.featureNames || retrievalResult?.featureNames || [];
  const topCand = top3[0];
  const topCandVec = topCand ? chunkVecOf(topCand.id || topCand.chunkId) : null;
  const readout = document.getElementById('nb-vec-dim-readout');

  rows.forEach((row, rIdx) => {
    const y = 28 + rIdx * rowH;
    svg.appendChild(svgEl('text', {
      x: labelW - 8,
      y: y + 17,
      'text-anchor': 'end',
      'font-size': 11.5,
      'font-weight': rIdx === 0 ? 750 : 600,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: rIdx === 0 ? '#002fa7' : '#0a0a0a',
    }, row.label));

    for (let d = 0; d < dim; d++) {
      const val = Number(row.vec[d] || 0);
      const cell = svgEl('rect', {
        x: (labelW + d * cellW).toFixed(1),
        y: y + 3,
        width: (cellW - 0.8).toFixed(1),
        height: rowH - 6,
        rx: 1.5,
        fill: colorFor(val),
        class: 'nb-vec-cell-hit',
      });
      const fLabel = featNames[d] || (d < 16 ? `concept-${d}` : d < 48 ? `uni-${d}` : `tri-${d}`);
      cell.appendChild(svgEl('title', {}, `${row.label} [d${d} ${fLabel}] = ${val.toFixed(4)}`));
      cell.addEventListener('click', () => {
        if (!readout) return;
        const qv = Number(qVec[d] || 0);
        const cv = Number(topCandVec ? topCandVec[d] : val);
        const prod = qv * cv;
        readout.textContent = `dim d${d} (${fLabel}): Query=${qv.toFixed(4)} · Top-1=${cv.toFixed(4)} · dot contribution q·c = ${prod >= 0 ? '+' : ''}${prod.toFixed(5)}`;
      });
      svg.appendChild(cell);
    }
  });

  [0, 16, 32, 48, dim - 1].forEach(d => {
    svg.appendChild(svgEl('text', {
      x: (labelW + d * cellW + 3).toFixed(1),
      y: H - 10,
      'text-anchor': 'middle',
      'font-size': 9.5,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#525252',
    }, `d${d}`));
  });
  host.appendChild(svg);
}

function renderPcaScatterSvg(host, indexResult, retrievalResult) {
  clear(host);
  const pts = indexResult?.pca2d || [];
  const qPt = retrievalResult?.queryPca2d;
  if (!pts.length) {
    host.appendChild(el('p', 'nb-hint', 'No PCA coordinates available.'));
    return;
  }

  const allX = pts.map(p => p.x).concat(qPt ? [qPt.x] : []);
  const allY = pts.map(p => p.y).concat(qPt ? [qPt.y] : []);
  const minX = Math.min(...allX);
  const maxX = Math.max(...allX, minX + 1e-4);
  const minY = Math.min(...allY);
  const maxY = Math.max(...allY, minY + 1e-4);

  const W = 540;
  const H = 290;
  const pad = { l: 44, r: 22, t: 24, b: 58 };
  const mapX = x => pad.l + ((x - minX) / (maxX - minX)) * (W - pad.l - pad.r);
  const mapY = y => H - pad.b - ((y - minY) / (maxY - minY)) * (H - pad.t - pad.b);
  const pv = indexResult?.pcaVariance || {};

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': '2D PCA vector scatter plot' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));
  svg.appendChild(svgEl('line', { x1: pad.l, y1: (H - pad.b + pad.t) / 2, x2: W - pad.r, y2: (H - pad.b + pad.t) / 2, stroke: '#d4d4d2', 'stroke-dasharray': '4 4' }));
  svg.appendChild(svgEl('line', { x1: (W + pad.l - pad.r) / 2, y1: pad.t, x2: (W + pad.l - pad.r) / 2, y2: H - pad.b, stroke: '#d4d4d2', 'stroke-dasharray': '4 4' }));
  svg.appendChild(svgEl('text', {
    x: ((W + pad.l - pad.r) / 2).toFixed(1),
    y: H - 40,
    'text-anchor': 'middle',
    'font-size': 10,
    'font-weight': 650,
    'font-family': 'Cascadia Code, Consolas, monospace',
    fill: '#525252',
  }, `PC1 (${pv.pc1Pct ?? '-'}% var)`));
  svg.appendChild(svgEl('text', {
    x: 13,
    y: ((H - pad.b + pad.t) / 2).toFixed(1),
    'text-anchor': 'middle',
    transform: `rotate(-90 13 ${((H - pad.b + pad.t) / 2).toFixed(1)})`,
    'font-size': 10,
    'font-weight': 650,
    'font-family': 'Cascadia Code, Consolas, monospace',
    fill: '#525252',
  }, `PC2 (${pv.pc2Pct ?? '-'}% var)`));

  const topIds = new Map(
    (retrievalResult?.selectedCandidates || []).map((c, idx) => [c.id || c.chunkId, idx + 1]),
  );

  // Neighbor rays
  if (qPt) {
    const qx = mapX(qPt.x);
    const qy = mapY(qPt.y);
    for (const p of pts) {
      if (!topIds.has(p.chunkId)) continue;
      svg.appendChild(svgEl('line', {
        x1: qx.toFixed(1),
        y1: qy.toFixed(1),
        x2: mapX(p.x).toFixed(1),
        y2: mapY(p.y).toFixed(1),
        stroke: '#047857',
        'stroke-width': 1.5,
        'stroke-dasharray': '4 3',
        opacity: 0.75,
      }));
    }
  }

  for (const p of pts) {
    const px = mapX(p.x);
    const py = mapY(p.y);
    const rank = topIds.get(p.chunkId);
    const fill = COLLECTION_COLORS[p.collection] || COLLECTION_COLORS.custom;
    if (rank) {
      svg.appendChild(svgEl('circle', {
        cx: px.toFixed(1),
        cy: py.toFixed(1),
        r: 9,
        fill: 'none',
        stroke: '#047857',
        'stroke-width': 2,
      }));
    }
    const dot = svgEl('circle', {
      cx: px.toFixed(1),
      cy: py.toFixed(1),
      r: rank ? 5.5 : 4,
      fill,
      opacity: rank ? 1 : 0.72,
    });
    dot.appendChild(svgEl('title', {}, `${p.chunkId} (${p.collection}, ${p.fiscalPeriod || 'n/a'})${rank ? ` — Top #${rank}` : ''}`));
    svg.appendChild(dot);
    if (rank) {
      svg.appendChild(svgEl('text', {
        x: (px + 10).toFixed(1),
        y: (py + 3).toFixed(1),
        'font-size': 10.5,
        'font-weight': 750,
        'font-family': 'Cascadia Code, Consolas, monospace',
        fill: '#0a0a0a',
      }, `#${rank}`));
    }
  }

  if (qPt) {
    const qx = mapX(qPt.x);
    const qy = mapY(qPt.y);
    const star = svgEl('text', {
      x: qx.toFixed(1),
      y: (qy + 6).toFixed(1),
      'text-anchor': 'middle',
      'font-size': 18,
      fill: '#c2410c',
      'font-weight': 800,
    }, '★');
    star.appendChild(svgEl('title', {}, `Active Query (${qPt.x.toFixed(2)}, ${qPt.y.toFixed(2)})`));
    svg.appendChild(star);
  }

  // 2-row compact legend across all 6 domains + Active Query
  const legendItems = [
    ['financial', COLLECTION_COLORS.financial],
    ['anyscale', COLLECTION_COLORS.anyscale],
    ['systems', COLLECTION_COLORS.systems],
    ['multimodal', COLLECTION_COLORS.multimodal],
    ['hardware', COLLECTION_COLORS.hardware],
    ['policy', COLLECTION_COLORS.policy],
    ['★ Query', '#c2410c'],
  ];
  legendItems.forEach(([label, col], idx) => {
    const row = Math.floor(idx / 4);
    const colIdx = idx % 4;
    const lx = pad.l + colIdx * 124;
    const ly = H - 24 + row * 15;
    svg.appendChild(svgEl('circle', { cx: lx, cy: ly, r: 4, fill: col }));
    svg.appendChild(svgEl('text', {
      x: lx + 8,
      y: ly + 3.5,
      'font-size': 10,
      'font-family': 'Manrope, sans-serif',
      'font-weight': 650,
      fill: '#0a0a0a',
    }, label));
  });

  host.appendChild(svg);
}

function runCell3() {
  const t0 = performance.now();
  state.indexResult = buildVectorIndex(state.chunkResult.chunks);
  renderAnswerReuse();

  const statsHost = document.getElementById('nb-vector-stats');
  clear(statsHost);
  statsHost.append(
    makeChip(`${state.indexResult.dim}-d L2 vectors`, 'nb-chip-accent'),
    makeChip(`${state.indexResult.vocabSize} vocab terms`),
    makeChip(`avgdl: ${fmtNum(state.indexResult.avgdl, 1)} tokens`),
    makeChip(`${state.indexResult.chunks.length} indexed chunks`, 'nb-chip-ikb'),
  );
  updateRailMeta(3, `${state.indexResult.dim}-d · ${state.indexResult.chunks.length} ch`);
  markCellDone(3, `${(performance.now() - t0).toFixed(1)} ms`);
}

function renderScoreBreakdownSvg(host, candidates) {
  clear(host);
  if (!candidates.length) {
    host.appendChild(el('p', 'nb-hint', 'No matching candidates under current filters.'));
    return;
  }

  const rowH = 38;
  const W = 820;
  const H = 36 + candidates.length * rowH + 28;
  const leftW = 210;
  const maxBarW = W - leftW - 95;
  const maxScore = Math.max(0.01, ...candidates.map(c => Number(c.finalScore || 0)));

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Retrieval score breakdown' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  const rrfK = Number(state.rrfK || 60);
  const isHybrid = state.mode === 'hybrid' || state.mode === 'hybrid-rerank';

  candidates.forEach((c, idx) => {
    const y = 26 + idx * rowH;
    const idLabel = `${c.id || c.chunkId} (${c.fiscalPeriod || c.collection})`;
    svg.appendChild(svgEl('text', {
      x: leftW - 10,
      y: y + 18,
      'text-anchor': 'end',
      'font-size': 10.5,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, idLabel.slice(0, 29)));

    const totalScore = Math.max(0.0001, Number(c.finalScore || 0));
    const totalW = Math.max(4, (totalScore / maxScore) * maxBarW);
    const boost = Math.max(0, Number(c.rerankBoost || 0));
    const denseRrf = isHybrid && c.fusionRanks?.dense ? 1 / (rrfK + c.fusionRanks.dense) : 0;
    const bm25Rrf = isHybrid && c.fusionRanks?.bm25 ? 1 / (rrfK + c.fusionRanks.bm25) : 0;
    const rrfSum = denseRrf + bm25Rrf;

    if (isHybrid && rrfSum > 0) {
      const basePart = Math.max(0, totalScore - boost);
      const denseVal = basePart * (denseRrf / rrfSum);
      const bm25Val = basePart * (bm25Rrf / rrfSum);
      const dW = (denseVal / totalScore) * totalW;
      const bW = (bm25Val / totalScore) * totalW;
      const rW = Math.max(0, totalW - dW - bW);

      const rDense = svgEl('rect', { x: leftW, y: y + 6, width: dW.toFixed(1), height: 18, rx: 2, fill: '#002fa7' });
      rDense.appendChild(svgEl('title', {}, `Dense RRF (rank #${c.rankDense}): ${fmtNum(denseVal, 4)}`));
      svg.appendChild(rDense);

      if (bW > 0.5) {
        const rBm = svgEl('rect', { x: (leftW + dW).toFixed(1), y: y + 6, width: bW.toFixed(1), height: 18, rx: 2, fill: '#047857' });
        rBm.appendChild(svgEl('title', {}, `BM25 RRF (rank #${c.rankBm25}): ${fmtNum(bm25Val, 4)}`));
        svg.appendChild(rBm);
      }
      if (rW > 0.5) {
        const rRerank = svgEl('rect', { x: (leftW + dW + bW).toFixed(1), y: y + 6, width: rW.toFixed(1), height: 18, rx: 2, fill: '#334268' });
        rRerank.appendChild(svgEl('title', {}, `Rerank delta: +${fmtNum(boost, 4)}`));
        svg.appendChild(rRerank);
      }
    } else {
      const basePart = Math.max(0, totalScore - boost);
      const baseW = (basePart / totalScore) * totalW;
      const boostW = Math.max(0, totalW - baseW);
      const r1 = svgEl('rect', { x: leftW, y: y + 6, width: baseW.toFixed(1), height: 18, rx: 2, fill: state.mode === 'bm25' ? '#047857' : '#002fa7' });
      r1.appendChild(svgEl('title', {}, `Base rank score: ${fmtNum(basePart, 4)}`));
      svg.appendChild(r1);
      if (boostW > 0.5) {
        const r2 = svgEl('rect', { x: (leftW + baseW).toFixed(1), y: y + 6, width: boostW.toFixed(1), height: 18, rx: 2, fill: '#334268' });
        r2.appendChild(svgEl('title', {}, `Rerank boost: +${fmtNum(boost, 4)}`));
        svg.appendChild(r2);
      }
    }

    svg.appendChild(svgEl('text', {
      x: (leftW + totalW + 8).toFixed(1),
      y: y + 19,
      'font-size': 11,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, fmtNum(c.finalScore, 4)));
  });

  svg.appendChild(svgEl('rect', { x: leftW, y: H - 18, width: 10, height: 10, rx: 2, fill: '#002fa7' }));
  svg.appendChild(svgEl('text', { x: leftW + 14, y: H - 9, 'font-size': 10, fill: '#525252' }, 'Dense RRF'));
  svg.appendChild(svgEl('rect', { x: leftW + 96, y: H - 18, width: 10, height: 10, rx: 2, fill: '#047857' }));
  svg.appendChild(svgEl('text', { x: leftW + 110, y: H - 9, 'font-size': 10, fill: '#525252' }, 'BM25 RRF'));
  svg.appendChild(svgEl('rect', { x: leftW + 188, y: H - 18, width: 10, height: 10, rx: 2, fill: '#334268' }));
  svg.appendChild(svgEl('text', { x: leftW + 202, y: H - 9, 'font-size': 10, fill: '#525252' }, 'Rerank Δ'));
  host.appendChild(svg);
}

function renderRankSlopegraphSvg(host, ret) {
  if (!host) return;
  clear(host);
  const cands = (ret?.selectedCandidates || []).slice(0, 6);
  if (!cands.length) {
    host.appendChild(el('p', 'nb-hint', 'No candidates available for rank slopegraph.'));
    return;
  }
  const W = 540;
  const H = 225;
  const rails = [
    { x: 110, label: 'Dense Rank' },
    { x: 270, label: 'BM25 Rank' },
    { x: 430, label: 'Fused Final' },
  ];
  const colors = ['#002fa7', '#047857', '#334268', '#c2410c', '#0e6b82', '#9333ea'];
  const maxRank = Math.max(8, ...cands.map(c => Math.max(c.rankDense || 1, c.rankBm25 || 1, c.rankHybrid || 1)));
  const mapY = r => 36 + ((Math.min(maxRank, Math.max(1, r)) - 1) / Math.max(1, maxRank - 1)) * (H - 58);

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Rank-flow slopegraph' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  rails.forEach(r => {
    svg.appendChild(svgEl('line', { x1: r.x, y1: 28, x2: r.x, y2: H - 16, stroke: '#d4d4d2', 'stroke-width': 1.5 }));
    svg.appendChild(svgEl('text', { x: r.x, y: 18, 'text-anchor': 'middle', 'font-size': 10.5, 'font-weight': 750, 'font-family': 'Manrope, sans-serif', fill: '#0a0a0a' }, r.label));
  });

  cands.forEach((c, idx) => {
    const col = colors[idx % colors.length];
    const rD = c.rankDense || maxRank;
    const rB = c.rankBm25 || maxRank;
    const rF = c.rankHybrid || (idx + 1);
    const pts = `${rails[0].x},${mapY(rD).toFixed(1)} ${rails[1].x},${mapY(rB).toFixed(1)} ${rails[2].x},${mapY(rF).toFixed(1)}`;
    svg.appendChild(svgEl('polyline', { points: pts, fill: 'none', stroke: col, 'stroke-width': 2.2, opacity: 0.9 }));
    [rD, rB, rF].forEach((rk, ri) => {
      const cx = rails[ri].x;
      const cy = mapY(rk);
      const dot = svgEl('circle', { cx, cy: cy.toFixed(1), r: 4.5, fill: col, stroke: '#ffffff', 'stroke-width': 1.5 });
      dot.appendChild(svgEl('title', {}, `${c.docId} ${rails[ri].label}: #${rk}`));
      svg.appendChild(dot);
    });
    svg.appendChild(svgEl('text', {
      x: rails[2].x + 10,
      y: (mapY(rF) + 3.5).toFixed(1),
      'font-size': 9.5,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: col,
    }, `#${idx + 1} ${c.docId.slice(0, 14)}`));
  });
  host.appendChild(svg);
}

function renderBm25SaturationSvg(host, indexResult, k1, b) {
  if (!host) return;
  clear(host);
  const W = 540;
  const H = 225;
  const pad = { l: 42, r: 20, t: 24, b: 36 };
  const plotW = W - pad.l - pad.r;
  const plotH = H - pad.t - pad.b;
  const sat = (tf, k) => (tf * (k + 1)) / (tf + k * (1 - b + b * 1.0));
  const maxY = Math.max(2.6, sat(12, Math.max(k1, 2.0)));

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Okapi BM25 TF saturation curve' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));
  svg.appendChild(svgEl('line', { x1: pad.l, y1: pad.t, x2: pad.l, y2: H - pad.b, stroke: '#d4d4d2' }));
  svg.appendChild(svgEl('line', { x1: pad.l, y1: H - pad.b, x2: W - pad.r, y2: H - pad.b, stroke: '#d4d4d2' }));

  const mapX = tf => pad.l + ((tf - 1) / 11) * plotW;
  const mapY = v => H - pad.b - (v / maxY) * plotH;

  const drawCurve = (k, stroke, dash = '') => {
    const d = [];
    for (let tf = 1; tf <= 12; tf++) {
      d.push(`${tf === 1 ? 'M' : 'L'} ${mapX(tf).toFixed(1)},${mapY(sat(tf, k)).toFixed(1)}`);
    }
    const p = svgEl('path', { d: d.join(' '), fill: 'none', stroke, 'stroke-width': dash ? 1.8 : 2.8 });
    if (dash) p.setAttribute('stroke-dasharray', dash);
    svg.appendChild(p);
  };
  drawCurve(0.6, '#7a4f0e', '4 3');
  drawCurve(k1, '#047857');
  svg.appendChild(svgEl('text', { x: pad.l + 8, y: 18, 'font-size': 10.5, 'font-weight': 750, 'font-family': 'Cascadia Code, Consolas, monospace', fill: '#047857' }, `Active k1=${k1.toFixed(1)} · b=${b.toFixed(2)} (ceiling ${(k1 + 1).toFixed(1)})`));
  svg.appendChild(svgEl('text', { x: W - pad.r, y: 18, 'text-anchor': 'end', 'font-size': 10, 'font-family': 'Cascadia Code, Consolas, monospace', fill: '#7a4f0e' }, 'Tight k1=0.6 ref'));
  [1, 3, 6, 9, 12].forEach(tf => {
    svg.appendChild(svgEl('text', { x: mapX(tf).toFixed(1), y: H - 14, 'text-anchor': 'middle', 'font-size': 9.5, 'font-family': 'Cascadia Code, Consolas, monospace', fill: '#525252' }, `tf=${tf}`));
  });
  host.appendChild(svg);
}

function renderTransformPanel(host, ret) {
  if (!host) return;
  clear(host);
  const qt = ret?.queryTransform || transformQueryPipeline(state.query, {
    rewrite: state.queryRewrite,
    hyde: state.hyde,
    multiQuery: state.multiQuery,
    periodFilter: state.periodFilter,
  });

  const head = el('div', 'nb-subcard-head');
  head.append(
    el('h3', '', 'Query Transformation & Expansion Pipeline'),
    el('span', 'nb-hint', `Intent: ${qt.intent || 'general'} · Detected period: ${qt.detectedPeriod || 'none'}`),
  );
  host.appendChild(head);

  const metaRow = el('div', 'nb-transform-row');
  metaRow.append(
    makeChip(`Original (${qt.originalQuery?.length || 0} ch)`),
    makeChip(`Rewrite: ${state.queryRewrite ? 'ON' : 'OFF'}`, state.queryRewrite ? 'nb-chip-accent' : ''),
    makeChip(`HyDE: ${state.hyde ? 'ON' : 'OFF'}`, state.hyde ? 'nb-chip-indigo' : ''),
    makeChip(`Multi-Query: ${qt.expandedQueries?.length || 1}x`, state.multiQuery ? 'nb-chip-ikb' : ''),
    makeChip(`Filter: ${qt.activeFilters?.periodFilter || 'all'} / ${state.collection}`),
  );
  host.appendChild(metaRow);

  const lines = [
    `resolvedQuery: "${qt.resolvedQuery}"`,
    `expandedTerms: [${(qt.expandedTerms || []).join(', ')}]`,
  ];
  if (Array.isArray(qt.expandedQueries) && qt.expandedQueries.length > 1) {
    lines.push('multiQueryVariants:');
    qt.expandedQueries.forEach((vq, idx) => lines.push(`  (${idx + 1}) ${vq}`));
  }
  if (qt.hydeHypothesis) {
    lines.push(`hydeHypothesis: "${qt.hydeHypothesis}"`);
  }
  host.appendChild(el('pre', 'nb-pre', lines.join('\n')));

  if (ret?.transformShift) {
    const ts = ret.transformShift;
    const bars = [
      ['Baseline', Number(ts.baselineCosine || 0), '#737373'],
      ['Rewrite', Number(ts.rewriteCosine || 0), '#047857'],
      ['Multi-Query', Number(ts.multiQueryCosine || 0), '#002fa7'],
      ['HyDE', Number(ts.hydeCosine || 0), '#334268'],
    ];
    const maxC = Math.max(0.15, ...bars.map(b => b[1]));
    const sw = 680;
    const sh = 96;
    const svg = svgEl('svg', { viewBox: `0 0 ${sw} ${sh}`, role: 'img', 'aria-label': 'Query transform cosine comparison' });
    svg.appendChild(svgEl('rect', { x: 0, y: 0, width: sw, height: sh, fill: '#ffffff' }));
    bars.forEach(([lbl, val, fill], i) => {
      const y = 8 + i * 21;
      const bw = Math.max(3, (val / maxC) * (sw - 190));
      svg.appendChild(svgEl('text', { x: 88, y: y + 12, 'text-anchor': 'end', 'font-size': 10, 'font-weight': 700, 'font-family': 'Cascadia Code, Consolas, monospace', fill: '#0a0a0a' }, lbl));
      svg.appendChild(svgEl('rect', { x: 96, y: y + 2, width: bw.toFixed(1), height: 13, rx: 2, fill }));
      svg.appendChild(svgEl('text', { x: (102 + bw).toFixed(1), y: y + 12, 'font-size': 10, 'font-weight': 700, 'font-family': 'Cascadia Code, Consolas, monospace', fill: '#0a0a0a' }, `cos=${val.toFixed(4)}`));
    });
    const hostSvg = el('div', 'nb-svg-host nb-mt');
    hostSvg.appendChild(svg);
    host.appendChild(hostSvg);
  }
}

function renderChunkMathDrawer(host, ret) {
  if (!host) return;
  clear(host);
  const pool = [
    ...(ret?.selectedCandidates || []),
    ...(ret?.hybridRanking || []),
    ...(ret?.denseRanking || []),
    ...(ret?.bm25Ranking || []),
  ];
  const byId = new Map();
  for (const item of pool) {
    const cid = item?.id || item?.chunkId;
    if (cid && !byId.has(cid)) byId.set(cid, item);
  }
  const activeId = (state.inspectedChunkId && byId.has(state.inspectedChunkId))
    ? state.inspectedChunkId
    : (ret?.selectedCandidates?.[0]?.id || ret?.selectedCandidates?.[0]?.chunkId || '');
  const candidate = byId.get(activeId);

  const head = el('div', 'nb-subcard-head');
  head.append(
    el('h3', '', 'How this passage ranked'),
    el('span', 'nb-hint', candidate ? `Inspecting ${candidate.id || candidate.chunkId}` : 'No chunk selected'),
  );
  host.appendChild(head);

  if (candidate) host.append(pageButton(candidate, 'cell-retrieval'));
  if (!candidate) {
    host.appendChild(el('p', 'nb-hint', 'Run retrieval to inspect per-term Okapi BM25, 64-d signed dense cosine dimensions, and RRF math.'));
    return;
  }

  const cid = candidate.id || candidate.chunkId;
  const source = isPublicProjectCollection()
    ? PROJECT_SOURCE_DOCUMENTS.find(doc => doc.id === candidate.docId)?.source
    : null;
  if (source) {
    const sourceNote = el('p', 'nb-hint', 'Read the original for this summary: ');
    sourceNote.appendChild(makeOriginalSourceLink(source));
    host.appendChild(sourceNote);
  }
  const candidateVec = candidate.vector || state.indexResult?.vectors?.get?.(cid) || null;
  const math = explainCandidateMath(
    candidate,
    (ret?.queryTokens || []).map(t => t.term),
    state.indexResult?.chunks?.length || 1,
    state.indexResult?.avgdl || 1,
    {
      queryVector: ret?.queryVector,
      candidateVector: candidateVec,
      featureNames: ret?.featureNames || state.indexResult?.featureNames,
    },
  );

  const chips = el('div', 'nb-chip-row');
  chips.append(
    makeChip(`${math.docId} p.${math.pageNumber}`, 'nb-chip-accent'),
    makeChip(`period: ${math.fiscalPeriod}`),
    makeChip(`len=${math.docLength} / avgdl=${math.avgdl} (N=${math.totalDocs})`),
    makeChip(`BM25=${fmtNum(math.bm25Total, 4)}`, 'nb-chip-ikb'),
    makeChip(`Dense cos=${fmtNum(math.denseCosine, 4)}`, 'nb-chip-indigo'),
    makeChip(`Rerank +${fmtNum(math.rerankDelta.boost, 4)} (word match +${fmtNum(math.rerankDelta.lexical || 0, 4)}) → final ${fmtNum(math.rerankDelta.finalScore, 4)}`),
  );
  host.appendChild(chips);
  host.appendChild(el('p', 'nb-hint', `RRF Equation: ${math.rrfEquation} (rankDense=${math.rerankDelta.rankDense ?? '-'}, rankBm25=${math.rerankDelta.rankBm25 ?? '-'}, rankHybrid=${math.rerankDelta.rankHybrid ?? '-'}, delta=${math.rerankDelta.rankDeltaFromDense ?? 0})`));

  if (math.bm25Terms.length) {
    const wrap = el('div', 'nb-math-table-wrap');
    const tbl = el('table', 'nb-math-table');
    const thead = el('thead');
    const htr = el('tr');
    for (const h of ['Query Term', 'tf', 'df', 'IDF', 'Length Norm', 'tfNorm', 'BM25 Contrib']) {
      htr.appendChild(el('th', '', h));
    }
    thead.appendChild(htr);
    tbl.appendChild(thead);
    const tbody = el('tbody');
    for (const t of math.bm25Terms) {
      const tr = el('tr');
      tr.append(
        el('td', '', t.term),
        el('td', '', t.tf),
        el('td', '', t.df),
        el('td', '', fmtNum(t.idf, 4)),
        el('td', '', fmtNum(t.normFactor, 4)),
        el('td', '', fmtNum(t.tfNorm, 4)),
        el('td', '', fmtNum(t.bm25Contrib, 4)),
      );
      tbody.appendChild(tr);
    }
    tbl.appendChild(tbody);
    wrap.appendChild(tbl);
    host.appendChild(wrap);
  }

  if (math.denseTopDims.length) {
    const dimChips = el('div', 'nb-chip-row nb-mt');
    dimChips.appendChild(el('span', 'nb-hint', 'Top Dense Subspace Dots:'));
    for (const d of math.denseTopDims) {
      dimChips.appendChild(makeChip(`d${d.dim}(${d.label}): q=${d.queryVal} × c=${d.chunkVal} = ${d.dotContrib}`));
    }
    host.appendChild(dimChips);
  }
}

function renderRankColumns(host, res) {
  clear(host);
  const cols = [
    { title: '1. Dense Cosine Only', list: res.denseRanking || [], scoreKey: 'denseScore', showDelta: false },
    { title: '2. Lexical BM25 Only', list: res.bm25Ranking || [], scoreKey: 'bm25Score', showDelta: false },
    { title: '3. Hybrid RRF + Rerank', list: res.hybridRanking || [], scoreKey: 'finalScore', showDelta: true },
  ];

  const activeId = state.inspectedChunkId || (res.selectedCandidates?.[0]?.id || res.selectedCandidates?.[0]?.chunkId || '');

  cols.forEach(col => {
    const box = el('section', 'nb-rank-col');
    box.appendChild(el('h3', '', col.title));
    const slice = col.list.slice(0, state.topK);
    if (!slice.length) {
      box.appendChild(el('p', 'nb-hint', 'No ranked chunks.'));
    }
    slice.forEach((cand, idx) => {
      const cid = cand.id || cand.chunkId;
      const isInspected = cid && cid === activeId;
      const card = el('div', `nb-rank-card is-clickable${isInspected ? ' is-inspected' : ''}`);
      card.setAttribute('tabindex', '0');
      card.setAttribute('role', 'button');
      card.dataset.chunk = cid;
      card.setAttribute('aria-label', col.title + ' · result ' + (idx + 1) +
        ' · ' + cand.docId + ' · page ' + cand.pageNumber + ' · inspect ranking');
      card.setAttribute('aria-pressed', String(Boolean(isInspected)));
      const inspectCard = () => {
        state.inspectedChunkId = cid;
        host.querySelectorAll('[data-chunk]').forEach(other => {
          const match = other.dataset.chunk === cid;
          other.setAttribute('aria-pressed', String(match));
          other.classList.toggle('is-inspected', match);
        });
        message('Inspecting ' + cand.docId + ' · page ' + cand.pageNumber + ' · ' + cid);
        renderChunkMathDrawer(document.getElementById('nb-chunk-math-drawer'), res);
      };
      card.addEventListener('click', inspectCard);
      card.addEventListener('keydown', ev => {
        if (ev.key === 'Enter' || ev.key === ' ') {
          ev.preventDefault();
          inspectCard();
        }
      });

      const top = el('div', 'nb-rank-top');
      top.appendChild(el('span', '', `#${idx + 1} · ${cand.docId} p.${cand.pageNumber}`));

      if (col.showDelta && Number.isFinite(cand.rankDeltaFromDense)) {
        const d = cand.rankDeltaFromDense;
        const deltaText = d > 0 ? `#${cand.rankDense} → #${cand.rankHybrid} (+${d})` : d < 0 ? `#${cand.rankDense} ↓ #${cand.rankHybrid} (${d})` : `= #${cand.rankHybrid}`;
        const deltaCls = d > 0 ? 'delta-up' : d < 0 ? 'delta-down' : 'delta-same';
        top.appendChild(el('span', deltaCls, deltaText));
      } else {
        const sc = cand[col.scoreKey] ?? cand.finalScore ?? cand.score ?? 0;
        top.appendChild(el('span', '', `score ${fmtNum(sc, 3)}`));
      }
      card.appendChild(top);
      card.appendChild(el('div', 'nb-hint', `${cand.fiscalPeriod || cand.collection} · chunk ${cid}`));
      const raw = cand.rawText ?? cand.text ?? '';
      const summary = tableRowPreview(raw, cand.tableSplit);
      const content = (summary || raw).replace(/\s+/g, ' ').trim();
      const snippet = content.length > 150 ? content.slice(0, 149) + '…' : content;
      if (cand.tableSplit) card.append(el('span', 'nb-source-warning', 'Table fragment'));
      if (summary) card.append(el('span', 'nb-hint', 'First row preview'));
      card.appendChild(el('p', 'nb-rank-snippet', snippet));
      box.appendChild(card);
    });
    host.appendChild(box);
  });
}

function renderCosineDotHeatbarSvg(host, indexResult, retrievalResult) {
  if (!host) return;
  clear(host);
  const data = buildCosineHeatbarData(
    retrievalResult?.queryVector,
    retrievalResult?.selectedCandidates || [],
    indexResult,
    8,
  );
  if (!data.dims.length || !data.candidates.length) {
    host.appendChild(el('p', 'nb-hint', 'Run retrieval to inspect per-dimension cosine dot-product contributions.'));
    return;
  }

  const labelW = 154;
  const cellW = 72;
  const tailW = 86;
  const rowH = 30;
  const topY = 44;
  const W = labelW + data.dims.length * cellW + tailW;
  const H = topY + (data.candidates.length + 1) * rowH + 26;

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Query vs Top-K cosine dot-product heatbar' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  // Column dimension headers
  data.dims.forEach((d, cIdx) => {
    const cx = labelW + cIdx * cellW + cellW / 2;
    const shortLbl = d.label.replace(/^c\d+:/, '').slice(0, 11);
    svg.appendChild(svgEl('text', {
      x: cx.toFixed(1),
      y: 19,
      'text-anchor': 'middle',
      'font-size': 9.8,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, shortLbl));
    svg.appendChild(svgEl('text', {
      x: cx.toFixed(1),
      y: 33,
      'text-anchor': 'middle',
      'font-size': 9.5,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#525252',
    }, `d${d.dim}`));
  });
  svg.appendChild(svgEl('text', {
    x: (labelW + data.dims.length * cellW + 10).toFixed(1),
    y: 26,
    'font-size': 10.5,
    'font-weight': 700,
    'font-family': 'Cascadia Code, Consolas, monospace',
    fill: '#002fa7',
  }, 'cos(q, c)'));

  const maxDot = Math.max(
    0.02,
    ...data.candidates.flatMap(cand => cand.cells.map(cell => Math.abs(cell.dotContrib))),
  );

  // Query weight baseline row
  svg.appendChild(svgEl('text', {
    x: labelW - 10,
    y: topY + 19,
    'text-anchor': 'end',
    'font-size': 11,
    'font-weight': 750,
    'font-family': 'Cascadia Code, Consolas, monospace',
    fill: '#002fa7',
  }, 'Query ★ vector'));
  data.dims.forEach((d, cIdx) => {
    const x = labelW + cIdx * cellW + 3;
    const y = topY + 4;
    const r = svgEl('rect', { x, y, width: cellW - 6, height: rowH - 8, rx: 4, fill: '#eef3ff', stroke: '#bfd0f7' });
    svg.appendChild(r);
    svg.appendChild(svgEl('text', {
      x: (x + (cellW - 6) / 2).toFixed(1),
      y: y + 15,
      'text-anchor': 'middle',
      'font-size': 10,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#002fa7',
    }, fmtNum(d.queryVal, 2)));
  });

  // Top-K candidate dot-product rows
  data.candidates.forEach((cand, rIdx) => {
    const y = topY + (rIdx + 1) * rowH;
    svg.appendChild(svgEl('text', {
      x: labelW - 10,
      y: y + 19,
      'text-anchor': 'end',
      'font-size': 10.5,
      'font-weight': 650,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, `#${cand.rank} ${cand.docId}`.slice(0, 21)));

    cand.cells.forEach((cell, cIdx) => {
      const x = labelW + cIdx * cellW + 3;
      const intensity = Math.min(1, Math.abs(cell.dotContrib) / maxDot);
      const fill = cell.dotContrib >= 0
        ? `rgb(${Math.round(244 - intensity * (244 - 0))},${Math.round(247 - intensity * (247 - 47))},${Math.round(253 - intensity * (253 - 167))})`
        : `rgb(254,${Math.round(242 - intensity * (242 - 190))},${Math.round(236 - intensity * (236 - 170))})`;
      const textFill = cell.dotContrib >= 0 && intensity > 0.56 ? '#ffffff' : '#0a0a0a';
      const box = svgEl('rect', { x, y: y + 4, width: cellW - 6, height: rowH - 8, rx: 4, fill, stroke: '#e2e6ee' });
      box.appendChild(svgEl('title', {}, `${cand.chunkId} [${cell.label}]: q=${cell.queryVal} × c=${cell.chunkVal} = ${cell.dotContrib >= 0 ? '+' : ''}${cell.dotContrib}`));
      svg.appendChild(box);
      svg.appendChild(svgEl('text', {
        x: (x + (cellW - 6) / 2).toFixed(1),
        y: y + 19,
        'text-anchor': 'middle',
        'font-size': 10,
        'font-weight': 650,
        'font-family': 'Cascadia Code, Consolas, monospace',
        fill: textFill,
      }, `${cell.dotContrib >= 0 ? '+' : ''}${cell.dotContrib.toFixed(3)}`));
    });

    svg.appendChild(svgEl('text', {
      x: (labelW + data.dims.length * cellW + 10).toFixed(1),
      y: y + 19,
      'font-size': 11,
      'font-weight': 750,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#15803d',
    }, fmtNum(cand.denseCosine, 3)));
  });

  host.appendChild(svg);
}

function renderBm25ContribSvg(host, indexResult, retrievalResult) {
  if (!host) return;
  clear(host);
  const data = buildBm25TermContribData(
    retrievalResult?.selectedCandidates || [],
    retrievalResult?.queryTokens || [],
    indexResult?.chunks?.length || 1,
    indexResult?.avgdl || 1,
    7,
  );
  if (!data.terms.length || !data.candidates.length) {
    host.appendChild(el('p', 'nb-hint', 'Run retrieval to inspect per-term Okapi BM25 TF-IDF contributions.'));
    return;
  }

  const palette = ['#002fa7', '#334268', '#047857', '#0284c7', '#7a4f0e', '#c2410c', '#9333ea'];
  const rowH = 38;
  const W = 540;
  const leftW = 148;
  const rightPad = 68;
  const maxBarW = W - leftW - rightPad;
  const H = 34 + data.candidates.length * rowH + 34;
  const maxTotal = Math.max(0.05, ...data.candidates.map(c => Number(c.bm25Total || 0)));

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'BM25 per-term TF-IDF contribution breakdown' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  data.candidates.forEach((cand, idx) => {
    const y = 20 + idx * rowH;
    svg.appendChild(svgEl('text', {
      x: leftW - 10,
      y: y + 18,
      'text-anchor': 'end',
      'font-size': 10.5,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, `#${cand.rank} ${cand.docId}`.slice(0, 20)));

    let curX = leftW;
    cand.terms.forEach((t, tIdx) => {
      if (t.bm25Contrib <= 0) return;
      const segW = Math.max(2, (t.bm25Contrib / maxTotal) * maxBarW);
      const fill = palette[tIdx % palette.length];
      const seg = svgEl('rect', { x: curX.toFixed(1), y: y + 5, width: segW.toFixed(1), height: 19, rx: 2, fill });
      seg.appendChild(svgEl('title', {}, `"${t.term}": tf=${t.tf}, idf=${fmtNum(t.idf, 2)}, tfNorm=${fmtNum(t.tfNorm, 3)}, contrib=${fmtNum(t.bm25Contrib, 3)}`));
      svg.appendChild(seg);
      curX += segW;
    });

    svg.appendChild(svgEl('text', {
      x: Math.max(leftW + 6, curX + 7).toFixed(1),
      y: y + 18,
      'font-size': 10.5,
      'font-weight': 750,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, fmtNum(cand.bm25Total, 2)));
  });

  // Compact term legend along footer
  let lx = 14;
  const ly = H - 12;
  data.terms.slice(0, 6).forEach((t, idx) => {
    if (lx > W - 90) return;
    svg.appendChild(svgEl('rect', { x: lx, y: ly - 9, width: 9, height: 9, rx: 2, fill: palette[idx % palette.length] }));
    const label = `${t.term}(${fmtNum(t.idf, 1)})`;
    svg.appendChild(svgEl('text', {
      x: lx + 13,
      y: ly,
      'font-size': 9.5,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#525252',
    }, label));
    lx += Math.max(58, label.length * 6.2 + 20);
  });

  host.appendChild(svg);
}

function renderMathProofs(host, candidates) {
  clear(host);
  candidates.forEach((c, idx) => {
    const det = el('details', 'nb-disclosure');
    const sum = el('summary', '', `Step-by-step math proof · #${idx + 1} ${c.id || c.chunkId} (final ${fmtNum(c.finalScore, 4)} · rankDense=${c.rankDense ?? '-'}, rankBm25=${c.rankBm25 ?? '-'})`);
    det.appendChild(sum);

    const lines = [
      `chunkId: ${c.id || c.chunkId} | docId: ${c.docId} | period: ${c.fiscalPeriod}`,
      `denseCosine=${fmtNum(c.denseScore, 5)} | bm25=${fmtNum(c.bm25Score, 5)} | rrfScore=${fmtNum(c.rrfScore, 5)} | rerankBoost=${fmtNum(c.rerankBoost, 5)} (includes lexical ${fmtNum(c.lexicalBoost, 5)}) | final=${fmtNum(c.finalScore, 5)}`,
    ];
    const terms = Array.isArray(c.matchedTerms) ? c.matchedTerms : [];
    if (terms.length) {
      lines.push('Matched BM25 / IDF Terms:');
      for (const m of terms) {
        lines.push(`  - "${m.term}": tf=${m.tf}, df=${m.df}, idf=${fmtNum(m.idf, 4)}, tfNorm=${fmtNum(m.tfNorm, 4)}, termScore=${fmtNum(m.score ?? (m.idf * m.tfNorm), 4)}`);
      }
    } else {
      lines.push('Matched surface terms: 0 (ranked via dense projection or filter fallback)');
    }
    det.appendChild(el('pre', 'nb-pre', lines.join('\n')));
    host.appendChild(det);
  });
}

function showFirstProjectSource() {
  const first = document.getElementById('nb-first-source');
  const options = document.getElementById('nb-search-options');
  const projects = isPublicProjectCollection();
  const mode = projects ? 'projects' : 'samples';
  if (options && mode !== options.dataset.collection) {
    if (projects) options.open = false;
    options.dataset.collection = mode;
  }
  const summaryPill = document.getElementById('nb-search-summary');
  if (summaryPill) {
    const modeLabel = {
      dense: 'Dense',
      bm25: 'BM25',
      hybrid: 'Hybrid RRF',
      'hybrid-rerank': 'Hybrid + Rerank',
    }[state.mode] || state.mode;
    const periodTag = !projects && state.periodFilter !== 'all' ? ` · ${state.periodFilter}` : '';
    const rwTag = state.queryRewrite ? ' · Rewrite on' : ' · Exact';
    summaryPill.textContent = `${modeLabel} · Top-${state.topK}${periodTag}${rwTag}`;
  }
  first.hidden = !projects;
  first.replaceChildren();
  if (!projects) return;
  if (!state.query.trim()) {
    first.textContent = 'Enter a question to search project notes.';
    return;
  }
  const hit = state.retrievalResult.selectedCandidates[0];
  const note = PROJECT_SOURCE_DOCUMENTS.find(item => item.id === hit?.docId);
  if (!note) {
    first.textContent = 'No project passage matched. Try a project name or a shorter question.';
    return;
  }
  const sourceLink = makeOriginalSourceLink(note.source);
  sourceLink.textContent = 'Open the original source ↗';
  sourceLink.setAttribute('aria-label', 'Open the original source for ' + note.title);
  const lead = note.id === 'public-ac-pairing-check'
    ? 'The bridge answered the request. The extension still received 403 because the handler could not resolve its token. Open the status handler to see where the two checks diverge.'
    : note.id === 'public-weflow-versioned-handoff'
    ? 'The test saves two versions of a brief and retrieves the second. A separate check asks which conversation the reader can search.'
    : note.source.section;
  first.append(el('span', 'nb-hint', 'First result · Project notes'), el('h3', '', note.title),
    el('p', '', lead), sourceLink, pageButton(hit, 'cell-retrieval', 'Read the project summary'));
}

function runCell4() {
  const t0 = performance.now();
  document.querySelectorAll('[data-mode]').forEach(btn => {
    btn.setAttribute('aria-pressed', String(btn.dataset.mode === state.mode));
  });

  state.inspectedChunkId = '';
  syncPublicCollection();
  state.retrievalResult = runRetrievalPipeline(state.indexResult, state.query, {
    mode: state.mode,
    topK: state.topK,
    k1: state.k1,
    b: state.b,
    rrfK: state.rrfK,
    queryRewrite: state.queryRewrite,
    hyde: state.hyde,
    multiQuery: state.multiQuery,
    periodFilter: isPublicProjectCollection() ? 'all' : state.periodFilter,
    collectionFilter: isLocalCollection() ? 'all' : state.collection,
  });

  if (state.showFirstMatch) {
    state.showFirstMatch = false;
    const first = state.retrievalResult.selectedCandidates[0];
    if (first) {
      chooseDocument(first.docId, first.pageNumber);
      renderCell1();
      renderSpanViewer();
    }
  }
  showFirstProjectSource();

  // Update Cell 3 visuals coupled to active query
  const idfHost = document.getElementById('nb-query-idf-chips');
  clear(idfHost);
  for (const tok of state.retrievalResult.queryTokens || []) {
    if (tok.status === 'stopword' || tok.isStopword) {
      idfHost.appendChild(makeChip(`${tok.term} · stopword · excluded`, 'nb-chip-muted'));
    } else if (tok.status === 'oov' || tok.df === 0) {
      idfHost.appendChild(makeChip(`${tok.term} · OOV · df=0`, 'nb-chip-warm'));
    } else {
      idfHost.appendChild(makeChip(`${tok.term} · idf ${fmtNum(tok.idf, 2)} (df=${tok.df})`, 'nb-chip-indigo'));
    }
  }
  renderVectorHeatmapSvg(document.getElementById('nb-vec-heatmap'), state.indexResult, state.retrievalResult);
  renderPcaScatterSvg(document.getElementById('nb-pca-scatter'), state.indexResult, state.retrievalResult);
  void runEncoderComparison();
  writeJsonDrawer(3, {
    encoderMode: state.encoderMode,
    dim: state.indexResult?.dim ?? 64,
    vocabSize: state.indexResult?.vocabSize ?? 0,
    avgdl: state.indexResult?.avgdl ?? 0,
    pcaVariance: state.indexResult?.pcaVariance ?? null,
    queryTokens: state.retrievalResult?.queryTokens ?? [],
    encoderCompare: state.encoderCompare,
  });

  const rewriteBanner = document.getElementById('nb-rewrite-banner');
  const expTerms = (state.retrievalResult.expandedTerms || []).join(', ');
  rewriteBanner.textContent = state.queryRewrite
    ? `Rewritten query (${state.retrievalResult.filteredCount} eligible chunks): "${state.retrievalResult.rewrittenQuery}"${expTerms ? ` · expanded terms: [${expTerms}]` : ''}`
    : `Exact query without rewrite (${state.retrievalResult.filteredCount} eligible chunks): "${state.retrievalResult.originalQuery}"`;

  renderTransformPanel(document.getElementById('nb-transform-panel'), state.retrievalResult);
  renderRankColumns(document.getElementById('nb-rank-columns'), state.retrievalResult);
  renderChunkMathDrawer(document.getElementById('nb-chunk-math-drawer'), state.retrievalResult);
  renderCosineDotHeatbarSvg(document.getElementById('nb-cosine-dot-svg'), state.indexResult, state.retrievalResult);
  renderScoreBreakdownSvg(document.getElementById('nb-score-chart'), state.retrievalResult.selectedCandidates || []);
  renderBm25ContribSvg(document.getElementById('nb-bm25-contrib-svg'), state.indexResult, state.retrievalResult);
  renderRankSlopegraphSvg(document.getElementById('nb-rank-slopegraph'), state.retrievalResult);
  renderBm25SaturationSvg(document.getElementById('nb-bm25-saturation-svg'), state.indexResult, state.k1, state.b);
  renderMathProofs(document.getElementById('nb-math-proofs'), state.retrievalResult.selectedCandidates || []);
  writeJsonDrawer(4, {
    mode: state.mode,
    topK: state.topK,
    k1: state.k1,
    b: state.b,
    rrfK: state.rrfK,
    queryTransform: state.retrievalResult.queryTransform,
    selectedCandidates: (state.retrievalResult.selectedCandidates || []).map(c => ({
      chunkId: c.id || c.chunkId,
      docId: c.docId,
      fiscalPeriod: c.fiscalPeriod,
      denseScore: c.denseScore,
      rankDense: c.rankDense,
      bm25Score: c.bm25Score,
      rankBm25: c.rankBm25,
      rrfScore: c.rrfScore,
      finalScore: c.finalScore,
      formulaBreakdown: c.formulaBreakdown,
      matchedTerms: c.matchedTerms,
    })),
  });
  updateRailMeta(4, `Top-${state.topK} · ${state.retrievalResult.filteredCount} elig`);
  markCellDone(4, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== CELL 5: CONTEXT & ATTENTION ==================== */
function renderTokenMeterSvg(host, tb) {
  clear(host);
  const W = 800;
  const H = 44;
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Token budget meter' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  const maxT = Math.max(1, Number(tb.maxTokens || state.maxTokens));
  const totalUsed = Math.max(0, Number(tb.total || 0));
  const denom = Math.max(maxT, totalUsed);
  const segs = [
    { label: `System ${tb.system ?? 0}`, val: Number(tb.system || 0), fill: '#525252' },
    { label: `Evidence ${tb.evidence ?? 0}`, val: Number(tb.evidence || 0), fill: '#002fa7' },
    { label: `Question ${tb.question ?? 0}`, val: Number(tb.question || 0), fill: '#047857' },
  ];

  let curX = 8;
  const trackW = W - 16;
  svg.appendChild(svgEl('rect', { x: curX, y: 8, width: trackW, height: 22, rx: 2, fill: '#f0f0ee' }));
  for (const s of segs) {
    const sw = (s.val / denom) * trackW;
    if (sw <= 0.5) continue;
    const r = svgEl('rect', { x: curX.toFixed(1), y: 8, width: sw.toFixed(1), height: 22, rx: 2, fill: s.fill });
    r.appendChild(svgEl('title', {}, `${s.label} tokens`));
    svg.appendChild(r);
    curX += sw;
  }

  // Budget limit marker
  const limitX = 8 + (maxT / denom) * trackW;
  svg.appendChild(svgEl('line', { x1: limitX.toFixed(1), y1: 4, x2: limitX.toFixed(1), y2: 34, stroke: '#c2410c', 'stroke-width': 2 }));
  host.appendChild(svg);
}

function renderAttentionCurveSvg(host, ordered) {
  clear(host);
  if (!ordered.length) {
    host.appendChild(el('p', 'nb-hint', 'No packed evidence slots.'));
    return;
  }

  const W = 540;
  const H = 220;
  const pad = { l: 42, r: 24, t: 22, b: 36 };
  const plotW = W - pad.l - pad.r;
  const plotH = H - pad.t - pad.b;

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'U-shaped attention curve' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  // Background U-curve reference (attention prior = high at edges, low in middle)
  const curvePts = [];
  for (let i = 0; i <= 24; i++) {
    const u = i / 24;
    const prior = 0.35 + 0.62 * Math.pow(2 * (u - 0.5), 2);
    const x = pad.l + u * plotW;
    const y = pad.t + (1 - prior) * plotH;
    curvePts.push(`${i === 0 ? 'M' : 'L'} ${x.toFixed(1)},${y.toFixed(1)}`);
  }
  svg.appendChild(svgEl('path', { d: curvePts.join(' '), fill: 'none', stroke: '#d4d4d2', 'stroke-width': 2.5, 'stroke-dasharray': '5 4' }));

  const n = ordered.length;
  const dotPts = ordered.map((ev, i) => {
    const u = n === 1 ? 0.5 : i / (n - 1);
    const att = Number(ev.attentionWeight ?? (0.35 + 0.62 * Math.pow(2 * (u - 0.5), 2)));
    return {
      x: pad.l + u * plotW,
      y: pad.t + (1 - Math.min(1, Math.max(0.05, att))) * plotH,
      label: ev.citationId || `E${ev.rankHybrid || (i + 1)}`,
      att,
      ev,
    };
  });

  if (dotPts.length > 1) {
    const lineD = dotPts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
    svg.appendChild(svgEl('path', { d: lineD, fill: 'none', stroke: '#334268', 'stroke-width': 2.2 }));
  }

  for (const p of dotPts) {
    const c = svgEl('circle', { cx: p.x.toFixed(1), cy: p.y.toFixed(1), r: 6.5, fill: '#002fa7', stroke: '#ffffff', 'stroke-width': 2 });
    c.appendChild(svgEl('title', {}, `Slot ${p.ev.contextSlot}: [${p.label}] attention=${fmtNum(p.att, 2)} (${p.ev.id || p.ev.chunkId})`));
    svg.appendChild(c);
    svg.appendChild(svgEl('text', {
      x: p.x.toFixed(1),
      y: (p.y - 11).toFixed(1),
      'text-anchor': 'middle',
      'font-size': 11,
      'font-weight': 750,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, `[${p.label}]`));
    svg.appendChild(svgEl('text', {
      x: p.x.toFixed(1),
      y: H - 10,
      'text-anchor': 'middle',
      'font-size': 10,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#525252',
    }, `slot ${p.ev.contextSlot}`));
  }
  host.appendChild(svg);
}

function runCell5() {
  const t0 = performance.now();
  document.querySelectorAll('[data-ordering]').forEach(btn => {
    btn.setAttribute('aria-pressed', String(btn.dataset.ordering === state.ordering));
  });

  state.contextResult = assemblePromptContext(state.retrievalResult.selectedCandidates || [], state.query, {
    ordering: state.ordering,
    maxTokens: state.maxTokens,
    projectSources: isPublicProjectCollection(),
  });

  const tb = state.contextResult.tokenBreakdown || {};
  const ordered = state.contextResult.orderedEvidence || [];
  const dropped = tb.droppedIds || [];

  const statsHost = document.getElementById('nb-context-stats');
  clear(statsHost);
  statsHost.append(
    makeChip(`${ordered.length} packed slots`, 'nb-chip-accent'),
    makeChip(`${tb.total ?? 0} / ${tb.maxTokens ?? state.maxTokens} tokens (${fmtNum(tb.utilizationPct ?? 0, 1)}%)`, 'nb-chip-ikb'),
    makeChip(`system ${tb.system ?? 0} · evidence ${tb.evidence ?? 0} · question ${tb.question ?? 0}`),
    makeChip(dropped.length ? `Dropped: ${dropped.length}` : '0 dropped', dropped.length ? 'nb-chip-coral' : 'nb-chip-accent'),
  );

  document.getElementById('nb-budget-summary').textContent = `Edges-first maps highest-score evidence to start & end slots.`;
  renderTokenMeterSvg(document.getElementById('nb-token-meter'), tb);

  const kvStats = state.contextResult.prefixCacheStats || {};
  const kvSummaryEl = document.getElementById('nb-prefix-kv-summary');
  if (kvSummaryEl) {
    kvSummaryEl.textContent = `Prefix ${kvStats.prefixTokens ?? 0} tok · Dynamic ${kvStats.dynamicTokens ?? 0} tok · ${kvStats.prefixReuseRatioPct ?? 0}% cacheable (~${kvStats.estTtftSavedMs ?? 0} ms TTFT saved)`;
  }
  const kvHost = document.getElementById('nb-prefix-kv-svg');
  if (kvHost) {
    clear(kvHost);
    const pTok = Math.max(0, Number(kvStats.prefixTokens || 0));
    const dTok = Math.max(0, Number(kvStats.dynamicTokens || 0));
    const tot = Math.max(1, pTok + dTok);
    const sw = 800;
    const sh = 42;
    const svg = svgEl('svg', { viewBox: `0 0 ${sw} ${sh}`, role: 'img', 'aria-label': 'KV prefix cache bar' });
    svg.appendChild(svgEl('rect', { x: 0, y: 0, width: sw, height: sh, fill: '#ffffff' }));
    const pw = ((pTok / tot) * (sw - 16)).toFixed(1);
    const dw = ((dTok / tot) * (sw - 16)).toFixed(1);
    svg.appendChild(svgEl('rect', { x: 8, y: 9, width: pw, height: 22, rx: 2, fill: '#047857' }));
    svg.appendChild(svgEl('rect', { x: (8 + Number(pw)).toFixed(1), y: 9, width: dw, height: 22, rx: 2, fill: '#c2410c' }));
    svg.appendChild(svgEl('text', { x: 16, y: 24, 'font-size': 10.5, 'font-weight': 750, 'font-family': 'Cascadia Code, Consolas, monospace', fill: '#ffffff' }, `Warm Prefix KV (${pTok} tok · ${kvStats.prefixReuseRatioPct ?? 0}%)`));
    kvHost.appendChild(svg);
  }

  renderAttentionCurveSvg(document.getElementById('nb-attention-svg'), ordered);

  const diagHost = document.getElementById('nb-attention-diagnosis');
  if (diagHost) {
    const uCurve = state.contextResult.uCurve || computeAttentionUCurve(ordered);
    diagHost.className = `nb-attention-diagnosis ${uCurve.lostInMiddleRiskScore > 0.35 ? 'is-risk' : 'is-healthy'}`;
    diagHost.textContent = `${uCurve.summary} · Edge mean weight ${fmtNum(uCurve.edgeMeanAttention, 3)} vs Middle min ${fmtNum(uCurve.middleMinAttention, 3)} · Risk ${fmtNum(uCurve.lostInMiddleRiskScore, 3)}.`;
  }

  const slotsHost = document.getElementById('nb-context-slots');
  clear(slotsHost);
  for (const ev of ordered) {
    const item = el('div', 'nb-slot-item');
    item.appendChild(el('strong', '', `Slot ${ev.contextSlot} · [${ev.citationId || ev.id}] (${ev.estTokens} tok · att ${fmtNum(ev.attentionWeight, 2)})`));
    item.appendChild(el('div', 'nb-hint', `${ev.docId} p.${ev.pageNumber} · ${ev.fiscalPeriod}`));
    slotsHost.appendChild(item);
  }
  document.getElementById('nb-rendered-prompt').textContent = state.contextResult.renderedPrompt || '';
  writeJsonDrawer(5, {
    ordering: state.ordering,
    maxTokens: state.maxTokens,
    tokenBreakdown: state.contextResult.tokenBreakdown,
    prefixCacheStats: state.contextResult.prefixCacheStats,
    attentionSlots: state.contextResult.uCurve?.slots || [],
  });
  markCellDone(5, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== CELL 6: STRUCTURED LOOKUP ==================== */
function runCell6() {
  const t0 = performance.now();
  const host = document.getElementById('nb-structured-view');
  clear(host);

  if (isPublicProjectCollection()) {
    state.structuredResult = { matched: false, reason: 'The public project notes contain no structured tables.' };
    host.appendChild(el('p', 'nb-hint', state.structuredResult.reason));
    writeJsonDrawer(6, state.structuredResult);
    markCellDone(6, 'No tables in this collection');
    return;
  }
  if (!state.query.trim()) {
    state.structuredResult = { matched: false };
    host.append(el('p', 'nb-hint', 'Enter a question in Cell 4 to look for a table.'));
    writeJsonDrawer(6, state.structuredResult);
    markCellDone(6, 'Waiting for a question');
    return;
  }
  state.structuredResult = runStructuredTableLookup(activeTables(), state.query);
  if (isLocalCollection() && !state.structuredResult.matched && state.query.trim()) {
    const issues = getActiveDocuments().flatMap(doc => doc.pages.flatMap(page => {
      const reason = page.tableIssue || scanMarkdownTables(page.text).find(block => block.reason)?.reason;
      return reason ? [{ docId: doc.id, pageNumber: page.pageNumber, reason }] : [];
    }));
    if (issues.length) state.structuredResult = {
      matched: false, refusalReason: issues[0].reason, source: issues[0], evidenceIncomplete: true,
    };
  }

  for (const result of [state.structuredResult, ...(state.structuredResult.related || [])]) {
    appendTableResult(host, result);
  }
  writeJsonDrawer(6, state.structuredResult);
  markCellDone(6, `${(performance.now() - t0).toFixed(1)} ms`);
}

function appendTableResult(host, sr) {
  const okCard = el('section', sr.matched ? 'nb-card-verified' : 'nb-subcard');
  okCard.appendChild(el('h3', '', sr.matched ? `${(sr.selectedPeriods || [sr.fiscalPeriod]).join(' and ')} · ${sr.selectedColumns[0]}` : sr.refusalReason ? 'Check the source table' : 'No matching table'));
  if (sr.matched) {
    const chips = el('div', 'nb-chip-row');
    chips.append(
      makeChip(sr.docId, 'nb-chip-accent'),
      makeChip(`p.${sr.pageNumber}`, 'nb-chip-ikb'),
      makeChip(sr.unit),
    );
    okCard.appendChild(chips);
    okCard.append(pageButton(sr, 'cell-structured'));
    if (sr.scopeNote) okCard.appendChild(el('p', 'nb-hint', sr.scopeNote));
    okCard.append(el('p', 'nb-hint', 'The table lookup reads the original rows in this collection. The search period filters passages in Cell 4 separately.'));
    if (sr.sqlEquivalent) {
      const query = el('details', 'nb-original');
      query.append(el('summary', '', 'Show the equivalent table query'), el('pre', 'nb-pre', sr.sqlEquivalent));
      okCard.append(query);
    }
    if (Array.isArray(sr.computedMetrics) && sr.computedMetrics.some(m => !m.formula.startsWith('Reported'))) {
      for (const m of sr.computedMetrics) {
        const detail = el('p', 'nb-metric');
        detail.append(el('strong', '', m.label + ' · ' + m.value));
        if (!m.formula.startsWith('Reported')) detail.append(el('span', 'nb-hint', ' (' + m.formula + ')'));
        okCard.append(detail);
      }
    }
    if (Array.isArray(sr.matchedRows) && sr.matchedRows.length) {
      const sample = sr.matchedRows[0];
      const cols = sr.selectedColumns || Object.keys(sample);
      const qToks = String(state.query || '').split(/[^A-Za-z0-9.%$-]+/).filter(t => t.length >= 2);
      okCard.appendChild(renderSimpleTable(cols, sr.matchedRows, {
        highlightTokens: qToks, caption: sr.tableTitle || 'Source rows', evidence: true,
      }));
    }
  } else {
    okCard.appendChild(el('p', 'nb-hint', sr.refusalReason || 'Look at the retrieved passages for this question.'));
    if (sr.source) okCard.append(pageButton(sr.source, 'cell-structured'));
  }
  host.appendChild(okCard);
}

/* ==================== CELL 7: VERIFIED SYNTHESIS ==================== */
function renderDraftWithCitePills(container, text) {
  const parts = String(text || '').split(/(\[[ET]\d+\]|(?:FY\d{4}|Q[1-4]\s*FY\d{4}|\$[\d,.]+(?:[MBK])?|\d+(?:\.\d+)?%))/g);
  for (const part of parts) {
    if (!part) continue;
    if (/^\[[ET]\d+\]$/.test(part)) {
      container.appendChild(el('span', 'nb-cite-pill', part));
    } else if (/^(?:FY\d{4}|Q[1-4]\s*FY\d{4}|\$[\d,.]+(?:[MBK])?|\d+(?:\.\d+)?%)$/.test(part)) {
      container.appendChild(el('span', 'nb-num-match', part));
    } else {
      container.appendChild(document.createTextNode(part));
    }
  }
}

function runCell7() {
  const t0 = performance.now();
  state.generationResult = synthesizeAndVerifyDraft(
    state.contextResult.orderedEvidence || [],
    state.structuredResult,
    state.query,
    { refusalThreshold: state.refusalThreshold },
  );
  const host = document.getElementById('nb-generation-out');
  clear(host);

  if (!state.query.trim()) {
    const prompt = el('a', 'nb-doc-link', 'Enter a question in Cell 4');
    prompt.href = '#nb-query-input';
    host.append(prompt);
    message('Enter a question in Cell 4.');
    writeJsonDrawer(7, { status: 'Waiting for a question' });
    markCellDone(7, 'Waiting for a question');
    return;
  }
  const gr = state.generationResult || {};
  const tone = gr.status === 'SUPPORTED' ? 'nb-chip-accent' : gr.status === 'PARTIAL' ? 'nb-chip-warm' : 'nb-chip-coral';
  const statusRow = el('div', 'nb-chip-row');
  statusRow.appendChild(makeChip(`Extractive check · ${gr.status || 'REFUSE'}`, tone));
  if (Array.isArray(gr.citations)) {
    statusRow.appendChild(makeChip(`${gr.citations.length} citations`, 'nb-chip-ikb'));
  }
  host.appendChild(statusRow);
  if (!isLocalCollection() && !isPublicProjectCollection() && gr.citations?.length) {
    const project = gr.citations.every(c => isStudyDocument(c.docId));
    host.append(el('p', 'nb-hint', project
      ? 'This is a project study. Open the cited page to check its version and any illustrative inputs.'
      : 'The figures in this teaching example describe the sample. Open a citation to check its assumptions.'));
  }

  const boxCls = gr.status === 'SUPPORTED' ? 'nb-draft-supported' : gr.status === 'PARTIAL' ? 'nb-draft-partial' : 'nb-draft-refuse';
  const draftBox = el('div', `nb-draft-box ${boxCls}`);
  renderDraftWithCitePills(draftBox, gr.draftText || '');
  host.appendChild(draftBox);
  const sources = el('div', 'nb-chip-row');
  for (const citation of gr.citations || []) {
    sources.append(pageButton(citation, 'cell-generation', '[' + citation.citationId + '] Open page ' + citation.pageNumber));
  }
  if (sources.childElementCount) host.append(sources);
  host.append(el('p', 'nb-hint', 'The draft quotes ranked passages and lists table results separately. A text check looks for the same digits and report period. Follow each citation to check the meaning.'));
  const first = state.retrievalResult?.selectedCandidates?.[0];
  message(!state.query.trim() ? 'Enter a question in Cell 4.'
    : (first ? 'First passage · ' + first.docId + ' page ' + first.pageNumber + '. ' : 'No passage. ') +
      (state.structuredResult?.matched ? 'Table · ' + state.structuredResult.tableTitle + '. ' : '') +
      'Draft · ' + gr.status + '.');

  if (gr.attentionAudit) {
    const aa = gr.attentionAudit;
    host.appendChild(el('div', 'nb-attention-note', `Attention Audit · ${aa.summary || 'Balanced'} (edge=${fmtNum(aa.edgeMeanAttention, 3)}, mid=${fmtNum(aa.middleMinAttention, 3)}, risk=${fmtNum(aa.lostInMiddleRiskScore, 3)})`));
  }

  const checks = gr.claimChecks || [];
  if (checks.length) {
    host.appendChild(
      renderSimpleTable(
        ['Excerpt or result', 'Citation', 'Report period', 'Digits', 'Check', 'Source'],
        checks.map(ch => [
          ch.claim,
          ch.citationId || '-',
          ch.periodOk ? 'PASS' : 'FAIL',
          ch.note?.startsWith('Computed from') ? 'Table' : ch.numericOk ? 'Match' : 'Check',
          ch.verdict,
          ch.note || '',
        ]), { evidence: true, caption: 'Passages and calculations' },
      ),
    );
  }
  host.appendChild(el('p', 'nb-hint nb-mt', 'This notebook uses rules to assemble the draft. The separate WebGPU PDF Lab runs a local language model.'));
  writeJsonDrawer(7, {
    refusalThreshold: state.refusalThreshold,
    status: gr.status,
    citations: gr.citations,
    claimChecks: gr.claimChecks,
    attentionAudit: gr.attentionAudit || null,
  });
  markCellDone(7, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== CELL 8: EVAL & SCALING ==================== */
function renderEvalBucketsSvg(host, buckets) {
  clear(host);
  const items = [
    { label: '[A] Miss', val: Number(buckets?.A_retrieval_miss || 0), fill: '#002fa7' },
    { label: '[B] Period Drift', val: Number(buckets?.B_period_drift || 0), fill: '#7a4f0e' },
    { label: '[C] Table or value', val: Number(buckets?.C_numeric_error || 0), fill: '#c2410c' },
    { label: '[D] Refusal', val: Number(buckets?.D_refusal_mismatch || 0), fill: '#334268' },
  ];
  const W = 540;
  const H = 195;
  const pad = { l: 38, r: 18, t: 22, b: 36 };
  const plotW = W - pad.l - pad.r;
  const plotH = H - pad.t - pad.b;
  const maxV = Math.max(2, ...items.map(i => i.val));

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': '4-bucket failure taxonomy' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  const slotW = plotW / items.length;
  const barW = 54;
  items.forEach((it, idx) => {
    const x = pad.l + idx * slotW + (slotW - barW) / 2;
    const bh = (it.val / maxV) * plotH;
    const y = pad.t + plotH - bh;
    svg.appendChild(svgEl('rect', { x: x.toFixed(1), y: y.toFixed(1), width: barW, height: Math.max(3, bh).toFixed(1), rx: 2, fill: it.fill }));
    svg.appendChild(svgEl('text', {
      x: (x + barW / 2).toFixed(1),
      y: (y - 6).toFixed(1),
      'text-anchor': 'middle',
      'font-size': 12,
      'font-weight': 750,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, it.val));
    svg.appendChild(svgEl('text', {
      x: (x + barW / 2).toFixed(1),
      y: H - 12,
      'text-anchor': 'middle',
      'font-size': 11,
      'font-family': 'Manrope, sans-serif',
      'font-weight': 650,
      fill: '#0a0a0a',
    }, it.label));
  });
  host.appendChild(svg);
}

function renderAnswerReuse() {
  const selected = document.getElementById('nb-reuse-change').value;
  const example = compareAnswerReuse(state.indexResult, selected);
  const fill = (id, value) => { document.getElementById('nb-reuse-' + id).textContent = value; };
  const verdict = {
    deny: 'Stop here.',
    miss: 'Get a fresh answer.',
    incomplete: 'Check the missing detail.',
    eligible: 'The first answer qualifies for reuse.',
  };
  fill('question', example.prompt || example.sharedText || 'How much revenue did Data Center bring in?');
  fill('before', example.pair[0]);
  fill('after', example.pair[1]);
  fill('decision', selected === 'report' ? 'The requested report is missing.' : verdict[example.decision]);
  fill('reason', example.reason);
  fill('score', 'Text similarity (cosine) ' + example.similarity.toFixed(3)
    + ' · ' + example.indexed.toLocaleString('en-US') + ' passages'
    + (example.prompt ? ' · The same pair scored 0.961 with the earlier 1,207 passages.'
      : example.sharedText ? ' · The words stayed the same.' : ' · The year changed in the question itself.'));
}

function renderScalingEstimator() {
  state.scaleResult = estimateProductionScaling(state.scale);
  const host = document.getElementById('nb-scale-out');
  clear(host);
  const sr = state.scaleResult || {};
  const rows = [
    ['Ray CPU Ingestion Workers', `${sr.cpuIngestionWorkers ?? '-'}`],
    ['Ray GPU Embedding Workers', `${sr.gpuEmbedWorkers ?? '-'}`],
    ['GPU Serving Replicas', `${sr.gpuServingReplicas ?? '-'}`],
    ['Baseline -> Optimized TTFT', `${sr.baselineTtftMs ?? '-'} ms → ${sr.optimizedTtftMs ?? '-'} ms`],
    ['Estimated P95 Latency', `${sr.p95LatencyMs ?? '-'} ms`],
    ['KV Cache / Total Cache Savings', `${fmtNum(sr.kvMemorySavingsPct ?? 0, 0)}% KV · ${fmtNum(sr.cacheSavingsPct ?? 0, 0)}% Cache`],
    ['Recommended Vector Index', `${sr.recommendedVectorDb || '-'}`],
  ];
  for (const [k, v] of rows) {
    const r = el('div', 'nb-scale-row');
    r.append(el('span', '', k), el('strong', '', v));
    host.appendChild(r);
  }
  if (sr.notes) host.appendChild(el('p', 'nb-hint', String(sr.notes)));
}

function renderValueCheck() {
  const scenario = document.getElementById('nb-check-change').value;
  const q = EVAL_BENCHMARK.find(item => item.id === 'eval-28');
  const sample = runStructuredTableLookup(STRUCTURED_TABLES, q.query);
  const rows = sample.matchedRows.map(row => ({ ...row }));
  const client = rows.find(row => row['Role Tier'] === 'client');
  if (scenario === 'count') client['Allowed Domains'] = 999;
  if (scenario === 'access') client['Can read private_company'] = 'Yes';
  if (scenario === 'reverse') rows.reverse();
  const check = checkSelectedValues(q.id, { ...sample, matchedRows: rows });
  const fill = (id, text) => { document.getElementById('nb-check-' + id).textContent = text; };
  fill('count', client['Allowed Domains']);
  fill('access', client['Can read private_company']);
  fill('route', check.routed ? 'Matches' : 'Wrong table');
  fill('verdict', check.passed ? 'All match' : check.failures.length + ' mismatch');
  fill('why', {
    count: 'The ID still matches. Look at the client row. The program returned 999 areas where the policy lists one.',
    access: 'The count is correct. The answer would let a customer see the memo. The policy says No.',
    reverse: 'Client moved to the last row. Matching by role name still finds the same two values.',
    source: 'Each role matches the policy. The check reads the returned rows. A separate check would have to verify what the customer actually received.',
  }[scenario]);
}

function renderChecks(host, counts) {
  clear(host);
  for (const [title, matched, expected] of [
    ['Found the named table', counts.tablesFound, counts.tablesExpected],
    ['Matched every requested value', counts.casesCorrect, counts.casesChecked],
    ['Kept or declined the request as expected', counts.refusalCorrect, counts.questions],
  ]) {
    const line = el('div', 'nb-score-line');
    const value = matched + ' / ' + expected;
    const bar = el('progress');
    bar.max = expected || 1;
    bar.value = matched;
    bar.setAttribute('aria-label', title);
    bar.setAttribute('aria-valuetext', value);
    line.append(el('span', '', title), el('b', '', value), bar);
    host.appendChild(line);
  }
  host.appendChild(el('p', 'nb-hint', counts.valuesCorrect + ' of ' + counts.valuesChecked +
    ' values match the reference key. Read the draft in Cell 7 to see what it left out.'));
}

function runCell8() {
  const t0 = performance.now();
  const sourceMode = isPublicProjectCollection();
  const documents = DOCUMENTS;
  const config = {
    strategy: state.strategy,
    chunkSize: state.chunkSize,
    overlap: state.overlap,
    mode: state.mode,
    topK: state.topK,
    k1: state.k1,
    b: state.b,
    rrfK: state.rrfK,
    queryRewrite: state.queryRewrite,
    hyde: state.hyde,
    multiQuery: state.multiQuery,
    ordering: state.ordering,
    maxTokens: state.maxTokens,
    refusalThreshold: state.refusalThreshold,
  };
  // These 48 questions use only the bundled corpus and all reporting periods.
  // A document or collection switch leaves the benchmark inputs unchanged.
  const key = JSON.stringify(config);
  if (state.evalKey !== key) {
    state.evalResult = runEvaluationBenchmark(documents, STRUCTURED_TABLES, EVAL_BENCHMARK, config);
    state.evalKey = key;
  }
  const m = state.evalResult?.metrics || {};
  document.getElementById('nb-benchmark-scope').textContent = sourceMode
    ? `These scores cover a separate set of ${EVAL_BENCHMARK.length} questions on ${documents.length} sample documents. The project notes above are outside this test.`
    : `This run uses ${EVAL_BENCHMARK.length} sample questions across ${documents.length} documents.`;
  const kpiHost = document.getElementById('nb-eval-metrics');
  clear(kpiHost);
  const pin = state.pinnedEvalMetrics;
  const kpis = [
    ['recallAtK', 'Recall@K', fmtPct(m.recallAtK), true],
    ['precisionAtK', 'Precision@K', fmtPct(m.precisionAtK), true],
    ['f1AtK', 'F1@K', fmtPct(m.f1AtK), true],
    ['mrr', 'MRR', fmtNum(m.mrr, 3), false],
    ['map', 'MAP', fmtNum(m.map, 3), false],
    ['ndcgAtK', 'NDCG@K', fmtNum(m.ndcgAtK, 3), false],
    ['structuredMatch', 'Table ID', fmtPct(m.structuredMatch), true],
    ['refusalAccuracy', 'Refusal Accuracy', fmtPct(m.refusalAccuracy), true],
  ];
  for (const [key, lbl, val, isPct] of kpis) {
    const card = el('div', 'nb-kpi-card');
    const valEl = el('div', 'nb-kpi-val', val);
    if (pin && pin[key] !== undefined) {
      const diff = Number(m[key] || 0) - Number(pin[key] || 0);
      const cls = diff > 0.0005 ? 'nb-kpi-delta is-up' : diff < -0.0005 ? 'nb-kpi-delta is-down' : 'nb-kpi-delta is-flat';
      const txt = isPct ? `${diff >= 0 ? '+' : ''}${(diff * 100).toFixed(1)}pp` : `${diff >= 0 ? '+' : ''}${diff.toFixed(3)}`;
      valEl.appendChild(el('span', cls, txt));
    }
    card.append(el('div', 'nb-kpi-label', lbl), valEl);
    kpiHost.appendChild(card);
  }

  renderEvalBucketsSvg(document.getElementById('nb-eval-buckets'), state.evalResult?.failureBuckets);
  renderChecks(document.getElementById('nb-triad-svg'), state.evalResult.counts);
  renderValueCheck();
  renderScalingEstimator();

  const tableHost = document.getElementById('nb-eval-table');
  clear(tableHost);
  if (state.collection !== 'all') {
    tableHost.appendChild(el('p', 'nb-hint', 'Choose All Collections in the toolbar to load a sample question into Cell 4.'));
  }
  const qRows = state.evalResult?.perQuestionResults || [];
  const tbl = el('table', 'nb-table');
  const thead = el('thead');
  const htr = el('tr');
  for (const h of ['ID', 'Category', 'Query', 'Expected Period', 'Outcome', 'Reference values', 'Bucket', 'Inspect']) htr.appendChild(el('th', '', h));
  thead.appendChild(htr);
  tbl.appendChild(thead);

  const tbody = el('tbody');
  for (const r of qRows) {
    const tr = el('tr');
    const loadBtn = el('button', 'nb-btn nb-btn-sm', 'Load →');
    loadBtn.type = 'button';
    loadBtn.disabled = state.collection !== 'all';
    loadBtn.setAttribute('aria-label', 'Load ' + r.query);
    loadBtn.addEventListener('click', () => {
      state.periodFilter = 'all';
      state.query = r.query;
      document.getElementById('nb-query-input').value = r.query;
      runFromRetrieval();
      jumpTo('cell-retrieval');
    });
    const tdAct = el('td');
    tdAct.appendChild(loadBtn);
    tr.append(
      el('td', '', r.id || '-'),
      el('td', '', r.category || '-'),
      el('td', '', r.query || ''),
      el('td', '', r.expectedPeriod || 'any'),
      el('td', '', r.passed ? 'PASS' : 'FAIL'),
      el('td', '', r.values ? (r.values.checked - r.values.failures.length) + '/' +
        r.values.checked + (r.values.origin === 'project' ? ' · project' : ' · simulation') : '—'),
      el('td', '', r.failureBucket || 'none'),
      tdAct,
    );
    tbody.appendChild(tr);
  }
  tbl.appendChild(tbody);
  tableHost.appendChild(tbl);
  writeJsonDrawer(8, {
    totalQuestions: qRows.length,
    metrics: state.evalResult?.metrics || null,
    failureBuckets: state.evalResult?.failureBuckets || null,
    scalingEstimate: state.scaleResult || null,
  });
  markCellDone(8, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== ORCHESTRATION ==================== */
function runFromRetrieval() {
  const t0 = performance.now();
  runCell4();
  runCell5();
  runCell6();
  runCell7();
  renderCodeDrawers();
  updateKernelStatus(performance.now() - t0, 'Kernel ready');
  syncEmbedHeight();
}

function runFromChunking() {
  const t0 = performance.now();
  runCell2();
  runCell3();
  runCell4();
  runCell5();
  runCell6();
  runCell7();
  runCell8();
  renderCodeDrawers();
  updateKernelStatus(performance.now() - t0, 'Kernel ready');
  syncEmbedHeight();
}

function runAllCells() {
  const t0 = performance.now();
  renderCell1();
  runCell2();
  runCell3();
  runCell4();
  runCell5();
  runCell6();
  runCell7();
  runCell8();
  renderCodeDrawers();
  updateKernelStatus(performance.now() - t0, 'Kernel ready');
  syncEmbedHeight();
}

function applyPreset(preset) {
  if (preset) {
    const eligible = ['all', 'financial'].includes(state.collection)
      ? state.collection === 'all' || /^(?:financial|period|lexical|structured|refusal)/.test(preset.category)
      : preset.category.startsWith(state.collection.replaceAll('_', '-'));
    if (!eligible) state.collection = document.getElementById('nb-collection').value = 'all';
    configureSample(preset);
  } else {
    state.query = '';
    state.periodFilter = 'all';
  }
  state.returnTo = '';
  document.getElementById('nb-query-input').value = state.query;
  runAllCells();
  if (!preset) jumpTo('nb-query-input');
}

function setupControls() {
  const colSel = document.getElementById('nb-collection');
  clear(colSel);
  for (const col of [...CORPUS_COLLECTIONS, PROJECT_SOURCE_COLLECTION]) {
    const opt = el('option', '', col.label);
    opt.value = col.id;
    colSel.appendChild(opt);
  }
  function selectCollection(collection, example) {
    if (!isPublicProjectCollection() && collection === PROJECT_SOURCE_COLLECTION.id) {
      const { query, mode, periodFilter, selectedDocId, selectedPageIdx, spanDocId, topK, ordering, strategy } = state;
      state.previous = { collection: state.collection, query, mode, periodFilter, presetPeriod: state.presetPeriod, selectedDocId,
        selectedPageIdx, spanDocId, topK, ordering, strategy };
    }
    const restore = isPublicProjectCollection() && state.previous?.collection === collection;
    state.collection = colSel.value = collection;
    state.returnTo = '';
    if (isPublicProjectCollection()) {
      const note = example || PROJECT_SOURCE_DOCUMENTS[0];
      state.query = note.query;
      state.periodFilter = 'all';
      state.mode = 'hybrid-rerank';
      state.topK = 5;
      chooseDocument(note.id);
    } else if (restore) {
      Object.assign(state, state.previous);
      state.previous = null;
    } else {
      configureSample(defaultPreset());
    }
    document.getElementById('nb-query-input').value = state.query;
    document.getElementById('nb-topk').value = String(state.topK);
    document.getElementById('nb-topk-val').textContent = String(state.topK);
    runAllCells();
  }

  colSel.addEventListener('change', () => selectCollection(colSel.value));
  document.getElementById('nb-doc-preview').addEventListener('click', event => {
    const open = event.target.closest('[data-project-example]');
    if (!open) return;
    const note = PROJECT_SOURCE_DOCUMENTS.find(item => item.id === open.dataset.projectExample);
    if (!note) return;
    history.pushState(history.state, '', '#cell-retrieval');
    selectCollection(PROJECT_SOURCE_COLLECTION.id, note);
    jumpTo('cell-retrieval');
  });
  document.getElementById('nb-source-example').addEventListener('click', event => {
    if (isPublicProjectCollection()) {
      history.pushState(history.state, '', '#nb-primary-trace');
      selectCollection(state.previous?.collection || 'all');
      jumpTo('nb-primary-trace');
      return;
    }
    const handoff = PROJECT_SOURCE_DOCUMENTS.find(note => note.id === event.currentTarget.dataset.source);
    history.pushState(history.state, '', '#cell-retrieval');
    selectCollection(PROJECT_SOURCE_COLLECTION.id, handoff);
    jumpTo('cell-retrieval');
  });

  const preSel = document.getElementById('nb-preset');
  clear(preSel);
  for (const p of PRESET_QUESTIONS) {
    const opt = el('option', '', `[${p.category}] ${p.label}`);
    opt.value = p.id;
    preSel.appendChild(opt);
  }
  const custom = el('option', '', 'Your own question');
  custom.value = '';
  preSel.append(custom);
  preSel.addEventListener('change', () => {
    const preset = PRESET_QUESTIONS.find(p => p.id === preSel.value);
    applyPreset(preset);
  });

  document.getElementById('nb-run-all').addEventListener('click', runAllCells);
  document.getElementById('nb-reset').addEventListener('click', () => {
    state.documents = [...DOCUMENTS];
    state.tables = [...STRUCTURED_TABLES];
    state.collection = 'all';
    state.previous = null;
    colSel.querySelector('[value="custom"]')?.remove();
    document.getElementById('nb-custom-title').value = '';
    document.getElementById('nb-custom-text').value = '';
    document.getElementById('nb-add-doc-msg').textContent = '';
    state.chunkSize = 360;
    state.overlap = 64;
    state.contextualHeaders = false;
    state.pinnedEvalMetrics = null;
    state.topK = 5;
    state.k1 = 1.5;
    state.b = 0.75;
    state.rrfK = 60;
    state.queryRewrite = true;
    state.hyde = false;
    state.multiQuery = false;
    state.inspectedChunkId = '';
    state.maxTokens = 1200;
    state.refusalThreshold = 0.14;
    colSel.value = 'all';
    preSel.selectedIndex = 0;
    const ctxHdr = document.getElementById('nb-contextual-headers');
    if (ctxHdr) ctxHdr.checked = false;
    const pinStatus = document.getElementById('nb-baseline-status');
    if (pinStatus) pinStatus.textContent = 'No baseline pinned — adjust Chunking / Retrieval / Context and watch live delta badges.';
    document.getElementById('nb-query-rewrite').checked = true;
    document.getElementById('nb-hyde').checked = false;
    document.getElementById('nb-multi-query').checked = false;
    document.getElementById('nb-upload-status').textContent = '';
    document.getElementById('nb-chunk-size').value = '360';
    document.getElementById('nb-chunk-size-val').textContent = '360';
    document.getElementById('nb-overlap').value = '64';
    document.getElementById('nb-overlap-val').textContent = '64';
    document.getElementById('nb-topk').value = '5';
    document.getElementById('nb-topk-val').textContent = '5';
    document.getElementById('nb-budget').value = '1200';
    document.getElementById('nb-budget-val').textContent = '1200';
    document.getElementById('nb-threshold').value = '0.14';
    document.getElementById('nb-threshold-val').textContent = '0.14';
    applyPreset(PRESET_QUESTIONS[0]);
  });

  document.getElementById('nb-pin-baseline')?.addEventListener('click', () => {
    const m = state.evalResult?.metrics;
    if (!m) return;
    state.pinnedEvalMetrics = { ...m };
    const status = document.getElementById('nb-baseline-status');
    if (status) {
      status.textContent = `Pinned baseline (${state.strategy} ${state.chunkSize}/${state.overlap}, ${state.mode}): R@K ${fmtPct(m.recallAtK)} · MRR ${fmtNum(m.mrr, 3)} · MAP ${fmtNum(m.map, 3)}`;
    }
    runCell8();
  });
  document.getElementById('nb-clear-baseline')?.addEventListener('click', () => {
    state.pinnedEvalMetrics = null;
    const status = document.getElementById('nb-baseline-status');
    if (status) status.textContent = 'Baseline cleared — showing current run metrics.';
    runCell8();
  });

  document.getElementById('nb-add-doc-btn').addEventListener('click', () => {
    const title = document.getElementById('nb-custom-title').value.trim();
    const text = document.getElementById('nb-custom-text').value;
    const collection = document.getElementById('nb-custom-collection').value;
    const fiscalPeriod = document.getElementById('nb-custom-period').value.trim() || 'Custom';
    const msg = document.getElementById('nb-add-doc-msg');
    if (!title || !text.trim()) {
      msg.textContent = 'Provide both a title and non-empty document text.';
      return;
    }
    const id = `custom-${Date.now()}`;
    const parsedTables = parseMarkdownTables(text, id, title, fiscalPeriod);
    const newDoc = {
      id,
      title,
      collection,
      fiscalPeriod,
      docType: 'custom-note',
      pages: [{ pageNumber: 1, label: 'p.1', text, tables: parsedTables }],
    };
    state.documents = [...state.documents, newDoc];
    state.tables = [...state.tables, ...parsedTables];
    chooseLocalDocument(id);
    msg.textContent = 'Added “' + title + '” to this tab. Ask a question in Cell 4.';
  });

  const fileInput = document.getElementById('nb-file-upload');
  const dropzone = document.getElementById('nb-dropzone');
  if (fileInput) {
    fileInput.addEventListener('change', async () => {
      const f = fileInput.files?.[0];
      if (f) await ingestLocalFile(f);
      fileInput.value = '';
    });
  }
  if (dropzone) {
    const prevent = ev => {
      ev.preventDefault();
      ev.stopPropagation();
    };
    ['dragenter', 'dragover'].forEach(evt => {
      dropzone.addEventListener(evt, ev => {
        prevent(ev);
        dropzone.classList.add('is-dragover');
      });
    });
    ['dragleave', 'drop'].forEach(evt => {
      dropzone.addEventListener(evt, ev => {
        prevent(ev);
        dropzone.classList.remove('is-dragover');
      });
    });
    dropzone.addEventListener('drop', async ev => {
      const f = ev.dataTransfer?.files?.[0];
      if (f) await ingestLocalFile(f);
    });
  }

  document.querySelectorAll('[data-strategy]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.strategy = btn.dataset.strategy;
      runFromChunking();
    });
  });

  document.getElementById('nb-span-doc-select').addEventListener('change', e => {
    state.returnTo = '';
    chooseDocument(e.target.value);
    renderCell1();
    renderSpanViewer();
    syncEmbedHeight();
  });

  document.getElementById('nb-chunk-size').addEventListener('input', e => {
    state.chunkSize = Number(e.target.value);
    document.getElementById('nb-chunk-size-val').textContent = String(state.chunkSize);
    runFromChunking();
  });
  document.getElementById('nb-overlap').addEventListener('input', e => {
    state.overlap = Number(e.target.value);
    document.getElementById('nb-overlap-val').textContent = String(state.overlap);
    runFromChunking();
  });
  document.getElementById('nb-contextual-headers')?.addEventListener('change', e => {
    state.contextualHeaders = Boolean(e.target.checked);
    runFromChunking();
  });

  const qInput = document.getElementById('nb-query-input');
  qInput.value = state.query;
  qInput.addEventListener('input', e => {
    // A date supplied by the example should not hide project documents
    // when a reader asks a new question. A reader's own filter persists.
    if (state.presetPeriod && state.query !== e.target.value && !isLocalCollection() && !isPublicProjectCollection()) {
      state.periodFilter = 'all';
      state.presetPeriod = false;
    }
    state.query = e.target.value;
    syncPublicCollection();
    renderReadingGuide(isPublicProjectCollection());
    runFromRetrieval();
  });

  document.querySelectorAll('[data-mode]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.mode = btn.dataset.mode;
      runFromRetrieval();
      runCell8();
    });
  });

  document.getElementById('nb-query-rewrite').addEventListener('change', e => {
    state.queryRewrite = Boolean(e.target.checked);
    runFromRetrieval();
    runCell8();
  });
  document.getElementById('nb-hyde')?.addEventListener('change', e => {
    state.hyde = Boolean(e.target.checked);
    runFromRetrieval();
    runCell8();
  });
  document.getElementById('nb-multi-query')?.addEventListener('change', e => {
    state.multiQuery = Boolean(e.target.checked);
    runFromRetrieval();
    runCell8();
  });
  document.getElementById('nb-period-filter').addEventListener('change', e => {
    state.periodFilter = e.target.value;
    state.presetPeriod = false;
    runFromRetrieval();
    runCell8();
  });

  const bindRange = (id, valId, applyFn) => {
    document.getElementById(id).addEventListener('input', e => {
      document.getElementById(valId).textContent = e.target.value;
      applyFn(Number(e.target.value));
    });
  };
  bindRange('nb-topk', 'nb-topk-val', v => { state.topK = v; runFromRetrieval(); runCell8(); });
  bindRange('nb-k1', 'nb-k1-val', v => { state.k1 = v; runFromRetrieval(); });
  bindRange('nb-b', 'nb-b-val', v => { state.b = v; runFromRetrieval(); });
  bindRange('nb-rrfk', 'nb-rrfk-val', v => { state.rrfK = v; runFromRetrieval(); });
  bindRange('nb-budget', 'nb-budget-val', v => { state.maxTokens = v; const t0 = performance.now(); runCell5(); runCell7(); renderCodeDrawers(); updateKernelStatus(performance.now() - t0); syncEmbedHeight(); });
  bindRange('nb-threshold', 'nb-threshold-val', v => { state.refusalThreshold = v; const t0 = performance.now(); runCell7(); runCell8(); renderCodeDrawers(); updateKernelStatus(performance.now() - t0); syncEmbedHeight(); });

  document.querySelectorAll('[data-ordering]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.ordering = btn.dataset.ordering;
      const t0 = performance.now();
      runCell5();
      runCell7();
      renderCodeDrawers();
      updateKernelStatus(performance.now() - t0);
      syncEmbedHeight();
    });
  });

  document.getElementById('nb-check-change').addEventListener('change', () => {
    renderValueCheck();
    syncPublicCollection();
    syncEmbedHeight();
  });

  document.getElementById('nb-reuse-change').addEventListener('change', () => {
    renderAnswerReuse();
    syncPublicCollection();
    syncEmbedHeight();
  });

  bindRange('nb-scale-docs', 'nb-scale-docs-val', v => { state.scale.corpusDocs = v; renderScalingEstimator(); renderCodeDrawers(); });
  bindRange('nb-scale-qps', 'nb-scale-qps-val', v => { state.scale.qps = v; renderScalingEstimator(); renderCodeDrawers(); });
  bindRange('nb-scale-prefix', 'nb-scale-prefix-val', v => { state.scale.prefixCacheHitRate = v / 100; renderScalingEstimator(); renderCodeDrawers(); });
  bindRange('nb-scale-sem', 'nb-scale-sem-val', v => { state.scale.semanticCacheHitRate = v / 100; renderScalingEstimator(); renderCodeDrawers(); });
  document.getElementById('nb-scale-quant').addEventListener('change', e => {
    state.scale.quantization = e.target.value;
    renderScalingEstimator();
    renderCodeDrawers();
  });

  document.querySelectorAll('[data-encoder]').forEach(btn => {
    btn.addEventListener('click', async () => {
      state.encoderMode = btn.dataset.encoder || 'hash64';
      await runEncoderComparison();
      writeJsonDrawer(3, {
        encoderMode: state.encoderMode,
        dim: state.indexResult?.dim ?? 64,
        vocabSize: state.indexResult?.vocabSize ?? 0,
        avgdl: state.indexResult?.avgdl ?? 0,
        pcaVariance: state.indexResult?.pcaVariance ?? null,
        queryTokens: state.retrievalResult?.queryTokens ?? [],
        encoderCompare: state.encoderCompare,
      });
      syncEmbedHeight();
    });
  });

  // Per-cell explicit Run buttons + authentic Shift+Enter Jupyter shortcut (0ms instant)
  const cellIds = [
    'cell-corpus',
    'cell-chunking',
    'cell-vectors',
    'cell-retrieval',
    'cell-context',
    'cell-structured',
    'cell-generation',
    'cell-eval',
  ];
  const setFocusedCell = num => {
    state.activeCell = num;
    cellIds.forEach((id, idx) => {
      const node = document.getElementById(id);
      if (node) node.classList.toggle('is-focused', idx + 1 === num);
    });
  };
  cellIds.forEach((id, idx) => {
    const node = document.getElementById(id);
    if (!node) return;
    node.addEventListener('focusin', () => setFocusedCell(idx + 1));
    node.addEventListener('click', () => setFocusedCell(idx + 1));
  });

  const cellRunners = {
    1: () => { const t0 = performance.now(); renderCell1(); renderCodeDrawers(); updateKernelStatus(performance.now() - t0); },
    2: () => runFromChunking(),
    3: () => { runCell3(); runFromRetrieval(); },
    4: () => runFromRetrieval(),
    5: () => { const t0 = performance.now(); runCell5(); runCell7(); renderCodeDrawers(); updateKernelStatus(performance.now() - t0); },
    6: () => { const t0 = performance.now(); runCell6(); runCell7(); renderCodeDrawers(); updateKernelStatus(performance.now() - t0); },
    7: () => { const t0 = performance.now(); runCell7(); renderCodeDrawers(); updateKernelStatus(performance.now() - t0); },
    8: () => { const t0 = performance.now(); runCell8(); renderCodeDrawers(); updateKernelStatus(performance.now() - t0); },
  };
  document.querySelectorAll('[data-run-cell]').forEach(btn => {
    btn.addEventListener('click', () => {
      const n = Number(btn.dataset.runCell);
      setFocusedCell(n);
      cellRunners[n]?.();
      syncEmbedHeight();
    });
  });
  document.addEventListener('keydown', ev => {
    if (!ev.shiftKey || ev.key !== 'Enter') return;
    const hostCell = document.activeElement?.closest?.('.nb-cell');
    const idx = hostCell ? cellIds.indexOf(hostCell.id) + 1 : state.activeCell;
    const cellNum = idx >= 1 && idx <= 8 ? idx : 1;
    ev.preventDefault();
    if (cellNum === 4) {
      const qInput = document.getElementById('nb-query-input');
      if (qInput) state.query = qInput.value;
    }
    cellRunners[cellNum]?.();
    const nextNum = Math.min(8, cellNum + 1);
    setFocusedCell(nextNum);
    const nextEl = document.getElementById(cellIds[nextNum - 1]);
    if (nextEl) jumpTo(nextEl.id);
    syncEmbedHeight();
  });

  // Keep native history for links, including old bookmarks inside a disclosure.
  const syncFromHash = () => {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    if (id) jumpTo(id, false);
  };
  window.addEventListener('hashchange', syncFromHash);
  window.addEventListener('popstate', () => {
    if (location.search !== state.publicSearch) {
      openPublicBookmark(new URLSearchParams(location.search));
      syncFromHash();
    }
  });
  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const anchor = event.target.closest('a[href^="#"]');
    if (anchor && anchor.hash === location.hash && !anchor.target && !anchor.hasAttribute('download')) syncFromHash();
  });
  const initialHash = location.hash;
  if (initialHash) window.addEventListener('load', () => requestAnimationFrame(() => {
    if (location.hash === initialHash) syncFromHash();
  }), { once: true });
  const highlightRail = id => {
    document.querySelectorAll('.nb-jump-rail a').forEach(a => {
      const match = a.dataset.cellLink === id;
      a.classList.toggle('is-active', match);
      if (match) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
  };
  if (!initialHash) highlightRail('cell-corpus');

  if (typeof window.IntersectionObserver === 'function') {
    const obs = new window.IntersectionObserver(
      entries => {
        const visible = entries.filter(e => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length) highlightRail(visible[0].target.id);
      },
      { rootMargin: '-25% 0px -60% 0px', threshold: 0.05 },
    );
    document.querySelectorAll('.nb-cell').forEach(sec => obs.observe(sec));
  }

  if (typeof window.ResizeObserver === 'function') {
    const ro = new window.ResizeObserver(() => syncEmbedHeight());
    ro.observe(document.body);
  }
}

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

document.addEventListener('DOMContentLoaded', () => {
  initPaperVariantToggle();
  initEmbedMode();
  setupControls();
  openPublicBookmark(new URLSearchParams(location.search));
});
