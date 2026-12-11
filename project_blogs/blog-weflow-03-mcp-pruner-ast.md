---
title: "WeFlow-Harness: Which Tools Can an Assistant See?"
category: "Agents & MCP"
domain: "mcp-tool-pruning-and-ast-gates"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - RoleToolPruner
  - MCP
  - AST Merge Gate
---

<a id="weflow-harness-ch-03-3411-roletoolpruner-ast-merge-gates-0-token-sop-enforcement"></a>

# WeFlow-Harness: Which tools can an assistant see?

A reviewer asks an assistant what tools it can use. The candidate list contains four tools. Two read information and two can change state. The list is short enough to skip relevance ranking, but the reviewer's read-only restriction still applies. In WeFlow, that restriction is checked first. A separate check runs when the coding worktree is ready to merge. It can catch a Python call that no longer matches its function, even when Git can combine the files. Both examples come from tests in the same public snapshot. [WeFlow public source at 6a967e3](https://github.com/1235357/weflow-harness/tree/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c)

<a id="1-roletoolpruner-34-11-prefix-cache-safe-tool-ordering"></a>

## Filter the candidate list before considering its size

The Model Context Protocol (MCP) lets a server describe the tools a client can discover and call. The repository's server test counts 34 registered tools. Its registry explicitly marks 11 names with a read-only hint. These are counts for that snapshot. The pruner starts with the candidate list its caller supplies. In read-only mode, it keeps the candidates that also appear in the read-only registry, then checks the list size and query. The returned order follows the input order. [Server fixture](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v630_context_ledger_and_growth_engine.py#L118-L139) · [Registry](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/mcp_server.py#L25-L40) · [Pruner](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/orchestration/context_cache.py#L110-L139)

<figure class="kunling-figure" id="weflow-tool-pruner-ast-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-tool-pruner-ast-gate.svg" alt="Two independent test cases. In the first, the read-only filter reduces a four-tool list to two entries before the size check. In the second, a Git integration checks a Python call against the updated function signature before merging." loading="eager" decoding="async"></div>
<figcaption><strong>Two checks on two different inputs.</strong> The top row selects tool names for a model request. The bottom row checks the files in a candidate Git integration. <a href="figures/weflow-tool-pruner-ast-gate.svg">Full-size SVG</a> · <a href="figures/weflow-tool-pruner-ast-gate.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="why-read_only_tools_only-must-run-before-any-tool-count-early-exit"></a>

### See what the reviewer receives

The test passes `get_current_time`, `forge_org_brief`, `schedule_create`, and `weflow_wechat_send`. The query asks for a tool inventory and the size threshold is 20. Changing the registry input changes the result. [Tool inventory fixture](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v620_agent_first_mcp_scheduler.py#L76-L104)

| Fixture input | Tool names returned |
| --- | --- |
| Read-only mode, registry supplied | `get_current_time`, `forge_org_brief` |
| Read-only mode, registry missing | Empty list |

This experiment tests the candidate list. In the public JSON-RPC handler, discovery applies annotations and dispatch looks up the registered tool name. If an application needs read-only execution, it must authorize operations at the point where they run. A shorter candidate list can reduce the schema text to send. The test measures the names returned and makes no inference about cache hit rates. The [browser exercise](browser-rag/systems-lab.html#sl-cell-pruner) lets you inspect a separate illustrative list without starting the Python runtime. [JSON-RPC handler](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/mcp_server.py#L798-L828)

<a id="2-worked-example-catching-a-cross-file-breakage-at-zero-token-cost"></a>

## Follow a function change across two worktrees

Two agents change different files. A **worktree** is a checked-out copy of a branch that lets its owner work in a separate directory. In the public integration test, the first agent updates `calc(a, b)` to require `tax` and integrates that change. The second agent adds `calc(1, 2)` in another file. Git can rebase the second change because the edits do not touch the same lines. Running the combined code would fail because the function now requires three arguments. The coordinator parses the Python syntax tree, compares the changed call with the function definition, and returns `AST_SEMANTIC_REJECTED` before the fast-forward merge. [Two-worktree test](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_weflow_v44_phase_f.py#L56-L81) · [Static check](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/git_pool/concurrent_coordinator.py#L23-L58) · [Integration order](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/git_pool/concurrent_coordinator.py#L91-L109)

The check recognizes direct calls to uniquely named top-level functions and compares the arguments it can see. It skips calls that unpack positional or keyword arguments. A runtime test is needed to establish which arguments an unpacked call receives or whether a function returns the right value. The coordinator can run a supplied verification command before integration.

Run the two named test cases in the public checkout after installing its development dependencies.

```bash
python -m pytest -q tests/test_v620_agent_first_mcp_scheduler.py::test_role_tool_pruner_pre_early_return_and_negative_inventory
python -m pytest -q tests/test_weflow_v44_phase_f.py::test_v44_concurrent_git_ast_semantic_gate
```

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Diagnose two changes in a new repository

A documentation reviewer has three candidate tools and no read-only registry. In a separate Git worktree, a contributor updates a call to `format_event(*fields)` after another contributor changes the function's signature. What will each check conclude, and what would you verify next?

<details>
<summary>Check yourself</summary>
<p>With read-only mode on, the caller receives an empty tool list. Before restoring any names, verify which of the allowed handlers are read-only. The AST gate skips the unpacked call because it cannot determine the number of arguments from that expression. Use a behavioral test with the actual values of <code>fields</code> to verify the call after integration.</p>
</details>
