---
title: "Agent Continue Ch. 02 - Where should a desktop tool request be checked?"
category: "Agents & MCP"
domain: "agent-continue-security"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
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

At 9 a.m. you let an assistant click through a form on your computer. At noon you turn off desktop control. At 1 p.m. the assistant still has the morning’s list of tools, and it asks to click again. Should you have to restart the assistant to stop that click?

The list tells the assistant what it could do at 9 a.m. To decide what it can do at 1 p.m., the program about to move the mouse reads your settings again.

<a id="1-unified-26-tool-18-8-security-gate-paired-gemini-consent-guard"></a>

## Two routes to the same mouse

A web client can send a request through an HTTP relay. A local client can write it to a process through standard input and read the reply from standard output (stdio). A rule that lives only on the web route would miss the local request.

- **Shared local policy gate**: Both relayed HTTP and managed stdio pass every Model Context Protocol (**MCP**) call into `security.evaluateToolCall`. It re-reads the policy file on disk, checks the global pause switch first, and evaluates the `8` optional Computer Use tools separately from the `18` core tools.
- **Browser consent guard**: Inside web chat pages, the Manifest V3 (**MV3**) extension only auto-confirms a card when visible paired Deny and Allow buttons appear on the same card; higher-risk prompts stay human-only.

Trace each route in the diagram until you reach the Windows process. That’s where a change you made at noon can stop a click at 1 p.m.

<figure class="kunling-figure" id="ac-security-relay-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-mv3-gemini-guard-26tools.svg" alt="The browser checks page consent separately. Relayed HTTP and managed stdio requests reach a shared Windows tool policy, which applies pause and Computer Use settings." loading="eager" decoding="async"></div>
<figcaption>Relayed HTTP and managed stdio both converge on the Windows policy evaluator (global pause first, tool capability second), while browser card consent remains an independent check. <a href="figures/ac-mv3-gemini-guard-26tools.svg">SVG →</a> · <a href="figures/ac-mv3-gemini-guard-26tools.excalidraw">Excalidraw →</a></figcaption>
</figure>

<a id="why-the-18-core-8-toggleable-computer-use-split-matters"></a>

<a id="2-browser-mv3-hardening-solving-prosemirror-react-18-gemini-banner-traps"></a>

## What happens to the click?

Read the first column before the second. A pause stops every tool. If the bridge is running, the next check depends on which tool the client requested.

| Pause State | Computer Use | Handler Decision |
| :---: | :---: | --- |
| **Paused** | On or Off | **Blocked at pause gate** (checked first) |
| Active | **Off** | **Denied (`computer_use_disabled`)** via fresh disk read |
| Active | **On** | Runs path/command checks and writes to the shared audit log |

To test the logic locally with a toy script or on paper, hold a two-field policy JSON (`{"paused": false, "computerUse": false}`) next to a cached tool name (`desktop_click`). Changing `computerUse` from `true` to `false` on disk must flip the next call from allowed to `computer_use_disabled` without restarting the client or refreshing its tool list.

## How Agent Continue checks a request {#applied-in-my-project-agent-continue-v591}

In Agent Continue `v5.9.1`, I used the same Windows policy check for both routes. The hosted relay forwards keepalive messages without storing desktop keys.

Try changing a permission in the [Systems Lab](browser-rag/systems-lab.html). If a request fails even with permission enabled, [Chapter 3](blog-ac-03-l1-l6-recovery.html) shows how to tell a pairing problem from a paused bridge.

- Overview: [Agent Continue brief](projects/agent-continue.html) and [connection guide](https://spartina-technology.github.io/agent-continue/#ac-steps-title).
- Implementation: shared gate in [`mcp-security.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/mcp-security.mjs#L256-L268), called from [`streamable-http-server.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1422-L1452) and [`windows-full-mcp.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/native/desktop-commander/windows-full-mcp.mjs#L2293-L2317).
- Browser and relay boundaries: Gemini consent guard in [`content.js`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/content.js#L475-L530) and stateless forwarding in [`relay-core.mjs`](https://github.com/Spartina-Technology/agent-continue-relay/blob/be035dbf76c194f887c75ddccf5f662e4da93997/src/relay-core.mjs#L88-L101).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What if a cached tool runs after desktop control is turned off? {#quick-unseen-self-check}

Now change one detail. At noon you also pause the entire bridge. The assistant asks to click over stdio at 1 p.m. You lift the pause and it tries again. Which check stops each attempt?

<details>
<summary>Check yourself</summary>
<p>The pause gate blocks it first. Lifting only the pause lets the call reach the capability gate, which re-reads disk policy and denies it with <code>computer_use_disabled</code>.</p>
</details>
