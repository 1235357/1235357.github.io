// Reconcile the synthetic reports before evaluating a retrieval result.
import test from 'node:test';
import assert from 'node:assert/strict';
import { DOCUMENTS, STRUCTURED_TABLES, EVAL_BENCHMARK } from '../notebook-corpus.mjs';

const docs = DOCUMENTS.filter(doc => doc.id.startsWith('fin-') && doc.title.includes('Horizon Photonics'));
const pages = Object.fromEntries(docs.flatMap(doc => doc.pages.map(page => [page.label, page.text])));
const tables = STRUCTURED_TABLES.filter(t => docs.some(d => d.id === t.docId));
const byId = Object.fromEntries(tables.map(t => [t.id, t]));
const question = number => EVAL_BENCHMARK.find(q => q.id === 'eval-' + String(number).padStart(2, '0'));
const rows = id => byId[id].rows;
const income = rows('tbl-income-fy2025');
const balance = rows('tbl-balance-fy2025');
const segments = rows('tbl-segment-fy2025');
const regions = rows('tbl-region-fy2025');
const quarterly = rows('tbl-quarterly-cadence-fy2025');
const capex = rows('tbl-capex-fy2025');
const Y25 = 'FY2025 ($M)';
const Y24 = 'FY2024 ($M)';
const line = (label, col = Y25) => income.find(r => r['Line Item'] === label)[col];
const cash = (label, col = Y25) => balance.find(r => r['Balance Sheet & Cash Flow Item'] === label)[col];
const sum = (list, key) => list.reduce((total, row) => total + row[key], 0);
const money = value => '$' + value.toLocaleString('en-US');
const amounts = line => [...line.matchAll(/\$([0-9][0-9,]*)/g)].map(m => Number(m[1].replaceAll(',', '')));
const paragraph = (label, anchor) => {
  const result = pages[label].split(/\n\n/).find(p => p.includes(anchor));
  assert.ok(result, label + ' has no paragraph for ' + anchor);
  return result;
};

// Monetary amounts here are integer millions. Round ratios once, including ties
// such as FY2024 R&D growth of 43.75% displayed to one decimal place.
function roundRatio(num, den) {
  assert.ok(Number.isSafeInteger(num) && Number.isSafeInteger(den) && den > 0);
  return Math.sign(num) * Math.floor((2 * Math.abs(num) + den) / (2 * den));
}
function pct(num, den, digits = 2) {
  const scale = 10 ** digits;
  return (roundRatio(num * 100 * scale, den) / scale).toFixed(digits) + '%';
}
const growth = (a, b, digits = 2) => (a >= b ? '+' : '') + pct(a - b, b, digits);
function markdown(label) {
  const grid = pages[label].split('\n').filter(s => s.startsWith('|'))
    .map(line => line.slice(1, -1).split('|').map(cell => cell.trim()));
  assert.ok(grid.length >= 3, label + ' has no data');
  assert.ok(grid[1].every(s => /^:?-{3,}:?$/.test(s)), label + ' separator');
  return [grid[0], ...grid.slice(2)];
}

test('Every structured Horizon row matches the Markdown on the cited document page', () => {
  assert.equal(docs.length, 15);
  assert.equal(Object.keys(pages).length, 60);
  assert.equal(tables.length, 12);
  for (const table of tables) {
    const page = docs.find(doc => doc.id === table.docId).pages.find(p => p.pageNumber === table.pageNumber);
    assert.deepEqual(page.tables.map(t => t.id), [table.id]);
    const [header, ...md] = markdown(page.label);
    assert.deepEqual(header, table.columns, table.id);
    assert.deepEqual(md, table.rows.map(row => header.map(col => {
      const x = row[col];
      return col === 'Impact (bps)' && x > 0 ? '+' + x : String(x);
    })), table.id);
  }
});

