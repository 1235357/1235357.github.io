---
title: "Which model service actually did the work?"
category: "Systems & Serving"
domain: "serving-identity-and-usage"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Model serving
  - Failover
  - Token accounting
  - Source receipts
---

# Which model service actually did the work?

Two reports agree that a document review used 270 tokens. One says the local GPU handled 200. The other says it handled all 270. Which report would you use to decide whether the GPU can take another job?

Try this example. A local model spends 160 tokens reading a document and 40 writing a summary. The worker sends the summary to a second server for scoring. That request times out. The worker tries again locally and gets a score, along with a count of 60 input tokens and 10 output tokens.

The tricky part is counting the calls. There were two tasks, three attempts and only two replies with usage figures.

## Planned route vs. responding receipt {#1-visual-contrast-planned-vs-receipt-bound-accounting}

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">Where the worker sent each task first</p>
<p class="compare-title">Local 200 &middot; Primary 70</p>
<p>This report assigns the score to the first server the worker tried. Where did it get the number 70? From the local retry.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">Where the replies came from</p>
<p class="compare-title">Local 270 &middot; Primary unknown</p>
<p>Both replies came from the local GPU. The primary server might have kept working after the client stopped waiting.</p>
</div>
</div>

The second report tells us where the confirmed work happened. To decide whether to admit another job, we still need to check [which slots are free](blog-strata-04-request-admission.html). Token counts alone cannot tell us that.

<a id="read-a-dated-engine-receipt"></a>

## Read a dated engine receipt {#2-read-a-dated-engine-receipt}

Could we look up the model name later? On December 11 I had two names for what looked like one service. Look for "Qwen" in this snapshot and compare the file the engine reported with the name a client could request.

```json
{
  "observed_at_utc": "2026-12-11T13:12:13Z",
  "engine_properties": {
    "build": "Strata 0.1.73",
    "reported_model_file": "Qwen3.8-Flash-Next-UD-Q5_K_XL-00001-of-00006.gguf",
    "execution_slots": 1,
    "configured_context_tokens": 262144
  },
  "model_catalog": {"legacy_alias": "qwen4-35b-a3b-ud-q4_k_m"}
}
```

The catalog still offered a Qwen4 name. The engine reported a Qwen3.8 Flash Next file. The suffix `00001-of-00006` identifies the first of six pieces. A disk check found all six, totaling 158,286,406,650 bytes. That tells us what was present at the time of the check. To identify an earlier reply, we need a record from that call.

The same distinction matters for speed. One earlier stream returned no text under a 16-token cap. Another, capped at 128, took 512 ms to show its first text. Without request IDs linking those streams to this snapshot, I can't assign either result to this build. The 262,144 figure describes the configured context limit. Neither short run tested that limit.

### Replay the three attempts {#worked-fallback-ledger}

Here is the opening example in Python. Each row records an attempt, the service that replied and the token count it returned. Keep the timeout in the result so someone investigating the job can find it later.

```python
def credit_usage(attempts):
    totals = {}
    unknown = []
    for attempt, responder, tokens in attempts:
        if responder is None or tokens is None:
            unknown.append(attempt)
        else:
            totals[responder] = totals.get(responder, 0) + tokens
    return totals, unknown

attempts = [
    ("summarize locally", "local", 160 + 40),
    ("score on primary", None, None),
    ("retry locally", "local", 60 + 10),
]
print(credit_usage(attempts))
# ({'local': 270}, ['score on primary'])
```

Now replace the last row with `("retry locally", "local", None)`. The score arrived, but its usage field was missing. You should see 200 confirmed tokens and two attempts to investigate. If you see 270 again, check whether you accidentally reused the previous reply.

## How to identify the model that replied {#3-applied-in-my-project}

In our work on Forge at Spartina Technology, the document-review worker had access to both the original plan and the [reply from the router](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/llm_failover.py#L87-L110). On December 11 we changed what the worker saved in SQLite. It now records the responding alias and usage from the router.

Our regression test substitutes a router that returns a fallback reply. That lets us check the saved row without taking a server offline. The Python exercise above adds a separate list of unknown attempts so you can see what the successful reply leaves unanswered.

## What if the first server looks healthy a minute later? {#4-quick-unseen-self-check}

A call tries local, fails over to standby, and gets `90 + 12 = 102` tokens back from standby. A later health check finds local healthy. How should the ledger record both attempts?

<details>
<summary>Check yourself</summary>
<p>Credit <code>102</code> tokens to standby and retain the failed local hop as <code>usage: unknown</code> until you find a usage record for that attempt. The health check tells you the server can answer now. It says nothing about how far it got on the earlier call.</p>
</details>
