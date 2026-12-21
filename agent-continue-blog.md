<a id="designing-agent-continue-v591-6-layer-health-diagnostics-multi-channel-relays-and-security-unified-mcp-control"></a>

# Agent Continue v5.9.1: What a Connected Badge Can Tell You

You restart your Windows laptop in the morning. The status badge in your browser turns green—the extension reached a process listening on your computer. You ask your assistant to read a local file, and the request still fails.

What turned the badge green? A program on your computer answered. You still need to know which program answered and whether it can run your command.

Try a quick diagnosis. Suppose the Windows helper is running and the network is fine, but the browser lost its pairing after the restart. Would restarting the Linux machine help?

No. The browser needs to pair with the helper again. Now change one detail. Pairing succeeds, but the operator has paused commands. Pairing again would leave the pause in place.

I built six checks (L1–L6) into Agent Continue to tell these cases apart. The self-test (`POST /ext/self-test`) respects the pause. Requests from the browser over HTTP and from local tools over standard input and output (stdio) pass through the same Windows permission check.

The diagram below traces those four boundaries from left to right: the Chrome Manifest V3 (**MV3**) browser scheduler talks to localhost health probes, while relayed web traffic and local stdio commands converge on one Windows policy gate before touching desktop tools or OpenSSH routes.

<figure class="kunling-figure" id="agent-continue-architecture-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-system-architecture.svg" alt="Browser scheduling, local bridge diagnostics, and Windows tool authorization. HTTP and managed stdio requests use the shared Windows policy evaluator." loading="eager" decoding="async"></div>
<figcaption>Four separate boundaries in Agent Continue: browser scheduling talks to localhost diagnostics, while relayed HTTP and managed stdio converge on one Windows policy gate before touching desktop tools or OpenSSH routes. <a href="figures/agent-continue-system-architecture.svg" download="agent-continue-system-architecture.svg">SVG →</a> · <a href="figures/agent-continue-system-architecture.drawio" download="agent-continue-system-architecture.drawio">Draw.io →</a></figcaption>
</figure>

## Subsystem Contracts & Prototype Anti-Patterns

Each numbered node in the architecture owns one narrow promise—from preventing double-clicks in the browser to encrypting local admin secrets with the Windows Data Protection API (**DPAPI**) so keys are never stored in plaintext.

<div class="subsystem-table-wrap" role="region" aria-label="Agent Continue architecture subsystem decomposition">
<table class="subsystem-table">
<thead><tr><th>Node</th><th>Subsystem</th><th>Contract</th><th>Failure Prevented</th></tr></thead>
<tbody>
<tr><td><span class="step-badge">1</span></td><td><strong>MV3 Scheduler &amp; Consent Guard</strong></td><td>UUID <code>receiptBoundaryToken</code> + paired Deny/Allow check</td><td>Double-submits &amp; blind auto-clicks</td></tr>
<tr><td><span class="step-badge">2</span></td><td><strong>Port Probe &amp; Targeted Reboot</strong></td><td>Scans <code>127.0.0.1:39140..39150</code> <code>/readyz</code> vs <code>/ext/status</code></td><td>Port collisions &amp; blind reinstalls</td></tr>
<tr><td><span class="step-badge">3</span></td><td><strong>HTTP Relay &amp; Managed Stdio</strong></td><td>Configured Worker HTTP relay + pinned stdio tunnel</td><td>Conflating relay drops with local death</td></tr>
<tr><td><span class="step-badge">4</span></td><td><strong>Policy Gate &amp; <code>/ext/self-test</code></strong></td><td>Shared <code>mcp-security.mjs</code> + loopback <code>echo</code>/<code>windows_status</code></td><td>HTTP-only guards &amp; false greens</td></tr>
<tr><td><span class="step-badge">5</span></td><td><strong>26-Tool Host &amp; DPAPI</strong></td><td><code>18 core</code> shell/file/PTY/SSH + 8 toggleable Computer Use; DPAPI</td><td>Unscoped UIA clicks &amp; plaintext keys</td></tr>
<tr><td><span class="step-badge">6</span></td><td><strong>OpenSSH Jump-Host</strong></td><td>Forwards Windows <code>ssh-agent</code> over named routes only</td><td>Exposing private GPU nodes publicly</td></tr>
</tbody>
</table>
</div>

