import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

import {
  CANONICAL_APPROVED_DRAFT,
  compareContextSearch,
  computeIntervalIoU,
  computeOsefCompatibleMass,
  computePrunerAndSha256Gate,
  computeRbacRrf,
  computeStrataMoe,
  sha256Hex,
} from '../systems-lab.mjs';

const root = new URL('../../', import.meta.url);
const read = rel => fs.readFileSync(new URL(rel, root), 'utf8');

test('A high ranking outside a room cannot supply the room’s answer', () => {
  const direct = compareContextSearch('Release，window', 'Packaging', 'Packaging');
  assert.deepEqual(direct.preferred.map(row => [row.id, row.base, row.score]), [['T1', 6, 6], ['P1', 2, 4]]);
  assert.deepEqual(direct.scoped.map(row => row.id), ['P1']);

  const four = compareContextSearch('release window', 'Packaging', 'Packaging', 4);
  assert.deepEqual(four.preferred.map(row => [row.id, row.score]), [['P1', 8], ['T1', 6]]);
  assert.deepEqual(four.scoped, direct.scoped);

  const boosted = compareContextSearch('release window', 'Training', 'Packaging');
  assert.equal(boosted.preferred[0].score, 12);
  assert.deepEqual(boosted.scoped, direct.scoped);

  const outOfScope = compareContextSearch('onboarding', 'Packaging', 'Packaging');
  assert.deepEqual(outOfScope.preferred.map(row => row.id), ['T1']);
  assert.deepEqual(outOfScope.scoped, []);

  const allowed = compareContextSearch('rollback', 'Packaging', 'Packaging');
  assert.deepEqual(allowed.preferred.map(row => row.id), ['P2']);
  assert.deepEqual(allowed.scoped.map(row => row.id), ['P2']);

  const anotherRoom = compareContextSearch('window', 'Packaging', 'Training');
  assert.deepEqual(anotherRoom.scoped.map(row => row.id), ['T1']);
  assert.deepEqual(compareContextSearch(' ', 'Training', 'Training'), { preferred: [], scoped: [] });
});

test('Cell 1: 4-Tier SQL RBAC pre-filter eliminates existence leaks vs broken post-filter', () => {
  const pre = computeRbacRrf({ role: 'public_client', mode: 'pre_filter' });
  assert.equal(pre.existenceLeaks, 0);
  assert.ok(pre.ranked.every(r => r.domain === 'public_docs'));
  assert.match(pre.sqlPredicate, /WHERE domain IN \('public_docs'\)/);

  const post = computeRbacRrf({ role: 'public_client', mode: 'post_filter' });
  assert.ok(post.existenceLeaks >= 3, 'Broken post-filter must expose private rows');

  const owner = computeRbacRrf({ role: 'owner', mode: 'pre_filter' });
  assert.equal(owner.existenceLeaks, 0);
  assert.equal(owner.ranked.length, 6);
  assert.ok(owner.ranked[0].provenanceRank >= 2);
});

test('Readers see the same permitted records in either order, even when private slots appear', () => {
  for (const [role, total] of [['public_client', 2], ['project_member', 3], ['ops_reviewer', 4], ['owner', 6]]) {
    const filtered = computeRbacRrf({role});
    const all = computeRbacRrf({role, mode: 'post_filter'});
    assert.equal(all.totalCorpusChunks, 6);
    assert.equal(all.existenceLeaks, 6 - total);
    assert.equal(filtered.ranked.length, total);
    assert.equal(new Set(all.ranked.map(row => row.title)).size, all.totalCorpusChunks);
    assert.deepEqual(filtered.ranked.map(row => row.id), all.ranked.filter(row => !row.leaked).map(row => row.id));
  }
});

