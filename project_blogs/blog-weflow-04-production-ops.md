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

Worker A picks up job 42, freezes for half a minute, and its lease times out. Assuming Worker A crashed, the hub hands job 42 to Worker B. One second later, Worker A wakes up and submits its late result. A bare job number (`42`) cannot tell stale attempt 1 from active attempt 2.

Four simple operational guards keep long-running agent jobs predictable: unique lease tokens on every reclaim, staged frontend releases that never overwrite live files in place, memory and timer admission checks, and decoupled UI reads so one slow endpoint never hides healthy data.

<a id="1-sqlite-begin-immediate-single-lease-zero-clobber-staging-swap"></a>

<a id="atomic-lease-claim-begin-immediate-120s-stale-reclaim"></a>

## Fencing Leases & Zero-Clobber Swaps

Using SQLite Write-Ahead Logging (**WAL**) with `BEGIN IMMEDIATE` write locks, issue a fresh **lease token** every time a worker claims or reclaims a task, and reject any completion carrying an older token. Apply the same discipline to frontend deployments: never overwrite a live directory while open browser tabs are still fetching old JavaScript chunks—build and verify a fresh folder first, then flip the active release pointer atomically.

The diagram below pairs both safeguards: on top, Worker B's reclaim rotates the lease token so Worker A's late write bounces; on the bottom, candidate assets are staged and checked in isolation before switching the live pointer.

<figure class="kunling-figure" id="weflow-wal-staging-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-wal-lease-and-staging-swap.svg" alt="Top row: worker A claims a task, worker B reclaims it, and the hub accepts only B's matching token. Bottom row: build a separate release, test its assets, then switch the active release if checks pass." loading="eager" decoding="async"></div>
<figcaption>Lease fencing and staged swaps: Worker B's reclaim rotates the lease token to reject Worker A's stale write (top), while new web assets stage and verify separately before switching the active release (bottom). <a href="figures/weflow-wal-lease-and-staging-swap.svg">SVG →</a> · <a href="figures/weflow-wal-lease-and-staging-swap.drawio">Draw.io →</a></figcaption>
</figure>

## Lease Timeline & Admission Guards

Trace this simulated five-step timeline (with a 30-second lease time-to-live, **TTL**) to see how the hub tells two workers apart on the same task ID:

| Time | Event | Hub Decision |
| --- | --- | --- |
| `0s` | Worker A claims task 42 | `owner=A, token=tok_A` |
| `30s` | Lease TTL expires | Expiry passed; A's status unknown |
| `31s` | Worker B reclaims | `owner=B, token=tok_B` |
| `32s` | Worker A posts `tok_A` | **Rejected** (stale token) |
| `33s` | Worker B posts `tok_B` | **Accepted** (`completed`) |

<a id="2-host-oom-guard-high-water-mark-circuit-breaker-dual-timer-fence"></a>

A healthy process can still run out of memory if two scheduled jobs pile up on a busy host. Keep *health* separate from *admission*: before launching background work, check host RAM pressure (to avoid an out-of-memory, **OOM**, crash) and check whether an earlier timer tick still holds the run lock. The design sketch below shows those two deferral checks running independently before a background job starts.

<figure class="kunling-figure" id="weflow-oom-timer-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-oom-and-dual-timer-guard.svg" alt="Design sketch showing that low memory and overlapping timer invocations are separate reasons to defer background work." loading="eager" decoding="async"></div>
<figcaption>Admission guards sketched before background execution: low host memory and an active timer lock each defer new background work independently. <a href="figures/weflow-oom-and-dual-timer-guard.svg">SVG →</a> · <a href="figures/weflow-oom-and-dual-timer-guard.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

<a id="show-a-successful-read-even-when-another-source-is-blocked"></a>

## Decoupling Independent Reads

You can test the frontend side of this lesson in any browser console without a backend. Grouping two unrelated fetches inside one `Promise.all` before rendering means a stalled `catalogReq` leaves an already-completed `notesReq` invisible; attaching `.then(render)` to each request lets finished data appear right away:

```js
// Combined: hides `notes` while `catalog` stalls
Promise.all([notesReq, catalogReq]).then(rs => rs.forEach(render));
// Independent: `notes` renders as soon as it settles
Promise.all([notesReq.then(render), catalogReq.then(render)]);
```

## How WeFlow handles a silent worker {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's federation hub, where [`federation_client.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/federation_client.py#L141-L224) tracks both `owner` and `lease_token` across reclaims. I built the verification harness and updated our operator console to split shared loading promises so completed reads render independently.

Keep two limits in mind: lease fencing only guards the local SQLite job row (external side effects like emails need their own idempotency keys), and the memory/timer diagram above is a design sketch rather than an outage count. Continue with [Chapter 5](blog-weflow-05-evidence-and-completion.html) for missing delivery responses, review the full system in [Chapter 1](blog-weflow-harness.html) or the [WeFlow-Harness brief](projects/weflow-harness.html), or compare cutover checks in [Serving Cutover](qwen-serving-cutover.html).

## Does rejecting a late worker stop a duplicate email? {#quick-unseen-self-check}

Suppose Worker A sends an invoice email and stalls, Worker B reclaims job 42, and Worker A's late completion is rejected by the lease token check. Does rejecting Worker A's completion prevent a duplicate email?

<details>
<summary>Check yourself</summary>
<p>No—token rejection protects only the local job row after the first email has already left. Pass a deterministic invoice idempotency key to the mail service so Worker B's retry is deduplicated downstream.</p>
</details>
