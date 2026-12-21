---
title: "Generation is not verification"
aliases: [Prompt budgets, U-curve reordering, JSON schema checks, and contradiction control]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-04
updated: 2026-12-10
source_type: implementation-and-course-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, generation, verification, learning]
---

# Generation is not verification

Suppose you ask for NVIDIA’s three-month net income and a draft answers **16,599 million dollars**, citing printed page 4 of the quarterly report where `16,599` literally appears. Yet that same table lists both **three-month** (`16,599`) and **six-month** (`31,480`) totals under repeated July 28, 2024 column dates. A valid response format and a real page citation prove only that the model *copied from the prompt* — never that it read the right column.

<div class="notebook-callout">
<span><strong>Test ordering &amp; checks live:</strong> In <code>[5] Context</code>, switch Score-Descending to Edges-First and watch slots shift; then inspect per-claim <code>Period OK</code> and <code>Numeric OK</code> gates in <code>In [7]</code>.</span>
<a href="browser-rag/notebook.html?preset=preset-segment-fy2025#cell-context">Load the segment question in [5] Context →</a>
</div>

## Read the prompt as a contract proposal

The notebook uses a fictional FY2024/FY2025 exercise to test prompt packing and claim checks, while the archived browser run below captures real WebGPU execution.

Trace Figure 1 left-to-right from ranked chunks to final verdict. Retrieved passages enter a strict **token budget** (on-device Qwen allows at most `1,920` input tokens plus `128` reserved output tokens inside its `2,048`-token window). The model runs with **greedy decoding** (`do_sample: false` — always choosing the single highest-probability next token so outputs are repeatable) and returns structured JSON. Only *after* generation finishes do two separate checks run: a fast format check (confirming valid JSON, known citation IDs, and normal **EOS**, the model’s end-of-sequence stop signal) and an independent factual verification gate.

<figure class="kunling-figure" id="prompt-budget-verifier-figure">
<div class="diagram-scroll-frame">
<img src="figures/05-prompt-budget-verifier.svg" alt="Ranked passages enter a budgeted prompt. A proposed support check separates a cited final answer from an unverified draft that is held or refused." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Prompt-to-verdict boundary: top-k spans pack into a bounded prompt (up to 1,920 input and 128 output tokens on device), greedy JSON decoding emits a draft, and a separate verifier gates release versus refusal. <a href="figures/05-prompt-budget-verifier.svg">Open full-size SVG →</a> · <a href="figures/05-prompt-budget-verifier.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Six steps from ranked passages to a gated draft {#system-functional-decomposition-diagram-nodes-1-6}

<ol class="process">
  <li><strong>Bind passage IDs</strong><span>Tag every chunk with a stable citation ID plus page and UTF-16 offsets.</span></li>
  <li><strong>Isolate evidence</strong><span>Separate system instructions, question, and quoted passages inside one structured prompt.</span></li>
  <li><strong>Budget tokens</strong><span>Cap input (<code>&le; 1,920</code>) plus reserved output (<code>128</code>) inside the <code>2,048</code>-token device window.</span></li>
  <li><strong>Decode deterministically</strong><span>Disable sampling (<code>do_sample: false</code>) and require JSON keys <code>answer</code>, <code>citations</code>, and <code>insufficient_evidence</code>.</span></li>
  <li><strong>Validate shape &amp; IDs</strong><span>Confirm normal EOS termination, valid JSON schema, and that every citation ID exists in input context.</span></li>
  <li><strong>Verify claim separately</strong><span>Match row, column duration, date, and unit against the original filing before release.</span></li>
</ol>

## Recorded run `d75`: schema passed, support unestablished

Archived WebGPU run `d75` consumed **1,745 input IDs** and generated **33 output IDs** to normal EOS, emitting valid **JSON** citing passage `E4`. Follow the left lane (what the browser actually executed) beside the right panel (what remains unresolved in `E4` even after schema and citation-ID checks pass):

