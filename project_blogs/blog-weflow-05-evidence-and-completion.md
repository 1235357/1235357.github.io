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

# When can a delivery count as complete?

A report is ready, and a worker requests delivery. Its connection drops before it receives a response. The destination may already contain the report. It may also have received nothing. A second send could create a duplicate, and marking the job complete could hide a missing report. What observation would let the operator decide?

An engineering exercise recorded for Forge and Grass gives a concrete answer. The exercise linked the prepared report and its request to an event read back independently from the expected conversation. The exact text matched. That chain established an observed event in the fixture. A recipient opening or reading the report would require another observation. The original engineering record is internal. The public exercise below uses invented events and the pinned WeFlow registry implementation.

## Look for the event that belongs to this request

Keep the identifiers at each step so the evidence can survive a lost response.

| Step | Record | What it establishes |
| --- | --- | --- |
| Prepare | Destination, content and a stable operation key | The intended action |
| Request | The same operation key and the request outcome or timeout | The worker made an attempt |
| Read back | The destination's event ID and the evidence used to associate it with the request | An event exists for this operation when that association is verified |

The stable operation key names one intended action across retries. Record the destination by its stable identifier so two conversations with similar names remain distinct. Bind the exact content, such as by comparing a hash of its UTF-8 bytes. Use the digest to compare content, the stable destination identifier to place the event, and an authenticated read to establish its source.

Treat a missing or conflicting match as unresolved. A timeout received by the sender is consistent with several outcomes at the destination. A matching phrase is weak evidence when you cannot also place it in the expected scope and link it to the intended action. When a service supports an authoritative lookup or idempotency key, preserve the original association across attempts.

## Run the local reconciliation decision

The public WeFlow registry demonstrates the last state change on a local SQLite row. Its `reconcile_ambiguous_timeout()` method records `AMBIGUOUS_MANUAL_CHECK` when no remote post ID is supplied and `PUBLISHED` when the caller supplies one. The caller has to establish where that ID came from before passing it in. The registry method updates the local record, so this fixture can exercise both outcomes without contacting a destination. [Pinned registry implementation](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/growth_registry.py#L249-L289) · [Existing timeout test](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v630_context_ledger_and_growth_engine.py#L84-L115)

Run the following in the public checkout at `6a967e38926d50c0fdbeb7c9e00087419d0f7f5c` with Python 3.11 or newer. The event rows are invented for this lesson. Each case creates a fresh scheduled row in a temporary database. All writes go to that temporary database. [Public checkout](https://github.com/1235357/weflow-harness/tree/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c)

```python
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from weflow.distribution.growth_registry import GrowthDistributionRegistry


project = "offline-lab"
destination = "room-amber"
operation = "report-003"
body_digest = sha256("The preview passed.".encode("utf-8")).hexdigest()

expected = {
    "project": project,
    "destination": destination,
    "operation": operation,
    "digest": body_digest,
}
matching = {**expected, "event_id": "event-17"}
cases = {
    "missing event": [],
    "same text elsewhere": [{**matching, "destination": "room-blue"}],
    "two matching events": [matching, {**matching, "event_id": "event-18"}],
    "one matching event": [matching],
}

with TemporaryDirectory() as directory:
    ledger = GrowthDistributionRegistry(Path(directory) / "replay.sqlite3")
    ledger.set_readiness(project, "38", "PRODUCTION_READY", actor="fixture")
    for label, events in cases.items():
        job = ledger.schedule_or_fail_closed(
            project, "38", "offline-account", approved=True
        )
        ids = {
            row["event_id"] for row in events
            if row.get("event_id")
            and all(row.get(key) == value for key, value in expected.items())
        }
        outcome = ledger.reconcile_ambiguous_timeout(
            project, job["job_id"], remote_post_id=next(iter(ids)) if len(ids) == 1 else ""
        )
        print(f"{label}: {outcome['status']}")
```

The same bytes appear in the event from the other destination. The destination check prevents it from closing the row. Two distinct matching event IDs leave a possible duplicate to investigate. If a single verified event appears twice in a readback list, the set still counts one ID.

```text
missing event: AMBIGUOUS_MANUAL_CHECK
same text elsewhere: AMBIGUOUS_MANUAL_CHECK
two matching events: AMBIGUOUS_MANUAL_CHECK
one matching event: PUBLISHED
```

In the exercise, `PUBLISHED` describes the local state after a simulated observation. In a real integration, the strength of that state depends on the independent source and the checks used to associate its event with the operation. Use separate language when you need to establish delivery, an acknowledgement, or a human reading the report.

## Try it with a corrected report

The operator sends a correction to the same conversation and records a new operation key and content digest. After a timeout, lookup returns the original event twice. Its subject begins with the same title, but it still carries the original key and digest. Can the operator close the correction? What if a later read returns the same verified event ID for the corrected content twice?

<details class="chapter-note">
<summary>Check your decision</summary>
<p>Keep the correction unresolved at first. Repeated observations of the original event cannot establish delivery of a different operation and payload. If both later rows describe the same verified event ID and all fields match the correction, they establish one observed event. Distinct event IDs matching the correction would raise a possible duplicate. Whether someone read either report remains a separate question.</p>
</details>

The preceding [worker ownership lesson](blog-weflow-04-production-ops.html) shows who can record a task result. This chapter follows the evidence needed to connect that task to an event in a separate service.
