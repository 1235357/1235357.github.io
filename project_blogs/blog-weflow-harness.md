# When a Public Question Disappears from a Shared Search Index

<span id="designing-weflow-harness-v650-fail-closed-sql-rbac-rag-lossless-context-ledgers-and-production-ops-hardening"></span>

Put one public pricing FAQ and three internal strategy memos into the same search index. Now let a welcoming assistant answer a new customer who asks, "What does the starter plan cost?" If the search engine grabs the top three matches across the whole index and discards private memos afterward, the three internal memos fill every slot—and the assistant tells the customer it found nothing.

That failure is not unique to search. Whenever message permissions, conversation memory, tool visibility, and code merges share one tangled pipeline, one shortcut silently breaks another guarantee. Splitting each decision into its own fail-closed boundary keeps every step inspectable.

The diagram below shows those boundaries side by side: message intake feeds an append-only conversation ledger and a role-scoped retriever, while tool pruning and code-merge checks run on separate paths—mirrored by the browser lab row at the bottom.

<figure class="kunling-figure" id="weflow-harness-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-architecture.svg" alt="WeFlow connects message intake, scope checks, storage, retrieval and tool selection. A separate browser row offers examples of those decisions." loading="eager" decoding="async"></div>
<figcaption>Six boundaries in WeFlow-Harness: intake scope policy feeds the append-only ledger and role-scoped retriever, while tool pruning and Git AST checks run independently alongside the browser-lab examples below. <a href="figures/weflow-harness-architecture.svg">SVG →</a> · <a href="figures/weflow-harness-architecture.drawio">Draw.io →</a></figcaption>
</figure>

<a id="system-functional-decomposition"></a>

## Five Decoupled Harness Boundaries

<a id="read-the-architecture-diagram-first-01-06"></a>

Each boundary checks one concrete rule before passing work downstream, using role-based access control (**RBAC**) for search and Abstract Syntax Tree (**AST**) parsing for Python merges:

| Boundary | Input | Fail-Closed Rule |
| --- | --- | --- |
| **Scope policy** | Channel + room metadata | Admit or drop turns before storage |
| **Context ledger** | Turn + privacy flag | Store raw turns; compact eligible rows only |
| **RBAC retriever** | Query + role + domains | Apply the role filter *before* `LIMIT k` |
| **Tool pruner** | Tools + read-only flag | Filter read-only tools *before* any size shortcut |
| **Git AST gate** | Rebased worktree + AST | Reject cross-file argument mismatches before merge |

<a id="why-post-filtered-rag-and-flat-tool-schemas-leak-data"></a>

## Pre-Filter vs. Post-Filter (`LIMIT 3`)

In this simulated pricing query (`LIMIT 3`), compare filtering unauthorized rows *after* ranking against filtering them *before* ranking:

| Candidate | Score | `welcoming` Allowed? | Post-Filter Top-3 | Pre-Filter Top-3 |
| --- | ---: | --- | --- | --- |
| Internal memo A / B / C | 14.2 / 13.8 / 12.9 | No | Dropped | Excluded pre-rank |
| Onboarding FAQ | 6.4 | Yes | **Starved (0 hits)** | **Returned (#1)** |

Post-filtering starves legitimate callers and can even hint that private documents exist. Pushing the allowed domains into SQL `WHERE` before `LIMIT` ensures the top-3 window contains only documents the caller is allowed to see.

The diagram below traces why order decides output in two places: on top, applying the domain filter before `LIMIT` rescues the onboarding FAQ; on the bottom, applying a read-only allowlist before a list-size shortcut strips write tools even from a tiny four-tool list.

<figure class="kunling-figure" id="weflow-rbac-query-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-query-trace.svg" alt="A lexical search applies the onboarding role's domain filter before limiting results. An independent tool-list example applies a read-only registry before checking list size." loading="eager" decoding="async"></div>
<figcaption>Why evaluation order changes the result: filtering domains before <code>LIMIT</code> keeps the public FAQ visible (top), and intersecting a read-only tool registry before size early-exits strips write tools on small lists (bottom). <a href="figures/weflow-rbac-query-trace.svg">SVG →</a> · <a href="figures/weflow-rbac-query-trace.drawio">Draw.io →</a></figcaption>
</figure>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">Safer design</p>
    <p class="compare-title">Filter pre-rank, lock provenance, append raw turns</p>
    <p>Enforce allowed domains before Top-K, prevent AI summaries from overwriting confirmed user facts, and build summaries at read time.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">What breaks first</p>
    <p class="compare-title">Global Top-K, mutable summaries, and blind tool lists</p>
    <p>Authorized FAQs starve, AI summaries overwrite verified facts, and read-only assistants accidentally receive write tools.</p>
  </div>
</div>

<a id="four-deterministic-safety-mechanisms-under-the-hood"></a>

## Role Matrix, Provenance Locks & Atomic Ops

<a id="role-visibility-0-token-merge-gate-matrix"></a>

WeFlow separates documents into four cumulative access tiers so each role sees only its own domains and lower tiers:

| Role | Allowed Document Domains |
| --- | --- |
| `client` | `public_client` |
| `welcoming` | `public_client`, `welcoming_showcase` |
| `sales` | `welcoming` + `private_company` |
| `dev` | `sales` + `internal_dev` |

- **Provenance lock**: Ordering facts as `user_fact > verified_system > ai_candidate` stops an unreviewed AI summary from overwriting a human-confirmed fact on the same key.
- **AST merge gate**: Parsing Python syntax trees across parallel Git worktrees catches broken function calls across files at zero language-model token cost ([Chapter 3](blog-weflow-03-mcp-pruner-ast.html)).

<a id="how-the-0-token-cross-file-ast-gate-catches-broken-multi-agent-merges"></a>

<a id="production-operations-hardening-v650-lossless-context-ledger"></a>

- **Append-only ledger & SQLite leases**: Raw chat turns stay intact in SQLite plus daily JSON-lines (**JSONL**) logs while prompt compaction reads only eligible turns; `BEGIN IMMEDIATE` transactions cap concurrent quota claims and route ambiguous timeouts to `AMBIGUOUS_MANUAL_CHECK`.

The first diagram below shows how incoming turns append immutably to the raw log while privacy flags keep restricted turns out of compacted prompts and recurring-issue reviews.

<figure class="kunling-figure" id="weflow-harness-context-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-context-ledger.svg" alt="The ledger classifies incoming turns, retains full turns and selects eligible records for a compacted view or for recurring-issue review." loading="eager" decoding="async"></div>
<figcaption>Raw log versus compacted prompt: admitted turns append immutably, while privacy flags exclude restricted turns from compacted prompts and issue reviews. <a href="figures/weflow-harness-context-ledger.svg">SVG →</a> · <a href="figures/weflow-harness-context-ledger.drawio">Draw.io →</a></figcaption>
</figure>

The second diagram separates what each verification layer actually checks: deterministic rules in the browser fixtures, cross-platform behavior in Windows and Ubuntu CI, and SQLite quota leases and timeout handling in local native tests.

<figure class="kunling-figure" id="weflow-harness-v650-ops-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-v650-ops.svg" alt="Two evidence paths cover browser fixtures, a Windows and Ubuntu CI configuration, and a local SQLite quota test whose timeout is marked for manual review." loading="eager" decoding="async"></div>
<figcaption>Three separate verification layers: browser fixtures check deterministic filtering rules, Windows and Ubuntu CI check cross-OS parity, and local SQLite tests verify quota leases and timeout handling. <a href="figures/weflow-harness-v650-ops.svg">SVG →</a> · <a href="figures/weflow-harness-v650-ops.drawio">Draw.io →</a></figcaption>
</figure>

<a id="runnable-python-reference-pre-scoring-sqlite-fts5-rbac-provenance-lock"></a>

## Why a shared search missed the question {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built the core WeFlow architecture (`6a967e3`, package `6.3.0`). I built the verification harness, Windows and Ubuntu CI checks, architecture diagrams, and browser labs so every boundary can be tested without private servers.

You can test role-scoped search directly in your browser using the [Five-Stage Lab](https://1235357.github.io/weflow-harness/) or the [Systems Lab RBAC cell](browser-rag/systems-lab.html#sl-cell-rbac), or run the SQLite Full-Text Search (**FTS5**) and provenance-lock test locally:

```bash
python -m pytest -q tests/test_weflow_v44_phase_f.py::test_v44_rbac_rag_4tier_and_provenance_lock
```

These local fixtures verify storage, filtering, compaction (16 turns into a 4-turn tail), and 2-of-5 quota reservations; they do not measure live chat delivery latency on external platforms.

- Overview and source: [WeFlow-Harness brief](projects/weflow-harness.html), FTS5 pre-filtering in [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L94-L139), and ledger compaction in [`context_ledger.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/memory/context_ledger.py#L136-L295).

<a id="checkpoint-before-continuing"></a>

## What if a second scope filter excludes the top hit? {#quick-unseen-self-check}

Suppose a `welcoming` FAQ ranks #1 on a broad query. A second request adds `project="alpha"`, while the FAQ is tagged `project="beta"`. Does its high relevance score keep it in the result?

<details>
<summary>Check yourself</summary>
<p>No. Both domain and project filters run before <code>LIMIT</code>, excluding the FAQ before ranking starts. Check metadata scope labels before tuning retrieval weights.</p>
</details>
