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

# Universal Email MCP 02 · What a draft approval authorizes

You review a draft that says “The rehearsal starts at noon.” Later, the draft says “The rehearsal starts at one.” The draft ID stays the same. Should the old approval carry over? The server gives the approval a second reference point, a fingerprint of the version you reviewed. Instructions inside incoming mail belong to the message data. Authorization comes from the send policy and a separate approval.

This chapter follows the local `stdio` path in a pinned revision of the open-source project. Yingda Yu authored the core server. My work was on ecosystem integration and auditing the draft and send boundary. [Pinned repository](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd)

<a id="1-the-3-gate-fail-closed-send-fence"></a>

## What the server checks before sending

A **draft ID** identifies the saved record. A **content hash** identifies the normalized fields in that record. The project builds a JSON object in a fixed field order, then calculates its SHA-256 digest. The object includes the account, To/Cc/Bcc lists, subject, text and HTML bodies, threading fields, and attachment entries when present. It lowercases address strings. The approval binds those canonical fields. The provider builds the wire message separately.

An operator uses the approval command outside MCP to inspect and approve one draft. The local ledger stores a hash of the approval token, the account and draft IDs, the content hash, its expiry and whether it has been used.

<figure class="kunling-figure" id="email-mcp-sha256-fence-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-sha256-tamper-fence.svg" alt="A local draft receives a content hash and an operator approval. The send handler checks policy and recipients, then consumes the matching token before invoking the provider." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Save, review, and check the same draft.</strong> The upper row follows the draft and its approval. The bottom row follows the local send handler through policy checks and single-use consumption. <a href="figures/email-mcp-sha256-tamper-fence.svg">Full-size SVG</a> · <a href="figures/email-mcp-sha256-tamper-fence.drawio">Editable Draw.io source</a></figcaption>
</figure>

| Check | Where the decision comes from |
| --- | --- |
| Is sending enabled? | The global `EMAIL_ENABLE_SEND` setting and the account’s send setting both have to permit it. The global setting defaults to off. |
| Is this draft eligible? | The handler loads the draft, checks its status and recipients, then requires an approval token. Recipient count and any configured allowlist apply to To, Cc, and Bcc. |
| Does the token still apply? | Under the ledger lock, the service checks scope, content hash, expiry, and prior use. It writes the use timestamp before the handler checks its rate limit and calls the provider. |

A token may be consumed even if a later check or the provider call fails. [Draft hashing](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/core/draft-store.ts) · [Local send handler](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/tools/handlers.ts)

<a id="2-worked-tamper-replay-matrix"></a>

## Follow the approval in an offline test

The repository test uses a temporary ledger, a fake clock, synthetic draft IDs and stand-in hashes. Read the expected code after each attempt. You can reproduce these checks from an installed checkout with `npm test -- test/unit/approval.test.ts`. They call the ledger service directly.

| Input to the ledger | Result |
| --- | --- |
| The matching draft, account, and hash before expiry | Consumed. The returned record has a use timestamp. |
| An unused token with a different account, draft, or hash | `APPROVAL_INVALID`. A later review of the edited draft can lead to a new approval. |
| The same token after it has been consumed | `APPROVAL_ALREADY_USED`. |
| The matching token after expiry | `APPROVAL_EXPIRED`. |

In a separate local example using the original hashing function, changing the address to uppercase gave the same digest. Changing noon to one gave a different digest, and the ledger rejected that digest. It tells you how the service responds when a checked field has a different digest. The portfolio’s browser lab provides a separate simulation of that decision. [Approval service tests](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/approval.test.ts) · [Interactive systems lab](browser-rag/systems-lab.html)

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What an approval tells you after a timeout

The cloud send path verifies a signed approval when accepting a draft job and records the token hash for single use. The worker checks the draft again and consumes the approval before calling the provider. A timeout classified as uncertain after SMTP submission is recorded as an unknown result for mailbox reconciliation. A receipt, an approved draft, and a record of an attempted send answer three different questions. [Cloud submission](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/engine/core.ts) · [Worker result handling](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/engine/worker.ts)

> **Try a new case.** A network connection closes just after the provider could have accepted the message. The draft ledger shows a used token, and the sender has no receipt. What can you conclude from those two records?

The provider call may have reached the point of acceptance. The used token prevents reuse of this approval. The provider or mailbox record is where you check what happened to the message.
