---
title: "WeFlow-Harness Ch. 04 — Production Ops Battles: WAL Single-Lease, Zero-Clobber Staging Swap & OOM Guards"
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

# WeFlow-Harness Ch. 04 — Production Ops Battles: WAL Single-Lease, Zero-Clobber Staging Swap & OOM Guards

> **Scope note:** Every mechanism below was forged from a real production failure on our multi-agent Linux workstation (`Node-A Primary`), sanitized for public readers (zero internal IPs, hostnames, or private identifiers).

Most multi-agent architectures look clean on a whiteboard and break in the first 72 hours of 24/7 operation—not because the LLM got dumber, but because of **operating-system and concurrency physics**.

Over months of running continuous autonomous workers, schedulers, and a Next.js control console on one shared GPU host, we hit **four concrete production outages**:
1. **Duplicate job execution:** Two overlapping scheduler ticks read the same `"queued"` task row from SQLite at the same millisecond and launched duplicate work.
2. **Live Next.js `.next` clobbering:** Running `next build` inside the same directory serving the live `:3001` console overwrote `.next/static/chunks/*` mid-flight, causing connected browsers to throw `ChunkLoadError 404` while the build was still compiling.
3. **Runaway host OOM:** A rogue multi-worker spike exhausted host RAM and triggered the Linux kernel OOM killer, taking down unrelated inference and database daemons.
4. **Dual-timer race storms:** A legacy cron job and a new `systemd` timer both fired the same maintenance sweep concurrently, double-posting status alerts and thrashing disk locks.

**WeFlow-Harness (`v6.5.0`)** turns each post-mortem into a small, deterministic OS-level guard.

---

## 1. SQLite `BEGIN IMMEDIATE` Single-Lease & Zero-Clobber Staging Swap

Read **Figure 1** to see how both state-claiming and frontend deployments become atomic:

<figure class="kunling-figure" id="weflow-wal-staging-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-wal-lease-and-staging-swap.svg" alt="WeFlow-Harness production operations architecture showing SQLite WAL BEGIN IMMEDIATE atomic single-lease task claim with 120s stale heartbeat reclaim alongside zero-clobber Next.js staging build on port 3200 verified before atomic swap to production port 3001" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Atomic SQLite WAL Single-Lease &amp; Zero-Clobber Next.js Staging Swap.</strong> Separating staging compilation (<code>:3200</code>) from live serving (<code>:3001</code>) eliminates mid-build chunk 404s, while <code>BEGIN IMMEDIATE</code> guarantees at most one worker claims any task row. <a href="figures/weflow-wal-lease-and-staging-swap.svg">Open full-size SVG →</a> · <a href="figures/weflow-wal-lease-and-staging-swap.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Atomic Lease Claim (`BEGIN IMMEDIATE` + `120s` Stale Reclaim)

Under SQLite's default `DEFERRED` transaction, two workers can both execute `SELECT id FROM tasks WHERE status='queued' LIMIT 1`, see task `#42`, and then race on `UPDATE`. Switching the claim transaction to **`BEGIN IMMEDIATE`** acquires the `RESERVED` write lock *before* reading, serializing claims cleanly across processes:

```sql
BEGIN IMMEDIATE;
UPDATE tasks
   SET status = 'running',
       owner_id = :worker_id,
       lease_expires_at = :now + 120
 WHERE id = (
       SELECT id FROM tasks
        WHERE status = 'queued'
           OR (status = 'running' AND lease_expires_at < :now)
        ORDER BY priority DESC, created_at ASC
        LIMIT 1
 )
RETURNING id, payload_json;
COMMIT;
```

Meanwhile, for the web console, we **never** run `next build` in the live serving directory. Builds compile inside an isolated staging checkout (`:3200`, `DRAFT_ONLY`), pass live HTTP `200` + asset-hash checks, and only then promote via an atomic directory swap + `systemd` reload on `:3001`.

---

## 2. Host OOM Guard, High-Water-Mark Circuit Breaker & Dual-Timer Fence

Read **Figure 2** to trace how background schedulers stay bounded under load:

<figure class="kunling-figure" id="weflow-oom-timer-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-oom-and-dual-timer-guard.svg" alt="WeFlow-Harness OOM memory ceiling guard, single-owner systemd timer lockfile preventing duplicate cron execution, and LoopForge high-water-mark circuit breaker returning idle no-op when queue pressure or memory ceiling is breached" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Host OOM Ceiling Guard, Single-Timer Lock &amp; High-Water-Mark Circuit Breaker.</strong> Deterministic pre-flight checks pause non-critical bursts before memory exhaustion and prevent duplicate timer dispatches. <a href="figures/weflow-oom-and-dual-timer-guard.svg">Open full-size SVG →</a> · <a href="figures/weflow-oom-and-dual-timer-guard.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Production Incident | Root Cause Observed | Deterministic Guard Shipped (`v6.5.0`) | Measurable Effect |
| :--- | :--- | :--- | :--- |
| **Duplicate task dispatch** | `SELECT` then `UPDATE` under `DEFERRED` SQLite tx | `BEGIN IMMEDIATE` single-lease + `RETURNING` + `120s` lease expiry | `0` double-claimed jobs across `731` observed scheduled runs |
| **`ChunkLoadError 404` on deploy** | In-place `next build` overwriting live `.next/` | Isolated staging build (`:3200`) + probe + atomic swap (`:3001`) | Zero broken client chunks during live UI upgrades |
| **Host OOM kills inference** | Uncapped parallel workers exhausting host RAM | Dedicated `oom-guard` daemon + `MemoryMax` cgroup ceiling + watermark brake | Non-critical jobs defer cleanly before kernel OOM killer triggers |
| **Duplicate cron/timer alerts** | Legacy crontab + `systemd` timer firing concurrently | Single-owner `systemd` timer + `flock` exclusive lockfile + idempotency key | Duplicate ticks exit `0` (`SKIPPED_LOCK_HELD`) cleanly |

Notice also the **High-Water-Mark Circuit Breaker** (borrowed from LoopForge's scheduler design): when a scheduled tick inspects the queue and sees zero eligible deltas—or sees host memory above the safety watermark—the right answer is **`IDLE_NO_OP` ("nothing to do this cycle")**, never inventing busywork!

---

## 3. Honest Boundary & Unseen Diagnostic Self-Check (`学习观`)

**Honest boundary:** SQLite WAL single-lease works cleanly on a single host with local NVMe/SSD storage, where all workers share one kernel filesystem lock table. If you scale workers across *multiple physical machines* over NFS, SQLite file locks are unsafe and the lease store must move to Postgres (`SELECT ... FOR UPDATE SKIP LOCKED`) or Redis with fencing tokens.

> **Unseen transfer check:** A team deploys a Next.js dashboard and a Python worker on one Linux server. To "make deploys faster," they write a script that runs `git pull && npm run build && systemctl restart dashboard` directly inside `/srv/dashboard` while users are actively browsing. Halfway through `npm run build`, users see broken pages and 404 JS errors.
> 1. Why did `404` errors happen *before* `systemctl restart` even ran?
> 2. What minimal two-directory workflow fixes this without buying a second server?
>
> *Check yourself:* (1) `npm run build` deletes and regenerates `.next/` in place, erasing the hashed JS chunk filenames that the still-running old Node process is referencing in HTML! (2) Build in a separate staging release directory (verified on a staging port like `:3200`), then atomically flip the `current` symlink (or swap the built directory) and restart `:3001` only after the build succeeds.
