---
title: "Labels before scores"
aliases: [Retrieval metrics, RAG triad, LLM-as-a-judge calibration, and Ray batch evaluation]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-04
updated: 2026-12-10
source_type: implementation-and-course-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, evaluation, ray, learning]
---

# Labels before scores

> **Scope guardrail:** Evaluating RAG reliably requires separating retrieval metrics from generation faithfulness, defining human-verified relevance labels before sweeping hyperparameters, and calibrating automated judges against positional and verbosity biases.

**Question.** Suppose your end-to-end RAG chatbot scores `42%` accuracy on a financial test suite. Should you rewrite the system prompt, fine-tune the LLM, switch vector databases, or fix PDF table chunking?

If you only track a single end-to-end answer accuracy number, you are guessing in the dark. A retriever that floods the prompt with wrong fiscal years makes even the strongest frontier LLM fail; conversely, a retriever finding exact rows still yields hallucinated sums if the generator performs mental arithmetic. **Separate retriever evaluation from generator evaluation** — and anchor every experiment to human-verified ground truth before touching knobs.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">EVALUATION DISCIPLINE · COMPONENT ISOLATION</span><strong class="def-term">Retrieval Bounds Generation</strong></div>
  <div class="def-body"><strong>Retrieval evaluation</strong> measures whether relevant chunks reach Top-K (Precision@k, Recall@k, MRR, MAP). <strong>Generation evaluation</strong> measures whether synthesized prose stays grounded in retrieved text (Faithfulness) and answers the question cleanly (Answer Relevance, Correctness).</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Run the full 48-query golden benchmark in <code>In [8]</code> across Baseline vs. Edges-First configs and watch the <code>4</code> failure buckets <code>[A..D]</code> update live.</span>
<a href="browser-rag/notebook.html#cell-eval">Open In [8] RAG Triad &amp; Eval Suite →</a>
</div>

<figure class="architecture-figure" id="quarterly-source-selection" aria-label="Source-only quarterly income-statement index and literal query selection">
<div class="figure-heading"><span class="figure-status">08 / SOURCE-PINNED PYTHON PATH · DEVELOPMENT CANDIDATES</span><h3>A value travels with its row and column.</h3><p>Build the source index first. Parse the original question and report scope. Select one candidate, or expose the reason it cannot be selected.</p></div>
<iframe src="figures/structured-income-selection.archify.html?theme=light" title="Quarterly source index and literal selection architecture" loading="lazy"></iframe>
<figcaption>Figure 8 · Reviewed implementation checkpoint: logical responsibilities inside the opt-in Python source-selection path. Source locations are pinned to that reviewed implementation; the illustration is not a financial verdict, a deployment topology or a browser execution trace. <a href="figures/structured-income-selection.archify.html?theme=light">Open full-size →</a> · <a href="figures/structured-income-selection.archify.json">Editable JSON</a>.</figcaption>
</figure>

By the end of this chapter, you should be able to take a saved ranking, name the unit each metric counts, calculate its numerator and denominator by hand, and diagnose whether a failure sits in ingestion, retrieval, or synthesis before picking an optimization.

## Separate the failure buckets before tuning

Read the diagram first to see how one golden benchmark splits cleanly into **Retrieval Evaluation** (Catching **Bucket A** Index Misses and **Bucket B** Rank/Period Drift) vs. **Generation Evaluation** (Catching **Bucket C** Arithmetic Errors and **Bucket D** Over-Refusals):

