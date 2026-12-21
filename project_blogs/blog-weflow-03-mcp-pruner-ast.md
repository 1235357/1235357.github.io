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

Pass four tools—two read-only, two write-capable—to a read-only reviewer. If your pruner short-circuits whenever `len(tools) <= 20`, the read-only filter never executes and write tools leak into the prompt.

In parallel Git worktrees, two agents can edit separate files cleanly with zero line conflicts yet still break call-site arity. Deterministic zero-token gates catch both bugs before shortcuts or merges run.

<a id="1-roletoolpruner-34-11-prefix-cache-safe-tool-ordering"></a>

## Safety Filters Before Optimization Shortcuts

Capability restriction is a **safety invariant**; list-size pruning is merely an optimization. Run read-only intersection unconditionally first (preserving input order for prompt prefix caches) and fail closed to `[]` when no read-only registry exists.

<figure class="kunling-figure" id="weflow-tool-pruner-ast-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-tool-pruner-ast-gate.svg" alt="Two independent test cases. In the first, the read-only filter reduces a four-tool list to two entries before the size check. In the second, a Git integration checks a Python call against the updated function signature before merging." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Two zero-token gates.</strong> Top: read-only intersection runs before the 20-tool shortcut, trimming 4 tools to 2. Bottom: Python AST inspection rejects a stale 2-arg call after a parallel branch adds a 3rd required arg. <a href="figures/weflow-tool-pruner-ast-gate.svg">SVG →</a> · <a href="figures/weflow-tool-pruner-ast-gate.drawio">Draw.io →</a></figcaption>
</figure>

<a id="why-read_only_tools_only-must-run-before-any-tool-count-early-exit"></a>

## Boundary Matrix & Cross-File AST Trace

**1. Tool Pruner (`threshold = 20`, 4 candidates: `get_current_time`, `forge_org_brief`, `schedule_create`, `weflow_wechat_send`):**

| Input Mode | Returned Tools | Rule |
| --- | --- | --- |
| `read_only=True`, registry given | `get_current_time`, `forge_org_brief` | Filtered before `4 <= 20` exit |
| `read_only=True`, registry `None` | `[]` | Fail-closed without verified allowlist |

<a id="2-worked-example-catching-a-cross-file-breakage-at-zero-token-cost"></a>

**2. Cross-File AST Gate (Two Git Worktrees):**

| Branch Event | Git Rebase | Python AST Gate |
| --- | --- | --- |
| Branch A: `calc(a, b)` → `calc(a, b, tax)` | Clean | Passes |
| Branch B: adds `calc(1, 2)` in new file | Clean | **`AST_SEMANTIC_REJECTED`** (2 ≠ 3 args) |

AST checks catch direct top-level calls at zero token cost; dynamic `*args`/`**kwargs` unpacking still needs runtime tests.

## How WeFlow chooses which tools to show {#applied-in-my-project-weflow-harness}

In [WeFlow-Harness](projects/weflow-harness.html) (`6a967e3`, 34 MCP tools / 11 read-only), [`context_cache.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/orchestration/context_cache.py#L110-L139) enforces pre-exit pruning and [`concurrent_coordinator.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/git_pool/concurrent_coordinator.py#L23-L109) runs the AST merge gate. Explore [Systems Lab Pruner](browser-rag/systems-lab.html#sl-cell-pruner) or run:

```bash
python -m pytest -q tests/test_v620_agent_first_mcp_scheduler.py::test_role_tool_pruner_pre_early_return_and_negative_inventory
python -m pytest -q tests/test_weflow_v44_phase_f.py::test_v44_concurrent_git_ast_semantic_gate
```

Core pruner/coordinator design by Yingda Yu and contributors; my fixtures validate discovery pruning and static arity locally—write protection still requires runtime dispatch authorization.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check yourself {#quick-unseen-self-check}

**Scenario:** A read-only reviewer passes 3 tools with no registry. Separately, a branch calls `format_event(*fields)` after another branch adds a required parameter. What happens?

<details>
<summary>Check yourself</summary>
<p>The pruner fails closed to <code>[]</code> until a read-only registry is supplied. The AST gate skips <code>*fields</code> unpacking, so catching that arity mismatch requires a behavioral integration test.</p>
</details>
