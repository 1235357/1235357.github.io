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

# A Project Hint Cannot Grant Access to Another Room

Ask in the Packaging room: "Can the release window go out Tuesday?" A Training note puts "Release window" in a heading, while Packaging's handoff mentions it in body prose.

Even with a `2×` boost for Packaging paths, a soft preference still lets Training win. **A ranking boost reorders the index; an access scope removes foreign documents before scoring begins.**

## Soft Preference Boost vs. Hard Scope Filter

- **Preference lookup**: Scores every indexed paragraph (`3 pts` per heading token, `1 pt` per prose token) and doubles matching project paths (`×2`), leaving foreign documents eligible to outrank the target.
- **Room-scoped recall**: Applies the conversation's allowed scope set *first*, excluding every foreign note before ranking runs.

<figure class="kunling-figure" id="project-preference-and-room-scope">
<div class="diagram-scroll-frame"><img src="figures/weflow-project-preference-and-room-scope.svg" alt="For the same release-window query, a project preference leaves both example passages in the ranking, where Training scores 6 and Packaging 4. Restricting the lookup to the Packaging room excludes Training and leaves Packaging as the eligible match." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Boost vs. boundary.</strong> Top: a 2× Packaging boost still ranks Training #1 (6 vs. 4). Bottom: hard room scoping drops Training outright, leaving only Packaging's handoff. <a href="figures/weflow-project-preference-and-room-scope.svg">SVG →</a> · <a href="figures/weflow-project-preference-and-room-scope.drawio">Draw.io →</a></figcaption>
</figure>

## Worked Numeric Trace (`query = "release window"`)

| Passage | Matches | Packaging Boost (`2×`) | Hard Packaging Scope |
| --- | --- | --- | --- |
| **T1** (Training heading) | 2 heading | `(3 + 3) × 1 = 6` (**#1**) | **Excluded** |
| **P1** (Packaging prose: *Thursday*) | 2 prose | `(1 + 1) × 2 = 4` (#2) | **Eligible (#1)** |
| **P2** (Packaging prose: *rollback*) | 0 | No hit | No hit |

## How WeFlow checks access to a room {#applied-in-my-project-weflow-harness}

In [WeFlow-Harness](projects/weflow-harness.html) and Grass–Forge, local Markdown search uses path boosts while PowerContext enforces hard room scopes ([`test_v600_power_context.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73), [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L111-L140)). Compare both modes live in [Systems Lab](browser-rag/systems-lab.html#sl-context-scope); see [Ch 07](blog-weflow-07-context-in-a-real-workflow.html) and [Zebra Ch 03](blog-zebra-03-rank-the-right-faq.html).

Core WeFlow/PowerContext design by Yingda Yu and contributors; `T1/P1/P2` are synthetic passages illustrating preference weights vs. hard scope filters offline.

## Check yourself {#quick-unseen-self-check}

**Scenario:** Keep the room on Packaging and search `onboarding`, which appears only in Training passage `T1`. What does each mode return?

<details>
<summary>Check yourself</summary>
<p>Soft preference returns <code>T1</code>; hard room scoping returns zero hits. The assistant must report no supporting Packaging record instead of borrowing Training's schedule.</p>
</details>