test('Annual comparisons retain both fiscal years and the same prior-year figures', () => {
  const reports = ['FY2023-P1', 'FY2024-P1', 'FY2025-P1'];
  const history = new Map();
  for (const [i, page] of reports.entries()) {
    const [header, ...data] = markdown(page);
    const year = i + 2023;
    assert.deepEqual(header.slice(1, 3), ['FY' + year + ' ($M)', 'FY' + (year - 1) + ' ($M)']);
    for (const [label, now, prior, change] of data) {
      assert.equal(change, growth(+now, +prior, year === 2025 ? 2 : 1), page + ' ' + label);
      const previous = (year - 1) + ':' + label;
      if (history.has(previous)) assert.equal(+prior, history.get(previous), previous);
      history.set(previous, +prior);
      history.set(year + ':' + label, +now);
    }
  }
  for (const year of [2023, 2024, 2025]) {
    const amount = name => history.get(year + ':' + name);
    assert.equal(amount('Consolidated revenue') - amount('Cost of revenue'), amount('Gross profit'));
  }
  assert.deepEqual(income.map(row => [row[Y25], row[Y24]]), [
    [14820, 9410], [4150, 3090], [10670, 6320], [1840, 1380], [6420, 3650], [5310, 3020],
  ]);
  assert.equal(pct(3820, 6120, 1), '62.4%');
  assert.equal(((3820 / 6120 - 2690 / 4480) * 10000).toFixed(2), '237.37');
  assert.match(pages['FY2023-P1'], /237\.37 basis points/);
  assert.equal((line('Net income', Y24) / 1253).toFixed(2), '2.41');
});

test('Segment, geography, income and cash tables use each prior-year denominator', () => {
  for (const row of [...income, ...balance, ...segments, ...regions]) {
    assert.equal(row['YoY %'], growth(row[Y25], row[Y24]), JSON.stringify(row));
  }
  for (const [set, share] of [[segments, 'Revenue Share %'], [regions, 'Share %']]) {
    for (const year of [Y25, Y24]) assert.equal(sum(set, year), line('Consolidated revenue', year));
    for (const row of set) assert.equal(row[share], pct(row[Y25], line('Consolidated revenue')));
  }
  assert.deepEqual(amounts(paragraph('FY2024-P2', 'Segment revenue')), segments.map(r => r[Y24]));
  assert.deepEqual(amounts(paragraph('FY2024-P3', 'Regional revenue')), regions.map(r => r[Y24]));
  assert.deepEqual(amounts(paragraph('GEO2025-P1', 'Consolidated')), [14820, ...regions.map(r => r[Y25])]);
  assert.equal(segments.find(r => r['Operating Segment'] === 'Data Center Compute')[Y25], 11240);
  assert.equal(pct(11240, 14820), '75.84%');
  assert.deepEqual(question(1).expectedKeywords, ['11240', '75.84%', 'FY2025']);
  const historic = amounts(paragraph('FY2023-P2', 'Data Center Compute'));
  assert.equal(historic.reduce((s, n) => s + n, 0), 6120);
  assert.match(pages['FY2024-P2'], /31 percent.*19 percent and 12 percent/);
  assert.match(pages['OPS2025-P2'], /38 percent.*22 percent and 16 percent.*31 percent/);
  assert.match(pages['Q1FY26-P4'], /41 percent of Q1 FY2026 bookings/);
});

test('Q1 FY2026 compares two quarters, separate from the FY2022 annual amount of 4480', () => {
  const items = rows('tbl-q1-fy2026');
  const now = 'Q1 FY2026 ($M)', prior = 'Q1 FY2025 ($M)';
  assert.equal(sum(items, now), 4480);
  assert.equal(sum(items, prior), quarterly[0]['Revenue ($M)']);
  for (const row of items) {
    assert.equal(row['Q1 Share %'], pct(row[now], sum(items, now)));
    assert.equal(row['YoY %'], growth(row[now], row[prior]));
  }
  assert.equal(growth(sum(items, now), sum(items, prior)), '+40.88%');
  assert.equal(pct(items[0][prior], sum(items, prior)), '75.79%');
  assert.match(pages['FY2025-CAD-P2'], /75\.79%/);
  assert.equal(pct(3288, 4480, 1), '73.4%');
  assert.equal(pct(2020, 4480, 1), '45.1%');
  assert.deepEqual(amounts(paragraph('Q1FY26-P2', 'Cash and marketable')), [9520, 1580, 9520 - 1580]);
  assert.deepEqual(amounts(paragraph('Q1FY26-P3', 'Operating cash flow')), [1540, 210, 1540 - 210]);
});

