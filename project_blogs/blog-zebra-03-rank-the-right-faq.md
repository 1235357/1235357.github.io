---
title: "Zebra TechDocs — Why did the right FAQ rank lower?"
category: "Evaluation & Systems"
domain: "lexical-ranking-and-development-evaluation"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Zebra TechDocs
  - DataWedge
  - Lexical retrieval
  - Relevance evaluation
---

# Why did the right FAQ rank lower?

“My DataWedge Intent API call fails just after a reboot. What should I check?”

Read that question again without “just after.” You still know which API the developer called. You’ve lost a clue about when to reproduce the failure.

That clue matters in a search experiment from our Zebra documentation practicum. I compared three saved runs on the same 15 entries from the [DataWedge 15.0 FAQ](https://techdocs.zebra.com/datawedge/15-0/guide/faq/). Each run kept the first three results for each question. I wanted to know which developer would have to scroll past an unrelated answer.

## One developer gained a result and another lost first place

A 1 means the expected FAQ came first. A 2 means the developer had to skip one result. Follow the last two questions across the first two columns before looking at the totals.

| Development query | v0 (pooled) | v1 (stop words) | v2 (field-weighted) |
|---|:-:|:-:|:-:|
| Scans reach DWDemo but miss app | 1 | 1 | 1 |
| Can DataWedge capture NFC data? | >3 | 1 | 1 |
| Intent API call fails just after reboot | 1 | 2 | 1 |
| **Correct first result** | **2/3** | **2/3** | **3/3** |
| **Mean reciprocal rank at 3** | **0.67** | **0.83** | **1.00** |

The first [saved search](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v0.json) returned three entries for the question about reading Near Field Communication (NFC) tags. All three missed the expected page. We don’t know its exact rank beyond that cutoff.

With [common words filtered out](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v1.json), the NFC answer moved to first place. The reboot answer slipped to second behind a page about multithreaded calls. Filtering removed timing words along with filler. To isolate their effect, I would rerun the same question with just those words restored.

The last row gives a first result one point, a second result half a point and a third result one third. A miss earns zero. The first run scored (1 + 0 + 1) / 3. The second scored (1 + 1 + 0.5) / 3. The average improved even as one developer’s search got worse.

## What should the support screen say?

Imagine a support tool built around this search. Try the three inputs below. Only the last one resembles the recorded NFC miss. The other two are invented to test the wording.

```python
def message(results):
    if results is None:  # the request timed out in this exercise
        return "Search timed out. Try again."
    if not results:
        return "No matches. Try a different term."
    return f"Found {len(results)} entries. Check their titles."

for result in (None, [], ["A", "B", "C"]):
    print(message(result))
```

The screen can count entries. Only the evaluation has an answer key. If the three titles all miss the mark, the developer needs a way to report that, even though the request succeeded.

## Why a short heading can beat a long answer

The third version scores the question heading and answer body separately. Count a word once in each field, even if the writer repeats it six times. Give a rare word more weight than a word found on almost every page. That weight is called inverse document frequency (IDF).

For each field, add the weights of the matching words and divide by the square root of the number of distinct words in that field. Double the heading score. In the formula, H stands for heading and B for body.

<div class="math-formula"><code>Score(q, d) = 2 × (Σ IDF(t ∈ q∩H) / √|H|) + (Σ IDF(t ∈ q∩B) / √|B|)</code></div>

Here is the scoring step for one entry. Try it with the two pages in the exercise below.

```python
import math

def score_faq(q_terms: set[str], heading: set[str], body: set[str], idf: dict[str, float]) -> float:
    h_part = sum(idf[t] for t in q_terms & heading) / math.sqrt(len(heading)) if heading else 0.0
    b_part = sum(idf[t] for t in q_terms & body) / math.sqrt(len(body)) if body else 0.0
    return 2.0 * h_part + b_part

q = {"badge", "offline", "rollback"}
weights = {word: 1.0 for word in q}
a = score_faq(q, set(), q | {"guide"}, weights)
b = score_faq(q, {"badge", "offline", "setup", "guide"},
              {"rollback"} | set("abcdefgh"), weights)
print(round(a, 2), round(b, 2))  # 1.5 2.33
```

## What changed in the Zebra FAQ prototype {#applied-in-the-zebra-faq-prototype}

The [third run](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/comparison_v2.json) put the expected page first for all three questions. The [Python implementation](https://github.com/1235357/zebra-techdocs-practicum/blob/bfcec5aa9b2dc27630e3fc6a0ee4fca1c42a05fe/prototype/retrieval/retrieve_v2.py#L17-L29) changed three things together. It split the fields, adjusted for length and stopped counting repeated words. The result leaves open which change helped most.

I would test that next by changing one rule at a time, then trying questions we never used for tuning. These runs measured FAQ ranking. They did not generate answers or run commands on a scanner.

[Check the documentation version first](blog-zebra-02-versioned-triage.html) or [follow an answer back to its source](blog-cs496-02-audit-the-receipt.html).

## Which page wins the score—and can you cite it for firmware 9.2? {#quick-self-check}

With equal IDF weights (`1.0`) on `badge`, `offline`, and `rollback`: Page A matches 0 heading terms and 3 in a 4-term body; Page B matches 2 in a 4-term heading and 1 in a 9-term body (written for firmware 8.4, while the device runs 9.2). Which page ranks first, and what evidence is still missing?

<details>
<summary>Check yourself</summary>
<p>Page A scores <code>3/√4 = 1.50</code> versus Page B's <code>2 × (2/√4) + 1/√9 ≈ 2.33</code>, so Page B ranks first. Because Page B covers firmware 8.4, you still need a 9.2 guide or compatibility note before answering the user.</p>
</details>
