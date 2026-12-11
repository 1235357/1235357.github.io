---
title: "A project hint cannot grant access to another room"
category: "Agents & MCP"
domain: "project-preference-and-conversation-scope"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Grass
  - Keyword ranking
  - Scoped recall
---

# A project hint cannot grant access to another room

A teammate asks in the Packaging room whether its release can go out on Tuesday. A Training document has a heading called “Release window,” while Packaging's own handoff mentions the same words in a paragraph. A keyword lookup can put the Training note first. The team needs the current Packaging decision, with a source it can open in that room.

Two lookups in Grass illustrate the difference. The first searches paragraphs in a local collection of Markdown documents and gives a score boost to paths matching a project hint. The second uses the conversation's allowed scopes to request versioned records from Forge. The exercise below uses invented records to compare those policies without access to either service.

## Trace the two lookups

The local lookup splits the question into tokens and gives a paragraph credit for each matching token. It treats text separated by blank lines as distinct paragraphs. For a paragraph starting with a heading marker, every matching token gets three points, even if the word occurs on the next line. It gives a matching token one point in ordinary prose. The optional project hint doubles the score for matching paths. Other paths in the indexed collection can still appear. The tool returns a passage preview and its source location, so the caller can check where the result came from.

For a chat handoff, Grass derives the allowed scopes from the conversation configuration and sends a separate recall request to Forge. A useful result identifies the source and its saved revision. The public WeFlow reference demonstrates the scope and revision checks. Its separate SQLite search uses a different ranking algorithm from the local Markdown lookup. [Public recall and isolation test](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73) · [Public lexical role filter](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L111-L140)

The project report tool answers a third kind of request. It resolves a project name or alias, checks the room's access, then looks for the supplied phrase in a bounded set of reports for that project. If you know an exact phrase from a report, that is a more direct lookup. For a handoff, ask for the saved revision. For an unfamiliar term across the indexed Markdown collection, inspect the keyword suggestions and verify their sources.

<figure class="kunling-figure" id="project-preference-and-room-scope">
<div class="diagram-scroll-frame"><img src="figures/weflow-project-preference-and-room-scope.svg" alt="For the same release-window query, a project preference leaves both example passages in the ranking, where Training scores 6 and Packaging 4. Restricting the lookup to the Packaging room excludes Training and leaves Packaging as the eligible match." loading="lazy" decoding="async"></div>
<figcaption><strong>Where the two lookups differ.</strong> The top lane ranks the invented passages with Packaging as a preference. The bottom lane starts with the room’s allowed sources. <a href="figures/weflow-project-preference-and-room-scope.svg">Full-size SVG</a> · <a href="figures/weflow-project-preference-and-room-scope.drawio">Editable Draw.io source</a></figcaption>
</figure>

## Compare the two policies on the same question

Open the [search comparison](browser-rag/systems-lab.html#sl-context-scope). Set **Project preference** and **Allowed room** to **Packaging**, enter **release window**, and choose **Compare searches**. The two columns show ranking with a preference over all sample records and a simulated restriction to the room's records. The real local tool matches the hint against paths. The exercise uses exact project labels.

| Invented passage | Keyword matches | Project preference | Packaging room scope |
| --- | --- | --- | --- |
| P1 · The release window moved to Thursday. Approval is pending. | Two prose matches | `(1 + 1) × 2 = 4` | Eligible |
| P2 · The rollback owner will review the migration. | Zero matches | No result | No result |
| T1 · Heading “Release window.” Tuesday is reserved for onboarding. | Two heading matches | `(3 + 3) × 1 = 6` | Outside the room's allowed scope |

The preferred result is T1, then P1. When the room's scope determines eligibility, only P1 remains. Change only the preference to **Training**. T1's score rises to 12, and P1 still supplies the Packaging room's answer. P1 records that the window moved to Thursday and approval is pending. For a current release decision, check the applicable revision as well. A release completion claim requires its own execution receipt. [Follow a handoff across revisions](blog-weflow-07-context-in-a-real-workflow.html)

## Try a question whose only match is in another room

Keep the room on Packaging and search **onboarding**. The Training note is the only text match. Predict what each lookup will return before running it. What could the bot say if asked whether the Packaging team has scheduled onboarding?

<details>
<summary>Check your reasoning</summary>
<p>The preference lookup finds T1. The scoped lookup finds no eligible passage. The bot can report that it found no supporting record in the Packaging room and ask for the relevant project source. That result is about the documents available to this request. The Training note does not establish a Packaging schedule.</p>
</details>

[Compare with version-specific evidence in the Zebra support project](blog-zebra-03-rank-the-right-faq.html)
