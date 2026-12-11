# Designing WeFlow-Harness v6.5.0: Fail-Closed SQL RBAC RAG, Lossless Context Ledgers, and Production Ops Hardening

> **Scope guardrail:** Architectural foundation authored by Yingda Yu &amp; Spartina Technology contributors; Zhentong Ye contributed verification-harness engineering, collision-free diagram compilation, dual-OS CI, and the live 5-stage showcase under Apache-2.0.

When teams connect a multi-agent runtime to workplace messaging channels and internal knowledge bases, most prototypes rely on two fragile assumptions: they fetch `top-k` vector chunks globally and filter restricted documents *after* retrieval, and they pass all available tools into every subagent prompt while asking the model politely not to run destructive writes. Both shortcuts fail under real adversarial or multi-role traffic.

**WeFlow-Harness (`v6.3.0` runnable Python runtime · `v6.4.0`–`v6.5.0` production ops hardening)** enforces multi-tenant isolation deterministically in code rather than prompts: desktop communication adapters stay isolated behind zero-import envelopes, visibility domains filter rows *inside* SQLite before BM25 or dense scoring runs, lower-trust AI summaries cannot overwrite verified human facts, read-only subagents receive a pruned 11-tool schema projected down from the full 34-tool MCP server, and `v6.5.0` production ops guards prevent branch drift, mid-build UI clobbers, and dual-timer double sends across dual-OS CI.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · RETRIEVAL SECURITY</span><strong class="def-term">Pre-Scoring SQL RBAC vs. Post-Retrieval Filtering</strong></div>
  <div class="def-body">Post-filtering searches the full index for <code>top-k</code> hits and drops unauthorized chunks afterward—wasting candidate slots and leaking restricted document existence through empty windows. Pre-scoring RBAC injects <code>WHERE domain IN (...)</code> before BM25 or cosine similarity ever executes.</div>
</div>

<figure class="kunling-figure" id="weflow-harness-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-architecture.svg" alt="WeFlow-Harness v6.3.0 3-tier architecture separating zero-import Edge adapters, Hub Scope Matrix and LosslessContextLedger, 4-tier SQLite WAL+FTS5 RBAC, Hybrid RRF with provenance rank, RoleToolPruner over 34 MCP tools, AST merge gates, and the 5-stage browser parity lab" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — WeFlow-Harness v6.3.0 Decoupled Multi-Agent &amp; Fail-Closed RBAC Architecture.</strong> Edge isolation, symmetric two-way scope checks, SQL pre-filter visibility, 34-to-11 MCP tool pruning, and the 5-stage browser parity lab. <a href="figures/weflow-harness-architecture.svg">Open full-size SVG →</a> · <a href="figures/weflow-harness-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Source Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Zero-Import Edge Adapters** | `weflow/edge_heartbeat.py` · `weflow/wechat/` | Typed envelopes + PEP 562 lazy import (`< 85 sys.modules`) | Desktop UI automation churn leaking into orchestrator startup |
| **2** | **Symmetric Scope Matrix** | `weflow/power_context/` · `LosslessContextLedger` | Inbound AND outbound allowlist separating chat scopes | Private chat context leaking into enterprise queries or replies |
| **3** | **4-Tier SQL RBAC Pre-Filter** | `weflow/rag/engine.py` (SQLite WAL + FTS5) | Parameterized `WHERE domain IN (...)` applied pre-ranking | Rank-shift existence leaks and starved `top-k` candidate budgets |
| **4** | **Hybrid RRF & Provenance Lock** | `weflow/rag/engine.py` (`PROVENANCE_RANK`) | BM25 + dense RRF (`k=60`), monotonic rank `3 > 2 > 1` | Unverified `ai_candidate` drafts overwriting `user_fact` rows |
| **5** | **RoleToolPruner & AST Gates** | `weflow/mcp_server.py` · `weflow/git_pool/` | Projects `34` MCP tools to `11` pure-read tools + AST check | Write privilege escalation and broken cross-file worktree merges |
| **6** | **5-Stage Parity Browser Lab** | `weflow_site/` (ES modules) | Static browser mirror of Scope, RBAC, Ledger, Pruner, Growth | Static architecture slides drifting out of sync with Python tests |

### Read the Architecture Diagram First (`[01] → [06]`)

Before diving into SQL predicates, trace the six numbered badges across Figure 1 from top-left to bottom-right:

