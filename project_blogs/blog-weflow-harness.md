# When a public question disappears from a shared search index

<span id="designing-weflow-harness-v650-fail-closed-sql-rbac-rag-lossless-context-ledgers-and-production-ops-hardening"></span>

Put a public starter-plan FAQ and a few internal pricing notes into the same search index. Now ask the onboarding assistant about pricing. The FAQ matches, but the assistant says it found nothing. In the small example below, the ranking is working as configured: the private notes fill the result window first. Removing them at the end leaves the assistant with nothing to read.

**Try it yourself.** In the [WeFlow browser lab](https://1235357.github.io/weflow-harness/), open the RBAC stage and compare results for an onboarding assistant and a developer. RBAC means role-based access control. Here it answers one practical question: which groups of documents may this caller search?

Follow the pricing question through the system. If search returns the FAQ, what stops a generated summary from overwriting it? If the assistant can read the FAQ, what tools should it see? WeFlow checks these decisions separately.

Yingda Yu and Spartina Technology contributors built the architectural foundation. My contributions included the verification harness, diagram compilation, Windows and Ubuntu CI, and the five-stage browser showcase.

<figure class="kunling-figure" id="weflow-harness-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-architecture.svg" alt="WeFlow-Harness v6.3.0 3-tier architecture separating zero-import Edge adapters, Hub Scope Matrix and LosslessContextLedger, 4-tier SQLite WAL+FTS5 RBAC, Hybrid RRF with provenance rank, RoleToolPruner over 34 MCP tools, AST merge gates, and the 5-stage browser parity lab" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — WeFlow-Harness v6.3.0 Decoupled Multi-Agent &amp; Fail-Closed RBAC Architecture.</strong> Follow the message from the scope check to the document store. Then follow the separate path that chooses which tools the assistant sees. The bottom row shows the checks you can replay in the browser. <a href="figures/weflow-harness-architecture.svg">Open full-size SVG →</a> · <a href="figures/weflow-harness-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Source Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Zero-Import Edge Adapters** | `weflow/edge_heartbeat.py` · `weflow/wechat/` | Typed envelopes + PEP 562 lazy import (`< 85 sys.modules`) | Desktop UI automation churn leaking into orchestrator startup |
| **2** | **Symmetric Scope Matrix** | `weflow/power_context/` · `LosslessContextLedger` | Inbound AND outbound allowlist separating chat scopes | Private chat context leaking into enterprise queries or replies |
| **3** | **Role-scoped retrieval** | `weflow/rag/rbac_hybrid_rag.py` and `weflow/rag/engine.py` | Filter lexical results or dense candidates by role. The hybrid store checks its capped lexical scan against the allowed rows. | Keep restricted text out of the answer context |
| **4** | **Hybrid RRF & Provenance Lock** | `weflow/rag/engine.py` (`PROVENANCE_RANK`) | BM25 + dense RRF (`k=60`), monotonic rank `3 > 2 > 1` | Unverified `ai_candidate` drafts overwriting `user_fact` rows |
| **5** | **RoleToolPruner & AST Gates** | `weflow/mcp_server.py` · `weflow/git_pool/` | Projects `34` MCP tools to `11` pure-read tools + AST check | Write privilege escalation and broken cross-file worktree merges |
| **6** | **5-Stage Parity Browser Lab** | `weflow_site/` (ES modules) | Static browser mirror of Scope, RBAC, Ledger, Pruner, Growth | Static architecture slides drifting out of sync with Python tests |

### Read the Architecture Diagram First (`[01] → [06]`)

Start at badges **[02]–[04]**. The conversation scope is checked first. The retrieval code then maps the caller's role to permitted document groups. Rows that pass the role check can contribute to the prompt.

Badge **[05]** answers a different question. Being allowed to read a document does not grant permission to edit a file. WeFlow chooses the tool list separately. At badge **[06]**, the browser lab lets you replay both checks.

## Why Post-Filtered RAG and Flat Tool Schemas Leak Data

The scores in this table are a teaching example. The assistant may read the onboarding FAQ but cannot read the three internal notes. The retriever asks for three matches.

| Global search candidate | Keyword score | Available to the onboarding assistant? |
| --- | ---: | --- |
| Internal note A | 14.2 | No |
| Internal note B | 13.8 | No |
| Internal note C | 12.9 | No |
| Onboarding FAQ | 6.4 | Yes |

Keep the first three global matches and then discard the private notes: the result is empty. Filter for the caller's role before applying the limit and the same FAQ comes back first. The query and documents stayed the same. The only change was when the result window was applied.

The [lexical reader](https://github.com/1235357/weflow-harness/blob/main/weflow/rag/rbac_hybrid_rag.py) uses SQLite FTS5, its full-text search index, to filter by domain before applying the ordered result limit. The [hybrid store](https://github.com/1235357/weflow-harness/blob/main/weflow/rag/engine.py) selects scoped rows before dense scoring, then intersects a capped lexical scan with those rows before fusing the rankings. The drawing demonstrates the first pattern. A shared index can still share scoring statistics, and the capped hybrid scan can miss eligible matches.

<div class="math-formula"><code>RRF<sub>role</sub>(q, d) = &Sigma;<sub>m &isin; {BM25, Dense}</sub> [ 1 / (60 + rank<sub>m</sub>(d | D<sub>role</sub>)) ] &nbsp;&nbsp;where&nbsp;&nbsp; D<sub>role</sub> = { d &isin; D : domain(d) &isin; Allow(role) }</code></div>

<figure class="kunling-figure" id="weflow-rbac-query-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-query-trace.svg" alt="An onboarding caller sees one eligible FAQ after the role filter. A separate step chooses the tools exposed to that caller." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Pre-Scoring SQL RBAC &amp; <code>RoleToolPruner</code> Funnel.</strong> On the left, only the eligible FAQ can fill the search window. On the right, a separate allowlist restricts the tools sent to the model. The search example shows the lexical reader's result-window behavior. <a href="figures/weflow-rbac-query-trace.svg">Open full-size SVG →</a> · <a href="figures/weflow-rbac-query-trace.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

A returned FAQ is still a candidate for the answer. If an AI summary later claims the starter tier is free, a separate check on where the claim came from keeps the summary from overwriting a user-confirmed price. In the exercise below, inspect the returned row and then the write decision. Neither check calls a model.

## Four Deterministic Safety Mechanisms Under the Hood

<ol class="process">
  <li><strong>1. Symmetric Two-Way Scope Matrix</strong><span>Every chat route must opt in on <em>both</em> inbound ingestion and outbound dispatch; an untrusted group message cannot read enterprise memory or trigger cross-channel forwards.</span></li>
  <li><strong>2. Four-Tier Monotonic Role Hierarchy</strong><span><code>client (1 domain) &sub; welcoming (2) &sub; sales (3) &sub; dev (4)</code> maps strictly to parameterized SQL tuples; the hybrid store rejects unrecognized roles, and the lexical reader defaults to public documents.</span></li>
  <li><strong>3. Monotonic Provenance Overwrite Guard</strong><span>Memory writes carry <code>PROVENANCE_RANK</code> (<code>ai_candidate=1</code>, <code>verified_system=2</code>, <code>user_fact=3</code>). Upserts succeed only when <code>incoming_rank &ge; existing_rank</code>.</span></li>
  <li><strong>4. RoleToolPruner &amp; 0-Token AST Merge Gate</strong><span>Read-only roles receive strictly <code>11 WEFLOW_PURE_READ_TOOLS</code> out of <code>34</code>, and parallel worktree diffs must pass Python <code>ast.parse</code> cross-file symbol checks before merge.</span></li>
</ol>

## Runnable Python Reference: Pre-Scoring SQLite FTS5 RBAC & Provenance Lock

Save and run this zero-dependency Python 3 script (`python weflow_rbac_demo.py`) to observe the returned FAQ and the refused overwrite. This smaller fixture needs Python 3 with SQLite FTS5 and uses synthetic documents and a mock tool catalog:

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

The first line records the rejected overwrite. The second returns the only FAQ this role may read. The last line counts the tools exposed to each fixture role:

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
  <p class="gz-callout-title">Try one change in the search</p>
  <p>A <code>welcoming</code> role caller queries an index containing three matching chunks inside <code>private_company</code> with higher BM25 similarity than any public FAQ chunk, plus one lower-scoring chunk inside <code>welcoming_showcase</code>.</p>
  <p><strong>Question:</strong> When the lexical example applies its role filter before the result limit, can an internal note occupy a returned slot?</p>
</div>

<details class="chapter-note">
  <summary>See which rows can fill the result window</summary>
  <p>No. Because <code>ALLOWED_DOMAINS_BY_ROLE["welcoming"]</code> permits only <code>("public_client", "welcoming_showcase")</code> inside the initial SQL <code>WHERE</code> clause, the <code>private_company</code> rows cannot occupy returned <code>topK</code> slots in this query. Try putting the limit on the global result before filtering to see the difference.</p>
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
    <div class="summary-item"><strong>1. Push RBAC Down Into SQL</strong><p>Check which rows qualify before the lexical limit. Audit the hybrid lexical scan and the final fused results separately.</p></div>
    <div class="summary-item"><strong>2. Enforce Monotonic Provenance</strong><p>Rank facts (<code>user_fact=3 &gt; verified=2 &gt; ai_candidate=1</code>) so generative summaries cannot overwrite human truth.</p></div>
    <div class="summary-item"><strong>3. Prune Schemas Before Inference</strong><p>Project <code>34</code> MCP tools down to <code>11</code> pure-read tools for non-dev roles and gate merges on 0-token AST checks.</p></div>
  </div>
</aside>

*Explore further:* [WeFlow-Harness Brief](projects/weflow-harness.html) · [Launch Live 5-Stage Browser Lab](https://1235357.github.io/weflow-harness/) · [Browse the engineering journal](blog.html)
