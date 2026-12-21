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

A user asks for 2025 warranty length. The assistant answers "12 months," cites the **2024** policy, and shows a green GPU health check. Where do you debug first?

Inspect the **evidence bundle sent into the prompt**. If 2025 never cleared retrieval, swapping models only rephrases missing context; if 2025 entered the prompt yet the answer drifted, freeze retrieval and fix generation verification.

## 1. Visual Contrast: Retrieval vs. Generation Faults

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">UPSTREAM RETRIEVAL FAULT</p>
<p class="compare-title">2025 policy missing from prompt</p>
<p>Only <code>W24</code> was retrieved. Skip generation and abstain rather than letting the LLM guess.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">DOWNSTREAM MODEL / GATEWAY FAULT</p>
<p class="compare-title">W25 entered prompt, output failed</p>
<p>Keep retrieved excerpts fixed. Show the verified excerpt on timeout or whenever a claim contradicts its citation.</p>
</div>
</div>

## 2. Five-Branch Isolation Table & Replay

Using two fixture policies (`W24`: 2024 = `12m`, `W25`: 2025 = `8m`), log **candidate IDs** separately from **selected evidence**:

| Case | Candidates | Selected | Model Output | Safe Response |
| :--- | :--- | :--- | :--- | :--- |
| **1. Nominal** | Hybrid: `W24, W25` | `W25` | `8m` (`W25`) | Cited answer |
| **2. Missing year** | Hybrid: `W24` | None | Skip LLM | Abstain |
| **3. Embed timeout** | Lexical: `W25` | `W25` | `8m` (`W25`) | Cited answer (`lexical`) |
| **4. Gateway timeout** | Hybrid: `W25` | `W25` | Timeout | Show verified `W25` excerpt |
| **5. Contradiction** | Hybrid: `W25` | `W25` | `12m` (`W25`) | Withhold; show `W25` excerpt |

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

In **Forge + Local Strata Serving**, caller domain ACLs, multilingual embeddings, and SQLite FTS5 assemble citation-tagged excerpts before routing to `Strata 0.1.73` (`Qwen3.8-Flash-Next` `UD-Q5_K_XL`). See [Ch. 03 · Cutover](qwen-serving-cutover.html), [Ch. 04 · Admission](blog-strata-04-request-admission.html), [Ch. 06 · Dated Receipt](blog-strata-06-serving-identity.html#read-a-dated-engine-receipt), [WeFlow Brief](projects/weflow-harness.html), and [Financial RAG](projects/financial-rag.html).

*Scope & attribution:* Joint serving integration at Spartina Technology; Dec 11 engine metadata is a live host readback, while `W24`/`W25` and the replay code are public teaching fixtures.

## Check yourself {#4-quick-unseen-self-check}

Lexical fallback returns `W25` ("coverage starts on invoice date"), yet the model cites `W25` and writes "starts on delivery." What do you fix first, and what stays frozen?

<details>
<summary>Check yourself</summary>
<p>Audit the claim-to-source verifier first: retrieval supplied <code>W25</code>, and generation contradicted it. Freeze the query, excerpt, citation ID, and schema while hardening claim verification so event mismatches fall back to the verified excerpt.</p>
</details>