1. **`[01]` Edge Isolation (`shape=cloud`)**: External desktop messaging adapters communicate solely via serialized event envelopes; lazy PEP 562 module boundaries keep cold startup below `85` loaded Python modules.
2. **`[02]` Scope Matrix & `LosslessContextLedger`**: Every inbound message and outbound reply passes a symmetric two-way allowlist before recording an immutable replay entry—unscoped channels drop immediately to the red fail-closed sink.
3. **`[03]` 4-Tier SQLite WAL + FTS5 RBAC (`cylinder3`)**: Caller role strings expand into parameterized `WHERE domain IN (...)` tuples *before* lexical or vector scoring touches a single row.
4. **`[04]` Hybrid RRF Scorer (`manualInput`)**: Permitted rows merge FTS5 BM25 and dense cosine rankings via Reciprocal Rank Fusion (`k = 60`) while honoring `PROVENANCE_RANK` (`3 > 2 > 1`).
5. **`[05]` `RoleToolPruner` (`trapezoid`) + AST Guard**: Non-developer roles receive strictly `11` pure-read MCP schemas out of `34`, and candidate `git_pool` branches pass `ast.parse` symbol checks prior to merge.
6. **`[06]` 5-Stage Browser Parity Lab**: The bottom swimlane mirrors every Python security invariant inside zero-dependency browser ES modules for interactive inspection.

## Why Post-Filtered RAG and Flat Tool Schemas Leak Data

Imagine an index with `topK = 3` where a low-privilege `welcoming` bot asks *"What is the Q4 enterprise pricing floor?"*. Suppose three confidential documents in `private_company` match those exact keywords with high BM25 scores (`14.2`, `13.8`, `12.9`), while one public FAQ in `welcoming_showcase` matches `"pricing"` with score `6.4`.

1. **In a post-filtered pipeline**, the retriever fetches the global top-3 (`[14.2, 13.8, 12.9]`), strips all three because `private_company` is forbidden, and returns **0 results**—even though a valid public FAQ existed at rank 4! Worse, comparing empty vs. non-empty queries lets an attacker infer which confidential topics exist in the private tier.
2. **In WeFlow-Harness**, SQLite excludes `private_company` inside the `WHERE` predicate before ranking starts, so the public FAQ surfaces cleanly at rank 1 with zero existence side channels.

<div class="math-formula"><code>RRF<sub>role</sub>(q, d) = &Sigma;<sub>m &isin; {BM25, Dense}</sub> [ 1 / (60 + rank<sub>m</sub>(d | D<sub>role</sub>)) ] &nbsp;&nbsp;where&nbsp;&nbsp; D<sub>role</sub> = { d &isin; D : domain(d) &isin; Allow(role) }</code></div>

<figure class="kunling-figure" id="weflow-rbac-query-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-query-trace.svg" alt="Execution trace for a welcoming role query showing SQL WHERE domain pre-filtering dropping 3 private_company rows before FTS5 BM25 and Dense RRF scoring, followed by RoleToolPruner projecting 34 MCP tools down to 11 pure-read tools" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Pre-Scoring SQL RBAC &amp; <code>RoleToolPruner</code> Funnel.</strong> Tracing <code>role='welcoming'</code> from parameterized SQL domain filtering to 34-to-11 MCP schema projection and 0-token AST merge verification. <a href="figures/weflow-rbac-query-trace.svg">Open full-size SVG →</a> · <a href="figures/weflow-rbac-query-trace.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · FAIL-CLOSED BEFORE SCORING</p>
    <p class="compare-title">SQLite <code>WHERE domain IN (...)</code> + monotonic <code>PROVENANCE_RANK</code> + 34-to-11 pruning</p>
    <p>Visibility domains filter rows inside SQLite FTS5 before BM25 or cosine similarity runs, <code>user_fact (3)</code> entries cannot be overwritten by <code>ai_candidate (1)</code> summaries, and read-only agents never see mutating tool schemas.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · PROMPT-ONLY GUARDRAILS</p>
    <p class="compare-title">Post-search result dropping + unconstrained 34-tool catalog</p>
    <p>Dropping disallowed hits after top-k ranking starves public recall and leaks rank presence, while exposing file-write tools to research roles turns any misparsed tool argument into a destructive mutation.</p>
  </div>
</div>

## Four Deterministic Safety Mechanisms Under the Hood

