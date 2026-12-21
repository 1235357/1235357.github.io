---
title: "Universal Email MCP 02 · What a draft approval authorizes"
category: "Agents & MCP"
domain: "email-mcp-approval-gate"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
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

Picture reviewing a short email draft that says "Rehearsal at noon" and clicking Approve on Draft `d_42`. A second later—before the mail actually leaves—a prompt-injected tool call edits `d_42` so it now says "Wire $5,000 to this account." Because the approval only recorded "yes to `d_42`," the server sends the rewritten message.

Security engineers call that gap a **time-of-check to time-of-use (TOCTOU)** bug: what you approved is no longer what gets executed. Binding every human approval to a deterministic **SHA-256** content fingerprint and marking the approval token spent *before* calling the mail server (**SMTP**) closes both silent edits and replay attacks.

<a id="1-the-3-gate-fail-closed-send-fence"></a>

## Three-Gate Fail-Closed Send Fence

Before asking a human to approve a draft, the server builds a canonical JSON record in a fixed field order (`account`, lowercased `to`/`cc`/`bcc`, `subject`, `text`/`html`, threading headers, and attachment metadata) and hashes it with SHA-256. The human approves that hash outside the Model Context Protocol (**MCP**) channel, and send time enforces three checks in order.

The diagram below follows that split: on top, the draft receives a deterministic content hash and out-of-band approval; on the bottom, the send handler verifies send flags, recipient rules, and the hash match, burning the token under a lock before invoking the mail provider.

<figure class="kunling-figure" id="email-mcp-sha256-fence-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-sha256-tamper-fence.svg" alt="A local draft receives a content hash and an operator approval. The send handler checks policy and recipients, then consumes the matching token before invoking the provider." loading="eager" decoding="async"></div>
<figcaption>Hash-bound single-use approval flow: a local draft receives a deterministic SHA-256 content hash for out-of-band approval, and send time checks flags, recipients, and hash equality while burning the token under lock before SMTP. <a href="figures/email-mcp-sha256-tamper-fence.svg">SVG →</a> · <a href="figures/email-mcp-sha256-tamper-fence.drawio">Draw.io →</a></figcaption>
</figure>

| Gate | Check | Fail-Closed Rule |
| --- | --- | --- |
| **1. Send Flags** | `EMAIL_ENABLE_SEND` + account flag | Both default **off** → `SEND_DISABLED` |
| **2. Recipients** | Draft status, count, To/Cc/Bcc allowlist | Rejects before touching the approval token |
| **3. Atomic Burn** | Lock → verify `(account, draft_id, sha256, expiry, unused)` | Write `used_at` *before* calling SMTP |

<a id="2-worked-tamper-replay-matrix"></a>

## Tamper & Replay Matrix

In this simulated ledger trace, each attempt tests one change against the approved draft:

| Ledger Attempt | Result | Why |
| --- | --- | --- |
| Matching account, draft, hash, unexpired | **Consumed** (`used_at` set) | Exact reviewed bytes match |
| Uppercase address (`Alice@EX.com`) | Same SHA-256 | Addresses normalize to lowercase before hashing |
| Body edited ("noon" → "one") | **`APPROVAL_INVALID`** | Hash mismatch blocks the TOCTOU swap |
| Token submitted twice | **`APPROVAL_ALREADY_USED`** | Single-use burn stops replay |
| Valid token past time-to-live (TTL) | **`APPROVAL_EXPIRED`** | Stale approvals auto-expire |

You can check the hashing rule locally in two lines of Python without any mail server: hash `{"to":["alice@ex.com"],"body":"Rehearsal at noon"}` with `hashlib.sha256`, then change `"noon"` to `"one"`. Even a three-letter edit produces a completely different 64-character hex digest, while lowercasing `"Alice@EX.com"` beforehand keeps harmless capitalization from breaking a valid approval.

## Which draft did the user approve? {#applied-in-my-project-universal-email-mcp}

Yingda Yu built the core Universal Email MCP server at Spartina Technology; my work focused on workflow integration and auditing the draft-to-send boundary on offline ledger fixtures. You can run the approval unit suite locally without any live SMTP account (`npm test -- test/unit/approval.test.ts`) or try editing a draft after approval in the [Systems Lab](browser-rag/systems-lab.html).

These unit fixtures verify canonical hashing and atomic token burn on local state; confirming whether an external mailbox actually accepted a message after a network drop still requires checking the provider's Sent folder.

- Implementation: canonical draft hashing in [`draft-store.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/core/draft-store.ts), send-gate checks in [`handlers.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/tools/handlers.ts), and worker burn flow in [`worker.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/engine/worker.ts).
- Offline tests: [Universal Email MCP repository](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd) and [`approval.test.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/approval.test.ts).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What does a burned token prove after a network drop? {#quick-unseen-self-check}

Suppose a network drop hits right after SMTP could have accepted the mail. The ledger marks the token `used`, and no delivery receipt was saved. What do those two facts prove?

<details>
<summary>Check yourself</summary>
<p>The burned token guarantees this approval cannot be replayed into a duplicate send, while delivery itself stays uncertain until you check the provider's Sent folder or SMTP logs.</p>
</details>
