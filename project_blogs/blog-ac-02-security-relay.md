---
title: "Agent Continue Ch. 02 — MV3 Scheduler, Gemini Consent Guard & 26-Tool Unified Security Gate"
category: "Agents & MCP"
domain: "agent-continue-security"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Agent Continue
  - MV3 Extension
  - Gemini Consent Guard
  - Unified Security Gate
  - OpenAI Tunnel
  - Cloudflare Workers
---

# Agent Continue Ch. 02 — MV3 Scheduler, Gemini Consent Guard & 26-Tool Unified Security Gate

> **Interactive workbench:** Trace how both HTTP relay and OpenAI Tunnel stdio requests pass through the shared `mcp-security.mjs` Kill Switch and Computer Use consent gate in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).

Start with the single most dangerous security vulnerability we ever caught in **Agent Continue**—and remember *how* we caught it.

All unit tests were green. Our HTTP `/mcp` server enforced Bearer OAuth 2.1 tokens, a disk-backed `paused` Kill Switch (`HTTP 423`), a toggleable Computer Use allowlist, path guards, and redacted `audit.jsonl` logging. Yet during a zero-context cold audit, a fresh reviewer traced the **default path** used by ChatGPT / Your Dot: **OpenAI Official Tunnel (`stdio`) -> `windows-full-mcp.mjs`**. Because `windows-full-mcp.mjs` ran over `stdio` rather than HTTP `/mcp`, it **bypassed `mcp-security.mjs` and `audit.jsonl` completely!**

At the exact same time, browser-side automation in Gemini surfaced a second subtle failure: Gemini's `remy-confirmation-card` and `gem-banner` DOM nodes share button classes with outer toolbar controls—meaning a naive *"click Allow"* selector could either accidentally click an unrelated toolbar button or approve a high-risk destructive prompt!

Chapter 02 explains how **Agent Continue `v5.9.1`** eliminated both classes of failure by unifying all **26 tools (`18 core + 8 toggleable Computer Use`)** behind one disk-synced fail-closed `mcp-security.mjs` gate across both transports, and locking Gemini consent behind paired visible `Deny + Allow` DOM invariants.

---

## 1. Unified 26-Tool (`18 + 8`) Security Gate & Paired Gemini Consent Guard

Read **Figure 1** to trace the browser MV3 boundary and the dual-transport server security funnel:

<figure class="kunling-figure" id="ac-security-relay-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-mv3-gemini-guard-26tools.svg" alt="Agent Continue v5.9.1 security architecture showing MV3 paired Deny plus Allow Gemini gem-banner consent guard, highRiskActionOptionPattern deny precedence, unified mcp-security.mjs gate shared by both Cloudflare Workers OAuth 2.1 HTTP relay and OpenAI Tunnel stdio, and 18 core versus 8 toggleable Computer Use tools" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — MV3 Paired Consent Guard &amp; Dual-Transport Unified 26-Tool Security Gate.</strong> Both Cloudflare Workers OAuth 2.1 HTTPS and OpenAI Official Tunnel stdio execute the exact same <code>mcp-security.mjs</code> policy file, Kill Switch, and redacted <code>audit.jsonl</code> logger. <a href="figures/ac-mv3-gemini-guard-26tools.svg">Open full-size SVG →</a> · <a href="figures/ac-mv3-gemini-guard-26tools.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Why the `18 Core + 8 Toggleable Computer Use` Split Matters

| Tool Group | Count | Examples | Execution Requirement | Toggleable Independently? |
| :--- | :---: | :--- | :--- | :---: |
| **Core Headless Tools** | **`18`** | `windows_status`, PowerShell exec, file read/write, PTY, `ssh_exec`, `research_ssh` | Runs headlessly even on locked screen / SSH jump-host | Always gated by Kill Switch + path/shell guard |
| **Computer Use UIA Tools** | **`8`** | `desktop_screenshot`, `desktop_list_windows`, `desktop_focus_window`, `desktop_ui_tree`, `desktop_mouse`, `desktop_keyboard`, `desktop_clipboard`, `desktop_browser_open` | Requires unlocked interactive Windows desktop session | **Yes — `computerUseEnabled` defaults fail-closed on corrupt policy!** |