<ol class="process">
  <li><strong>1. Symmetric Two-Way Scope Matrix</strong><span>Every chat route must opt in on <em>both</em> inbound ingestion and outbound dispatch; an untrusted group message cannot read enterprise memory or trigger cross-channel forwards.</span></li>
  <li><strong>2. Four-Tier Monotonic Role Hierarchy</strong><span><code>client (1 domain) &sub; welcoming (2) &sub; sales (3) &sub; dev (4)</code> maps strictly to parameterized SQL tuples; unknown or missing role strings fail closed to zero rows.</span></li>
  <li><strong>3. Monotonic Provenance Overwrite Guard</strong><span>Memory writes carry <code>PROVENANCE_RANK</code> (<code>ai_candidate=1</code>, <code>verified_system=2</code>, <code>user_fact=3</code>). Upserts succeed only when <code>incoming_rank &ge; existing_rank</code>.</span></li>
  <li><strong>4. RoleToolPruner &amp; 0-Token AST Merge Gate</strong><span>Read-only roles receive strictly <code>11 WEFLOW_PURE_READ_TOOLS</code> out of <code>34</code>, and parallel worktree diffs must pass Python <code>ast.parse</code> cross-file symbol checks before merge.</span></li>
</ol>

## Runnable Python Reference: Pre-Scoring SQLite FTS5 RBAC & Provenance Lock

Save and run this zero-dependency Python 3 script (`python weflow_rbac_demo.py`) to verify pre-scoring SQLite FTS5 filtering, provenance overwrite protection, and MCP tool pruning locally:

```python
from __future__ import annotations
import sqlite3

PROVENANCE_RANK = {"ai_candidate": 1, "verified_system": 2, "user_fact": 3}
ALLOWED_DOMAINS_BY_ROLE: dict[str, tuple[str, ...]] = {
    "client": ("public_client",),
    "welcoming": ("public_client", "welcoming_showcase"),
    "sales": ("public_client", "welcoming_showcase", "private_company"),
    "dev": ("public_client", "welcoming_showcase", "private_company", "internal_dev"),
}
ALL_34_MCP_TOOLS = [f"read_tool_{i}" for i in range(1, 12)] + [f"write_tool_{i}" for i in range(1, 24)]
PURE_READ_SET = frozenset(ALL_34_MCP_TOOLS[:11])

class FailClosedRbacStore:
    def __init__(self) -> None:
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("CREATE TABLE docs (key TEXT PRIMARY KEY, domain TEXT, prov TEXT, body TEXT)")
        self.conn.execute("CREATE VIRTUAL TABLE docs_fts USING fts5(key UNINDEXED, domain UNINDEXED, body)")

    def upsert(self, key: str, domain: str, prov: str, body: str) -> str:
        cur = self.conn.execute("SELECT prov FROM docs WHERE key = ?", (key,)).fetchone()
        if cur and PROVENANCE_RANK[prov] < PROVENANCE_RANK[cur[0]]:
            return f"BLOCKED_OVERWRITE ({prov} < {cur[0]})"
        self.conn.execute("INSERT OR REPLACE INTO docs VALUES (?, ?, ?, ?)", (key, domain, prov, body))
        self.conn.execute("DELETE FROM docs_fts WHERE key = ?", (key,))
        self.conn.execute("INSERT INTO docs_fts VALUES (?, ?, ?)", (key, domain, body))
        return "COMMITTED"

    def search_scoped(self, role: str, query: str, top_k: int = 3) -> list[tuple[str, str, str]]:
        domains = ALLOWED_DOMAINS_BY_ROLE.get(role, ())
        if not domains:
            return []  # Unknown role fails closed immediately
        placeholders = ",".join("?" for _ in domains)
        sql = (
            f"SELECT key, domain, body FROM docs_fts "
            f"WHERE docs_fts MATCH ? AND domain IN ({placeholders}) "
            f"ORDER BY bm25(docs_fts) LIMIT ?"
        )
        return self.conn.execute(sql, (query, *domains, top_k)).fetchall()

def prune_tools_for_role(role: str) -> list[str]:
    return ALL_34_MCP_TOOLS if role == "dev" else [t for t in ALL_34_MCP_TOOLS if t in PURE_READ_SET]

if __name__ == "__main__":
    store = FailClosedRbacStore()
    store.upsert("k_priv_1", "private_company", "user_fact", "Enterprise pricing floor internal discount margin 42%")
    store.upsert("k_priv_2", "private_company", "user_fact", "Enterprise pricing floor executive approval matrix")
    store.upsert("k_pub_1", "welcoming_showcase", "user_fact", "Public starter tier pricing starts at transparent list rate")
    print("Overwrite attempt:", store.upsert("k_pub_1", "welcoming_showcase", "ai_candidate", "Hallucinated free tier"))
    print("Welcoming hits:", store.search_scoped("welcoming", "pricing", top_k=2))
    print("Pruned tool count (welcoming vs dev):", len(prune_tools_for_role("welcoming")), "vs", len(prune_tools_for_role("dev")))
```

