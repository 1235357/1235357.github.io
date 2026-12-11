---
title: "WeFlow-Harness Ch. 02 — Pre-Scoring 4-Tier SQL RBAC & 4-Scope Lossless Context Ledger"
category: "Agents & MCP"
domain: "rbac-rag-and-context-ledger"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - SQL RBAC
  - Hybrid RRF
  - Lossless Context Ledger
  - Provenance Rank
---

# WeFlow-Harness Ch. 02 — Pre-Scoring 4-Tier SQL RBAC & 4-Scope Lossless Context Ledger

> **Interactive workbench:** Test the 4-tier SQL pre-filter versus post-filter existence-leak trace live in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).

Start with a real multi-tenant retrieval bug that looks completely harmless in unit tests—until a low-privilege caller asks one clever question.

Suppose your enterprise assistant indexes `5,562` chunks spanning public product sheets (`public_client`), onboarding guides (`welcoming_showcase`), internal pricing sheets (`private_company`), and engineering runbooks (`internal_dev`). A common shortcut is **post-filtering**: run BM25 + dense `bge-m3` cosine similarity across all `5,562` chunks, take `top_k = 5`, and then discard any chunk whose `domain` does not match the caller's role (`client` or `welcoming`).

Post-filtering fails in two concrete ways:
1. **Top-K starvation & existence leakage:** If 4 of the top-5 semantic hits belong to `private_company` pricing docs and get stripped afterward, the `client` caller receives only 1 chunk (or an empty `0`-chunk refusal!)—telling an attentive user that hidden high-scoring internal documents exist on that topic while starving them of legitimate `public_client` answers ranked `#6`–`#10`.
2. **Silent provenance overwrite:** When an agent summarizes a long conversation and writes its own AI-generated guess back into the same memory table as human-confirmed facts, a hallucinated draft can overwrite verified operational rules across sessions.

In **WeFlow-Harness (`v6.5.0`)**, we eliminated both failure classes by moving authorization **inside SQLite WAL + FTS5 before any score is computed** and separating session memory into a **4-scope Lossless Context Ledger** with monotonic provenance locks.

---

## 1. Pre-Filter SQL RBAC Before BM25 + Dense `bge-m3` RRF (`k = 60`)

Read **Figure 1** to compare what happens when `role = "welcoming"` queries `"pricing policy"` under post-filtering versus WeFlow's pre-scoring SQL gate:

<figure class="kunling-figure" id="weflow-rbac-prefilter-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-prefilter-vs-postfilter.svg" alt="Comparison of insecure post-filter RAG leaking existence via top-K truncation versus WeFlow-Harness pre-scoring 4-tier SQLite WAL and FTS5 RBAC WHERE domain IN filter applied strictly before BM25 and bge-m3 Reciprocal Rank Fusion" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Pre-Scoring 4-Tier SQL RBAC vs. Post-Filter Top-K Truncation.</strong> Injecting <code>WHERE domain IN (...)</code> before FTS5 BM25 and dense cosine scoring guarantees unauthorized chunks never enter the candidate pool or distort rank normalization. <a href="figures/weflow-rbac-prefilter-vs-postfilter.svg">Open full-size SVG →</a> · <a href="figures/weflow-rbac-prefilter-vs-postfilter.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONTRACT · AUTHORIZATION</span><strong class="def-term">Pre-Scoring Domain Boundary + Monotonic Provenance</strong></div>
  <div class="def-body">Every retrieval query compiles an immutable SQL domain tuple from <code>ALLOWED_DOMAINS_BY_ROLE</code> before any lexical or vector dot product executes. Writes into long-term memory enforce <code>PROVENANCE_RANK</code> (<code>ai_candidate: 1 &lt; verified_system: 2 &lt; user_fact: 3</code>) so an AI draft can never overwrite a human-confirmed fact.</div>
</div>

### Exact Role-to-Domain Matrix & Worked RRF Score

| Caller Role | Admitted SQL `WHERE domain IN (...)` Tuple | Blocked Domains | `top_k = 5` Result Behavior |
| :--- | :--- | :--- | :--- |
| **`client`** | `("public_client",)` | `welcoming_showcase`, `private_company`, `internal_dev` | Ranks strictly among public docs; zero private starvation |
| **`welcoming`** | `("public_client", "welcoming_showcase")` | `private_company`, `internal_dev` | Admits onboarding + public docs; pricing & dev runbooks invisible |
| **`sales`** | `("public_client", "welcoming_showcase", "private_company")` | `internal_dev` | Full commercial scope; infrastructure secrets stay excluded |
| **`dev` / `owner`** | All 4 domains | None | Full diagnostic + engineering runbook visibility |

