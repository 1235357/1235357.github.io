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

# Agent Continue Ch. 03 — The Bridge Is Up. Where Did the Request Stop?

After Windows sign-in, `/readyz` returns HTTP `200`, yet `/ext/status` returns HTTP `403 invalid_extension_token`. Reinstalling wastes time—the daemon is alive, and only browser pairing failed.

Additive health layers (**L1–L6**) map every failure signal to the smallest exact fix without resetting healthy lower layers.

<a id="1-the-l1l6-targeted-reboot-recovery-ladder"></a>

## Six Additive Probes, Minimal Fixes

Walk L1 through L6 in order and stop at the first failure:

<figure class="kunling-figure" id="ac-l1-l6-recovery-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-l1-l6-reboot-ladder.svg" alt="Six checks distinguish browser permissions, local process readiness, transport, identity, tools, and revocation. A failed pairing check has a different next step from a failed tool check or an active operator pause." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Six layers, targeted recovery.</strong> L2 HTTP 200 + L4 HTTP 403 routes straight to browser re-pairing (not reinstall), while L6 HTTP 423 preserves an intentional pause. <a href="figures/ac-l1-l6-reboot-ladder.svg">SVG →</a> · <a href="figures/ac-l1-l6-reboot-ladder.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-why-immutable-versioned-releases-5s-extself-test-close-the-upgrade-race"></a>

## L1–L6 Signal & Recovery Table

| Layer | Probe | Failure Signal | Targeted Fix |
| --- | --- | --- | --- |
| **L1 · Browser** | Extension permissions | Loopback blocked | Grant localhost access |
| **L2 · Device** | `GET /readyz` | Connection refused | Check logon task & release pointer |
| **L3 · Transport** | Relay / stdio channel | Channel down | Inspect active client channel |
| **L4 · Identity** | `GET /ext/status` | `403 invalid_extension_token` | Re-pair browser (keep daemon) |
| **L5 · Tools** | `POST /ext/self-test` | `echo`/`windows_status` fails | Inspect probe detail & policy |
| **L6 · Revocation** | Kill Switch | HTTP `423` paused | **Preserve pause** until resumed |

Immutable versioned release directories prevent L2 startup races, while per-request deadlines keep `POST /ext/self-test` bounded (under 5s in local fixtures).

## Tracing a request through Agent Continue {#applied-in-my-project-agent-continue-v591}

In [Agent Continue v5.9.1](projects/agent-continue.html) ([Showcase](agent-continue.html)), [`connect.js`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/connect.js#L1819-L1868) and [`streamable-http-server.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L665-L725) expose L1–L6 probes, [`bridge.test.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/bridge.test.mjs#L2549-L2564) checks the 5s local budget, and [`release-manager.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs) stages immutable builds; see [Ch 02](blog-ac-02-security-relay.html) and [Troubleshooting](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/docs/TROUBLESHOOTING.md).

Spartina Technology release `v5.9.1`; the 5s budget reflects local loopback fixtures rather than live remote relay latencies.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check yourself {#quick-unseen-self-check}

**Scenario:** After reboot, `/readyz` returns 200 and `/ext/status` succeeds, yet tool calls hit HTTP 423 with L6 paused. Should you restart or re-pair?

<details>
<summary>Check yourself</summary>
<p>Neither—L2 and L4 are healthy. Preserve the deliberate L6 Kill Switch pause until the operator resumes, then run <code>POST /ext/self-test</code> to verify L5.</p>
</details>
