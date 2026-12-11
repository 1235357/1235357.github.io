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

# Can an assistant recover the same chat after the window closes?

Imagine an operations assistant keeping a chat open while it waits for a teammate's reply. The operator closes the pop-out and later opens the conversation again. Windows assigns its new pop-out a different window handle. Meanwhile, another chat with the same title takes the old handle. A background reader that opens the first matching title can now collect the wrong messages. If it sends a reply through that window, it reaches the wrong conversation.

This is the recovery problem addressed in the December 11 Grass desktop adapter change. An adapter needs a fast way to find the window and an independent way to verify that it still represents the saved conversation. Windows can recycle handles, even when a check reports that the handle is currently valid. [Microsoft’s window validity documentation](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-iswindow)

## Look up the window, then verify the binding

When an operator first verifies a conversation, the adapter records the pop-out's UI Automation identifier alongside the window it found. On later requests, the saved handle lets the adapter check a likely candidate first. The adapter verifies the window class and looks for the saved identifier before reusing its worker. If the cached location no longer matches, it searches for another pop-out with the saved identifier. The worker checks that identifier again before reading the message list or opening the input field.

This use of the identifier depends on the desktop application exposing a reliable identifier for this workflow. UI Automation defines its general uniqueness relative to sibling elements. The adapter first narrows the lookup to the expected pop-out class and uses the identifier established during binding. If no matching pop-out can be verified, the current action stops before reading or writing through a different window. [Microsoft’s UI Automation identifier documentation](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/use-the-automationid-property)

<figure class="kunling-figure" id="chat-window-rediscovery">
<div class="diagram-scroll-frame"><img src="figures/grass-chat-window-rediscovery.svg" alt="The saved conversation matches identifier A. The old handle 101 and the same-title candidate 102 now both report B. Reopened window 103 reports A and is selected after validation. If no window matches A, the action stops." loading="lazy" decoding="async"></div>
<figcaption><strong>Recover the identity even when the handle changes.</strong> Compare the three fixture windows against the saved identifier. <a href="figures/grass-chat-window-rediscovery.svg">Full-size SVG</a> · <a href="figures/grass-chat-window-rediscovery.drawio">Editable Draw.io source</a></figcaption>
</figure>

## Replay the failed recovery with three windows

The regression substitutes fake windows and a fake worker for the desktop. At the start, the saved conversation points to handle `101` with identifier `A`. The fixture then gives `101` to another conversation, creates a second matching title, and reopens the original chat as `103`.

| Candidate | Visible title | Identifier | Decision |
| --- | --- | --- | --- |
| Cached handle `101` | Matches the original title | `B` | Release the stale location |
| Another pop-out `102` | Matches the original title | `B` | Leave the window untouched |
| Reopened window `103` | Renamed or generic | `A` | Allow the fixture worker to use this window |

The test checks that both fake operations reach `103` and that the stored binding stays `A`. A second case removes the matching window and expects no read or send calls. A third case reuses a handle previously held by another managed conversation and checks that its stale worker is retired before the adapter assigns a new worker. These assertions cover routing and worker ownership in the fixture. To establish desktop delivery, an operator would also need to observe the recipient and the message in a real session.

## Predict what happens when only the title matches

Keep the original binding in place and remove `103` from the example. Windows reports that `101` is still open, and both visible titles match. Which window should the adapter use? What does an operator need to check to resume?

<details>
<summary>Check your reasoning</summary>
<p>Neither window matches the saved identifier. Wait for the bound window to reappear, or have an operator verify the intended conversation and repair the binding. A successful handle check only shows that a window currently occupies that handle.</p>
</details>

The same separation applies after the assistant recovers the conversation. Picking the right window establishes which conversation the adapter reached. The answer still needs sources the conversation may use. [Follow the room’s scope into project retrieval](blog-weflow-09-project-hint-and-scope.html)
