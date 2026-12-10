# Designing Agent Continue v5.9.0: 6-Layer Health Diagnostics, Multi-Channel Relays, and Security-Unified MCP Control

> **Scope guardrail:** Documentation covers the released Agent Continue v5.9.0 extension and local Windows/OpenSSH bridge architecture (`127.0.0.1:39140..39150`); private cluster hosts, keys, and UIA credentials remain strictly excluded and fail-closed on host boundaries.

**Explore:** [Architecture & 26-Tool Setup](agent-continue.html) · [Extension Portal](agent-continue/index.html) · [Privacy & Security](agent-continue/privacy.html) · [简体中文 Blog Source](https://github.com/Spartina-Technology/agent-continue/blob/main/docs/ENGINEERING-BLOG.zh-CN.md) · [Spartina Repository](https://github.com/Spartina-Technology/agent-continue)

Modern AI coding and research workflows stall on two deceptively boring problems: browser tabs fall asleep mid-task or miss paired consent prompts, and local tool bridges silently turn green or trigger blind reinstalls after a Windows reboot, a port shift, or a TUN proxy route conflict. **Agent Continue v5.9.0** pairs an isolated Manifest V3 browser scheduler (**Product A**) with a 6-layer (`L1–L6`) observable Windows + OpenSSH MCP control bridge (**Product B**) exposing **`18 core + 8 toggleable Computer Use = 26 tools`**.

This article follows the **read-the-diagram-first, 5-stage progression** behind v5.9.0—showing **why naive scripts fail**, **how each failure motivated the production mechanism**, and **which bounded `<5s` runtime self-tests (`POST /ext/self-test`) and security gates hold every layer accountable**.

<figure class="kunling-figure" id="agent-continue-architecture-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-system-architecture.svg" alt="Agent Continue v5.9.0 end-to-end 3-swimlane architecture, L1–L6 self-test gates, and mcp-security.mjs parity across 18 core + 8 toggleable Computer Use tools" loading="lazy"></div>
<figcaption><strong>Figure 1 — End-to-End Architecture &amp; Unified Security Gate (1440×720).</strong> Browser MV3 automation, OS-persistent Windows Bridge, 6-layer diagnostics, OpenSSH jump-host routing, and shared <code>mcp-security.mjs</code> parity across HTTP and OpenAI Tunnel stdio. <a href="figures/agent-continue-system-architecture.svg" download="agent-continue-system-architecture.svg">Download SVG →</a> · <a href="figures/agent-continue-system-architecture.drawio" download="agent-continue-system-architecture.drawio">Editable Draw.io XML →</a></figcaption>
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

### Read the Architecture Diagram First (`① → ② → ③ → ④`)

1. **`① /ext/* loopback 39140..39150`**: The browser extension ([`background.js`](https://github.com/Spartina-Technology/agent-continue/blob/main/background.js) + [`bridge-origin.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge-origin.mjs)) never hardcodes a single localhost port. Instead, `discoverBridgeOrigin()` probes `127.0.0.1:39140..39150`, validates the local pairing token (`X-Agent-Continue-Ext-Token`), and syncs live Pause/Kill Switch and Computer Use policy state without leaking keys into extension storage.
2. **`② policy + mcp-stdio.env`**: Every Windows host operation flows through the 26-tool `agent-continue-windows-full-mcp` runtime ([`native/desktop-commander/windows-full-mcp.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/native/desktop-commander/windows-full-mcp.mjs)). Bridge setup ([`bridge/one-click-engine.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/one-click-engine.mjs)) writes `AC_BRIDGE_POLICY_FILE` and `AC_BRIDGE_AUDIT_LOG` into `mcp-stdio.env` (`--env-file=...`), so OpenAI Tunnel stdio inherits the exact same [`bridge/mcp-security.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/mcp-security.mjs) gate as Streamable HTTP.
3. **`③ Tunnel / OAuth / SSH -J`**: Allowed calls execute Windows PowerShell, bounded process sessions, filesystem mutations, Win32 UI Automation (`COMPUTER_USE_TOOLS`), or OpenSSH jump-host commands (`ssh_exec`, `research_ssh` reading `~/.ssh/config`) to reach private Linux/GPU clusters without exposing remote SSH ports to the public internet.
4. **`④ Kill Switch / Policy Reject` + Right Security Panel**: Whenever `paused === true`, the policy file is corrupt/unreadable (fail-closed), Computer Use is toggled off, or a tool targets blocked secrets (`.ssh` private keys, Chrome/Edge `Login Data`/`Cookies`, `.aws/credentials`, bridge secrets) or out-of-workspace paths, the shared decision tree in `mcp-security.mjs` stops execution before spawn and appends a redacted `blocked` record to `audit.jsonl`.

## Why Naive Browser Automation & Raw Tunnels Fail

A prototype of an autonomous assistant harness is easy to wire up in an afternoon—and surprisingly fast to fail in real multi-hour sessions:

1. **DOM click races duplicate or corrupt prompts**: Dispatching `element.value = ...` and `click()` in a background tab lets React/ProseMirror reconciliation overwrite prepared text, lose track of whether a prompt actually dispatched, or re-send after a delayed retry.
2. **Permissive "always allow" scripts click destructive actions**: Clicking the first affirmative button without semantic negative guards treats *"Merge and deploy"*, *"Push to main"*, or *"直接上线"* the same as *"Allow read_file"*.
3. **Hardcoded port `39140` + brittle `.vbs` startup wrappers lock users out**: A single conflicting local listener orphans Chrome Web Store `--cws-pure` clients, while UAC prompts or `wscript.exe` `.vbs` helpers get blocked by enterprise policies.
4. **Raw stdio servers skip HTTP middleware**: Guarding `/mcp` HTTP requests means nothing if `tunnel-client` spawns `windows-full-mcp.mjs` directly over stdin/stdout without reading `bridge-policy.json` or honoring Computer Use consent toggles.
5. **Unbuffered tunnel failover drops active sessions**: Immediately killing a working backup Quick Tunnel the instant a named tunnel emits a startup event severs in-flight tool calls during route propagation.

Each stage of Agent Continue v5.9.0 closes one of these failure modes cleanly, organized across an inspectable **6-Layer Verification Architecture (`L1–L6`)**: `L1 Browser & Consent`, `L2 Device & AtLogOn`, `L3 Tunnel / Workers Relay`, `L4 Identity / OAuth DCR`, `L5 Tools (18 core + 8 toggleable)`, and `L6 Kill Switch & Revocation`.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · FAIL-CLOSED BRIDGE</p>
<p class="compare-title">Shared <code>mcp-security.mjs</code> + unpaused boot SHA sync</p>
<p>HTTP relay and OpenAI Tunnel stdio evaluate the exact same <code>bridge-policy.json</code> Kill Switch, DPAPI secrets stay outside extension storage, and startup auto-polls retry transient transport hiccups cleanly without mutating paused states.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · UNGUARDED STDIO</p>
<p class="compare-title">Per-channel middleware &amp; raw fixed-port scripts</p>
<p>Enforcing consent checks only in HTTPS middleware leaves standalone stdio subprocesses wide open, while hardcoding port <code>39140</code> locks out strict CWS installs whenever another local tool listens on that socket.</p>
</div>
</div>

## Stage 1: Atomic Shadow DOM Commit & Safe Auto-Allow Guardrails

Instead of simulating clipboard paste or stealing OS tab focus, [`editor-commit.js`](https://github.com/Spartina-Technology/agent-continue/blob/main/editor-commit.js) executes `editorCommit()` in three explicit phases (`prepare`, `observe`, `commit`) bounded by an absolute deadline and page-identity lock (`pageGuard()`). Each candidate delivery binds a UUID `receiptBoundaryToken` in a bounded `Map` (`Symbol.for('agent-continue.editor-commit.v1')`, capped at 64 entries) so delayed replies cannot double-fill a composer or submit twice after manual user intervention.

On the confirmation side, [`adapter.js`](https://github.com/Spartina-Technology/agent-continue/blob/main/adapter.js) and [`content.js`](https://github.com/Spartina-Technology/agent-continue/blob/main/content.js) defend against both reckless destructive confirmations and subtle Google Gemini consent card misses (synthesized cleanly from the `Gemini-Bridge` consent pattern):

- `exactDenyTerms` and `sentenceDenyPattern` are classified **before** `highRiskActionOptionPattern` so explicit denials like *"暂不发布"* cleanly register as `kind: 'deny'` (`priority: 0`).
- `highRiskActionOptionPattern` explicitly rejects multi-word high-risk phrases (`merge and...`, `deploy and...`, `push and...`, `publish and...`, `delete and...`, `直接上线`, `先修复再上线`) from auto-click candidates, and `findDotChoicePrompt()` re-applies `!highRiskActionOptionPattern.test(...)` on single-option cards.
- **Gemini `gem-banner` & Paired-Button Consent Verification:** Matches `remy-confirmation-card`, `remy-confirmation-card-v2`, `section.gem-banner-container`, and `[data-preview-consent-card]` ONLY when paired visible Deny+Allow sibling controls coexist (`Don't allow / Deny / 不允许 / 取消` beside `Allow once / Allow / 允许一次`), excluding outer chrome response toolbars cleanly.

```text
Candidate button text
  ├─ matches exactDenyTerms / sentenceDenyPattern? ──▶ classify as deny (never auto-allow)
  ├─ matches highRiskActionOptionPattern?            ──▶ return null (require human click)
  └─ safe tool-approval option                       ──▶ bounded priority selection
```

## Stage 2: Zero-UAC Reboot Watchdog & `39140..39150` Port Fallback

Long-running local bridges die when a developer restarts Windows, logs off, or runs a conflicting daemon on port `39140`.

In [`bridge/Install-WindowsBridge.ps1`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/Install-WindowsBridge.ps1), installation adapts cleanly to privilege level without triggering UAC elevation dialogs:

- **Elevated sessions** register an OS-level Scheduled Task triggered at both `AtLogOn` and `AtStartup`.
- **Standard non-admin sessions** register a user-scoped Scheduled Task (`New-ScheduledTaskPrincipal -LogonType Interactive -RunLevel Limited`) with `RestartInterval = 1 minute` and `RestartCount = 999`, launching the Node daemon directly via hidden PowerShell/pwsh (`-WindowStyle Hidden`)—eliminating legacy `wscript.exe` `.vbs` wrappers—and falling back silently to a user Startup `.lnk` shortcut only when Task Scheduler policy forbids registration.

At runtime, [`bridge/windows-bridge-cli.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/windows-bridge-cli.mjs) records the bound port and PID in `%LOCALAPPDATA%\AgentContinueBridge\bridge-port.json` (`readLiveBridgePort()` validates both port bounds `1024..65535` and `isProcessAlive(pid)`). Both [`bridge/Install-AgentContinue-Bridge.cmd`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/Install-AgentContinue-Bridge.cmd) and [`connect.js`](https://github.com/Spartina-Technology/agent-continue/blob/main/connect.js) apply a **targeted post-reboot diagnostic ladder** instead of blindly proposing a full reinstall:

1. Probe `/readyz` vs `/ext/status` across `127.0.0.1:39140..39150`: if `/readyz === 200` and `/ext/status === 401/403`, report **L4 Pairing Expired** (re-pair browser only, zero reinstall).
2. If `/readyz === 200` and `L3` relay/tunnel is down, heal **L3 transport only** without flagging Gemini/Claude Workers users with false *"Needs OpenAI Key"* warnings in `popup.js` or `/ui`.
3. Only when all ports fail `/readyz`, surface **Wake Task Scheduler**, inspect logs, and keep full Win+R reinstall strictly as the final fallback.

Meanwhile, `onInstalled` (`reason === 'update'`) in [`background.js`](https://github.com/Spartina-Technology/agent-continue/blob/main/background.js) avoids nagging users after silent extension updates: auto-opening `connect.html` is skipped on non-Windows platforms, for pure scheduler users who never paired a local bridge, and whenever `payload?.security?.paused === true`, reserving automatic tab surfacing for fresh installs or unexpectedly disconnected active Windows Bridges.

## Stage 3: Dual Transport & `120s` Failover Stand-Down Cooldown

<figure class="kunling-figure" id="agent-continue-transport-diagram">
<div class="diagram-scroll-frame"><img src="figures/agent-continue-transport-recovery.svg" alt="Agent Continue v5.9.0 dual transport plane, Workers default, TUN Fake-IP diagnostics, DPAPI secrets, and 120-second failover recovery tree" loading="lazy"></div>
<figcaption><strong>Figure 2 — Dual Transport, DPAPI Secrets &amp; Failover Recovery (1440×720).</strong> Official OpenAI Tunnel + default persistent Cloudflare DO WebSocket Hibernation relay, <code>198.18.0.0/15</code> Fake-IP diagnostics, <code>39140..39150</code> loopback port negotiation, and the 120s grace cooldown before standing down backup tunnels. <a href="figures/agent-continue-transport-recovery.svg" download="agent-continue-transport-recovery.svg">Download SVG →</a> · <a href="figures/agent-continue-transport-recovery.drawio" download="agent-continue-transport-recovery.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="subsystem-table-wrap" role="region" aria-label="Agent Continue transport and failover subsystem decomposition">
<table class="subsystem-table">
<thead><tr><th>Node</th><th>Subsystem Component</th><th>Source Boundary</th><th>I/O Contract</th><th>Failure Mode Prevented</th></tr></thead>
<tbody>
<tr><td><span class="step-badge">1</span></td><td><strong>Pinned OpenAI Tunnel Stdio</strong></td><td><code>openai/tunnel-client v0.0.22</code> + <code>mcp-stdio.env</code></td><td>Inherits <code>AC_BRIDGE_POLICY_FILE</code> &amp; <code>AC_BRIDGE_AUDIT_LOG</code> without installer keys</td><td>MCP HTTP 409 init errors or secret leakage into child stdio environments</td></tr>
<tr><td><span class="step-badge">2</span></td><td><strong>Workers Default Relay (PKCE)</strong></td><td><code>bridge/worker-relay-client.mjs</code> (OAuth 2.1 + DCR cap)</td><td>Default <code>cloudflare-worker</code> with 256 KiB chunks &amp; <code>198.18.0.0/15</code> TUN check</td><td>Quick Tunnel URL loss across reboots &amp; silent Clash/VPN Fake-IP drops</td></tr>
<tr><td><span class="step-badge">3</span></td><td><strong>Windows DPAPI At-Rest Secrets</strong></td><td><code>protectAdminKeyAtRest()</code> (<code>one-click-engine.mjs</code>)</td><td>Encrypts Admin Key via <code>ProtectedData::Protect(..., CurrentUser)</code></td><td>Plaintext credential files left readable outside user DPAPI scope</td></tr>
<tr><td><span class="step-badge">4</span></td><td><strong>Zero-UAC Logon Watchdog</strong></td><td><code>bridge/Install-WindowsBridge.ps1</code></td><td><code>AtLogOn</code> Scheduled Task (<code>RestartInterval=1m</code>, no <code>.vbs</code>) or Startup <code>.lnk</code></td><td>UAC blocks, enterprise WSH disables, or dead bridge daemons after Windows reboot</td></tr>
<tr><td><span class="step-badge">5</span></td><td><strong>Bounded <code>/ext/self-test</code> &amp; Tunnel Broker</strong></td><td><code>bridge/public-endpoint.mjs</code> · <code>streamable-http-server.mjs</code></td><td>15m watchdog + <code>120s</code> stand-down + <code>404</code> unknown session + <code>423</code> pause verify</td><td>Stale MCP sessions, premature quick-tunnel teardown &amp; unverified tray greens</td></tr>
<tr><td><span class="step-badge">6</span></td><td><strong>Channel-Isolated Onboarding &amp; Guard</strong></td><td><code>connect.js</code> · <code>background.js</code> (<code>onInstalled</code>)</td><td>Separate ChatGPT / Gemini-Claude / CLI tabs + EN/ZH prompt parity</td><td>False "Needs OpenAI Key" alarms on Workers setups &amp; truncated EN prompts</td></tr>
</tbody>
</table>
</div>

### Read the Transport & Recovery Diagram First (`① → ② → ③ → ④`)

1. **`① Tunnel stdio · OAuth 2.1`**: ChatGPT / Your Dot connects over the pinned OpenAI Official Tunnel (`openai/tunnel-client` `v0.0.22`, SHA-256 verified), while Google Gemini, Anthropic Claude, and personal ChatGPT accounts connect over MCP `2025-11-25` Streamable HTTP backed by a Cloudflare Worker + SQLite Durable Object WebSocket Hibernation relay ([`bridge/worker-relay-client.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/worker-relay-client.mjs), OAuth 2.1 PKCE `S256`).
2. **`② DPAPI + mcp-stdio.env + Watchdog`**: On boot or restart, the host watchdog decrypts the stored OpenAI Admin Key with Windows DPAPI (`ProtectedData`), populates `mcp-stdio.env`, sets `mcp.stdio_send_initialized_notification: true` (preventing MCP HTTP `409` initialization failures), and monitors tunnel health.
3. **`③ 39140..39150 Bind & Standby`**: The Bridge binds cleanly within `39140..39150`, publishes `bridge-port.json`, and keeps the backup Quick Tunnel in synchronized `standby` ready for instant promotion.
4. **`④ Primary Outage → Failover` + Right Recovery Panel**: When the primary Named Tunnel or Worker Relay drops while `paused == false`, `triggerAutoFailoverIfReady()` promotes the backup `cloudflared` Quick Tunnel. When the primary recovers, `standDownAutoFailoverIfActive()` in [`bridge/public-endpoint.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/public-endpoint.mjs) waits `failoverStandDownDelayMs` (`120000` ms / **120 seconds**) before calling `performStandDownAutoFailover()`—giving in-flight MCP calls and DNS caches time to drain smoothly instead of severing active clients. If `paused === true`, `stopManagedOnlyForPause()` tears down managed tunnels immediately and stays fail-closed.

On the Cloudflare Workers Free-Plan transport path, `v5.9.0` switches the remote onboarding default cleanly from ephemeral Quick Tunnels (`TryCloudflare` URL changes on reboot) to persistent **`cloudflare-worker`**. [`bridge/worker-relay-client.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/worker-relay-client.mjs) pairs WebSocket hibernation with deterministic chunked framing (`MAX_RELAY_CHUNK_BYTES = 256 * 1024`, `MAX_RELAY_BODY_BYTES = 8 * 1024 * 1024`), while [`bridge/public-endpoint.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/public-endpoint.mjs) detects **`198.18.0.0/15` TUN Fake-IP** proxy loops and Cloudflare `429` / Error `1033` drops with actionable repair diagnostics.

## Stage 4: Stdio Parity (`mcp-security.mjs`), Bounded Self-Test & Windows DPAPI

Before v5.6.0, closing the local HTTP port or pausing the Bridge could still leave a standalone OpenAI Tunnel stdio child unguarded unless configured externally. v5.9.0 unifies both transports under [`bridge/mcp-security.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/mcp-security.mjs) across **`18 core + 8 toggleable Computer Use = 26 tools`**, while adding `<5s` bounded **`POST /ext/self-test`** & **`POST /api/self-test`** verification:

- **Default Stdio Enforcement**: [`native/desktop-commander/windows-full-mcp.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/native/desktop-commander/windows-full-mcp.mjs) (`SERVER_VERSION = '5.9.0'`, byte-for-byte SHA-256 aligned with `native/bootstrap/payload/windows-full-mcp.mjs`) imports `createSecurityGuard` and `annotateToolDefinition` from `../../bridge/mcp-security.mjs`. `startStdioServer()` enforces `bridge-policy.json` automatically alongside Streamable HTTP (`404` on unknown `Mcp-Session-Id` + 2h/256 session caps).
- **Bounded `<5s` End-to-End Self-Test (`L5` & `L6`)**: Validates unauthenticated `POST /mcp` (`401`), live `initialize` -> `echo` nonce + `windows_status` round-trip (`self-test` principal in `audit.jsonl`), active public `/readyz` + OAuth `.well-known` HTTPS checks, revoked bearer rejection (`401`), and transient reversible pause gating (`423 BRIDGE_PAUSED`).
- **Zero-Secret Env Handoff**: `resolveStdioSecurityPaths()` reads `AC_BRIDGE_POLICY_FILE` and `AC_BRIDGE_AUDIT_LOG` (written by `bridge/one-click-engine.mjs` into `mcp-stdio.env`, or resolved relative to `[\\/]app[\\/]native[\\/]desktop-commander$` if invoked standalone). Sensitive installer secrets (`OPENAI_ADMIN_KEY`, `CLOUDFLARED_TOKEN`, `RELAY_SECRET`, etc.) are stripped from child environments via `STRIPPED_ENV_PATTERN`.
- **Unified Decision Gate**:
  1. `syncPolicyFromDisk()` hot-reloads `bridge-policy.json`; parse or lstat failures fail closed (`paused = true`, `computerUseEnabled = false`).
  2. When `!computerUseEnabled`, all 8 `COMPUTER_USE_TOOLS` are hidden from `tools/list` and blocked with `computer_use_disabled`.
  3. Filesystem and shell calls validate normalized `realpathSync.native()` paths and commands against `SENSITIVE_PATH_PATTERNS` / `SENSITIVE_SHELL_PATTERNS` (blocking `.ssh` keys, `.aws/credentials`, `.azure/accessTokens.json`, `.npmrc`, `.git-credentials`, browser `Login Data`/`Cookies`, and `AgentContinueBridge` secrets/logs) plus workspace boundaries when `fullAccess` is false.
  4. Allowed calls run and log `{ status: 'ok' | 'error', durationMs }` into `audit.jsonl`; blocked calls log `'blocked'` with `sanitizeAuditString()` redaction and return a sanitized error.

For OpenAI Admin Key storage during one-click setup, `protectAdminKeyAtRest()` and `unprotectAdminKeyAtRest()` in [`bridge/one-click-engine.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/one-click-engine.mjs) encrypt credentials with Windows DPAPI `[Security.Cryptography.ProtectedData]::Protect(..., CurrentUser)` into `secrets/openai-admin-key.dpapi` (removing any legacy `openai-admin-key.txt` plaintext file and applying restrictive ACLs).

## Stage 5: Cold Verification & Clean Multi-Target Packaging

Release correctness is enforced mechanically before any archive or tag ships:

- **Isolated Distribution Builds**: [`scripts/package.py`](https://github.com/Spartina-Technology/agent-continue/blob/main/scripts/package.py) emits four distinct, allowlist-audited ZIP bundles—`agent-continue-5.9.0.zip` (full unpacked, excluding legacy `2.2.1.md` / `store-2.1.0-*.png` bloat), `agent-continue-5.9.0-cws-store.zip` (zero `nativeMessaging`, strict `self` CSP + `127.0.0.1:39140..39150` fallback), `agent-continue-5.9.0-firefox.zip` (Firefox 140.0+ MV3 manifest), and `agent-continue-windows-bridge.zip` (bundling `bridge/mcp-security.mjs`).
- **Headed Chromium + Parity CI Gates**: CI and release checks combine `check_version_parity.py`, `gemini-consent-tests.mjs`, headed Playwright suites (`TEST_HEADED=1`), `npm run check`, `test_package.py`, `test_release_source.py`, and `test_windows_release_workflow.py` cleanly without `dist/` workspace pollution.

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A Windows bridge upgrades from an earlier profile build to <code>v5.9.0</code> while the user left the local Kill Switch <strong>paused</strong>. During boot recovery, <code>configureOrUpgradeOfficialProfile()</code> checks whether to rewrite <code>official-runtime-startup.json</code>, and the user clicks <strong>Run Bounded Self-Test (L5 &amp; L6)</strong>.</p>
<p><strong>Question:</strong> Should <code>syncNativeProfileShaIfUnpaused()</code> sync startup SHAs or restart tunnels while <code>paused === true</code>, and which HTTP status does the self-test pause-gate probe record for paused <code>/mcp</code> tool calls?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: fail-closed pause invariant &amp; bounded self-test custody</summary>
<p>No: both <code>syncNativeProfileShaIfUnpaused()</code> and <code>bootVerifyOnly</code> fail closed whenever paused anywhere, leaving tunnels stopped and preserving manual pause custody. When <code>POST /ext/self-test</code> observes <code>paused === true</code>, it preserves the Kill Switch unchanged and verifies <code>423 Locked</code> (<code>BRIDGE_PAUSED</code>), while standalone stdio calls read <code>bridge-policy.json</code> via <code>mcp-security.mjs</code> and record redacted <code>blocked</code> audit entries.</p>
</details>

*Next:* [Agent Continue Showcase](agent-continue.html) · [Privacy & Trust](agent-continue/privacy.html) · [Multi-Assistant Guide](https://github.com/Spartina-Technology/agent-continue/blob/main/docs/ASSISTANTS.md) · [Windows Bridge Reference](https://github.com/Spartina-Technology/agent-continue/blob/main/bridge/README.md) · [Back to Engineering Blog](blog.html)
