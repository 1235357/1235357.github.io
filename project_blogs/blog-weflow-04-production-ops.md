---
title: "WeFlow-Harness: When a Worker Goes Quiet, Who Owns the Job?"
category: "Agents & MCP"
domain: "production-agent-ops"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - SQLite WAL
  - Zero-Clobber Deploy
  - OOM Guard
  - Dual-Timer Prevention
  - Production Ops
---

<a id="weflow-harness-ch-04-production-ops-battles-wal-single-lease-zero-clobber-staging-swap-oom-guards"></a>

# When a Worker Goes Quiet, Who Owns the Job?

Worker A claims job 42, stalls, and its lease expires. Worker B reclaims job 42, then Worker A wakes up and submits a late completion. A bare job ID cannot tell attempt 1 from attempt 2.

Monotonic lease tokens, staged atomic swaps, memory admission guards, and decoupled fan-out reads keep stale workers from clobbering fresh state and keep one slow upstream from hiding healthy data.

<a id="1-sqlite-begin-immediate-single-lease-zero-clobber-staging-swap"></a>

<a id="atomic-lease-claim-begin-immediate-120s-stale-reclaim"></a>

## Fencing Leases & Zero-Clobber Swaps

Issue a unique **lease token** inside SQLite `BEGIN IMMEDIATE` on every claim or reclaim, and reject completions carrying a stale token. For frontend deploys, never overwrite a live directory while open tabs still fetch old JS chunks—stage and verify a fresh directory, then swap the active pointer atomically.

<figure class="kunling-figure" id="weflow-wal-staging-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-wal-lease-and-staging-swap.svg" alt="Top row: worker A claims a task, worker B reclaims it, and the hub accepts only B's matching token. Bottom row: build a separate release, test its assets, then switch the active release if checks pass." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Token fencing &amp; staged swaps.</strong> Top: Worker B's reclaim rotates the lease token, rejecting Worker A's late write. Bottom: stage and verify candidate assets before switching the live release. <a href="figures/weflow-wal-lease-and-staging-swap.svg">SVG →</a> · <a href="figures/weflow-wal-lease-and-staging-swap.drawio">Draw.io →</a></figcaption>
</figure>

## Lease Timeline & Admission Guards

| Time | Event | Hub Decision |
| --- | --- | --- |
| `0s` | Worker A claims task 42 | `owner=A, token=tok_A` |
| `30s` | Lease TTL expires | Expiry passed; A's status unknown |
| `31s` | Worker B reclaims | `owner=B, token=tok_B` |
| `32s` | Worker A posts `tok_A` | **Rejected** (stale token) |
| `33s` | Worker B posts `tok_B` | **Accepted** (`completed`) |

<a id="2-host-oom-guard-high-water-mark-circuit-breaker-dual-timer-fence"></a>

Separate *health* from *admission*: check host RAM pressure and lock ownership before launching background jobs so overlapping timer ticks do not trigger an OOM cascade.

<figure class="kunling-figure" id="weflow-oom-timer-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-oom-and-dual-timer-guard.svg" alt="Design sketch showing that low memory and overlapping timer invocations are separate reasons to defer background work." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Admission vs. execution.</strong> Low memory and active timer locks each defer new background work independently. <a href="figures/weflow-oom-and-dual-timer-guard.svg">SVG →</a> · <a href="figures/weflow-oom-and-dual-timer-guard.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

<a id="show-a-successful-read-even-when-another-source-is-blocked"></a>

## Decoupling Independent Reads

```js
// Combined: hides `notes` while `catalog` stalls
Promise.all([notesReq, catalogReq]).then(rs => rs.forEach(render));
// Independent: `notes` renders immediately on settlement
Promise.all([notesReq.then(render), catalogReq.then(render)]);
```

## How WeFlow handles a silent worker {#applied-in-my-project-weflow-harness}

In [WeFlow-Harness](projects/weflow-harness.html), [`federation_client.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/federation_client.py#L141-L224) enforces `owner` + `lease_token` across reclaims, and our operator console split shared loading promises so completed reads render independently; see [Ch 01](blog-weflow-harness.html) and [Serving Cutover](qwen-serving-cutover.html).

Core hub by Yingda Yu and contributors; lease fencing guards local job records only (external side effects need idempotency keys), and the OOM figure is a design blueprint rather than an outage count.

## Check yourself {#quick-unseen-self-check}

**Scenario:** Worker A emails an invoice and stalls; Worker B reclaims the job; Worker A's late completion is rejected. Does that prevent a duplicate email?

<details>
<summary>Check yourself</summary>
<p>No—token rejection protects only the local job row after the email already left. Pass a deterministic invoice idempotency key to the mail service so Worker B's retry is deduplicated downstream.</p>
</details>
