---
title: "A project hint cannot grant access to another room"
category: "Agents & MCP"
domain: "project-preference-and-conversation-scope"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Grass
  - Keyword ranking
  - Scoped recall
---

# A Project Hint Cannot Grant Access to Another Room

“Can we ship on Tuesday?” Imagine testing a search tool with a sample Packaging chat. You type `release window`. Its handoff says Thursday. The first result comes from Training, a room you can’t access. How did it get into the results?

The search tool gives Packaging twice the usual points. But it still lets every room compete. Try scoring these two matches.

## Soft Preference Boost vs. Hard Scope Filter

- **Training** has both words in a heading. Each earns three points, for a total of six.
- **Packaging** has both words in a paragraph. Each earns one point. Double the two points and you get four.

What if you quadruple the bonus? Packaging wins, but Training still appears below it. To keep that document out of the results, check which rooms the reader can access before scoring any matches.

<figure class="kunling-figure" id="project-preference-and-room-scope">
<div class="diagram-scroll-frame"><img src="figures/weflow-project-preference-and-room-scope.svg" alt="For the same release-window query, a project preference leaves both example passages in the ranking, where Training scores 6 and Packaging 4. Restricting the lookup to the Packaging room excludes Training and leaves Packaging as the eligible match." loading="eager" decoding="async"></div>
<figcaption>Follow the Training document through both searches. Where does it drop out? <a href="figures/weflow-project-preference-and-room-scope.svg">SVG →</a> · <a href="figures/weflow-project-preference-and-room-scope.drawio">Draw.io →</a></figcaption>
</figure>

## Why did the other Packaging message disappear?

Here are the three sample passages with the original 2× bonus. P2 belongs to Packaging. Why doesn’t it appear in either result?

| Passage | Matches | Packaging Boost (`2×`) | Hard Packaging Scope |
| --- | --- | --- | --- |
| **T1** (Training heading) | 2 heading | `(3 + 3) × 1 = 6` (**#1**) | **Excluded** |
| **P1** (Packaging prose: *Thursday*) | 2 prose | `(1 + 1) × 2 = 4` (#2) | **Eligible (#1)** |
| **P2** (Packaging prose: *rollback*) | 0 | No hit | No hit |

## How WeFlow checks access to a room {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow and PowerContext. Their chat search checks room access first. A separate tool for searching local Markdown files gives extra points to matching project paths.

I built the test harness and the three sample passages. In [Systems Lab](browser-rag/systems-lab.html#sl-context-scope), leave **Project preference** and **Allowed room** on Packaging. Change **Ranking bonus** to 4× and click **Compare searches**. Packaging now leads 8 to 6. Look at the second row. Anyone who can see that list can still read the Training message.

Now search for `rollback`. Why does P2 appear in both lists this time? The room was right all along. The first query had no words in common with P2.

Once the assistant finds the right handoff, [how does it pick the right chat window](blog-weflow-10-window-identity.html)? You can also trace [a handoff between rooms](blog-weflow-07-context-in-a-real-workflow.html) or try [the same problem with Zebra documentation](blog-zebra-03-rank-the-right-faq.html).

- Overview and tests: [WeFlow-Harness brief](projects/weflow-harness.html), PowerContext scope tests in [`test_v600_power_context.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73), and SQL domain filters in [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L111-L140).

## What if the keyword only exists in another room? {#quick-unseen-self-check}

Keep the active room set to Packaging and search `onboarding`, which appears only in Training passage `T1`. What does each mode return?

<details>
<summary>Check yourself</summary>
<p>Soft preference returns <code>T1</code>; hard room scoping returns zero hits. The assistant must report that no Packaging record supports the question instead of borrowing Training's schedule.</p>
</details>

## Would you ship a change that puts Thursday first?

With the larger bonus, Thursday comes first. To decide whether the fix works, look beyond the first answer.

Here is a small regression test you can repeat with the three sample passages. Record every returned ID before and after the change. Keep the reader in Packaging throughout.

| Search | Preference alone at 2x | Expected with Packaging access only |
| --- | --- | --- |
| `release window` | T1, P1 | P1 |
| `onboarding` | T1 | No matches |
| `rollback` | P2 | P2 |

The last row catches a tempting shortcut. Returning an empty list for every query hides T1, but it also hides the rollback note that the reader needs. Check both what disappeared and what stayed.
