---
title: "Can an assistant recover the same chat after the window closes?"
category: "Agents & MCP"
domain: "desktop-conversation-identity"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Grass
  - Windows UI Automation
  - Conversation binding
  - Recovery
---

# Can an Assistant Recover the Same Chat After the Window Closes?

An assistant binds to a pop-out chat window, the operator closes and reopens it, and Windows gives the reopened chat a new `HWND` while recycling the old handle to a different chat with the same title.

In Win32, `IsWindow(hwnd)` proves only that *some* window currently owns that handle ([Microsoft docs](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-iswindow)). Routing by cached handle or visible title silently sends replies into the wrong conversation.

## Handle Hint + Independent UIA Verification

Treat cached handles as **hints**, never identity:

- **Bind**: Save both `HWND` and the pop-out's UI Automation `AutomationId` within its window class ([Microsoft docs](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/use-the-automationid-property)).
- **Verify**: Check class and `AutomationId` before reusing a worker.
- **Rediscover or stop**: On mismatch, retire the stale worker, scan pop-outs for the saved `AutomationId`, and re-verify inside the worker; fail closed if absent.

<figure class="kunling-figure" id="chat-window-rediscovery">
<div class="diagram-scroll-frame"><img src="figures/grass-chat-window-rediscovery.svg" alt="The saved conversation matches identifier A. The old handle 101 and the same-title candidate 102 now both report B. Reopened window 103 reports A and is selected after validation. If no window matches A, the action stops." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Identity survives handle reuse.</strong> Binding expects <code>A</code>: recycled <code>101</code> and same-title <code>102</code> report <code>B</code> and are rejected; reopened <code>103</code> verifies as <code>A</code> and takes over. <a href="figures/grass-chat-window-rediscovery.svg">SVG →</a> · <a href="figures/grass-chat-window-rediscovery.drawio">Draw.io →</a></figcaption>
</figure>

## Three-Window Recovery Table (`bound_id = "A"`)

| Window | Handle | Title | `AutomationId` | Adapter Decision |
| --- | :---: | --- | :---: | --- |
| Recycled slot | `101` | Matches | `B` | Evict cache & retire stale worker |
| Title decoy | `102` | Matches | `B` | Ignore |
| Reopened target | `103` | Renamed | `A` | Rebind & route here |

## Applied in My Project: Grass Desktop Adapter

Our December 11 Grass Windows adapter patch enforced this verify-then-rediscover flow with regression fixtures covering handle recycling, missing targets, and stale-worker retirement; pair window identity with [Ch 09 room scoping](blog-weflow-09-project-hint-and-scope.html) and [WeFlow-Harness](projects/weflow-harness.html).

**Scope & Attribution:** Adapter logic and fake-window tests from our Grass integration; `AutomationId` stability depends on the host desktop app, and live delivery still requires observing the real session.

## Quick Unseen Self-Check

**Scenario:** Remove window `103` while keeping `bound_id = "A"`. `IsWindow(101)` is true and both `101` and `102` match the title. Which window should run?

<details>
<summary>Check yourself</summary>
<p>Neither—fail closed with zero reads or writes. Both report <code>B</code>; wait for window <code>A</code> or have an operator verify and rebind manually.</p>
</details>
