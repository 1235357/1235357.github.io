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

# Replay a Draft After Restart

A worker stages a weekly draft for review and crashes before the UI gets confirmation. After restart, the operator clicks **Stage draft** again—possibly with edited text or a full queue.

Durable idempotency stops duplicate drafts and silent overwrites by binding `(project_id, campaign_id, platform)` to the original payload in SQLite and keeping queue-limit evaluation order explicit.

## Key Replay vs. Queue Backpressure

- **Composite uniqueness**: `(project_id, campaign_id, platform)` maps to one row and one `pub_id`.
- **First-write payload wins**: Replaying a key—even with modified text—returns the original payload (`idempotent_replay=True`); edits need a new `campaign_id`.
- **Watermark precedes lookup**: When `max_pending_reviews` checks first, a full queue returns a brake even for existing keys; UIs recover state via readback.

## Worked Replay (`max_pending_reviews = 2`)

| Call (`sample-project`, `offline-fixture`) | Pending | Outcome | Stored Body |
| --- | :---: | --- | --- |
| 1. Stage `weekly-01` ("Original") | `0` | `REVIEW_REQUIRED` | `"Original"` |
| 2. Reopen DB; replay `weekly-01` ("Original") | `1` | `idempotent_replay=True` | `"Original"` |
| 3. Replay `weekly-01` ("Corrected") | `1` | `idempotent_replay=True` | `"Original"` |
| 4. Stage `weekly-02` ("Second") | `1` | `staged=True` (`2 / 2`) | `"Second"` |
| 5. Replay `weekly-01` at capacity | `2` | **`NOOP_WATERMARK_BRAKE`** | Both intact |

```python
reopened = SocialDistributionHub(db_path, max_pending_reviews=2)
changed = reopened.stage_draft("sample-project", "weekly-01", "offline-fixture", {"body": "Corrected"})
assert changed["idempotent_replay"] and changed["payload"]["body"] == "Original"
```

## How WeFlow restores a draft {#applied-in-my-project-weflow-harness}

In [WeFlow-Harness](projects/weflow-harness.html) (`6a967e3`), `SocialDistributionHub` in [`connectors.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/connectors.py#L185-L337) enforces composite keys, watermark checks, and `list_publications()` readback; see [Ch 05](blog-weflow-05-evidence-and-completion.html) for delivery reconciliation.

Core hub by Yingda Yu and contributors; my harness tests verify sequential local SQLite replay without calling live social APIs.

## Check yourself {#quick-unseen-self-check}

**Scenario:** Project A's queue is full (`2 / 2`). Project B stages `weekly-01` on `offline-fixture`. Does it succeed, and can it reuse Project A's `pub_id`?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Yes, it succeeds—pending counts are per-project, and Project B's composite key gets its own row and distinct <code>pub_id</code> verified via readback.</p>
</details>