Look at the exact fail-closed policy synchronization inside `bridge/mcp-security.mjs`:
- If `policy.json` is missing, truncated, or contains invalid JSON, `syncPolicyFromDisk()` sets **`paused = true`** and **`computerUseEnabled = false`**—never falling back to *"allow all"*!
- Both the HTTP `/mcp` handler (Cloudflare Workers / Tailscale OAuth 2.1) and the `stdio` handler (`windows-full-mcp.mjs` for OpenAI Tunnel) call the **exact same** `authorizeToolCall(toolName, args)` function and write redacted JSONL entries to `audit.jsonl`.

---

## 2. Browser MV3 Hardening: Solving ProseMirror, React 18 & Gemini Banner Traps

Automating real web AI UIs (`ChatGPT`, `Your Dot`, `Gemini`, `Claude`) inside a Manifest V3 extension breaks naive `element.click()` scripts for four concrete browser-engine reasons:

1. **MAIN vs. ISOLATED world drift:** ProseMirror / React 18+ editors reject synthetic `isTrusted = false` events or drop edits made from the extension's `ISOLATED` world unless committed through controlled input/clipboard dispatch (`editor-commit.js`).
2. **Paired `Deny + Allow` sibling guard (`gem-banner`):** Before auto-clicking a routine tool confirmation in Gemini, the content script verifies that a **visible paired `Deny` button and `Allow` button** share the exact same confirmation card container *and* that `highRiskActionOptionPattern` (CAPTCHA, payment, credential entry, destructive shell/merge actions) does **not** match—otherwise it refuses to click and hands control to the human.
3. **Receipt-boundary deduplication (`receiptBoundaryToken`):** Hydration glitches where `data-message-id === null` temporarily appear during SPA navigation used to cause duplicate prompt sends; anchoring each scheduled turn to a deterministic boundary token stops double-commits completely.
4. **Zero-idle-cost Cloudflare Workers Relay:** Using Cloudflare Durable Objects' WebSocket Hibernation API (`setWebSocketAutoResponse('ping', 'pong')`), 25-second keepalive heartbeats stay under `< 5%` of free-tier quota while preserving a persistent OAuth 2.1 URL across Windows reboots.

---

## 3. Honest Boundary & Unseen Diagnostic Self-Check (`学习观`)

**Honest boundary:** Unifying `mcp-security.mjs` closes the stdio-vs-HTTP bypass, and DPAPI (`ProtectedData`) encrypts bridge tokens at rest under the current Windows user profile. However, any local process running *as the same logged-in Windows user* can still inspect user-owned files—the security boundary protects against **remote/unauthenticated network callers and prompt-injected web agents**, not a compromised local OS account.

> **Unseen transfer check:** A developer adds a new `desktop_record_video` tool to `windows-full-mcp.mjs` (the OpenAI Tunnel stdio entrypoint) and tests it locally with `computerUseEnabled = false`. Because they forgot to add `'desktop_record_video'` to `COMPUTER_USE_TOOLS` in `mcp-security.mjs`, the tool executes even when Computer Use is disabled.
> 1. What architectural flaw allowed an unlisted tool to default to allowed?
> 2. How should a fail-closed registry prevent new UI tools from ever shipping unguarded?
>
> *Check yourself:* (1) Relying on a manually maintained denylist/subset without a **default-deny manifest check** lets newly added tools bypass the `computerUseEnabled` guard. (2) Every registered tool must declare an explicit capability tier (`core` vs `computer_use`) in one shared registry validated by a CI parity test (`len(CORE) == 18`, `len(COMPUTER_USE) == 8`, and `registered_tools == CORE | COMPUTER_USE`), failing closed if an undeclared tool appears.
