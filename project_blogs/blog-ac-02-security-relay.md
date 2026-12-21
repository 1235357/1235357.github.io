---
title: "Agent Continue Ch. 02 - Where should a desktop tool request be checked?"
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

<a id="agent-continue-ch-02-mv3-scheduler-gemini-consent-guard-26-tool-unified-security-gate"></a>

# Agent Continue Ch. 02 — Where Should a Desktop Tool Request Be Checked?

Imagine you let an AI assistant control your mouse and keyboard at 9 a.m. while debugging a form. At noon, you switch desktop control off before stepping into a meeting. At 1 p.m., the assistant—still holding the tool list it loaded that morning—asks to click a button through a local terminal pipe. If permission is checked only when the tool list is loaded, or only on incoming web requests, that afternoon click still executes.

A transport only moves bytes from one process to another. Whether a request arrives over a hosted web relay (**HTTP**) or a local standard input/output (**stdio**) pipe, **execution policy has to run at the final local handler** and re-read current disk settings on every call.

<a id="1-unified-26-tool-18-8-security-gate-paired-gemini-consent-guard"></a>

## One Local Gate Across All Transports

Agent Continue separates browser page guards from desktop execution policy so neither layer has to guess what the other saw:

- **Shared local policy gate**: Both relayed HTTP and managed stdio pass every Model Context Protocol (**MCP**) call into `security.evaluateToolCall`. It re-reads the policy file on disk, checks the global pause switch first, and evaluates the `8` optional Computer Use tools separately from the `18` core tools.
- **Browser consent guard**: Inside web chat pages, the Manifest V3 (**MV3**) extension only auto-confirms a card when visible paired Deny and Allow buttons appear on the same card; higher-risk prompts stay human-only.

The diagram below shows both paths meeting at the Windows evaluator: browser card checks stay inside the page, while relayed HTTP and local stdio converge on the same pause and capability check before any desktop tool runs.

<figure class="kunling-figure" id="ac-security-relay-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-mv3-gemini-guard-26tools.svg" alt="The browser checks page consent separately. Relayed HTTP and managed stdio requests reach a shared Windows tool policy, which applies pause and Computer Use settings." loading="eager" decoding="async"></div>
<figcaption>Relayed HTTP and managed stdio both converge on the Windows policy evaluator (global pause first, tool capability second), while browser card consent remains an independent check. <a href="figures/ac-mv3-gemini-guard-26tools.svg">SVG →</a> · <a href="figures/ac-mv3-gemini-guard-26tools.drawio">Draw.io →</a></figcaption>
</figure>

<a id="why-the-18-core-8-toggleable-computer-use-split-matters"></a>

<a id="2-browser-mv3-hardening-solving-prosemirror-react-18-gemini-banner-traps"></a>

## Evaluation Order Matrix

Because every call re-reads the policy file in the same fixed order, you can predict the outcome of any desktop tool request in three rows—even without a running bridge:

| Pause State | Computer Use | Handler Decision |
| :---: | :---: | --- |
| **Paused** | On or Off | **Blocked at pause gate** (checked first) |
| Active | **Off** | **Denied (`computer_use_disabled`)** via fresh disk read |
| Active | **On** | Runs path/command checks and writes to the shared audit log |

To test the logic locally with a toy script or on paper, hold a two-field policy JSON (`{"paused": false, "computerUse": false}`) next to a cached tool name (`desktop_click`). Changing `computerUse` from `true` to `false` on disk must flip the next call from allowed to `computer_use_disabled` without restarting the client or refreshing its tool list.

## How Agent Continue checks a request {#applied-in-my-project-agent-continue-v591}

I created Agent Continue at Spartina Technology; in release `v5.9.1`, both the HTTP bridge and the desktop stdio host call the same local policy evaluator before running a tool, while the hosted relay forwards keepalives statelessly without storing desktop keys.

The source links below verify local handler enforcement and browser card guards on one machine, whereas hosted relay uptime and latency require live deployment metrics. Next, [Chapter 3](blog-ac-03-l1-l6-recovery.html) explains how to pinpoint which layer stopped a request after a reboot, and you can experiment with similar policy boundaries in the [Systems Lab](browser-rag/systems-lab.html).

- Overview: [Agent Continue brief](projects/agent-continue.html) and [6-layer showcase](agent-continue.html).
- Implementation: shared gate in [`mcp-security.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/mcp-security.mjs#L256-L268), called from [`streamable-http-server.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1422-L1452) and [`windows-full-mcp.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/native/desktop-commander/windows-full-mcp.mjs#L2293-L2317).
- Browser and relay boundaries: Gemini consent guard in [`content.js`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/content.js#L475-L530) and stateless forwarding in [`relay-core.mjs`](https://github.com/Spartina-Technology/agent-continue-relay/blob/be035dbf76c194f887c75ddccf5f662e4da93997/src/relay-core.mjs#L88-L101).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What if a cached tool runs after desktop control is turned off? {#quick-unseen-self-check}

Walk through this example: a client caches desktop tools at 9 a.m. At noon you pause the bridge and switch Computer Use off. At 1 p.m. the client calls a desktop tool over stdio. What stops it before you lift the pause, and what stops it right after?

<details>
<summary>Check yourself</summary>
<p>The pause gate blocks it first. Lifting only the pause lets the call reach the capability gate, which re-reads disk policy and denies it with <code>computer_use_disabled</code>.</p>
</details>
