---
title: "From retrieved evidence to a routed model"
category: "Systems & Serving"
domain: "evidence-to-generation"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Retrieval
  - Grounding
  - Model Serving
---

# From retrieved evidence to a routed model

“How long is equipment covered under the 2025 policy?” A support assistant replies, “12 months,” and its citation opens the **2024** policy. Meanwhile, the local model's health check is green. Which part would you inspect first?

Open the evidence that entered the prompt. If the 2025 policy was already missing there, swapping the model rephrases the same incomplete evidence. If the 2025 policy reached the prompt and the answer still cites 2024, hold retrieval fixed and inspect generation.

## What changed when serving became part of the application

The single-GPU deployment began with a serving question. Could a quantized model load, and could a long request run beside short requests without unmanageable queueing? The support workflow added a different requirement. It had to select the right documents for the caller, decide whether those documents supported an answer, and preserve the connection between each important claim and its source. [Read the model cutover](qwen-serving-cutover.html) · [Explore the WeFlow retrieval design](projects/weflow-harness.html)

The Forge application first limits search to knowledge domains authorized for the caller. Within those domains, a multilingual embedding service supplies vectors for semantic search. SQLite FTS5 supplies lexical matches. The retriever combines ranks and accounts for source provenance. The application assembles selected excerpts with citation IDs and sends that context through a model gateway. The local GPU tier runs generation when selected by the router. That tier receives the evidence in the request. Corpus access, embedding, and candidate ranking happen earlier in the application.

On December 11, 2026, a read-only check of the local engine reported Qwen3.8-Flash-Next with `UD-Q5_K_XL` weights and a maximum-context setting of 262,144 tokens. The model-list endpoint also advertised a Qwen4 compatibility name. The engine status identified the artifact that was actually loaded. This check established the local serving configuration and endpoint availability. The retrieval walkthrough below uses synthetic records. [See the serving case study](projects/heterogeneous-systems.html)

## Locate a failure with one trace

The following controlled replay uses two invented policy excerpts. `W24` says 12 months for policy year 2024. `W25` says eight months for 2025. Both are public examples. The **candidate IDs** column shows what the retriever gives the policy check. The **selected evidence** column shows what may enter generation. Keeping both identifiers lets you tell a missing source from a model error.

| Replay variant | Embedding and candidate IDs | Selected evidence | Generation observation | Response |
| --- | --- | --- | --- | --- |
| Correct source arrives | Embedding available. `W24`, `W25`. | `W25`. | The model gives eight months with `W25`. | Return the cited answer. |
| The intended year is missing | Embedding available. `W24`. | None. | Skip the model call. | Report that the retrieved sources do not establish the 2025 term. |
| The embedding service times out | Lexical search remains available. `W25`. | `W25`. | The model gives eight months with `W25`. | Return the cited answer and record that lexical retrieval was used. |
| The model gateway times out | Embedding available. `W25`. | `W25`. | The request times out after context assembly. | Show the verified excerpt with its source. |
| The model uses an unsupported value | Embedding available. `W25`. | `W25`. | The model proposes 12 months with `W25`. | Withhold that claim and show the verified excerpt. |

### Replay the policy check in Python

The code starts at the candidate list so you can change one input at a time. Candidate IDs and model responses are fixture inputs. Exact year matching and the typed answer are teaching controls. The Forge application uses its own retrieval gates and post-generation checks.

```python
policies = {"W24": (2024, 12), "W25": (2025, 8)}


def replay(year, candidate_ids, embedding_ready=True, model_result=None):
    method = "hybrid" if embedding_ready else "lexical"
    eligible = [doc for doc in candidate_ids if policies[doc][0] == year]
    if not eligible:
        return method, None, "abstain"

    source = eligible[0]
    expected_months = policies[source][1]
    if model_result is None:
        return method, source, f"gateway timeout; show excerpt: {expected_months} months"

    proposed_months, cited_source = model_result
    if (proposed_months, cited_source) != (expected_months, source):
        return method, source, f"unsupported answer; show excerpt: {expected_months} months"

    return method, source, f"answer: {proposed_months} months"


print(replay(2025, ["W24", "W25"], model_result=(8, "W25")))
print(replay(2025, ["W24"], model_result=(12, "W24")))
print(replay(2025, ["W25"], embedding_ready=False, model_result=(8, "W25")))
print(replay(2025, ["W25"]))
print(replay(2025, ["W25"], model_result=(12, "W25")))
```

The results identify three different places to work. Log the embedding status and compare candidate lists when evidence disappears. Hold the selected excerpts fixed and check the resolved model tier and timeout when a request fails after retrieval. Inspect the answer against the exact cited excerpt when generation returns a fluent claim. The [financial-document case](projects/financial-rag.html) goes through a separate failure where a passage scores well but belongs to the wrong reporting period.

## Try a new incident

An assistant must answer when the warranty begins. The lexical fallback returns the right policy, `W25`, and the source says coverage begins on the invoice date. The generator cites `W25` but says coverage begins on delivery. What would you fix first, and which inputs would you keep fixed for the rerun?

<details>
<summary>Check yourself</summary>
<p>Inspect the answer-to-source check first. The relevant excerpt was present, and the claim disagreed with it. Keep the query, chosen excerpt, citation ID, and output contract fixed when comparing generators or prompts. Check whether the answer supports the named event, not just whether it contains a valid citation. If the dependency times out, show the exact relevant excerpt. If neither the lexical route nor semantic search finds a source covering the start date, abstain.</p>
</details>

[Revisit how overlapping requests affect serving latency](blog-strata-04-request-admission.html)
