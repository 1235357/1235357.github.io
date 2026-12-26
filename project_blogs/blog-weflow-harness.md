# When a Public Question Disappears from a Shared Search Index

<span id="designing-weflow-harness-v650-fail-closed-sql-rbac-rag-lossless-context-ledgers-and-production-ops-hardening"></span>

"What does the starter plan cost?" A customer asks the welcome bot a question the public FAQ answers word for word. The bot finds nothing.

Try this with four sample documents. Three private memos mention the starter plan often enough to outrank the FAQ. Search takes three results, then removes the memos because the customer cannot read them. How many slots are left for the FAQ?

Follow the search path in the diagram. Find where WeFlow checks who is asking. Moving that check a few steps earlier lets the bot find the answer without showing a single private memo.

<figure class="kunling-figure" id="weflow-harness-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-architecture.svg" alt="WeFlow connects message intake, scope checks, storage, retrieval and tool selection. A separate browser row offers examples of those decisions." loading="eager" decoding="async"></div>
<figcaption>Follow a message from intake to storage and search. The bottom row shows which steps you can try in the browser. <a href="figures/weflow-harness-architecture.svg">SVG →</a> · <a href="figures/weflow-harness-architecture.drawio">Draw.io →</a></figcaption>
</figure>

<a id="system-functional-decomposition"></a>

## Where does WeFlow check permissions?

<a id="read-the-architecture-diagram-first-01-06"></a>

The pricing question takes us to the third row. The other rows show where the same idea applies to messages, tools and code changes. RBAC stands for role-based access control. An abstract syntax tree (AST) represents the structure of a program.

| Boundary | Input | Fail-Closed Rule |
| --- | --- | --- |
| **Scope policy** | Channel + room metadata | Admit or drop turns before storage |
| **Context ledger** | Turn + privacy flag | Store raw turns; compact eligible rows only |
| **RBAC retriever** | Query + role + domains | Apply the role filter *before* `LIMIT k` |
| **Tool pruner** | Tools + read-only flag | Filter read-only tools *before* any size shortcut |
| **Git AST gate** | Rebased worktree + AST | Reject cross-file argument mismatches before merge |

<a id="why-post-filtered-rag-and-flat-tool-schemas-leak-data"></a>

## How three private memos crowd out a public answer

In this example the bot has the role `welcoming`. It can read the FAQ. The scores below are illustrative. Trace the FAQ across the last two columns.