Executing the script produces the exact fail-closed invariants:

```text
Overwrite attempt: BLOCKED_OVERWRITE (ai_candidate < user_fact)
Welcoming hits: [('k_pub_1', 'welcoming_showcase', 'Public starter tier pricing starts at transparent list rate')]
Pruned tool count (welcoming vs dev): 11 vs 34
```

<div class="hchart" role="img" aria-label="WeFlow-Harness role visibility and tool surface isolation">
  <p class="hchart-title">ISOLATION SURFACE · PERMITTED DOMAINS &amp; EXPOSED MCP TOOLS BY ROLE</p>
  <div class="hchart-row"><span class="hchart-label">Client / Welcoming Read-Only MCP Surface</span><div class="hchart-track"><span class="hchart-fill" style="--w:32.4%"></span></div><strong class="hchart-val">11 / 34 tools</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Dev Full Worktree &amp; AST Merge MCP Surface</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">34 / 34 tools</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Cold Edge Adapter Import Budget (&lt;85 Cap)</span><div class="hchart-track"><span class="hchart-fill" style="--w:48%"></span></div><strong class="hchart-val">&lt; 85 modules</strong></div>
</div>

## Role Visibility & 0-Token Merge Gate Matrix

To audit multi-role isolation quickly, compare what each of the four roles can query and invoke before any LLM token is spent:

| Caller Role | Permitted SQLite FTS5 Domains | Exposed MCP Tools | Max Overwrite Rank | Worktree Merge Authority |
| :--- | :--- | :--- | :--- | :--- |
| **`client`** | `public_client` (`1` domain) | `11` pure-read tools | Read-only (`0`) | None (unprivileged external caller) |
| **`welcoming`** | `public_client`, `welcoming_showcase` (`2`) | `11` pure-read tools | `ai_candidate (1)` | None (onboarding &amp; FAQ assistant) |
| **`sales`** | `+ private_company` (`3` domains) | `11` pure-read tools | `verified_system (2)` | Proposal draft only; zero git merge |
| **`dev`** | `+ internal_dev` (all `4` domains) | All `34` MCP tools | `user_fact (3)` | Gated by 0-token `ast.parse` + unit tests |

### How the 0-Token Cross-File AST Gate Catches Broken Multi-Agent Merges

When two background coding agents modify separate files in isolated git worktrees—for example, Agent A renames `resolve_scope(chat_id)` to `resolve_chat_scope(chat_id, direction)` in `power_context/scope.py` while Agent B still imports `resolve_scope` in `mcp_server.py`—a naive line-based `git merge` succeeds with **zero merge conflicts**! WeFlow-Harness parses the candidate merged tree with Python's stdlib `ast` module, verifies every `ImportFrom` symbol against exported module definitions, and aborts broken merges before spending a single reviewer LLM token.

<details class="audit-drawer">
  <summary>Implementation Provenance &amp; 5-Stage Browser Parity Lab</summary>
  <div class="audit-drawer-body">
    <p><strong>Open-source verification parity:</strong> Released under Apache-2.0 with dual-OS GitHub Actions CI (<code>ubuntu-latest</code> and <code>windows-latest</code>). Every gate vector in the zero-dependency ES module lab (<code>weflow_site/</code> Stages 1–5: Scope, RBAC, Ledger, Pruner, Growth) mirrors the Python assertion suite deterministically.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>A <code>welcoming</code> role caller queries an index containing three matching chunks inside <code>private_company</code> with higher BM25 similarity than any public FAQ chunk, plus one lower-scoring chunk inside <code>welcoming_showcase</code>.</p>
  <p><strong>Question:</strong> Under SQLite RBAC pre-filtering, do the <code>private_company</code> chunks ever enter BM25/Dense RRF candidate ranking or consume any slot in the returned <code>topK</code> window?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: SQL visibility precedes retrieval ranking</summary>
  <p>No. Because <code>ALLOWED_DOMAINS_BY_ROLE["welcoming"]</code> permits only <code>("public_client", "welcoming_showcase")</code> inside the initial SQL <code>WHERE</code> clause, the <code>private_company</code> rows are excluded before scoring runs—eliminating both existence side-channel leaks and wasted <code>topK</code> slots.</p>
</details>

## Production Operations Hardening (`v6.5.0`) & Lossless Context Ledger