test('Quarterly gross profit reconciles to annual operations before any rate is rounded', () => {
  const gm = [], keywords = [];
  let gross = 0;
  let operatingMargin = [];
  for (const [i, row] of quarterly.entries()) {
    assert.equal(row['Fiscal Quarter'], 'Q' + (i + 1) + ' FY2025');
    const revenue = row['Revenue ($M)'], opex = row['OpEx ($M)'], op = row['Operating Income ($M)'];
    const gp = op + opex;
    gross += gp;
    gm.push(gp / revenue);
    operatingMargin.push(op / revenue);
    assert.equal(row['Gross Margin %'], pct(gp, revenue), row['Fiscal Quarter']);
    keywords.push(String(revenue), pct(gp, revenue), String(opex));
  }
  assert.deepEqual(question(33).expectedKeywords, keywords);
  assert.equal(sum(quarterly, 'Revenue ($M)'), line('Consolidated revenue'));
  assert.equal(sum(quarterly, 'Operating Income ($M)'), line('Operating income'));
  assert.equal(sum(quarterly, 'OpEx ($M)'), line('Research and development') + 2410);
  assert.equal(gross, line('Gross profit'));
  assert.equal(line('Consolidated revenue') - gross, line('Cost of revenue'));
  assert.equal(((gm[3] - gm[0]) * 10000).toFixed(2), '225.12');
  assert.equal(Math.round((operatingMargin[3] - operatingMargin[0]) * 10000), 620);
  assert.match(pages['FY2025-CAD-P2'], /70\.79%.*73\.04%.*225 basis points/);
  assert.match(pages['FY2025-CAD-P2'], /39\.97%.*46\.17%.*620 basis points/);
  for (const [column, label] of [['Revenue ($M)', 'P2'], ['OpEx ($M)', 'P2'], ['Operating Income ($M)', 'P1']]) {
    const increase = pct(quarterly[3][column] - quarterly[0][column], quarterly[0][column]);
    assert.ok(pages['FY2025-CAD-' + label].includes(increase));
  }
  assert.deepEqual(amounts(paragraph('FY2025-CAD-P1', 'Q4 FY2025 gross profit')), [1976, 1150, 3126, 4280]);
});

test('The bridge distinguishes the opening level, seven drivers, a residual and display rounding', () => {
  const bridge = rows('tbl-margin-bridge-fy2025');
  const gm = year => line('Gross profit', year) / line('Consolidated revenue', year);
  const opening = Math.round(gm(Y24) * 10000), closing = Math.round(gm(Y25) * 10000);
  const exact = (gm(Y25) - gm(Y24)) * 10000;
  assert.deepEqual([opening, closing], [6716, 7200]);
  assert.equal(exact.toFixed(2), '483.47');
  assert.equal((closing - opening - exact).toFixed(2), '0.53');
  assert.deepEqual(bridge.map(r => r['Impact (bps)']), [0, 340, 190, 65, -115, -45, 35, 30, -16]);
  let cumulative = opening;
  for (const r of bridge) {
    cumulative += r['Impact (bps)'];
    assert.equal(r['Cumulative GM %'], (cumulative / 100).toFixed(2) + '%', r['Margin Bridge Driver']);
  }
  assert.equal(cumulative, closing);
  assert.equal(sum(bridge.slice(1, -1), 'Impact (bps)'), 500);
  assert.match(bridge.at(-1)['Margin Bridge Driver'], /unallocated/i);
  assert.match(pages['FIN-GMB-P4'], /483\.47 basis points/);
  assert.match(pages['FIN-GMB-P4'], /0\.53 basis points.*-16 bps.*unallocated/);
  const named = bridge.filter(r => question(21).query.includes(r['Margin Bridge Driver']));
  assert.deepEqual(named.map(r => String(r['Impact (bps)'])), ['340', '-115']);
  assert.deepEqual(question(21).expectedKeywords, ['340', '-115']);
});

test('All four capex programs total 740 while the first three total 670', () => {
  assert.equal(sum(capex, Y25), 740);
  assert.equal(sum(capex.slice(0, 3), Y25), 670);
  assert.equal(sum(capex, Y24), 520);
  assert.deepEqual(capex.map(r => r[Y24]), [210, 160, 95, 55]);
  assert.deepEqual(amounts(paragraph('FY2024-P4', 'capital expenditures')), [520, 210, 160, 95, 55]);
  assert.deepEqual(amounts(paragraph('CAPEX25-P1', 'first three')), [740, 520, 670, 70]);
  for (const row of capex) {
    assert.equal(row['Capex Share %'], pct(row[Y25], sum(capex, Y25)));
    assert.ok(question(17).query.includes(row['Capital Allocation Program']));
  }
  assert.deepEqual(question(17).expectedKeywords, [...capex.map(r => String(r[Y25])), '740']);
  assert.match(question(17).query, /total.*four/);
});

