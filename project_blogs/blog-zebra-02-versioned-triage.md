---
title: "Zebra TechDocs: Which Edition Answers the Ticket?"
category: "Evaluation & Systems"
domain: "versioned-documentation-triage"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Zebra TechDocs
  - DataWedge
  - Versioned evidence
  - Documentation triage
---

# Which edition answers the ticket?

A developer asks how to enable Free-Form OCR from code, citing DataWedge 11.2 **Set Config** alongside `latest` **Switch Data Capture**. Answering from the first search hit conflates two software editions and two distinct APIs. Pin both the operation and the installed build before replying or editing a guide.

## Compare the same field across editions

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Naive: edition-blind reply</p>
<p>Treats a missing 11.2 row as a universal bug and mixes profile config with runtime capture switching.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Verified: edition-pinned triage</p>
<p>Compares identical tables across editions, splits <code>Set Config</code> (profile) from <code>Switch Data Capture</code> (runtime until profile switch), and asks the installed build.</p>
</div>
</div>

| Source | What it establishes |
|---|---|
| Archived post | Needs programmatic OCR text; cites 11.2 but omits installed build |
| DataWedge 11.2 `Set Config` | `selected_workflow_name` lists `free_form_capture`; omits `free_form_ocr` |
| DataWedge 15.0 `Set Config` | Lists `free_form_capture` and `free_form_ocr` separately; Workflow Input defines OCR |

The missing row proves only that the **11.2 page** omits it—not whether a specific 11.2 build lacks runtime support.

## Applied in Zebra versioned triage

In our Zebra workflow, support requests the target DataWedge build (giving 15.0 behavior conditionally), while the writer logs operation, field, and edition for engineering to pick an 11.2 fix or compatibility link.

*Scope & attribution:* Applies the Forge × Zebra triage model to one archived thread; runtime behavior on a given build still requires release-specific confirmation. [Thread](https://github.com/1235357/zebra-public-site-archive/blob/8b089e413172c3c60d4cd3fdd84922f3c07242f8/Zebra_Forum_Backup_2026-10-26/offline-structured-forum-20261027-v3/pages/6567dc8a6927a17ef7fe6efb.html) · [11.2 table](https://techdocs.zebra.com/datawedge/11-2/guide/api/setconfig/#workflowinputparameters) · [15.0 table](https://techdocs.zebra.com/datawedge/15-0/guide/api/setconfig/#workflowinputparameters) · [Workflow Input](https://techdocs.zebra.com/datawedge/15-0/guide/input/workflow/) · [Switch Data Capture](https://techdocs.zebra.com/datawedge/15-0/guide/api/switchdatacapture/) · [Zebra audit](blog-zebra-techdocs.html)

## Check yourself {#quick-self-check}

An integrator on confirmed DataWedge `15.0.68` cannot find **Auto-capture Mode** for Free-Form OCR, despite seeing it in the 15.0 table. Which source resolves this before changing the guide? [Release notes](https://techdocs.zebra.com/datawedge/15-0/guide/about/)

<details>
<summary>Check yourself</summary>
<p>Check the patch release notes: Auto-capture Mode ships in <code>15.0.69</code>, one patch newer. Point the customer to the upgrade path and consider adding a minimum-build note on the shared 15.0 table. <a href="https://techdocs.zebra.com/datawedge/15-0/guide/about/#newindatawedge15069">15.0.69 notes</a></p>
</details>
