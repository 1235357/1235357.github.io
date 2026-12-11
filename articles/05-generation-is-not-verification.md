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

A draft says net income was **16,599 million dollars** and cites a passage where that number appears. The reader asked for **three months**, but the passage contains both three- and six-month figures. Before repeating the answer, match the value to the row, duration, date, and unit on the source page.

The notebook uses a fictional FY2024/FY2025 exercise to make this distinction testable. The archived browser run below is separate. Its JSON was accepted and its citation resolved to a retained passage, leaving support for the specific financial claim unestablished.

<div class="notebook-callout">
<span><strong>Try it in the Jupyter RAG Notebook.</strong> In <code>[5] Context</code>, switch between Score-Descending and Edges-First. Predict which citations move, then compare their prompt slots. In <code>In [7]</code>, use the status and the individual checks to see what the notebook accepts or refuses.</span>
<a href="browser-rag/notebook.html?preset=preset-segment-fy2025#cell-context">Load the segment question in [5] Context →</a>
</div>

## Read the prompt as a contract proposal

Read the diagram first. Follow the selected passages into the prompt, then find the separate decision about support. The diagram shows a proposed release workflow. The browser Inspector stops at the unverified draft after accepting the response shape and citation identities.

<figure class="kunling-figure" id="prompt-budget-verifier-figure">
<div class="diagram-scroll-frame">
<img src="figures/05-prompt-budget-verifier.svg" alt="Ranked passages enter a budgeted prompt. A proposed support check separates a cited final answer from an unverified draft that is held or refused." loading="eager" decoding="async">
</div>
<figcaption>Figure 1. A proposed release workflow separates prompt assembly from the decision to publish a claim. The browser implements the prompt budget and output inspection. The independent support decision drawn on the right is a design proposal. <a href="figures/05-prompt-budget-verifier.svg">Open full-size SVG →</a> · <a href="figures/05-prompt-budget-verifier.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Keep the source attached.</strong><span>Give each retained passage an ID. Keep the source page and text ranges that let a reader find it again.</span></li>
  <li><strong>Set the request and evidence apart.</strong><span>The Inspector puts the question and passages in a structured prompt and tells the model to use only supplied evidence.</span></li>
  <li><strong>Reserve room for the reply.</strong><span>The native device window is at most 2,048 tokens. With the default 128 for output, at most 1,920 input tokens fit. The contract checks their combined length.</span></li>
  <li><strong>Request one JSON object.</strong><span>The Inspector uses greedy decoding (<code>do_sample: false</code>) and asks for <code>answer</code>, <code>citations</code>, and <code>insufficient_evidence</code>. The diagram's <code>temp=0</code> label represents the design idea. The implementation disables sampling.</span></li>
  <li><strong>Inspect the returned structure.</strong><span>The output inspector checks termination and JSON shape and binds citation IDs to passages in the supplied context. It marks accepted results as unverified.</span></li>
  <li><strong>Review the claim before using it.</strong><span>Check the cited row, column and unit against the source. For a derived quantity, take the inputs from those checked locations and calculate it independently.</span></li>
</ol>

## Recorded run `d75`: schema passed, support unestablished

The archived WebGPU run used 1,745 input token IDs and returned 33 generated IDs with an end-of-sequence marker. It reached the draft stage. Read the cited source ranges to see which link a reader still needs to establish.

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

### Check the column in the original filing

Open the **Condensed Consolidated Statements of Comprehensive Income** on printed page 4. Find the **Net income** row and both July 28, 2024 columns. Which column and unit support the amount in the draft? [NVIDIA Form 10-Q on EDGAR](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm)

<details class="chapter-note">
<summary>Check the two amounts</summary>
<p>The original table reports <strong>16,599 million USD for three months</strong> and <strong>31,480 million USD for six months</strong>. This independent check confirms the amount in the three-month question. The archived run records that E4 reached the model and the response matched its schema. The column check comes from the filing.</p>
</details>

## Reordering for the U-shaped attention curve

Liu and colleagues found that model performance on their long-context tasks was often stronger when relevant information appeared near the beginning or end of the input. The notebook illustrates this with a relative slot-weight curve. It does not measure attention from a running model. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)

<figure class="kunling-figure" id="lost-in-the-middle-figure">
<div class="diagram-scroll-frame">
<img src="figures/05b-lost-in-the-middle-reordering.svg" alt="Illustrative U-shaped position curve and a four-passage example that places E1 first and E2 last." loading="eager" decoding="async">
</div>
<figcaption>Figure 2. With four retained passages, edges-first moves the two highest-ranked passages to opposite ends. The diagram illustrates a context-ordering heuristic. Its curve represents a teaching model of prompt position. <a href="figures/05b-lost-in-the-middle-reordering.svg">Open full-size SVG →</a> · <a href="figures/05b-lost-in-the-middle-reordering.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

