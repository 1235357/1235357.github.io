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

# From project evidence to a chat handoff

“What still needs a decision before Thursday?” is an ordinary question in a project chat. A teammate can answer by copying the most recent message they remember. The next person has to ask where it came from, whether someone revised it, and whether the discussion is safe to repeat in another room. The engineering task is to make the answer traceable while keeping each conversation within its own access rules.

In the Forge–Grass workflow, Forge assembles reusable project context from source records. Grass, the chat-facing agent, asks for context the active conversation may read. This differs from the financial case. A financial question has to land on the right reporting period and source cell. Here, the system has to retrieve a relevant project revision for the right room. The public WeFlow code provides a runnable reference for scope and revision handling. The workflow descriptions below were checked against the private Forge and Grass implementations. [Public scope and recall code](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/power_context/engine.py#L416-L527)

## Carry the source and revision into the next conversation

Forge records source items under a scope, such as a work project or an isolated private group. It then stores versioned artifacts, such as a project snapshot, with references to their sources. A handoff can point to a specific artifact revision so the next worker can recover the information that was current when the handoff was written. Grass turns the active conversation's access rules into a read request and asks Forge to recall a small set of items. The returned references give the reader somewhere to check when a summary and an earlier message disagree. [Public source and artifact records](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/power_context/engine.py#L265-L343) · [Public handoff implementation](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/power_context/engine.py#L345-L398)

Consider an invented packaging project. Revision 1 of the handoff requested approval by Wednesday. Revision 2 moved the review to Thursday and still shows approval pending. An isolated private group happens to be discussing a different Thursday deadline. Both use the same words, and both can be highly relevant to a literal search. Start with the room's allowed sources, then use the revision and handoff state to answer.

| Where the question arrives | What the request may consult | What the reader can check |
| --- | --- | --- |
| Packaging project group | Its allowed project scope | Which revision moved the review, and whether the approval is still pending |
| Another project group without packaging access | That group's own allowed sources | Whether any authorized item answers the question |
| Isolated private group | Its own isolated scope | The private discussion connected to its own Thursday deadline |

A saved handoff for revision 1 can still explain a Wednesday message. It also signals that the reader should check for a later revision before reporting the current deadline. The public reference test checks that revisioned artifacts are recoverable and an isolated group stays inside its scope. The example above uses invented content. [Public revision and isolation test](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73)

## Keep a promising lead separate from a completed handoff

A separate Forge workflow made the same evidence discipline matter for sales operations. Discovery finds a company page and records where the candidate came from. Cleaning normalizes the company and website so repeated mentions can be reviewed under the same identity. Qualification proposes a product fit. The report can then show how far each record went, including whether a downstream system actually accepted it. This description comes from a dated private operational record. The public PowerContext references above let you inspect the separate scoped-recall problem.

In that private record, a company had a source page and passed the qualification screen while its CRM write remained pending. A controlled mail receipt showed that a test message arrived. That receipt covered the test message, while real inquiry replies prepared as drafts still needed a send event. When the team asks what happened, the useful answer cites the strongest event each record actually reached. A new summary cannot supply a missing CRM receipt or move a draft to sent.

## Run the scope check, then try a new handoff

Open the [search permissions notebook](browser-rag/systems-lab.html#sl-cell-rbac). Select `public_client`, run the cell with **Filter roles before ranking**, then switch to **Rank first, filter afterward** and run it again. Compare the candidate counts and the rows that make it to the output. This browser cell uses sample data to make the filter order visible. The project handoff adds a second check after scope has been established. It must still identify the revision and confirm its state.

**Try a different case before opening the answer.** An on-call room can read the release project. It has a handoff at revision 3 that says “rollback approved,” while revision 4 says “approval withdrawn.” An isolated room contains a note using the same release name and “approved” wording. A support teammate asks the bot whether to proceed and whether the rollback is already complete. Which records can answer each part, and what should the bot report?

<details>
<summary>Check your reasoning</summary>
<p>Recall the authorized release project and cite revision 4 when reporting the current decision. Revision 3 can explain the previous message, but it was superseded. The isolated note is outside the on-call room's permitted scope. Completion would require a separate execution result or receipt. If that event is missing, report that approval was withdrawn and completion is unverified.</p>
</details>
