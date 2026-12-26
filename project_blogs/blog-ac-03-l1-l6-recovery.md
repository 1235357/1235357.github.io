---
title: "Agent Continue Ch. 03 - The bridge is up. Where did the request stop?"
category: "Agents & MCP"
domain: "agent-continue-diagnostics"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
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

# Agent Continue Ch. 03 — The Bridge Is Up. Where Did the Request Stop?

After a Windows restart, the browser can reach Agent Continue, but your command fails. You have two clues. The bridge, a small program on your computer, answers `GET /readyz` with `200`. The same bridge answers `GET /ext/status` with `403 invalid_extension_token`.

Which part would you repair? The first reply tells you the program started. The second tells you it rejected the browser’s pairing token. Pair the browser again, then repeat the second check. You can leave the running bridge alone.

<a id="1-the-l1l6-targeted-reboot-recovery-ladder"></a>

## Where does the request stop?

Follow the arrows from the browser to the tool. At each step, ask what had to work for that reply to reach you. If the browser never reached the bridge, for example, the bridge couldn’t have sent back a `403`.

<figure class="kunling-figure" id="ac-l1-l6-recovery-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-l1-l6-reboot-ladder.svg" alt="Six checks distinguish browser permissions, local process readiness, transport, identity, tools, and revocation. A failed pairing check has a different next step from a failed tool check or an active operator pause." loading="eager" decoding="async"></div>
<figcaption>Compare the paths for a rejected token (L4) and a deliberate pause (L6). Only one calls for pairing the browser again. <a href="figures/ac-l1-l6-reboot-ladder.svg">SVG →</a> · <a href="figures/ac-l1-l6-reboot-ladder.excalidraw">Excalidraw →</a></figcaption>
</figure>

<a id="2-why-immutable-versioned-releases-5s-extself-test-close-the-upgrade-race"></a>

## Six checks and what to do next (L1–L6)

| Layer | Probe | Failure Signal | Targeted Fix |
| --- | --- | --- | --- |
| **L1 · Browser** | Extension permissions | Loopback blocked | Grant localhost access |
| **L2 · Device** | `GET /readyz` | Connection refused | Check logon task and release pointer |
| **L3 · Transport** | Relay or stdio channel | Channel down | Inspect the active client channel |
| **L4 · Identity** | `GET /ext/status` | `403 invalid_extension_token` | Re-pair browser (keep daemon running) |
| **L5 · Tools** | `POST /ext/self-test` | `echo`/`windows_status` fails | Inspect probe detail and local policy |
| **L6 · Revocation** | Kill Switch | HTTP `423` paused | **Preserve pause** until resumed |

## Try a different failure

This time both requests return `200`. You run `POST /ext/self-test`. The bridge echoes your message, but `windows_status` fails. Would pairing the browser again help?

The echo already made the round trip. Start with the failed tool’s report at L5. Check whether local policy allows that tool and whether it returned an execution error. The two successful requests alone couldn’t have told you which tool failed.

## Tracing a request through Agent Continue {#applied-in-my-project-agent-continue-v591}

I built Agent Continue at Spartina Technology. In `v5.9.1`, the browser popup and the Windows bridge expose these six checks. Each self-test has a timeout so a stalled tool can’t leave you waiting indefinitely.

The local tests use a five-second budget on the same computer. To measure how long a remote user waits, time the request through the relay as well. Another timing problem appears when Windows starts the bridge during an update. [Chapter 4](blog-ac-04-rollback-evidence.html) follows the two files that decide which version starts.

- Overview: [Agent Continue brief](projects/agent-continue.html) and [connection guide](https://spartina-technology.github.io/agent-continue/#ac-steps-title).
- Implementation and tests: L1–L6 probe handlers in [`connect.js`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/connect.js#L1819-L1868) and [`streamable-http-server.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L665-L725), 5-second local budget assertions in [`bridge.test.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/bridge.test.mjs#L2549-L2564), immutable release staging in [`release-manager.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs), and runbook notes in [`TROUBLESHOOTING.md`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/docs/TROUBLESHOOTING.md).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What if L2 and L4 pass, yet tool calls hit 423? {#quick-unseen-self-check}

Suppose that after a reboot, `/readyz` returns `200` and `/ext/status` succeeds, yet tool calls hit HTTP `423` with L6 paused. Should you restart the daemon or re-pair the browser?

<details>
<summary>Check yourself</summary>
<p>Neither—L2 and L4 are healthy. Preserve the deliberate L6 Kill Switch pause until the operator explicitly resumes, then run <code>POST /ext/self-test</code> to verify L5.</p>
</details>
