---
title: "Zebra TechDocs — Why did the right FAQ rank lower?"
category: "Evaluation & Systems"
domain: "lexical-ranking-and-development-evaluation"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Zebra TechDocs
  - DataWedge
  - Lexical retrieval
  - Relevance evaluation
---

# Why did the right FAQ rank lower?

A developer asks whether DataWedge reads Near Field Communication (NFC) tags, and a simple keyword search buries the exact NFC question past rank 3. You add a stop-word filter to strip common filler words, re-run the test set, and NFC jumps straight to rank 1—yet Top-1 accuracy stays flat at `2/3`. Behind that unchanged headline score, removing words like *just* and *after* quietly knocked a reboot question down from rank 1 to rank 2.

Aggregate pass counts hide offsetting regressions unless you track every query's individual rank on the same hash-pinned snapshot.

## Track rank drops behind a flat score

Pooling headings and body paragraphs into one flat word count lets repeated boilerplate drown out an exact question title:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Pooled bag-of-words + stop-word strip</p>
<p>Repeated body words drown direct titles, while stop-word lists discard timing cues like “just” and “after.”</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Field-separated √length IDF</p>
<p>Deduplicates terms per field, normalizes by √unique-terms, and weights headings 2× so exact titles win.</p>
</div>
</div>

All three October 18, 2026 runs share the same source hash over the 15-entry [DataWedge 15.0 FAQ](https://techdocs.zebra.com/datawedge/15-0/guide/faq/). Alongside Top-1 hits, Mean Reciprocal Rank (MRR—the average of `1 / rank` across queries) reveals how far the correct entry dropped:

| Development query | v0 (pooled) | v1 (stop words) | v2 (field-weighted) |
|---|:-:|:-:|:-:|
| Scans reach DWDemo but miss app | 1 | 1 | 1 |
| Can DataWedge capture NFC data? | >3 | 1 | 1 |
| Intent API call fails just after reboot | 1 | 2 | 1 |
| **Top-1 / MRR** | **2/3 (≤0.75)** | **2/3 (0.83)** | **3/3 (1.00)** |

In `v1`, a multithreaded Intent API entry edged out the reboot section (`3.578` vs. `3.275`) because both shared API terms once stop-word filtering stripped `just` and `after`.

## Weight headings separately from body text

Instead of flattening each FAQ entry into one word list, score unique query terms separately against the heading set `H` and body set `B`, weighting rarer terms higher via Inverse Document Frequency (IDF) and normalizing each field by the square root of its unique-term count:

<div class="math-formula"><code>Score(q, d) = 2 × (Σ IDF(t ∈ q∩H) / √|H|) + (Σ IDF(t ∈ q∩B) / √|B|)</code></div>

Deduplicating terms inside each field stops a long paragraph that repeats "API" six times from outscoring a focused title. You can test the exact scoring rule locally in five lines of Python:

```python
import math

def score_faq(q_terms: set[str], heading: set[str], body: set[str], idf: dict[str, float]) -> float:
    h_part = sum(idf[t] for t in q_terms & heading) / math.sqrt(len(heading)) if heading else 0.0
    b_part = sum(idf[t] for t in q_terms & body) / math.sqrt(len(body)) if body else 0.0
    return 2.0 * h_part + b_part
```

## What changed in the Zebra FAQ prototype {#applied-in-the-zebra-faq-prototype}

In the retrieval prototype ([retrieve_v2.py](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/retrieve_v2.py#L17-L29)), version 2 reached `3/3` Top-1 (`MRR 1.00`) on these three tuning queries and passes 18 local unit checks (`python -B -m unittest -v test_retrieve test_retrieve_v2` in `prototype/retrieval`), with per-query traces saved across `comparison_v0.json` through [comparison_v2.json](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v2.json).

Two limits matter before reading too much into `3/3`: `v2` changed field splitting, √length normalization, and term deduplication together (documented in [V2-NOTES.md](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/V2-NOTES.md)), and three tuning queries on one hash-pinned FAQ snapshot cannot prove held-out generalization; generation and live device tests remain `NOT_RUN`. For edition matching before retrieval, see [Chapter 2](blog-zebra-02-versioned-triage.html), or continue to [CS 496 receipt auditing](blog-cs496-02-audit-the-receipt.html).

## Which page wins the score—and can you cite it for firmware 9.2? {#quick-self-check}

With equal IDF weights (`1.0`) on `badge`, `offline`, and `rollback`: Page A matches 0 heading terms and 3 in a 4-term body; Page B matches 2 in a 4-term heading and 1 in a 9-term body (written for firmware 8.4, while the device runs 9.2). Which page ranks first, and what evidence is still missing?

<details>
<summary>Check yourself</summary>
<p>Page A scores <code>3/√4 = 1.50</code> versus Page B's <code>2 × (2/√4) + 1/√9 ≈ 2.33</code>, so Page B ranks first. Because Page B covers firmware 8.4, you still need a 9.2 guide or compatibility note before answering the user.</p>
</details>
