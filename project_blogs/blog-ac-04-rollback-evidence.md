---
title: "Agent Continue Ch. 04 - What survives a failed upgrade?"
category: "Agents & MCP"
domain: "agent-continue-diagnostics"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Agent Continue
  - Windows Bridge
  - Release Verification
  - Rollback
---

# Agent Continue Ch. 04 — What Survives a Failed Upgrade?

An update fails. You restart the old version, and the bridge comes back online. A week later you need to roll back one more version. You click Rollback and the very same version starts again. What went wrong?

In this example the installer repaired the startup setting but overwrote the name of the fallback. The older files are still on disk. The launcher has lost the directions to them.

## Which version starts next? Which one can you go back to?

Agent Continue keeps each release in its own folder. The launcher reads two small JSON files. Each contains a pointer, a reference to one of those folders.

- `current-release.json`: which verified folder the launcher starts next.
- `previous-release.json`: which verified fallback an explicit rollback restores.

Before trying an update, save both references. You’ll need them if the new version fails its startup check.

## A failed update, one file at a time

Treat V1, V2 and V3 as labels in this example. V3 works, V1 is the fallback, and we want to try V2. Cover the last column and predict what Rollback will launch in each row. The last two rows show alternative ways to recover from the same failure.

| Phase | `current-release.json` | `previous-release.json` | Safe Rollback Target? |
| --- | :---: | :---: | --- |
| Before upgrade | `V3` | `V1` | `V1` intact |
| Candidate `V2` staged & activated | `V2` | `V3` | Startup check running |
| Naive single-pointer revert | `V3` | **`V3` (corrupted)** | `V1` lost |
| Dual-pointer revert on failure | **`V3`** | **`V1`** | **`V1` preserved** |

## A healthy reply from the wrong version

Imagine that V3 is still listening when the installer finishes copying V2. A health check succeeds. Which version answered? Ask the running bridge for its release ID over an authenticated local connection and compare that ID with the one you installed.

| Signal | What It Proves |
| --- | --- |
| Installer logs staged release ID | Immutable files exist on disk |
| Existing daemon responds healthy | Some process is alive—still check its release ID |
| Authenticated loopback returns staged ID | The new binary is actually serving locally |

## How Agent Continue rolls back an update {#applied-in-my-project-agent-continue-v591}

In Agent Continue `v5.9.1`, I used `release-manager.mjs` to save both references before activation and restore them on failure. From the repository root, run this test with Node.js 22.13 or later. It creates a temporary directory for the releases.

```bash
node --test --test-name-pattern="atomic pointer swap rolls back cleanly" bridge/immutable-upgrade.test.mjs
```

The test checks the saved pointers and release files. To find out which process answered, the Windows installer gained a separate release ID check. The linked CI run covers PowerShell 5.1 and 7. To check whether a connected client survives an upgrade, keep a client connected and try a request after the switch.

- Overview: [Agent Continue brief](projects/agent-continue.html), [connection guide](https://spartina-technology.github.io/agent-continue/#ac-steps-title), and [v6.3.0 release](https://github.com/Spartina-Technology/agent-continue/releases/tag/v6.3.0).
- Implementation and CI checks: dual-pointer swap logic in [`release-manager.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs#L596-L808), rollback tests in [`immutable-upgrade.test.mjs`](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/immutable-upgrade.test.mjs#L211-L317), installer readback notes in [`bridge/README.md`](https://github.com/Spartina-Technology/agent-continue/blob/24947e58d184251ec5b4889327b19db2fb25367a/bridge/README.md#L39-L54), and the [Windows PowerShell CI run](https://github.com/Spartina-Technology/agent-continue/actions/runs/48757975447).

## What if power fails mid-swap? {#quick-unseen-self-check}

Suppose power fails right after `current-release.json` flips to candidate `V2`, before the startup check finishes or reverts. After reboot, the pointer still names `V2`. What can you conclude, and how do you settle upgrade state?

<details>
<summary>Check yourself</summary>
<p>The pointer proves only which candidate was selected before power loss—not that it passed verification. Validate <code>V2</code>'s files against its manifest, start or probe the process to confirm authenticated release-ID readback, and inspect L1–L6 health via <a href="blog-ac-03-l1-l6-recovery.html">Chapter 3</a>.</p>
</details>
