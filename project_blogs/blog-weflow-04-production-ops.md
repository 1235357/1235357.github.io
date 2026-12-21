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

At 32 seconds, two workers think they own job 42. Worker A started it, went quiet and just came back with a result. Worker B took over a second ago. Whose result do you accept?

Silence could mean a crash, a slow machine or a lost connection. The queue can’t tell which happened. It can keep a record of who last claimed the job.

<a id="1-sqlite-begin-immediate-single-lease-zero-clobber-staging-swap"></a>

<a id="atomic-lease-claim-begin-immediate-120s-stale-reclaim"></a>

## Give each attempt its own ID

A lease gives a worker a limited time to finish. Each time someone claims the job, the queue issues a fresh token. Job 42 keeps its number. The token changes. When a result arrives, the queue checks the worker and token against the current claim before saving it.

What if two workers try to claim the same job together? In SQLite, `BEGIN IMMEDIATE` starts a write transaction before the queue selects and updates the job. That keeps a second writer from changing the claim in the middle of the handoff.

Follow the top half of the diagram first. Watch the token change when B takes over. We’ll come back to the lower half when we look at the browser.

<figure class="kunling-figure" id="weflow-wal-staging-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-wal-lease-and-staging-swap.svg" alt="Top row: worker A claims a task, worker B reclaims it, and the hub accepts only B's matching token. Bottom row: build a separate release, test its assets, then switch the active release if checks pass." loading="eager" decoding="async"></div>
<figcaption>Lease fencing and staged swaps: Worker B's reclaim rotates the lease token to reject Worker A's stale write (top), while new web assets stage and verify separately before switching the active release (bottom). <a href="figures/weflow-wal-lease-and-staging-swap.svg">SVG →</a> · <a href="figures/weflow-wal-lease-and-staging-swap.drawio">Draw.io →</a></figcaption>
</figure>

## Who can finish job 42?

In this example the lease lasts 30 seconds. Cover the last column at 32 seconds. A finishes first. Does that matter?

| Time | Event | Hub Decision |
| --- | --- | --- |
| `0s` | Worker A claims task 42 | `owner=A, token=tok_A` |
| `30s` | Lease TTL expires | Expiry passed; A's status unknown |
| `31s` | Worker B reclaims | `owner=B, token=tok_B` |
| `32s` | Worker A posts `tok_A` | **Rejected** (stale token) |
| `33s` | Worker B posts `tok_B` | **Accepted** (`completed`) |

<a id="2-host-oom-guard-high-water-mark-circuit-breaker-dual-timer-fence"></a>

## Should another job start?

Suppose the timer fires while the previous run is still processing a large file. Starting a second copy could exhaust the machine’s memory. The design below asks two questions. Does the earlier run still hold the lock? Is there enough free memory for another job? Even after the lock clears, memory pressure can still be a reason to wait.

<figure class="kunling-figure" id="weflow-oom-timer-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-oom-and-dual-timer-guard.svg" alt="Design sketch showing that low memory and overlapping timer invocations are separate reasons to defer background work." loading="eager" decoding="async"></div>
<figcaption>Admission guards sketched before background execution: low host memory and an active timer lock each defer new background work independently. <a href="figures/weflow-oom-and-dual-timer-guard.svg">SVG →</a> · <a href="figures/weflow-oom-and-dual-timer-guard.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

<a id="show-a-successful-read-even-when-another-source-is-blocked"></a>

## Why did the notes panel stay blank?

The lower half of the first diagram shows how to update the console. Build and check the new files in a separate folder, then switch the active release pointer. Keep the old files available for tabs that still need them.

Even with every file in place, the console can look frozen. I worked on a case where separate panels shared a single wait. Try this in the browser console. The notes are ready immediately. The catalog finishes one step later. Predict which line appears first.

```js
{
  const notes = Promise.resolve("notes");
  let finish;
  const catalog = new Promise(resolve => { finish = resolve });
  Promise.all([notes, catalog]).then(items => console.log("Together:", ...items));
  notes.then(item => console.log("Separate:", item));
  catalog.then(item => console.log("Separate:", item));
  Promise.resolve().then(() => {
    console.log("Catalog finishes now");
    finish("catalog");
  });
}
```

Look for `Separate: notes` before `Catalog finishes now`. Both views use the same requests. Changing when each panel renders lets someone read the notes while the catalog loads.

## How WeFlow handles a silent worker {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's federation hub, where [`federation_client.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/federation_client.py#L141-L224) tracks both `owner` and `lease_token` across reclaims. I built the verification harness and updated our operator console to split shared loading promises so completed reads render independently.

The queue can reject a late database update. What happens if the worker already sent an email? Try the question below, then follow the missing reply in [Chapter 5](blog-weflow-05-evidence-and-completion.html).

For the wider system, see [Chapter 1](blog-weflow-harness.html) and the [WeFlow-Harness brief](projects/weflow-harness.html). [Serving Cutover](qwen-serving-cutover.html) covers switching model services.

## Does rejecting a late worker stop a duplicate email? {#quick-unseen-self-check}

Suppose Worker A sends an invoice email and stalls, Worker B reclaims job 42, and Worker A's late completion is rejected by the lease token check. Does rejecting Worker A's completion prevent a duplicate email?

<details>
<summary>Check yourself</summary>
<p>No—token rejection protects only the local job row after the first email has already left. Pass a deterministic invoice idempotency key to the mail service so Worker B's retry is deduplicated downstream.</p>
</details>
