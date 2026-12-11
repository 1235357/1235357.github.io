<a id="designing-agent-continue-v591-6-layer-health-diagnostics-multi-channel-relays-and-security-unified-mcp-control"></a>

# Agent Continue v5.9.1: What a Connected Badge Can Tell You

A Windows bridge starts after reboot and the status badge turns green. The browser can reach a process on the machine, yet the assistant's tool call still cannot finish. Which part should you check next? A status page, a browser pairing token, and an authorized tool session each answer a different question.

Agent Continue is a Spartina Technology project with two independently usable components. The browser extension queues prompts in a web chat. The optional Windows bridge exposes authorized local tools through Model Context Protocol (MCP), the interface assistants use to call those tools. Follow the self-test below to see how the bridge distinguishes a reachable process from a working tool call.

> Use the first failing check to choose what to inspect. If an intentional pause returns 423, the bridge is doing its job.

This walkthrough follows the v5.9.1 release and its published local test fixture. [Project architecture](agent-continue.html) · [Extension and bridge portal](agent-continue/index.html) · [Privacy and security](agent-continue/privacy.html) · [Chinese engineering article](https://github.com/Spartina-Technology/agent-continue/blob/v5.9.1/docs/ENGINEERING-BLOG.zh-CN.md) · [v5.9.1 release](https://github.com/Spartina-Technology/agent-continue/releases/tag/v5.9.1)

<figure class="kunling-figure" id="agent-continue-architecture-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-system-architecture.svg" alt="Browser scheduling, local bridge diagnostics, and Windows tool authorization. HTTP and managed stdio requests use the shared Windows policy evaluator." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1. Browser, transport and Windows policy.</strong> Trace the browser connection first, then follow a tool request through pause, capability and path checks at the Windows bridge. <a href="figures/agent-continue-system-architecture.svg" download="agent-continue-system-architecture.svg">Download SVG →</a> · <a href="figures/agent-continue-system-architecture.drawio" download="agent-continue-system-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

<div class="subsystem-table-wrap" role="region" aria-label="Agent Continue architecture subsystem decomposition">
<table class="subsystem-table">
<thead><tr><th>Node</th><th>Subsystem Component</th><th>Source Boundary</th><th>I/O Contract</th><th>Failure Mode Prevented</th></tr></thead>
<tbody>
<tr><td><span class="step-badge">1</span></td><td><strong>MV3 Scheduler &amp; Gemini Guard</strong></td><td><code>background.js</code> · <code>editor-commit.js</code> · <code>content.js</code> · <code>adapter.js</code></td><td>UUID <code>receiptBoundaryToken</code> + paired Deny+Allow <code>gem-banner</code> check</td><td>Duplicate submits, outer toolbar clicks &amp; reckless auto-merges</td></tr>
<tr><td><span class="step-badge">2</span></td><td><strong>Targeted Reboot &amp; Port Probe</strong></td><td><code>bridge-origin.mjs</code> · <code>connect.js</code> · <code>windows-bridge-cli.mjs</code></td><td>Probes <code>127.0.0.1:39140..39150</code> <code>/readyz</code> vs <code>/ext/status</code> cleanly</td><td>Blind full-reinstall fallbacks when only L4 pairing or L3 tunnel needs heal</td></tr>
<tr><td><span class="step-badge">3</span></td><td><strong>Public HTTP &amp; Managed Stdio</strong></td><td><code>tunnel-client v0.0.22</code> · <code>worker-relay-client.mjs</code></td><td>A configured Worker forwards HTTP traffic. The OpenAI tunnel uses stdio.</td><td>Separates remote routing from local bridge readiness</td></tr>
<tr><td><span class="step-badge">4</span></td><td><strong>L5/L6 Security &amp; <code>/ext/self-test</code></strong></td><td><code>bridge/mcp-security.mjs</code> · <code>streamable-http-server.mjs</code></td><td>Shared policy evaluation and a loopback <code>echo</code> and <code>windows_status</code> test</td><td>Separates reachability from tool execution, session validity and pause</td></tr>
<tr><td><span class="step-badge">5</span></td><td><strong>26-Tool Host (18+8) &amp; DPAPI</strong></td><td><code>windows-full-mcp.mjs</code> · <code>one-click-engine.mjs</code></td><td><code>18</code> core shell/file/PTY/SSH + <code>8</code> toggleable Computer Use UIA tools; DPAPI</td><td>Limits desktop tool access and protects stored key material</td></tr>
<tr><td><span class="step-badge">6</span></td><td><strong>OpenSSH Agent Jump-Host</strong></td><td><code>ssh_exec</code> · <code>research_ssh</code> (<code>~/.ssh/config</code>)</td><td>Forwards Windows <code>ssh-agent</code> sessions solely through named lab routes</td><td>Lets research hosts remain on their configured routes</td></tr>
</tbody>
</table>
</div>

<a id="why-five-common-prototype-shortcuts-break-in-real-sessions"></a>

### Why four prototype shortcuts break in real sessions

<ol class="process">
  <li><strong>1. Background DOM Races</strong><span>Setting <code>element.value</code> without ProseMirror/React state observation causes double-submits or lost text; <code>editorCommit()</code> fences commits with a 64-entry UUID <code>receiptBoundaryToken</code> ring.</span></li>
  <li><strong>2. Blind Affirmative Auto-Clickers</strong><span>Clicking any button matching <em>"Allow"</em> or <em>"Confirm"</em> accidentally triggers <em>"Merge and deploy"</em>; v5.9.1 checks explicit deny phrases first, rejects <code>highRiskActionOptionPattern</code>, and requires paired visible Deny+Allow siblings on Gemini <code>gem-banner</code> cards.</span></li>
  <li><strong>3. Hardcoded Localhost Sockets &amp; <code>.vbs</code> Launchers</strong><span>Binding only port <code>39140</code> breaks Chrome Web Store installs when another process occupies that port; the bridge can select a port from <code>39140..39150</code> and the installer can register a task for the user logon.</span></li>
  <li><strong>4. Premature Failover Teardown</strong><span>Closing a backup right after the primary recovers can interrupt callers using it. The broker delays retiring an active automatic Quick Tunnel backup by 120 seconds by default.</span></li>
</ol>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · FAIL-CLOSED PARITY &amp; LAYERED PROBES</p>
    <p class="compare-title">Shared <code>mcp-security.mjs</code> gate + L1–L6 targeted recovery + DPAPI custody</p>
    <p>The Windows HTTP handler and standard installed stdio launcher share policy evaluation. The bridge refreshes its local policy at call time, and the diagnostic view helps locate the failing layer.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · HTTP-ONLY MIDDLEWARE &amp; FIXED PORTS</p>
    <p class="compare-title">Guarding HTTPS routes while spawning raw stdio children on hardcoded port 39140</p>
    <p>When an operator changes a setting, both installed entry points need to read the new policy. A port conflict needs diagnosis at the local device.</p>
  </div>
</div>

<a id="dual-transport-120s-stand-down-cooldown-targeted-reboot-ladder"></a>

## Diagnose the transport your client selected

<figure class="kunling-figure" id="agent-continue-transport-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-transport-recovery.svg" alt="Managed stdio and public HTTP enter the Windows bridge through separate routes. When the primary route recovers, a configured automatic Quick Tunnel backup can stay warm for a delay." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2. Two transports and a backup retirement timer.</strong> Find the configured channel before checking its status. The timer applies to an active automatic Quick Tunnel backup when the primary recovers. <a href="figures/agent-continue-transport-recovery.svg" download="agent-continue-transport-recovery.svg">Download SVG →</a> · <a href="figures/agent-continue-transport-recovery.drawio" download="agent-continue-transport-recovery.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="subsystem-table-wrap" role="region" aria-label="Agent Continue transport and failover subsystem decomposition">
<table class="subsystem-table">
<thead><tr><th>Node</th><th>Subsystem Component</th><th>Source Boundary</th><th>I/O Contract</th><th>Failure Mode Prevented</th></tr></thead>
<tbody>
<tr><td><span class="step-badge">1</span></td><td><strong>Pinned OpenAI Tunnel Stdio</strong></td><td><code>openai/tunnel-client v0.0.22</code> + <code>mcp-stdio.env</code></td><td>Inherits <code>AC_BRIDGE_POLICY_FILE</code> &amp; <code>AC_BRIDGE_AUDIT_LOG</code> without installer keys</td><td>MCP HTTP 409 init errors or secret leakage into child stdio environments</td></tr>
<tr><td><span class="step-badge">2</span></td><td><strong>Configured Worker Relay</strong></td><td><code>bridge/worker-relay-client.mjs</code> and the bridge OAuth handler</td><td>The Worker forwards traffic to the Windows bridge.</td><td>Quick Tunnel URL loss across reboots &amp; silent VPN Fake-IP drops</td></tr>
<tr><td><span class="step-badge">3</span></td><td><strong>Windows DPAPI At-Rest Secrets</strong></td><td><code>protectAdminKeyAtRest()</code> (<code>one-click-engine.mjs</code>)</td><td>Encrypts Admin Key via <code>ProtectedData::Protect(..., CurrentUser)</code></td><td>Plaintext credential files left readable outside user DPAPI scope</td></tr>
<tr><td><span class="step-badge">4</span></td><td><strong>Windows Logon Task</strong></td><td><code>bridge/Install-WindowsBridge.ps1</code></td><td><code>AtLogOn</code> Scheduled Task with a user startup shortcut fallback</td><td>Brings up the user bridge at sign-in</td></tr>
<tr><td><span class="step-badge">5</span></td><td><strong>Loopback Self-Test and Backup Timer</strong></td><td><code>bridge/public-endpoint.mjs</code> · <code>streamable-http-server.mjs</code></td><td>The self-test reports probe outcomes. The broker delays backup retirement separately.</td><td>Stale MCP sessions, premature quick-tunnel teardown &amp; unverified tray greens</td></tr>
<tr><td><span class="step-badge">6</span></td><td><strong>Channel-Isolated Onboarding</strong></td><td><code>connect.js</code> · <code>background.js</code> (<code>onInstalled</code>)</td><td>Separate ChatGPT / Gemini-Claude / CLI tabs + silent update pause custody</td><td>False "Needs OpenAI Key" alarms on Workers setups &amp; post-update tab spam</td></tr>
</tbody>
</table>
</div>

The public HTTP setup can use a configured Worker relay. The relay forwards traffic to the Windows bridge, where the HTTP handler enforces tool policy. When the primary endpoint recovers, the broker keeps an active automatic backup warm for a configurable interval before trying to retire it. Its default delay is 120 seconds. The timer provides no evidence that every in-flight request completed. [Delay default](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/public-endpoint.mjs#L141-L147) · [Stand-down logic](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/public-endpoint.mjs#L532-L550)

<a id="inside-the-bounded-5s-post-extself-test-shared-security-gate"></a>

## Read the loopback self-test

Start at **Run Self-Test** to separate reachability, authorization, and a live tool call. Figure 3 follows the checks reported by `POST /ext/self-test` across the L1–L6 bridge health model.

<figure class="kunling-figure" id="agent-continue-selftest-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-l1-l6-selftest.svg" alt="The loopback self-test checks authorization, unknown sessions, an echo and status call, optional discovery, and pause behavior. It reports elapsed time." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3. Trace a self-test through the bridge.</strong> Match each probe to the result it can establish. Discovery is optional, and the test exercises loopback HTTP tool execution. <a href="figures/agent-continue-l1-l6-selftest.svg">Open full-size SVG →</a> · <a href="figures/agent-continue-l1-l6-selftest.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Read one self-test result before changing the setup

The release fixture boots an isolated bridge with temporary data and a mock relay on loopback. The local route starts with public discovery disabled. Read its results in order and ask which boundary each check crosses:

| Check in the fixture | Expected result | What you can conclude |
| --- | --- | --- |
| An MCP request without authorization | `checks.unauthRejected.httpStatus` is 401 | The unauthenticated request was rejected. |
| A permitted session calls `echo` and `windows_status` | The echoed value matches and the status tool responds | The fixture completed a live tool round trip through this bridge. |
| A new request refers to an unknown session | `checks.loopbackToolRoundTrip.unknownSessionStatus` is 404 | The bridge rejected the unknown session instead of treating it as active. |
| The test checks identity and tool execution while paused | `checks.pauseGateVerified.pauseActiveBlocked` is 423 | HTTP 423 confirms the identity route is locked. The test separately checks that the tool call returns a pause error. |
| No public endpoint is configured | `checks.publicDiscovery.skipped` is true | This run gives you no evidence about remote access. |

A separate fixture branch points the bridge at a local stand-in for the relay and checks discovery. An already-paused run takes a different path and keeps that pause in place. The fixture checks a successful local run against five seconds. The implementation sets deadlines on individual requests and reports the elapsed time for the sequence. The connected badge and this isolated run cannot establish that a deployed relay, a specific assistant session, or every tool is working. [Release fixture](https://github.com/Spartina-Technology/agent-continue/blob/v5.9.1/bridge/bridge.test.mjs#L2503) · [Self-test implementation](https://github.com/Spartina-Technology/agent-continue/blob/v5.9.1/bridge/streamable-http-server.mjs)

The Windows HTTP handler and standard installed stdio launcher share a policy evaluator. The self-test above exercises the loopback HTTP path. See [HTTP tool checks](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1422-L1452), [stdio tool checks](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/native/desktop-commander/windows-full-mcp.mjs#L2293-L2317), and [per-request deadlines](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/streamable-http-server.mjs#L1134-L1206).

## Layer-by-Layer L1–L6 Operator Triage Reference

Instead of guessing why a remote session stalled after a Windows update or network switch, operators inspect the six additive health layers in order:

| Layer | Boundary Inspected | Healthy Signal | Targeted next check |
| :--- | :--- | :--- | :--- |
| **L1** | Browser extension | The extension is active and can access loopback. | Check the browser permissions if the process is running and the browser cannot reach it. |
| **L2** | Local Windows bridge | The selected loopback port answers `/readyz`. | If it is unavailable, inspect bridge startup after user sign-in. |
| **L3** | Selected transport | The bridge reports the configured channel ready. | Check the channel your client actually uses. |
| **L4** | Identity | The extension status request succeeds. | When the same route returns `403 invalid_extension_token`, inspect the existing browser pairing. |
| **L5** | MCP tools | The loopback self-test receives its echo and Windows status replies. | Inspect the detailed self-test result and the current tool policy. |
| **L6** | Revocation and operator pause | The bridge reports its current pause and revocation state. | Preserve a deliberate operator pause. |

<details class="audit-drawer">
  <summary>Release Packaging &amp; Verification Provenance (v5.9.1)</summary>
  <div class="audit-drawer-body">
    <p><strong>Four allowlist-audited release targets:</strong> <code>scripts/package.py</code> builds unpacked Chromium, strict Chrome Web Store (zero <code>nativeMessaging</code>, dynamic <code>127.0.0.1:39140..39150</code> discovery), Firefox 140+ MV3, and standalone Windows Bridge archives with byte-identical <code>windows-full-mcp.mjs</code> SHA-256 parity.</p>
    <p><strong>Automated gates:</strong> Verified across <code>check_version_parity.py</code>, headed Playwright UI/overflow checks, paired-button Gemini consent suites, and local <code>POST /ext/self-test</code> round trips.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>A Windows bridge upgrades from an earlier profile build to <code>v5.9.1</code> while the user intentionally left the local Kill Switch <strong>paused</strong>. During boot recovery, startup checks run and the user clicks <strong>Run Bounded Self-Test (L5 &amp; L6)</strong>.</p>
  <p><strong>Question:</strong> The self-test reports a paused bridge and an unsuccessful tool round trip. Which result tells you to keep the current setting? What can you check after the operator chooses to resume?</p>
</div>

<details class="chapter-note">
  <summary>Check yourself</summary>
  <p>The paused run reports L6 revocation and leaves the bridge paused. The release fixture verifies that the pause is preserved. A fresh self-test after an explicit resume can establish a new loopback tool result. <a href="https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/bridge.test.mjs#L2612-L2628">Already-paused fixture</a></p>
</details>

<figure class="kunling-figure" id="agent-continue-26tool-bridge-figure">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-26tool-mcp-bridge.svg" alt="Agent Continue v5.9.1 26-tool MCP bridge separating 18 core lifecycle tools and 8 toggleable Computer Use UIA tools across Chrome MV3, Native Messaging stdio, and OpenSSH tunnels" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4 — 26-Tool (<code>18+8</code>) MCP Bridge &amp; MV3 Native Host Boundary.</strong> Isolating browser tab capture, length-prefixed native stdio, loopback SSH tunnels, and toggleable Computer Use tools behind one unified security gate. <a href="figures/agent-continue-26tool-mcp-bridge.svg">Open full-size SVG →</a> · <a href="figures/agent-continue-26tool-mcp-bridge.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<figure class="kunling-figure" id="agent-continue-session-handoff-figure">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-session-handoff.svg" alt="A diagnostic handoff records which local, transport, identity and tool checks completed, the observed pause state, and the next check for the operator." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 5. Record what the next operator needs.</strong> Carry forward the channel, the observed check result and the operator pause state. Leave untested layers open. <a href="figures/agent-continue-session-handoff.svg">Open full-size SVG →</a> · <a href="figures/agent-continue-session-handoff.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Unify HTTP and Stdio Policy</strong><p>The standard Windows HTTP and stdio paths evaluate their tool requests against the local policy.</p></div>
    <div class="summary-item"><strong>2. Diagnose Layers L1–L6 Separately</strong><p>Comparing <code>/readyz</code> vs. <code>/ext/status</code> across <code>39140..39150</code> helps distinguish readiness from extension identity.</p></div>
    <div class="summary-item"><strong>3. Test a Loopback Tool Call</strong><p><code>POST /ext/self-test</code> tests live <code>401</code>, <code>404</code>, <code>423</code>, and nonce round-trips while preserving user pause state.</p></div>
  </div>
</aside>

*Next:* [Agent Continue Showcase](agent-continue.html) · [Privacy & Trust](agent-continue/privacy.html) · [Multi-Assistant Guide](https://github.com/Spartina-Technology/agent-continue/blob/main/docs/ASSISTANTS.md) · [Windows Bridge Reference](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/README.md) · [Back to Engineering Blog](blog.html)

## First-Principles 4-Layer Windows–Linux Derivation (Pillar 4 Series Map)

Every design choice in Agent Continue derives from four strictly orthogonal layers—never conflated into one opaque "connection" toggle: **(1) Network & Split-Route Layer**, **(2) Transport Tunnel Layer** (persistent Cloudflare Workers OAuth 2.1 vs. OpenAI Official Tunnel stdio), **(3) Streamable HTTP / MCP Tool Protocol Layer** (`18 core + 8 toggleable Computer Use` tools), and **(4) Authorization & Server Policy Layer** (`mcp-security.mjs` Kill Switch + DPAPI + OpenSSH Agent Forwarding).

<figure class="kunling-figure" id="ac-4layer-derivation-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-4layer-workflow-derivation.svg" alt="First-principles 4-layer Windows-to-Linux derivation separating Network and Split-Route, Transport Tunnel, Streamable HTTP MCP Protocol, and OAuth/Policy Authorization across browser MV3, Windows bridge, and private Linux GPU nodes" loading="eager" decoding="async"></div>
<figcaption><strong>Figure — First-Principles 4-Layer Windows–Linux Derivation.</strong> Trace the connection from network routing and transport to MCP and the server policy. Each boundary calls for its own check. <a href="figures/ac-4layer-workflow-derivation.svg">Open full-size SVG →</a> · <a href="figures/ac-4layer-workflow-derivation.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Continue the Agent Continue series: [Ch. 02: Where should a desktop tool request be checked?](blog-ac-02-security-relay.html) · [Ch. 03: The bridge is up. Where did the request stop?](blog-ac-03-l1-l6-recovery.html) · [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).
