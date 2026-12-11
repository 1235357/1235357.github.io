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

A developer asks whether DataWedge can capture near-field communication (NFC) data. A search of the DataWedge 15.0 frequently asked questions (FAQ) returns a general setup section first. The dedicated NFC section misses the first three results. In an October 18, 2026 development run, removing common words moved the NFC section to first place. It also pushed the right section for a reboot question down to second place. The overall count stayed at two first-place hits out of three.

## Follow each question across the three versions

The three saved runs share a source hash for the same 15-entry DataWedge 15.0 FAQ. Each question has one expected section, identified by its URL and anchor. Compare the rank of the expected section across runs. The top-three lists show which other sections competed for the same query. [Official DataWedge 15.0 FAQ](https://techdocs.zebra.com/datawedge/15-0/guide/faq/)

<table class="rank-comparison-table">
<caption>Rank of the expected FAQ section by query</caption>
<thead><tr><th scope="col">Development question</th><th scope="col">v0</th><th scope="col">v1</th><th scope="col">v2</th></tr></thead>
<tbody>
<tr><th scope="row">Scans reach DWDemo but miss the app</th><td>1</td><td>1</td><td>1</td></tr>
<tr><th scope="row">Can DataWedge capture NFC data?</th><td>&gt;3</td><td>1</td><td>1</td></tr>
<tr><th scope="row">An Intent API call fails just after reboot</th><td>1</td><td>2</td><td>1</td></tr>
</tbody>
<tfoot><tr><th scope="row">Expected section at rank 1</th><td>2/3</td><td>2/3</td><td>3/3</td></tr></tfoot>
</table>

v0 pooled heading and body text. v1 removed common words. v2 scored heading and body separately. The saved results stop after rank 3, so `>3` means the expected section was outside the recorded results.

For the reboot case, v1 scored the multithreaded Intent API section at 3.578 and the reboot-specific section at 3.275. Both headings match the shared API terms. The stop-word list also discards words such as “just” and “after,” which carry timing information in the question. That run changed the word list as a whole, so the individual contribution of any one word remains unknown. [Saved v0 ranks](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v0.json) · [Saved v1 ranks](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v1.json) · [Saved v2 ranks](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v2.json)

## Give the heading its own score

The first two versions pool the heading and body into one bag of words and allow repeated terms to contribute more. The third keeps a set of unique terms for each field. It sums the weights of matching query terms in each field, then divides by the square root of that field’s unique-term count. The weights are larger for terms that occur in fewer FAQ entries. The final rank uses twice the heading score plus the body score. This lets a direct heading compete with a long answer that mentions the same topic in passing. The run changed field separation, length normalization, and repetition handling together. [Ranking implementation](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/retrieve_v2.py#L17-L29)

Version 2 put the expected section first for all three questions used during tuning. An evaluation of generalization would need a separate set of questions and source judgments fixed before tuning. The October records cover local ranking, with model generation and device tests recorded as `NOT_RUN`. Browser integration and field outcomes require separate observations. You can run the 18 parser and ranker checks with `python -B -m unittest -v test_retrieve test_retrieve_v2` from `prototype/retrieval`. To compare a fresh FAQ capture with the saved runs, check the source hash before comparing ranks. [Run notes and test scope](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/V2-NOTES.md)

## Try a different support question

A technician asks whether badge printing works offline after a firmware rollback. Use equal weights for the three query terms `badge`, `offline`, and `rollback`. A general maintenance page matches none of those terms in its heading and all three in a body of four unique terms. A second page matches two terms in a heading of four unique terms and one in a body of nine unique terms.

Compute the heading-weighted score for each page before opening the answer. Then suppose the second page is for firmware 8.4 and the technician runs 9.2. What evidence would you need before answering?

<details>
<summary>Check your reasoning</summary>
<p>The general page scores <code>3/√4 = 1.50</code>. The second page scores <code>2 × (2/√4) + 1/√9 ≈ 2.33</code>, so it ranks first in this exercise. Before using it to answer a 9.2 question, establish that the guidance applies to 9.2. Look for a guide or compatibility note for that version. The general page’s three matching words establish a candidate, while the answer requires a passage that connects offline badge printing, rollback, and the relevant firmware version.</p>
</details>

[Revisit the Zebra case on documentation editions](blog-zebra-02-versioned-triage.html) · [See how the CS 496 prototype audits a selected passage](blog-cs496-02-audit-the-receipt.html)
