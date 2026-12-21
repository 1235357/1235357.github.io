---
title: "WeFlow-Harness: When a Delivery Response Goes Missing"
category: "Agents & MCP"
domain: "production-agent-ops"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Delivery Receipts
  - Reconciliation
  - Evidence
---

# When Can a Delivery Count as Complete?

An assistant sends a daily report to a team chat room, and the network connection drops before the server replies "OK." Did the post show up in the room, or did it die in transit? Guessing "failed" and retrying risks posting twice; guessing "published" hides a silent drop.

A sender timeout is genuinely ambiguous—you cannot tell from silence alone what happened at the other end. Closing an ambiguous delivery safely means reading back an independent event from the destination and matching four fields together: the project, the stable destination room ID, the operation key, and the **SHA-256** fingerprint of the UTF-8 message body.

## Four-Tuple Reconciliation Model

Record evidence at three separate points so a dropped HTTP response never forces a guess:

| Stage | Recorded Artifact | What It Proves |
| --- | --- | --- |
| **1. Prepare** | `destination_id`, `operation_key`, `sha256(body)` | The exact intended message and target room |
| **2. Dispatch** | `operation_key` + HTTP status or timeout | The worker tried to send (outcome stays open on timeout) |
| **3. Read back** | Destination `event_id` matching all four fields | Exactly one verified post exists at the destination |

Why require all four fields? Matching body text alone misfires if the same text landed in a different room; matching a room alone misfires if an older post already sits there; and finding *two* distinct matching `event_id` values signals a duplicate post that needs human cleanup.

## Four-Case Reconciliation Matrix & Minimal Contract

In this simulated readback check, collect the unique `event_id` values whose `(project, destination, operation, digest)` tuple matches the intended send:

| Readback Case | Matching Unique `event_id`s | Local Transition |
| --- | :---: | --- |
| Missing event (`[]`) | `0` | `AMBIGUOUS_MANUAL_CHECK` |
| Identical text in wrong room (`room-blue` ≠ `room-amber`) | `0` | `AMBIGUOUS_MANUAL_CHECK` |
| Two distinct matching IDs (`event-17`, `event-18`) | `2` | `AMBIGUOUS_MANUAL_CHECK` (duplicate alert) |
| Single verified ID (`event-17`, even if returned twice) | `1` | `PUBLISHED` |

You can trace the core reconciliation rule locally in five lines of Python (Python 3.11+)—even with plain dictionaries and no external chat server:

```python
ids = {
    row["event_id"] for row in readback_events
    if row.get("event_id") and all(row.get(k) == v for k, v in expected.items())
}
remote_id = next(iter(ids)) if len(ids) == 1 else ""
outcome = ledger.reconcile_ambiguous_timeout(project, job["job_id"], remote_post_id=remote_id)
# len(ids) == 1 -> "PUBLISHED"; 0 or >= 2 -> "AMBIGUOUS_MANUAL_CHECK"
```

## What counts as a delivery in WeFlow {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's distribution registry (`6a967e3`), where `reconcile_ambiguous_timeout()` records whether an ambiguous timeout resolves to `PUBLISHED` or stays flagged for review. I built the harness tests verifying these local SQLite state transitions on synthetic timeout events, continuing the worker-ownership boundary from [Chapter 4](blog-weflow-04-production-ops.html).

Keep the evidence boundary explicit: matching one destination `event_id` proves that one post landed in the room, not that any human actually read it—read confirmation requires a separate receipt from the destination platform.

- Overview and implementation: [WeFlow-Harness brief](projects/weflow-harness.html), timeout reconciliation in [`growth_registry.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/growth_registry.py#L249-L289), and the local fixture in [`test_v630_context_ledger_and_growth_engine.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v630_context_ledger_and_growth_engine.py#L84-L115).

## When does a repeated readback close a corrected post? {#quick-unseen-self-check}

Trace this timeout case: an operator sends a corrected report with a new operation key and content digest, hits a timeout, and readback returns the *original* report's event twice. Later, readback returns the same verified `event_id` for the corrected report twice. What should the operator do after each readback?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Keep the correction in <code>AMBIGUOUS_MANUAL_CHECK</code> after the first readback—repeated hits for the old key and digest prove nothing about the correction. After the second readback, deduplicating the matching set yields one verified <code>event_id</code>, establishing one observed post for the correction (though not that anyone read it).</p>
</details>
