---
title: "WeFlow-Harness Ch. 03 — 34→11 RoleToolPruner, AST Merge Gates & 0-Token SOP Enforcement"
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
  - MCP Security
  - AST Merge Gate
  - Prefix Cache
  - LoopForge SOP
---

# WeFlow-Harness Ch. 03 — 34→11 `RoleToolPruner`, AST Merge Gates & 0-Token SOP Enforcement

> **Interactive workbench:** Step through the `34 -> 11` tool-schema pruner and prefix-cache stability simulator in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).

Start with two failures that show up the moment a multi-agent runtime grows past a handful of tools.

First, **prompt-only read-only boundaries do not hold.** If you hand a read-only reviewer agent all `34` JSON-RPC MCP tool schemas (including `git_commit`, `shell_exec`, and `publish_post`) and simply add *"Do not call write tools"* in the system prompt, one adversarial input or confused tool-call loop will eventually invoke a mutating tool—and exposing `34` tool definitions wastes thousands of prompt tokens per turn while destabilizing KV prefix caches.

Second, **LLM self-reported "tests passed" is not verification.** In freeform coding loops, a worker can edit two Python modules in a worktree, leave a broken import or subtle syntax error in an untouched sibling file, and confidently report `"All changes verified cleanly."`

Inspired by LoopForge's 5-layer SOP and DeepSeek Harness's prefix-stable request anatomy, **WeFlow-Harness (`v6.5.0`)** enforces both boundaries **outside the model**: a deterministic `RoleToolPruner` physically removes write schemas before the model ever sees them (`34 -> 11` pure-read tools), and a **0-token Python AST merge gate** inspects every worktree diff before code can touch the integration branch.

---

## 1. `RoleToolPruner` (`34 -> 11`) & Prefix-Cache-Safe Tool Ordering

Read **Figure 1** to trace how a tool request passes through schema pruning, prefix-stable ordering, and worktree AST verification:

<figure class="kunling-figure" id="weflow-tool-pruner-ast-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-tool-pruner-ast-gate.svg" alt="WeFlow-Harness RoleToolPruner projecting 34 registered MCP tools down to 11 pure-read tools for reviewer roles before LLM inference, maintaining sorted prefix-cache-safe tool order, and gating worktree merges with a 0-token Python AST import and syntax checker" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Deterministic <code>34 → 11</code> <code>RoleToolPruner</code> &amp; 0-Token AST Merge Gate.</strong> Read-only roles never receive mutating tool schemas, tool lists stay deterministically sorted to preserve KV prefix caches, and every worktree merge must clear deterministic AST and secret scans. <a href="figures/weflow-tool-pruner-ast-gate.svg">Open full-size SVG →</a> · <a href="figures/weflow-tool-pruner-ast-gate.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Why `read_only_tools_only` Must Run Before Any Tool-Count Early Exit

During an internal audit we caught a subtle ordering bug in naive tool pruners: if a pruner has an early-exit shortcut like `if len(tools) <= 20: return tools` *before* checking `read_only_tools_only`, then any compact server with `18` tools (including `delete_file`) skips the read-only filter completely!

WeFlow enforces strict fail-closed ordering:
1. **Role projection first (`WEFLOW_PURE_READ_TOOLS`):** If a role is marked `read_only_tools_only = True` (e.g., cold reviewer, verifier, or triage scout), filter strictly against the `11` verified `readOnlyHint=True` tools (`34 -> 11`), regardless of total tool count.
2. **Deterministic alphabetical sort (`prefix_hash`):** Sort the surviving tool schemas canonically so the LLM's system prompt + `tools[]` prefix hashes identically across turns—preserving **>99% KV-cache prefix reuse** instead of re-prefilling `12,000+` tokens every step!
3. **Runtime dispatch re-check:** Even if a caller crafts a raw JSON-RPC `tools/call` naming a pruned write tool, the MCP server rejects it with `-32601 / FORBIDDEN_FOR_ROLE` before touching disk.

| Gate Layer | Cost in LLM Tokens | What It Checks | Action on Failure |
| :--- | :---: | :--- | :--- |
| **`RoleToolPruner` projection** | **`0` tokens** | `readOnlyHint == True` + role allowlist (`34 -> 11`) | Mutating schemas physically omitted from `tools[]` |
| **Canonical prefix sort** | **`0` tokens** | Stable tool & section ordering (`Runtime Context` appended at tail) | Prevents silent KV-cache invalidation across multi-turn steps |
| **AST & import merge gate** | **`0` tokens** | `ast.parse()` + cross-module symbol check + secret regex scan on worktree diff | Blocks worktree merge before `main` or integration branch is touched |
| **5-Layer SOP verification** | **`0` tokens** | Required receipt files, test exit codes, zero unverified claims | Rejects `"done"` transitions that lack runnable evidence |

---

## 2. Worked Example: Catching a Cross-File Breakage at Zero Token Cost

Suppose Worker A edits `weflow/rag/engine.py` in an isolated Git worktree and renames `build_rbac_clause()` to `compile_role_sql()`, forgetting that `weflow/mcp_server.py` imports `build_rbac_clause`.

- **Without an AST merge gate:** Worker A's local unit test for `rag/engine.py` passes, Worker A reports `[done]`, and `main` breaks on import.
- **With WeFlow's `git_pool` AST gate:** Before merging the worktree, a pure-stdlib Python check parses every `.py` file in the candidate tree (`ast.parse`), verifies imported top-level symbols across modified modules, scans for secret prefixes (`sk-`, `ghp_`, `AKIA`), and rejects the merge in `< 120 ms` with exact file + line diagnostics (`weflow/mcp_server.py:42: unresolved import build_rbac_clause`)—zero LLM tokens spent!

---

## 3. Honest Boundary & Unseen Diagnostic Self-Check (`学习观`)

**Honest boundary:** Static AST checks catch syntax errors, broken top-level imports, and forbidden patterns instantly, but they cannot prove runtime semantic correctness (such as an off-by-one SQL limit or a subtle async race condition). AST gates are a *floor* that runs alongside—never instead of—behavioral unit and integration tests.

> **Unseen transfer check:** An engineer writes a tool pruner for a 15-tool database MCP server (`10` read queries, `5` `DROP/UPDATE` tools):
> ```python
> def prune_tools(tools, role):
>     if len(tools) <= 20:
>         return tools
>     if role.read_only:
>         return [t for t in tools if t.read_only_hint]
>     return tools
> ```
> What happens when a `read_only` auditor agent connects to this 15-tool server, and how do you fix the control flow?
>
> *Check yourself:* Because `len(tools) == 15 <= 20`, the function returns early **before** checking `role.read_only`, handing all 5 `DROP/UPDATE` tools to the read-only auditor! Fix: always execute the `role.read_only` security filter **first** (and enforce the exact same check inside the server's `tools/call` dispatcher).
