---
title: "Can an assistant recover the same chat after the window closes?"
category: "Agents & MCP"
domain: "desktop-conversation-identity"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Grass
  - Windows UI Automation
  - Conversation binding
  - Recovery
---

# Can an Assistant Recover the Same Chat After the Window Closes?

Imagine you have a reply ready for the packaging team. You step away, close the chat, then reopen it. The desktop assistant still has a window number saved, `101`. That window exists. Its title still says Support. Would you let the assistant paste the draft?

Here’s the catch. Another team also calls its chat Support. Windows reused `101` for their window while you were away. Even pasting an unsent draft would put the text in the wrong place.

Windows calls that number a window handle (`HWND`). [IsWindow](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-iswindow) answers a narrow question. Does a window with this handle exist right now? Try answering a different question with the three simulated windows below. Which one belongs to the packaging team?

## Which window should get the reply? {#handle-hint-independent-uia-verification}

When the assistant first connected to Packaging, the chat app gave it the identifier `A` through Windows UI Automation (UIA). Grass can ask the app for that identifier again. Here’s what happens when the saved window now answers `B`.

- Grass looks up window 101 using the saved handle. It has also saved the expected window class (the kind of window) and the app’s `AutomationId`.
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

## What if the window changes while the worker starts?

You can replay the timing problem with a few lines of Python. The first dictionary shows what the search saw. The second shows what the new worker sees just before it would paste. Assume all three windows have the expected class.

```python
found = {101: "B", 102: "B", 103: "A"}
now = found.copy()
target = next(hwnd for hwnd, chat in found.items() if chat == "A")
now[103] = "B"
print("candidate", target)
print("ready" if now.get(target) == "A" else "wait")
```

You should see `candidate 103` and then `wait`. Comment out the assignment to `now[103]` and run it again. This time the worker sees A and prints `ready`. Replace the assignment with `del now[103]` to simulate a closed window. The lookup returns `None`, so the worker waits again.

This exercise skips the actual paste. A window could still change after the last check. If the app offers a way to address a message directly by conversation ID, that’s the first alternative I’d investigate.

The December tests used simulated windows. Before using the same approach in another app, reopen a chat and check whether its `AutomationId` stays the same and differs from the other chat’s ID. If either check fails, the adapter needs another way to identify the conversation.

## What if the original chat never reopens? {#quick-unseen-self-check}

Close window `103`. Both remaining windows say “Support” and both report ID `B`. Grass is looking for `A`. Should it send the reply to 101, try 102, or wait?

<details>
<summary>Check yourself</summary>
<p>Wait. Grass can’t find A, so it reads no messages and sends nothing. Reopen the original chat or have an operator verify the target and reconnect it.</p>
</details>

[Chapter 9](blog-weflow-09-project-hint-and-scope.html) asks which messages the assistant may read. Try the [room access exercise](browser-rag/systems-lab.html#sl-context-scope) with Packaging selected. Even if the answer uses only permitted messages, where could it leak if the assistant trusted window 101?
