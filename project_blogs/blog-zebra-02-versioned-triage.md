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

A developer wants to turn on Free-Form Optical Character Recognition (OCR) from application code and pastes two documentation links into one ticket: DataWedge 11.2 **Set Config** and `latest` **Switch Data Capture**. If you answer from whichever search result opens first, you mix two different software editions and two different programming interfaces (APIs)—one that writes a saved profile and one that swaps capture mode at runtime.

Pin both the exact operation and the device's installed software build before writing a reply or requesting a documentation edit.

## Compare the same field across editions

Skipping edition alignment makes a missing row look like a broken product when the caller may simply be reading an older manual:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Edition-blind reply</p>
<p>Treats a missing 11.2 row as a universal bug and mixes profile config with runtime capture switching.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Edition-pinned triage</p>
<p>Compares identical tables across editions, splits <code>Set Config</code> (profile) from <code>Switch Data Capture</code> (runtime until profile switch), and asks the installed build.</p>
</div>
</div>

Check the same parameter table side by side across the [archived developer thread](https://github.com/1235357/zebra-public-site-archive/blob/8b089e413172c3c60d4cd3fdd84922f3c07242f8/Zebra_Forum_Backup_2026-10-26/offline-structured-forum-20261027-v3/pages/6567dc8a6927a17ef7fe6efb.html), the [DataWedge 11.2 Set Config table](https://techdocs.zebra.com/datawedge/11-2/guide/api/setconfig/#workflowinputparameters), and the [DataWedge 15.0 Set Config table](https://techdocs.zebra.com/datawedge/15-0/guide/api/setconfig/#workflowinputparameters):

| Source | What it establishes |
|---|---|
| Archived post | Needs programmatic OCR text; cites 11.2 but omits installed build |
| DataWedge 11.2 `Set Config` | `selected_workflow_name` lists `free_form_capture`; omits `free_form_ocr` |
| DataWedge 15.0 `Set Config` | Lists `free_form_capture` and `free_form_ocr` separately; [Workflow Input](https://techdocs.zebra.com/datawedge/15-0/guide/input/workflow/) defines OCR |

The missing row proves only that the **11.2 page** omits `free_form_ocr`—not whether a specific 11.2 build lacks runtime support. Likewise, [Switch Data Capture](https://techdocs.zebra.com/datawedge/15-0/guide/api/switchdatacapture/) changes active capture only until the next profile switch, whereas `Set Config` updates the profile itself.

You can encode that triage rule in a 5-line decision check before drafting any reply:

```python
def triage_ticket(installed_build: str | None, doc_has_field: bool) -> str:
    if not installed_build:
        return "ask_installed_build; offer_15_0_behavior_conditionally"
    return "answer_from_pinned_edition" if doc_has_field else "log_operation_field_edition_for_engineering"
```

## How our Zebra workflow handles missing rows {#applied-in-zebra-versioned-triage}

This case applies the team [Forge × Zebra two-track audit](blog-zebra-techdocs.html) to one archived thread. Support asks for the target DataWedge build first (sharing 15.0 syntax conditionally rather than assuming it applies to 11.2), while the writer logs the exact operation, field name, and edition so engineering can decide between updating 11.2 or adding a compatibility note. Confirming actual runtime behavior on a given build still requires release-specific verification.

## What if a feature is in the 15.0 table but missing on 15.0.68? {#quick-self-check}

An integrator on confirmed DataWedge `15.0.68` cannot find **Auto-capture Mode** for Free-Form OCR, even though it appears in the 15.0 parameter table. Which official source resolves the discrepancy before you edit the guide? See the [DataWedge 15.0 release notes](https://techdocs.zebra.com/datawedge/15-0/guide/about/).

<details>
<summary>Check yourself</summary>
<p>Check the patch release notes: Auto-capture Mode ships in <code>15.0.69</code>, one patch newer. Point the customer to the upgrade path and consider adding a minimum-build note on the shared 15.0 table. See the <a href="https://techdocs.zebra.com/datawedge/15-0/guide/about/#newindatawedge15069">15.0.69 release notes</a>.</p>
</details>
