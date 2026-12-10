# Designing WeFlow-Harness v6.3.0: Fail-Closed SQL RBAC RAG, Symmetric Scope Ledgers, and AST Merge Gates

> **Scope guardrail:** Architectural foundation authored by Yingda Yu &amp; Spartina Technology contributors; Zhentong Ye contributed verification-harness engineering, collision-free diagram compilation, dual-OS CI, and the live 5-stage showcase under Apache-2.0.

WeFlow-Harness separates desktop communication adapters from core multi-agent orchestration so UI churn never corrupts permission checks, context ledgers, or retrieval visibility. Instead of trusting model instructions to skip restricted documents, the runtime pushes visibility predicates down into SQL before scoring ever executes.

<figure class="kunling-figure" id="weflow-harness-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-architecture.svg" alt="WeFlow-Harness v6.3.0 3-tier architecture separating zero-import Edge adapters, Hub Scope Matrix and LosslessContextLedger, 4-tier SQLite WAL+FTS5 RBAC, Hybrid RRF with provenance rank, RoleToolPruner over 34 MCP tools, AST merge gates, and the 5-stage browser parity lab" loading="lazy"></div>
<figcaption><strong>Figure 1 — WeFlow-Harness v6.3.0 Decoupled Multi-Agent &amp; Fail-Closed RBAC Architecture.</strong> Edge isolation, symmetric two-way scope checks, SQL pre-filter visibility, 34-tool MCP pruning, and the 5-stage browser parity lab. <a href="figures/weflow-harness-architecture.svg">Open full-size SVG →</a> · <a href="figures/weflow-harness-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Source Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Zero-Import Edge Adapters** | `weflow/edge_heartbeat.py` · `weflow/wechat/` | Typed envelopes + PEP 562 lazy import (`< 85 sys.modules`) | Desktop automation churn leaking into orchestrator startup state |
| **2** | **Symmetric Scope Matrix** | `weflow/power_context/` · `LosslessContextLedger` | Inbound AND outbound allowlist separating chat scopes | Private messages leaking into enterprise queries or replies |
| **3** | **4-Tier SQL RBAC Pre-Filter** | `weflow/rag/engine.py` (SQLite WAL + FTS5) | Injects `ALLOWED_DOMAINS_BY_ROLE` in `WHERE domain IN (...)` | Rank-shift existence leaks from post-retrieval RBAC filtering |
| **4** | **Hybrid RRF & Provenance** | `weflow/rag/engine.py` (`PROVENANCE_RANK`) | BM25 + dense RRF (`k=60`), monotonic overwrite, 0-token refuse | Lower-trust AI candidates overwriting verified `user_fact` rows |
| **5** | **RoleToolPruner & AST Gates** | `weflow/mcp_server.py` · `weflow/git_pool/` | `11 WEFLOW_PURE_READ_TOOLS` + cross-file AST validation | Write privilege escalation and broken multi-agent merges |
| **6** | **5-Stage Parity Lab** | `weflow_site/` (ES modules) | Static browser mirror of Scope, RBAC, Ledger, Pruner, Growth | Unverifiable claim slides replacing live executable contracts |

## Why Post-Filtered Retrieval & Flat Tool Lists Break

1. **Post-filtering vector results leaks existence through ranks:** When a naive RAG pipeline queries top-k chunks first and removes unauthorized roles afterward, a low-privilege caller observing empty answers or narrowed scores can probe whether hidden documents outranked public ones.
2. **Permissive agent instructions fail under indirect prompt injection:** Telling a prompt *"never forward private chats"* collapses whenever untrusted text in a tool payload flips dispatch intent.
3. **Exposing all 34 MCP write and shell tools confuses subagents:** Granting full write capabilities to read-only evaluators bloats tool context and causes out-of-scope edits across parallel git worktrees.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · FAIL-CLOSED BEFORE SCORING</p>
<p class="compare-title">SQLite <code>WHERE domain IN (...)</code> + monotonic <code>PROVENANCE_RANK</code></p>
<p>Visibility domains filter rows inside SQLite FTS5 before BM25 or cosine similarity runs, while <code>user_fact (3)</code> entries cannot be silently overwritten by <code>ai_candidate (1)</code> summaries.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · PROMPT-ONLY GUARDRAILS</p>
<p class="compare-title">Post-search result dropping + unconstrained 34-tool catalog</p>
<p>Dropping disallowed hits after top-k ranking wastes budget and leaks rank presence, while leaving file-write tools exposed to research roles turns any misparsed tool argument into a destructive mutation.</p>
</div>
</div>

## Architectural Contracts That Enforce Safety Deterministically

- **Four-Tier Role Visibility Matrix:** `ALLOWED_DOMAINS_BY_ROLE` maps `"client"`, `"welcoming"`, `"sales"`, and `"dev"` strictly to ordered domain tuples enforced inside parameterized SQL statements before hybrid RRF (`k=60`) merges lexical and dense ranks.
- **RoleToolPruner Projection:** For inspection-only agents, `RoleToolPruner` trims the 34-tool MCP catalog cleanly down to `11 WEFLOW_PURE_READ_TOOLS` prior to schema serialization so unsupported write operations are unreachable rather than rejected mid-turn.
- **0-Token Abstention & AST Merge Gate:** Candidate branches run deterministic build, test, and cross-file AST import checks before merging isolated worktrees, rejecting broken imports without burning LLM validation tokens.

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A <code>welcoming</code> role caller queries an index containing three matching chunks inside <code>private_company</code> with higher BM25 similarity than any public FAQ chunk, plus one lower-scoring chunk inside <code>welcoming_showcase</code>.</p>
<p><strong>Question:</strong> Under SQLite RBAC pre-filtering, do the <code>private_company</code> chunks ever enter BM25/Dense RRF candidate ranking or affect the returned <code>topK</code> window?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: SQL visibility precedes retrieval ranking</summary>
<p>No. Because <code>ALLOWED_DOMAINS_BY_ROLE["welcoming"]</code> permits only <code>("public_client", "welcoming_showcase")</code> inside the initial SQL <code>WHERE</code> clause, the <code>private_company</code> rows are excluded before tokenization scoring runs—eliminating both leakage and wasted <code>topK</code> slots.</p>
</details>

*Explore further:* [WeFlow-Harness Brief](projects/weflow-harness.html) · [Launch Live 5-Stage Browser Lab](https://1235357.github.io/weflow-harness/) · [Browse All 22 Blogs](blog.html)
