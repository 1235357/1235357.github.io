---
title: "Contracts before services"
aliases: [HTTP schemas, failure envelopes, and commit epochs]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-08
updated: 2026-12-11
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, software-design, api]
---

# Contracts before services

A financial dashboard sends the same question twice and gets an empty `answer` both times. On the first call, retrieval finished cleanly but found no supporting passage; on the second, the backend crashed before searching. If the caller only checks `answer == ""`, it cannot tell whether to ask the user to rephrase or page on-call.

A reliable RAG **API** (Application Programming Interface) therefore defines its failure contract before its retrieval code. Every caller inspects three independent fields: the **HTTP status code** (whether the transport and request succeeded), a machine-readable `error_code` (why a failure happened), and the retained `evidence` array (which passages already passed inspection).

<div class="notebook-callout">
<span><strong>Compare with the browser pipeline:</strong> Inspect scored candidates in <code>In [4]</code> and claim checks in <code>In [7]</code> before tracing the Python HTTP response contract below.</span>
<a href="browser-rag/notebook.html#cell-retrieval">Open In [4] Query Pipeline →</a>
</div>

## Follow one HTTP request

Follow each row in Figure 1 from left to right — starting at the incoming JSON body and ending at what the dashboard should render. On the top row, strict **schema validation** (checking field names and types at the HTTP edge) rejects an unexpected `top_k` parameter with `422` before the query service ever runs. On the middle row, a valid request runs retrieval, finds no passage above threshold, and returns `200` with `error_code=null`. On the bottom row, an unexpected exception inside the query service returns `503` with `query_service_unavailable`.

Why refuse unknown fields like `top_k` instead of quietly ignoring them? Because a caller that passes `{"question": "...", "top_k": 20}` believes it asked for 20 passages. Silently dropping the field returns 5 passages without warning, creating bugs that look like missing data.

<figure class="kunling-figure" id="contract-api-flow-figure">
<div class="diagram-scroll-frame">
<img src="figures/02-contract-api-flow.svg" alt="Three authenticated fixture requests: the extra field returns 422 before calling the service; the valid request returns 200 with no evidence or 503 when the service raises." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Three paths through POST /v1/query: extra fields stop at 422 with zero service calls, empty retrieval completes with 200 and error_code=null, and backend exceptions return 503 with query_service_unavailable. <a href="figures/02-contract-api-flow.svg">Open full-size SVG →</a> · <a href="figures/02-contract-api-flow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### What the handler checks

<ol class="process">
  <li><strong>Authenticate caller</strong><span>Require the configured <strong>bearer token</strong> (an API secret in the <code>Authorization</code> header); reject missing or invalid credentials with <code>401</code>.</span></li>
  <li><strong>Validate strict schema</strong><span>Allow only one nonblank <code>question</code> (≤ 500 chars); reject extra fields like <code>top_k</code> with <code>422</code>.</span></li>
  <li><strong>Bind request ID</strong><span>Echo <code>X-Request-ID</code> on every response header and JSON body so a caller’s UI error maps straight to server logs.</span></li>
  <li><strong>Invoke query service</strong><span>Delegate retrieval and evidence gating while keeping the HTTP layer stateless.</span></li>
  <li><strong>Preserve partial evidence</strong><span>Return <code>503</code> (service unavailable) or <code>504</code> (timeout) on dependency or generation outages; retain gated passages whenever evidence already passed.</span></li>
  <li><strong>Return typed envelope</strong><span>Expose <code>can_answer</code>, <code>evidence_passed</code>, <code>answer</code>, <code>citations</code>, and <code>evidence</code> explicitly.</span></li>
</ol>

## Failure is part of the interface

Inspect the HTTP status first, then `error_code` and `evidence_passed`. Separating those three fields keeps client mistakes, honest abstentions, and infrastructure outages from masquerading as one another:

| HTTP Status &amp; Fields | Meaning | Dashboard Action |
| --- | --- | --- |
| `401` | Bearer credential missing or invalid | Prompt re-authentication; keep query text intact. |
| `422`, `extra_forbidden` (`["body", "top_k"]`) | Client sent an unsupported parameter | Surface integration error; do not retry unchanged. |
| `200`, `error_code=null`, `evidence_passed=false` | Search ran; no usable passage passed gate | Suggest narrowing the period, metric, or source. |
| `200`, `evidence_passed=true`, `answer=""` | Evidence-only mode or prompt budget withheld draft | Render retained passages and citations directly. |
| `503`, `query_service_unavailable` | Query service raised before returning evidence | Show service outage banner; log `request_id`. |
| `503` / `504`, `generation_unavailable` / `generation_timeout` | Optional LLM stage failed after evidence passed | Keep gated passages visible; flag draft outage separately. |

### Minimal contract test & trace

You can verify all three paths locally without a GPU or live database. Running three requests against `create_app` through FastAPI’s `TestClient` checks the boundary in 20 lines — watch the service call counter (`svc.calls`) stay `0` on `422` and increment to `1` on both valid requests:

