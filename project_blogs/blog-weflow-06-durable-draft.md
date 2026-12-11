---
title: "WeFlow-Harness: Replay a Draft After Restart"
category: "Agents & MCP"
domain: "production-agent-ops"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Draft Replay
  - SQLite
  - Queue Limits
---

# Replay a draft after restart

A worker stages a weekly report for review and stops before displaying the confirmation. When it starts again, the operator clicks **Stage draft**. Can the worker reuse the draft already in the review queue? What if the operator edited the text before clicking?

WeFlow's public `SocialDistributionHub` records a staged draft in SQLite. Its identity combines project, campaign, and platform. Each identity is unique in the table. The row also stores the payload, so the next process can read both the ID and the text that the first process staged. [Pinned SQLite schema](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/connectors.py#L185-L239)

## Keep the operation identity and inspect the stored payload

Run this from the [public checkout at `6a967e3`](https://github.com/1235357/weflow-harness/tree/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c) with Python 3.11 or newer. Save the example as `replay_draft.py` in the checkout root and run `python replay_draft.py` there. The temporary database holds synthetic drafts. The example uses an invented platform name to exercise the local draft path without invoking a platform connector.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from weflow.distribution import SocialDistributionHub


def stage(hub, campaign, body):
    return hub.stage_draft(
        project_id="sample-project",
        campaign_id=campaign,
        platform="offline-fixture",
        draft={"body": body},
    )


with TemporaryDirectory() as directory:
    path = Path(directory) / "drafts.sqlite3"
    hub = SocialDistributionHub(path, max_pending_reviews=2)
    first = stage(hub, "weekly-01", "Original report")
    assert first["status"] == "REVIEW_REQUIRED"

    reopened = SocialDistributionHub(path, max_pending_reviews=2)
    replay = stage(reopened, "weekly-01", "Original report")
    assert replay["idempotent_replay"]
    assert replay["pub_id"] == first["pub_id"]
    print("same identifier after reopen:", replay["pub_id"] == first["pub_id"])

    changed = stage(reopened, "weekly-01", "Corrected report")
    assert changed["idempotent_replay"]
    assert changed["payload"] == first["payload"]
    print("stored text after changed retry:", changed["payload"]["body"])

    second = stage(reopened, "weekly-02", "Another report")
    assert second["staged"] and not second["idempotent_replay"]
    full = stage(reopened, "weekly-01", "Original report")
    assert not full["staged"] and full["outcome"] == "NOOP_WATERMARK_BRAKE"
    assert len(reopened.list_publications("sample-project")) == 2
    print("same key at capacity:", full["outcome"])
```

```text
same identifier after reopen: True
stored text after changed retry: Original report
same key at capacity: NOOP_WATERMARK_BRAKE
```

The first replay returns the stored row. A second submission with edited text under the same key also returns that row. A caller should compare the returned payload before claiming a correction was staged. If the correction is a separate draft, use a new campaign identifier for it and check whether there is room in the review queue. [Draft staging implementation](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/connectors.py#L258-L301)

## Read the queue limit before interpreting a rejection

The limit counts pending drafts for the requested project. With only one draft in that queue, the replay reaches the lookup by identity. With two pending drafts, the queue limit stops the call before that lookup. The first row is still in SQLite. If the UI receives the limit response, it can read the existing rows and recover the original draft's status. A rejected attempt tells the caller about this staging call. The record read back from storage establishes the previous draft. [Queue check and staging order](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/connectors.py#L241-L301) · [Publication readback](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/connectors.py#L331-L337)

The fixture checks one sequential replay across two instances of the hub and a local queue limit. An external delivery has its own evidence. The [delivery reconciliation chapter](blog-weflow-05-evidence-and-completion.html) follows a request past the staging decision to an observed event at its destination.

## Apply the rule to two projects

A second project uses `weekly-01` on `offline-fixture`. The first project's review queue is already full. Predict whether the second project can create a row, and whether copying a publication ID from the first project would confirm it.

<details class="chapter-note">
<summary>Check your decision</summary>
<p>The staging call checks the pending count for the project it receives. An empty second queue can accept a draft. The second project's identity includes a different project ID, so the row and its publication ID are distinct. Read back the second project's row to confirm that draft.</p>
</details>
