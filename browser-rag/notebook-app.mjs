import {
  CORPUS_DISCLAIMER,
  CORPUS_COLLECTIONS,
  DOCUMENTS,
  STRUCTURED_TABLES,
  PRESET_QUESTIONS,
  EVAL_BENCHMARK,
} from './notebook-corpus.mjs';

import {
  chunkDocuments,
  buildVectorIndex,
  runRetrievalPipeline,
  assemblePromptContext,
  runStructuredTableLookup,
  synthesizeAndVerifyDraft,
  runEvaluationBenchmark,
  estimateProductionScaling,
} from './notebook-engine.mjs';

const SVG_NS = 'http://www.w3.org/2000/svg';

const COLLECTION_COLORS = {
  financial: '#047857',
  anyscale: '#002fa7',
  hardware: '#4f46e5',
  custom: '#c2410c',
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
  spanDocId: DOCUMENTS[0]?.id || '',
  query: PRESET_QUESTIONS[0]?.query || '',
  mode: PRESET_QUESTIONS[0]?.recommendedMode || 'hybrid-rerank',
  queryRewrite: true,
  periodFilter: PRESET_QUESTIONS[0]?.periodFilter || 'all',
  topK: 5,
  k1: 1.5,
  b: 0.75,
  rrfK: 60,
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

function markCellDone(num, msText) {
  const badge = document.getElementById(`exec-${num}`);
  if (!badge) return;
  badge.textContent = msText;
  badge.classList.add('is-done');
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

function getActiveDocuments() {
  if (state.collection === 'all') return state.documents;
  const filtered = state.documents.filter(d => d.collection === state.collection);
  return filtered.length ? filtered : state.documents;
}

function parseMarkdownTables(text, docId, docTitle, fiscalPeriod) {
  const lines = text.split(/\r?\n/);
  const tables = [];
  let i = 0;
  while (i < lines.length) {
    if (lines[i].trim().startsWith('|') && i + 1 < lines.length && lines[i + 1].includes('---')) {
      const parseRow = row => row.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(c => c.trim());
      const columns = parseRow(lines[i]);
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith('|')) {
        rows.push(parseRow(lines[i]));
        i += 1;
      }
      if (columns.length && rows.length) {
        tables.push({
          id: `${docId}-t${tables.length + 1}`,
          title: `${docTitle} Table ${tables.length + 1}`,
          docId,
          pageNumber: 1,
          fiscalPeriod: fiscalPeriod || 'Custom',
          unit: 'As reported',
          columns,
          rows,
        });
      }
    } else {
      i += 1;
    }
  }
  return tables;
}

function renderSimpleTable(columns, rows) {
  const wrap = el('div', 'nb-table-wrap');
  const table = el('table', 'nb-table');
  const thead = el('thead');
  const headTr = el('tr');
  for (const col of columns) headTr.appendChild(el('th', '', col));
  thead.appendChild(headTr);
  table.appendChild(thead);

  const tbody = el('tbody');
  for (const row of rows) {
    const tr = el('tr');
    const cells = Array.isArray(row) ? row : columns.map(c => row?.[c] ?? '');
    for (const cell of cells) tr.appendChild(el('td', '', cell));
    tbody.appendChild(tr);
  }
  table.appendChild(tbody);
  wrap.appendChild(table);
  return wrap;
}

/* ==================== CELL 1: CORPUS ==================== */
function renderCell1() {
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

  const strip = document.getElementById('nb-doc-strip');
  clear(strip);
  for (const doc of docs) {
    const btn = el('button', 'nb-doc-pill', `${doc.title} (${doc.fiscalPeriod || doc.collection})`);
    btn.type = 'button';
    btn.setAttribute('role', 'option');
    btn.setAttribute('aria-selected', String(doc.id === state.selectedDocId));
    btn.addEventListener('click', () => {
      state.selectedDocId = doc.id;
      state.selectedPageIdx = 0;
      state.spanDocId = doc.id;
      renderCell1();
      renderSpanViewer();
      syncEmbedHeight();
    });
    strip.appendChild(btn);
  }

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
    makeChip(`collection: ${activeDoc.collection}`, 'nb-chip-accent'),
    makeChip(`period: ${activeDoc.fiscalPeriod || 'n/a'}`, 'nb-chip-ikb'),
    makeChip(activeDoc.docType || 'reference'),
  );
  preview.appendChild(meta);

  const pages = activeDoc.pages || [];
  if (state.selectedPageIdx >= pages.length) state.selectedPageIdx = 0;

  const pageTabs = el('div', 'nb-page-tabs');
  pages.forEach((p, idx) => {
    const tab = el('button', 'nb-page-tab', `${p.label || `p.${p.pageNumber}`}`);
    tab.type = 'button';
    tab.setAttribute('aria-pressed', String(idx === state.selectedPageIdx));
    tab.addEventListener('click', () => {
      state.selectedPageIdx = idx;
      renderCell1();
      syncEmbedHeight();
    });
    pageTabs.appendChild(tab);
  });
  preview.appendChild(pageTabs);

  const page = pages[state.selectedPageIdx];
  if (page) {
    preview.appendChild(el('div', 'nb-doc-text', page.text || ''));
    for (const tbl of page.tables || []) {
      const cap = el('p', 'nb-hint', `Table: ${tbl.title} (${tbl.unit || 'units n/a'})`);
      preview.appendChild(cap);
      preview.appendChild(renderSimpleTable(tbl.columns || [], tbl.rows || []));
    }
  }
  markCellDone(1, `${(performance.now() - t0).toFixed(1)} ms`);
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
    head.appendChild(el('span', '', `${chunk.id} · p.${chunk.pageNumber} · [${chunk.startUtf16}..${chunk.endUtf16}] (${chunk.text.length} chars)`));
    const badgeRow = el('span', 'nb-chip-row');
    if (idx > 0 && chunk.overlapChars > 0) {
      badgeRow.appendChild(makeChip(`overlap ${chunk.overlapChars}c`, 'nb-chip-warm'));
    }
    if (chunk.tableSplit) {
      badgeRow.appendChild(makeChip('Table Row Split!', 'nb-chip-coral'));
    } else if (chunk.hasTable) {
      badgeRow.appendChild(makeChip('Table Intact', 'nb-chip-accent'));
    }
    head.appendChild(badgeRow);
    card.appendChild(head);

    const quote = el('div', 'nb-span-quote');
    const text = chunk.text || '';
    const ov = idx > 0 ? Math.min(text.length, Number(chunk.overlapChars || 0)) : 0;
    if (ov > 0) {
      const ovSpan = el('span', 'nb-overlap-text', text.slice(0, ov));
      ovSpan.title = 'Overlapped prefix carried from prior chunk';
      quote.appendChild(ovSpan);
      quote.appendChild(document.createTextNode(text.slice(ov)));
    } else {
      quote.textContent = text;
    }
    card.appendChild(quote);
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
  });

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
  const rowH = 26;
  const labelW = 104;
  const W = labelW + dim * cellW + 18;
  const H = 36 + rows.length * rowH + 28;

  const svg = svgEl('svg', { viewBox: `0 0 ${W.toFixed(0)} ${H}`, role: 'img', 'aria-label': '64-d normalized vector heatmap' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  const colorFor = v => {
    const clamp = Math.max(-0.5, Math.min(0.5, v));
    const norm = Math.abs(clamp) / 0.5;
    if (clamp >= 0) {
      const r = Math.round(250 - norm * (250 - 31));
      const g = Math.round(247 - norm * (247 - 91));
      const b = Math.round(240 - norm * (240 - 66));
      return `rgb(${r},${g},${b})`;
    }
    const r = Math.round(250 - norm * (250 - 184));
    const g = Math.round(247 - norm * (247 - 60));
    const b = Math.round(240 - norm * (240 - 12));
    return `rgb(${r},${g},${b})`;
  };

  rows.forEach((row, rIdx) => {
    const y = 26 + rIdx * rowH;
    svg.appendChild(svgEl('text', {
      x: labelW - 8,
      y: y + 16,
      'text-anchor': 'end',
      'font-size': 11,
      'font-weight': rIdx === 0 ? 750 : 600,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: rIdx === 0 ? '#002fa7' : '#0a0a0a',
    }, row.label.slice(0, 14)));

    for (let d = 0; d < dim; d++) {
      const val = Number(row.vec[d] || 0);
      const cell = svgEl('rect', {
        x: (labelW + d * cellW).toFixed(1),
        y: y + 3,
        width: (cellW - 0.8).toFixed(1),
        height: rowH - 6,
        rx: 1.5,
        fill: colorFor(val),
      });
      cell.appendChild(svgEl('title', {}, `${row.label} [d${d}] = ${val.toFixed(4)}`));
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
  const H = 265;
  const pad = { l: 34, r: 22, t: 24, b: 36 };
  const mapX = x => pad.l + ((x - minX) / (maxX - minX)) * (W - pad.l - pad.r);
  const mapY = y => H - pad.b - ((y - minY) / (maxY - minY)) * (H - pad.t - pad.b);

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': '2D PCA vector scatter plot' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));
  svg.appendChild(svgEl('line', { x1: pad.l, y1: H / 2, x2: W - pad.r, y2: H / 2, stroke: '#d4d4d2', 'stroke-dasharray': '4 4' }));
  svg.appendChild(svgEl('line', { x1: W / 2, y1: pad.t, x2: W / 2, y2: H - pad.b, stroke: '#d4d4d2', 'stroke-dasharray': '4 4' }));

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

  // Legend
  const legendItems = [
    ['financial', '#047857'],
    ['anyscale', '#002fa7'],
    ['hardware', '#4f46e5'],
    ['★ Query', '#c2410c'],
  ];
  legendItems.forEach(([label, col], idx) => {
    const lx = pad.l + idx * 118;
    svg.appendChild(svgEl('circle', { cx: lx, cy: H - 14, r: 4.5, fill: col }));
    svg.appendChild(svgEl('text', {
      x: lx + 9,
      y: H - 10,
      'font-size': 10.5,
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

  const statsHost = document.getElementById('nb-vector-stats');
  clear(statsHost);
  statsHost.append(
    makeChip(`${state.indexResult.dim}-d L2 vectors`, 'nb-chip-accent'),
    makeChip(`${state.indexResult.vocabSize} vocab terms`),
    makeChip(`avgdl: ${fmtNum(state.indexResult.avgdl, 1)} tokens`),
    makeChip(`${state.indexResult.chunks.length} indexed chunks`, 'nb-chip-ikb'),
  );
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
  const H = 36 + candidates.length * rowH + 24;
  const leftW = 190;
  const maxBarW = W - leftW - 95;
  const maxScore = Math.max(0.01, ...candidates.map(c => Number(c.finalScore || 0)));

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Retrieval score breakdown' });
  svg.appendChild(svgEl('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff' }));

  candidates.forEach((c, idx) => {
    const y = 26 + idx * rowH;
    const idLabel = `${c.id || c.chunkId} (${c.fiscalPeriod || c.collection})`;
    svg.appendChild(svgEl('text', {
      x: leftW - 10,
      y: y + 18,
      'text-anchor': 'end',
      'font-size': 11,
      'font-weight': 700,
      'font-family': 'Cascadia Code, Consolas, monospace',
      fill: '#0a0a0a',
    }, idLabel.slice(0, 26)));

    const totalW = Math.max(4, (Number(c.finalScore || 0) / maxScore) * maxBarW);
    const boost = Math.max(0, Number(c.rerankBoost || 0));
    const basePart = Math.max(0, Number(c.finalScore || 0) - boost);
    const baseW = Number(c.finalScore || 0) > 0 ? (basePart / Number(c.finalScore)) * totalW : totalW;
    const boostW = Math.max(0, totalW - baseW);

    const r1 = svgEl('rect', { x: leftW, y: y + 6, width: baseW.toFixed(1), height: 18, rx: 2, fill: '#002fa7' });
    r1.appendChild(svgEl('title', {}, `Base rank score: ${fmtNum(basePart, 4)}`));
    svg.appendChild(r1);

    if (boostW > 0.5) {
      const r2 = svgEl('rect', { x: (leftW + baseW).toFixed(1), y: y + 6, width: boostW.toFixed(1), height: 18, rx: 2, fill: '#4f46e5' });
      r2.appendChild(svgEl('title', {}, `Rerank boost: +${fmtNum(boost, 4)}`));
      svg.appendChild(r2);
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

  // Legend
  svg.appendChild(svgEl('rect', { x: leftW, y: H - 18, width: 12, height: 10, rx: 2, fill: '#002fa7' }));
  svg.appendChild(svgEl('text', { x: leftW + 17, y: H - 9, 'font-size': 10.5, fill: '#525252' }, 'Base score (Dense / BM25 / RRF)'));
  svg.appendChild(svgEl('rect', { x: leftW + 220, y: H - 18, width: 12, height: 10, rx: 2, fill: '#4f46e5' }));
  svg.appendChild(svgEl('text', { x: leftW + 237, y: H - 9, 'font-size': 10.5, fill: '#525252' }, 'Metadata / Section Rerank Boost'));
  host.appendChild(svg);
}

function renderRankColumns(host, res) {
  clear(host);
  const cols = [
    { title: '1. Dense Cosine Only', list: res.denseRanking || [], scoreKey: 'denseScore', showDelta: false },
    { title: '2. Lexical BM25 Only', list: res.bm25Ranking || [], scoreKey: 'bm25Score', showDelta: false },
    { title: '3. Hybrid RRF + Rerank', list: res.hybridRanking || [], scoreKey: 'finalScore', showDelta: true },
  ];

  cols.forEach(col => {
    const box = el('section', 'nb-rank-col');
    box.appendChild(el('h3', '', col.title));
    const slice = col.list.slice(0, state.topK);
    if (!slice.length) {
      box.appendChild(el('p', 'nb-hint', 'No ranked chunks.'));
    }
    slice.forEach((cand, idx) => {
      const card = el('div', 'nb-rank-card');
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
      card.appendChild(el('div', 'nb-hint', `${cand.fiscalPeriod || cand.collection} · chunk ${cand.id || cand.chunkId}`));
      card.appendChild(el('p', 'nb-rank-snippet', `${(cand.text || '').slice(0, 118).replace(/\s+/g, ' ')}...`));
      box.appendChild(card);
    });
    host.appendChild(box);
  });
}

function renderMathProofs(host, candidates) {
  clear(host);
  candidates.forEach((c, idx) => {
    const det = el('details', 'nb-disclosure');
    const sum = el('summary', '', `Step-by-step math proof · #${idx + 1} ${c.id || c.chunkId} (final ${fmtNum(c.finalScore, 4)} · rankDense=${c.rankDense ?? '-'}, rankBm25=${c.rankBm25 ?? '-'})`);
    det.appendChild(sum);

    const lines = [
      `chunkId: ${c.id || c.chunkId} | docId: ${c.docId} | period: ${c.fiscalPeriod}`,
      `denseCosine=${fmtNum(c.denseScore, 5)} | bm25=${fmtNum(c.bm25Score, 5)} | rrfScore=${fmtNum(c.rrfScore, 5)} | rerankBoost=${fmtNum(c.rerankBoost, 5)} | final=${fmtNum(c.finalScore, 5)}`,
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

function runCell4() {
  const t0 = performance.now();
  document.querySelectorAll('[data-mode]').forEach(btn => {
    btn.setAttribute('aria-pressed', String(btn.dataset.mode === state.mode));
  });

  state.retrievalResult = runRetrievalPipeline(state.indexResult, state.query, {
    mode: state.mode,
    topK: state.topK,
    k1: state.k1,
    b: state.b,
    rrfK: state.rrfK,
    queryRewrite: state.queryRewrite,
    periodFilter: state.periodFilter,
    collectionFilter: state.collection,
  });

  // Update Cell 3 visuals coupled to active query
  const idfHost = document.getElementById('nb-query-idf-chips');
  clear(idfHost);
  for (const tok of state.retrievalResult.queryTokens || []) {
    idfHost.appendChild(makeChip(`${tok.term} · idf ${fmtNum(tok.idf, 2)} (df=${tok.df})`, 'nb-chip-indigo'));
  }
  renderVectorHeatmapSvg(document.getElementById('nb-vec-heatmap'), state.indexResult, state.retrievalResult);
  renderPcaScatterSvg(document.getElementById('nb-pca-scatter'), state.indexResult, state.retrievalResult);

  const rewriteBanner = document.getElementById('nb-rewrite-banner');
  const expTerms = (state.retrievalResult.expandedTerms || []).join(', ');
  rewriteBanner.textContent = state.queryRewrite
    ? `Rewritten query (${state.retrievalResult.filteredCount} eligible chunks): "${state.retrievalResult.rewrittenQuery}"${expTerms ? ` · expanded terms: [${expTerms}]` : ''}`
    : `Exact query without rewrite (${state.retrievalResult.filteredCount} eligible chunks): "${state.retrievalResult.originalQuery}"`;

  renderRankColumns(document.getElementById('nb-rank-columns'), state.retrievalResult);
  renderScoreBreakdownSvg(document.getElementById('nb-score-chart'), state.retrievalResult.selectedCandidates || []);
  renderMathProofs(document.getElementById('nb-math-proofs'), state.retrievalResult.selectedCandidates || []);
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
    svg.appendChild(svgEl('path', { d: lineD, fill: 'none', stroke: '#4f46e5', 'stroke-width': 2.2 }));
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
  renderAttentionCurveSvg(document.getElementById('nb-attention-svg'), ordered);

  const slotsHost = document.getElementById('nb-context-slots');
  clear(slotsHost);
  for (const ev of ordered) {
    const item = el('div', 'nb-slot-item');
    item.appendChild(el('strong', '', `Slot ${ev.contextSlot} · [${ev.citationId || ev.id}] (${ev.estTokens} tok · att ${fmtNum(ev.attentionWeight, 2)})`));
    item.appendChild(el('div', 'nb-hint', `${ev.docId} p.${ev.pageNumber} · ${ev.fiscalPeriod}`));
    slotsHost.appendChild(item);
  }
  document.getElementById('nb-rendered-prompt').textContent = state.contextResult.renderedPrompt || '';
  markCellDone(5, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== CELL 6: STRUCTURED LOOKUP ==================== */
function runCell6() {
  const t0 = performance.now();
  state.structuredResult = runStructuredTableLookup(state.tables, state.query);
  const host = document.getElementById('nb-structured-view');
  clear(host);

  const sr = state.structuredResult || {};
  const riskCard = el('section', 'nb-card-risk');
  riskCard.appendChild(el('h3', '', 'Naive Text-Chunking Risk'));
  riskCard.appendChild(el('p', '', sr.naiveRagRisk || 'Unstructured chunk retrieval splits multi-year column headers away from row cells or retrieves plausible-looking prior fiscal years without verifying arithmetic.'));
  host.appendChild(riskCard);

  const okCard = el('section', sr.matched ? 'nb-card-verified' : 'nb-subcard');
  okCard.appendChild(el('h3', '', sr.matched ? `Deterministic query_financial_table · ${sr.tableTitle}` : 'No Structured Table Route Triggered'));
  if (sr.matched) {
    const chips = el('div', 'nb-chip-row');
    chips.append(
      makeChip(`doc: ${sr.docId}`, 'nb-chip-accent'),
      makeChip(`p.${sr.pageNumber}`, 'nb-chip-ikb'),
      makeChip(`unit: ${sr.unit}`),
    );
    okCard.appendChild(chips);
    if (sr.sqlEquivalent) okCard.appendChild(el('pre', 'nb-pre', sr.sqlEquivalent));
    if (Array.isArray(sr.computedMetrics) && sr.computedMetrics.length) {
      for (const m of sr.computedMetrics) {
        okCard.appendChild(el('p', 'nb-hint', `${m.label}: ${m.value} (${m.formula})`));
      }
    }
    if (Array.isArray(sr.matchedRows) && sr.matchedRows.length) {
      const sample = sr.matchedRows[0];
      const cols = Array.isArray(sample) ? sample.map((_, idx) => `Col ${idx + 1}`) : Object.keys(sample);
      okCard.appendChild(renderSimpleTable(cols, sr.matchedRows));
    }
  } else {
    okCard.appendChild(el('p', 'nb-hint', 'This query focuses on unstructured engineering prose or abstention rather than a multi-year numeric table.'));
  }
  host.appendChild(okCard);
  markCellDone(6, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== CELL 7: VERIFIED SYNTHESIS ==================== */
function renderDraftWithCitePills(container, text) {
  const parts = String(text || '').split(/(\[E\d+\])/g);
  for (const part of parts) {
    if (/^\[E\d+\]$/.test(part)) {
      container.appendChild(el('span', 'nb-cite-pill', part));
    } else if (part) {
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

  const gr = state.generationResult || {};
  const tone = gr.status === 'SUPPORTED' ? 'nb-chip-accent' : gr.status === 'PARTIAL' ? 'nb-chip-warm' : 'nb-chip-coral';
  const statusRow = el('div', 'nb-chip-row');
  statusRow.appendChild(makeChip(`Verification Status: ${gr.status || 'REFUSE'}`, tone));
  if (Array.isArray(gr.citations)) {
    statusRow.appendChild(makeChip(`Citations: ${gr.citations.length}`, 'nb-chip-ikb'));
  }
  host.appendChild(statusRow);

  const boxCls = gr.status === 'SUPPORTED' ? 'nb-draft-supported' : gr.status === 'PARTIAL' ? 'nb-draft-partial' : 'nb-draft-refuse';
  const draftBox = el('div', `nb-draft-box ${boxCls}`);
  renderDraftWithCitePills(draftBox, gr.draftText || '');
  host.appendChild(draftBox);

  const checks = gr.claimChecks || [];
  if (checks.length) {
    host.appendChild(
      renderSimpleTable(
        ['Claim', 'Citation', 'Period OK', 'Numeric OK', 'Verdict', 'Verification Note'],
        checks.map(ch => [
          ch.claim,
          ch.citationId || '-',
          ch.periodOk ? 'PASS' : 'FAIL',
          ch.numericOk ? 'PASS' : 'FAIL',
          ch.verdict,
          ch.note || '',
        ]),
      ),
    );
  }
  host.appendChild(el('p', 'nb-hint nb-mt', 'Deterministic rule-based extractive audit above — no local LLM weights execute inside this notebook page. Open inspector.html to run pinned WebGPU MiniLM + Qwen2.5-0.5B on your own PDF.'));
  markCellDone(7, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== CELL 8: EVAL & SCALING ==================== */
function renderEvalBucketsSvg(host, buckets) {
  clear(host);
  const items = [
    { label: '[A] Miss', val: Number(buckets?.A_retrieval_miss || 0), fill: '#002fa7' },
    { label: '[B] Period Drift', val: Number(buckets?.B_period_drift || 0), fill: '#7a4f0e' },
    { label: '[C] Numeric Error', val: Number(buckets?.C_numeric_error || 0), fill: '#c2410c' },
    { label: '[D] Refusal', val: Number(buckets?.D_refusal_mismatch || 0), fill: '#4f46e5' },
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

function runCell8() {
  const t0 = performance.now();
  state.evalResult = runEvaluationBenchmark(state.documents, state.tables, EVAL_BENCHMARK, {
    strategy: state.strategy,
    chunkSize: state.chunkSize,
    overlap: state.overlap,
    mode: state.mode,
    topK: state.topK,
    k1: state.k1,
    b: state.b,
    rrfK: state.rrfK,
    queryRewrite: state.queryRewrite,
    periodFilter: state.periodFilter,
    ordering: state.ordering,
    maxTokens: state.maxTokens,
    refusalThreshold: state.refusalThreshold,
  });

  const m = state.evalResult?.metrics || {};
  const kpiHost = document.getElementById('nb-eval-metrics');
  clear(kpiHost);
  const kpis = [
    ['Recall@K', fmtPct(m.recallAtK)],
    ['Precision@K', fmtPct(m.precisionAtK)],
    ['MRR', fmtNum(m.mrr, 3)],
    ['NDCG@K', fmtNum(m.ndcgAtK, 3)],
    ['Structured Match', fmtPct(m.structuredMatch)],
    ['Refusal Accuracy', fmtPct(m.refusalAccuracy)],
  ];
  for (const [lbl, val] of kpis) {
    const card = el('div', 'nb-kpi-card');
    card.append(el('div', 'nb-kpi-label', lbl), el('div', 'nb-kpi-val', val));
    kpiHost.appendChild(card);
  }

  renderEvalBucketsSvg(document.getElementById('nb-eval-buckets'), state.evalResult?.failureBuckets);
  renderScalingEstimator();

  const tableHost = document.getElementById('nb-eval-table');
  clear(tableHost);
  const qRows = state.evalResult?.perQuestionResults || [];
  const tbl = el('table', 'nb-table');
  const thead = el('thead');
  const htr = el('tr');
  for (const h of ['ID', 'Category', 'Query', 'Expected Period', 'Outcome', 'Bucket', 'Inspect']) htr.appendChild(el('th', '', h));
  thead.appendChild(htr);
  tbl.appendChild(thead);

  const tbody = el('tbody');
  for (const r of qRows) {
    const tr = el('tr');
    const loadBtn = el('button', 'nb-btn nb-btn-sm', 'Load →');
    loadBtn.type = 'button';
    loadBtn.addEventListener('click', () => {
      state.query = r.query;
      document.getElementById('nb-query-input').value = r.query;
      runFromRetrieval();
      document.getElementById('cell-retrieval')?.scrollIntoView({ behavior: 'smooth' });
    });
    const tdAct = el('td');
    tdAct.appendChild(loadBtn);
    tr.append(
      el('td', '', r.id || '-'),
      el('td', '', r.category || '-'),
      el('td', '', r.query || ''),
      el('td', '', r.expectedPeriod || 'any'),
      el('td', '', r.passed ? 'PASS' : 'FAIL'),
      el('td', '', r.failureBucket || 'none'),
      tdAct,
    );
    tbody.appendChild(tr);
  }
  tbl.appendChild(tbody);
  tableHost.appendChild(tbl);
  markCellDone(8, `${(performance.now() - t0).toFixed(1)} ms`);
}

/* ==================== ORCHESTRATION ==================== */
function runFromRetrieval() {
  runCell4();
  runCell5();
  runCell6();
  runCell7();
  syncEmbedHeight();
}

function runFromChunking() {
  const t0 = performance.now();
  runCell2();
  runCell3();
  runFromRetrieval();
  runCell8();
  const statusEl = document.getElementById('nb-kernel-status');
  if (statusEl && state.chunkResult) {
    statusEl.textContent = `Kernel ready · ${state.chunkResult.chunks.length} chunks · ${Math.round(performance.now() - t0)} ms`;
  }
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
  const statusEl = document.getElementById('nb-kernel-status');
  if (statusEl) {
    statusEl.textContent = `Kernel ready · ${state.chunkResult.chunks.length} chunks · ${Math.round(performance.now() - t0)} ms`;
  }
  syncEmbedHeight();
}

function applyPreset(preset) {
  if (!preset) return;
  state.query = preset.query;
  state.mode = preset.recommendedMode || 'hybrid-rerank';
  state.strategy = preset.recommendedStrategy || 'section-table';
  state.ordering = preset.recommendedOrdering || 'edges-first';
  state.periodFilter = preset.periodFilter || 'all';
  document.getElementById('nb-query-input').value = state.query;
  document.getElementById('nb-period-filter').value = state.periodFilter;
  runAllCells();
}

function setupControls() {
  document.getElementById('nb-disclaimer').textContent = CORPUS_DISCLAIMER;

  const colSel = document.getElementById('nb-collection');
  clear(colSel);
  for (const col of CORPUS_COLLECTIONS) {
    const opt = el('option', '', col.label);
    opt.value = col.id;
    colSel.appendChild(opt);
  }
  colSel.value = state.collection;
  colSel.addEventListener('change', () => {
    state.collection = colSel.value;
    runAllCells();
  });

  const preSel = document.getElementById('nb-preset');
  clear(preSel);
  for (const p of PRESET_QUESTIONS) {
    const opt = el('option', '', `[${p.category}] ${p.label}`);
    opt.value = p.id;
    preSel.appendChild(opt);
  }
  preSel.addEventListener('change', () => {
    const preset = PRESET_QUESTIONS.find(p => p.id === preSel.value);
    applyPreset(preset);
  });

  document.getElementById('nb-run-all').addEventListener('click', runAllCells);
  document.getElementById('nb-reset').addEventListener('click', () => {
    state.documents = [...DOCUMENTS];
    state.tables = [...STRUCTURED_TABLES];
    state.collection = 'all';
    state.chunkSize = 360;
    state.overlap = 64;
    state.topK = 5;
    state.k1 = 1.5;
    state.b = 0.75;
    state.rrfK = 60;
    state.maxTokens = 1200;
    state.refusalThreshold = 0.14;
    colSel.value = 'all';
    preSel.selectedIndex = 0;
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

  document.getElementById('nb-add-doc-btn').addEventListener('click', () => {
    const title = document.getElementById('nb-custom-title').value.trim();
    const text = document.getElementById('nb-custom-text').value.trim();
    const collection = document.getElementById('nb-custom-collection').value;
    const fiscalPeriod = document.getElementById('nb-custom-period').value.trim() || 'Custom';
    const msg = document.getElementById('nb-add-doc-msg');
    if (!title || !text) {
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
    state.selectedDocId = id;
    state.spanDocId = id;
    state.selectedPageIdx = 0;
    msg.textContent = `Added "${title}" (${text.length} chars, ${parsedTables.length} parsed table(s)). Re-ran pipeline.`;
    runAllCells();
  });

  document.querySelectorAll('[data-strategy]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.strategy = btn.dataset.strategy;
      runFromChunking();
    });
  });

  document.getElementById('nb-span-doc-select').addEventListener('change', e => {
    state.spanDocId = e.target.value;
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

  const qInput = document.getElementById('nb-query-input');
  qInput.value = state.query;
  qInput.addEventListener('input', e => {
    state.query = e.target.value;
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
  document.getElementById('nb-period-filter').addEventListener('change', e => {
    state.periodFilter = e.target.value;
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
  bindRange('nb-budget', 'nb-budget-val', v => { state.maxTokens = v; runCell5(); runCell7(); syncEmbedHeight(); });
  bindRange('nb-threshold', 'nb-threshold-val', v => { state.refusalThreshold = v; runCell7(); runCell8(); syncEmbedHeight(); });

  document.querySelectorAll('[data-ordering]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.ordering = btn.dataset.ordering;
      runCell5();
      runCell7();
      syncEmbedHeight();
    });
  });

  bindRange('nb-scale-docs', 'nb-scale-docs-val', v => { state.scale.corpusDocs = v; renderScalingEstimator(); });
  bindRange('nb-scale-qps', 'nb-scale-qps-val', v => { state.scale.qps = v; renderScalingEstimator(); });
  bindRange('nb-scale-prefix', 'nb-scale-prefix-val', v => { state.scale.prefixCacheHitRate = v / 100; renderScalingEstimator(); });
  bindRange('nb-scale-sem', 'nb-scale-sem-val', v => { state.scale.semanticCacheHitRate = v / 100; renderScalingEstimator(); });
  document.getElementById('nb-scale-quant').addEventListener('change', e => {
    state.scale.quantization = e.target.value;
    renderScalingEstimator();
  });

  // Per-cell explicit Run buttons
  const cellRunners = {
    1: () => renderCell1(),
    2: () => runFromChunking(),
    3: () => { runCell3(); runFromRetrieval(); },
    4: () => runFromRetrieval(),
    5: () => { runCell5(); runCell7(); },
    6: () => { runCell6(); runCell7(); },
    7: () => runCell7(),
    8: () => runCell8(),
  };
  document.querySelectorAll('[data-run-cell]').forEach(btn => {
    btn.addEventListener('click', () => {
      const n = Number(btn.dataset.runCell);
      cellRunners[n]?.();
      syncEmbedHeight();
    });
  });

  // Active Jump Rail sync on hash & scroll
  const highlightRail = id => {
    document.querySelectorAll('.nb-jump-rail a').forEach(a => {
      const match = a.dataset.cellLink === id;
      a.classList.toggle('is-active', match);
      a.setAttribute('aria-current', match ? 'true' : 'false');
    });
  };
  const syncFromHash = () => {
    const hashId = window.location.hash.replace(/^#/, '');
    if (hashId) {
      highlightRail(hashId);
      const target = document.getElementById(hashId);
      if (target) target.scrollIntoView({ behavior: 'smooth' });
    } else {
      highlightRail('cell-corpus');
    }
  };
  window.addEventListener('hashchange', syncFromHash);
  syncFromHash();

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

document.addEventListener('DOMContentLoaded', () => {
  initEmbedMode();
  setupControls();
  runAllCells();
});