test('Cell 2: Strata 24GB VRAM + 250GB DDR5 MoE simulator computes budget and MTP-4 speedup', () => {
  const int8 = computeStrataMoe({ contextK: 262, hotExpertSlots: 192, kvDtype: 'INT8', mtpAcceptPct: 72 });
  assert.equal(int8.fitsVram, true);
  assert.ok(int8.breakdownMiB.totalVramMiB <= int8.vramBudgetMiB);
  assert.ok(int8.strataTps > int8.llamaCppTps);
  assert.ok(int8.ddr5KvGiB > 0);

  const fp16 = computeStrataMoe({ contextK: 262, hotExpertSlots: 256, kvDtype: 'FP16', mtpAcceptPct: 72 });
  assert.ok(fp16.breakdownMiB.totalVramMiB > int8.breakdownMiB.totalVramMiB);
});

test('Cell 3: WeFlow 34->11 RoleToolPruner and Email MCP SHA-256 tamper rejection', () => {
  assert.equal(sha256Hex('abc'), 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad');

  const pass = computePrunerAndSha256Gate({
    role: 'researcher',
    approvedDraft: CANONICAL_APPROVED_DRAFT,
    outboundDraft: CANONICAL_APPROVED_DRAFT,
  });
  assert.equal(pass.exposedCount, 11);
  assert.equal(pass.prunedCount, 23);
  assert.equal(pass.hashMatches, true);
  assert.equal(pass.httpStatus, 200);

  const tampered = computePrunerAndSha256Gate({
    role: 'researcher',
    approvedDraft: CANONICAL_APPROVED_DRAFT,
    outboundDraft: { ...CANONICAL_APPROVED_DRAFT, body: `${CANONICAL_APPROVED_DRAFT.body}!` },
  });
  assert.equal(tampered.hashMatches, false);
  assert.equal(tampered.httpStatus, 403);
  assert.equal(tampered.gateVerdict, '403 DRAFT_HASH_MISMATCH');
});

test('Cell 4: OSEF Compatible-Mass interval pooling flips naive MAP winner when IoU >= tau', () => {
  const iou = computeIntervalIoU({ start: 10, end: 22 }, { start: 12, end: 24 });
  assert.ok(iou > 0.7 && iou < 0.75);

  const pooled = computeOsefCompatibleMass({ tau: 0.50, massV1A: 0.30, massV1B: 0.29, massV2: 0.31 });
  assert.equal(pooled.v1Compatible, true);
  assert.equal(pooled.naiveMapWinner.video, 'V2');
  assert.equal(pooled.cmWinner.video, 'V1');
  assert.equal(pooled.cmWinner.compatibleMass, 0.59);
  assert.equal(pooled.winnerFlipped, true);

  const strict = computeOsefCompatibleMass({ tau: 0.80, massV1A: 0.30, massV1B: 0.29, massV2: 0.31 });
  assert.equal(strict.v1Compatible, false);
  assert.equal(strict.cmWinner.video, 'V2');
  assert.equal(strict.winnerFlipped, false);
});

test('systems-lab.html obeys strict CSP, zero inline code, and swiss-ikb Qingzhi theme', () => {
  const html = read('browser-rag/systems-lab.html');
  assert.match(html, /<meta name="theme-color" content="#fbfaf8">/);
  assert.doesNotMatch(html, /<[^>]+\bon[a-zA-Z]+\s*=/);
  assert.doesNotMatch(html, /<[^>]+\bstyle\s*=|<style\b/);
  assert.doesNotMatch(read('browser-rag/systems-lab.mjs'), /\binnerHTML\b/);
  for (const id of ['sl-cell-rbac', 'sl-cell-strata', 'sl-cell-pruner', 'sl-cell-osef', 'sl-json-1', 'sl-json-4']) {
    assert.ok(html.includes(`id="${id}"`), `Missing ${id}`);
  }
});

test('A longer prompt fills the host budget only after the GPU cache is full', () => {
  const at = contextK => computeStrataMoe({ contextK, kvDtype: 'INT8', hotExpertSlots: 192 });
  assert.deepEqual(at(8).cacheTokensK, { gpu: 8, host: 0 });
  assert.deepEqual(at(32).cacheTokensK, { gpu: 32, host: 0 });
  assert.deepEqual(at(34).cacheTokensK, { gpu: 32, host: 2 });
  assert.equal(at(32).ddr5KvGiB, 0);
  assert.equal(at(34).hostCacheMiB, 148);
  assert.equal(at(262).ddr5KvGiB, 16.62);
  assert.equal(at(32).breakdownMiB.residentKvMiB, 2368);
  assert.equal(at(262).breakdownMiB.totalVramMiB, at(32).breakdownMiB.totalVramMiB);
});

test('The lab withholds modeled throughput for a memory budget it cannot meet', () => {
  const under = computeStrataMoe({ hotExpertSlots: 240 });
  const over = computeStrataMoe({ hotExpertSlots: 241 });
  assert.equal(under.vramBudgetMiB - under.breakdownMiB.totalVramMiB, 16);
  assert.equal(over.vramBudgetMiB - over.breakdownMiB.totalVramMiB, -46);
  assert.equal(over.fitsVram, false);
  for (const key of ['strataTps', 'llamaCppTps', 'speedupRatio', 'ttftSavedPct']) {
    assert.equal(over[key], null);
    assert.equal(typeof under[key], 'number');
  }
});

test('A heading on the previous line does not boost a body match', () => {
  const order = query => compareContextSearch(query, 'Packaging', 'Packaging')
    .preferred.map(row => [row.id, row.base, row.score]);
  assert.deepEqual(order('Tuesday Thursday'), [['P1', 1, 2], ['T1', 1, 1]]);
  assert.deepEqual(order('release Tuesday'), [['T1', 4, 4], ['P1', 1, 2]]);
  assert.deepEqual(order('release window'), [['T1', 6, 6], ['P1', 2, 4]]);
  assert.deepEqual(order('onboarding'), [['T1', 1, 1]]);
  assert.deepEqual(order('release release Tuesday'), order('release Tuesday'));
});

test('The SQL describes the candidate pool, not an unweighted RRF order', () => {
  for (const mode of ['pre_filter', 'post_filter']) {
    const r = computeRbacRrf({ role: 'project_member', mode });
    const [a,b] = ['Service guarantee', 'Release checklist'].map(t => r.ranked.find(x => x.title === t));
    assert.ok(a.rrfScore < b.rrfScore && a.compositeScore > b.compositeScore);
    assert.ok(r.ranked.indexOf(a) < r.ranked.indexOf(b));
    assert.doesNotMatch(r.sqlPredicate, /ORDER BY/i);
    const closer = computeRbacRrf({ role: 'project_member', mode, rrfK: 1 });
    const titles = closer.ranked.map(row => row.title);
    assert.ok(titles.indexOf('Release checklist') < titles.indexOf('Service guarantee'));
    assert.equal(r.sqlPredicate.includes('WHERE domain IN'), mode === 'pre_filter');
  }
});

test('The live verdict follows the leading videos, including tied scores', () => {
  const verdict = props => computeOsefCompatibleMass(props).verdict;
  assert.equal(verdict({massV1A: 0.35}), 'Both methods pick V1.');
  assert.equal(verdict({massV1B: 0.40}), 'Both methods pick V1.');
  assert.equal(verdict({tau: 0.80}), 'Both methods pick V2.');
  assert.equal(verdict({}), 'Pooling changes the pick from V2 to V1.');
  assert.equal(verdict({massV2: 0.59}), 'Pooling ties V1 and V2.');
  assert.equal(verdict({massV2: 0.30}), 'The clips tie. Pooling picks V1.');
  assert.equal(verdict({massV2: 0.30, tau: 0.80}), 'Both methods tie V1 and V2.');
  assert.doesNotMatch(read('browser-rag/systems-lab.mjs'), /V2 retains lead/);
});

test('One shared allowance covers OS, runtime and cache in the capacity estimate', () => {
  const copy = read('case_copy.py');
  assert.match(copy, /16 GiB for the OS, runtime and cache/);
  assert.doesNotMatch(copy, /105\.92 GiB across both devices before the cache/);
  assert.match(copy, /16\.62 GiB/);
});
