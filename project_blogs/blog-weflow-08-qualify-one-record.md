---
title: "What to do when a lead-screening batch comes back empty"
category: "Agents & MCP"
domain: "grounded-lead-screening"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Evidence provenance
  - Structured output
  - Retry isolation
---

# What to do when a lead-screening batch comes back empty

A sales team wants to know which companies sell the kinds of products it supplies. The workflow already saved the company websites and normalized the records. It asks a model for product-fit assessments. One request covers several companies, but the response comes back empty or cuts off partway through. Which companies should the team investigate next, and which ones still need a screening attempt?

The Forge qualification run exposed this problem in practice. The team moved from shared batches to per-company calls and retried some of those calls concurrently. This let the run keep accepted results and track which individual companies still needed review. The run recorded successes and failures, including token usage when available. The examples below use invented companies. [See how Forge connects a project record to its source](blog-weflow-07-context-in-a-real-workflow.html)

## Separate the source from the assessment

Discovery stores a source page and the company identity. Qualification uses a compact record of fields, such as products and business type, to ask whether the record fits a target product category. The structured model pass asks for one JSON object with a numeric fit score from 0 to 1, a buyer type if supported, and a short rationale. It rejects empty output and invalid scores. A failed call carries an error and no score.

The pipeline can attach the model assessment as an optional note. Its rule-based classification and follow-up checks still have their own evidence. Even a valid, high fit score is a screening opinion about the available information. Contact validation, purchase intent, and a downstream CRM action each require their own evidence. This is a case of grounding a classification in a previously collected record. Document chunk ranking is a separate retrieval path. [Compare with question answering over retrieved documents](blog-strata-05-context-to-generation.html)

## Replay the same three records

The old shared reply ends before its JSON closes. The parser cannot accept that reply for the three companies. The per-company calls below yield three different outcomes. The table shows operational states for the exercise. It uses sample model replies and makes no claim about screening accuracy or throughput.

| Invented record | One reply for the whole batch | Individual reply | What to persist |
| --- | --- | --- | --- |
| C01 lists compatible valves on its source page. | Truncated combined reply. | Valid fit score of `0.8`. | Save the assessment with C01’s source and move it to human review. |
| C02 lists only restaurant equipment on its source page. | Same truncated reply. | Valid fit score of `0.0`. | Save the model’s zero as an actual assessment of the observed record. |
| C03 has a short catalog excerpt. | Same truncated reply. | Empty response. | Save the failed attempt, leave the score unset, and keep C03 eligible for a targeted retry. |

The distinction between `0.0` and an unset value is easy to lose. Keeping it lets the next operator retry C03 without rerunning C01 and C02. Keep the link from the record to its source and the response status even when the score is valid. If the source itself lacks product categories, an additional retrieval step may help more than another call with the same record.

## Try a new failure before opening the answer

After a retry, C03 returns valid JSON with a high score. Its rationale names a product line that never appeared in the company’s source excerpt. C02 still has the valid zero score and a rationale that matches its catalog. Which record do you reopen, and what would you verify before writing either assessment to a shared sales report?

<details>
<summary>Check your reasoning</summary>
<p>Keep C02’s zero as a model assessment tied to the catalog used for the call. For C03, investigate the source claim before summarizing the score. Look for the named product in the exact source, or retrieve an independently attributable catalog page. If the claim remains unsupported, mark the grounding as unresolved and carry forward the source link and review status. Schema validation confirms the output can be parsed. The source has to support the rationale.</p>
</details>
