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

An operator turns off Computer Use at noon, yet a client cached the tool list at 9 a.m. and invokes a desktop click over managed stdio. If policy lives only in HTTP middleware or discovery, that stale call executes unchecked.

Transports move bytes; **execution policy must run at the final local handler**, reloading current disk state on every call across both HTTP and stdio.

<a id="1-unified-26-tool-18-8-security-gate-paired-gemini-consent-guard"></a>

## One Local Gate Across All Transports

- **Local Execution Gate**: Relayed HTTP and managed stdio both invoke `security.evaluateToolCall`, reloading disk policy, enforcing the global pause first, then toggling `8` optional Computer Use tools separately from `18` core tools.
- **Browser Consent Guard**: Inside chat pages, confirmation cards require paired visible Deny/Allow controls on the same card while high-risk prompts stay human-only.

<figure class="kunling-figure" id="ac-security-relay-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-mv3-gemini-guard-26tools.svg" alt="The browser checks page consent separately. Relayed HTTP and managed stdio requests reach a shared Windows tool policy, which applies pause and Computer Use settings." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Two transports, one decision point.</strong> Relayed HTTP and stdio meet at the Windows evaluator (pause first, capability second); browser card consent stays independent. <a href="figures/ac-mv3-gemini-guard-26tools.svg">SVG →</a> · <a href="figures/ac-mv3-gemini-guard-26tools.drawio">Draw.io →</a></figcaption>
</figure>

<a id="why-the-18-core-8-toggleable-computer-use-split-matters"></a>

<a id="2-browser-mv3-hardening-solving-prosemirror-react-18-gemini-banner-traps"></a>

## Evaluation Order Matrix

| Pause State | Computer Use | Handler Decision |
| :---: | :---: | --- |
| **Paused** | On or Off | **Blocked at pause gate** (checked first) |
| Active | **Off** | **Denied (`computer_use_disabled`)** via fresh disk read |
| Active | **On** | Runs path/command checks + shared audit log |

## How Agent Continue checks a request {#applied-in-my-project-agent-continue-v591}

In [Agent Continue v5.9.1](projects/agent-continue.html) ([Showcase](agent-continue.html)), [`streamable-http-server.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1422-L1452) and [`windows-full-mcp.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/native/desktop-commander/windows-full-mcp.mjs#L2293-L2317) call [`mcp-security.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/mcp-security.mjs#L256-L268), [`content.js`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/content.js#L475-L530) guards Gemini cards, and the [relay](https://github.com/Spartina-Technology/agent-continue-relay/blob/be035dbf76c194f887c75ddccf5f662e4da93997/src/relay-core.mjs#L88-L101) forwards keepalives statelessly; see [Systems Lab](browser-rag/systems-lab.html) and [Ch 03](blog-ac-03-l1-l6-recovery.html).

Spartina Technology release `v5.9.1`; source links verify local handler enforcement, whereas hosted relay telemetry requires live deployment metrics.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check yourself {#quick-unseen-self-check}

**Scenario:** A client caches desktop tools at 9 a.m. At noon the operator pauses the bridge and disables Computer Use. At 1 p.m. the client calls a desktop tool over stdio. What stops it before and after lifting the pause?

<details>
<summary>Check yourself</summary>
<p>The pause gate blocks it first. Lifting only the pause lets the call reach the capability gate, which reloads disk policy and denies it with <code>computer_use_disabled</code>.</p>
</details>
