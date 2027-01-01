import test from 'node:test';
import assert from 'node:assert/strict';
import { DOCUMENTS, STRUCTURED_TABLES, PRESET_QUESTIONS, PROJECT_SOURCE_DOCUMENTS } from '../notebook-corpus.mjs';
import {
  scanMarkdownTables, parseMarkdownTables, csvPage, tableRowPreview, chunkDocuments, buildVectorIndex,
  checkAnswerReuse, compareAnswerReuse, runRetrievalPipeline, runStructuredTableLookup, assemblePromptContext, synthesizeAndVerifyDraft,
} from '../notebook-engine.mjs';

const raw = [
  '| Division | FY2025 ($M) | FY2024 ($M) |',
  '| --- | ---: | ---: |',
  '| Optical \\| Switch | | 600 |',
  '| Other | 40 | 400 |',
].join('\r\n');
const local = text => parseMarkdownTables(text, 'custom-model', 'Optical revenue', 'Custom', 4);
const preset = id => PRESET_QUESTIONS.find(p => p.id === 'preset-' + id).query;
const find = id => STRUCTURED_TABLES.find(t => t.id === 'tbl-' + id);
const lookup = (tables, query) => runStructuredTableLookup(tables, query);
const ev = text => ({ docId: 'custom-model', pageNumber: 4, citationId: 'E1', text,
  fiscalPeriod: 'FY2025', sourceRank: 1, bm25Score: 10 });

test('escaped pipes, empty cells, multiple tables and original UTF-16 spans stay aligned', () => {
  const second = 'Case | Result | Comment\n:--- | :---: | ---:\nA | two<br/>lines | safe <script>\nB | ok | C:\\\\';
  const page = '🔎 First example\r\n' + raw + '\r\n\r\nSecond example\n' + second;
  const [one, two] = local(page);
  assert.equal(one.id, 'custom-model-p4-t1');
  assert.equal(two.id, 'custom-model-p4-t2');
  assert.deepEqual(one.rows[0], ['Optical | Switch', '', '600']);
  assert.deepEqual(two.rows, [['A', 'two\nlines', 'safe <script>'], ['B', 'ok', 'C:\\']]);
  assert.equal(page.slice(one.startUtf16, one.endUtf16).trimEnd(), raw);
  assert.equal(page.slice(two.startUtf16, two.endUtf16), second);
  assert.notEqual(parseMarkdownTables(raw, 'custom-model', 'Optical revenue', 'Custom', 1)[0].id, one.id);
  assert.equal(tableRowPreview(raw), '');
  assert.equal(tableRowPreview(second, true), '');
  assert.match(tableRowPreview(second), /^A · Result two\nlines · Comment safe <script>$/);
});

test('damaged or ambiguous headings, clipped rows and code examples stay as source text', () => {
  for (const value of [
    '|Name||\n|---|---|\n|A|12|',
    '|Name|name|\n|---|---|\n|A|12|',
    '|Name|Amount|\n|---|---|\n|A|12|20|',
    '|Name|Amount|\n|---|---|\n|A|12|\n|B|',
    '|Name|Amount|\n|---|---|',
    '|Name|Amount|\n|---|abc|\n|A|12|',
  ]) {
    assert.ok(scanMarkdownTables(value)[0]?.reason);
    assert.deepEqual(local(value), []);
  }
  assert.deepEqual(local('~~~md\n' + raw + '\n~~~\n'), []);
  assert.deepEqual(local('x \\| y\nordinary prose | still prose'), []);
  assert.deepEqual(local('|A|12|\n|B|13|'), []);
  const broken = { ...ev('| Optical Switch | 600 |\n| Other | 400 |'), tableSplit: true };
  assert.equal(synthesizeAndVerifyDraft([broken], null, 'Optical Switch').status, 'REFUSE');
});

