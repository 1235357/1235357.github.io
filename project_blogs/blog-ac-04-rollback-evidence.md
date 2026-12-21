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

An updater swaps the active symlink from `V3` to candidate `V2`, runs a startup check, and `V2` crashes. If rollback restores only `current → V3` and forgets `previous`, then `previous` now points to `V3` as well—silently destroying your escape hatch back to `V1`.

Crash-safe upgrades require two principles: **(1) immutable versioned directories** guarded by **dual atomic pointers** (`current` and `previous`) that both revert on failure, and **(2) process-identity readback** separating "files staged on disk" from "new binary actually serving."

## Dual-Pointer Atomic State Machine

Keep every release immutable in its own directory and track two distinct JSON pointers:

- `current-release.json`: which verified directory the launcher executes next.
- `previous-release.json`: which verified fallback an explicit rollback restores.

Before activating a candidate, snapshot *both* pointers. On startup check failure, restore *both* atomically so rollback history stays untouched.

## Worked Upgrade Trace (`V3` active, `V1` previous, `V2` failing candidate)

| Phase | `current-release.json` | `previous-release.json` | Safe Rollback Target? |
| --- | :---: | :---: | --- |
| Before upgrade | `V3` | `V1` | `V1` intact |
| Candidate `V2` staged & activated | `V2` | `V3` | Startup check running |
| Naive single-pointer revert | `V3` | **`V3` (corrupted!)** | `V1` lost |
| Dual-pointer revert on failure | **`V3`** | **`V1`** | **`V1` preserved** |

**Staging vs. Running Identity:** Reusing an already-running healthy daemon during install does *not* prove the new release booted. Verify the running process's authenticated release ID matches the staged release ID:

| Signal | What It Proves |
| --- | --- |
| Installer logs staged release ID | Immutable files exist on disk |
| Existing daemon responds healthy | An older process is alive—check its release ID |
| Authenticated loopback returns staged ID | New binary is actually serving locally |

## How Agent Continue rolls back an update {#applied-in-my-project-agent-continue-v591}

In [Agent Continue v5.9.1](projects/agent-continue.html) ([Showcase](agent-continue.html) · [v5.9.1 Release](https://github.com/Spartina-Technology/agent-continue/releases/tag/v5.9.1)), [`release-manager.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs#L596-L808) snapshots and restores both pointers, and [`immutable-upgrade.test.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/immutable-upgrade.test.mjs#L211-L317) verifies rollback and manifest rejection locally (Node.js 22.13+):

```bash
node --test --test-name-pattern="atomic pointer swap rolls back cleanly" bridge/immutable-upgrade.test.mjs
```

A later [Windows installer snapshot](https://github.com/Spartina-Technology/agent-continue/blob/24947e58d184251ec5b4889327b19db2fb25367a/bridge/README.md#L39-L54) added separate release-identity readback checks verified across PowerShell 5.1 and 7 ([CI run](https://github.com/Spartina-Technology/agent-continue/actions/runs/48757975447)). Spartina Technology release `v5.9.1`; temporary-directory fixtures validate local pointer swaps and manifest guards, while hosted client continuity requires a live end-to-end check.

## Check yourself {#quick-unseen-self-check}

**Scenario:** Power fails immediately after `current-release.json` flips to candidate `V2`, before the startup check finishes or reverts. After reboot, the pointer still names `V2`. What can you conclude, and how do you settle upgrade state?

<details>
<summary>Check yourself</summary>
<p>The pointer tells you only which candidate was selected before power loss—not that it passed verification. Validate <code>V2</code>'s files against its manifest, boot or probe the process to confirm authenticated release-ID readback, and inspect L1–L6 health via <a href="blog-ac-03-l1-l6-recovery.html">Ch 03</a>.</p>
</details>
