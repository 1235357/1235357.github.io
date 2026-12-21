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

You have two chats called “Support.” Close the first one and reopen it. Your assistant still remembers window 101, but Windows has given that number to the other chat. Where will the next reply go?

Windows calls that number a window handle (`HWND`). `IsWindow(hwnd)` proves only that *some* window currently owns that handle ([Microsoft docs](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-iswindow)). Checking the title won’t help either. Both windows say “Support.”

## Which window should get the reply? {#handle-hint-independent-uia-verification}

Grass uses the old handle to decide where to look first. To decide whether to act, it also checks an identifier supplied by the chat app through Windows UI Automation (UIA).

- When you open the chat, Grass saves its window handle, window class and `AutomationId`.
- Before using that window again, Grass checks the class and ID. If either changed, it stops the process controlling the old window.
- Grass looks for the saved ID among the open chat windows. The new process checks the ID again before acting ([how AutomationId works](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/use-the-automationid-property)). If the chat is missing, the reply waits.

<figure class="kunling-figure" id="chat-window-rediscovery">
<div class="diagram-scroll-frame"><img src="figures/grass-chat-window-rediscovery.svg" alt="The saved conversation matches identifier A. The old handle 101 and the same-title candidate 102 now both report B. Reopened window 103 reports A and is selected after validation. If no window matches A, the action stops." loading="eager" decoding="async"></div>
<figcaption>Start at window 101 and follow the ID check. Which window can still receive the reply? <a href="figures/grass-chat-window-rediscovery.svg">SVG →</a> · <a href="figures/grass-chat-window-rediscovery.drawio">Draw.io →</a></figcaption>
</figure>

## Why window 103 wins {#three-window-recovery-table-bound_id-a}

Grass saved A when you opened the first chat. Look down the ID column. Window 101 has the number you remember, and 102 has the title you remember. Only 103 still identifies itself as A.

| Window | Handle | Title | `AutomationId` | Adapter Decision |
| --- | :---: | --- | :---: | --- |
| Recycled slot | `101` | Matches | `B` | Stop the worker for 101 |
| Title decoy | `102` | Matches | `B` | Ignore |
| Reopened target | `103` | Renamed | `A` | Check A again, then use 103 |

## How Grass finds the reopened chat {#applied-in-my-project-grass-desktop-adapter}

In the December 11 fix, we stopped the old worker as soon as its window belonged to another chat. We tested what happens when Windows reuses a number and when the original chat never comes back.

Finding the right window is only half the job. [Chapter 9](blog-weflow-09-project-hint-and-scope.html) explains which messages the assistant may read. Try changing permissions in [WeFlow-Harness](projects/weflow-harness.html).

We tested this with simulated windows. Before using the same approach in another app, reopen a chat and check whether its `AutomationId` stays the same and differs from the other chat’s ID. If either check fails, the adapter needs another way to identify the conversation.

## What if the original chat never reopens? {#quick-unseen-self-check}

Close window `103`. Both remaining windows say “Support” and both report ID `B`. Grass is looking for `A`. Should it send the reply to 101, try 102, or wait?

<details>
<summary>Check yourself</summary>
<p>Wait. Grass can’t find A, so it reads no messages and sends nothing. Reopen the original chat or have an operator verify the target and reconnect it.</p>
</details>