```python
from secrets import token_urlsafe
from fastapi.testclient import TestClient
from nvidia_rag.api import create_app
from nvidia_rag.core import build_grounded_context

class FixtureService:
    def __init__(self, *, available: bool):
        self.available, self.calls = available, 0
    def query(self, question: str):
        self.calls += 1
        if not self.available:
            raise RuntimeError("synthetic dependency failure")
        return build_grounded_context(question, evidence=())

token = token_urlsafe(32)
hdrs = {"Authorization": f"Bearer {token}", "X-Request-ID": "contract-demo"}
valid = {"question": "What revenue did the fixture report?"}
for label, ok, body in (("extra field", True, {**valid, "top_k": 8}), ("no evidence", True, valid), ("service fault", False, valid)):
    svc = FixtureService(available=ok)
    with TestClient(create_app(service=svc, api_token=token)) as client:
        r = client.post("/v1/query", headers=hdrs, json=body)
    d = r.json()
    print(label, r.status_code, d["detail"][0]["type"] if r.status_code == 422 else (d["error_code"], d["evidence_passed"], d["answer"] == ""), svc.calls)
```

```text
extra field   422 extra_forbidden                   0
no evidence   200 (None, False, True)               1
service fault 503 ('query_service_unavailable', False, True) 1
```

Notice that both valid calls share `evidence_passed=False` and `answer==""`. Only HTTP status paired with `error_code` separates a clean miss (`200 / None`) from an outage (`503 / query_service_unavailable`).

Figure 2 zooms out to show where each defensive check sits along the request path. Schema validation (**Pydantic**, Python’s runtime data-validation library) stops malformed requests at the front door with zero retrieval work; deeper inside the pipeline, pinned index versions and span offsets verify that returned passages still match the expected corpus.

<figure class="kunling-figure" id="contract-failure-modes-figure">
<div class="diagram-scroll-frame"><img src="figures/02b-contract-failure-modes.svg" alt="Design sketch contrasting a validation rejection before the query service with separate evidence provenance and index version checkpoints." loading="eager" decoding="async"></div>
<figcaption>Figure 2 · Contract checkpoints: strict Pydantic rejection blocks malformed inputs at the edge (0 service calls), while index version pinning and span offsets guard downstream retrieval and provenance. <a href="figures/02b-contract-failure-modes.svg">Open full-size SVG →</a> · <a href="figures/02b-contract-failure-modes.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Browser work has a commit boundary too

Asynchronous UI workers face the same problem without HTTP involved. Suppose a reader uploads PDF A, clicks search, and immediately switches to PDF B. Replacing the PDF increments a monotonic counter called `documentEpoch`. Even if PDF A’s background worker finishes cleanly a second later, its message carries the stale epoch and is dropped before it can overwrite PDF B’s citations ([Chapter 07](07-operational-receipts.html)).

Follow the active-operation gate in Figure 3 from left to right: a background task finishing without an exception is still not permission to update the screen until its `(runtimeId, documentEpoch, operationId)` matches the currently open operation.

<figure class="architecture-figure" id="browser-operation-contract" aria-label="Pure operation lifecycle contract, not an executed browser RAG pipeline">
<div class="figure-heading"><span class="figure-status">CONTROLLER CONTRACT</span><h3>Finishing work is not permission to commit.</h3><p>One active operation per epoch; validate identity before writing state; cancellation closes the commit gate.</p></div>
<iframe src="figures/browser-operation.archify.html?theme=light" title="Operation lifecycle contract — controller only" loading="lazy"></iframe>
<figcaption>Figure 3 · Archify contract illustration, not repository-provenance validation or PDF/model execution. Follow the active operation gate left-to-right: stale messages fail identity checks and drop without touching committed artifacts. <a href="figures/browser-operation.archify.html?theme=light">Open full-size →</a> · <a href="figures/browser-operation.archify.json">Editable JSON</a>.</figcaption>
</figure>

## How do I trace a failed query? {#applied-in-my-project}

In [NVIDIA Financial RAG](projects/financial-rag.html), `POST /v1/query` ([api.py](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/api.py#L203-L278)) carries `X-Request-ID` from header to response body and logs so you can follow a single failed request end to end. The API validates the bearer token, rejects unexpected fields, and preserves gated evidence even when optional generation fails. In the browser, the [Browser RAG Inspector](browser-rag/inspector.html) mirrors this same commit gate inside `browser-rag/protocol.mjs`.

To reproduce the HTTP failure tests at commit `b94c92f`, run FastAPI’s `TestClient` against the contract test suite ([test_generation_failure_contract.py](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_generation_failure_contract.py)) using simulated dependency faults. That suite verifies response shapes and status codes; measuring recovery time over a real network or checking financial accuracy requires separate tests.

<div class="gz-callout is-verify">
<p class="gz-callout-title">What if the prompt exceeds its token budget?</p>
<p>Evidence passes for two requests, and neither invokes the LLM. On Request A, the token counter returns <code>101</code> against a <code>100</code>-token prompt limit; on Request B, the token counter throws an exception. Predict HTTP status, <code>error_code</code>, <code>evidence_passed</code>, and whether retained passages stay visible for each.</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Request A returns <code>200</code> with <code>error_code=null</code> (the budget guard worked as designed and withheld generation). Request B returns <code>503</code> with <code>error_code="generation_unavailable"</code>. Both keep <code>evidence_passed=true</code>, empty <code>answer</code>, and retained passages so the UI can still display source evidence while distinguishing a prompt-budget stop from a service fault (checked in <a href="https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/acceptance/api_failure_contract.py">api_failure_contract.py</a>).</p>
</details>
