import test from 'node:test';
import assert from 'node:assert/strict';

import { DOCUMENTS, STRUCTURED_TABLES, EVAL_BENCHMARK } from '../notebook-corpus.mjs';
import { checkSelectedValues as check } from '../notebook-expectations.mjs';
import { runStructuredTableLookup, runEvaluationBenchmark, scanMarkdownTables, hasSourceCells,
  synthesizeAndVerifyDraft } from '../notebook-engine.mjs';

function sample(id) {
  const question = EVAL_BENCHMARK.find(q => q.id === id);
  const table = structuredClone(STRUCTURED_TABLES.find(t => t.id === question.structuredQueryId));
  const doc = DOCUMENTS.find(d => d.id === table.docId);
  const page = doc.pages.find(p => p.pageNumber === table.pageNumber);
  const block = scanMarkdownTables(page.text).find(b => b.columns[0] === table.columns[0]);
  const result = structuredClone(runStructuredTableLookup([table], question.query));
  assert.equal(check(id, result).passed, true, id);
  assert.equal(hasSourceCells(block, result), true, id);
  return { question, table, doc, page, block, result };
}

test('Two table IDs still match when a single wrong permission count fails one answer', () => {
  const a = sample('eval-01'), b = sample('eval-28');
  const evaluate = () => runEvaluationBenchmark([a.doc, b.doc], [a.table, b.table], [a.question, b.question]);
  assert.equal(evaluate().metrics.valueMatch, 1);
  b.table.rows.find(row => row['Role Tier'] === 'client')['Allowed Domains'] = 999;
  const { metrics, counts, perQuestionResults } = evaluate();
  assert.equal(metrics.structuredMatch, 1);
  assert.equal(metrics.valueMatch, 0.5);
  // Three inputs and two calculations for Compute, two fields for each of four roles.
  assert.deepEqual([counts.casesCorrect, counts.casesChecked, counts.valuesCorrect, counts.valuesChecked], [1, 2, 12, 13]);
  assert.equal(perQuestionResults[1].failureBucket, 'C_numeric_error');
  assert.deepEqual(perQuestionResults[1].values.failures, [
    { row: 'client', column: 'Allowed Domains', expected: 1, actual: 999 },
  ]);
  assert.equal(check('no-key', a.result), null);
  assert.equal(runEvaluationBenchmark([], [], []).metrics.valueMatch, null);
});

test('A unique named role survives reordering, but missing, ambiguous or mistyped values fail', () => {
  const { result: r } = sample('eval-28');
  const client = r.matchedRows.find(x => x['Role Tier'] === 'client');
  const others = r.matchedRows.filter(x => x !== client);
  const passes = rows => check('eval-28', { ...r, matchedRows: rows }).passed;
  assert.ok(passes([...others, client]));
  assert.ok(passes(r.matchedRows.map(row => r.selectedColumns.map(key => row[key]))));
  for (const rows of [others, [...others, client, client],
    [...others, { ...client, 'Allowed Domains': '1' }],
    [...others, { ...client, 'Can read private_company': 'Yes' }]]) assert.equal(passes(rows), false);
  for (const patch of [{ tableId: 'other' }, { docId: 'other' }, { pageNumber: 99 }]) {
    assert.equal(check('eval-28', { ...r, ...patch }).passed, false);
  }
});

test('Only selected rows require a citation, and the same name twice is ambiguous', () => {
  const { result: r, block: b } = sample('eval-21');
  const selected = new Set(r.matchedRows.map(row => row[r.selectedColumns[0]]));
  const rows = b.rows.filter(row => selected.has(row[0]));
  assert.ok(rows.length < b.rows.length);
  assert.ok(hasSourceCells({ ...b, rows: [...rows].reverse() }, r));
  assert.equal(hasSourceCells({ ...b, rows: rows.slice(1) }, r), false);
  assert.equal(hasSourceCells({ ...b, rows: [...rows, rows[0]] }, r), false);
  assert.equal(hasSourceCells(b, { ...r, matchedRows: [...r.matchedRows, r.matchedRows[0]] }), false);
  assert.equal(hasSourceCells({ ...b, columns: [...b.columns, b.columns[1]] }, r), false);
});