<a id="why-five-common-prototype-shortcuts-break-in-real-sessions"></a>

Early prototypes often look fine in a single demo tab, then break the first time a port is busy or a client connects over stdio instead of HTTP:

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">Safer design</p>
    <p class="compare-title">Shared local policy gate, dynamic ports, and L1–L6 probes</p>
    <p>Both HTTP and stdio re-read disk policy on every call, probes scan <code>39140..39150</code>, and an active backup tunnel waits 120 seconds before retiring.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">What breaks first</p>
    <p class="compare-title">HTTP-only auth, blind clicks, fixed port 39140, instant teardown</p>
    <p>Local stdio bypasses HTTP middleware, naive clickers hit destructive buttons, port 39140 collides with another app, and early teardown drops in-flight calls.</p>
  </div>
</div>

<a id="dual-transport-120s-stand-down-cooldown-targeted-reboot-ladder"></a>

## Dual Transports & 120s Backup Stand-Down

Different AI clients reach your Windows machine in different ways: desktop apps speak over a local managed stdio pipe, while web chats call a hosted Cloudflare Worker relay over OAuth-scoped HTTPS. If the primary relay blips and an automatic Quick Tunnel backup takes over, killing that backup the instant the primary comes back can cut active tool calls in half.

The figure below shows how both transports enter the bridge separately, and how an active backup tunnel stays warm for a 120-second stand-down window after the primary route recovers.

<figure class="kunling-figure" id="agent-continue-transport-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-transport-recovery.svg" alt="Managed stdio and public HTTP enter the Windows bridge through separate routes. When the primary route recovers, a configured automatic Quick Tunnel backup can stay warm for a delay." loading="eager" decoding="async"></div>
<figcaption>Managed stdio and public HTTP enter the Windows bridge through separate channels; when the primary relay returns, an active Quick Tunnel backup stays warm for 120 seconds before retiring so in-flight requests can finish. <a href="figures/agent-continue-transport-recovery.svg" download="agent-continue-transport-recovery.svg">SVG →</a> · <a href="figures/agent-continue-transport-recovery.drawio" download="agent-continue-transport-recovery.drawio">Draw.io →</a></figcaption>
</figure>

<div class="subsystem-table-wrap" role="region" aria-label="Agent Continue transport and failover subsystem decomposition">
<table class="subsystem-table">
<thead><tr><th>Node</th><th>Transport Component</th><th>Contract</th><th>Failure Prevented</th></tr></thead>
<tbody>
<tr><td><span class="step-badge">1</span></td><td><strong>Managed Stdio Tunnel</strong></td><td>Inherits <code>AC_BRIDGE_POLICY_FILE</code> without installer secrets</td><td>Secret leaks &amp; HTTP 409 init errors</td></tr>
<tr><td><span class="step-badge">2</span></td><td><strong>Worker HTTP Relay</strong></td><td>Forwards OAuth-scoped HTTPS traffic to local bridge</td><td>Quick Tunnel URL churn across reboots</td></tr>
<tr><td><span class="step-badge">3</span></td><td><strong>Windows DPAPI Custody</strong></td><td><code>ProtectedData::Protect(..., CurrentUser)</code> at rest</td><td>Plaintext admin keys on disk</td></tr>
<tr><td><span class="step-badge">4</span></td><td><strong>Logon Startup Task</strong></td><td><code>AtLogOn</code> Scheduled Task + startup fallback</td><td>Missing daemon after reboot</td></tr>
<tr><td><span class="step-badge">5</span></td><td><strong>Self-Test &amp; 120s Timer</strong></td><td>Bounded probes + delayed backup teardown</td><td>Premature teardown &amp; unverified greens</td></tr>
<tr><td><span class="step-badge">6</span></td><td><strong>Channel-Isolated Setup</strong></td><td>Separate ChatGPT / Gemini-Claude / CLI tabs</td><td>Cross-channel setup alarms</td></tr>
</tbody>
</table>
</div>

