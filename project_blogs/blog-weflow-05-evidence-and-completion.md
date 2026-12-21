---
title: "WeFlow-Harness: When a Delivery Response Goes Missing"
category: "Agents & MCP"
domain: "production-agent-ops"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Delivery Receipts
  - Reconciliation
  - Evidence
---

# When Can a Delivery Count as Complete?

You post a correction to the team’s daily report. The spinner stops. The screen says “Request timed out.” Someone asks you to send it again. What would you check first?

Imagine the chat server saved your correction just before the connection dropped. A second click could put two copies in the room. Now imagine the connection dropped a second earlier, before the server saved anything. Your screen looks exactly the same.

## Look in the room where the report should appear

Before sending, save four details. Which project is this for? Which room should receive it? Which send operation is this? What exactly did the message say? We can represent that last detail with a SHA-256 fingerprint of the message’s UTF-8 bytes. A correction gets its own operation key so we can tell it apart from yesterday’s post.

| Stage | Recorded Artifact | What It Proves |
| --- | --- | --- |
| **1. Prepare** | Project, `destination_id`, `operation_key`, `sha256(body)` | What we intend to send and where |
| **2. Dispatch** | `operation_key` + HTTP status or timeout | The worker tried to send (outcome stays open on timeout) |
| **3. Read back** | Matching event IDs returned by the room | Which copies we can see in this query |

A search for the report text might find a copy in a different room. A search in the right room might turn up the older draft. Match all four details first. Then count distinct event IDs.

## Two rows can describe one post

Suppose the room returns two rows. Before looking at the last column, compare the IDs in the last two examples. Which pair would make you suspect that someone sent the report twice?

| Readback Case | Matching Unique `event_id`s | Local Transition |
| --- | :---: | --- |
| Missing event (`[]`) | `0` | `AMBIGUOUS_MANUAL_CHECK` |
| Identical text in wrong room (`room-blue` ≠ `room-amber`) | `0` | `AMBIGUOUS_MANUAL_CHECK` |
| Two distinct matching IDs (`event-17`, `event-18`) | `2` | `AMBIGUOUS_MANUAL_CHECK` (duplicate alert) |
| Single verified ID (`event-17`, even if returned twice) | `1` | `PUBLISHED` |

## Try the four cases in Python

Run this example in Python 3. It simulates a room returning records. Then try `print(classify([dict(post, operation="original")]))`. The text matches. Does the earlier send count?

```python
from hashlib import sha256

expected = dict(project="demo", room="amber", operation="correction-2",
                digest=sha256("Total: 42".encode("utf-8")).hexdigest())
post = dict(expected, event_id="event-17")

def classify(rows):
    ids = {row["event_id"] for row in rows
           if row.get("event_id") and
           all(row.get(k) == v for k, v in expected.items())}
    return "PUBLISHED" if len(ids) == 1 else "AMBIGUOUS_MANUAL_CHECK"

print(classify([]))
print(classify([dict(post, room="blue")]))
print(classify([post, dict(post, event_id="event-18")]))
print(classify([post, post]))
```

## What counts as a delivery in WeFlow {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's distribution registry (`6a967e3`), where `reconcile_ambiguous_timeout()` records whether an ambiguous timeout resolves to `PUBLISHED` or stays flagged for review. I built the harness tests verifying these local SQLite state transitions on synthetic timeout events, continuing the worker-ownership boundary from [Chapter 4](blog-weflow-04-production-ops.html).

Here, `PUBLISHED` means the query found one distinct matching event. A partial query could miss a second copy. To find out whether a teammate read the correction, you’d need a read receipt.

- Overview and implementation: [WeFlow-Harness brief](projects/weflow-harness.html), timeout reconciliation in [`growth_registry.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/growth_registry.py#L249-L289), and the local fixture in [`test_v630_context_ledger_and_growth_engine.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v630_context_ledger_and_growth_engine.py#L84-L115).

## When does a repeated readback close a corrected post? {#quick-unseen-self-check}

Trace this timeout case: an operator sends a corrected report with a new operation key and content digest, hits a timeout, and readback returns the *original* report's event twice. Later, readback returns the same verified `event_id` for the corrected report twice. What should the operator do after each readback?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Keep the correction in <code>AMBIGUOUS_MANUAL_CHECK</code> after the first readback—repeated hits for the old key and digest prove nothing about the correction. After the second readback, deduplicating the matching set yields one verified <code>event_id</code>, establishing one observed post for the correction (though not that anyone read it).</p>
</details>
