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

You approve Draft `d_42` ("Rehearsal at noon"), then a prompt-injected call edits `d_42` to "Wire $5,000" under the same draft ID.

Approving a mutable ID creates a **TOCTOU** hole. Binding every human approval to a canonical **SHA-256 content hash** and burning the token atomically *before* SMTP closes both tampering and replay.

<a id="1-the-3-gate-fail-closed-send-fence"></a>

## Three-Gate Fail-Closed Send Fence

Hash a fixed-order canonical JSON object (`account`, lowercased `to`/`cc`/`bcc`, `subject`, `text`/`html`, threading, attachments), approve out-of-band outside MCP, and enforce three gates at send time:

<figure class="kunling-figure" id="email-mcp-sha256-fence-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-sha256-tamper-fence.svg" alt="A local draft receives a content hash and an operator approval. The send handler checks policy and recipients, then consumes the matching token before invoking the provider." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Hash-bound single-use approval.</strong> Top: draft hashes deterministically for out-of-band approval. Bottom: send verifies flags, recipients, and hash match, burning the token under lock pre-SMTP. <a href="figures/email-mcp-sha256-tamper-fence.svg">SVG →</a> · <a href="figures/email-mcp-sha256-tamper-fence.drawio">Draw.io →</a></figcaption>
</figure>

| Gate | Check | Fail-Closed Rule |
| --- | --- | --- |
| **1. Send Flags** | `EMAIL_ENABLE_SEND` + account flag | Both default **off** → `SEND_DISABLED` |
| **2. Recipients** | Draft status, count, To/Cc/Bcc allowlist | Rejects pre-token |
| **3. Atomic Burn** | Lock → verify `(account, draft_id, sha256, expiry, unused)` | Write `used_at` *before* SMTP |

<a id="2-worked-tamper-replay-matrix"></a>

## Tamper & Replay Matrix

| Ledger Attempt | Result | Why |
| --- | --- | --- |
| Matching account, draft, hash, unexpired | **Consumed** (`used_at` set) | Exact reviewed bytes match |
| Uppercase address (`Alice@EX.com`) | Same SHA-256 | Lowercased canonicalization |
| Body edited ("noon" → "one") | **`APPROVAL_INVALID`** | Hash mismatch blocks TOCTOU |
| Token submitted twice | **`APPROVAL_ALREADY_USED`** | Single-use burn stops replay |
| Valid token past TTL | **`APPROVAL_EXPIRED`** | Stale approvals auto-expire |

## Which draft did the user approve? {#applied-in-my-project-universal-email-mcp}

In [Universal Email MCP](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd), [`draft-store.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/core/draft-store.ts), [`handlers.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/tools/handlers.ts), and [`worker.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/engine/worker.ts) enforce canonical hashing and atomic burn, verified via `npm test -- test/unit/approval.test.ts` ([source](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/approval.test.ts)) and [Systems Lab](browser-rag/systems-lab.html).

Core server authored by Yingda Yu (Spartina Technology); my work focused on workflow integration and auditing the send boundary on offline ledger fixtures.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check yourself {#quick-unseen-self-check}

**Scenario:** A TCP drop hits right after SMTP could have accepted the mail. The ledger marks the token `used` and no receipt exists. What do those two facts prove?

<details>
<summary>Check yourself</summary>
<p>The burned token guarantees this approval cannot be replayed into a duplicate send, while delivery itself stays uncertain until checked in the provider's Sent folder or SMTP logs.</p>
</details>
