---
title: "WeFlow-Harness: From Project Evidence to a Chat Handoff"
category: "Agents & MCP"
domain: "scoped-operational-context"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - PowerContext
  - Scoped retrieval
  - Evidence handoff
---

# From Project Evidence to a Chat Handoff

“Did we get approval for Thursday?”

Imagine you’ve just joined the Packaging team. You ask the assistant to catch you up. It finds three notes:

| Where the note came from | What it says |
| --- | --- |
| Packaging, first draft | Approval due Wednesday |
| Packaging, revised draft | Moved to Thursday. Still waiting for approval. |
| A private chat about another project | Thursday approved. |

Which note would you quote in the team chat? The shortest answer is also the easiest one to get wrong. “Thursday approved” looks like a perfect match.

## First decide what the room can see

I’ve shown you all three notes so you can debug the example. Someone in the Packaging room should see just the first two. Even mentioning that another group approved something could reveal a private conversation.

Forge keeps the project notes, their sources and their earlier versions. Grass asks for the notes available to the room where the question came from. That choice matters when the same person belongs to several groups.

## Now compare the two drafts

The second note replaces the first. Wednesday explains why someone might remember a different deadline. Thursday is the current deadline. Neither note records an approval.

Here’s the reply I’d want in the chat:

> Approval is still pending. The Packaging team moved the deadline from Wednesday to Thursday. See the second revision of the Packaging note.

Switch rooms and ask the same question. What should change?

| Active Room | Authorized Scope | Verifiable Answer |
| --- | --- | --- |
| **Packaging group** | Packaging project | Cite Revision 2 (Thursday, pending); keep Revision 1 only as history |
| **Other project group** | Its own project scope | Abstain if no authorized Packaging record exists |
| **Isolated private group** | Isolated private scope | Cite only its own private Thursday thread |

## What would change the answer?

A new deadline changes *when* approval is due. To report approval, the assistant needs a decision from someone who can approve the work. Try replacing the second note with “Approved on Thursday” and keeping the room permissions unchanged. The Packaging answer changes. The other rooms still have the same access.

You can trace the lookup in four steps:

```text
Request(room) -> ScopeFilter(allowed_scopes) -> LatestRevision(artifact_id) -> GroundedHandoff(rev, source_refs)
```

The same distinction comes up in a sales workflow. A company may qualify as a lead, an email may be waiting for review, and a customer database may already contain the lead. To answer “Did we email them?”, look for the send result. [Chapter 5](blog-weflow-05-evidence-and-completion.html) covers what to do when that result goes missing.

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
