# When a public question disappears from a shared search index

<span id="designing-weflow-harness-v650-fail-closed-sql-rbac-rag-lossless-context-ledgers-and-production-ops-hardening"></span>

Put a public pricing FAQ and a few internal pricing notes into the same search index. Ask an onboarding assistant about pricing. The FAQ matches, but the assistant says it found nothing. In the teaching example below, the internal notes occupy the first three results. When a filter removes them, the result is empty. Applying the caller's role before the result limit gives the FAQ a place in the list.

That result is one decision in a larger system. The application must also decide which conversation turns can enter an enterprise prompt, which tool names to give a model, and whether a proposed code change can merge. WeFlow-Harness puts these decisions in separate components so they can be tested on their own. This article follows the public snapshot at `6a967e3`, whose package declares version `6.3.0`. Yingda Yu and contributors built the architectural foundation. My contributions included the verification harness, diagram compilation, Windows and Ubuntu CI, and the five-stage browser showcase. [Project attribution](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/README.md#license--attribution) · [Showcase and CI contribution](https://github.com/1235357/weflow-harness/commit/0c94965) · [Package metadata](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/pyproject.toml#L5-L18)

<figure class="kunling-figure" id="weflow-harness-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-architecture.svg" alt="WeFlow connects message intake, scope checks, storage, retrieval and tool selection. A separate browser row offers examples of those decisions." loading="eager" decoding="async"></div>
<figcaption><strong>Follow the inputs through WeFlow.</strong> The main row shows how the system checks conversation scope, chooses candidate documents and prepares results. The tool and merge checks use their own inputs. The bottom row represents browser exercises. <a href="figures/weflow-harness-architecture.svg">Full-size SVG</a> · <a href="figures/weflow-harness-architecture.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="system-functional-decomposition"></a>

## Where each decision belongs

| Part of the system | What it receives | What it decides |
| --- | --- | --- |
| Messaging adapter and scope policy | Message and scope metadata | Whether the route and scope admit the message |
| Context ledger | Conversation turn and privacy metadata | Whether to record the turn and whether downstream readers may use it |
| Retriever | Query, document labels, role and optional project | Which documents can be returned and how to rank candidates |
| Tool pruner | Candidate tool names and optional read-only registry | Which names to keep when preparing the request |
| Git coordinator | Rebasing branch and changed Python files | Whether the candidate can continue to verification and merge |

<a id="read-the-architecture-diagram-first-01-06"></a>

### Trace one message before opening the lab

Begin at conversation scope, then follow an admitted query to the document store. Pause where the architecture branches into tool selection. A document's domain label tells the retriever which roles may receive it. The tool registry answers a different question about the assistant's capabilities. In the [WeFlow browser lab](https://1235357.github.io/weflow-harness/), the Scope, RBAC, Ledger, Pruner, and Growth stages let you change inputs and see decisions on small fixtures.

<a id="why-post-filtered-rag-and-flat-tool-schemas-leak-data"></a>

## Why an eligible FAQ can disappear

The scores below are illustrative. The onboarding assistant can read the FAQ. The search requests three matches.

| Search candidate | Illustrative score | In the onboarding role's scope |
| --- | ---: | --- |
| Internal note A | 14.2 | No |
| Internal note B | 13.8 | No |
| Internal note C | 12.9 | No |
| Onboarding FAQ | 6.4 | Yes |

Selecting the global top three leaves only the internal notes, and discarding them produces an empty list. Applying the role condition before the result limit lets the FAQ occupy a slot. The public lexical reference does this by placing the role's allowed domains in the SQLite FTS5 query. FTS5 is SQLite's full-text search index. The separate hybrid store ranks vectors from eligible rows and intersects a bounded text scan with those rows before fusing the rankings. A shared text index can still share scoring statistics. The initial scan's limit can also leave an eligible text match outside the hybrid candidate set. [Lexical query](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L111-L139) · [Hybrid retrieval](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/engine.py#L410-L516)

<figure class="kunling-figure" id="weflow-rbac-query-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-query-trace.svg" alt="A lexical search applies the onboarding role's domain filter before limiting results. An independent tool-list example applies a read-only registry before checking list size." loading="lazy" decoding="async"></div>
<figcaption><strong>The order of checks changes the output.</strong> The left example tracks the FAQ through the lexical result window. The right example tracks which tool names survive a read-only list filter. <a href="figures/weflow-rbac-query-trace.svg">Full-size SVG</a> · <a href="figures/weflow-rbac-query-trace.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="four-deterministic-safety-mechanisms-under-the-hood"></a>

## Keep a verified fact when an automated summary disagrees

A returned FAQ can become evidence for an answer. Suppose a later automated summary says the starter plan is free and tries to replace the stored FAQ. The lexical implementation compares the source rank for records with the same fact key. A candidate generated by AI has a lower rank than a user-confirmed fact, so that overwrite is rejected. The check uses the key and source category provided at ingestion. An application still needs a reliable way to assign those fields. [Lexical ingestion](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L94-L109)

<a id="runnable-python-reference-pre-scoring-sqlite-fts5-rbac-provenance-lock"></a>

### Run the retrieval and overwrite test

From a checkout of the public repository with its development dependencies installed, run the native SQLite fixture below. It checks that a lower-ranked record cannot replace a user fact, a customer search only returns public results, and an onboarding query can return a showcase entry while excluding the internal domain. The fixture creates a temporary database. [Native retrieval fixture](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_weflow_v44_phase_f.py#L18-L39)

```bash
python -m pytest -q tests/test_weflow_v44_phase_f.py::test_v44_rbac_rag_4tier_and_provenance_lock
```

<a id="role-visibility-0-token-merge-gate-matrix"></a>

## Use separate inputs for document scope and tool selection

| Retrieval role | Document domains included |
| --- | --- |
| `client` | Public |
| `welcoming` | Public and onboarding |
| `sales` | Public, onboarding and internal commercial |
| `dev` | Public, onboarding, internal commercial and internal engineering |

The public lexical reference falls back to public documents for an unknown role. The hybrid store rejects an unknown role. The retrieval role table makes no decision about tool invocation, the source rank of a write, or access to a Git worktree.

The tool pruner takes its own candidate list and an explicit read-only flag. The server's read-only hints and the pruner's output describe discovery and selection. The integration coordinator checks a candidate change before merging. In the public test, a two-argument call reaches the integration gate after another worktree has already introduced a required third argument. The gate reports the mismatch before merging it.

<a id="how-the-0-token-cross-file-ast-gate-catches-broken-multi-agent-merges"></a>

[Walk through the tool selection and two-worktree test](blog-weflow-03-mcp-pruner-ast.html)

<a id="checkpoint-before-continuing"></a>

### Predict the result of a narrower query

The public FAQ is labeled for the onboarding role, but a new request also restricts search to a specific project. The FAQ belongs to a different project. Will it take a returned slot if its keyword score is the highest?

<details>
<summary>Check yourself</summary>
<p>The FAQ must satisfy both the allowed-domain condition and the project condition. This query excludes it before applying the lexical limit. If the same FAQ appears on a broad search and disappears on a project-scoped search, compare its project label with the request before tuning the ranking.</p>
</details>

<a id="production-operations-hardening-v650-lossless-context-ledger"></a>

## Read the evidence before drawing an operations conclusion

The ledger stores full turns in SQLite and writes daily JSONL copies. The enterprise input path rejects turns marked private. Other channels can retain private turns while marking them ineligible for the readers exercised by the fixture. When the system needs a shorter prompt, it builds a summary and recent tail from eligible history. The public fixture records 16 eligible turns, keeps a four-turn tail in the compacted view, and checks that the separate private turn is absent from search and recurring-issue review. [Ledger implementation](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/memory/context_ledger.py#L136-L295) · [Ledger fixture](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v630_context_ledger_and_growth_engine.py#L48-L81)

<figure class="kunling-figure" id="weflow-harness-context-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-context-ledger.svg" alt="The ledger classifies incoming turns, retains full turns and selects eligible records for a compacted view or for recurring-issue review." loading="lazy" decoding="async"></div>
<figcaption><strong>Follow the stored history and the shorter view.</strong> Compaction produces a separate view. The eligibility flag controls the readers shown here. <a href="figures/weflow-harness-context-ledger.svg">Full-size SVG</a> · <a href="figures/weflow-harness-context-ledger.drawio">Editable Draw.io source</a></figcaption>
</figure>

In another fixture, five threads share the same SQLite quota key with a limit of two. Exactly two reservations succeed and three are declined. The registry opens an immediate SQLite transaction around the reservation's read and write. Another test step creates a scheduled record and passes an ambiguous timeout to reconciliation. With no remote publication identifier, the fixture records a manual-check status. A local quota reservation or schedule row establishes the state of the local record. Confirming an external delivery requires its own receipt. [Quota transaction](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/growth_registry.py#L211-L247) · [Concurrency and timeout fixture](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v630_context_ledger_and_growth_engine.py#L84-L115)

<figure class="kunling-figure" id="weflow-harness-v650-ops-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-harness-v650-ops.svg" alt="Two evidence paths cover browser fixtures, a Windows and Ubuntu CI configuration, and a local SQLite quota test whose timeout is marked for manual review." loading="lazy" decoding="async"></div>
<figcaption><strong>Read each result at the level where it was produced.</strong> The browser and CI rows describe how to replay and verify fixtures. The native quota test describes a local reservation and reconciliation outcome. <a href="figures/weflow-harness-v650-ops.svg">Full-size SVG</a> · <a href="figures/weflow-harness-v650-ops.drawio">Editable Draw.io source</a></figcaption>
</figure>

The checked-in workflow configures Windows and Ubuntu jobs to compare exported fixtures, run the Python tests and browser engine tests, and build the public showcase. To verify a particular remote run, inspect its job results on the matching commit. To evaluate response time, deployment behavior, or actual message delivery, use evidence from the relevant operating environment. [Workflow configuration at the same snapshot](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/.github/workflows/ci.yml#L9-L50)

[WeFlow project overview](projects/weflow-harness.html) · [Five-stage browser lab](https://1235357.github.io/weflow-harness/) · [Engineering journal](blog.html)
