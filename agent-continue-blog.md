# Designing Agent Continue v5.9.1: 6-Layer Health Diagnostics, Multi-Channel Relays, and Security-Unified MCP Control

> **Scope guardrail:** Documentation covers the released Agent Continue v5.9.1 extension and local Windows/OpenSSH bridge architecture (`127.0.0.1:39140..39150`); private cluster hosts, keys, and UIA credentials remain strictly excluded and fail-closed on host boundaries.

**Explore:** [Architecture & 26-Tool Setup](agent-continue.html) · [Extension Portal](agent-continue/index.html) · [Privacy & Security](agent-continue/privacy.html) · [Chinese (zh-CN) Blog Source](https://github.com/Spartina-Technology/agent-continue/blob/main/docs/ENGINEERING-BLOG.zh-CN.md) · [Spartina Repository](https://github.com/Spartina-Technology/agent-continue)

If you have ever wired a browser AI assistant to a local developer machine, you have likely hit two deceptively boring failure modes. First, background browser tabs drop DOM mutations mid-turn or click the wrong confirmation button when an outer toolbar shares affirmative text. Second, after a Windows reboot, a localhost port collision, or a VPN Fake-IP route shift, local MCP bridges either display a false "green" status badge while sessions are dead—or panic and prompt the user for a full reinstall when only a single OAuth token expired.

**Agent Continue v5.9.1** solves both problems by pairing an isolated Manifest V3 browser scheduler (**Product A**) with an observable 6-layer (`L1–L6`) Windows + OpenSSH MCP control plane (**Product B**) exposing **`18 core + 8 toggleable Computer Use = 26 tools`**, verified on demand by a bounded `<5s` live **`POST /ext/self-test`** probe.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · CONTROL PLANE</span><strong class="def-term">Transport-Unified Fail-Closed Policy (HTTP + Stdio Parity)</strong></div>
  <div class="def-body">A security gate enforced only in HTTPS middleware leaves child <code>stdio</code> tunnel processes wide open. Sharing one disk-synced <code>mcp-security.mjs</code> evaluator across Streamable HTTP and OpenAI Tunnel stdio guarantees identical Kill Switch (<code>423</code>) and Computer Use (<code>18 + 8 = 26</code>) enforcement.</div>
</div>

<figure class="kunling-figure" id="agent-continue-architecture-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-system-architecture.svg" alt="Agent Continue v5.9.1 end-to-end 3-swimlane architecture, L1–L6 self-test gates, and mcp-security.mjs parity across 18 core + 8 toggleable Computer Use tools" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — End-to-End v5.9.1 Architecture &amp; Unified Security Gate (1440×760).</strong> Browser MV3 automation, OS-persistent Windows Bridge, 6-layer diagnostics, OpenSSH jump-host routing, and shared <code>mcp-security.mjs</code> parity across HTTP and OpenAI Tunnel stdio. <a href="figures/agent-continue-system-architecture.svg" download="agent-continue-system-architecture.svg">Download SVG →</a> · <a href="figures/agent-continue-system-architecture.drawio" download="agent-continue-system-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

<div class="subsystem-table-wrap" role="region" aria-label="Agent Continue architecture subsystem decomposition">
<table class="subsystem-table">
<thead><tr><th>Node</th><th>Subsystem Component</th><th>Source Boundary</th><th>I/O Contract</th><th>Failure Mode Prevented</th></tr></thead>
<tbody>
<tr><td><span class="step-badge">1</span></td><td><strong>MV3 Scheduler &amp; Gemini Guard</strong></td><td><code>background.js</code> · <code>editor-commit.js</code> · <code>content.js</code> · <code>adapter.js</code></td><td>UUID <code>receiptBoundaryToken</code> + paired Deny+Allow <code>gem-banner</code> check</td><td>Duplicate submits, outer toolbar clicks &amp; reckless auto-merges</td></tr>
<tr><td><span class="step-badge">2</span></td><td><strong>Targeted Reboot &amp; Port Probe</strong></td><td><code>bridge-origin.mjs</code> · <code>connect.js</code> · <code>windows-bridge-cli.mjs</code></td><td>Probes <code>127.0.0.1:39140..39150</code> <code>/readyz</code> vs <code>/ext/status</code> cleanly</td><td>Blind full-reinstall fallbacks when only L4 pairing or L3 tunnel needs heal</td></tr>
<tr><td><span class="step-badge">3</span></td><td><strong>Workers Default &amp; Dual Ingress</strong></td><td><code>tunnel-client v0.0.22</code> · <code>worker-relay-client.mjs</code></td><td>Persistent <code>cloudflare-worker</code> OAuth default + OpenAI stdio + TUN check</td><td>Ephemeral Quick Tunnel loss on reboot &amp; opaque <code>198.18.0.0/15</code> Fake-IP hangs</td></tr>
<tr><td><span class="step-badge">4</span></td><td><strong>L5/L6 Security &amp; <code>/ext/self-test</code></strong></td><td><code>bridge/mcp-security.mjs</code> · <code>streamable-http-server.mjs</code></td><td><code>syncPolicyFromDisk()</code> + bounded <code>&lt;5s</code> live <code>echo</code>, <code>401</code>/<code>404</code>/<code>423</code> checks</td><td>False-green tunnel badges, stale MCP sessions, &amp; permissive stdio bypass</td></tr>
<tr><td><span class="step-badge">5</span></td><td><strong>26-Tool Host (18+8) &amp; DPAPI</strong></td><td><code>windows-full-mcp.mjs</code> · <code>one-click-engine.mjs</code></td><td><code>18</code> core shell/file/PTY/SSH + <code>8</code> toggleable Computer Use UIA tools; DPAPI</td><td>Unscoped UIA automation &amp; plaintext admin keys inside extension storage</td></tr>
<tr><td><span class="step-badge">6</span></td><td><strong>OpenSSH Agent Jump-Host</strong></td><td><code>ssh_exec</code> · <code>research_ssh</code> (<code>~/.ssh/config</code>)</td><td>Forwards Windows <code>ssh-agent</code> sessions solely through named lab routes</td><td>Direct internet exposure of internal Linux GPU ports and private key theft</td></tr>
</tbody>
</table>
</div>

### Why Five Common Prototype Shortcuts Break in Real Sessions

<ol class="process">
  <li><strong>1. Background DOM Races</strong><span>Setting <code>element.value</code> without ProseMirror/React state observation causes double-submits or lost text; <code>editorCommit()</code> fences commits with a 64-entry UUID <code>receiptBoundaryToken</code> ring.</span></li>
  <li><strong>2. Blind Affirmative Auto-Clickers</strong><span>Clicking any button matching <em>"Allow"</em> or <em>"Confirm"</em> accidentally triggers <em>"Merge and deploy"</em>; v5.9.1 checks explicit deny phrases first, rejects <code>highRiskActionOptionPattern</code>, and requires paired visible Deny+Allow siblings on Gemini <code>gem-banner</code> cards.</span></li>
  <li><strong>3. Hardcoded Localhost Sockets &amp; <code>.vbs</code> Launchers</strong><span>Binding only port <code>39140</code> breaks Chrome Web Store installs when another process occupies that port; dynamic negotiation across <code>39140..39150</code> plus a zero-UAC <code>AtLogOn</code> Scheduled Task survives reboots cleanly.</span></li>
  <li><strong>4. Premature Failover Teardown</strong><span>Killing a backup Quick Tunnel the instant a primary relay reconnects drops in-flight tool calls; a <strong>120-second</strong> stand-down grace window drains active requests safely.</span></li>
</ol>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · FAIL-CLOSED PARITY &amp; LAYERED PROBES</p>
    <p class="compare-title">Shared <code>mcp-security.mjs</code> gate + L1–L6 targeted recovery + DPAPI custody</p>
    <p>HTTP relay and OpenAI Tunnel stdio read the exact same <code>bridge-policy.json</code> Kill Switch, secrets stay DPAPI-encrypted outside browser storage, and reboot diagnostics heal only the broken layer.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · HTTP-ONLY MIDDLEWARE &amp; FIXED PORTS</p>
    <p class="compare-title">Guarding HTTPS routes while spawning raw stdio children on hardcoded port 39140</p>
    <p>Enforcing consent toggles only in web middleware leaves standalone stdio subprocesses unrestricted, while a single port conflict or VPN Fake-IP route triggers opaque reinstall loops.</p>
  </div>
</div>

## Dual Transport, `120s` Stand-Down Cooldown & Targeted Reboot Ladder

<figure class="kunling-figure" id="agent-continue-transport-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-transport-recovery.svg" alt="Agent Continue v5.9.1 dual transport plane, Workers default, TUN Fake-IP diagnostics, DPAPI secrets, and 120-second failover recovery tree" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Dual Transport, DPAPI Secrets &amp; 120s Failover Stand-Down (1440×760).</strong> Official OpenAI Tunnel stdio + default Cloudflare Worker Durable Object WebSocket Hibernation relay, <code>198.18.0.0/15</code> Fake-IP diagnostics, and <code>39140..39150</code> port discovery. <a href="figures/agent-continue-transport-recovery.svg" download="agent-continue-transport-recovery.svg">Download SVG →</a> · <a href="figures/agent-continue-transport-recovery.drawio" download="agent-continue-transport-recovery.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="subsystem-table-wrap" role="region" aria-label="Agent Continue transport and failover subsystem decomposition">
<table class="subsystem-table">
<thead><tr><th>Node</th><th>Subsystem Component</th><th>Source Boundary</th><th>I/O Contract</th><th>Failure Mode Prevented</th></tr></thead>
<tbody>
<tr><td><span class="step-badge">1</span></td><td><strong>Pinned OpenAI Tunnel Stdio</strong></td><td><code>openai/tunnel-client v0.0.22</code> + <code>mcp-stdio.env</code></td><td>Inherits <code>AC_BRIDGE_POLICY_FILE</code> &amp; <code>AC_BRIDGE_AUDIT_LOG</code> without installer keys</td><td>MCP HTTP 409 init errors or secret leakage into child stdio environments</td></tr>
<tr><td><span class="step-badge">2</span></td><td><strong>Workers Default Relay (PKCE)</strong></td><td><code>bridge/worker-relay-client.mjs</code> (OAuth 2.1 + DCR cap)</td><td>Default <code>cloudflare-worker</code> with 256 KiB chunks &amp; <code>198.18.0.0/15</code> TUN check</td><td>Quick Tunnel URL loss across reboots &amp; silent VPN Fake-IP drops</td></tr>
<tr><td><span class="step-badge">3</span></td><td><strong>Windows DPAPI At-Rest Secrets</strong></td><td><code>protectAdminKeyAtRest()</code> (<code>one-click-engine.mjs</code>)</td><td>Encrypts Admin Key via <code>ProtectedData::Protect(..., CurrentUser)</code></td><td>Plaintext credential files left readable outside user DPAPI scope</td></tr>
<tr><td><span class="step-badge">4</span></td><td><strong>Zero-UAC Logon Watchdog</strong></td><td><code>bridge/Install-WindowsBridge.ps1</code></td><td><code>AtLogOn</code> Scheduled Task (<code>RestartInterval=1m</code>, no <code>.vbs</code>) or Startup <code>.lnk</code></td><td>UAC blocks, enterprise WSH disables, or dead bridge daemons after Windows reboot</td></tr>
<tr><td><span class="step-badge">5</span></td><td><strong>Bounded <code>/ext/self-test</code> &amp; Broker</strong></td><td><code>bridge/public-endpoint.mjs</code> · <code>streamable-http-server.mjs</code></td><td>15m watchdog + <code>120s</code> stand-down + <code>404</code> unknown session + <code>423</code> pause verify</td><td>Stale MCP sessions, premature quick-tunnel teardown &amp; unverified tray greens</td></tr>
<tr><td><span class="step-badge">6</span></td><td><strong>Channel-Isolated Onboarding</strong></td><td><code>connect.js</code> · <code>background.js</code> (<code>onInstalled</code>)</td><td>Separate ChatGPT / Gemini-Claude / CLI tabs + silent update pause custody</td><td>False "Needs OpenAI Key" alarms on Workers setups &amp; post-update tab spam</td></tr>
</tbody>
</table>
</div>

On the remote ingress path, **v5.9.1** defaults onboarding to a persistent **`cloudflare-worker`** relay (OAuth 2.1 PKCE `S256` + SQLite Durable Object WebSocket Hibernation with `256 KiB` chunked framing up to `8 MiB` payloads) so users never lose their URL across reboots. When a local proxy intercepts DNS with a reserved **`198.18.0.0/15` TUN Fake-IP** address, `public-endpoint.mjs` flags the exact route conflict immediately.

<div class="math-formula"><code>T<sub>drain_safe</sub> = T<sub>primary_healthy</sub> + &Delta;<sub>stand_down</sub> (120,000 ms) &nbsp;&nbsp;|&nbsp;&nbsp; Tools<sub>active</sub> = 18<sub>core</sub> + 8<sub>UIA</sub> &middot; &Iota;(computerUseEnabled &and; &not;paused)</code></div>

## Inside the Bounded `<5s` `POST /ext/self-test` & Shared Security Gate

A static "connected" indicator cannot detect a stale session map or a broken policy file. Clicking **Run Self-Test** triggers a bounded `<5s` live probe sequence across `L1–L6` without disturbing user pause custody:

<figure class="kunling-figure" id="agent-continue-selftest-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-l1-l6-selftest.svg" alt="Step-by-step execution trace of Agent Continue v5.9.1 bounded under-5-second POST /ext/self-test across 401 auth fence, 404 unknown session guard, live echo and windows_status probe, public relay check, and non-destructive 423 pause verification" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Micro Execution Trace: Bounded <code>&lt;5s</code> <code>POST /ext/self-test</code> Across L1–L6.</strong> Six deterministic probes verify auth rejection (<code>401</code>), unknown session fencing (<code>404</code>), live tool round-trips, OAuth metadata, and pause custody (<code>423</code>). <a href="figures/agent-continue-l1-l6-selftest.svg">Open full-size SVG →</a> · <a href="figures/agent-continue-l1-l6-selftest.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Below is a self-contained Node.js reference illustrating how `mcp-security.mjs` enforces fail-closed policy parity across both HTTP and stdio transports, alongside the JSON receipt returned by `POST /ext/self-test`:

```javascript
import fs from 'node:fs';
import path from 'node:path';

export const COMPUTER_USE_TOOLS = new Set([
  'desktop_screenshot', 'desktop_list_windows', 'desktop_focus_window',
  'desktop_ui_tree', 'desktop_mouse', 'desktop_keyboard', 'desktop_clipboard', 'desktop_browser_open',
]); // 8 toggleable UIA tools + 18 core shell/file/PTY/SSH tools = 26 total

const BLOCKED_PATH_RE = /(?:^|[\\/])(?:\.ssh|\.aws|\.gnupg|AgentContinueBridge[\\/]secrets|Login Data|Cookies)(?:[\\/]|$)/i;

export function evaluateToolCall({ policyFile, workspaceRoot, toolName, targetPath }) {
  let paused = true;
  let computerUseEnabled = false;
  try {
    const raw = JSON.parse(fs.readFileSync(policyFile, 'utf8'));
    paused = raw.paused === true;
    computerUseEnabled = raw.computerUseEnabled !== false;
  } catch {
    // Corrupt or missing bridge-policy.json fails closed across HTTP and stdio
  }
  if (paused) return { allowed: false, httpStatus: 423, code: 'BRIDGE_PAUSED' };
  if (COMPUTER_USE_TOOLS.has(toolName) && !computerUseEnabled) {
    return { allowed: false, httpStatus: 403, code: 'COMPUTER_USE_DISABLED' };
  }
  if (targetPath) {
    const resolved = path.resolve(targetPath);
    if (BLOCKED_PATH_RE.test(resolved) || !resolved.startsWith(path.resolve(workspaceRoot))) {
      return { allowed: false, httpStatus: 403, code: 'SENSITIVE_OR_OUTSIDE_WORKSPACE' };
    }
  }
  return { allowed: true, httpStatus: 200, code: 'OK' };
}
```

When `POST /ext/self-test` completes on a healthy unpaused v5.9.1 host (`elapsedMs < 5000`), it emits a structured layer receipt:

```json
{
  "version": "5.9.1",
  "ok": true,
  "elapsedMs": 642,
  "tools": { "core": 18, "toggleableComputerUse": 8, "total": 26 },
  "probes": {
    "unauthMcpRejected": 401,
    "unknownSessionRejected": 404,
    "liveEchoNonceVerified": true,
    "publicOAuthWellKnown": 200,
    "pauseGateVerified": 423
  }
}
```

<div class="hchart" role="img" aria-label="Agent Continue v5.9.1 tool catalog and verification bounds">
  <p class="hchart-title">ARCHITECTURE BUDGET · 26-TOOL CATALOG SPLIT &amp; RUNTIME BOUNDS</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Core Headless Tools (Shell · File · PTY · OpenSSH)</span><div class="hchart-track"><span class="hchart-fill" style="--w:69.2%"></span></div><strong class="hchart-val">18 core (69%)</strong></div>
  <div class="hchart-row"><span class="hchart-label">Toggleable Computer Use UIA Tools (Consent-Gated)</span><div class="hchart-track"><span class="hchart-fill" style="--w:30.8%"></span></div><strong class="hchart-val">8 toggleable (31%)</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Bounded L1–L6 Live Self-Test Typical Latency (&lt;5s Cap)</span><div class="hchart-track"><span class="hchart-fill" style="--w:13%"></span></div><strong class="hchart-val">0.64 s / 5.0 s</strong></div>
</div>

## Layer-by-Layer L1–L6 Operator Triage Reference

Instead of guessing why a remote session stalled after a Windows update or network switch, operators inspect the six additive health layers in order:

| Layer | Boundary Inspected | Healthy Signal | Targeted Self-Heal Action (Zero Full Reinstall) |
| :--- | :--- | :--- | :--- |
| **L1** | Browser MV3 &amp; Consent | Active tab lease + paired Deny/Allow `gem-banner` match | Refresh content script lease; block outer toolbar false positives |
| **L2** | Device &amp; `AtLogOn` Task | Live PID in `bridge-port.json` (`39140..39150`) | Wake user-scoped Scheduled Task (`-WindowStyle Hidden`, zero `.vbs`) |
| **L3** | Workers Relay &amp; Tunnel | `cloudflare-worker` WebSocket active; zero `198.18.0.0/15` loop | Bypass TUN Fake-IP proxy route or promote Quick Tunnel with `120s` drain |
| **L4** | Identity &amp; OAuth 2.1 DCR | `/readyz === 200` and `/ext/status === 200` + PKCE `S256` | Re-pair browser extension token only when `/ext/status` returns `401/403` |
| **L5** | 26-Tool MCP Runtime | `18 core` + `8 toggleable` UIA tools pass live `echo` nonce | Toggle Computer Use explicitly or inspect workspace path allowlist |
| **L6** | Kill Switch &amp; DPAPI | `paused === false` (or intentional `423 BRIDGE_PAUSED` hold) | Preserve manual pause across reboots; rotate DPAPI-encrypted keys cleanly |

<details class="audit-drawer">
  <summary>Release Packaging &amp; Verification Provenance (v5.9.1)</summary>
  <div class="audit-drawer-body">
    <p><strong>Four allowlist-audited release targets:</strong> <code>scripts/package.py</code> builds unpacked Chromium, strict Chrome Web Store (zero <code>nativeMessaging</code>, dynamic <code>127.0.0.1:39140..39150</code> discovery), Firefox 140+ MV3, and standalone Windows Bridge archives with byte-identical <code>windows-full-mcp.mjs</code> SHA-256 parity.</p>
    <p><strong>Automated gates:</strong> Verified across <code>check_version_parity.py</code>, headed Playwright UI/overflow checks, paired-button Gemini consent suites, and bounded <code>POST /ext/self-test</code> round-trips.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>A Windows bridge upgrades from an earlier profile build to <code>v5.9.1</code> while the user intentionally left the local Kill Switch <strong>paused</strong>. During boot recovery, startup checks run and the user clicks <strong>Run Bounded Self-Test (L5 &amp; L6)</strong>.</p>
  <p><strong>Question:</strong> Should boot SHA sync restart managed tunnels while <code>paused === true</code>, and which HTTP status does <code>POST /ext/self-test</code> verify without unpausing the bridge?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: non-destructive pause custody &amp; 423 verification</summary>
  <p>No: both <code>syncNativeProfileShaIfUnpaused()</code> and boot verification fail closed whenever <code>paused === true</code>, leaving managed tunnels stopped so an update never overrides manual user pause custody. When <code>POST /ext/self-test</code> observes an already-paused bridge, it keeps the Kill Switch paused and verifies <code>423 Locked</code> (<code>BRIDGE_PAUSED</code>), while child stdio calls enforce the exact same policy via <code>mcp-security.mjs</code>.</p>
</details>

<figure class="kunling-figure" id="agent-continue-26tool-bridge-figure">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-26tool-mcp-bridge.svg" alt="Agent Continue v5.9.1 26-tool MCP bridge separating 18 core lifecycle tools and 8 toggleable Computer Use UIA tools across Chrome MV3, Native Messaging stdio, and OpenSSH tunnels" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4 — 26-Tool (<code>18+8</code>) MCP Bridge &amp; MV3 Native Host Boundary.</strong> Isolating browser tab capture, length-prefixed native stdio, loopback SSH tunnels, and toggleable Computer Use tools behind one unified security gate. <a href="figures/agent-continue-26tool-mcp-bridge.svg">Open full-size SVG →</a> · <a href="figures/agent-continue-26tool-mcp-bridge.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<figure class="kunling-figure" id="agent-continue-session-handoff-figure">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-session-handoff.svg" alt="Agent Continue v5.9.1 L1-L6 layered probe and deterministic session handoff flow isolating browser, host, SSH, and daemon faults in under 5 seconds" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 5 — Deterministic L1–L6 Fault Localization &amp; Session Handoff.</strong> Bounded <code>&lt;5s</code> probes pinpoint the exact failing layer before emitting a clean checkpoint handoff packet. <a href="figures/agent-continue-session-handoff.svg">Open full-size SVG →</a> · <a href="figures/agent-continue-session-handoff.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Unify HTTP and Stdio Policy</strong><p>Passing <code>AC_BRIDGE_POLICY_FILE</code> into <code>mcp-stdio.env</code> enforces identical Kill Switch and path rules across all <code>26</code> tools.</p></div>
    <div class="summary-item"><strong>2. Diagnose Layers L1–L6 Separately</strong><p>Comparing <code>/readyz</code> vs. <code>/ext/status</code> across <code>39140..39150</code> heals expired tokens or tunnels without blind reinstalls.</p></div>
    <div class="summary-item"><strong>3. Prove Liveness Under 5 Seconds</strong><p><code>POST /ext/self-test</code> tests live <code>401</code>, <code>404</code>, <code>423</code>, and nonce round-trips while preserving user pause state.</p></div>
  </div>
</aside>

*Next:* [Agent Continue Showcase](agent-continue.html) · [Privacy & Trust](agent-continue/privacy.html) · [Multi-Assistant Guide](https://github.com/Spartina-Technology/agent-continue/blob/main/docs/ASSISTANTS.md) · [Windows Bridge Reference](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/README.md) · [Back to Engineering Blog](blog.html)

## First-Principles 4-Layer Windows–Linux Derivation (Pillar 4 Series Map)

Every design choice in Agent Continue derives from four strictly orthogonal layers—never conflated into one opaque "connection" toggle: **(1) Network & Split-Route Layer**, **(2) Transport Tunnel Layer** (persistent Cloudflare Workers OAuth 2.1 vs. OpenAI Official Tunnel stdio), **(3) Streamable HTTP / MCP Tool Protocol Layer** (`18 core + 8 toggleable Computer Use` tools), and **(4) Authorization & Server Policy Layer** (`mcp-security.mjs` Kill Switch + DPAPI + OpenSSH Agent Forwarding).

<figure class="kunling-figure" id="ac-4layer-derivation-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-4layer-workflow-derivation.svg" alt="First-principles 4-layer Windows-to-Linux derivation separating Network and Split-Route, Transport Tunnel, Streamable HTTP MCP Protocol, and OAuth/Policy Authorization across browser MV3, Windows bridge, and private Linux GPU nodes" loading="eager" decoding="async"></div>
<figcaption><strong>Figure — First-Principles 4-Layer Windows–Linux Derivation.</strong> Keeping network routing, transport tunnels, MCP tool schemas, and server authorization strictly orthogonal makes every failure diagnosable in seconds. <a href="figures/ac-4layer-workflow-derivation.svg">Open full-size SVG →</a> · <a href="figures/ac-4layer-workflow-derivation.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Continue the Agent Continue series: [Ch. 02 — MV3 Scheduler, Gemini Consent Guard & 26-Tool Unified Security Gate](blog-ac-02-security-relay.html) · [Ch. 03 — L1–L6 Reboot Recovery Ladder & `<5s` `/ext/self-test`](blog-ac-03-l1-l6-recovery.html) · [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).
