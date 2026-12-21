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

Ask "What still needs a decision before Thursday?" in a busy project chat. Copying the latest message a teammate remembers fails three tests at once: where the claim originated, whether a newer revision superseded it, and whether this room is even allowed to see it.

Reliable chat recall treats every handoff as a **scoped, versioned artifact**. Access rules filter candidate scopes first, revision chains distinguish superseded history from current state, and execution milestones remain separate from summaries.

## Scoped, Versioned Handoffs Across Two Roles

Split operational memory between two responsibilities:

- **Context Assembler (Forge)** ingests source records under an explicit scope (project workspace or isolated private group) and emits immutable, versioned handoff artifacts linked back to their sources.
- **Chat Reader (Grass)** translates the active chat room's permissions into a scoped read request, retrieving only authorized revisions so readers can verify disagreements directly against the source.

The same discipline separates *qualification* from *completion* in multi-stage workflows: discovering a company page, passing a screening rubric, staging a draft email, and receiving a CRM write receipt are four distinct milestones—no later summary can promote a pending draft into a completed send.

## Scope & Revision Decision Matrix

Suppose a Packaging project has Revision 1 ("approval by Wednesday") superseded by Revision 2 ("moved to Thursday, approval still pending"), while an isolated private group discusses an unrelated Thursday deadline:

| Active Room | Authorized Scope | Verifiable Answer |
| --- | --- | --- |
| **Packaging group** | Packaging project | Cite Revision 2 (Thursday, pending); keep Revision 1 only as history |
| **Other project group** | Its own project scope | Abstain if no authorized Packaging record exists |
| **Isolated private group** | Isolated private scope | Cite only its own private Thursday thread |

```text
Request(room) -> ScopeFilter(allowed_scopes) -> LatestRevision(artifact_id) -> GroundedHandoff(rev, source_refs)
```

## How WeFlow hands work to a chat {#applied-in-my-project-weflow-harness}

In [WeFlow-Harness](projects/weflow-harness.html) (`6a967e3`), [`power_context/engine.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/power_context/engine.py#L265-L527) and [`test_v600_power_context.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73) provide the runnable reference for scoped recall and revision recovery used by our Forge–Grass chat workflow. Compare pre- vs. post-filtering interactively in the [Systems Lab RBAC cell](browser-rag/systems-lab.html#sl-cell-rbac). Core PowerContext architecture by Yingda Yu and contributors; the packaging and sales-stage examples illustrate scope and milestone separation based on private operational records alongside public WeFlow fixtures.

## Check yourself {#quick-unseen-self-check}

**Scenario:** An on-call room can read the release project. Revision 3 says "rollback approved," Revision 4 says "approval withdrawn," and an isolated private room mentions "rollback approved." A teammate asks whether to proceed and whether rollback already finished. What should the assistant report?

<details>
<summary>Check yourself</summary>
<p>Exclude the isolated room's note outside the on-call scope, cite Revision 4 as the current decision (withdrawn) while noting Revision 3 was superseded, and report execution status as unverified until a separate rollback receipt exists.</p>
</details>
