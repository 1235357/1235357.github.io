import test from 'node:test';
import assert from 'node:assert/strict';
import { DOCUMENTS, EVAL_BENCHMARK, STRUCTURED_TABLES } from '../notebook-corpus.mjs';
import { buildVectorIndex, chunkDocuments, runRetrievalPipeline, assemblePromptContext,
  synthesizeAndVerifyDraft, runStructuredTableLookup } from '../notebook-engine.mjs';

// These external prompts and source checks never enter the index or query expansion.
const probes = [
  ["sys-reviewreceipt-blind", 1, "How does the ReviewReceipt /blind demo differ from signed-in reviewers?", "two distinct registered reviewers|two local voting slots"],
  ["sys-reviewreceipt-blind", 2, "What do B followed by A mean when Candidate 2 shows the January start date?", "B and A ballots both select Candidate 2|January"],
  ["sys-reviewreceipt-blind", 3, "What if the ballot locks and receiptSynced stays false?", "receiptSynced is false|retry the sync"],
  ["sys-reviewreceipt-blind", 4, "Why can reviewOutcome say inconclusive when two reviewers agree?", "null draft number|two abstentions inconclusive"],
  ["sys-cs496-preconditions", 1, "What does the CS 496 minimum 15.0.90 mean for imager X?", "15.0.9 falls short|15.0.90 meets the minimum|imager X"],
  ["sys-cs496-preconditions", 2, "Does a missing imager override a known CS 496 release failure?", "DOCUMENTED_PRECONDITION_NOT_MET|CLARIFY_PRECONDITION_STATE"],
  ["sys-cs496-preconditions", 3, "Which fields are false in COMPLETE.json after an offline handoff?", "network_called|model_inference_performed|answer_approved|publication_approved|as false"],
  ["sys-cs496-preconditions", 4, "Can a support draft recommend Bluetooth when the cited USB excerpt matches?", "draft recommends Bluetooth|passage supports USB alone"],
  ["sys-newspulse-walkforward", 1, "Why does NewsPulse run Analyze before Correlation and Signal?", "Analyze stores articles|Correlation reads|Signal needs"],
  ["sys-newspulse-walkforward", 2, "How does a UTC cutoff affect Monday after the New York close?", "UTC group|after the New York close|arrival times"],
  ["sys-newspulse-walkforward", 3, "How did the AAPL sample compare to the always-up baseline?", "45 percent|55 percent"],
  ["sys-newspulse-walkforward", 4, "Why reset NewsPulse when switching inputs from 90 days to 30 days?", "90 days to 30|requires a reset|30 days of news and 90 days of prices"],
  ["sys-academic-skill-rubrics", 1, "How does check_title.py flag Novel in a visual question answering title?", "check_title.py flags|word novel"],
  ["sys-academic-skill-rubrics", 2, "Why did measure_prose_rhythm.py count Transfer was weak at ee478d9?", "minimum is one word|Transfer was weak"],
  ["sys-academic-skill-rubrics", 3, "How does a short sentence affect the coefficient of variation?", "0.129 to 0.234|coefficient of variation"],
  ["sys-academic-skill-rubrics", 4, "What did the writing guide's OSEF scoring example show about a claim?", "2.40 percentage points|trailed by 3.10"],
  ["mm-llava-gi-lora-vqa", 1, "How many Kvasir-VQA validation questions and distinct image IDs also appeared in training?", "16 questions|one image ID also appeared in training"],
  ["mm-llava-gi-lora-vqa", 2, "Which keys pair LLaVA-GI answers in answer1.jsonl?", "an image ID and the exact prompt|answer1.jsonl"],
  ["mm-llava-gi-lora-vqa", 3, "How can yes or no get full ROUGE-1 recall?", "only word|recall of 1.0"],
  ["mm-llava-gi-lora-vqa", 4, "Does batch_test.py send the logged question to the child process?", "batch_test.py|child expects it on standard input"],
  ["pol-zebra-source-pinning", 1, "Compare the forum cases reviewed by Northwestern Forge with the documentation findings verified in Zebra TechDocs.", "54 public developer forum|9 wording issues"],
  ["pol-zebra-source-pinning", 2, "Why was Target URI ambiguous for StageNow upload?", "destination Target URI|source file"],
  ["pol-zebra-source-pinning", 3, "What does SHA-256 identify in Zebra DELIVERY.md?", "Zebra_Client_Decision_Brief.pdf|identifies a saved report"],
  ["pol-zebra-source-pinning", 4, "How did the DataWedge FAQ ranks change for NFC and reboot?", "NFC answer rose|reboot answer fell"],
];
const index = buildVectorIndex(chunkDocuments(DOCUMENTS));
const retrieve = (q, mode = 'hybrid-rerank', periodFilter = 'all') =>
  runRetrievalPipeline(index, q, { mode, periodFilter, topK: 5 });