test('fixed slices preserve literal text, including overlap, without manufacturing headings', () => {
  const doc = DOCUMENTS.find(d => d.id === 'fin-fy2025-10k');
  const { chunks } = chunkDocuments([doc], { strategy: 'fixed', chunkSize: 180, overlap: 45 });
  assert.ok(chunks.some(c => c.tableSplit && c.overlapChars));
  for (const chunk of chunks) {
    const page = doc.pages.find(p => p.pageNumber === chunk.pageNumber);
    assert.equal(chunk.rawText, page.text.slice(chunk.startUtf16, chunk.endUtf16));
    if (chunk.tableSplit) assert.equal(tableRowPreview(chunk.rawText, true), '');
  }
});

test('quoted CSV keeps multiline fields and rows past the first display batch exactly once', () => {
  const csv = 'Name,Units,Note\r\n"Optical | Switch",,"one\r\ntwo, ""quoted"""\r\n' +
    Array.from({ length: 45 }, (_, i) => 'item-' + i + ',' + i + ',ok').join('\n');
  const page = csvPage(csv, 'upload-1', 'Local rows');
  assert.equal(page.sourceText, csv);
  assert.equal(page.tables.length, 1);
  assert.equal(page.tables[0].rows.length, 46);
  assert.deepEqual(page.tables[0].rows[0], ['Optical | Switch', '', 'one\r\ntwo, "quoted"']);
  assert.deepEqual(scanMarkdownTables(page.text)[0].rows[0], ['Optical | Switch', '', 'one\ntwo, "quoted"']);
  assert.deepEqual(page.tables[0].rows.at(-1), ['item-44', '44', 'ok']);
  assert.ok(csvPage('One,Two\nA,1,2', 'upload-2', 'Ragged').tableIssue);
  assert.throws(() => csvPage('Name,Count\n"unclosed,2', 'upload-3', 'Broken'), /quote/);
});

test('one changed year switches from refusal to the supported original column', () => {
  const q = 'How much revenue did Optical Switch earn in FY2025?';
  const missing = lookup(local(raw), q);
  assert.ok(missing.evidenceIncomplete);
  assert.match(missing.refusalReason, /Optical \| Switch.*FY2025/);
  assert.deepEqual(missing.source, { docId: 'custom-model', pageNumber: 4 });
  assert.equal(synthesizeAndVerifyDraft([ev(raw)], missing, q).status, 'REFUSE');
  const prior = lookup(local(raw), q.replace('FY2025', 'FY2024'));
  assert.equal(prior.matched, true);
  assert.deepEqual(prior.selectedColumns, ['Division', 'FY2024 ($M)']);
  assert.deepEqual(prior.matchedRows[0], ['Optical | Switch', '600']);
  assert.ok(prior.computedMetrics.every(m => !m.value.includes('FY2025')));
  for (const cell of ['1<br>2', 'N/A', '1,2', '€12 and $30']) {
    assert.ok(lookup(local(raw.replace('| | 600', '| ' + cell + ' | 600')), q).evidenceIncomplete);
  }
});

test('the 28 calculation matrices agree with their source pages, including every label and value', () => {
  for (const table of STRUCTURED_TABLES) {
    const source = DOCUMENTS.find(d => d.id === table.docId).pages.find(p => p.pageNumber === table.pageNumber);
    assert.ok(source.tables.includes(table));
    const block = scanMarkdownTables(source.text).find(b => !b.reason && b.columns[0] === table.columns[0]);
    assert.deepEqual(block.columns, table.columns, table.id);
    assert.equal(block.rows.length, table.rows.length, table.id);
    table.rows.forEach((row, i) => table.columns.forEach((col, j) => {
      const actual = block.rows[i][j];
      const expected = row[col];
      if (typeof expected === 'number') {
        assert.ok(actual.trim());
        assert.equal(Number(col.includes('%') ? actual.replace(/%$/, '') : actual), expected, table.id + ' ' + col);
      } else assert.equal(actual, expected, table.id + ' ' + col);
    }));
  }
});