<a id="inside-the-bounded-5s-post-extself-test-shared-security-gate"></a>

## Loopback Self-Test & L1–L6 Triage Ladder

To replace guesswork with direct evidence, `POST /ext/self-test` runs four loopback checks against `127.0.0.1` under per-request timeouts (staying within a 5-second budget in local test fixtures):

| Probe (`POST /ext/self-test`) | Signal | What It Proves |
| --- | --- | --- |
| Unauthenticated MCP call | HTTP `401` | Missing credentials are rejected |
| Authorized `echo` + `windows_status` | Nonce + status | A live local tool round trip works |
| Unknown session ID | HTTP `404` | Stale sessions fail closed |
| Paused bridge check | HTTP `423` | The Kill Switch locks identity and tools |
| No public endpoint configured | `publicDiscovery.skipped` | Local checks make no claim about remote relays |

The sequence below shows the order those probes run and how an unconfigured remote endpoint stays explicitly marked as skipped rather than silently green.

<figure class="kunling-figure" id="agent-continue-selftest-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-l1-l6-selftest.svg" alt="The loopback self-test checks authorization, unknown sessions, an echo and status call, optional discovery, and pause behavior. It reports elapsed time." loading="eager" decoding="async"></div>
<figcaption>Probe sequence inside <code>POST /ext/self-test</code>: reject unauthenticated (401) and unknown-session (404) calls, run live <code>echo</code> and <code>windows_status</code> checks, honor HTTP 423 pause locks, and mark unconfigured remote discovery as skipped. <a href="figures/agent-continue-l1-l6-selftest.svg">SVG →</a> · <a href="figures/agent-continue-l1-l6-selftest.drawio">Draw.io →</a></figcaption>
</figure>

When a session stops responding, walk **L1–L6** from top to bottom and stop at the first broken layer instead of reinstalling everything:

| Layer | Boundary | Healthy Signal | Failure Action |
| --- | --- | --- | --- |
| **L1** | Browser extension | Loopback permission active | Check extension site permissions |
| **L2** | Local bridge | `39140..39150/readyz` → `200` | Check logon task and startup script |
| **L3** | Transport | Selected channel ready | Inspect the active client channel |
| **L4** | Identity | `/ext/status` → `200` | On `403`, re-pair the browser extension |
| **L5** | MCP tools | `echo` + `windows_status` pass | Inspect self-test output and local policy |
| **L6** | Pause / revoke | State matches operator intent | Preserve a deliberate `423` pause |

You can trace that decision tree without any private server. Suppose you inspect a stalled local bridge and see `/readyz` return `200`, `/ext/status` return `200`, and `POST /ext/self-test` return HTTP `423`: L2 (process) and L4 (pairing) are both healthy, so restarting or re-pairing will not help—someone intentionally flipped the L6 Kill Switch.

Inside L5, the bridge divides its 26 desktop tools into two groups: **18 core** tools for files, shells, pseudo-terminals (**PTY**), and SSH, plus **8 toggleable** Windows UI Automation (**UIA**) Computer Use tools that stay disabled unless you turn them on. That split also matches how Windows sessions behave: a shell or file command can still run on a locked PC, whereas clicking a button or inspecting a window requires an unlocked interactive desktop—and `POST /ext/self-test` isolates that difference directly by probing `echo` alongside `windows_status`. The diagram below shows how browser capture, local stdio, and SSH jump-host routes all pass through that single local policy boundary.

<figure class="kunling-figure" id="agent-continue-26tool-bridge-figure">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-26tool-mcp-bridge.svg" alt="Agent Continue v5.9.1 26-tool MCP bridge separating 18 core lifecycle tools and 8 toggleable Computer Use UIA tools across Chrome MV3, Native Messaging stdio, and OpenSSH tunnels" loading="eager" decoding="async"></div>
<figcaption>Tool boundary separating <code>18 core</code> lifecycle tools from 8 optional Computer Use UIA tools, with browser capture, native stdio, and SSH jump-host routes all evaluated by one Windows policy gate. <a href="figures/agent-continue-26tool-mcp-bridge.svg">SVG →</a> · <a href="figures/agent-continue-26tool-mcp-bridge.drawio">Draw.io →</a></figcaption>
</figure>