| Candidate | Score | `welcoming` Allowed? | Post-Filter Top-3 | Pre-Filter Top-3 |
| --- | ---: | --- | --- | --- |
| Internal memo A / B / C | 14.2 / 13.8 / 12.9 | No | Dropped | Excluded pre-rank |
| Onboarding FAQ | 6.4 | Yes | **Starved (0 hits)** | **Returned (#1)** |

The first search used up all three slots before it checked permissions. In the second search, SQLite applies the role’s allowed domains in `WHERE`. Only the FAQ qualifies, so it takes the first slot. Even `LIMIT 1` would work here.

Now try the lower half of the diagram. A read-only assistant gets a list of four tools. One sends messages. If the code skips processing short lists, what happens to the send button?

<figure class="kunling-figure" id="weflow-rbac-query-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-query-trace.svg" alt="A lexical search applies the onboarding role's domain filter before limiting results. An independent tool-list example applies a read-only registry before checking list size." loading="eager" decoding="async"></div>
<figcaption>The send tool survives the shortcut unless WeFlow first checks each tool against the read-only list. <a href="figures/weflow-rbac-query-trace.svg">SVG →</a> · <a href="figures/weflow-rbac-query-trace.drawio">Draw.io →</a></figcaption>
</figure>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">Safer design</p>
    <p class="compare-title">Check access before taking three results</p>
    <p>The FAQ takes the first slot. The customer gets a source for the price.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">What breaks first</p>
    <p class="compare-title">Take three results before checking access</p>
    <p>Removing all three memos leaves an empty list. The search never goes back for the FAQ.</p>
  </div>
</div>

<a id="four-deterministic-safety-mechanisms-under-the-hood"></a>

## What changes when someone from sales asks?

<a id="role-visibility-0-token-merge-gate-matrix"></a>

Give the same query to a sales rep. If the memos carry the `private_company` label, the rep can see them. Each row adds one collection to the role above it.

| Role | Allowed Document Domains |
| --- | --- |
| `client` | `public_client` |
| `welcoming` | `public_client`, `welcoming_showcase` |
| `sales` | `welcoming` + `private_company` |
| `dev` | `sales` + `internal_dev` |

- **Conflicting prices.** Suppose the customer confirms a price and a generated summary reports another. For the same fact key, WeFlow keeps the higher priority source (`user_fact > verified_system > ai_candidate`).
- **Changing code.** One developer changes a function signature while another updates a caller in a separate Git worktree. The [AST check](blog-weflow-03-mcp-pruner-ast.html) compares calls across Python files after the rebase without asking a model.

<a id="how-the-0-token-cross-file-ast-gate-catches-broken-multi-agent-merges"></a>

<a id="production-operations-hardening-v650-lossless-context-ledger"></a>

- **Long chats.** WeFlow appends admitted turns to SQLite and daily JSONL logs. It selects eligible messages when building a shorter prompt.

Follow a restricted turn through the diagram. Where does it stop?

<figure class="kunling-figure" id="weflow-harness-context-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-context-ledger.svg" alt="The ledger classifies incoming turns, retains full turns and selects eligible records for a compacted view or for recurring-issue review." loading="eager" decoding="async"></div>
<figcaption>The original turn stays on disk. Its privacy flag keeps it out of the prompt and recurring-issue reviews. <a href="figures/weflow-harness-context-ledger.svg">SVG →</a> · <a href="figures/weflow-harness-context-ledger.drawio">Draw.io →</a></figcaption>
</figure>

A different problem arises when two workers claim the last available slot at once. SQLite’s `BEGIN IMMEDIATE` makes the workers take turns updating the quota. If a timeout leaves the outcome uncertain, the system records `AMBIGUOUS_MANUAL_CHECK` for a person to review.

<figure class="kunling-figure" id="weflow-harness-v650-ops-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-v650-ops.svg" alt="Two evidence paths cover browser fixtures, a Windows and Ubuntu CI configuration, and a local SQLite quota test whose timeout is marked for manual review." loading="eager" decoding="async"></div>
<figcaption>The browser illustrates filtering. Windows and Ubuntu run the automated checks. The local SQLite test covers reservations and timeouts. <a href="figures/weflow-harness-v650-ops.svg">SVG →</a> · <a href="figures/weflow-harness-v650-ops.drawio">Draw.io →</a></figcaption>
</figure>

<a id="runnable-python-reference-pre-scoring-sqlite-fts5-rbac-provenance-lock"></a>

## Try the pricing search yourself {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built the core WeFlow architecture (`6a967e3`, package `6.3.0`). I built the verification harness, Windows and Ubuntu CI checks, architecture diagrams, and browser labs so every boundary can be tested without private servers.

In the [cost sheet search](https://1235357.github.io/weflow-harness/lab/index.html?stage=search#stage-switcher), switch from client to sales and keep the same search words. The [Systems Lab](browser-rag/systems-lab.html#sl-cell-rbac) shows which records each reader can use. The local test below checks SQLite full-text search and whether a model suggestion can replace a user’s fact.

```bash
python -m pytest -q tests/test_weflow_v44_phase_f.py::test_v44_rbac_rag_4tier_and_provenance_lock
```

The command above checks search permissions and the priority of competing facts. Separate local tests cover storage, a 16-turn conversation with a four-turn recent history, and two reservations against a quota of five. Measuring live delivery time would require timestamps from the messaging platform.

- Overview and source: [WeFlow-Harness brief](projects/weflow-harness.html), FTS5 pre-filtering in [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L94-L139), and ledger compaction in [`context_ledger.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/memory/context_ledger.py#L136-L295).

<a id="checkpoint-before-continuing"></a>

## What if a second scope filter excludes the top hit? {#quick-unseen-self-check}

Suppose a `welcoming` FAQ ranks #1 on a broad query. A second request adds `project="alpha"`, while the FAQ is tagged `project="beta"`. Does its high relevance score keep it in the result?

<details>
<summary>Check yourself</summary>
<p>No. Both domain and project filters run before <code>LIMIT</code>, excluding the FAQ before ranking starts. Check metadata scope labels before tuning retrieval weights.</p>
</details>
