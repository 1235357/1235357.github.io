---
title: "Agent Continue Ch. 03 - The bridge is up. Where did the request stop?"
category: "Agents & MCP"
domain: "agent-continue-diagnostics"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Agent Continue
  - L1-L6 Diagnostics
  - Reboot Recovery
  - Self-Test
  - Windows Task Scheduler
  - Revocation
---

<a id="agent-continue-ch-03-l1l6-reboot-recovery-ladder-bounded-5s-extself-test"></a>

# Agent Continue Ch. 03 — The bridge is up. Where did the request stop?

After signing in to Windows again, the extension cannot complete a request. The local bridge answers `/readyz` with HTTP 200. The extension's status request returns HTTP 403 with `invalid_extension_token`. The two signals can coexist. The first shows that the process answered a local readiness request. The second identifies a browser pairing problem. Use the normal pairing flow to recover the connection, then check tool execution separately. This trace follows Agent Continue v5.9.1. [Local readiness handler](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L3631-L3647) · [Extension status handler](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L3286-L3292)

<a id="1-the-l1l6-targeted-reboot-recovery-ladder"></a>

## Find what each layer can establish

The connection screen observes browser permissions and local reachability. The bridge reports five kinds of state, from the device to revocation. Start with the layer that accounts for the particular failure you observed. [Connection checks](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/connect.js#L1819-L1868) · [Bridge diagnostic fields](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L665-L725)

<figure class="kunling-figure" id="ac-l1-l6-recovery-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-l1-l6-reboot-ladder.svg" alt="Six checks distinguish browser permissions, local process readiness, transport, identity, tools, and revocation. A failed pairing check has a different next step from a failed tool check or an active operator pause." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1. Six checks, three different next steps.</strong> For the pairing example, read local readiness at L2 and identity at L4. For an authenticated request, look at the tool and pause states before interpreting the result. <a href="figures/ac-l1-l6-reboot-ladder.svg">Open full-size SVG</a> · <a href="figures/ac-l1-l6-reboot-ladder.drawio">Editable Draw.io source</a></figcaption>
</figure>

| Layer | What to inspect | What the signal can establish |
| :--- | :--- | :--- |
| L1 · Browser | Extension state and its optional loopback access | The browser can attempt its local connection. |
| L2 · Device | The Windows bridge and its `/readyz` reply | The local process answers and reports readiness. |
| L3 · Transport | The channel actually selected by the client | Whether the bridge reports that channel ready. |
| L4 · Identity | The extension status reply or the selected channel's authorization state | Whether the request reaches the bridge with an accepted identity. |
| L5 · Tools | A harmless `echo` and `windows_status` round trip | The self-test received the tool results along its loopback path. |
| L6 · Revocation | The operator pause state and revocation checks | Whether pause or revoked access stops the call. |

<a id="2-why-immutable-versioned-releases-5s-extself-test-close-the-upgrade-race"></a>

## Run the check that answers the next question

After the extension is paired, the built-in self-test tries a real loopback exchange. It checks a harmless echo and the Windows status result. It also checks selected behaviors for authorization, sessions and pause. Public discovery is a separate check and can be skipped when a public endpoint is inactive. [Probe implementation](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1090-L1112) · [Diagnostic result](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1377-L1396)

The implementation sets deadlines on individual requests and reports the elapsed time for the sequence. A local test expects a successful run under five seconds. That result gives the team a test target. Observed times depend on the individual probes, the active endpoint and the host. [Probe deadlines](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1134-L1206) · [Timing assertion for the local fixture](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/bridge.test.mjs#L2549-L2564)

If a process fails to start just after an upgrade, inspect the installed version and the active release pointer. The installer stages versioned program files so a launch can read a complete release without observing individual files being overwritten. A healthy startup and an authorized tool call still need their own checks. [Release manager](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs)

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Diagnose a different combination of signals

The laptop has restarted and the user has signed in. Local readiness returns 200 and the extension status request succeeds. The tool call stops with HTTP 423, and the diagnostic view reports an operator pause at L6. Which action fits this evidence?

<details>
<summary>Check yourself</summary>

The local process is responding and the extension is paired. HTTP 423 and the L6 pause state point to the operator's stop action. Retain the pause. Once the operator chooses to resume, use the self-test to check tool execution independently.

</details>

[Return to the Windows policy decision](blog-ac-02-security-relay.html) · [Versioned troubleshooting guide](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/docs/TROUBLESHOOTING.md)