test('Free cash flow has a separate other-investment deduction for FY2025', () => {
  for (const [year, other, netCash] of [[Y25, 80, 7330], [Y24, 0, 3530]]) {
    const fcf = cash('Operating cash flow', year) - sum(capex, year) - other;
    assert.equal(fcf, cash('Free cash flow', year));
    assert.equal(cash('Cash and marketable securities', year) - cash('Long-term debt obligations', year), netCash);
    assert.ok(pages['FY2025-P3'].includes(money(netCash)));
    assert.ok(pages['CAPEX25-P3'].includes(pct(fcf, line('Consolidated revenue', year), 1).replace('%', ' percent')));
  }
  assert.deepEqual(amounts(paragraph('FY2025-P3', 'Operating cash flow rose')), [5610, 820, 740, 80, 4790]);
  assert.deepEqual(amounts(paragraph('FY2025-P3', 'For FY2024')), [3480, 520, 0, 2960]);
  assert.equal(pct(cash('Free cash flow'), line('Net income'), 1), '90.2%');
  for (const label of ['FY2025-P3', 'GEO2025-P2', 'CAPEX25-P3', 'CAPEX25-P4', 'FY2025-WC-P2', 'FY2025-WC-P4']) {
    assert.match(pages[label], /\$740 million[^\n]*\$80 million[^\n]*other cash investment/, label);
  }
});

test('Debt, annualized coupons and EBIT proxy share the closing principal basis', () => {
  const debt = rows('tbl-debt-schedule');
  const principal = sum(debt, 'Principal ($M)');
  assert.equal(principal, cash('Long-term debt obligations'));
  assert.equal(sum(debt, 'Prior Year ($M)'), cash('Long-term debt obligations', Y24));
  const coupons = debt.map(row => {
    const bps = Number(row['Coupon %'].replace(/[.%]/g, ''));
    return roundRatio(row['Principal ($M)'] * bps, 100);
  });
  assert.deepEqual(coupons, [2624, 2581, 2080]); // hundredths of a million
  const total = coupons.reduce((a, b) => a + b, 0);
  assert.equal(total, 7285);
  assert.equal(pct(total, principal * 100), '4.50%');
  assert.equal(pct(debt[0]['Principal ($M)'], principal), '39.51%');
  assert.equal((line('Operating income') * 100 / total).toFixed(2), '88.13');
  assert.match(pages['DEBT2025-P2'], /operating income as a proxy for EBIT.*\$6,420M \/ \$72\.85M = 88\.13x/);
  assert.match(pages['DEBT2025-P2'], /cannot establish audited interest coverage or covenant compliance/i);
  assert.deepEqual(debt.map(r => r['Prior Year ($M)'] - r['Principal ($M)']), [100, 70, 100]);
  assert.equal((principal / line('Operating income')).toFixed(2), '0.25');
  assert.deepEqual(amounts(pages['DEBT2025-P3']), [14820, 13931, 889]);
});

test('CCC subtracts DPO, and consolidated DSO is separate from regional DSO', () => {
  const working = rows('tbl-working-capital-fy2025');
  for (const year of ['FY2025', 'FY2024']) {
    const [dso, dio, dpo, ccc] = working.map(r => r[year]);
    assert.equal(dso + dio - dpo, ccc);
  }
  for (const row of working) {
    const delta = row.FY2025 - row.FY2024;
    assert.equal(row['YoY Delta'], (delta > 0 ? '+' : '') + delta + ' days');
  }
  assert.deepEqual(working.map(r => r.FY2024), [51, 79, 49, 81]);
  assert.deepEqual(working.map(r => r.FY2025), [44, 68, 54, 58]);
  assert.match(pages['FY2024-P3'], /DSO\) averaged 51 days in FY2024/);
  assert.match(pages['GEO2025-P4'], /38 days for North America.*51 days for the European sovereign.*44 days/);
  assert.equal((365 / 68).toFixed(2), '5.37');
  assert.equal(roundRatio(line('Consolidated revenue') * 23, 3650) * 10, 930);
  assert.match(pages['FY2025-WC-P4'], /estimate cannot establish realized cash savings/);
});