<figure class="generation-trace" aria-labelledby="generation-trace-caption">
  <figcaption id="generation-trace-caption">Execution passed. The financial claim is still unverified.</figcaption>
  <div class="trace-verdict" id="trace-verdict"><div><strong>Execution / format</strong><span>Passed</span><small>The output has valid structure and names E4.</small></div><b aria-label="does not equal">≠</b><div><strong>Financial support</strong><span>Not established</span><small>The amount must match the right row, period and unit.</small></div></div>
  <p>Recorded browser run d75, not a new experiment or a screenshot.</p>
  <div class="trace-question" id="trace-question"><strong>Question, paraphrased:</strong> In NVIDIA’s fiscal 2025 second-quarter report, what was <mark>net income</mark> for the <mark>three months ended July 28, 2024</mark>, in <mark>millions of dollars</mark>?</div>
  <div class="trace-layout">
    <div class="trace-execution" id="trace-flow">
      <p class="trace-lane-label">Observed processing</p>
      <ol>
        <li><div class="trace-transfer" data-from="trace-question" data-to="trace-retrieval"><span>question to retrieval</span></div><div class="trace-node" id="trace-retrieval"><p class="trace-step-title"><strong>Retrieve evidence</strong></p><p>Ranked: <strong>E4, E1, E2</strong></p><a class="trace-inspect" href="#trace-e4">Inspect E4’s contents</a></div></li>
        <li><div class="trace-transfer" data-from="trace-retrieval" data-to="trace-prompt"><span>selected quotes</span></div><div class="trace-node" id="trace-prompt"><p class="trace-step-title"><strong>Prepare the prompt</strong></p><p><strong>1,745 input IDs</strong></p><details><summary>Read the actual instruction</summary><blockquote class="trace-prompt">“Answer the requested metric, period and unit only if supported; do not infer missing fiscal years, metrics, values, units or table columns.”</blockquote><p>Exact saved system-prompt excerpt. Input IDs are numerical tokens, not a quality score.</p></details></div></li>
        <li><div class="trace-transfer" data-from="trace-prompt" data-to="trace-generation"><span>full model input</span></div><div class="trace-node" id="trace-generation"><p class="trace-step-title"><strong>Generate a draft</strong></p><p><strong>33 output IDs</strong> · EOS observed</p><p>EOS is the normal end-of-sequence signal.</p></div></li>
        <li><div class="trace-transfer" data-from="trace-generation" data-to="trace-inspection"><span>returned output</span></div><div class="trace-node" id="trace-inspection"><p class="trace-step-title"><strong>Inspect the output</strong></p><p>JSON shape accepted.<br>Citation E4 belongs to the input.</p><p><strong>Execution / format: passed.</strong></p></div></li>
      </ol>
      <div class="trace-transfer" data-from="trace-inspection" data-to="trace-draft"><span>accepted as a draft</span></div>
      <div class="trace-result" id="trace-draft"><p><strong>UNVERIFIED draft</strong></p><div class="trace-response"><span><b>answer</b><strong>16,599</strong></span><span><b>citations</b><strong>["E4"]</strong></span><span><b>insufficient_evidence</b><strong>false</strong></span></div><p>Actual returned fields, visually rearranged; citations remains an array. The model’s “false” is a claim, not a source-review verdict.</p></div>
    </div>
    <aside class="trace-explanation" aria-label="E4 source relationship not yet established">
      <p class="trace-lane-label">Expand the evidence, not the success claim</p>
      <div class="trace-source" id="trace-e4"><p><strong>E4 · rank 1 · PDF label 4</strong></p><p>Source statement: Condensed Consolidated Statements of Comprehensive Income.</p><p>The source contains <strong>16,599</strong>, but also two durations and repeated dates. A matching number alone does not identify the correct column.</p><details class="trace-audit"><summary>Inspect the four exact source excerpts</summary><p>Parser-order excerpts. Whitespace collapsed; no table columns reconstructed.</p><div class="trace-source-line" data-range="94:108"><small>Unit · E4 [94,108)</small><span>(In millions)</span></div><div class="trace-source-line" data-range="120:158"><small>Two durations · E4 [120,158)</small><span>Three Months Ended Six Months Ended</span></div><div class="trace-source-line" data-range="158:216"><small>Dates repeat · E4 [158,216)</small><span>Jul 28, 2024 Jul 30, 2023 Jul 28, 2024 Jul 30, 2023</span></div><div class="trace-source-line" data-range="216:277"><small>Net income, then four values · E4 [216,277)</small><span>Net income $ 16,599 $ 6,188 $ 31,480 $ 8,232</span></div><p>Ranges are UTF-16 offsets within E4.</p></details></div>
      <div class="trace-open-link"><span>Column-to-value relationship<br><strong>not established here</strong></span></div>
      <div class="trace-review"><p><strong>Source review still needed</strong></p><p>Which July 28 column belongs to three months?<br>Does 16,599 belong to that column, Net income row and unit?</p><p><strong>Financial support: unestablished.</strong></p><p>Next action: compare those locations on the original statement. This figure does not establish that match.</p><a class="trace-return" href="#trace-flow">Back to the processing flow ↑</a></div>
    </aside>
  </div>
  <p class="trace-legend"><span><i class="trace-solid-key" aria-hidden="true"></i>Solid arrows: recorded processing</span><span><i class="trace-dashed-key" aria-hidden="true"></i>Dashed link: unresolved evidence relationship, not a running verifier</span></p>
  <p>Sources: <a href="https://github.com/1235357/1235357.github.io/blob/main/docs/acceptance-2026-10-11/public-d75-native-raw.json">saved prompt, E4 and output</a>; <a href="https://github.com/1235357/1235357.github.io/blob/main/docs/acceptance-2026-10-11/public-d75-independent-archive-audit.md">independent archive audit</a>.</p>
