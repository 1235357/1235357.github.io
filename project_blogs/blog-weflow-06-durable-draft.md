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

You click **Stage draft** on a weekly update. The background worker saves the draft to disk, then crashes before your screen shows any confirmation. After restarting, you see nothing on screen and click **Stage draft** again—maybe after tweaking a sentence, or right when the review queue hits its limit.

Without durable replay protection, clicking twice either creates duplicate review drafts or silently overwrites the first version. Binding a composite key `(project_id, campaign_id, platform)` to the first saved payload in SQLite—and checking queue limits explicitly before looking up replays—keeps restarts predictable.

## Key Replay vs. Queue Backpressure

- **One row per campaign slot**: The tuple `(project_id, campaign_id, platform)` maps to one database row and one publication identifier (`pub_id`).
- **First write wins on replay**: Submitting the same key again—even with edited text—returns the original stored draft (`idempotent_replay=True`). Real revisions require a new `campaign_id`.
- **Queue cap runs first**: Checking `max_pending_reviews` before the replay lookup means a full queue applies its brake even for an existing key; clients recover current state via readback (`list_publications()`).

## Worked Replay (`max_pending_reviews = 2`)

Walk through this simulated five-step offline sequence (`sample-project`, `offline-fixture`) to see how replay and queue caps interact:

| Call (`sample-project`, `offline-fixture`) | Pending | Outcome | Stored Body |
| --- | :---: | --- | --- |
| 1. Stage `weekly-01` ("Original") | `0` | `REVIEW_REQUIRED` | `"Original"` |
| 2. Reopen DB; replay `weekly-01` ("Original") | `1` | `idempotent_replay=True` | `"Original"` |
| 3. Replay `weekly-01` ("Corrected") | `1` | `idempotent_replay=True` | `"Original"` |
| 4. Stage `weekly-02` ("Second") | `1` | `staged=True` (`2 / 2`) | `"Second"` |
| 5. Replay `weekly-01` at capacity | `2` | **`NOOP_WATERMARK_BRAKE`** | Both intact |

You can check the first-write-wins contract locally against any SQLite file without external APIs:

```python
reopened = SocialDistributionHub(db_path, max_pending_reviews=2)
changed = reopened.stage_draft("sample-project", "weekly-01", "offline-fixture", {"body": "Corrected"})
assert changed["idempotent_replay"] and changed["payload"]["body"] == "Original"
```

## How WeFlow restores a draft {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's `SocialDistributionHub` (`6a967e3`), where [`connectors.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/connectors.py#L185-L337) enforces composite keys, watermark checks, and `list_publications()` readback. I built the harness tests verifying sequential SQLite replay across database reopens without calling live social platforms.

See [Chapter 5](blog-weflow-05-evidence-and-completion.html) for how timed-out sends reconcile after a draft leaves the queue, or browse the [WeFlow-Harness brief](projects/weflow-harness.html).

## Does one full queue block another project? {#quick-unseen-self-check}

Suppose Project A's review queue is full (`2 / 2`), and Project B stages `weekly-01` on `offline-fixture`. Does Project B succeed, and can it reuse Project A's `pub_id`?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Yes, it succeeds—pending counts are tracked per project, and Project B's composite key creates its own row and distinct <code>pub_id</code>, which you can confirm via readback.</p>
</details>