test('RPO figures are rolling forecasts, distinct from revenue and a product subset', () => {
  const table = byId['tbl-backlog-quarterly'];
  const snapshots = table.rows;
  const [q1, , q3, q4] = snapshots;
  const booked = 'Booked Backlog ($M)', expected = 'Recognized ($M)';
  for (const text of [table.title, pages['FIN-RPO-P1'], question(22).query]) {
    assert.match(text, /expect\w*.*next 12 months/i);
  }
  assert.deepEqual(question(22).expectedKeywords, snapshots.flatMap(r => [String(r[booked]), String(r[expected])]));
  assert.ok(snapshots.every((r, i) => r[booked] >= r[expected] && r[expected] !== quarterly[i]['Revenue ($M)']));
  assert.equal(q4[booked] - q1[booked], 2140);
  assert.equal(q4[expected] - q1[expected], 1680);
  assert.equal(q4[booked] - q4[expected], 1830);
  assert.equal(pct(q4[expected], q4[booked], 1), '71.5%');
  assert.equal(q3[expected], 3980);
  assert.match(pages['CAPEX25-P2'], /\$3,980 million of the \$6,420 million.*72 percent of the subset/);
  assert.match(pages['FIN-RPO-P1'], /forecast windows overlap/i);
  assert.match(pages['FIN-RPO-P1'], /Actual revenue during Q4 FY2025 was \$4,280 million/);
  // Same values, different measures. Retain these controls without interpreting sums as revenue.
  assert.equal(sum(snapshots, expected), line('Consolidated revenue'));
  assert.equal(q1[booked], quarterly[3]['Revenue ($M)']);
  assert.equal(q4[booked], line('Operating income'));
});

test('Named R&D charges reconcile through their subtotal to total annual expense', () => {
  const [subtotal, total, masks, firmware, labs, other] = amounts(pages['FIN-RD-P1']);
  assert.deepEqual([masks, firmware, labs, other], [610, 440, 370, 420]);
  assert.equal(masks + firmware + labs, subtotal);
  assert.equal(subtotal + other, total);
  assert.equal(total, line('Research and development'));
  assert.match(pages['OPS2025-P3'], /\$1,840 million/);
  assert.match(pages['FIN-RD-P3'], /\$88 million.*capitalization/);
  assert.match(pages['FIN-RD-P4'], /income tax provision by \$94 million/);
  assert.deepEqual(question(23).expectedKeywords, ['610', '440', '370', '1,420', '1,840', '420']);
  assert.match(question(23).query, /mask sets.*firmware.*qualification labs.*subtotal.*total/i);
  assert.match(pages['FIN-WF-P1'], /\$920 million.*300 mm.*\$490 million on the FY2025/);
  assert.match(pages['FIN-WF-P1'], /8\.5 percent.*undrawn wafer lots in each quarter/);
});

test('ARR is a closing run rate and each cohort has its own retention denominator', () => {
  const tiers = rows('tbl-customer-cohorts-fy2025');
  const arr = 'FY2025 ARR ($M)';
  assert.equal(sum(tiers, 'Active Accounts'), 191);
  assert.equal(sum(tiers, arr), 14820);
  assert.equal(sum(tiers.slice(2), arr), 3220);
  assert.equal(sum(tiers.slice(2), 'Active Accounts'), 148);
  assert.equal(pct(tiers[0][arr], sum(tiers, arr), 1), '56.8%');
  assert.match(pages['FY2025-COH-P1'], /recurring run rate at a point in time/);
  assert.match(pages['FY2025-COH-P2'], /56\.8% of total ARR/);
  assert.match(pages['FY2025-COH-P4'], /starting recurring revenue/);
});

test('Expected source IDs and deliberately unanswered period or currency requests stay intact', () => {
  for (const [number, id] of [
    [17, 'tbl-capex-fy2025'], [21, 'tbl-margin-bridge-fy2025'],
    [22, 'tbl-backlog-quarterly'], [33, 'tbl-quarterly-cadence-fy2025'],
  ]) {
    assert.equal(question(number).structuredQueryId, id);
    assert.deepEqual(question(number).expectedDocIds, [byId[id].docId]);
  }
  assert.equal(question(23).structuredQueryId, null);
  assert.deepEqual(question(23).expectedDocIds, ['fin-fy2025-rd-amort']);
  for (const number of [15, 16, 47, 48]) {
    assert.equal(question(number).answerable, false);
    assert.equal(question(number).structuredQueryId, null);
  }
});
