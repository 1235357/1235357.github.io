---
title: "Zebra TechDocs: Which Edition Answers the Ticket?"
category: "Evaluation & Systems"
domain: "versioned-documentation-triage"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Zebra TechDocs
  - DataWedge
  - Versioned evidence
  - Documentation triage
---

# Which edition answers the ticket?

A developer wants an app to read text through a Zebra scanner. The DataWedge 11.2 guide lists `free_form_capture`. Can the developer use that setting to get text back?

Open the 15.0 guide and a second name appears beside it, `free_form_ocr`. OCR stands for optical character recognition, the step that turns an image of words into text. The two names are easy to confuse. How would you decide which instructions to send?

I’d ask two questions first. Which DataWedge build is installed on the device? Should the scanner remember the setting when the user switches profiles? A profile stores the scanner settings for an app.

## Compare the same field across editions

Imagine replying to the developer before you know the build. Which of these replies gives them a useful next step?

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">A shortcut</p>
<p>“The 11.2 table leaves out OCR. Try Switch Data Capture instead.”</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">A question that changes the answer</p>
<p>“Do you need the setting to stick? Switch Data Capture lasts until the next profile switch. For a saved setting, send me the build number so I can check Set Config.”</p>
</div>
</div>

Start with the [archived developer thread](https://github.com/1235357/zebra-public-site-archive/blob/8b089e413172c3c60d4cd3fdd84922f3c07242f8/Zebra_Forum_Backup_2026-10-26/offline-structured-forum-20261027-v3/pages/6567dc8a6927a17ef7fe6efb.html). Find the setting the developer needs. Then search for `selected_workflow_name` in the [DataWedge 11.2 Set Config table](https://techdocs.zebra.com/datawedge/11-2/guide/api/setconfig/#workflowinputparameters) and the [DataWedge 15.0 Set Config table](https://techdocs.zebra.com/datawedge/15-0/guide/api/setconfig/#workflowinputparameters):

| Source | What it establishes |
|---|---|
| Archived post | Needs programmatic OCR text; cites 11.2 but omits installed build |
| DataWedge 11.2 `Set Config` | `selected_workflow_name` lists `free_form_capture`; omits `free_form_ocr` |
| DataWedge 15.0 `Set Config` | Lists `free_form_capture` and `free_form_ocr` separately; [Workflow Input](https://techdocs.zebra.com/datawedge/15-0/guide/input/workflow/) defines OCR |

The 11.2 guide tells us what the writer listed. To find out what a particular scanner can do, we still need its build number. Even the right manual can cover several patches.

The second link in the ticket introduces another wrinkle. [Switch Data Capture](https://techdocs.zebra.com/datawedge/15-0/guide/api/switchdatacapture/) changes the active mode until the next profile switch. `Set Config` updates the saved profile. A temporary fix might work during a demo and disappear when the operator returns to the app.

## Try routing the ticket

Here’s a small exercise for a support queue. Assume the developer wants a saved setting. Look up the field in the matching edition, then check whether that particular build includes the feature.

```python
def triage_ticket(build, field_listed, build_confirmed):
    if not build:
        return "Ask for the installed build"
    if not field_listed:
        return "Ask engineering to check the missing field"
    if not build_confirmed:
        return "Check the patch release notes"
    return "Share the saved profile instructions"

print(triage_ticket(None, False, False))
print(triage_ticket("15.0.68", True, False))
```

The first call asks for the build. The second sends you to the release notes. Try changing only the last argument to `True`. What evidence would justify that change?

## How our Zebra workflow handles missing rows {#applied-in-zebra-versioned-triage}

In our [Forge × Zebra practicum](blog-zebra-techdocs.html), we separated the support reply from the documentation review. Here’s how I’d apply that distinction to this ticket.

**To the developer** — “Which DataWedge build does your device show? If you’re using 15.0, the Set Config table lists `free_form_ocr` separately from `free_form_capture`.”

**To the writer** — “In the 11.2 Set Config table, the `selected_workflow_name` list omits `free_form_ocr`. Can engineering confirm which build first supported it?” The answer determines whether to add a missing row or explain when the option became available.

## What if a feature is in the 15.0 table but missing on 15.0.68? {#quick-self-check}

An integrator on confirmed DataWedge `15.0.68` cannot find **Auto-capture Mode** for Free-Form OCR, even though it appears in the 15.0 parameter table. Which official source resolves the discrepancy before you edit the guide? See the [DataWedge 15.0 release notes](https://techdocs.zebra.com/datawedge/15-0/guide/about/).

<details>
<summary>Check yourself</summary>
<p>Check the patch release notes: Auto-capture Mode ships in <code>15.0.69</code>, one patch newer. Point the customer to the upgrade path and consider adding a minimum-build note on the shared 15.0 table. See the <a href="https://techdocs.zebra.com/datawedge/15-0/guide/about/#newindatawedge15069">15.0.69 release notes</a>.</p>
</details>