The figure uses four passages to explain the rule. In the linked Notebook example, leave the context budget at 1,200 and open **Slot Order &amp; Packed Evidence**. **Score-Descending** shows `[E1, E2, E3, E4, E5]`. **Edges-First** shows `[E1, E3, E5, E4, E2]`. The estimated 478 tokens and the five retained IDs stay the same. Lower the budget separately and look for dropped IDs to test what the draft can use.

## Understand what the validator actually rejects

**Inspector.** The native path asks Qwen for structured output. The inspector rejects malformed output, wrong fields, duplicate or unknown citation IDs, and sequences that fail its termination check. Even when these pass, the interface shows **UNVERIFIED financial draft**. A nearby number or a model's claim of sufficient evidence cannot establish the row-to-column mapping. [Open the browser Inspector](browser-rag/inspector.html)

**Notebook.** The notebook uses a deterministic extractive audit and runs without LLM weights. In `In [7]`, the period check compares the requested fiscal period with the retained passage's period metadata. The numeric check checks that the extracted numbers appear in the passage. That proves presence, with row, column, and unit still to be reviewed. **SUPPORTED**, **PARTIAL**, and **REFUSE** describe the notebook's own checks. [Open In [7] Verify](browser-rag/notebook.html#cell-generation)

<figure class="kunling-figure" id="grounding-citation-selfcheck-figure">
<div class="diagram-scroll-frame">
<img src="figures/05c-grounding-citation-selfcheck.svg" alt="A draft can pass a schema check and still be held if an independent source or calculation check cannot support its claim." loading="eager" decoding="async">
</div>
<figcaption>Figure 3. A proposed verification pass checks the claim against its source and recomputes derived values. The Inspector's output check and the notebook's extractive audit each implement narrower checks. <a href="figures/05c-grounding-citation-selfcheck.svg">Open full-size SVG →</a> · <a href="figures/05c-grounding-citation-selfcheck.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

**Worked failure.** In **[4] Retrieval**, ask “What was revenue in FY2025?”, select **FY2024** in the period filter, and run that cell. Under **[7] Verify**, the draft shows **PARTIAL**. Three passage claims have **Period OK: FAIL** and **Numeric OK: PASS**. The separate table lookup adds a fourth, verified row from the FY2025 fixture. Both outputs are visible because the filter limits retrieved passages while the table lookup runs independently. The narrower engine test supplies only the passages to isolate the three caution rows. Check each source path before accepting the whole answer. [Notebook engine test](https://github.com/1235357/1235357.github.io/blob/cdcaf7645680859f6628f159b27905751f5bfd88/browser-rag/tests/notebook-engine.test.mjs#L308-L330)

To see a clean refusal in the notebook, [load Unanswerable Guardrail: Audited FY2027 Yen Outlook in In [7]](browser-rag/notebook.html?preset=preset-unanswerable-refuse#cell-generation). That case triggers an explicit out-of-scope rule. Expect **REFUSE** and zero citations.

## Resolving contradictions & delegating math outside weights

When retrieved passages disagree, check that they apply to the same entity, dates, and units. An effective-date or authority rule can resolve a conflict only when the evidence establishes which source governs. When a draft uses arithmetic, take the operands from verified sources and recompute using the stated units and denominator. [Anyscale generation strategies](https://docs.anyscale.com/rag/quality-improvement/generation-strategies)

<figure class="kunling-figure" id="contradiction-and-math-tool-figure">
<div class="diagram-scroll-frame">
<img src="figures/05d-contradiction-and-math-tool-verification.svg" alt="One proposed path compares conflicting sources under an explicit policy. A second recomputes arithmetic using source-backed inputs." loading="eager" decoding="async">
</div>
<figcaption>Figure 4. Two proposed independent checks. The upper path resolves conflicts under a stated source policy or keeps the disagreement open. The lower path recomputes a derived amount. For example, USD 1.5 million divided by 10,000 orders is USD 150 per order. <a href="figures/05d-contradiction-and-math-tool-verification.svg">Open full-size SVG →</a> · <a href="figures/05d-contradiction-and-math-tool-verification.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="gz-callout is-verify">
<p class="gz-callout-title">Try an unseen case before opening the check</p>
<p>A fictional shipping report is split into two retrieved passages. <code>E1</code> says the East depot shipped 21,000 parcels during May. <code>E2</code> says the West depot used 300 dispatch hours during May.</p>
<pre><code>{"answer":"East depot shipped 70 parcels per dispatch hour in May","citations":["E1","E2"],"insufficient_evidence":false}</code></pre>
<p>Would the native shape-and-citation check accept this JSON if both IDs were in the input? Would you release the claim after checking the calculation? Name the exact piece of evidence you would request next.</p>
</div>

<details class="chapter-note">
<summary>Check the two decisions and the missing evidence</summary>
<p>Well-formed JSON with both valid IDs can pass inspection and still appear as an <strong>UNVERIFIED financial draft</strong>. The division gives 70, but the numerator describes East and the denominator describes West. Hold the claim and find East depot's May dispatch hours measured on the same reporting basis. If the claim concerns both depots together, use parcels and hours for both depots. A valid calculation requires inputs that describe the same population and period.</p>
</details>