Once SQLite narrows the corpus to the caller's authorized slice, hybrid fusion combines lexical FTS5 rank $r_{\text{bm25}}(d)$ and dense `bge-m3` rank $r_{\text{dense}}(d)$ via Reciprocal Rank Fusion ($k = 60$):
$$\mathrm{RRF}(d) = \frac{1}{60 + r_{\text{bm25}}(d)} + \frac{1}{60 + r_{\text{dense}}(d)}$$
If the top fused candidate still falls below the calibrated abstention floor, the engine returns a **0-token abstention receipt** without invoking the LLM.

---

## 2. Four-Scope Lossless Context Ledger: Stopping Multi-Session Context Rot

Long-running multi-agent ops hit a second failure wall: a single `47 MB` conversation history (`604` messages, `891` tool calls, `1,174` observations across `14` sessions) overflows prompt windows, yet naive rolling-window truncation erases yesterday's decisions, while mixing private chat and enterprise workspace memories creates cross-scope leakage.

**Figure 2** shows how WeFlow-Harness organizes durable state across **four isolated scopes** (`private_dm`, `enterprise_group`, `workspace_task`, `system_audit`) backed by append-only SQLite WAL ledgers and daily JSONL archives:

<figure class="kunling-figure" id="weflow-lossless-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-lossless-context-ledger.svg" alt="WeFlow-Harness 4-scope Lossless Context Ledger showing symmetric two-way scope matrix isolating private and enterprise sessions, append-only raw turn and observation tables in SQLite WAL, hierarchical compaction summaries with intact parent pointers, and monotonic PROVENANCE_RANK write guard" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Four-Scope Lossless Context Ledger &amp; Symmetric Privacy Matrix.</strong> Raw turns and observations stay immutable in SQLite WAL; compaction summaries link back to exact turn IDs so operators can audit or replay any decision without losing source history. <a href="figures/weflow-lossless-context-ledger.svg">Open full-size SVG →</a> · <a href="figures/weflow-lossless-context-ledger.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

1. **Symmetric two-way isolation:** `is_private_scope` runs on *both* inbound retrieval and outbound memory writes—private DM turns cannot bleed into enterprise task retrieval, and enterprise summaries never write back into personal context.
2. **Append-only raw turns + linked compaction:** Summarizing turns `1..80` writes a compact summary node pointing to `[turn_1..turn_80]` instead of deleting raw rows. When a later task needs exact tool output from turn `47`, the ledger hydrates the original bytes deterministically.
3. **Monotonic overwrite lock:** A background summary (`ai_candidate = 1`) proposing `"deployment port = 8000"` is rejected automatically if a human already stored `user_fact = 3` (`"staging port = 3200"`).

---

## 3. Honest Boundary & Unseen Diagnostic Self-Check (`学习观`)

**Honest boundary:** SQLite WAL + FTS5 pre-filtering enforces exact domain isolation for structured metadata tags, but it cannot detect an administrator who accidentally uploads a confidential PDF into the `public_client` folder. Ingestion-time document classification and human review remain necessary upstream gates.

> **Unseen transfer check:** A teammate replaces WeFlow's `WHERE domain IN (...)` clause with an in-memory Python list comprehension `[doc for doc in vector_db.search(query, k=10) if doc.domain in allowed]` to "keep the vector index schema simpler."
> 1. What happens when a `client` user searches for `"API rate limits"` and the top 10 global vector hits are all from `internal_dev` runbooks?
> 2. Suppose an automated overnight summarizer (`provenance = "ai_candidate"`) tries to update a key currently marked `provenance = "verified_system"`. Should the write succeed or fail?
>
> *Check yourself:* (1) Post-filtering strips all 10 hits and returns `0` results even if `public_client` holds an exact rate-limit FAQ at global rank `#12`, both starving the user and leaking that internal docs matched the query. (2) Fail closed (`1 < 2`): `PROVENANCE_RANK` is strictly monotonic, so `ai_candidate` cannot overwrite `verified_system` or `user_fact`.