test('removing a denominator row or its value prevents a share even when nearby prose contains a number', () => {
  const table = find('segment-fy2025');
  const query = preset('segment-fy2025');
  const text = 'FY2025 Compute revenue of 11,240 appears in a different passage.';
  for (const rows of [
    table.rows.slice(0, 2),
    [...table.rows, table.rows[0]],
    table.rows.map((row, i) => i === 1 ? { ...row, 'FY2025 ($M)': '' } : row),
  ]) {
    const result = lookup([{ ...table, rows }], query);
    assert.ok(result.evidenceIncomplete);
    assert.equal(synthesizeAndVerifyDraft([ev(text)], result, query).status, 'REFUSE');
  }
  const reversed = lookup([{ ...table, rows: [...table.rows].reverse() }], query);
  assert.deepEqual(reversed.computedMetrics.map(m => m.value), ['$14,820M', '75.84%']);
});

test('a changed division name can hide a missing division without changing row count or sales', () => {
  const table = find('segment-fy2025');
  const query = preset('segment-fy2025');
  const [label, sales] = table.columns;
  const [compute, network, cloud] = table.rows;
  const renamed = [compute, network, { ...cloud, [label]: compute[label] }];
  assert.deepEqual(renamed.map(row => row[sales]), table.rows.map(row => row[sales]));

  const missing = lookup([{ ...table, rows: renamed }], query);
  assert.ok(missing.evidenceIncomplete);
  assert.match(missing.refusalReason, /Missing row/);
  assert.ok(missing.refusalReason.includes(cloud[label]));
  assert.deepEqual(missing.computedMetrics, []);
  const prose = ev('FY2025 Compute revenue of 11,240 appears in a different passage.');
  assert.equal(synthesizeAndVerifyDraft([prose], missing, query).status, 'REFUSE');

  const extra = lookup([{ ...table, rows: [...table.rows, compute] }], query);
  assert.match(extra.refusalReason, /repeated rows/);
});

test('same-page prose cannot stand in for a table outside the prompt', () => {
  const q = preset('segment-fy2025');
  const result = lookup(STRUCTURED_TABLES, q);
  const context = { ...ev('FY2025 Compute revenue of 11,240 appears in the filing.'), docId: result.docId, pageNumber: 2 };
  const draft = synthesizeAndVerifyDraft([context], result, q);
  assert.deepEqual(draft.citations.map(c => c.citationId), ['T1']);
  assert.match(draft.claimChecks.at(-1).note, /outside the packed passages/);
});

