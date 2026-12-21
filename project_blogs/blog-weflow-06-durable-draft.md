---
title: "WeFlow-Harness: Replay a Draft After Restart"
category: "Agents & MCP"
domain: "production-agent-ops"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Draft Replay
  - SQLite
  - Queue Limits
---

# Replay a Draft After Restart

You save a weekly update. The app closes before you see a confirmation. You reopen it, fix a typo and save again. The reviewer still sees the typo. Where did your correction go?

The first save reached the database. The second used the same campaign ID, so WeFlow treated it as a retry and returned the first draft. This is useful when you double-click Save. It’s surprising when you meant to revise the text.

## How does the app recognize a retry?

WeFlow looks up three things together: the project, the campaign and the platform. Together they identify one draft. Its text can differ from what you just typed. To stage a revision, use a new campaign ID.

There’s one more wrinkle. WeFlow checks the project’s review queue **before** it looks for a saved draft. When the queue is full, another click can’t tell you whether the earlier save worked. Look up the existing drafts with `list_publications()` instead.

## Predict what the reviewer sees

The queue holds two drafts. The middle column counts pending reviews just before each click. Compare rows 3 and 5. Both ask for the first campaign. What changed between them?

| Call (`sample-project`, `offline-fixture`) | Pending before call | Outcome | Stored Body |
| --- | :---: | --- | --- |
| 1. Stage `weekly-01` ("Original") | `0` | `REVIEW_REQUIRED` | `"Original"` |
| 2. Reopen DB; replay `weekly-01` ("Original") | `1` | `idempotent_replay=True` | `"Original"` |
| 3. Replay `weekly-01` ("Corrected") | `1` | `idempotent_replay=True` | `"Original"` |
| 4. Stage `weekly-02` ("Second") | `1` | `staged=True` (`2 / 2`) | `"Second"` |
| 5. Replay `weekly-01` at capacity | `2` | **`NOOP_WATERMARK_BRAKE`** | Both intact |

## Close the database and try again

Here’s a small Python 3 model of the queue. It uses a temporary SQLite file and treats every row as pending. Each call opens a new connection and closes it before the next call. That way, the second call can only recover the text from disk.

```python
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

def save(path, project, campaign, body):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('''CREATE TABLE IF NOT EXISTS drafts (
            project TEXT, campaign TEXT, platform TEXT, body TEXT,
            PRIMARY KEY (project, campaign, platform))''')
        pending = db.execute(
            "SELECT COUNT(*) FROM drafts WHERE project=?", (project,)
        ).fetchone()[0]
        if pending >= 2:
            return "Queue full"
        key = (project, campaign, "offline-fixture")
        db.execute("INSERT OR IGNORE INTO drafts VALUES (?,?,?,?)",
                   (*key, body))
        return db.execute(
            "SELECT body FROM drafts WHERE project=? AND campaign=? AND platform=?",
            key
        ).fetchone()[0]

with TemporaryDirectory() as folder:
    path = Path(folder) / "drafts.db"
    for campaign, text in [("01", "Original"), ("01", "Original"),
                           ("01", "Corrected"), ("02", "Second"),
                           ("01", "Corrected")]:
        print(save(path, "A", campaign, text))
```

You should see `Original` three times, then `Second` and `Queue full`. Change the third campaign from `01` to `03` and run the whole example again. Now the correction gets its own row. Which later draft loses its place?

## How WeFlow restores a draft {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's `SocialDistributionHub` (`6a967e3`), where [`connectors.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/distribution/connectors.py#L185-L337) enforces composite keys, watermark checks, and `list_publications()` readback. I built the harness tests verifying sequential SQLite replay across database reopens without calling live social platforms.

See [Chapter 5](blog-weflow-05-evidence-and-completion.html) for how timed-out sends reconcile after a draft leaves the queue, or browse the [WeFlow-Harness brief](projects/weflow-harness.html).

## Does one full queue block another project? {#quick-unseen-self-check}

Suppose Project A's review queue is full (`2 / 2`), and Project B stages `weekly-01` on `offline-fixture`. Does Project B succeed, and can it reuse Project A's `pub_id`?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Yes, it succeeds—pending counts are tracked per project, and Project B's composite key creates its own row and distinct <code>pub_id</code>, which you can confirm via readback.</p>
</details>
