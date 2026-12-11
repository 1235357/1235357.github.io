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

> **Scope guardrail:** A generated response with valid JSON syntax, `temp = 0`, and a matching citation ID (`["E4"]`) proves format compliance only — never that the cited number belongs to the requested column, unit, or arithmetic rule.

**Question.** Why did a browser generation run pass JSON schema checks, cite real passage `E4`, set `"insufficient_evidence": false`, and return `16,599` cleanly — yet still leave financial truth **unestablished**?

In this fictional FY2024/FY2025 exercise and its archived trace `d75` below, generation operates on flattened text where two durations (`Three Months Ended` and `Six Months Ended`) and four adjacent numbers (`16,599`, `6,188`, `31,480`, `8,232` in millions) appear on one line. Because language models excel at syntax and struggle with column alignment, **prompt structure** and **post-generation verification** must sit outside the LLM weights.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">GENERATION BOUNDARY · FORMAT != TRUTH</span><strong class="def-term">Schema Validity vs. Evidentiary Support</strong></div>
  <div class="def-body"><strong>Execution / JSON Mode</strong> guarantees parseable fields (<code>answer</code>, <code>citations[]</code>) from a frozen token budget. <strong>Support Verification</strong> independently proves that cited span offsets align with the requested row, fiscal duration, currency unit, and external arithmetic tool output.</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Reorder chunks between Naive Linear vs. Edges-First <code>[E1, E3, E4, E2]</code> in <code>In [5]</code> and watch downstream numeric drift disappear in <code>In [7]</code> &amp; <code>In [8]</code>.</span>
<a href="browser-rag/notebook.html#cell-context">Open In [5] Context &amp; U-Curve →</a>
</div>

## Read the prompt as a contract proposal

Read the diagram first before reading the recorded `d75` generation trace. Notice how token budget packing (`<= 1,920` tokens) and low temperature feed structured generation, followed by a separate post-generation gate:

<figure class="kunling-figure" id="prompt-budget-verifier-figure">
<div class="diagram-scroll-frame">
<img src="figures/05-prompt-budget-verifier.svg" alt="Generation pipeline: Vector DB hits -> Prompt Template -> <=1,920 token Budget Gate trapezoid -> temp=0 JSON Mode LLM -> Support Verified? rhombus separating Cited Answer from UNVERIFIED Refusal." loading="lazy">
</div>
<figcaption>Figure 1 · Prompt assembly, token budget truncation guard, and independent support verification gate. <a href="figures/05-prompt-budget-verifier.svg">Open full-size SVG →</a> · <a href="figures/05-prompt-budget-verifier.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Reorder High-Signal Chunks Edges-First</strong><span>Place top candidates at the start and end of the prompt (<code>[E1, E3, E4, E2]</code>) and compress noisy lines to counter middle-context drop.</span></li>
  <li><strong>Inject Context Summaries &amp; Headers</strong><span>Include document titles, period headers, and table schemas so partial chunks never lose their year or unit scope.</span></li>
  <li><strong>Enforce Token Budget Ceiling</strong><span>Pack chunks up to the deterministic token ceiling (<code>&lt;= 1,920</code>) without truncating mid-sentence or splitting opening instructions.</span></li>
  <li><strong>Decode Structured JSON (<code>temp=0</code>)</strong><span>Require strict JSON schema output (<code>answer</code>, <code>citations</code>, <code>insufficient_evidence</code>) with zero-temperature decoding.</span></li>
  <li><strong>Verify Format != Support</strong><span>Run an independent verification agent or rule check confirming span, period, and contradiction safety before release.</span></li>
  <li><strong>Delegate Arithmetic to Tools</strong><span>Route sums, shares, and year-over-year ratios to Python/SQL sandboxes instead of trusting token-level mental math.</span></li>
</ol>

## Recorded run `d75`: schema passed, support unestablished

Inspect the live archived browser trace `d75` directly. Even when retrieval, prompt packing (`1,745 input IDs`), decoding (`33 output IDs`, normal EOS), and JSON schema validation all succeed cleanly, column-to-value alignment in `E4` still requires explicit source review:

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
  <p>Sources: <a href="https://github.com/1235357/1235357.github.io/blob/277970edafe4c06075a6d0ee5ddf12d124602c9d/docs/acceptance-2026-10-11/public-d75-native-raw.json">saved prompt, E4 and output</a>; <a href="https://github.com/1235357/1235357.github.io/blob/277970edafe4c06075a6d0ee5ddf12d124602c9d/docs/acceptance-2026-10-11/public-d75-independent-archive-audit.md">independent archive audit</a>.</p>
</figure>

## Reordering for the U-shaped attention curve

Even when the right evidence sits in your Top-K candidates, models attend strongly to tokens near the **start** and **end** of the prompt while dropping crucial facts buried in the middle (*"Lost in the Middle"*). Before rendering prompts, prune irrelevant filler sentences via context compression and reorder chunks alternating edges-first:

<figure class="kunling-figure" id="lost-in-the-middle-figure">
<div class="diagram-scroll-frame">
<img src="figures/05b-lost-in-the-middle-reordering.svg" alt="Diagram showing Ranked Chunks -> Context Compression trapezoid -> Edges-First Reordering [E1, E3, E4, E2] -> Grounded LLM, alongside the U-shaped attention curve across Start, Middle, and End positions." loading="lazy">
</div>
<figcaption>Figure 2 · Countering the U-shaped attention dip using sentence compression and edges-first reordering ([E1, E3, E4, E2]). <a href="figures/05b-lost-in-the-middle-reordering.svg">Open full-size SVG →</a> · <a href="figures/05b-lost-in-the-middle-reordering.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

