---
title: "Universal Email MCP 02 · What a draft approval authorizes"
category: "Agents & MCP"
domain: "email-mcp-approval-gate"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Universal Email MCP
  - Prompt Injection
  - SHA-256 Draft Binding
  - Fail-Closed Approval
  - TOCTOU
---

<a id="universal-email-mcp-ch-02-3-gate-out-of-band-approval-sha-256-single-use-draft-binding"></a>

# Universal Email MCP 02 · What a Draft Approval Authorizes

You approve an email that says "Rehearsal at noon." A teammate moves rehearsal to one and updates the same draft. Should the mail assistant send it?

The draft still has the same ID, `d_42`. If the assistant only remembers that you approved `d_42`, it will tell everyone to arrive at one. You never reviewed that time.

This gap between checking a draft and using it has a name in software engineering, **time of check to time of use** (TOCTOU). In Universal Email MCP, two questions matter. Is this the version you read? Has another worker already used your approval?

<a id="1-the-3-gate-fail-closed-send-fence"></a>

## How the worker checks your approval

Follow the top row of the diagram first. The server puts the account, recipients, subject, message bodies, threading headers and attachment metadata in a fixed order. It computes a SHA-256 fingerprint of that record. You approve the version through a separate channel outside the assistant's Model Context Protocol (MCP) tools.

Now follow the lower row. Imagine two workers picking up the same job at once. Each could see an unused approval if they checked it independently. A lock lets just one worker check and mark it used at a time. By the time the second worker gets a turn, it can see the first worker's mark.

<figure class="kunling-figure" id="email-mcp-sha256-fence-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-sha256-tamper-fence.svg" alt="A local draft receives a content hash and an operator approval. The send handler checks policy and recipients, then consumes the matching token before invoking the provider." loading="eager" decoding="async"></div>
<figcaption>Find the point where the worker records approval use. It comes before the call to the mail server (SMTP). <a href="figures/email-mcp-sha256-tamper-fence.svg">SVG →</a> · <a href="figures/email-mcp-sha256-tamper-fence.drawio">Draw.io →</a></figcaption>
</figure>

| Gate | Check | Fail-Closed Rule |
| --- | --- | --- |
| **1. Send Flags** | `EMAIL_ENABLE_SEND` + account flag | Both default **off** → `SEND_DISABLED` |
| **2. Recipients** | Draft status, count, To/Cc/Bcc allowlist | Rejects before touching the approval token |
| **3. Atomic Burn** | Lock → verify `(account, draft_id, sha256, expiry, unused)` | Write `used_at` *before* calling SMTP |

<a id="2-worked-tamper-replay-matrix"></a>

## Which edits need another review?

In this simulated ledger trace, each attempt tests one change against the approved draft:

| Ledger Attempt | Result | Why |
| --- | --- | --- |
| Matching account, draft, hash, unexpired | **Consumed** (`used_at` set) | Exact reviewed bytes match |
| Uppercase address (`Alice@EX.com`) | Same SHA-256 | Addresses normalize to lowercase before hashing |
| Body edited ("noon" → "one") | **`APPROVAL_INVALID`** | Hash mismatch blocks the TOCTOU swap |
| Token submitted twice | **`APPROVAL_ALREADY_USED`** | Single-use burn stops replay |
| Valid token past time-to-live (TTL) | **`APPROVAL_EXPIRED`** | Stale approvals auto-expire |

Try the time change yourself. This small Python example uses just two fields so you can see exactly what changes. It runs offline.

```python
import hashlib
import json

def fingerprint(recipient, time):
    record = {"to": [recipient.lower()], "text": "Rehearsal at " + time}
    data = json.dumps(record, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()

approved = fingerprint("Alice@example.org", "noon")
print(fingerprint("alice@example.org", "noon") == approved)
print(fingerprint("alice@example.org", "one") == approved)
```

The first line prints `True` because this example follows the project's rule of lowercasing recipient addresses. The second prints `False`. The worker needs a fresh approval for the new time. Try changing the recipient to Bob and restoring noon. Which field explains the result?

## Which draft did the user approve? {#applied-in-my-project-universal-email-mcp}

Yingda Yu built the core Universal Email MCP server at Spartina Technology. I worked on workflow integration and reviewed offline records of the step between approval and sending. The field I would check first after a timeout is `used_at`. It tells me when the worker claimed the approval. It leaves a separate question open. Did the mail server accept the message?

You can edit a draft in the [Systems Lab](browser-rag/systems-lab.html) or run `npm test -- test/unit/approval.test.ts` in the repository below. The tests use local records, so you can investigate a repeat attempt without sending anyone an email.

- Implementation: canonical draft hashing in [`draft-store.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/core/draft-store.ts), send-gate checks in [`handlers.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/tools/handlers.ts), and worker burn flow in [`worker.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/engine/worker.ts).
- Offline tests: [Universal Email MCP repository](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd) and [`approval.test.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/approval.test.ts).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What does a burned token prove after a network drop? {#quick-unseen-self-check}

Suppose a network drop hits right after SMTP could have accepted the mail. The ledger marks the token `used`, and no delivery receipt was saved. What do those two facts prove?

<details>
<summary>Check yourself</summary>
<p>Two sequences fit the same record. The worker could have stopped just after writing <code>used_at</code>. Or the mail server could have accepted the message and the reply got lost. Both leave a spent approval and no local confirmation.</p>
<p>Pause the retry. Look for a matching message ID in the provider's sending logs. A matching acceptance record explains why sending again could create a duplicate. If you cannot establish what happened, keep the outcome unknown and ask the sender to review it. Even server acceptance leaves open whether the message reached the recipient's inbox.</p>
</details>