When handing a broken session to another engineer—or picking it up after a break—a diagnostic receipt records only what was actually observed (channel, first failing layer, and pause state) while leaving untested layers open, as shown below.

<figure class="kunling-figure" id="agent-continue-session-handoff-figure">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-session-handoff.svg" alt="A diagnostic handoff records which local, transport, identity and tool checks completed, the observed pause state, and the next check for the operator." loading="eager" decoding="async"></div>
<figcaption>Diagnostic handoff structure: carry forward the active channel, the first failing L1–L6 layer, and the pause state while keeping untested layers explicitly marked open. <a href="figures/agent-continue-session-handoff.svg">SVG →</a> · <a href="figures/agent-continue-session-handoff.drawio">Draw.io →</a></figcaption>
</figure>

Extending that separation to remote Linux GPU machines keeps private hosts off the public internet entirely. As the four-layer diagram below illustrates, network split-routing, transport tunnels, the MCP protocol (`18 core` + 8 toggleable tools), and server-side authorization stay independent instead of collapsing into one toggle.

<figure class="kunling-figure" id="ac-4layer-derivation-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-4layer-workflow-derivation.svg" alt="Four-layer Windows-to-Linux derivation separating Network and Split-Route, Transport Tunnel, Streamable HTTP MCP Protocol, and OAuth/Policy Authorization across browser MV3, Windows bridge, and private Linux GPU nodes" loading="eager" decoding="async"></div>
<figcaption>Four-layer Windows-to-Linux boundary: split-routing, transport tunnels, the MCP tool protocol (18 core plus 8 toggleable tools), and OAuth/policy authorization remain separate controls. <a href="figures/ac-4layer-workflow-derivation.svg">SVG →</a> · <a href="figures/ac-4layer-workflow-derivation.drawio">Draw.io →</a></figcaption>
</figure>

<a id="applied-in-my-project-agent-continue-v591"></a>

## How Agent Continue checks a local bridge

I created Agent Continue at Spartina Technology to keep browser automation, local Windows tools, and private OpenSSH jump-hosts behind one inspectable security boundary. In release `v5.9.1`, both the HTTP bridge and the desktop stdio host call the same local policy gate on every tool request, the public endpoint manager holds backup tunnels for 120 seconds after primary recovery, and the local test suite verifies the loopback self-test probes.

Those loopback fixtures verify local HTTP policy and tool execution on one machine; they do not prove live availability of a hosted relay. For the next steps, [Chapter 2](blog-ac-02-security-relay.html) traces how the shared policy gate stops stale tool calls, and [Chapter 3](blog-ac-03-l1-l6-recovery.html) walks through L1–L6 reboot triage.

- Project overview and interactive explorer: [Agent Continue brief](projects/agent-continue.html), [6-layer showcase](agent-continue.html), [portal](agent-continue/index.html), and [privacy policy](agent-continue/privacy.html).
- Release and source checks: [v5.9.1 release](https://github.com/Spartina-Technology/agent-continue/releases/tag/v5.9.1), shared policy call sites in [`streamable-http-server.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1422-L1452) and [`windows-full-mcp.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/native/desktop-commander/windows-full-mcp.mjs#L2293-L2317), backup cooldown in [`public-endpoint.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/public-endpoint.mjs#L532-L550), and loopback probe tests in [`bridge.test.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/v5.9.1/bridge/bridge.test.mjs#L2503).

<a id="quick-unseen-self-check"></a>

## What if an upgrade runs while paused?

Suppose a bridge upgrades to `v5.9.1` while the Kill Switch is intentionally **paused**. After restart, `POST /ext/self-test` reports L6 paused and no tool round trip. Should the boot script auto-resume the bridge so tools work again?

<details class="chapter-note">
  <summary>Check yourself</summary>
  <p>Never auto-resume. A deliberate L6 HTTP 423 pause must survive upgrades and health probes. Once the operator explicitly resumes the bridge, run a fresh <code>POST /ext/self-test</code> to confirm L5 tool execution.</p>
</details>
