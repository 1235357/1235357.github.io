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

You sign back into Windows after a restart, and your browser assistant refuses to run commands. Reinstalling the whole desktop helper feels tempting—until you ask the local service two quick questions. First: "Are you awake?" It answers yes (`HTTP 200`). Second: "Do you recognize this browser?" It answers no (`HTTP 403`).

The desktop helper is healthy; only the browser pairing token went stale. Reinstalling would tear down a working service to fix a missing handshake. Organizing health checks into six additive layers (**L1–L6**) maps each failure signal to the smallest fix that leaves working lower layers alone.

<a id="1-the-l1l6-targeted-reboot-recovery-ladder"></a>

## Six Additive Probes, Minimal Fixes

Walk L1 through L6 in order and stop at the first failure. The diagram below traces how each check narrows the fault—routing a live local service (`L2 = 200`) plus a rejected browser token (`L4 = 403`) straight to browser re-pairing, while keeping a deliberate Kill Switch lock (`L6 = 423`) untouched.

<figure class="kunling-figure" id="ac-l1-l6-recovery-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-l1-l6-reboot-ladder.svg" alt="Six checks distinguish browser permissions, local process readiness, transport, identity, tools, and revocation. A failed pairing check has a different next step from a failed tool check or an active operator pause." loading="eager" decoding="async"></div>
<figcaption>Six additive recovery layers: a live local daemon (L2 HTTP 200) paired with a rejected token (L4 HTTP 403) points straight to browser re-pairing instead of reinstall, while L6 HTTP 423 preserves an intentional pause. <a href="figures/ac-l1-l6-reboot-ladder.svg">SVG →</a> · <a href="figures/ac-l1-l6-reboot-ladder.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-why-immutable-versioned-releases-5s-extself-test-close-the-upgrade-race"></a>

## L1–L6 Signal & Recovery Table

| Layer | Probe | Failure Signal | Targeted Fix |
| --- | --- | --- | --- |
| **L1 · Browser** | Extension permissions | Loopback blocked | Grant localhost access |
| **L2 · Device** | `GET /readyz` | Connection refused | Check logon task and release pointer |
| **L3 · Transport** | Relay or stdio channel | Channel down | Inspect the active client channel |
| **L4 · Identity** | `GET /ext/status` | `403 invalid_extension_token` | Re-pair browser (keep daemon running) |
| **L5 · Tools** | `POST /ext/self-test` | `echo`/`windows_status` fails | Inspect probe detail and local policy |
| **L6 · Revocation** | Kill Switch | HTTP `423` paused | **Preserve pause** until resumed |

Two design choices keep these probes dependable after an upgrade or crash. First, each release lives in its own immutable folder so a half-copied update cannot race with Windows logon startup at L2. Second, every check inside `POST /ext/self-test` carries its own timeout so diagnostics finish within a 5-second budget on local loopback fixtures instead of hanging forever.

You can trace the table locally without private infrastructure: take any three probe results—say `/readyz = 200`, `/ext/status = 200`, and `POST /ext/self-test` failing only on `windows_status`—and you immediately know browser permissions, local process startup, and pairing all passed, so the fault sits inside L5 policy or tool execution.

## Tracing a request through Agent Continue {#applied-in-my-project-agent-continue-v591}

I created Agent Continue at Spartina Technology; in release `v5.9.1`, the browser popup and local HTTP bridge expose all six L1–L6 probes, while the release manager stages immutable build directories so startup checks never read partial files.

The 5-second self-test budget is verified on local loopback fixtures rather than live remote relays, whose latency depends on external networks. For the shared local policy check behind L5, see [Chapter 2](blog-ac-02-security-relay.html); for how failed upgrades roll back without losing older releases, continue to [Chapter 4](blog-ac-04-rollback-evidence.html).

- Overview: [Agent Continue brief](projects/agent-continue.html) and [6-layer showcase](agent-continue.html).
- Implementation and tests: L1–L6 probe handlers in [`connect.js`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/connect.js#L1819-L1868) and [`streamable-http-server.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L665-L725), 5-second local budget assertions in [`bridge.test.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/bridge.test.mjs#L2549-L2564), immutable release staging in [`release-manager.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs), and runbook notes in [`TROUBLESHOOTING.md`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/docs/TROUBLESHOOTING.md).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What if L2 and L4 pass, yet tool calls hit 423? {#quick-unseen-self-check}

Suppose that after a reboot, `/readyz` returns `200` and `/ext/status` succeeds, yet tool calls hit HTTP `423` with L6 paused. Should you restart the daemon or re-pair the browser?

<details>
<summary>Check yourself</summary>
<p>Neither—L2 and L4 are healthy. Preserve the deliberate L6 Kill Switch pause until the operator explicitly resumes, then run <code>POST /ext/self-test</code> to verify L5.</p>
</details>
