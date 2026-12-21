---
title: "From retrieved evidence to a routed model"
category: "Systems & Serving"
domain: "evidence-to-generation"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Retrieval
  - Grounding
  - Model Serving
---

# From retrieved evidence to a routed model

A user asks how long the 2025 product warranty lasts. The assistant replies "12 months," cites the **2024** policy, and the serving dashboard shows a healthy graphics card. Where do you debug first?

Start by inspecting the **evidence bundle sent into the prompt**. If the 2025 document never survived retrieval, swapping language models only rephrases missing context. If the 2025 excerpt did enter the prompt and the reply still drifted, freeze retrieval and fix generation verification.

## Isolate missing evidence from a bad answer {#1-visual-contrast-retrieval-vs-generation-faults}

Keeping the prompt handoff visible splits every wrong answer into one of two concrete fault zones:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">UPSTREAM RETRIEVAL FAULT</p>
<p class="compare-title">2025 policy missing from prompt</p>
<p>Only <code>W24</code> was retrieved. Skip generation and abstain rather than letting the model guess.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">DOWNSTREAM MODEL / GATEWAY FAULT</p>
<p class="compare-title">W25 entered prompt, output failed</p>
<p>Keep retrieved excerpts fixed. Show the verified excerpt on timeout or whenever a claim contradicts its citation.</p>
</div>
</div>

## Five failure paths you can replay locally {#2-five-branch-isolation-table-replay}

Using two public fixture policies (`W24`: 2024 = `12m`, `W25`: 2025 = `8m`), log **candidate IDs** returned by search separately from **selected evidence** passed to generation:

| Case | Candidates | Selected | Model Output | Safe Response |
| :--- | :--- | :--- | :--- | :--- |
| **1. Nominal** | Hybrid: `W24, W25` | `W25` | `8m` (`W25`) | Cited answer |
| **2. Missing year** | Hybrid: `W24` | None | Skip model | Abstain |
| **3. Embed timeout** | Lexical: `W25` | `W25` | `8m` (`W25`) | Cited answer (`lexical`) |
| **4. Gateway timeout** | Hybrid: `W25` | `W25` | Timeout | Show verified `W25` excerpt |
| **5. Contradiction** | Hybrid: `W25` | `W25` | `12m` (`W25`) | Withhold; show `W25` excerpt |

Run the five-branch gate in ten lines of Python to verify that missing years abstain before generation while timeouts and contradictions fall back to the verified excerpt:

```python
policies = {"W24": (2024, 12), "W25": (2025, 8)}

def replay(year, cands, embed_ok=True, model_out=None):
    mode = "hybrid" if embed_ok else "lexical"
    elig = [d for d in cands if policies[d][0] == year]
    if not elig: return mode, None, "abstain"
    src, exp = elig[0], policies[elig[0]][1]
    if model_out is None: return mode, src, f"timeout -> excerpt ({exp}m)"
    if model_out != (exp, src): return mode, src, f"unsupported -> excerpt ({exp}m)"
    return mode, src, f"answer: {exp}m"
```

## How Strata chooses a model {#3-applied-in-my-project}

In the **Forge + Local Strata Serving** integration built at Spartina Technology, caller access-control lists (ACLs), multilingual embeddings, and SQLite full-text search (FTS5) assemble citation-tagged excerpts before routing to `Strata 0.1.73` (`Qwen3.8-Flash-Next` `UD-Q5_K_XL`, observed via live December 11 host metadata; `W24`/`W25` and the replay snippet above are public teaching fixtures).

This boundary links the retrieval side—detailed in [WeFlow-Harness](projects/weflow-harness.html) and [Financial RAG](projects/financial-rag.html)—to the serving chapters covering [cutover verification](qwen-serving-cutover.html), [single-slot admission](blog-strata-04-request-admission.html), and [dated engine receipts](blog-strata-06-serving-identity.html#read-a-dated-engine-receipt).

## What if the right policy enters the prompt and the answer still flips? {#4-quick-unseen-self-check}

Lexical fallback returns `W25` ("coverage starts on invoice date"), yet the model cites `W25` and writes "starts on delivery." What do you fix first, and what stays frozen?

<details>
<summary>Check yourself</summary>
<p>Audit the claim-to-source verifier first: retrieval supplied <code>W25</code>, and generation contradicted it. Freeze the query, excerpt, citation ID, and schema while hardening claim verification so event mismatches fall back to the verified excerpt.</p>
</details>
