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

# WeFlow-Harness: Which Tools Can an Assistant See?

Imagine handing an AI reviewer four tools—two that only read data, and two that schedule meetings or send chat messages—and setting the session to read-only. Now suppose the tool filter has a handy shortcut: "If the list already has 20 tools or fewer, return it right away." Because 4 is less than 20, the shortcut exits before the read-only filter ever runs, and a read-only reviewer quietly receives write tools.

A similar surprise happens when two coding agents edit separate files in parallel Git worktrees. Branch A adds a required third argument to `calc(a, b)` in one file; Branch B adds a brand-new call `calc(1, 2)` in another file. Git merges both branches with zero line conflicts, yet the code crashes as soon as it runs. Deterministic checks that cost zero language-model tokens catch both mistakes before prompts or merges proceed.

<a id="1-roletoolpruner-34-11-prefix-cache-safe-tool-ordering"></a>

## Safety Filters Before Optimization Shortcuts

Hiding write tools from a read-only role is a **safety rule**; shrinking a long tool list to save prompt tokens is only an optimization. Run the read-only allowlist intersection unconditionally first—keeping the original tool order intact so prompt prefix caches stay warm—and return an empty list `[]` (fail closed) whenever no verified read-only registry is supplied.

The diagram below walks through both zero-token checks: across the top, the read-only filter trims four candidate Model Context Protocol (**MCP**) tools down to two before the 20-tool size threshold is checked; across the bottom, Python Abstract Syntax Tree (**AST**) inspection flags the stale two-argument call before Git integrates the branch.

<figure class="kunling-figure" id="weflow-tool-pruner-ast-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-tool-pruner-ast-gate.svg" alt="Two independent test cases. In the first, the read-only filter reduces a four-tool list to two entries before the size check. In the second, a Git integration checks a Python call against the updated function signature before merging." loading="eager" decoding="async"></div>
<figcaption>Two zero-token gates: read-only filtering runs before the 20-tool shortcut to trim four tools down to two (top), and Python AST inspection catches a stale two-argument call after a parallel branch adds a third required parameter (bottom). <a href="figures/weflow-tool-pruner-ast-gate.svg">SVG →</a> · <a href="figures/weflow-tool-pruner-ast-gate.drawio">Draw.io →</a></figcaption>
</figure>

<a id="why-read_only_tools_only-must-run-before-any-tool-count-early-exit"></a>

## Boundary Matrix & Cross-File AST Trace

**1. Tool Pruner (simulated with `threshold = 20` and 4 candidates: `get_current_time`, `forge_org_brief`, `schedule_create`, `weflow_wechat_send`):**

| Input Mode | Returned Tools | Rule |
| --- | --- | --- |
| `read_only=True`, registry given | `get_current_time`, `forge_org_brief` | Filtered before the `4 <= 20` size shortcut |
| `read_only=True`, registry `None` | `[]` | Fail closed when no verified allowlist exists |

<a id="2-worked-example-catching-a-cross-file-breakage-at-zero-token-cost"></a>

**2. Cross-File AST Gate (simulated across two Git worktrees):**

| Branch Event | Git Rebase | Python AST Gate |
| --- | --- | --- |
| Branch A: `calc(a, b)` → `calc(a, b, tax)` | Clean | Passes |
| Branch B: adds `calc(1, 2)` in new file | Clean | **`AST_SEMANTIC_REJECTED`** (2 ≠ 3 args) |

Static AST inspection catches direct top-level call mismatches without burning LLM tokens, though dynamic argument unpacking (`*args` / `**kwargs`) still requires runtime tests.

## How WeFlow chooses which tools to show {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's tool pruner and concurrent Git coordinator (`6a967e3`, 34 MCP tools with 11 read-only). I built the local test fixtures and interactive pruner view so anyone can verify both gates offline without live chat services. Try toggling read-only modes in the [Systems Lab Pruner](browser-rag/systems-lab.html#sl-cell-pruner), or run both regression checks locally:

```bash
python -m pytest -q tests/test_v620_agent_first_mcp_scheduler.py::test_role_tool_pruner_pre_early_return_and_negative_inventory
python -m pytest -q tests/test_weflow_v44_phase_f.py::test_v44_concurrent_git_ast_semantic_gate
```

These tests verify discovery-time pruning and static argument counts; protecting real writes still requires runtime authorization at the tool handler itself.

- Overview and implementation: [WeFlow-Harness brief](projects/weflow-harness.html), pre-exit pruning in [`context_cache.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/orchestration/context_cache.py#L110-L139), and the AST merge gate in [`concurrent_coordinator.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/git_pool/concurrent_coordinator.py#L23-L109).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What if a registry is missing or a call unpacks arguments? {#quick-unseen-self-check}

Trace two edge cases: a read-only reviewer passes 3 tools with no allowlist registry supplied; in a separate merge, one branch calls `format_event(*fields)` after another branch adds a required parameter to `format_event`. What happens in each case?

<details>
<summary>Check yourself</summary>
<p>The pruner fails closed to <code>[]</code> until a read-only registry is supplied. The AST gate skips dynamic <code>*fields</code> unpacking, so catching that argument mismatch requires a behavioral integration test.</p>
</details>