<figure class="kunling-figure" id="evaluation-taxonomy-figure">
<div class="diagram-scroll-frame">
<img src="figures/06-evaluation-taxonomy.svg" alt="Decoupled evaluation diagram routing a Golden Eval Set into two lanes: 1. Retrieval Evaluation (P@K, R@K, MRR, NDCG, MAP -> Buckets A/B -> Index Gate) and 2. Generation Evaluation (Faithfulness & Answer Relevance -> Buckets C/D -> Release Gate)." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Decoupled evaluation taxonomy separating Retrieval gates (Buckets A/B) from Generation gates (Buckets C/D). <a href="figures/06-evaluation-taxonomy.svg">Open full-size SVG →</a> · <a href="figures/06-evaluation-taxonomy.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Define Unit &amp; Golden Labels First</strong><span>Build expert-verified <code>(query, gold_spans, gold_answer)</code> sets reflecting real production queries, including edge-case tables and multi-period decoys.</span></li>
  <li><strong>Compute IR Ranking Metrics</strong><span>Evaluate Precision@k, Recall@k, MRR, and MAP strictly on retrieved chunk IDs independently of LLM text generation.</span></li>
  <li><strong>Score the RAG Triad</strong><span>Track Context Relevance (retriever), Faithfulness (hallucination detector), and Answer Relevance (intent alignment) together.</span></li>
  <li><strong>Classify Errors into Buckets A–D</strong><span>Tag every fail case to Index Miss (A), Rank/Period Drift (B), Numeric Synthesis Error (C), or Over-Conservative Refusal (D).</span></li>
  <li><strong>Calibrate LLM-as-a-Judge Bias</strong><span>Correct automated judges for length preference, positional bias, and self-favoritism using held-out human-audited subsets.</span></li>
  <li><strong>Execute Batch Evaluation Offline in Ray</strong><span>Run batch retrieval + GPU judge pipelines on Ray Data / Ray Data LLM instead of slowing online serving requests.</span></li>
</ol>

## Work a retrieval metric by hand

Classical Information Retrieval metrics establish the strict **upper bound** on final answer quality using explicit formulas:

