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

A developer building a Zebra handheld application wanted to enable Free-Form OCR from code. The forum post linked to the DataWedge 11.2 guide for Set Config and to the `latest` guide for Switch Data Capture. One reply pointed to an image capture example. The developer then clarified that the application needed recognized text and asked about the separate OCR setting. The documents looked related, but each one needed to be checked against the operation and version in the request. [Archived forum conversation](https://github.com/1235357/zebra-public-site-archive/blob/8b089e413172c3c60d4cd3fdd84922f3c07242f8/Zebra_Forum_Backup_2026-10-26/offline-structured-forum-20261027-v3/pages/6567dc8a6927a17ef7fe6efb.html)

## Compare the same field in two editions

Set Config changes a DataWedge profile. Switch Data Capture changes the capture input at runtime, with the change in effect until DataWedge switches profiles. Start with the Set Config field below. When investigating the switch command, read its own contract and examples for the target version. [Set Config](https://techdocs.zebra.com/datawedge/15-0/guide/api/setconfig/) · [Switch Data Capture](https://techdocs.zebra.com/datawedge/15-0/guide/api/switchdatacapture/)

| Evidence | What it establishes |
| --- | --- |
| Archived opening post | The application needs programmatic text recognition. The post cites the 11.2 guide and leaves the target installed build unspecified. |
| DataWedge 11.2, Set Config, Workflow Input Parameters | The `selected_workflow_name` list includes `free_form_capture`. A separate example uses that value for Free-Form Image Capture. The list has no `free_form_ocr` entry. |
| DataWedge 15.0, same operation and table | The list includes `free_form_capture` and `free_form_ocr` as distinct values. The Workflow Input guide describes Free-Form OCR as extracting text from an image. |

Keep the missing row tied to the 11.2 **document**. The newer table shows that the 15.0 document describes the requested setting. Establishing whether it works on a particular build or device requires version-specific support evidence. A forum reply reports that the documentation was updated, but gives no installed build from the original developer. [11.2 Set Config table](https://techdocs.zebra.com/datawedge/11-2/guide/api/setconfig/#workflowinputparameters) · [15.0 Set Config table](https://techdocs.zebra.com/datawedge/15-0/guide/api/setconfig/#workflowinputparameters) · [15.0 Workflow Input](https://techdocs.zebra.com/datawedge/15-0/guide/input/workflow/)

## Choose who needs to do what next

For support, ask which DataWedge build the application will target. If the customer has several device configurations under consideration, give the documented 15.0 behavior as a conditional answer. The 15.0 Set Config table can explain what its profile setting means, while the separate question about switching still needs the matching command evidence.

For the writer, record the action, field, edition and observation so engineering can check the supported contract. If engineering confirms the target 11.2 build accepts the OCR setting, the missing row is a candidate correction in that edition. If support starts in a later build, a release note or compatibility link would help readers choose the right guide. This applies the same decision process to an archived ticket that names two different source editions. [Zebra project audit](blog-zebra-techdocs.html)

## Try a patch-level decision

An integrator has confirmed DataWedge `15.0.68`. They ask why a setting in the 15.0 Set Config table, **Auto-capture Mode** for Free-Form OCR, is unavailable. They give you a device and exact build. Which source resolves the timing, and what should support say before changing the guide? [DataWedge 15.0 release notes](https://techdocs.zebra.com/datawedge/15-0/guide/about/)

<details>
<summary>Check your reasoning</summary>
<p>Read the patch-specific release notes. Zebra lists this Auto-capture Mode under <code>15.0.69</code>, one patch after the integrator's reported build. Tell the integrator where the documented introduction sits and check supported upgrade options for their device. A writer can consider a minimum-build note next to the entry if readers are relying on the shared 15.0 table. A device check would be a separate way to confirm behavior. <a href="https://techdocs.zebra.com/datawedge/15-0/guide/about/#newindatawedge15069">DataWedge 15.0.69 release notes</a></p>
</details>
