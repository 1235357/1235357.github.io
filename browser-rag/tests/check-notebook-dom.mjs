// Run with jsdom available to Node. This fixture loads the notebook source
// only. Native file pickers, remote sources and browser APIs are not opened.
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const { JSDOM, VirtualConsole } = createRequire(import.meta.url)('jsdom');
const html = readFileSync(new URL('../notebook.html', import.meta.url), 'utf8');
let serial = 0;

async function openNotebook(url = 'https://example.test/browser-rag/notebook.html') {
  const errors = [];
  const virtualConsole = new VirtualConsole();
  virtualConsole.on('jsdomError', err => errors.push(err.detail || err));
  const dom = new JSDOM(html, { url, virtualConsole });
  const w = dom.window;
  const d = w.document;
  const byId = id => d.getElementById(id);
  const $ = selector => d.querySelector(selector);
  const all = selector => [...d.querySelectorAll(selector)];
  const change = (id, value, type = 'change') => {
    const field = byId(id);
    field.value = value;
    field.dispatchEvent(new w.Event(type, { bubbles: true }));
    check();
  };
  const check = () => { if (errors.length) throw errors[0]; };
  w.HTMLElement.prototype.scrollIntoView = function () { w.lastJump = this.id; };
  w.matchMedia = () => ({ matches: true });
  w.requestAnimationFrame = fn => { fn(); return 1; };
  for (const prop of ['window', 'document', 'location', 'history', 'navigator', 'localStorage', 'requestAnimationFrame']) {
    Object.defineProperty(globalThis, prop, { value: w[prop], configurable: true });
  }
  await new Promise(resolve => setImmediate(resolve));
  await import('../notebook-app.mjs?dom=' + ++serial);
  d.dispatchEvent(new w.Event('DOMContentLoaded'));
  w.dispatchEvent(new w.Event('load'));
  check();
  return { w, d, byId, $, all, change, check };
}

const selection = ({ $, w, d, check }, docId, page, title) => {
  check();
  const doc = $('#nb-doc-strip [aria-selected="true"]');
  const tab = $('#nb-doc-preview [aria-pressed="true"]');
  assert.equal(doc.tabIndex, 0);
  assert.match(doc.textContent, title);
  assert.match($('#nb-doc-preview').getAttribute('aria-label'), title);
  assert.ok(tab.getAttribute('aria-label').includes('page ' + page + ' of '));
  assert.equal($('#nb-span-doc-select').value, docId);
  assert.equal(new URL(w.location).searchParams.get('doc'), docId);
  assert.equal(new URL(w.location).searchParams.get('page') || '1', String(page));
  assert.equal(d.querySelectorAll('#nb-doc-strip [tabindex="0"]').length, 1);
};
const position = ({ d, w, check }, id) => {
  check();
  assert.equal(w.location.hash, '#' + id);
  assert.equal(d.activeElement.id, id);
  assert.equal(w.lastJump, id);
};