</figure>

Opening printed page 4 of [NVIDIA’s Form 10-Q on EDGAR](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm) resolves the ambiguity: `16,599` million USD is the **three-month** Net income column, while `31,480` million USD is the **six-month** column. That column alignment lives in the filing itself, not in the JSON validator.

## Reordering for the U-shaped attention curve

Even when the right chunks fit inside the token budget, *where* you place them matters. Long-context language models recall facts most reliably near the very beginning and very end of a prompt while missing details buried in the middle ([Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)).

Look at Figure 2: packing passages strictly in descending score order puts your second-best passage (`E2`) further from the end boundary. **Edges-First** packing moves the highest-ranked chunks to the two attention peaks — turning `[E1, E2, E3, E4, E5]` into `[E1, E3, E5, E4, E2]` at identical token cost (`478` tokens in Notebook Preset 1).

<figure class="kunling-figure" id="lost-in-the-middle-figure">
<div class="diagram-scroll-frame">
<img src="figures/05b-lost-in-the-middle-reordering.svg" alt="Illustrative U-shaped position curve and a four-passage example that places E1 first and E2 last." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Edges-first packing: place the highest-ranked passages (E1, E2) at the prompt start and end where recall peaks, pushing lower-ranked context (E3–E5) into the middle trough without adding tokens. <a href="figures/05b-lost-in-the-middle-reordering.svg">Open full-size SVG →</a> · <a href="figures/05b-lost-in-the-middle-reordering.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Understand what the validator actually rejects

Different layers catch completely different bugs. Treating a syntax validator as a fact verifier is one of the easiest ways to ship wrong numbers with green checkmarks:

| Layer | What It Catches | What Slips Through |
| :--- | :--- | :--- |
| **Native Output Inspector** ([Inspector](browser-rag/inspector.html)) | Truncated EOS, invalid JSON, missing/extra keys, unknown or duplicate citation IDs | Right number read from the wrong duration column (e.g., 6-month vs. 3-month) |
| **Extractive Audit** ([Notebook In [7]](browser-rag/notebook.html#cell-generation)) | Requested vs. chunk `fiscalPeriod` mismatch (`PARTIAL`), missing numbers, explicit out-of-scope rules (`REFUSE`) | Flattened table ambiguity when two columns share a period or unit is omitted |
| **Independent Verification** (Design Gate) | Contradicting source versions (authority/effective-date policy) + recomputed arithmetic outside weights | Requires verified operands, denominator population, and authoritative source table |

Figure 3 shows why verification needs two distinct gates in sequence. Gate 1 checks syntax and citation IDs (catching malformed JSON or invented `[E9]` tags); Gate 2 checks whether every factual claim and calculation is actually backed by the cited span before releasing the answer.

<figure class="kunling-figure" id="grounding-citation-selfcheck-figure">
<div class="diagram-scroll-frame">
<img src="figures/05c-grounding-citation-selfcheck.svg" alt="A draft can pass a schema check and still be held if an independent source or calculation check cannot support its claim." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Two-gate verification: schema and citation-ID checks confirm structural validity, while an independent grounding and recomputation check decides whether claims are supported or held. <a href="figures/05c-grounding-citation-selfcheck.svg">Open full-size SVG →</a> · <a href="figures/05c-grounding-citation-selfcheck.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Two failures show up repeatedly once basic schema checks pass: conflicting documents and mental math. Figure 4 splits them cleanly — the top lane resolves conflicting passages using an explicit source-authority or effective-date rule (never letting the model guess which draft wins), while the bottom lane offloads arithmetic (`USD 1.5M / 10,000 orders = USD 150/order`) to deterministic code running on verified operands.

<figure class="kunling-figure" id="contradiction-and-math-tool-figure">
<div class="diagram-scroll-frame">
<img src="figures/05d-contradiction-and-math-tool-verification.svg" alt="One proposed path compares conflicting sources under an explicit policy. A second recomputes arithmetic using source-backed inputs." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · Contradiction and math offloading: resolve conflicting passages via explicit authority and date rules (top lane) and execute derived math externally on verified operands — e.g., USD 1.5M / 10,000 orders = USD 150/order (bottom lane). <a href="figures/05d-contradiction-and-math-tool-verification.svg">Open full-size SVG →</a> · <a href="figures/05d-contradiction-and-math-tool-verification.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Right number, wrong year {#applied-in-my-project}

Try asking for FY2025 while limiting the search to FY2024. The number can match the source text verbatim and still answer the wrong question.

In the [Browser Inspector](browser-rag/inspector.html), native Qwen runs like `d75` enforce greedy decoding, EOS checks, and strict JSON/citation binding while still stamping accepted output as **UNVERIFIED financial draft**. In [Notebook In [7]](browser-rag/notebook.html#cell-generation) — which runs deterministic extractive checks without loading a language model — forcing a `FY2024` filter on a `FY2025` question triggers `PARTIAL` (`Period OK: FAIL`, `Numeric OK: PASS`), while [Preset 8](browser-rag/notebook.html?preset=preset-unanswerable-refuse#cell-generation) triggers `REFUSE` with `0` citations ([engine test](https://github.com/1235357/1235357.github.io/blob/cdcaf7645680859f6628f159b27905751f5bfd88/browser-rag/tests/notebook-engine.test.mjs#L308-L330)).

This complements the evidence-only API contract in [NVIDIA Financial RAG](projects/financial-rag.html); the prompting and ordering ideas draw on [Anyscale Generation Strategies](https://docs.anyscale.com/rag/quality-improvement/generation-strategies) and Liu et al. (TACL 2024).

<div class="gz-callout is-verify">
<p class="gz-callout-title">Try a subtle mismatch: same month, wrong depot</p>
<p><code>E1</code> states East depot shipped <code>21,000</code> parcels in May; <code>E2</code> states West depot logged <code>300</code> dispatch hours in May. The model returns <code>{"answer":"East depot shipped 70 parcels per dispatch hour in May","citations":["E1","E2"],"insufficient_evidence":false}</code>. Does the native schema check pass, should you release the claim, and what exact evidence is missing?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>The native check passes (valid JSON and input citation IDs) yet flags it as an <strong>UNVERIFIED financial draft</strong>. Hold the claim: <code>21,000 / 300 = 70</code> divides East parcels by West hours (mismatched population). Request East depot’s May dispatch hours on the same reporting basis before computing productivity.</p>
</details>