const pack = (q, rows) => assemblePromptContext(rows, q).orderedEvidence;
const draft = (q, rows) => synthesizeAndVerifyDraft(pack(q, rows), null, q);
const rank = (list, predicate) => list.findIndex(predicate) + 1;

test('external questions resolve to the expected source pages and exact UTF-16 excerpts', t => {
  const summary = { docFirst: 0, pageFirst: 0, rrfPageInFive: 0, packedChecks: 0 };
  for (const [doc, page, q, clues] of probes) {
    const inDoc = c => c.docId === doc;
    const onPage = c => inDoc(c) && c.pageNumber === page;
    const hit = runRetrievalPipeline(index, q);
    const plain = retrieve(q, 'hybrid');
    const rows = hit.selectedCandidates;
    const target = rows.find(onPage);
    assert.ok(target, q);
    const source = DOCUMENTS.find(d => d.id === doc).pages.find(p => p.pageNumber === page);
    for (const c of rows.filter(onPage)) {
      assert.equal(source.text.slice(c.startUtf16, c.endUtf16), c.text, q);
    }
    const contains = text => clues.split('|').every(s => text.toLowerCase().includes(s.toLowerCase()));
    assert.ok(contains(source.text), q);
    const kept = pack(q, rows).filter(onPage).map(c => c.text).join('\n');
    if (q.includes('/blind') || q.includes('batch_test.py')) {
      assert.ok(contains(kept), 'The comparison or handoff must survive selection: ' + q);
      const answer = draft(q, rows);
      assert.equal(answer.status, 'SUPPORTED', q);
      assert.ok(answer.citations.length && answer.citations.every(onPage), q);
    }
    summary.docFirst += +inDoc(rows[0]);
    summary.pageFirst += +onPage(rows[0]);
    summary.rrfPageInFive += +plain.selectedCandidates.some(onPage);
    summary.packedChecks += +contains(kept);
    if (process.env.RANK_ROWS) t.diagnostic([
      doc, page, rank(rows, inDoc), rank(rows, onPage), rank(plain.hybridRanking, onPage),
      rows[0].docId, rows[0].pageNumber, contains(kept) ? 'packed' : 'open full page',
    ].join(' '));
  }
  t.diagnostic(JSON.stringify(summary));
  // Keep rank counts diagnostic. Unrelated edits can change the runner-up or the leading document.
});

test('only reranking adds the bounded lexical vote, after period filtering and RRF', () => {
  const q = 'Does batch_test.py send the logged question to the child process?';
  const boosted = runRetrievalPipeline(index, q);
  const plain = retrieve(q, 'hybrid');
  const byId = new Map(plain.hybridRanking.map(c => [c.id, c]));
  const peak = boosted.bm25Ranking[0].bm25Score;
  assert.ok(peak > 0);
  for (const c of boosted.hybridRanking) {
    const base = byId.get(c.id);
    assert.equal(base.lexicalBoost, 0);
    assert.equal(c.bm25Score, base.bm25Score);
    assert.equal(c.denseScore, base.denseScore);
    assert.equal(c.rrfScore, base.rrfScore);
    assert.ok(c.lexicalBoost >= 0 && c.lexicalBoost <= 1 / (1 + c.rrfK));
    assert.ok(Math.abs(c.lexicalBoost - c.bm25Score / peak / (1 + c.rrfK)) < 1e-7);
    assert.ok(Math.abs(c.finalScore - c.rrfScore - c.rerankBoost) < 1.1e-6);
  }
  const scoped = retrieve(q, 'hybrid-rerank', 'FY2025');
  assert.ok(scoped.hybridRanking.length && scoped.hybridRanking.every(c => c.fiscalPeriod === 'FY2025'));
  assert.equal(draft(q, scoped.selectedCandidates).status, 'REFUSE');
});

