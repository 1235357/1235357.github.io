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

A financial dashboard sends the same question twice. Both responses have an empty answer. In the first, the search completed and found no usable passage. In the second, the query service stopped before it could return evidence. The dashboard should suggest rephrasing the first question and show a service error for the second. Looking only at the answer field makes those two cases indistinguishable.

Follow the companion Python API at commit `b94c92f`. Its `POST /v1/query` handler gives the caller three places to look: HTTP status, the machine-readable `error_code`, and any retained evidence. The example below runs that handler through FastAPI's in-process `TestClient` with controlled query services. The site hosts a separate browser Notebook for the retrieval and answer stages. [Pinned Python API](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/api.py#L203-L278)

<div class="notebook-callout">
<span><strong>Follow the browser stages.</strong> Inspect the returned passages in <code>In [4]</code> and the support check in <code>In [7]</code>. These exercises run in the Notebook and give you a result to compare with the Python request trace below.</span>
<a href="browser-rag/notebook.html#cell-retrieval">Open In [4] Query Pipeline →</a>
</div>

## Follow one HTTP request

Follow each row from the request body to the client’s next action. The first row stops at validation. The next two send the same valid question to the query service. The fixture gives both paths an empty answer, with different status and diagnostic fields.

<figure class="kunling-figure" id="contract-api-flow-figure">
<div class="diagram-scroll-frame">
<img src="figures/02-contract-api-flow.svg" alt="Three authenticated fixture requests: the extra field returns 422 before calling the service; the valid request returns 200 with no evidence or 503 when the service raises." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Three requests to the same Python handler in the test fixture. Read the service column before choosing a client action. The case of generation failing after evidence has passed appears in the table below. <a href="figures/02-contract-api-flow.svg">Open full-size SVG →</a> · <a href="figures/02-contract-api-flow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### What the handler checks

<ol class="process">
  <li><strong>Authenticate the caller.</strong><span>The handler requires the configured bearer credential. A valid request without it returns 401.</span></li>
  <li><strong>Check the request shape.</strong><span>The Pydantic request model allows a single nonblank <code>question</code> of at most 500 characters. Additional fields produce 422 on the authenticated path.</span></li>
  <li><strong>Route to the intended operation.</strong><span><code>/v1/query</code> takes a question. The separately attached <code>/v1/statement</code> route has its own schema for selecting a statement cell.</span></li>
  <li><strong>Send the question to the configured service.</strong><span>The handler injects a query service. That service owns retrieval and any evidence gate. Request IDs correlate the HTTP response with the outcome.</span></li>
  <li><strong>Report a dependency failure.</strong><span>A query-service exception produces <code>503</code> with empty evidence. A generation failure after evidence passed retains the gated passages and keeps <code>answer</code> empty.</span></li>
  <li><strong>Return the completed result.</strong><span>A normal response includes <code>can_answer</code>, <code>evidence_passed</code>, <code>answer</code>, <code>citations</code>, and <code>evidence</code>. A consumer checks the fields before displaying a draft.</span></li>
</ol>

## Strict Pydantic & FastAPI request implementation

A client might send `top_k` because a different endpoint accepts it. The simplest way to find out how this API behaves is to send the extra field and count calls to its query service. The fixture below also sends the same valid body to two service implementations, one that returns no evidence and one that raises before returning.