```python
def pack_edges_first(ranked_chunks: list[dict], max_tokens: int = 1920) -> list[dict]:
    selected, used = [], 0
    for chunk in ranked_chunks:
        cost = chunk["token_count"]
        if used + cost > max_tokens:
            continue
        selected.append(chunk)
        used += cost
    front, back = [], []
    for idx, chunk in enumerate(selected):
        (front if idx % 2 == 0 else back).append(chunk)
    return front + list(reversed(back))  # [E1, E3, ..., E4, E2]
```

## Understand what the validator actually rejects

Adding strict Pydantic/JSON schemas and explicit grounding instructions (`temp=0`, *"respond 'insufficient evidence' when missing"*) eliminates formatting bugs and reduces random fabrication, yet **still only validates output structure**. A high-trust pipeline adds an independent second verifier pass checking span grounding, conflicting claims, and computed arithmetic:

<figure class="kunling-figure" id="grounding-citation-selfcheck-figure">
<div class="diagram-scroll-frame">
<img src="figures/05c-grounding-citation-selfcheck.svg" alt="Two-stage grounding control diagram: Grounding Prompt (temp=0) -> JSON Schema Draft -> Independent Verifier checking span and math support -> Cited Final or Abstain/Hold." loading="lazy">
</div>
<figcaption>Figure 3 · Grounded JSON mode paired with an independent verification agent auditing span and numerical proof. <a href="figures/05c-grounding-citation-selfcheck.svg">Open full-size SVG →</a> · <a href="figures/05c-grounding-citation-selfcheck.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Resolving contradictions & delegating math outside weights

Following Anyscale's [Generation strategies guide](https://docs.anyscale.com/rag/quality-improvement/generation-strategies), two recurring failure families demand explicit architectural policies rather than longer prompts:

<figure class="kunling-figure" id="contradiction-and-math-tool-figure">
<div class="diagram-scroll-frame">
<img src="figures/05d-contradiction-and-math-tool-verification.svg" alt="Two-lane verification diagram: Path A handles conflicting chunks via Acknowledge, Metadata Recency Priority, or Clarify; Path B delegates arithmetic to a Python/SQL sandbox followed by programmatic sanity check (1.5M / 10k == avg)." loading="lazy">
</div>
<figcaption>Figure 4 · Resolving conflicting retrieved evidence cleanly and delegating arithmetic to sandboxed Python/SQL verification tools. <a href="figures/05d-contradiction-and-math-tool-verification.svg">Open full-size SVG →</a> · <a href="figures/05d-contradiction-and-math-tool-verification.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

1. **Contradiction Handling Policy:** Never silently pick or average conflicting sources (`Source A says 16,599 vs. Source B restatement says 16,640`). Apply one of three explicit modes: **Acknowledge** both claims with citations, **Prioritize** via filing date/authority metadata, or ask a **Clarifying question** in multi-turn chat.
2. **Delegate Arithmetic to Sandboxed Tools + Consistency Checks:** Pre-compute aggregations where possible, use Python/SQL tool calls for sums/ratios (`total / count == mean`), and reject any LLM numerical draft that fails deterministic back-checks (for instance, asserting revenue is `USD 1.5M` across `10,000` orders alongside a `USD 95` average).

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · EDGES-FIRST + INDEPENDENT AUDIT</p>
    <p class="compare-title">Pack highest-signal spans at prompt edges, delegate math, and verify spans</p>
    <p>Combines <code>[E1, E3, E4, E2]</code> attention ordering, strict JSON citation schemas, Python tool arithmetic, and an independent support verifier before release.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · TRUSTING VALID JSON AS TRUTH</p>
    <p class="compare-title">Assuming <code>temp=0</code> + JSON Schema guarantees accurate numbers</p>
    <p>Models happily format a valid JSON citation to the wrong table column (<code>31,480</code> Six Months instead of <code>16,599</code> Three Months) unless verified.</p>
  </div>
</div>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. JSON Mode Checks Shape Only</strong><p>Parseable output and real chunk IDs never prove the right column or period was selected.</p></div>
    <div class="summary-item"><strong>2. Counter Middle Attention Loss</strong><p>Compress filler sentences and place top chunks at the prompt start and end.</p></div>
    <div class="summary-item"><strong>3. Outsource Math &amp; Expose Conflicts</strong><p>Compute sums/shares in code sandboxes and follow an explicit contradiction resolution policy.</p></div>
  </div>
</aside>

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>Your retriever returns two high-scoring chunks for <em>"What is our warranty replacement period?"</em>: a 2023 brochure stating <code>12 months</code> (<code>chunk_old</code>, score <code>0.86</code>) and a January 2026 policy addendum stating <code>24 months</code> (<code>chunk_new</code>, score <code>0.82</code>). What fails if you rely only on <code>temp=0</code> JSON prompting, and which verification step resolves it deterministically?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: metadata priority vs. higher cosine score</summary>
<p>A prompt-only LLM sees <code>chunk_old</code> at rank #1 with higher cosine similarity and often outputs <code>12 months</code> even though it is superseded. Enforcing a contradiction policy anchored on <code>effective_date</code> metadata (<code>2026 &gt; 2023</code>) deterministically selects <code>24 months</code> or surfaces both dated policies clearly.</p>
</details>
