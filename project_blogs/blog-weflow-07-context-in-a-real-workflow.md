---
title: "WeFlow-Harness: From Project Evidence to a Chat Handoff"
category: "Agents & MCP"
domain: "scoped-operational-context"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - PowerContext
  - Scoped retrieval
  - Evidence handoff
---

# From Project Evidence to a Chat Handoff

Drop into a busy project chat and ask, "What still needs a decision before Thursday?" Pasting the latest message a teammate happens to remember breaks in three ways at once: nobody can trace where the claim started, whether a newer update replaced it, or whether this room is even permitted to see it.

Reliable chat recall treats every handoff as a **scoped, versioned artifact**. Access rules narrow the candidate scopes first, revision chains keep superseded history separate from the current decision, and completed actions stay separate from summaries.

## Scoped, Versioned Handoffs Across Two Roles

Splitting operational memory across two distinct roles keeps permissions and provenance visible:

- **Context Assembler (Forge)** ingests source records under an explicit scope—either a shared project workspace or an isolated private group—and writes immutable, versioned handoff records linked back to their sources.
- **Chat Reader (Grass)** translates the active chat room's permissions into a scoped read request, pulling only authorized revisions so anyone in the room can verify a disagreement directly against the original note.

The same boundary separates *qualification* from *completion* in multi-step sales workflows: discovering a company page, passing a screening rubric, staging a draft email, and getting back a Customer Relationship Management (**CRM**) write receipt are four distinct milestones—a summary later in the thread can never upgrade a pending draft into a completed send.

## Scope & Revision Decision Matrix

Take this illustrative scenario: the Packaging project has Revision 1 ("approval by Wednesday"), later replaced by Revision 2 ("moved to Thursday, approval still pending"), while an isolated private group mentions an unrelated Thursday deadline:

| Active Room | Authorized Scope | Verifiable Answer |
| --- | --- | --- |
| **Packaging group** | Packaging project | Cite Revision 2 (Thursday, pending); keep Revision 1 only as history |
| **Other project group** | Its own project scope | Abstain if no authorized Packaging record exists |
| **Isolated private group** | Isolated private scope | Cite only its own private Thursday thread |

Trace any chat question locally by hand along this four-step chain before trusting an answer:

```text
Request(room) -> ScopeFilter(allowed_scopes) -> LatestRevision(artifact_id) -> GroundedHandoff(rev, source_refs)
```

## How WeFlow hands work to a chat {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's PowerContext engine (`6a967e3`), which implements scoped recall and revision recovery. I built the verification harness and documented how our Forge–Grass chat workflow relies on those same scope and milestone boundaries.

The Packaging and sales-stage examples above are illustrative walkthroughs modeled on private operational workflows alongside WeFlow's public test fixtures. You can test pre- versus post-filtering interactively in the [Systems Lab RBAC cell](browser-rag/systems-lab.html#sl-cell-rbac), or continue to [Chapter 9](blog-weflow-09-project-hint-and-scope.html) to see why a soft project hint cannot replace a hard room scope.

- Overview and runnable reference: [WeFlow-Harness brief](projects/weflow-harness.html), scoped revision lookup in [`power_context/engine.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/power_context/engine.py#L265-L527), and local tests in [`test_v600_power_context.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73).

## What if two revisions and a private room disagree? {#quick-unseen-self-check}

Walk through this handoff case: an on-call room can read the release project. Revision 3 says "rollback approved," Revision 4 says "approval withdrawn," and an isolated private room mentions "rollback approved." A teammate asks whether to proceed and whether rollback already finished. What should the assistant report?

<details>
<summary>Check yourself</summary>
<p>Exclude the isolated room's note because it sits outside the on-call scope, cite Revision 4 as the current decision (withdrawn) while noting Revision 3 was superseded, and report execution status as unverified until a separate rollback receipt exists.</p>
</details>