To reproduce the trace, check out `b94c92f0fa4c98914e5a2907e5044a943bea134a` in the [companion Python repository](https://github.com/1235357/nvidia-financial-rag/tree/b94c92f0fa4c98914e5a2907e5044a943bea134a), create an isolated Python environment with `python -m venv .venv`, and install `python -m pip install ".[api]"` inside it. Run this script with that interpreter. It uses synthetic data, an ephemeral credential, and in-process HTTP handling.

```python
from secrets import token_urlsafe

from fastapi.testclient import TestClient
from nvidia_rag.api import create_app
from nvidia_rag.core import build_grounded_context


class FixtureService:
    def __init__(self, *, available):
        self.available = available
        self.calls = 0

    def query(self, question):
        self.calls += 1
        if not self.available:
            raise RuntimeError("synthetic dependency failure")
        return build_grounded_context(question, evidence=())


token = token_urlsafe(32)
headers = {"Authorization": f"Bearer {token}", "X-Request-ID": "contract-demo"}
valid = {"question": "What revenue did the fixture report?"}
for label, available, payload in (
    ("extra field", True, {**valid, "top_k": 8}),
    ("no evidence", True, valid),
    ("service fault", False, valid),
):
    fixture = FixtureService(available=available)
    with TestClient(create_app(service=fixture, api_token=token)) as client:
        response = client.post("/v1/query", headers=headers, json=payload)
    body = response.json()
    assert response.headers["X-Request-ID"] == "contract-demo"
    if response.status_code == 422:
        error = body["detail"][0]
        print(label, response.status_code, error["type"], error["loc"], fixture.calls)
    else:
        assert body["request_id"] == "contract-demo"
        print(label, response.status_code, body["error_code"],
              body["evidence_passed"], body["answer"] == "", fixture.calls)
```

Save the status beside the diagnostic field when comparing cases. Both valid requests enter the service once. The `422` record uses the validation error shape with `detail`. The `200` and `503` records use the query result shape. [Request model and response fields](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/api.py#L74-L107)

## Failure is part of the interface

Inspect the status first, then the fields that exist for that outcome. The `X-Request-ID` header is available in all three fixture cases. The normal query response and operational failure response also carry the same ID in their JSON body.

| Observation | Meaning in this revision | What the dashboard can do |
| --- | --- | --- |
| `401` | Credential missing or rejected | Ask the user to restore access and keep the query available. |
| `422`, `detail[0].loc = ["body", "top_k"]` | The client supplied an unsupported field | Report the field to the integration owner and correct the request before sending it again. |
| `200`, `error_code=null`, `evidence_passed=false` in the fixture | Retrieval returned no usable evidence | Offer a more specific question or a different relevant source. |
| `200`, `evidence_passed=true`, empty `answer` | The response can carry evidence without a generated answer | Give the reader the retained passages and respect the response message. |
| `503`, `query_service_unavailable` | The query service failed before producing a usable result | Show an outage and log the request ID. The response evidence list is empty. |
| `503`, `generation_unavailable`, or `504`, `generation_timeout`, after evidence passed | The optional generation stage failed | Keep the gated passages visible and display the generation failure. |

The pinned [failure-contract tests](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_generation_failure_contract.py) check that operational failures produce structured responses. The installed test fixture uses a synthetic model transport. Its statuses establish behavior at the API boundary within the test. A live listener, recovery time, and actual financial answers require their own checks.

### Browser work has a commit boundary too

The browser uses a related idea at a different boundary. When a reader replaces a PDF, the session increments its document epoch. A worker message carries an operation ID and document epoch. A result from the old document can finish successfully and still lose permission to modify the active document's state. The browser controller code is in `browser-rag/protocol.mjs`. The [browser execution walkthrough](07-operational-receipts.html) follows those receipts through the Inspector.

<figure class="architecture-figure" id="browser-operation-contract" aria-label="Pure operation lifecycle contract, not an executed browser RAG pipeline">
<div class="figure-heading"><span class="figure-status">CONTROLLER CONTRACT</span><h3>Finishing work is not permission to commit.</h3><p>One active operation. Validate before writing. Reject stale messages without changing state. Cancellation closes the commit boundary before replacement.</p></div>
<iframe src="figures/browser-operation.archify.html?theme=light" title="Operation lifecycle contract — controller only" loading="lazy"></iframe>
<figcaption>Figure 2 · Archify contract illustration, not repository-provenance validation or PDF/model execution. The validation gate and rejection boxes show decisions. A recorded terminal is a result, an error or a cancellation. <a href="figures/browser-operation.archify.html?theme=light">Open full-size →</a> · <a href="figures/browser-operation.archify.json">Editable JSON</a>.</figcaption>
</figure>

## Concrete Worked Trace: Validating an Untrusted Query Payload Before Retrieval

The same question reaches three different boundaries. Compare the final number in each line, which counts calls to the injected query service.

```text
extra field 422 extra_forbidden ['body', 'top_k'] 0
no evidence 200 None False True 1
service fault 503 query_service_unavailable False True 1
```

For the two valid requests, the boolean fields show `evidence_passed` and whether `answer` is empty. Both have the same booleans. Only the status and `error_code` tell you whether the service completed. For the first request, the counter confirms the input never reached the service.

<figure class="kunling-figure" id="contract-failure-modes-figure">
<div class="diagram-scroll-frame"><img src="figures/02b-contract-failure-modes.svg" alt="Design sketch contrasting a validation rejection before the query service with separate evidence provenance and index version checkpoints." loading="eager" decoding="async"></div>
<figcaption>Figure 3 · Example boundaries for validation and traceability. The fixture exercises rejection of the extra <code>top_k</code> field. Version pinning and span offsets are separate design checks shown for context. <a href="figures/02b-contract-failure-modes.svg">Open full-size SVG →</a> · <a href="figures/02b-contract-failure-modes.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

**Try another case.** The dashboard receives evidence for both requests. In one request, the token counter returns 101 for a 100-token limit. In the other, the counter raises an exception before it returns a count. The model runs in neither case. Predict the status, `error_code`, `evidence_passed`, and whether the reader can inspect the retained passages.

<details class="chapter-note">
<summary>Check against the pinned fixture</summary>
<p>The 101-token request returns <code>200</code> with <code>error_code=null</code>. The guard completed and withheld generation because the prompt exceeded the budget. The counter exception returns <code>503</code> with <code>error_code="generation_unavailable"</code>. Both responses keep <code>evidence_passed=true</code>, an empty answer, and the gated passage and citation. Show the context in both cases. The first can invite the reader to narrow the prompt, and the second should show a generation-service error and record the request ID for investigation. These outcomes are checked by the <code>prompt_budget</code> and <code>token_counter_failure</code> cases in the <a href="https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/acceptance/api_failure_contract.py">pinned acceptance script</a>.</p>
</details>
