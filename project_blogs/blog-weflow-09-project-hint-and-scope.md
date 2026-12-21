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

You are in the Packaging chat room and ask, "Can the release window go out Tuesday?" In the shared search index, a Training document puts the words "Release window" in a bold heading, while Packaging's own handoff mentions "release window" only inside a regular paragraph.

Even if your search engine doubles the score (`2×`) for Packaging file paths, the Training heading can still outscore Packaging's paragraph (`6` to `4`). **A ranking boost only reorders the index; an access scope removes outside rooms before scoring even begins.**

## Soft Preference Boost vs. Hard Scope Filter

- **Preference lookup**: Scores every indexed paragraph (`3 pts` per heading match, `1 pt` per body match) and doubles paths belonging to the hinted project (`×2`), leaving outside documents in the race to take #1.
- **Room-scoped recall**: Applies the chat room's allowed scope set *first*, dropping every outside note before any ranking math runs.

The diagram below compares both modes on the same `"release window"` query: across the top, a `2×` preference leaves both passages eligible and Training still wins (`6` vs. `4`); across the bottom, locking lookup to the Packaging room excludes Training outright so Packaging's handoff takes #1.

<figure class="kunling-figure" id="project-preference-and-room-scope">
<div class="diagram-scroll-frame"><img src="figures/weflow-project-preference-and-room-scope.svg" alt="For the same release-window query, a project preference leaves both example passages in the ranking, where Training scores 6 and Packaging 4. Restricting the lookup to the Packaging room excludes Training and leaves Packaging as the eligible match." loading="eager" decoding="async"></div>
<figcaption>Preference boost versus hard room scope on the same query: a 2× Packaging boost still ranks Training first (6 vs. 4) on top, while hard room scoping drops Training before ranking on the bottom. <a href="figures/weflow-project-preference-and-room-scope.svg">SVG →</a> · <a href="figures/weflow-project-preference-and-room-scope.drawio">Draw.io →</a></figcaption>
</figure>

## Worked Numeric Trace (`query = "release window"`)

Check the arithmetic by hand across three synthetic passages (`T1`, `P1`, and `P2`):

| Passage | Matches | Packaging Boost (`2×`) | Hard Packaging Scope |
| --- | --- | --- | --- |
| **T1** (Training heading) | 2 heading | `(3 + 3) × 1 = 6` (**#1**) | **Excluded** |
| **P1** (Packaging prose: *Thursday*) | 2 prose | `(1 + 1) × 2 = 4` (#2) | **Eligible (#1)** |
| **P2** (Packaging prose: *rollback*) | 0 | No hit | No hit |

## How WeFlow checks access to a room {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow and PowerContext, where hard room scopes sit ahead of ranking while local Markdown helpers use path boosts for convenience. I built the verification harness, synthetic passage fixtures (`T1/P1/P2`), and interactive scope comparison so readers can test the difference live in the [Systems Lab](browser-rag/systems-lab.html#sl-context-scope).

The `T1/P1/P2` passages above are synthetic examples illustrating preference weights versus hard scope filters offline. See [Chapter 7](blog-weflow-07-context-in-a-real-workflow.html) for how rooms hand off versioned artifacts, [Chapter 10](blog-weflow-10-window-identity.html) for verifying which chat window is open on Windows, or [Zebra Chapter 3](blog-zebra-03-rank-the-right-faq.html) for another ranking-versus-scope example.

- Overview and tests: [WeFlow-Harness brief](projects/weflow-harness.html), PowerContext scope tests in [`test_v600_power_context.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v600_power_context.py#L29-L73), and SQL domain filters in [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L111-L140).

## What if the keyword only exists in another room? {#quick-unseen-self-check}

Keep the active room set to Packaging and search `onboarding`, which appears only in Training passage `T1`. What does each mode return?

<details>
<summary>Check yourself</summary>
<p>Soft preference returns <code>T1</code>; hard room scoping returns zero hits. The assistant must report that no Packaging record supports the question instead of borrowing Training's schedule.</p>
</details>
