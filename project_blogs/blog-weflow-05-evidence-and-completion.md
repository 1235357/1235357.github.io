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

A worker dispatches a report to a chat room and its TCP connection drops before the HTTP response returns. Did the message arrive, or did the request die in flight? Blindly retrying risks duplicate posts; blindly marking `PUBLISHED` hides a silent drop.

In distributed systems, a sender timeout is fundamentally ambiguous. Closing an ambiguous delivery safely requires reading back an independent event from the destination and matching four bound fields: project, stable destination ID, operation key, and UTF-8 content SHA-256 digest.

## Four-Tuple Reconciliation Model

Track an explicit chain of evidence across three boundaries so a dropped response never forces a guess:

| Stage | Recorded Artifact | What It Proves |
| --- | --- | --- |
| **1. Prepare** | `destination_id`, `operation_key`, `sha256(body)` | Exact intended payload and target room |
| **2. Dispatch** | `operation_key` + HTTP status or timeout | Worker attempted delivery (outcome still open on timeout) |
| **3. Read back** | Authoritative destination `event_id` matching all 4 fields | Exactly one verified event exists at the destination |

Why all four fields? Matching body text alone misfires if identical text landed in a different room; matching a room alone misfires if an older message exists; and finding *two* distinct matching `event_id`s signals a duplicate send that needs human inspection.

## Four-Case Reconciliation Matrix & Minimal Contract

Evaluate readback rows by collecting unique `event_id`s that match `(project, destination, operation, digest)`:

| Readback Case | Matching Unique `event_id`s | Local Transition |
| --- | :---: | --- |
| Missing event (`[]`) | `0` | `AMBIGUOUS_MANUAL_CHECK` |
| Identical text in wrong room (`room-blue` ≠ `room-amber`) | `0` | `AMBIGUOUS_MANUAL_CHECK` |
| Two distinct matching IDs (`event-17`, `event-18`) | `2` | `AMBIGUOUS_MANUAL_CHECK` (duplicate alert) |
| Single verified ID (`event-17`, even if returned twice) | `1` | `PUBLISHED` |

Minimal reconciliation contract using WeFlow's SQLite registry (Python 3.11+):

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

In [WeFlow-Harness](projects/weflow-harness.html) (`6a967e3`), [`growth_registry.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/growth_registry.py#L249-L289) implements `reconcile_ambiguous_timeout()` alongside the [timeout test fixture](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v630_context_ledger_and_growth_engine.py#L84-L115), continuing the worker lease boundary from [Ch 04](blog-weflow-04-production-ops.html). Core registry by Yingda Yu and contributors; my harness tests verify local SQLite state transitions on synthetic events—confirming a human actually read the message requires a separate read receipt from the destination platform.

## Check yourself {#quick-unseen-self-check}

**Scenario:** An operator sends a corrected report with a new operation key and content digest, hits a timeout, and readback returns the *original* report's event twice. Later, readback returns the same verified `event_id` for the corrected report twice. What should the operator do at each step?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Keep the correction in <code>AMBIGUOUS_MANUAL_CHECK</code> after the first readback—repeated hits for the old key and digest prove nothing about the correction. After the second readback, deduplicating the matching set yields one verified <code>event_id</code>, which establishes one observed post for the correction (though not that anyone read it).</p>
</details>