<div class="math-formula"><code>Precision@k = (# relevant docs in top k) / k &nbsp;&nbsp;|&nbsp;&nbsp; Recall@k = (# relevant docs in top k) / (total # relevant docs)</code></div>

<div class="math-formula"><code>MRR = (1 / |Q|) &Sigma;<sub>i=1..|Q|</sub> (1 / rank<sub>i</sub>) &nbsp;&nbsp;|&nbsp;&nbsp; MAP = (1 / |Q|) &Sigma;<sub>q</sub> (1 / |R<sub>q</sub>|) &Sigma;<sub>k=1..n</sub> (Precision@k &times; rel(k))</code></div>

Suppose a query has `3` truly relevant income-statement chunks (`|R_q| = 3`). Your retriever returns Top-5 results `[Miss, Hit_1, Miss, Hit_2, Miss]`:

- `Precision@5 = 2 / 5 = 0.40` (two of the five prompt slots carry signal)
- `Recall@5 = 2 / 3 = 0.67` (one needed chunk missed the Top-5 cut entirely!)
- `Reciprocal Rank = 1 / 2 = 0.50` (first relevant evidence appeared at rank #2)
- `AP = (1/3) * (1/2 + 2/4) = (1/3) * (1.00) = 0.333`

```python
def eval_ir_sample(ranked_ids: list[str], relevant_ids: set[str], k: int = 5) -> dict:
    top_k = ranked_ids[:k]
    hits = [idx + 1 for idx, cid in enumerate(top_k) if cid in relevant_ids]
    p_at_k = len(hits) / k
    r_at_k = len(hits) / max(1, len(relevant_ids))
    rr = (1.0 / hits[0]) if hits else 0.0
    ap = sum((i + 1) / rank for i, rank in enumerate(hits)) / max(1, len(relevant_ids))
    return {"P@k": round(p_at_k, 3), "R@k": round(r_at_k, 3), "MRR": round(rr, 3), "AP": round(ap, 3)}
```

## A financial rubric that a reviewer can actually use

Once retrieval metrics confirm the evidence reaches Top-K, evaluate the generator using Anyscale's **RAG Triad** alongside **Correctness**:

<figure class="kunling-figure" id="rag-triad-metrics-figure">
<div class="diagram-scroll-frame">
<img src="figures/06c-rag-triad-metrics.svg" alt="The RAG Triad diagram connecting User Query, Retrieved Context (R@K, P@K, NDCG), and Generated Answer via Context Relevance, Faithfulness/Groundedness, and Answer Relevance alongside Judge Calibration." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · The RAG Triad (Context Relevance, Faithfulness, Answer Relevance) calibrated against human golden audits. <a href="figures/06c-rag-triad-metrics.svg">Open full-size SVG →</a> · <a href="figures/06c-rag-triad-metrics.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="math-formula"><code>Answer Faithfulness = (# answer claims directly supported by retrieved context) / (total # claims in generated answer)</code></div>

### Avoiding LLM-as-a-Judge biases & choosing an evaluation framework

Automated LLM judges scale evaluations to thousands of queries quickly, yet systematically exhibit **length bias** (preferring verbose answers), **positional bias** (favoring whichever candidate appears first), and **self-preference** (scoring outputs from the same model family higher). Combine broad automated checks with targeted human calibration:

| Evaluation Framework | Core Mechanism | Best Used For | Key Strength |
| --- | --- | --- | --- |
| **RAGAS** | Reference-free LLM metrics &amp; synthetic test gen | Rapid retrieval + faithfulness CI baselines | Clean Python API, LangChain/LlamaIndex ready |
| **TruLens** | Feedback functions + OpenTelemetry execution tracing | Step-by-step trace &amp; version comparison | Inspects per-span groundedness visually |
| **DeepEval** | `pytest`-native assertions + red-teaming suite | Automated CI/CD regression gates | Fails builds automatically on metric drops |
| **ARES** | Synthetic query gen + local fine-tuned PPI judges | High-confidence statistical calibration | Confidence intervals with minimal manual labels |

<div class="hchart" role="img" aria-label="Failure taxonomy share comparing baseline vs calibrated hybrid pipeline">
  <p class="hchart-title">FAILURE SHARE · 48-QUERY GOLDEN BENCHMARK (BEFORE VS. AFTER HYBRID+RRF+TOOL)</p>
  <div class="hchart-row"><span class="hchart-label">[A] Index Miss</span><div class="hchart-track"><span class="hchart-fill" style="--w:25%"></span></div><strong class="hchart-val">25% → 0%</strong></div>
  <div class="hchart-row"><span class="hchart-label">[B] Period Drift</span><div class="hchart-track"><span class="hchart-fill" style="--w:38%"></span></div><strong class="hchart-val">38% → 3%</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">[C] Math / Unit Error</span><div class="hchart-track"><span class="hchart-fill" style="--w:22%"></span></div><strong class="hchart-val">22% → 0%</strong></div>
  <div class="hchart-row"><span class="hchart-label">[D] Over-Refusal</span><div class="hchart-track"><span class="hchart-fill" style="--w:15%"></span></div><strong class="hchart-val">15% → 3%</strong></div>
</div>

## Offline batch evaluation with Ray Data

Never run slow LLM judges synchronously inside live user serving threads. Separate online inference from **offline batch evaluation** using Ray Data (CPU workers compute retrieval metrics and exact spans while GPU actors run batched LLM judging):

<figure class="kunling-figure" id="eval-online-vs-batch-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/06b-eval-online-vs-batch-ray.svg" alt="Anyscale RAG Evaluation Pipeline with Ray Data: CSV 64 Requests -> Embed Model -> Chroma -> Prompt Template -> 64 Prompts -> Ray Data LLM Batch Judge -> CSV Out, backed by CPU Worker Pool and GPU Worker Pool." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Offline RAG batch evaluation pipeline on Ray Data CPU workers and Ray Data LLM GPU actors. <a href="figures/06b-eval-online-vs-batch-ray.svg">Open full-size SVG →</a> · <a href="figures/06b-eval-online-vs-batch-ray.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Keep the row and its column together

In financial filings, valid JSON or high cosine similarity cannot rescue an extraction bug that mixes three-month and six-month columns sharing the same period-end date (`July 28, 2024`). Building a source-pinned structural selector directly against original statements lets us isolate **parser development gaps** cleanly from **truly missing source data**:

<details class="audit-drawer">
  <summary>Quarterly structural verification audit (8,531 payload checks across pinned filings)</summary>
  <div class="audit-drawer-body">
    <p>An independent audit reopened four pinned quarterly filings and performed <strong>8,531 checks</strong> of the structured cell payload — covering numeric decimal fidelity, three-month vs. six-month durations, row section paths, bounding rectangles, and source spans. Six annual reports with unimplemented annual layout extraction recorded <code>ANNUAL_LAYOUT_NOT_IMPLEMENTED</code> explicitly, separating parser gaps cleanly from absent future filings. All 35 frozen query/scope inputs were processed prior to comparison against expected targets.</p>
  </div>
</details>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · STAGE-ISOLATED RAG TRIAD</p>
    <p class="compare-title">Measure Retrieval (@K) separately from Faithfulness &amp; calibrate judges</p>
    <p>Attributes failures unambiguously to Bucket A/B (retrieval) or Bucket C/D (generation/tools) and runs heavy LLM-as-a-judge pipelines offline in Ray Data.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · UNCALIBRATED END-TO-END BLEU</p>
    <p class="compare-title">Tuning prompts blindly using BLEU/ROUGE or uncalibrated verbosity judges</p>
    <p>ROUGE overlaps reward wordy guesses while uncalibrated LLM judges favor long answers that still hallucinate numbers from missing chunks.</p>
  </div>
</div>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Isolate Retriever vs. Generator</strong><p>Check Recall@K and MRR first; poor retrieval makes generator prompt tuning useless.</p></div>
    <div class="summary-item"><strong>2. Score the Full RAG Triad</strong><p>Track Context Relevance, Faithfulness, and Answer Relevance together to pinpoint failure stage.</p></div>
    <div class="summary-item"><strong>3. Calibrate &amp; Batch Judges</strong><p>Correct automated judges for length/position bias and execute batch suites offline on Ray Data.</p></div>
  </div>
</aside>

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>On a new QA benchmark, your evaluation dashboard reports <strong>Context Relevance = 0.91</strong>, <strong>Faithfulness = 0.94</strong>, and <strong>Answer Relevance = 0.32</strong>. Where does the defect live — retriever, hallucination, or answering off-question — and give a concrete example of such an output?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: faithful yet irrelevant answer</summary>
<p>Retrieval succeeded (<code>0.91</code>) and the LLM did not invent external facts (<code>0.94</code> Faithfulness), yet failed to address the actual question asked (<code>0.32</code> Answer Relevance) — for example, answering <em>"What was FY2025 Net Income?"</em> with <em>"The company manufactures data-center GPUs and networking switches,"</em> which is completely grounded in retrieved passages yet misses the metric.</p>
</details>

## Cross-System Verification: From Financial Rubrics to Blind & Multimodal Audits

The rule **"adjudicate labels before computing aggregate scores"** generalizes directly across our other evaluation systems:
- **Blind Human Pairwise Adjudication ([ReviewReceipt](blog-reviewreceipt-blind.html)):** Seals candidate identities server-side and enforces complementary column orders (`order1 !== order2`) so primacy bias cancels instead of inflating preference totals.
- **Enterprise Documentation Audits ([Forge × Zebra](blog-zebra-techdocs.html)):** Keeps `54` retrospective forum patterns strictly separate from `9` human-verified live `techdocs.zebra.com` findings pinned by SHA-256 snapshots.
- **Multimodal Video Evidence ([OSEF Walkthrough](blog-osef-video-evidence.html)):** Audits `25,750` `T=3` videos fail-closed, quarantining label-degenerate sources and withholding `GUIDE` (`72.3%` train/val pair overlap) before reporting a single headline metric.