let saved;
{
  const session = await openNotebook('https://example.test/notebook.html?embed=1&preset=preset-segment-fy2025#cell-structured');
  const { $, all, d, change, w, check } = session;
  selection(session, 'fin-fy2025-10k', 2, /FY2025/);
  position(session, 'cell-structured');
  assert.match($('#nb-structured-view').textContent, /75\.84%/);
  const open = $('#nb-structured-view .nb-page-link');
  assert.match(open.getAttribute('aria-label'), /Open page 2 in Horizon Photonics/);
  open.click();
  position(session, 'nb-doc-preview');
  assert.equal($('#nb-doc-preview .nb-btn').textContent, 'Return to the table');
  assert.equal(all('#nb-doc-preview table').length, 1);
  assert.equal(all('#nb-doc-preview th[scope="row"]').length, 3);
  assert.equal(all('#nb-doc-preview th[scope="col"]').length, 5);
  assert.equal(all('#nb-doc-preview .nb-field-label[aria-hidden="true"]').length, 15);
  $('#nb-doc-preview .nb-btn').click();
  position(session, 'cell-structured');
  await new Promise(resolve => {
    w.addEventListener('popstate', () => w.setTimeout(resolve, 5), { once: true });
    w.history.back();
  });
  position(session, 'nb-doc-preview');
  assert.equal($('#nb-doc-preview .nb-btn').textContent, 'Return to the table');
  $('#nb-doc-preview .nb-btn').click();
  const third = all('#nb-doc-preview .nb-page-tab')[2];
  third.click();
  selection(session, 'fin-fy2025-10k', 3, /FY2025/);
  assert.equal(d.activeElement, $('#nb-doc-preview [aria-pressed="true"]'));
  assert.match($('#nb-reader-status').textContent, /page 3 of 4/);
  $('#nb-source-example').click();
  position(session, 'cell-retrieval');
  selection(session, 'public-weflow-versioned-handoff', 1, /WeFlow/);
  assert.match($('#nb-first-source h3').textContent, /WeFlow/);
  assert.ok($('#nb-preset').disabled);
  assert.ok(!new URL(w.location).searchParams.has('preset'));
  assert.match($('#nb-structured-view').textContent, /no structured tables/);
  const candidate = all('.nb-rank-card')[1];
  candidate.focus();
  candidate.dispatchEvent(new w.KeyboardEvent('keydown', { key: 'Enter', bubbles: true }));
  assert.equal(d.activeElement, candidate);
  assert.equal(candidate.getAttribute('aria-pressed'), 'true');
  assert.match(candidate.getAttribute('aria-label'), /result 2 .*page 1/);
  assert.ok($('#nb-chunk-math-drawer').textContent.includes(candidate.dataset.chunk));
  $('#nb-source-example').click();
  position(session, 'nb-primary-trace');
  selection(session, 'fin-fy2025-10k', 3, /FY2025/);
  assert.match($('#nb-structured-view').textContent, /75\.84%/);
  assert.equal($('#nb-preset').value, 'preset-segment-fy2025');
  $('#nb-doc-strip [aria-selected="true"]').dispatchEvent(new w.KeyboardEvent('keydown', { key: 'ArrowUp', bubbles: true }));
  selection(session, 'fin-fy2024-annual', 1, /FY2024/);
  assert.equal(d.activeElement, $('#nb-doc-strip [aria-selected="true"]'));
  change('nb-collection', 'systems');
  assert.equal($('#nb-period-filter').value, 'all');
  assert.match($('#nb-query-input').value, /Agent Continue/);
  assert.match($('#nb-doc-preview').getAttribute('aria-label'), /Agent Continue/);
  const diagnosticPage = $('#nb-doc-preview .nb-page-tab[aria-pressed=true]').textContent;
  $('#nb-doc-preview [data-project-example]').click();
  position(session, 'cell-retrieval');
  selection(session, 'public-ac-pairing-check', 1, /Agent Continue/);
  assert.match($('#nb-first-source a').href, /bridge\/streamable-http-server\.mjs#L3286-L3292/);
  $('#nb-source-example').click();
  assert.equal($('#nb-collection').value, 'systems');
  assert.equal($('#nb-doc-preview .nb-page-tab[aria-pressed=true]').textContent, diagnosticPage);
  assert.equal($('#nb-preset').value, 'preset-systems-agent-continue');
  assert.doesNotMatch($('#nb-structured-view').textContent, /\$14,820|75\.84|Sum |Tokens\/s/);
  change('nb-preset', 'preset-systems-weflow-rbac');
  assert.equal(all('#nb-structured-view tbody tr').length, 4);
  assert.equal($('#nb-preset').value, 'preset-systems-weflow-rbac');
  saved = w.location.href;
  assert.equal(new URL(saved).searchParams.get('embed'), '1');
  check();
  console.log('OK sample page → table → return → WeFlow → ranking → return → keyboard → systems → four roles');
  w.close();
}
{
  const session = await openNotebook(saved);
  const { $, w, all, change, check } = session;
  assert.equal($('#nb-collection').value, 'systems');
  assert.equal($('#nb-preset').value, 'preset-systems-weflow-rbac');
  assert.equal(all('#nb-structured-view tbody tr').length, 4);
  selection(session, 'sys-weflow-rbac-rag', 1, /WeFlow/);
  change('nb-query-input', 'private example nowhere in public link', 'input');
  assert.equal($('#nb-preset').value, '');
  assert.doesNotMatch(w.location.href, /private|preset=/);
  saved = w.location.href;
  check();
  change('nb-preset', 'preset-structured-cash-geo');
  const links = all('#nb-structured-view .nb-page-link');
  assert.equal(links.length, 2);
  assert.match($('#nb-generation-out').textContent, /7,330M.+65.05%/);
  links[1].click();
  position(session, 'nb-doc-preview');
  selection(session, 'fin-fy2025-guidance', 1, /Horizon Photonics/);
  assert.match($('#nb-doc-preview table').textContent, /North America/);
  console.log('OK bookmark → restore collection, document, question, result → clear stale preset on edit');
  w.close();
}
{
  const session = await openNotebook('https://example.test/notebook.html?collection=project_sources&source=public-ac-pairing-check#cell-retrieval');
  const { $, w, d, all, change, check } = session;
  position(session, 'cell-retrieval');
  selection(session, 'public-ac-pairing-check', 1, /Agent Continue/);
  assert.match($('#nb-first-source a').href, /bridge\/streamable-http-server\.mjs#L3286-L3292/);
  assert.match($('#nb-generation-out').textContent, /403.*invalid_extension_token/);
  assert.doesNotMatch($('#nb-generation-out').textContent, /ledger|CS496|email approval/i);
  $('#nb-first-source .nb-page-link').click();
  position(session, 'nb-doc-preview');
  assert.equal($('#nb-doc-preview .nb-btn').textContent, 'Return to rankings');
  $('#nb-doc-preview .nb-btn').click();
  position(session, 'cell-retrieval');
  const src = all('.nb-doc-pill').find(p => p.textContent.includes('WeFlow'));
  src.click();
  const tryQuery = all('#nb-doc-preview button').find(b => b.textContent.startsWith('Try a question'));
  tryQuery.click();
  position(session, 'nb-query-input');
  assert.match($('#nb-first-source h3').textContent, /WeFlow/);
  assert.match(w.location.search, /source=public-weflow-versioned-handoff/);
  assert.doesNotMatch(w.location.search, /public-ac/);
  $('#nb-custom-title').value = 'Local notebook example';
  const raw = [
    'Original <script>throw 1</script>', '',
    '| Division | FY2025 ($M) | FY2024 ($M) |',
    '| --- | --- | --- |',
    '| Optical \\| Switch | | 600 |',
    '| Other | 40 | 400 |',
  ].join('\n');
  $('#nb-custom-text').value = raw;
  $('#nb-add-doc-btn').click();
  check();
  assert.equal($('#nb-collection').value, 'custom');
  assert.equal($('#nb-query-input').value, '');
  assert.equal($('#nb-doc-preview .nb-original-text').textContent, raw);
  assert.equal($('#nb-doc-preview script'), null);
  assert.equal($('#nb-doc-preview .nb-empty-value').textContent, 'Empty');
  assert.equal($('#nb-doc-preview .nb-empty-value').parentNode.firstElementChild.textContent, 'FY2025 ($M)');
  assert.equal(all('#nb-doc-preview th[scope="row"]').length, 2);
  $('#nb-doc-preview .nb-original button').click();
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(w.getSelection().toString(), raw);
  assert.match($('#nb-doc-preview .nb-original [role="status"]').textContent, /selected/);
  change('nb-query-input', 'How much revenue did Optical Switch earn in FY2025?', 'input');
  assert.match($('#nb-generation-out').textContent, /REFUSE/);
  assert.match($('#nb-structured-view').textContent, /Optical \| Switch.*FY2025/);
  change('nb-query-input', 'How much revenue did Optical Switch earn in FY2024?', 'input');
  assert.match($('#nb-structured-view').textContent, /FY2024.*600/);
  assert.match($('#nb-generation-out').textContent, /FY2024.*600/);
  assert.doesNotMatch(w.location.href, /custom|local|Optical|FY2024|public|source|preset/);
  assert.equal(w.localStorage.length, 0);
  $('#nb-structured-view .nb-page-link').click();
  position(session, 'nb-doc-preview');
  assert.ok(d.activeElement.getAttribute('aria-label').includes('Local notebook example'));
  $('#nb-source-example').click();
  assert.equal($('#nb-source-example').textContent, 'Back to my documents');
  $('#nb-source-example').click();
  assert.equal($('#nb-collection').value, 'custom');
  assert.match($('#nb-query-input').value, /FY2024/);
  $('#nb-reset').click();
  check();
  assert.equal($('#nb-collection [value=custom]'), null);
  assert.equal($('#nb-custom-text').value, '');
  assert.equal($('#nb-custom-title').value, '');
  selection(session, 'fin-fy2025-10k', 2, /FY2025/);
  console.log('OK Agent Continue bookmark → linked source → new question → local document → empty cell → valid year → reset');
  w.close();
}

{
  const session = await openNotebook('https://example.test/browser-rag/notebook.html?reuse=year#answer-reuse');
  const { $, d, w, change } = session;
  assert.equal(d.activeElement.id, 'answer-reuse');
  assert.equal($('#nb-reuse-change').value, 'year');
  assert.match($('#nb-reuse-before').textContent, /FY2024/);
  assert.match($('#nb-reuse-after').textContent, /FY2025/);
  change('nb-reuse-change', 'report');
  assert.match($('#nb-reuse-question').textContent, /fiscal 2025 Q2/);
  assert.match($('#nb-reuse-decision').textContent, /missing/);
  assert.match($('#nb-reuse-score').textContent, /0\.961/);
  change('nb-reuse-change', 'duration');
  assert.match($('#nb-reuse-after').textContent, /31,480/);
  assert.match($('#nb-reuse-score').textContent, /1\.000/);
  assert.equal(new URL(w.location).searchParams.has('reuse'), false);
  change('nb-reuse-change', 'same');
  assert.match($('#nb-reuse-decision').textContent, /qualifies/);
  change('nb-reuse-change', 'withdrawn');
  assert.match($('#nb-reuse-decision').textContent, /Stop/);
  assert.equal(new URL(w.location).searchParams.get('reuse'), 'withdrawn');
  assert.equal(w.location.hash, '#answer-reuse');
  const saved = w.location.href;
  w.close();
  const reloaded = await openNotebook(saved);
  assert.equal(reloaded.d.activeElement.id, 'answer-reuse');
  assert.match(reloaded.$('#nb-reuse-decision').textContent, /Stop/);
  reloaded.w.close();
  console.log('OK answer reuse → period change → identical request → access withdrawn → reopened link');
}

{
  const session = await openNotebook('https://example.test/browser-rag/notebook.html#value-check');
  const { $, d, w, change } = session;
  assert.equal(d.activeElement.id, 'value-check');
  assert.equal($('#nb-check-count').textContent, '999');
  assert.equal($('#nb-check-access').textContent, 'No');
  assert.equal($('#nb-check-route').textContent, 'Matches');
  assert.equal($('#nb-check-verdict').textContent, '1 mismatch');
  change('nb-check-change', 'reverse');
  assert.equal($('#nb-check-verdict').textContent, 'All match');
  change('nb-check-change', 'source');
  assert.equal($('#nb-check-count').textContent, '1');
  change('nb-check-change', 'access');
  assert.equal($('#nb-check-access').textContent, 'Yes');
  assert.equal($('#nb-check-route').textContent, 'Matches');
  assert.equal($('#nb-check-verdict').textContent, '1 mismatch');
  const saved = w.location.href;
  w.close();
  const again = await openNotebook(saved);
  assert.equal(again.d.activeElement.id, 'value-check');
  assert.equal(again.$('#nb-check-change').value, 'access');
  assert.equal(again.$('#nb-check-access').textContent, 'Yes');
  assert.equal(again.$('#nb-check-count').textContent, '1');
  assert.equal(again.$('#nb-triad-svg progress').max, 28);
  assert.match(again.$('#nb-triad-svg').textContent, /159 of 159/);
  again.w.close();
  console.log('OK table lookup → mutated count and access → reverse rows → reopen isolated example');
}

{
  const { $, change, w } = await openNotebook('https://example.test/notebook.html?preset=preset-segment-fy2025');
  assert.equal($('#nb-period-filter').value, 'FY2025');
  const command = 'What does /ext/status say when the token is invalid?';
  change('nb-query-input', command, 'input');
  assert.equal($('#nb-period-filter').value, 'all');
  assert.match($('#nb-generation-out').textContent, /invalid_extension_token/);
  assert.doesNotMatch(w.location.href, /preset=|FY2025|status|token/);
  change('nb-period-filter', 'FY2024');
  change('nb-query-input', command + ' Check the response.', 'input');
  assert.equal($('#nb-period-filter').value, 'FY2024');
  assert.equal(new URL(w.location.href).searchParams.get('period'), 'FY2024');
  assert.doesNotMatch($('#nb-generation-out').textContent, /invalid_extension_token/);
  change('nb-period-filter', 'all');
  assert.match($('#nb-generation-out').textContent, /invalid_extension_token/);
  w.close();
  console.log('OK edit an example → release its date → keep a personal filter → clear and recover');
}