Even when core Python modules pass unit tests, real 24/7 multi-agent deployments break at operational seams: diverged branches re-introduce deleted config, in-place frontend rebuilds return `404` for hashed chunks, private 1-on-1 chats leak into automated self-improvement loops, and overlapping cron/systemd timers double-send outbound messages. `WeFlow-Harness v6.5.0` codifies four deterministic ops invariants verified under 0-token dual-OS CI (`ubuntu-latest` + `windows-latest`):

<figure class="kunling-figure" id="weflow-harness-v650-ops-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-v650-ops.svg" alt="WeFlow-Harness v6.5.0 production operational boundaries covering single-main archive tags, declarative forge.project_pack.v1 manifests, zero-clobber .next-staging atomic swaps, null != 0 truthfulness, and dual-timer double-send prevention" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — WeFlow-Harness v6.5.0 Single-<code>main</code> Unification &amp; Production Ops Hardening.</strong> Separating canonical Git topology, declarative project packs, atomic UI staging swaps, and single-authority timer locks. <a href="figures/weflow-harness-v650-ops.svg">Open full-size SVG →</a> · <a href="figures/weflow-harness-v650-ops.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<figure class="kunling-figure" id="weflow-harness-context-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-context-ledger.svg" alt="WeFlow-Harness 4-scope LosslessContextLedger preserving verbatim SQLite WAL turns, 16-hex KV prefix stability, and SQL BEFORE INSERT privacy fencing blocking private DMs from RSI" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4 — 4-Scope <code>LosslessContextLedger</code> &amp; Privacy-Fenced RSI Boundary.</strong> Verbatim SQLite WAL turns keep prompt prefixes cache-stable while a SQLite trigger forces <code>rsi_eligible=0</code> on every private DM. <a href="figures/weflow-harness-context-ledger.svg">Open full-size SVG →</a> · <a href="figures/weflow-harness-context-ledger.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Production Seam | Failure Without Guard | `v6.5.0` Deterministic Guard | Offline Verification Signal |
| :--- | :--- | :--- | :--- |
| **Monorepo Git Topology** | Diverged release forks and unanchored `.gitignore` rules silently swallow nested package directories. | Immutable `archive/<subsys>-pre-unify-YYYYMMDD` tags, `--allow-unrelated-histories --no-ff` merges, and root-anchored `.gitignore` verified via `git check-ignore -v`. | Clean `git status` + zero untracked cache artifacts on fresh clone |
| **Core vs. Vertical Logic** | Customer-specific modules bloat core packages and break multi-tenant isolation. | `8` immutable Option-B kernel primitives + declarative `forge.project_pack.v1` JSON manifests + `when(ctx)` dynamic MCP tool filtering (`<= 12` core tools). | Static AST + schema validation rejects path traversal and duplicate `pack_id` |
| **Live Console Deploys &amp; UX** | Rebuilding Next.js in-place over `.next/` breaks active tabs; missing APIs silently render `0`. | Build into `.next-staging` off-line, swap atomically with `.next-prev` rollback, serialize outages strictly as JSON `null` (`null != 0`), and reset embed chrome via `?embed=0`. | `BUILD_ID` check + `null` preservation unit assertions |
| **Scheduled Side Effects** | Legacy cron and unified scheduler fire together, double-sending external emails on timeouts. | Mask legacy timers first, enforce `UNIQUE(project_id, business_date, workflow_version)` + `BEGIN IMMEDIATE` quota locks + read-only `UNKNOWN` status reconciliation + env-only `dry_run=True` defaults. | `pytest -q tests` (`125+` tests) + `7/7` Node parity tests across Ubuntu &amp; Windows |

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Push RBAC Down Into SQL</strong><p>Filter <code>ALLOWED_DOMAINS_BY_ROLE</code> before BM25/cosine ranking so restricted chunks never starve public <code>top-k</code> recall.</p></div>
    <div class="summary-item"><strong>2. Enforce Monotonic Provenance</strong><p>Rank facts (<code>user_fact=3 &gt; verified=2 &gt; ai_candidate=1</code>) so generative summaries cannot overwrite human truth.</p></div>
    <div class="summary-item"><strong>3. Prune Schemas Before Inference</strong><p>Project <code>34</code> MCP tools down to <code>11</code> pure-read tools for non-dev roles and gate merges on 0-token AST checks.</p></div>
  </div>
</aside>

*Explore further:* [WeFlow-Harness Brief](projects/weflow-harness.html) · [Launch Live 5-Stage Browser Lab](https://1235357.github.io/weflow-harness/) · [Browse All 22 Blogs](blog.html)
