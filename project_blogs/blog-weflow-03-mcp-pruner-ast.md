---
title: "WeFlow-Harness: Which Tools Can an Assistant See?"
category: "Agents & MCP"
domain: "mcp-tool-pruning-and-ast-gates"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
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

You ask an assistant to review a meeting plan. It can check the time, read a team brief, schedule a meeting and send a message. You set the session to read-only. Which tools should appear?

You’d expect the first two. Here’s how all four could slip through. Imagine a function that shortens long tool lists. Its first line says, “If there are 20 tools or fewer, return the list.” With four tools, the function returns before it even looks at the reviewer’s permissions.

<a id="1-roletoolpruner-34-11-prefix-cache-safe-tool-ordering"></a>

## Which check has to run first?

First, look up the tools the reviewer can use. Walk through the original list in order, keeping only the names on that list of approved tools. If the list of approvals is missing, return an empty list. Now it’s safe to check whether the remaining list needs shortening.

Follow the top row of the diagram with your finger. Where would you put the shortcut? The bottom row shows a second example where an early success can hide a mistake.

<figure class="kunling-figure" id="weflow-tool-pruner-ast-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-tool-pruner-ast-gate.svg" alt="Two independent test cases. In the first, the read-only filter reduces a four-tool list to two entries before the size check. In the second, a Git integration checks a Python call against the updated function signature before merging." loading="eager" decoding="async"></div>
<figcaption>Above, four tools become two. Below, two changes merge cleanly but leave a Python call one argument short. <a href="figures/weflow-tool-pruner-ast-gate.svg">SVG →</a> · <a href="figures/weflow-tool-pruner-ast-gate.drawio">Draw.io →</a></figcaption>
</figure>

<a id="why-read_only_tools_only-must-run-before-any-tool-count-early-exit"></a>

## Try the same four tools twice

In this example the four names are `get_current_time`, `forge_org_brief`, `schedule_create` and `weflow_wechat_send`. Keep the size limit at 20. Change just one thing between runs: whether the reviewer has a list of approved tools.

| Input Mode | Returned Tools | Rule |
| --- | --- | --- |
| `read_only=True`, registry given | `get_current_time`, `forge_org_brief` | Filtered before the `4 <= 20` size shortcut |
| `read_only=True`, registry `None` | `[]` | Fail closed when no verified allowlist exists |

<a id="2-worked-example-catching-a-cross-file-breakage-at-zero-token-cost"></a>

## A second example: two edits that break each other

Imagine two developers working in separate Git worktrees. One changes a price calculation to require a tax rate. The other adds a call to the old function in a different file. Git can combine both edits because they touch different lines. What will Python do with the result?

| Branch Event | Git Rebase | Python AST Gate |
| --- | --- | --- |
| Branch A: `calc(a, b)` → `calc(a, b, tax)` | Clean | Passes |
| Branch B: adds `calc(1, 2)` in new file | Clean | **`AST_SEMANTIC_REJECTED`** (2 ≠ 3 args) |

Read the merged code as Python would. The definition requires three arguments. The call supplies two. WeFlow checks this by parsing the code into an abstract syntax tree (AST), a representation that lets it find the definition and count the arguments in a direct call. You can spot this mistake before running the function. What if the arguments come from a list whose length changes at runtime?

## How WeFlow chooses which tools to show {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built the tool filter and Git coordinator. At commit `6a967e3`, 11 of 34 Model Context Protocol (MCP) tools were read-only. I built the local test fixtures and the [interactive tool filter](browser-rag/systems-lab.html#sl-cell-pruner). Toggle read-only mode there to see which names disappear. To check both examples from the WeFlow repository, run these tests:

```bash
python -m pytest -q tests/test_v620_agent_first_mcp_scheduler.py::test_role_tool_pruner_pre_early_return_and_negative_inventory
python -m pytest -q tests/test_weflow_v44_phase_f.py::test_v44_concurrent_git_ast_semantic_gate
```

Removing a tool from the menu changes what the assistant sees. A client might still remember the tool’s name. [Agent Continue](blog-ac-02-security-relay.html) follows a cached request to the point where the computer decides whether to run it.

- Overview and implementation: [WeFlow-Harness brief](projects/weflow-harness.html), pre-exit pruning in [`context_cache.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/orchestration/context_cache.py#L110-L139), and the AST merge gate in [`concurrent_coordinator.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/git_pool/concurrent_coordinator.py#L23-L109).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What if a registry is missing or a call unpacks arguments? {#quick-unseen-self-check}

Trace two edge cases: a read-only reviewer passes 3 tools with no allowlist registry supplied; in a separate merge, one branch calls `format_event(*fields)` after another branch adds a required parameter to `format_event`. What happens in each case?

<details>
<summary>Check yourself</summary>
<p>The pruner fails closed to <code>[]</code> until a read-only registry is supplied. The AST gate skips dynamic <code>*fields</code> unpacking, so catching that argument mismatch requires a behavioral integration test.</p>
</details>
