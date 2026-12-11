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

# When a worker goes quiet, who owns the job?

A worker picks up a queued task and stops checking in. Another worker eventually claims it. Then the first worker comes back with a result. Which result should the controller accept?

A task ID tells us which job finished. It cannot tell us which attempt produced the result. The public WeFlow federation hub keeps an owner and a lease token on the row. A lease gives a worker a temporary claim on a job. When a second worker reclaims it, the hub issues a different token. That small change lets us tell the two attempts apart. [Read the pinned hub implementation](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/federation_client.py#L141-L224)

<a id="1-sqlite-begin-immediate-single-lease-zero-clobber-staging-swap"></a>

<a id="atomic-lease-claim-begin-immediate-120s-stale-reclaim"></a>

## Follow one task through two attempts

The times and token names in this trace are examples. The transitions follow the linked local hub, including the explicit reclaim step.

| Time | Event | What the controller knows |
| --- | --- | --- |
| 0 seconds | Worker A claims task 42. | Task 42 is claimed by A and has token A. |
| 30 seconds | A's lease expires. | The recorded expiry has passed. Nothing has proved that A stopped. |
| 31 seconds | Worker B asks for work. The hub requeues expired claims, then assigns task 42 to B. | Task 42 now belongs to B with token B. |
| 32 seconds | A sends a completion using token A. | The worker and token no longer match the row. The hub rejects the result. |
| 33 seconds | B sends a completion using token B. | The row moves to completed and records B's summary and proof references. |

The ownership check happens at completion. It keeps the stale result out of the job record after reassignment. If the job already sent an email or wrote to another service, the hub's check cannot undo that side effect. The receiving service needs a stable idempotency key or its own guard against stale attempts.

<figure class="kunling-figure" id="weflow-wal-staging-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-wal-lease-and-staging-swap.svg" alt="Top row: worker A claims a task, worker B reclaims it, and the hub accepts only B's matching token. Bottom row: build a separate release, test its assets, then switch the active release if checks pass." loading="eager" decoding="async"></div>
<figcaption><strong>Two places where a result becomes visible.</strong> The top row follows one task through handoff. The bottom row shows the corresponding release principle: prepare and check a candidate before changing the live reference. The two sequences run independently. <a href="figures/weflow-wal-lease-and-staging-swap.svg">Full-size SVG</a> · <a href="figures/weflow-wal-lease-and-staging-swap.drawio">Editable Draw.io source</a></figcaption>
</figure>

### Keep the running console's files available

The browser loads HTML before it requests all of the JavaScript named in that HTML. If a build overwrites a running release directory, an open page can request an old chunk after that file has disappeared. The root URL may still respond with HTTP 200. Check one chunk linked from the old page and one linked from the candidate page before choosing to switch releases. Keep the previous release while its pages may still need those files.

<a id="2-host-oom-guard-high-water-mark-circuit-breaker-dual-timer-fence"></a>

## Where to look when the queue slows down

The control surface, API, scheduler and worker can be separate processes. When a queue stalls, check what the component actually proves. A healthy console can show you the job, but it cannot confirm a worker returned a result. A running timer proves that a tick fired, while the queue record tells you whether it accepted work. Memory pressure can justify deferring new jobs even while the service is healthy.

<figure class="kunling-figure" id="weflow-oom-timer-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-oom-and-dual-timer-guard.svg" alt="Design sketch showing that low memory and overlapping timer invocations are separate reasons to defer background work." loading="lazy" decoding="async"></div>
<figcaption><strong>Separate admission from execution.</strong> Check resource pressure and whether a maintenance job already holds its lock before launching another worker. This is a design sketch; it does not measure outage frequency. <a href="figures/weflow-oom-and-dual-timer-guard.svg">Full-size SVG</a> · <a href="figures/weflow-oom-and-dual-timer-guard.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Show a successful read even when another source is blocked

A December operator-console integration brought a different waiting problem. Two independent summaries shared one loading path. When one upstream stalled, the completed read from the other source could stay hidden. The team split the reads and showed their origins and statuses independently. A completed read established what the source returned for that request. It did not establish that an outgoing action had happened.

Try the two schedules below with Node.js. The transport and values are invented for this exercise. Both schedules receive the same first successful response and the same second failure.

```js
function pending() {
  let finish;
  const response = new Promise(resolve => { finish = resolve; });
  return { response, finish };
}

async function replay(independent) {
  const a = pending();
  const b = pending();
  const visible = new Map();
  const show = receipt => visible.set(receipt.source, receipt.status);
  const both = independent
    ? Promise.all([a.response.then(show), b.response.then(show)])
    : Promise.all([a.response, b.response]).then(receipts => receipts.forEach(show));

  a.finish({ source: 'notes', status: 'ready' });
  await Promise.resolve();
  const first = visible.get('notes') ?? 'still waiting';

  b.finish({ source: 'catalog', status: 'upstream unavailable' });
  await both;
  return { first, completed: Object.fromEntries(visible) };
}

(async () => {
  console.log('combined', await replay(false));
  console.log('independent', await replay(true));
})();
```

Before opening the result, predict what the reader sees between the two responses. Then ask what would happen if the second source never answered.

<details class="chapter-note">
<summary>Check both schedules</summary>
<p>The combined path first shows <strong>still waiting</strong>. The independent path already shows <strong>ready</strong> for the notes. Both finish with the notes ready and the catalog unavailable. A request that never settles needs its own timeout or cancellation. Its status cannot justify clearing a successful result from the other source.</p>
</details>

## Try it on a different job

A worker starts exporting an invoice and temporarily loses its connection. A second worker picks it up. The first worker reconnects after already sending an invoice email. Does rejecting its late job completion prevent the duplicate email?

<details>
<summary>Check your prediction</summary>
<p>The ownership check protects the job record after reassignment. The send happened in another service. To prevent a duplicate send, carry a stable key for the invoice and message through both attempts, and make the receiving operation treat the second request with that key as already handled.</p>
</details>

For a different boundary that can look healthy while the work is still wrong, follow [the model-serving cutover](qwen-serving-cutover.html). For the earlier checks that decide which evidence and tools a worker can use, read [the WeFlow walkthrough](blog-weflow-harness.html).
