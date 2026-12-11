---
title: "Agent Continue Ch. 03 — L1–L6 Reboot Recovery Ladder & Bounded <5s /ext/self-test"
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
  - TUN Fake-IP
---

# Agent Continue Ch. 03 — L1–L6 Reboot Recovery Ladder & Bounded `<5s` `/ext/self-test`

Start with the most frustrating failure mode in local-to-cloud desktop tooling: **the single red "Disconnected" badge.**

After a Windows reboot, a VPN toggle, or a port collision on `127.0.0.1:39140`, an earlier version of Agent Continue simply showed `"Bridge Disconnected — Reinstall?"`. Users clicked Reinstall blindly—wiping working DPAPI tokens or restarting healthy tunnels—when the real problem was just an expired extension pairing token (`HTTP 401`) or a Clash/VPN TUN driver hijacking Cloudflare's DNS with a `198.18.0.0/15` Fake-IP!

In **Agent Continue `v5.9.1`**, we replaced the single binary status light with a **6-layer (`L1–L6`) targeted diagnostic ladder**, a non-admin `AtLogOn` (`InteractiveToken` + `RestartInterval`) self-healing Windows Scheduled Task, `120s` failover stand-down hysteresis, and a **bounded `< 5s` `POST /ext/self-test`** endpoint that probes live end-to-end execution on demand.

---

## 1. The L1–L6 Targeted Reboot & Recovery Ladder

Read **Figure 1** to see how each failure maps to one specific repair action—never blind reinstall:

<figure class="kunling-figure" id="ac-l1-l6-recovery-figure">
<div class="diagram-scroll-frame"><img src="figures/ac-l1-l6-reboot-ladder.svg" alt="Agent Continue v5.9.1 L1 through L6 reboot recovery ladder separating L1 extension permissions, L2 loopback /readyz 200 on ports 39140 to 39150, L3 Cloudflare Workers relay and 198.18 Fake-IP TUN detection, L4 /ext/status 401/403 re-pairing, L5 bounded 5-second POST /ext/self-test, and L6 OpenSSH Agent Forwarding jump-host" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — L1–L6 Targeted Reboot Recovery Ladder &amp; <code>&lt;5s</code> Bounded <code>/ext/self-test</code>.</strong> Separating process liveness (<code>/readyz 200</code>) from extension auth (<code>/ext/status 401</code>) and TUN Fake-IP routing eliminates blind reinstalls. <a href="figures/ac-l1-l6-reboot-ladder.svg">Open full-size SVG →</a> · <a href="figures/ac-l1-l6-reboot-ladder.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Layer | Exact Probe | Healthy Signal | Failure Signal | Targeted Action (No Blind Reinstall!) |
| :---: | :--- | :--- | :--- | :--- |
| **L1** | Chrome/Edge MV3 host permissions | Extension loaded, `host_permissions` covers `39140..39150` | Missing port permission after `--cws-pure` drift | Sync `manifest.json` CSP & loopback range `39140..39150` |
| **L2** | `GET 127.0.0.1:39140..39150/readyz` | `HTTP 200` + version + active PID | `ECONNREFUSED` across all 11 ports | Restart non-admin `AtLogOn` Scheduled Task (`InteractiveToken`) |
| **L3** | Relay `/readyz` + DNS IP check | Persistent `cloudflare-worker` `200`; public IP | `Error 1033` or `198.18.0.0/15` TUN Fake-IP | Flag VPN/TUN bypass rule; honor `120s` stand-down before fallback |
| **L4** | `GET /ext/status` with extension token | `HTTP 200` paired | `HTTP 401 / 403` (while `/readyz == 200`!) | Trigger **Re-Pair Token** only—daemon is healthy! |
| **L5** | `POST /ext/self-test` (`< 5s` bound) | Live `echo` + `windows_status` pass + `401/404/423` gate checks | Timeout or policy parity failure | Inspect `mcp-security.mjs` pause state or stale session ID |
| **L6** | `ssh_exec` via Windows `ssh-agent` | Named `~/.ssh/config` host responds cleanly | Agent socket locked or VPN split-route missing | Verify `ssh-add -L` and campus split-route without exposing keys |

---

## 2. Why Immutable Versioned Releases + `< 5s` `/ext/self-test` Close the Upgrade Race

Two operational discoveries shaped `v5.9.1`:

1. **Bounded `< 5s` `/ext/self-test` beats passive health pings:** A daemon can return `HTTP 200` on `/readyz` while its MCP JSON-RPC dispatcher is wedged or its `paused` Kill Switch (`423`) is misconfigured. `POST /ext/self-test` executes an actual loopback round-trip verifying unauthenticated `401` rejection, unknown-session `404` rejection, live `echo` + `windows_status` tool execution, and Kill Switch `423` semantics—all capped strictly under `5 seconds`.
2. **Immutable versioned release directories (`releases/<ver>/` + atomic `current` pointer):** Overwriting `bridge/*.mjs` in place while Node is restarting after a self-update creates a startup race where half-written ESM modules fail to load. Staging every upgrade into an immutable versioned folder and flipping the active launch pointer atomically keeps manual pause, revocation, and running sessions intact without UAC prompts.

---

## 3. Honest Boundary & Unseen Diagnostic Self-Check (`学习观`)

**Honest boundary:** Non-admin `AtLogOn` (`InteractiveToken`) Scheduled Tasks intentionally start when the user logs into Windows—not at pre-logon boot—so DPAPI user-scoped secrets stay locked behind the Windows login password. Headless unattended server operation before logon is intentionally out of scope for a desktop user bridge.

> **Unseen transfer check:** After a Windows reboot, a user reports Agent Continue cannot run tools. You inspect L2 and L4: `GET http://127.0.0.1:39141/readyz` returns **`HTTP 200`**, while `GET http://127.0.0.1:39141/ext/status` returns **`HTTP 401`**.
> 1. Is the Windows Bridge daemon down, or is it running on a fallback port?
> 2. What is the single minimal recovery action—and why is reinstalling the daemon the wrong move?
>
> *Check yourself:* (1) The daemon IS healthy and running on fallback port `39141` (`39140` was occupied, and `/readyz` returned `200`). (2) Trigger **L4 token re-pairing** between the extension and `:39141`; reinstalling the daemon wastes time and does not fix a stale extension pairing token.
