---
title: "Agent Continue Ch. 04 - What survives a failed upgrade?"
category: "Agents & MCP"
domain: "agent-continue-diagnostics"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Agent Continue
  - Windows Bridge
  - Release Verification
  - Rollback
---

# Agent Continue Ch. 04 — What Survives a Failed Upgrade?

Your desktop bridge is running version 3 cleanly, and version 1 is still saved on disk as your last known-good fallback. You try upgrading to a candidate build, version 2, and it crashes during startup. The updater sends you back to version 3—so the machine still works. Yet if rollback only resets the "current" pointer and leaves the "previous" pointer pointing at version 3 as well, your escape hatch back to version 1 just disappeared silently.

Crash-safe upgrades rely on two small rules: **(1) immutable versioned folders** controlled by **two atomic pointer files** (`current` and `previous`) that both revert together on failure, and **(2) process-identity readback** so you never confuse "new files copied to disk" with "new program actually running."

## Dual-Pointer Atomic State Machine

Keep every installed release unchanged inside its own folder and store two separate small JSON pointer files:

- `current-release.json`: which verified folder the launcher starts next.
- `previous-release.json`: which verified fallback an explicit rollback restores.

Before activating a new candidate, save a snapshot of *both* pointers. If the startup check fails, restore *both* files atomically so rollback history stays exactly as it was before the failed attempt.

## Worked Upgrade Trace (`V3` active, `V1` previous, `V2` failing candidate)

In this simulated trace, watch what happens to `previous-release.json` when candidate `V2` fails startup:

| Phase | `current-release.json` | `previous-release.json` | Safe Rollback Target? |
| --- | :---: | :---: | --- |
| Before upgrade | `V3` | `V1` | `V1` intact |
| Candidate `V2` staged & activated | `V2` | `V3` | Startup check running |
| Naive single-pointer revert | `V3` | **`V3` (corrupted)** | `V1` lost |
| Dual-pointer revert on failure | **`V3`** | **`V1`** | **`V1` preserved** |

**Staged files vs. running process:** If an installer sees an already-running daemon answer healthy on localhost, that does *not* prove the new release booted—an older process could still be holding the port. Confirm that the authenticated local status endpoint reports the exact release ID you just staged:

| Signal | What It Proves |
| --- | --- |
| Installer logs staged release ID | Immutable files exist on disk |
| Existing daemon responds healthy | Some process is alive—still check its release ID |
| Authenticated loopback returns staged ID | The new binary is actually serving locally |

## How Agent Continue rolls back an update {#applied-in-my-project-agent-continue-v591}

I created Agent Continue at Spartina Technology. In release `v5.9.1`, `release-manager.mjs` snapshots and restores both pointers atomically, and `immutable-upgrade.test.mjs` exercises rollback and manifest checks locally in a temporary directory with Node.js 22.13+ (no private servers required):

```bash
node --test --test-name-pattern="atomic pointer swap rolls back cleanly" bridge/immutable-upgrade.test.mjs
```

A later Windows installer update added separate release-identity readback checks verified in CI across PowerShell 5.1 and PowerShell 7. Temporary-directory fixtures validate local pointer swaps and manifest guards on one machine; verifying hosted client continuity still requires a live end-to-end check.

- Overview: [Agent Continue brief](projects/agent-continue.html), [6-layer showcase](agent-continue.html), and [v5.9.1 release](https://github.com/Spartina-Technology/agent-continue/releases/tag/v5.9.1).
- Implementation and CI checks: dual-pointer swap logic in [`release-manager.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs#L596-L808), rollback tests in [`immutable-upgrade.test.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/immutable-upgrade.test.mjs#L211-L317), installer readback notes in [`bridge/README.md`](https://github.com/Spartina-Technology/agent-continue/blob/24947e58d184251ec5b4889327b19db2fb25367a/bridge/README.md#L39-L54), and the [Windows PowerShell CI run](https://github.com/Spartina-Technology/agent-continue/actions/runs/48757975447).

## What if power fails mid-swap? {#quick-unseen-self-check}

Suppose power fails right after `current-release.json` flips to candidate `V2`, before the startup check finishes or reverts. After reboot, the pointer still names `V2`. What can you conclude, and how do you settle upgrade state?

<details>
<summary>Check yourself</summary>
<p>The pointer proves only which candidate was selected before power loss—not that it passed verification. Validate <code>V2</code>'s files against its manifest, start or probe the process to confirm authenticated release-ID readback, and inspect L1–L6 health via <a href="blog-ac-03-l1-l6-recovery.html">Chapter 3</a>.</p>
</details>
