# When a Public Question Disappears from a Shared Search Index

<span id="designing-weflow-harness-v650-fail-closed-sql-rbac-rag-lossless-context-ledgers-and-production-ops-hardening"></span>

Put a public pricing FAQ and three internal memos in one search index, then ask an onboarding bot for pricing. If retrieval grabs global top-3 hits first and drops unauthorized rows afterward, the internal memos fill all three slots and the bot returns nothing.

Production agent loops break whenever retrieval scope, memory compaction, tool exposure, and code merges share one muddled pipeline. Splitting each decision into its own fail-closed boundary keeps every step inspectable.

<figure class="kunling-figure" id="weflow-harness-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-architecture.svg" alt="WeFlow connects message intake, scope checks, storage, retrieval and tool selection. A separate browser row offers examples of those decisions." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Six boundaries.</strong> Intake admission feeds the append-only ledger and role-scoped retriever; tool pruning and Git AST checks run independently, mirrored by the bottom browser-lab row. <a href="figures/weflow-harness-architecture.svg">SVG →</a> · <a href="figures/weflow-harness-architecture.drawio">Draw.io →</a></figcaption>
</figure>

<a id="system-functional-decomposition"></a>

## Five Decoupled Harness Boundaries

<a id="read-the-architecture-diagram-first-01-06"></a>

| Boundary | Input | Fail-Closed Rule |
| --- | --- | --- |
| **Scope policy** | Channel + room metadata | Admit or drop turns pre-storage |
| **Context ledger** | Turn + privacy flag | Store raw turns; compact eligible rows only |
| **RBAC retriever** | Query + role + domains | Apply role predicate *before* `LIMIT k` |
| **Tool pruner** | Tools + read-only flag | Filter read-only *before* size early-exit |
| **Git AST gate** | Rebased worktree + AST | Reject cross-file arity mismatches pre-merge |

<a id="why-post-filtered-rag-and-flat-tool-schemas-leak-data"></a>

## Pre-Filter vs. Post-Filter (`LIMIT 3`)

| Candidate | Score | `welcoming` Allowed? | Post-Filter Top-3 | Pre-Filter Top-3 |
| --- | ---: | --- | --- | --- |
| Internal memo A / B / C | 14.2 / 13.8 / 12.9 | No | Dropped | Excluded pre-rank |
| Onboarding FAQ | 6.4 | Yes | **Starved (0 hits)** | **Returned (#1)** |

Post-filtering starves legitimate callers and leaks corpus shape. Pushing allowed domains into SQL `WHERE` before `LIMIT` fills the window strictly with authorized rows.

<figure class="kunling-figure" id="weflow-rbac-query-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-query-trace.svg" alt="A lexical search applies the onboarding role's domain filter before limiting results. An independent tool-list example applies a read-only registry before checking list size." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Order decides output.</strong> Top row: filtering domains before <code>LIMIT</code> saves the FAQ. Bottom row: applying the read-only registry before size shortcuts strips write tools on small lists. <a href="figures/weflow-rbac-query-trace.svg">SVG →</a> · <a href="figures/weflow-rbac-query-trace.drawio">Draw.io →</a></figcaption>
</figure>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">FIRST-PRINCIPLES</p>
    <p class="compare-title">Filter pre-rank, lock provenance, append raw turns</p>
    <p>Enforce domains before Top-K, block AI overwrites of user facts, and derive summaries at read time.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">NAIVE ANTI-PATTERN</p>
    <p class="compare-title">Global Top-K + mutable summaries + blind tools</p>
    <p>Authorized FAQs starve, AI summaries erase facts, and read-only callers see write tools.</p>
  </div>
</div>

<a id="four-deterministic-safety-mechanisms-under-the-hood"></a>

## Role Matrix, Provenance Locks & Atomic Ops

<a id="role-visibility-0-token-merge-gate-matrix"></a>

| Role | Allowed Document Domains |
| --- | --- |
| `client` | `public_client` |
| `welcoming` | `public_client`, `welcoming_showcase` |
| `sales` | `welcoming` + `private_company` |
| `dev` | `sales` + `internal_dev` |

- **Provenance lock**: `user_fact > verified_system > ai_candidate` blocks unreviewed summaries from overwriting confirmed facts on the same key.
- **AST merge gate**: Parses Python ASTs across parallel Git worktrees to catch call-site arity breaks at zero LLM tokens ([Ch 03](blog-weflow-03-mcp-pruner-ast.html)).

<a id="how-the-0-token-cross-file-ast-gate-catches-broken-multi-agent-merges"></a>

<a id="production-operations-hardening-v650-lossless-context-ledger"></a>

- **Append-only ledger & SQLite leases**: Raw turns persist in SQLite + daily JSONL while compaction reads eligible turns only; `BEGIN IMMEDIATE` caps concurrent quota claims and routes ambiguous timeouts to `AMBIGUOUS_MANUAL_CHECK`.

<figure class="kunling-figure" id="weflow-harness-context-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-context-ledger.svg" alt="The ledger classifies incoming turns, retains full turns and selects eligible records for a compacted view or for recurring-issue review." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Raw log vs. compacted prompt.</strong> Admitted turns append immutably; privacy flags exclude restricted turns from compacted prompts and issue reviews. <a href="figures/weflow-harness-context-ledger.svg">SVG →</a> · <a href="figures/weflow-harness-context-ledger.drawio">Draw.io →</a></figcaption>
</figure>

<figure class="kunling-figure" id="weflow-harness-v650-ops-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-v650-ops.svg" alt="Two evidence paths cover browser fixtures, a Windows and Ubuntu CI configuration, and a local SQLite quota test whose timeout is marked for manual review." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Separate verification layers.</strong> Browser fixtures test deterministic logic, Windows/Ubuntu CI checks parity, and native SQLite tests verify quota leases and timeouts. <a href="figures/weflow-harness-v650-ops.svg">SVG →</a> · <a href="figures/weflow-harness-v650-ops.drawio">Draw.io →</a></figcaption>
</figure>

<a id="runnable-python-reference-pre-scoring-sqlite-fts5-rbac-provenance-lock"></a>

## Why a shared search missed the question {#applied-in-my-project-weflow-harness}

In [WeFlow-Harness](projects/weflow-harness.html) (`6a967e3`, pkg `6.3.0`), [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L94-L139) enforces FTS5 role pre-filtering, [`context_ledger.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/memory/context_ledger.py#L136-L295) compacts 16 turns into a 4-turn tail, and `growth_registry.py` enforces 2-of-5 quota reservations. Try the [Five-Stage Lab](https://1235357.github.io/weflow-harness/) or [Systems Lab](browser-rag/systems-lab.html#sl-cell-rbac), or run:

```bash
python -m pytest -q tests/test_weflow_v44_phase_f.py::test_v44_rbac_rag_4tier_and_provenance_lock
```

Yingda Yu and contributors built the core architecture; my work covered the verification harness, diagram compilation, Windows/Ubuntu CI, and browser showcase (local fixtures test storage/filter rules, not live delivery latency).

<a id="checkpoint-before-continuing"></a>

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen Scenario</p>
  <p>A <code>welcoming</code> FAQ ranks #1 on a broad query, then a second request adds <code>project="alpha"</code> while the FAQ is tagged <code>project="beta"</code>. Does its high score keep it in the result?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>No. Both domain and project predicates run before <code>LIMIT</code>, excluding the FAQ pre-ranking. Inspect metadata scope labels before tuning retrieval weights.</p>
</details>
