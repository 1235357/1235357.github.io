---
title: "From retrieved evidence to a routed model"
category: "Systems & Serving"
domain: "evidence-to-generation"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Retrieval
  - Grounding
  - Model Serving
---

# From retrieved evidence to a routed model

A customer asks how long the 2025 warranty lasts. The assistant says “12 months” and links to last year’s policy. Would you change the search query or the model?

Open the exact text the model received. In this fictional example, the policies are short enough to read in full.

- **W24** — The 2024 warranty covers 12 months from delivery.
- **W25** — The 2025 warranty covers 8 months from the invoice date.

Search might find both documents and still send just W24 to the model. That’s why I’d save two lists. Which documents did search find? Which ones actually made it into the prompt?

## Isolate missing evidence from a bad answer {#1-visual-contrast-retrieval-vs-generation-faults}

Look for W25 in the prompt first. Then follow the matching case below.

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">UPSTREAM RETRIEVAL FAULT</p>
<p class="compare-title">2025 policy missing from prompt</p>
<p>If search found W25, check the selection step. If search missed it, check the index and year filter.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">DOWNSTREAM MODEL / GATEWAY FAULT</p>
<p class="compare-title">W25 entered prompt, output failed</p>
<p>Keep retrieved excerpts fixed. Show the verified excerpt on timeout or whenever a claim contradicts its citation.</p>
</div>
</div>

## Five requests you can replay locally {#2-five-branch-isolation-table-replay}

Hybrid search combines keyword and embedding matches. If the embedding service times out, keyword search alone can still find W25. Compare rows 3 and 4. Both involve a timeout. Which one still gives the customer an answer from the model?

| Case | Candidates | Selected | Model Output | Safe Response |
| :--- | :--- | :--- | :--- | :--- |
| **1. Nominal** | Hybrid: `W24, W25` | `W25` | `8m` (`W25`) | Cited answer |
| **2. Missing year** | Hybrid: `W24` | None | Skip model | Abstain |
| **3. Embed timeout** | Lexical: `W25` | `W25` | `8m` (`W25`) | Cited answer (`lexical`) |
| **4. Gateway timeout** | Hybrid: `W25` | `W25` | Timeout | Show verified `W25` excerpt |
| **5. Contradiction** | Hybrid: `W25` | `W25` | `12m` (`W25`) | Withhold; show `W25` excerpt |

Try the five rows in Python. Each simulated reply includes the duration, the starting event and the citation.

```python
policies = {"W24": (2024, 12, "delivery"), "W25": (2025, 8, "invoice")}

def replay(candidates, reply, year=2025):
    selected = [key for key in candidates if policies[key][0] == year]
    if not selected:
        return "No policy for this year"
    key, = selected  # This example has one policy per year.
    _, months, event = policies[key]
    if reply is None:
        return f"Timeout. Show {key}"
    if reply != (months, event, key):
        return f"Unsupported claim. Show {key}"
    return f"{months} months from {event} ({key})"

correct = (8, "invoice", "W25")
print(replay(["W24", "W25"], correct))
print(replay(["W24"], None))
print(replay(["W25"], correct))  # Keyword search found W25.
print(replay(["W25"], None))
print(replay(["W25"], (12, "invoice", "W25")))
```

Rows 1 and 3 give the same answer because the same policy reached the model. Row 2 stops at selection. Rows 4 and 5 both point back to the original policy, but only row 4 calls for investigating a slow or unavailable model.

The code starts with search results and compares structured fields. To try it on free text, you’d first need to extract the duration, starting event and source from the answer.

## How Strata chooses a model {#3-applied-in-my-project}

In Spartina Technology’s Forge integration, the caller’s permissions restrict which excerpts the assistant can use. Multilingual embeddings and SQLite full-text search (FTS5) help find relevant text. The selected excerpts carry source IDs into the prompt. You can explore permissions in [WeFlow-Harness](projects/weflow-harness.html) and follow a citation to its page in [Financial RAG](projects/financial-rag.html).

After that handoff, [which worker received the prompt](qwen-serving-cutover.html)? [Did it get a slot in time](blog-strata-04-request-admission.html)? On December 11, the host reported Strata 0.1.73 and Qwen3.8-Flash-Next with UD-Q5_K_XL weights. [Chapter 6](blog-strata-06-serving-identity.html#read-a-dated-engine-receipt) explains how to read that record.

## What if the right policy enters the prompt and the answer still flips? {#4-quick-unseen-self-check}

Change the last reply to `(8, "delivery", "W25")`. The duration and citation are both right. Should this answer pass?

<details>
<summary>Check yourself</summary>
<p>No. The customer could receive the product days after the invoice. Changing the starting event changes when coverage ends. Keep W25 in the prompt and check that the validator catches the wrong event. A validator that compares only the duration and source would miss it.</p>

</details>