test('A matching source passage cannot validate a changed or repeated calculated share', () => {
  const { block, result } = sample('eval-01');
  const share = result.computedMetrics.find(m => m.label.includes('Share'));
  result.computedMetrics.push({ ...share });
  assert.equal(check('eval-01', result).passed, false);
  result.computedMetrics.pop();
  share.value = '75.85%';
  assert.ok(hasSourceCells(block, result));
  assert.deepEqual(check('eval-01', result).failures, [
    { calculation: share.label, expected: '75.84%', actual: '75.85%' },
  ]);
  const { result: cash } = sample('eval-03');
  cash.computedMetrics.find(m => m.label === 'Net Cash (FY2025)').value = '$999M';
  assert.equal(check('eval-03', cash).passed, false);
});

test('A share needs each denominator row, even if a stale calculation still says 75.84%', () => {
  const { block, result } = sample('eval-01');
  assert.ok(result.requiresCompleteTable);
  result.matchedRows = result.matchedRows.filter(row => row['Operating Segment'] !== 'Sovereign Cloud Systems');
  assert.equal(hasSourceCells(block, result), false);
  block.rows = block.rows.filter(row => row[0] !== 'Sovereign Cloud Systems');
  assert.equal(hasSourceCells(block, result), false);
  assert.equal(check('eval-01', result).passed, false);
});

test('Two offsetting input errors survive the total but fail the value check', () => {
  const { table, question } = sample('eval-01');
  table.rows.find(row => row['Operating Segment'] === 'Edge and Campus Networking')['FY2025 ($M)'] += 10;
  table.rows.find(row => row['Operating Segment'] === 'Sovereign Cloud Systems')['FY2025 ($M)'] -= 10;
  const result = runStructuredTableLookup([table], question.query);
  assert.deepEqual(result.computedMetrics.map(m => m.value), ['$14,820M', '75.84%']);
  assert.equal(check(question.id, result).failures.length, 2);
});

test('Selected columns must include a value and have unique names', () => {
  const { block, result } = sample('eval-01');
  const [label, amount] = result.selectedColumns;
  for (const selectedColumns of [[label, amount, amount], [label]]) {
    const changed = { ...result, selectedColumns };
    assert.equal(check('eval-01', changed).passed, false);
    assert.equal(hasSourceCells(block, changed), false, selectedColumns.join(' | '));
  }
});

test('A nested array is not a numeric source cell even if it stringifies to the printed amount', () => {
  const { block, result } = sample('eval-01');
  result.matchedRows.find(row => row['Operating Segment'] === 'Data Center Compute')['FY2025 ($M)'] = ['11240'];
  assert.equal(check('eval-01', result).passed, false);
  assert.equal(hasSourceCells(block, result), false);
});

test('Grouping and trailing zeros are safe, malformed units and changed digits are not', () => {
  const { block, result } = sample('eval-01');
  const row = block.rows.find(cells => cells[0] === 'Data Center Compute');
  const index = block.columns.indexOf('FY2025 ($M)');
  for (const [ok, formats] of [[true, ['+11240', '11,240.00']], [false,
    ['11,24', '11240%', '1.124e4', '11,240.01', '11240.000000000000001']]]) {
    for (const text of formats) {
      row[index] = text;
      assert.equal(hasSourceCells(block, result), ok, text);
    }
  }
});

test('A table citation needs the right page, complete text, and the actual input cells', () => {
  const { page, question, result: r } = sample('eval-01');
  const passage = { id: 'passage', citationId: 'E1', docId: r.docId, pageNumber: r.pageNumber,
    fiscalPeriod: r.fiscalPeriod, text: page.text, rerankScore: 1 };
  const cite = patch => synthesizeAndVerifyDraft([{ ...passage, ...patch }], r, question.query)
    .claimChecks.at(-1).citationId;
  assert.equal(cite({}), 'E1');
  for (const patch of [{ docId: 'other' }, { pageNumber: 1 }, { tableSplit: true },
    { text: page.text.replace('| 11240 |', '| 11241 |') }]) assert.equal(cite(patch), 'T1');
});
