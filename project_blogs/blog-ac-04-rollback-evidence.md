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

# Agent Continue Ch. 04 — What survives a failed upgrade?

The Windows Bridge has a working release and a previous release it can restore. An installer stages a candidate and selects it for a startup check. The check fails. The installer can recover the bridge by selecting the working release again, but if it keeps the wrong previous-release pointer, the next rollback can select a version the operator did not intend. The release manager records both pointers before testing a candidate and restores both on the failure path. [Activation and recovery code at Agent Continue v5.9.1](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs#L596-L699)

## Trace which release each file selects

A release directory holds a fixed copy of the program files. The launcher uses `current-release.json` to choose the directory for a new launch. The release manager uses `previous-release.json` as the candidate for an explicit rollback and verifies the selected directory before switching to it. The two files answer different questions. Read them together when diagnosing an upgrade. [Launcher resolution](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs#L756-L808) · [Explicit rollback and verification](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs#L701-L750)

The published test installs three numbered fixtures into a temporary directory. In its second failed upgrade, the active release starts at V3 and the previous one at V1. The candidate is V2. Trace both pointers through the startup check. [Test arrange, act, and assertions](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/immutable-upgrade.test.mjs#L211-L317)

| Point in the test | Current | Previous |
| :--- | :--- | :--- |
| V3 has already passed activation | V3 | V1 |
| The installer selects V2 and begins the check | V2 | V3 |
| The check fails and the installer restores both pointers | V3 | V1 |

Each pointer replacement is atomic. The installer performs two replacements, with a check and recovery path around them. Restoring only the current pointer would leave V3 as both current and previous, so an operator would lose the pointer to V1. The test reads back the files themselves and checks that a later explicit rollback still selects V1. [Pointer writes and failure path](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/release-manager.mjs#L613-L688)

## Replay the failed upgrade

With Git and Node.js 22.13.0 or newer installed, run these commands from a directory where you want a new source checkout. The test stages fixture files in temporary directories and simulates startup check failures. It runs locally without modifying the bridge you use. [Published v5.9.1 release](https://github.com/Spartina-Technology/agent-continue/releases/tag/v5.9.1) · [Fixture setup](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/immutable-upgrade.test.mjs#L211-L246)

```text
git clone --branch v5.9.1 --depth 1 https://github.com/Spartina-Technology/agent-continue.git
cd agent-continue
node --test --test-name-pattern="atomic pointer swap rolls back cleanly" bridge/immutable-upgrade.test.mjs
```

Look for one passing test. The assertions also check that a failed first install leaves the current pointer absent, and that explicit rollback refuses a previous release whose files fail verification. The test covers the release manager's response to controlled failures. A real upgrade also needs a startup observation from the selected release. [Test assertions](https://github.com/Spartina-Technology/agent-continue/blob/27bf9c7089f459cef6f610a7beda2f4290479be0/bridge/immutable-upgrade.test.mjs#L217-L316)

## Check which release is running

An installer can finish preparing an update while a working daemon continues to serve requests. That was the next question for the Windows installer. In the December 11 public source snapshot, the installer reports preparation and process identity separately. [Versioned installer notes](https://github.com/Spartina-Technology/agent-continue/blob/24947e58d184251ec5b4889327b19db2fb25367a/bridge/README.md#L39-L54)

| Observation | Supported conclusion |
| :--- | :--- |
| The installer reports the prepared release ID. | The release is staged and has an identity to compare with a process readback. |
| The installer reuses an existing authenticated daemon. | An existing daemon is available. Check its release identity before counting it as an upgrade. |
| A newly launched daemon reports the prepared ID through authenticated loopback. | The local process that answered matches the prepared release. |

Run the rollback exercise above at v5.9.1. The later source snapshot has its own Windows fixtures for release readback and tunnel evidence. Those four checks passed in Windows PowerShell 5.1 and PowerShell 7. To verify operation from a hosted client or after a cold restart, collect a result from that particular path. [Windows release-identity workflow](https://github.com/Spartina-Technology/agent-continue/actions/runs/48757975447)

## Apply the checks to an interrupted install

A machine loses power after the current pointer changes to a candidate but before anyone records the startup check's result. When it restarts, the pointer still names the candidate. What can the operator conclude, and what evidence would settle whether the upgrade succeeded?

<details>
<summary>Check yourself</summary>

<p>The pointer identifies the candidate selected for launch. Check the candidate's files against its manifest, then obtain a startup result and verify the identity of the process that produced it. The temporary-directory test above waits for the failure callback and its recovery path to finish. A power loss can interrupt that path before either outcome is recorded. A new startup check establishes what works now. To establish the outcome before the interruption, look for a startup record from that original attempt. For a live process, continue with the <a href="blog-ac-03-l1-l6-recovery.html">bridge diagnosis walkthrough</a>.</p>

</details>
