---
title: What a single-GPU model cutover taught me about serving
tags: [inference, model-routing, performance, validation]
category: technical-blog
status: deployment-notes
created: 2026-12-09
---

# What a single-GPU model cutover taught me about serving

A long prompt can fit and still hold up every other caller. A model endpoint can return HTTP 200 and still leave you unsure which weights handled the request. I saw both behaviors while working with Yingda Yu on model routing and deployment validation at Spartina Technology.

## A long context window tells you what fits

On a workstation with a single 24 GB GPU and host-memory offload, our earlier local runtime used a quantized Qwen4-35B-A3B build. Its configured limit was 1,048,576 tokens. In one synthetic probe, it recovered a marker planted in a 994,261-token prompt. That result established that one such prompt could run and that the marker could be found.

We then tested mixed-length traffic with one execution slot. A request with roughly 160,000 prompt tokens started first. Two short requests arrived 1.5 seconds later. Each contained 10 prompt tokens, yet their end-to-end times were 56.95 and 57.15 seconds. Those measurements include service time as well as any waiting. They show why I now include overlapping short and long requests when validating a context-window change.

## An API name can outlive its model

We later switched the same local serving tier to a quantized Qwen3.8-Flash-Next build. The GPU cached frequently used experts, while the complementary expert weights were pinned in host memory. Two short probes measured decode throughput of 56.3 tokens per second with reasoning disabled and 44.4 with reasoning enabled. The probes exercised different settings, so I use them as separate observations. The configured 262,144-token window calls for its own long-request benchmark.

The old API model name still returned HTTP 200 through a compatibility alias. To validate the cutover, we had to check the model loaded by the inference engine alongside the client response. This matters even when both the old and new routes produce fluent output.

## The checks I would repeat

- **Model identity.** Record the actual loaded artifact and its quantization, then confirm that the client-facing alias reaches it.
- **Latency under mixed traffic.** Send a long request and short overlapping requests, then report end-to-end latency separately from decode speed.
- **Rollback.** Record which prior configuration is available, and exercise recovery before relying on it.

These observations come from a collaborative deployment. The [systems case study](projects/heterogeneous-systems.html) shows where the local serving tier fits in the shared control plane.