test('the Agent Continue diagnostic uses project evidence without a throughput or cost table', () => {
  assert.equal(lookup(STRUCTURED_TABLES, preset('systems-agent-continue')).matched, false);
  const project = PROJECT_SOURCE_DOCUMENTS.find(d => d.id === 'public-ac-pairing-check');
  const index = buildVectorIndex(chunkDocuments(PROJECT_SOURCE_DOCUMENTS, { strategy: 'section-table' }).chunks);
  const result = runRetrievalPipeline(index, project.query, { mode: 'hybrid-rerank', topK: 5 });
  const ctx = assemblePromptContext(result.selectedCandidates, project.query, { projectSources: true });
  const draft = synthesizeAndVerifyDraft(ctx.orderedEvidence, null, project.query);
  assert.match(draft.draftText, /403.*invalid_extension_token/);
  assert.deepEqual([...new Set(draft.citations.map(c => c.docId))], [project.id]);
  assert.match(project.source.url, /\/blob\/[0-9a-f]{40}\/bridge\/streamable-http-server\.mjs#L3286-L3292/);
});

test('role permissions, model speeds, forum cases and audit findings are separate observations', () => {
  const roles = lookup(STRUCTURED_TABLES, preset('systems-weflow-rbac'));
  assert.deepEqual(roles.computedMetrics.map(m => m.label), ['client', 'welcoming', 'sales', 'dev']);
  const gate = lookup(STRUCTURED_TABLES, preset('ops-oob-sha256'));
  assert.equal(gate.tableId, 'tbl-oob-approval-gates');
  assert.equal(gate.matchedRows.length, 3);
  for (const id of ['speculative-speedup', 'zebra-audit-counts', 'retrieval-modes-bench']) {
    const table = find(id);
    const result = lookup([table], 'Compare ' + table.title);
    assert.ok(result.matched);
    assert.ok(result.computedMetrics.every(m => !/of total|Sum |diff /.test(m.value)));
  }
});

test('a two-part question cites both pages and cannot silently lose the second answer', () => {
  const q = preset('structured-cash-geo');
  const cash = find('balance-fy2025');
  const region = find('region-fy2025');
  for (const pair of [[cash, region], [region, cash]]) {
    const result = lookup(pair, q);
    assert.equal(result.computedMetrics[0].value, '$7,330M');
    assert.equal(result.related[0].computedMetrics[1].value, '65.05%');
    const draft = synthesizeAndVerifyDraft([ev('The FY2025 net cash and North America share require two tables.')], result, q);
    assert.match(draft.draftText, /7,330M.+65.05%/);
    assert.deepEqual(draft.citations.filter(c => c.citationId.startsWith('T')).map(c => [c.docId, c.pageNumber]), [
      [cash.docId, cash.pageNumber], [region.docId, region.pageNumber],
    ]);
  }
  for (const table of [cash, region]) assert.equal(lookup([table], q).evidenceIncomplete, true);
});

test('a repeated question still needs current permission and every resolved qualifier', () => {
  const saved = {
    question: 'How much?', entity: 'A', measure: 'Net income', end: '2024-07-28', duration: '3 months',
    unit: 'USD millions', revision: 'a1', scope: 'One library',
  };
  const next = { ...saved, allowed: true };
  assert.equal(checkAnswerReuse(saved, next).decision, 'eligible');
  for (const allowed of [false, null, undefined, 1, 'yes']) {
    assert.equal(checkAnswerReuse(null, { ...next, allowed }).decision, 'deny');
  }
  for (const field of Object.keys(saved)) {
    assert.deepEqual(checkAnswerReuse(saved, { ...next, [field]: 'other' }), { decision: 'miss', field });
    for (const invalid of ['', ' ', undefined, null]) {
      assert.equal(checkAnswerReuse({ ...saved, [field]: invalid }, next).decision, 'incomplete');
      assert.equal(checkAnswerReuse(saved, { ...next, [field]: invalid }).decision, 'incomplete');
    }
  }
});

test('the score follows the active index while the decision follows the request', () => {
  const scores = [];
  for (const documents of [DOCUMENTS, PROJECT_SOURCE_DOCUMENTS]) {
    const index = buildVectorIndex(chunkDocuments(documents).chunks);
    const decision = name => compareAnswerReuse(index, name);
    const year = decision('year');
    const [a, b] = year.pair.map(query => runRetrievalPipeline(index, query).queryVector);
    const dot = a.reduce((v, term, i) => v + term * b[i], 0);
    assert.ok(Math.abs(year.similarity - dot) < 1e-8);
    assert.equal(year.field, 'end');
    scores.push(dot);
    const report = decision('report');
    const [first, second] = [report.prompt, report.prompt.replace('2025', '2024')].map(
      q => runRetrievalPipeline(index, q).queryVector,
    );
    assert.ok(Math.abs(report.similarity - first.reduce((s, v, i) => s + v * second[i], 0)) < 1e-8);
    assert.equal(report.field, 'revision');
    assert.equal(report.decision, 'miss');
    assert.equal(report.indexed, index.chunks.length);
    for (const field of ['duration', 'unit', 'scope', 'revision']) {
      const outcome = decision(field);
      assert.ok(Math.abs(outcome.similarity - 1) < 1e-8);
      assert.equal(outcome.decision, 'miss');
      assert.equal(outcome.field, field);
    }
    assert.equal(decision('withdrawn').decision, 'deny');
    assert.equal(decision('same').decision, 'eligible');
    assert.deepEqual(decision('__proto__'), decision('duration'));
  }
  assert.ok(Math.abs(scores[0] - scores[1]) > 1e-6);
});
