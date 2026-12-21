<a id="designing-agent-continue-v591-6-layer-health-diagnostics-multi-channel-relays-and-security-unified-mcp-control"></a>

# Agent Continue v5.9.1: What a Connected Badge Can Tell You

After a reboot, a local bridge's status badge turns green—the browser reached a localhost process—yet the assistant's MCP tool call still fails. Treating "port open" as "healthy" conflates process readiness, transport routing, caller identity, and local tool policy.

A resilient desktop–remote bridge separates those concerns into six additive layers (**L1–L6**), funnels both HTTP and stdio through one local policy gate, and checks live execution via `POST /ext/self-test` without overriding an operator pause.

<figure class="kunling-figure" id="agent-continue-architecture-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-system-architecture.svg" alt="Browser scheduling, local bridge diagnostics, and Windows tool authorization. HTTP and managed stdio requests use the shared Windows policy evaluator." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Four orthogonal boundaries.</strong> Browser MV3 scheduling talks to localhost diagnostics; relayed HTTP and managed stdio converge on one Windows policy gate before touching desktop tools or SSH routes. <a href="figures/agent-continue-system-architecture.svg" download="agent-continue-system-architecture.svg">SVG →</a> · <a href="figures/agent-continue-system-architecture.drawio" download="agent-continue-system-architecture.drawio">Draw.io →</a></figcaption>
</figure>

## Subsystem Contracts & Prototype Anti-Patterns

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

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">FIRST-PRINCIPLES PATTERN</p>
    <p class="compare-title">Shared local policy gate + dynamic ports + L1–L6 probes</p>
    <p>HTTP and stdio re-read policy per call, probes scan <code>39140..39150</code>, and active backups wait 120s before retiring.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">PROTOTYPE SHORTCUTS</p>
    <p class="compare-title">HTTP-only auth, blind DOM clicks, port 39140, instant teardown</p>
    <p>Stdio bypasses HTTP checks, naive clickers hit destructive buttons, port 39140 collides, and early teardown drops active calls.</p>
  </div>
</div>

<a id="dual-transport-120s-stand-down-cooldown-targeted-reboot-ladder"></a>

## Dual Transports & 120s Backup Stand-Down

<figure class="kunling-figure" id="agent-continue-transport-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-transport-recovery.svg" alt="Managed stdio and public HTTP enter the Windows bridge through separate routes. When the primary route recovers, a configured automatic Quick Tunnel backup can stay warm for a delay." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Two channels &amp; delayed retirement.</strong> Match your client to managed stdio or public HTTP first; an active Quick Tunnel backup stays warm 120s after primary recovery. <a href="figures/agent-continue-transport-recovery.svg" download="agent-continue-transport-recovery.svg">SVG →</a> · <a href="figures/agent-continue-transport-recovery.drawio" download="agent-continue-transport-recovery.drawio">Draw.io →</a></figcaption>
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

`POST /ext/self-test` verifies four loopback boundaries under per-request deadlines (5s local fixture budget):

| Probe (`POST /ext/self-test`) | Signal | What It Proves |
| --- | --- | --- |
| Unauthenticated MCP call | HTTP `401` | Missing credentials rejected |
| Authorized `echo` + `windows_status` | Nonce + status | Live loopback tool round trip works |
| Unknown session ID | HTTP `404` | Stale sessions rejected fail-closed |
| Paused bridge check | HTTP `423` | Kill Switch locks identity and tools |
| No public endpoint | `publicDiscovery.skipped` | Zero evidence about remote relays |

<figure class="kunling-figure" id="agent-continue-selftest-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-l1-l6-selftest.svg" alt="The loopback self-test checks authorization, unknown sessions, an echo and status call, optional discovery, and pause behavior. It reports elapsed time." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Probe order in <code>POST /ext/self-test</code>.</strong> Checks 401/404 rejection, live <code>echo</code>/<code>windows_status</code> execution, and 423 pause locks; remote discovery marks skipped when unconfigured. <a href="figures/agent-continue-l1-l6-selftest.svg">SVG →</a> · <a href="figures/agent-continue-l1-l6-selftest.drawio">Draw.io →</a></figcaption>
</figure>

**L1–L6 Triage** (stop at the first failing layer):

