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

A developer asks whether DataWedge captures NFC data, yet a pooled FAQ search buries the NFC section past rank 3. Stripping stop words lifts NFC to rank 1, but quietly drops a reboot query from rank 1 to 2—keeping Top-1 flat at `2/3`. Aggregate pass counts hide offsetting regressions unless you track every query's rank.

## Track rank drops behind a flat score

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Naive: pooled bag-of-words + stop-word strip</p>
<p>Repeated body words drown direct titles, while stop-word lists discard timing cues like “just” and “after.”</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Verified: field-separated √length IDF</p>
<p>Deduplicates terms per field, normalizes by √unique-terms, and weights headings 2× so exact titles win.</p>
</div>
</div>

All three Oct 18, 2026 runs share the same source hash over the 15-entry [DataWedge 15.0 FAQ](https://techdocs.zebra.com/datawedge/15-0/guide/faq/):

| Development query | v0 (pooled) | v1 (stop words) | v2 (field-weighted) |
|---|:-:|:-:|:-:|
| Scans reach DWDemo but miss app | 1 | 1 | 1 |
| Can DataWedge capture NFC data? | >3 | 1 | 1 |
| Intent API call fails just after reboot | 1 | 2 | 1 |
| **Top-1 / MRR** | **2/3 (≤0.75)** | **2/3 (0.83)** | **3/3 (1.00)** |

In `v1`, multithreaded Intent API edged out the reboot section (`3.578` vs. `3.275`) because both matched API words while stop-word filtering stripped `just` and `after` together.

## Weight headings separately from body text

<div class="math-formula"><code>Score(q, d) = 2 × (Σ IDF(t ∈ q∩H) / √|H|) + (Σ IDF(t ∈ q∩B) / √|B|)</code></div>

Using unique-term sets per field prevents body repetition from overwhelming a focused heading.

## Applied in the Zebra FAQ prototype

Version 2 hit `3/3` Top-1 (`MRR 1.00`) on the tuning queries with 18 unit checks (`python -B -m unittest -v test_retrieve test_retrieve_v2` in `prototype/retrieval`); check the source hash before comparing fresh captures.

*Scope & attribution:* Local ranking diagnostics on 3 tuning queries against one hash-pinned FAQ snapshot; `v2` changed field split, normalization, and deduplication together, generation/device tests are `NOT_RUN`, and generalization needs held-out queries. [v0](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v0.json) · [v1](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v1.json) · [v2](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v2.json) · [Code](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/retrieve_v2.py#L17-L29) · [Notes](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/V2-NOTES.md) · [Versioned triage](blog-zebra-02-versioned-triage.html) · [Receipt audit](blog-cs496-02-audit-the-receipt.html)

## Check yourself {#quick-self-check}

With equal weights on `badge`, `offline`, `rollback`: Page A matches 0 heading terms and 3 in a 4-term body; Page B matches 2 in a 4-term heading and 1 in a 9-term body (for firmware 8.4, while the device runs 9.2). Which ranks first, and what evidence is still required?

<details>
<summary>Check yourself</summary>
<p>Page A scores <code>3/√4 = 1.50</code> vs. Page B's <code>2 × (2/√4) + 1/√9 ≈ 2.33</code>, so Page B wins. Because Page B covers 8.4, you still need a 9.2 guide or compatibility note before answering.</p>
</details>