test('a new wording retrieves the named source and removing it prevents an answer', () => {
  const q = 'Does the interactive child expect standard input in batch_test.py?';
  const rows = retrieve(q).selectedCandidates;
  const answer = draft(q, rows);
  assert.equal(answer.status, 'SUPPORTED');
  assert.match(answer.draftText, /standard input/i);
  assert.ok(answer.citations.some(c => c.docId === 'mm-llava-gi-lora-vqa' && c.pageNumber === 4));
  const rest = rows.filter(c => !c.text.includes('batch_test.py'));
  assert.ok(rest.length && rest.length < rows.length);
  assert.equal(draft(q, rest).status, 'REFUSE');
  assert.equal(draft('Does batch_test.py give a warranty expiration date for the camera?', rows).status, 'REFUSE');
  const missing = 'Which keys pair LLaVA-GI answers in missingfile.jsonl?';
  assert.equal(draft(missing, retrieve(missing).selectedCandidates).status, 'REFUSE');
  const demo = 'How does the ReviewReceipt /blind demo use two local voting slots?';
  const packed = pack(demo, retrieve(demo).selectedCandidates);
  assert.ok(packed.some(c => c.docId === 'sys-reviewreceipt-blind' && c.pageNumber === 1 &&
    c.text.includes('two local voting slots')));
});

test('nearby file and route names cannot substitute for an explicit reference', () => {
  for (const [q, name, variants] of [
    ['Does llava/eval/model_vqa.py pass input_ids and images?', 'llava/eval/model_vqa.py',
      ['llava/eval/model_vqa.py.bak', 'llava/eval/model_vqa.py/cache', 'llava/eval/model_vqa_test.py',
       'other/llava/eval/model_vqa.py']],
    ['Which keys pair LLaVA-GI answers in answer1.jsonl?', 'answer1.jsonl',
      ['answer1.json', 'answer11.jsonl', 'answer1.jsonl.bak']],
    ['What does src/actions/blind.ts do with two votes in different button orders?', 'src/actions/blind.ts',
      ['src/actions/blind.test.ts', 'src/actions/blind.tsx']],
    ['How many distinct registered reviewers are required in the signed-in /blind workspace?', '/blind',
      ['/blind/export', '/blind-v2', '/blinded']],
  ]) {
    const match = retrieve(q).selectedCandidates.find(c => c.text.includes(name));
    assert.ok(match, q);
    assert.equal(draft(q, [match]).status, 'SUPPORTED');
    for (const substitute of variants) {
      const text = match.text.replaceAll(name, substitute);
      const other = { ...match, text, rawText: text };
      assert.equal(draft(q, [other]).status, 'REFUSE', substitute);
    }
  }
});

function answer(q) {
  const table = runStructuredTableLookup(STRUCTURED_TABLES, q);
  return synthesizeAndVerifyDraft(pack(q, retrieve(q).selectedCandidates), table, q);
}

test('a subtotal reaches the reader without a competing total in the opening sentence', async () => {
  const result = await answer('What was the FY2025 total capital expenditure excluding Reliability Burn-In Ovens?');
  assert.match(result.draftText, /Subtotal.*670M/);
  assert.doesNotMatch(result.draftText, /740/);
  const saved = await answer('How much cash was saved by the FY2025 cash conversion cycle?');
  assert.equal(saved.status, 'PARTIAL');
  assert.match(saved.draftText, /58.*days/);
  assert.doesNotMatch(saved.draftText, /7,?330/);
});

test('a file question needs the actual keys and a two-mode question needs both modes', async () => {
  const pair = await answer('Which keys pair LLaVA-GI answers in answer1.jsonl?');
  assert.match(pair.draftText, /image ID and the exact prompt/);
  assert.doesNotMatch(pair.draftText, /Validation group/);
  const demo = await answer('How does the ReviewReceipt /blind demo differ from signed-in reviewers?');
  assert.match(demo.draftText, /distinct registered reviewers.*local voting slots/);
});

test('one source cannot answer every part of a multi-part request', async () => {
  const get = id => answer(EVAL_BENCHMARK.find(s => s.id === 'eval-' + id).query);
  const gates = await get('20');
  assert.equal(gates.status, 'PARTIAL');
  assert.match(gates.draftText, /do not confirm.*red-team/);
  assert.doesNotMatch(gates.draftText, /PII|NER/);
  const rules = await get('14');
  assert.equal(rules.status, 'PARTIAL');
  assert.match(rules.draftText, /60 s.*99\.8%.*do not confirm.*year-qualifier/);
  const programs = await get('23');
  assert.match(programs.draftText, /1,420.*1,840/);
  assert.equal(programs.citations.every(c => c.docId === 'fin-fy2025-rd-amort'), true);
  assert.match((await get('22')).draftText, /next 12 months.*Recognized/);
  assert.match((await get('12')).draftText, /simulated.*PrefixCacheAffinityRouter.*retry/);
  assert.match((await get('29')).draftText, /\+2\.63.*24\.62.*27\.25/);
});