| Layer | Boundary | Healthy Signal | Failure Action |
| --- | --- | --- | --- |
| **L1** | Browser extension | Loopback permission active | Check extension permissions |
| **L2** | Local bridge | `39140..39150/readyz` → `200` | Check logon task & startup |
| **L3** | Transport | Selected channel ready | Inspect active client channel |
| **L4** | Identity | `/ext/status` → `200` | On `403`, re-pair extension |
| **L5** | MCP tools | `echo` + `windows_status` pass | Inspect self-test & policy |
| **L6** | Pause / revoke | State matches operator intent | Preserve deliberate `423` pause |

<figure class="kunling-figure" id="agent-continue-26tool-bridge-figure">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-26tool-mcp-bridge.svg" alt="Agent Continue v5.9.1 26-tool MCP bridge separating 18 core lifecycle tools and 8 toggleable Computer Use UIA tools across Chrome MV3, Native Messaging stdio, and OpenSSH tunnels" loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — <code>18 core</code> + 8 toggleable boundary.</strong> Browser capture, native stdio, and SSH jump-host tools converge on one local policy gate before desktop UIA actions. <a href="figures/agent-continue-26tool-mcp-bridge.svg">SVG →</a> · <a href="figures/agent-continue-26tool-mcp-bridge.drawio">Draw.io →</a></figcaption>
</figure>

<figure class="kunling-figure" id="agent-continue-session-handoff-figure">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-session-handoff.svg" alt="A diagnostic handoff records which local, transport, identity and tool checks completed, the observed pause state, and the next check for the operator." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Diagnostic handoff.</strong> Carry forward channel, first failing L1–L6 layer, and pause state while leaving untested layers explicitly open. <a href="figures/agent-continue-session-handoff.svg">SVG →</a> · <a href="figures/agent-continue-session-handoff.drawio">Draw.io →</a></figcaption>
</figure>

<figure class="kunling-figure" id="ac-4layer-derivation-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-4layer-workflow-derivation.svg" alt="First-principles 4-layer Windows-to-Linux derivation separating Network and Split-Route, Transport Tunnel, Streamable HTTP MCP Protocol, and OAuth/Policy Authorization across browser MV3, Windows bridge, and private Linux GPU nodes" loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — 4-layer Windows–Linux split.</strong> Split-routing, transport tunnels, MCP protocol (18 core + 8 toggleable), and server authorization never collapse into one toggle. <a href="figures/ac-4layer-workflow-derivation.svg">SVG →</a> · <a href="figures/ac-4layer-workflow-derivation.drawio">Draw.io →</a></figcaption>
</figure>

## Applied in My Project: Agent Continue v5.9.1

In [Agent Continue v5.9.1](projects/agent-continue.html) ([Showcase](agent-continue.html) · [Portal](agent-continue/index.html) · [Privacy](agent-continue/privacy.html) · [Release](https://github.com/Spartina-Technology/agent-continue/releases/tag/v5.9.1)), [`streamable-http-server.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1422-L1452) and [`windows-full-mcp.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/native/desktop-commander/windows-full-mcp.mjs#L2293-L2317) share the policy gate, [`public-endpoint.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/public-endpoint.mjs#L532-L550) holds backups 120s, and [`bridge.test.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/v5.9.1/bridge/bridge.test.mjs#L2503) tests loopback probes; continue in [Ch 02](blog-ac-02-security-relay.html) and [Ch 03](blog-ac-03-l1-l6-recovery.html).

**Scope & Attribution:** Spartina Technology open-source release; the loopback fixture verifies local HTTP policy and tool calls without proving live hosted relay availability.

## Quick Unseen Self-Check

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen Scenario</p>
  <p>A bridge upgrades to <code>v5.9.1</code> while the Kill Switch is intentionally <strong>paused</strong>. <code>POST /ext/self-test</code> reports L6 paused and no tool round trip. Should boot auto-resume?</p>
</div>

<details class="chapter-note">
  <summary>Check yourself</summary>
  <p>Never auto-resume: preserve deliberate L6 HTTP 423 pauses across upgrades and probes. After the operator explicitly resumes, run a fresh <code>POST /ext/self-test</code> to confirm L5 tool execution.</p>
</details>
