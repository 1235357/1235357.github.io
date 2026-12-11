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

# Agent Continue Ch. 02 — Where should a desktop tool request be checked?

An operator turns off Computer Use. The same request could arrive through an HTTP relay or a managed tunnel. The transport helps the request reach Windows. The Windows bridge still has to decide whether the requested tool may run. This chapter follows that decision in Agent Continue v5.9.1. [Versioned release source](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/README.md)

<a id="1-unified-26-tool-18-8-security-gate-paired-gemini-consent-guard"></a>

## Follow one request to the Windows policy

Say an assistant requests a registered Computer Use tool while the local setting is off. In the Streamable HTTP handler, the Windows process calls `security.evaluateToolCall` before it runs the tool. The standard installed stdio entry point used by the managed OpenAI tunnel calls the same guard. The guard refreshes its policy from disk, checks for an operator pause, then checks the Computer Use setting. [HTTP handler](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1422-L1452) · [stdio handler](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/native/desktop-commander/windows-full-mcp.mjs#L2293-L2317) · [Policy evaluation](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/mcp-security.mjs#L256-L268)

<figure class="kunling-figure" id="ac-security-relay-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-mv3-gemini-guard-26tools.svg" alt="The browser checks page consent separately. Relayed HTTP and managed stdio requests reach a shared Windows tool policy, which applies pause and Computer Use settings." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1. From transport to a Windows policy decision.</strong> Read the two transport paths and follow them to the shared guard. Find the two conditions that stop the example on this page. Browser consent is shown separately. <a href="figures/ac-mv3-gemini-guard-26tools.svg">Open full-size SVG</a> · <a href="figures/ac-mv3-gemini-guard-26tools.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="why-the-18-core-8-toggleable-computer-use-split-matters"></a>

### Compare discovery with the decision to run

| Operator state and request | Decision at the Windows handler |
| :--- | :--- |
| Bridge is paused and the request reaches the tool guard. | Stop at the pause check, before checking the requested capability. |
| Bridge is active. Computer Use is off. An already-listed desktop tool is requested. | Decline with `computer_use_disabled`. The guard reads current policy even if the client listed tools earlier. |
| Bridge is active. Computer Use is on. A desktop tool is requested. | Continue through the applicable policy and tool checks. The result of the tool call still needs its own evidence. |

The release describes 18 core tools and eight optional Computer Use tools. The tool list helps clients choose a capability. The call handler still enforces the current setting on each request. Both standard handlers write audit outcomes through the shared implementation. [Release capabilities](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/README.md#L108-L120) · [Tool list filtering](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/native/desktop-commander/windows-full-mcp.mjs#L893-L909) · [Audit handling](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1431-L1453)

<a id="2-browser-mv3-hardening-solving-prosemirror-react-18-gemini-banner-traps"></a>

## Keep browser consent tied to the visible action

The browser extension can encounter ordinary page controls alongside a confirmation. For a Gemini confirmation card, the extension checks that the approval belongs to that card and screens the action for high-risk language. If the action calls for human consent, leave it with the user. That browser decision is separate from the Windows guard on a requested tool. [Browser confirmation handling](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/content.js#L475-L530)

The Cloudflare relay forwards traffic to the bridge. Its WebSocket auto-response handles keepalive traffic. Account usage and operating cost require evidence from the deployment. [Relay keepalive handling](https://github.com/Spartina-Technology/agent-continue-relay/blob/be035dbf76c194f887c75ddccf5f662e4da93997/src/relay-core.mjs#L88-L101)

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Predict the decision after a setting changes

A client lists its tools in the morning while Computer Use is enabled. The operator pauses the bridge and disables Computer Use during lunch. In the afternoon the client asks for a previously listed desktop tool through the managed stdio tunnel. Which condition stops it first? What changes when the operator lifts the pause but leaves Computer Use disabled?

<details>
<summary>Check yourself</summary>

The paused bridge stops the first call at the pause check. After the pause is lifted, the same request reaches the capability check and is denied because Computer Use remains disabled. The earlier list describes what was visible at the time. The guard decides using the policy in force when the call arrives.

</details>

[Try the illustrative policy trace](browser-rag/systems-lab.html) · [Continue with bridge diagnosis](blog-ac-03-l1-l6-recovery.html)
