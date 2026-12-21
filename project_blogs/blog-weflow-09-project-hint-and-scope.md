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

“Can we ship on Tuesday?” You search for `release window` and get two messages. Which one would you quote?

> **Training** — Release window. Tuesday is reserved for onboarding.

> **Packaging** — The release window moved to Thursday. Approval is pending.

You’re answering in Packaging, and the reader only has access to that room. In this example, the search made two mistakes easy to miss. It showed a message from a restricted room, and the word *Thursday* is much easier to spot than *pending*.

I used these short messages in a search exercise so I could change one thing at a time. First, what happens if I give the reader’s project extra points?

## Soft Preference Boost vs. Hard Scope Filter

- **Training** has both words in a heading. Each earns three points, for a total of six.
- **Packaging** has both words in a paragraph. Each earns one point. Double the two points and you get four.

What if you quadruple the bonus? Packaging wins, but Training still appears below it. To keep that document out of the results, check which rooms the reader can access before scoring any matches.

<figure class="kunling-figure" id="project-preference-and-room-scope">
<div class="diagram-scroll-frame"><img src="figures/weflow-project-preference-and-room-scope.svg" alt="For the same release-window query, a project preference leaves both example passages in the ranking, where Training scores 6 and Packaging 4. Restricting the lookup to the Packaging room excludes Training and leaves Packaging as the eligible match." loading="eager" decoding="async"></div>
<figcaption>Follow the Training document through both searches. Where does it drop out? <a href="figures/weflow-project-preference-and-room-scope.svg">SVG →</a> · <a href="figures/weflow-project-preference-and-room-scope.drawio">Draw.io →</a></figcaption>
</figure>

## Why did the other Packaging message disappear?

The third message, P2, says “The rollback owner will review the migration.” It belongs to Packaging, yet neither search returns it. Look at the words in the query again. Neither *release* nor *window* appears in P2. A reader can have permission to see a message even when a keyword search misses it.

| Passage | Matches | Packaging Boost (`2×`) | Hard Packaging Scope |
| --- | --- | --- | --- |
| **T1** (Training heading) | 2 heading | `(3 + 3) × 1 = 6` (**#1**) | **Excluded** |
| **P1** (Packaging prose: *Thursday*) | 2 prose | `(1 + 1) × 2 = 4` (#2) | **Eligible (#1)** |
| **P2** (Packaging prose: *rollback*) | 0 | No hit | No hit |

## How WeFlow checks access to a room {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow and PowerContext. Their chat search checks room access first. A separate tool for searching local Markdown files gives extra points to matching project paths.

I built the test harness and the three sample passages. In [Systems Lab](browser-rag/systems-lab.html#sl-context-scope), leave **Project preference** and **Allowed room** on Packaging. Change **Ranking bonus** to 4× and click **Compare searches**. Packaging now leads 8 to 6. Look at the second row. Anyone who can see that list can still read the Training message.

Now search for `rollback`. P2 should appear in both lists. Leave the allowed room alone and switch the project preference to Training. Search for `release window` again. The ranking changes, but the room filter still returns P1 alone.

## What if the keyword only exists in another room? {#quick-unseen-self-check}

Keep the active room set to Packaging and search `onboarding`, which appears only in Training passage `T1`. What does each mode return?

<details>
<summary>Check yourself</summary>
<p>The ranking still shows T1. The room filter returns nothing. A useful reply would be “I couldn’t find an onboarding date in Packaging.”</p>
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

## So can we ship?

Here’s the answer I’d send in Packaging.

> The release window moved to Thursday. We’re still waiting for approval. Who can confirm the go-ahead?

Try deleting “Approval is pending” from P1 on paper. The scores stay exactly the same. Now the message says nothing about approval, so I’d change the second sentence to “I don’t know whether it’s approved.” That one edit gives you a separate test for how the assistant reads the passage it retrieved.

Once the assistant finds the right handoff, [how does it pick the right chat window](blog-weflow-10-window-identity.html)? You can also trace [a handoff between rooms](blog-weflow-07-context-in-a-real-workflow.html) or try [the same problem with Zebra documentation](blog-zebra-03-rank-the-right-faq.html).

- Overview and tests: [WeFlow-Harness brief](projects/weflow-harness.html), PowerContext scope tests in [`test_v600_power_context.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73), and SQL domain filters in [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L111-L140).
