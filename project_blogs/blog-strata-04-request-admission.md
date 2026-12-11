---
title: "Local inference: When a healthy service cannot take a chat request"
category: "Systems & Serving"
domain: "single-slot-request-admission"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "engineering-retrospective"
metadata_version: "2"
tags:
  - Strata
  - Request admission
  - Long context
  - Time to first token
---

# Local inference: When a healthy service cannot take a chat request

The model list answered in about **35 milliseconds**. The chat request timed out. In a November 8, 2026 run, both observations came from the same single-slot inference service while it was processing a long prompt. The model list did not need the generation slot. A short chat request did.

This chapter works through that incident and a small queue exercise. [Chapter 3 covers the model cutover and tool-call controller](qwen-serving-cutover.html). [The project brief provides the broader serving context](projects/heterogeneous-systems.html).

## Read the incident as two separate observations

| Check | Recorded outcome | What a reader can conclude |
| --- | --- | --- |
| Historical capacity run | Quantized Qwen3.8-27B, one partially offloaded slot, configured context 262,144. It processed 236,798 input tokens and completed in 11,252.6 seconds with `OK` and two generated tokens. | This input completed in that configuration. It was 25,346 tokens under the configured size before reserving any additional space. Two generated tokens cannot establish a stable decode rate. |
| Historical contention check | While the long input occupied the slot, the model-list probe returned HTTP 200 in about 35 ms. Each tested short chat attempt timed out. | Model listing and chat completion need separate checks. The available record does not give matched idle/busy first-token timings or uniquely separate queue time from the request deadline. |
| December 11 cutover check | The running engine reported a Qwen3.8-Flash-Next label for the six-shard `UD-Q5_K_XL` configuration, one slot and a 262,144-token context setting. | This is a configuration readback for a later runtime. The historical timing belongs to the earlier checkpoint and offload arrangement. |

The numerical rows are a screened excerpt of the team's internal capacity, contention and configuration records. The table preserves the measured inputs and outcomes used in this lesson. Independent replay of the historical runs requires the original runtime and records. The exercise below uses invented times and can be run on any machine.

<details>
<summary>Read the fields retained from the historical checks</summary>
<dl>
<dt>November 8 capacity</dt><dd>Input tokens 236,798. Whole-request elapsed time 11,252.63 s. Output text <code>OK</code>. Generated tokens 2. Partial offload and one slot with 262,144 configured tokens.</dd>
<dt>November 8 contention</dt><dd>Model list HTTP 200 at about 0.035 s. Short chat attempts timed out during the long prefill. The retained observations do not include matched short-request admission and first-token timestamps.</dd>
<dt>December 11 configuration readback</dt><dd>Engine-reported Qwen3.8-Flash-Next model label, six <code>UD-Q5_K_XL</code> GGUF shards, one slot and 262,144 configured tokens. The readback did not compare independent shard hashes or send a generation request.</dd>
</dl>
</details>

## Give each wait a name

Choose a stable short prompt. Record when the client sent it, when the server assigned a slot, and when the first token arrived. With one clock, queue time is **slot time minus arrival time**. The first-token time after admission includes work such as processing the prompt. Track decode separately from the first to the last token. If the client and server have separate clocks, report each duration within its own clock or use trace correlation.

A capacity test checks whether a long prompt completes with a verifiable marker or answer. A contention test repeats the same short prompt with the same checkpoint and output budget, first idle and then competing with a long prompt. Record deadline outcomes and the actual responding checkpoint on both attempts. The runtime's properties endpoint and slot state describe different parts of the system. [llama.cpp server properties and slots](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) · [Benchmark timing definitions](https://docs.vllm.ai/en/stable/benchmarking/cli/)

## Run a single-slot exercise

Set the imagined first-token window for a short request at two seconds. Assume an idle slot, or a slot occupied until time eight. Both short requests arrive at time one and need 0.4 seconds of work after admission. The exercise treats the deadline as an inclusive time bound and does not submit timed-out requests to the slot.

~~~js
function firstToken({ arrival, slotFree, workAfterAdmission, deadline }) {
  const admission = Math.max(arrival, slotFree);
  const cutoff = arrival + deadline;
  if (admission > cutoff) return { outcome: 'timed out awaiting a slot' };
  const queue = admission - arrival;
  if (admission + workAfterAdmission > cutoff) {
    return { outcome: 'timed out after admission', queue };
  }
  return { outcome: 'first token', queue, firstTokenDelay: queue + workAfterAdmission };
}

const shortRequest = { arrival: 1, workAfterAdmission: 0.4, deadline: 2 };
console.log('idle', firstToken({ ...shortRequest, slotFree: 1 }));
console.log('busy', firstToken({ ...shortRequest, slotFree: 8 }));
~~~

<details>
<summary>Check the two schedules</summary>
<p>Idle returns a first token after 0.4 seconds and reports zero queue time. Busy reaches its deadline at time three, five seconds before the slot becomes free, so there is no observed first-token delay. Treat the timeout as its own outcome in the benchmark.</p>
</details>

## Try a new case

An alternate service has a free slot. It takes 1.4 seconds to do the short request after admission. A router spends 0.9 seconds waiting on the original service before handing it over. Does the combined attempt satisfy the original two-second window? What must the response identify before the alternate result can count as a comparison between checkpoints?

<details>
<summary>Check the deadline and the identity</summary>
<p>The first token would arrive after 2.3 seconds, outside the original window. Preserve the original deadline across the handoff and retain the time spent waiting on the first service. Record the checkpoint and quantization that actually served the attempt. An accepted route alias alone cannot identify the loaded model.</p>
</details>

[Try the separate context-memory model](browser-rag/systems-lab.html#sl-cell-strata).
