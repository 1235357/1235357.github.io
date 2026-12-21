<a id="universal-email-mcp-standardizing-multi-provider-inbox-read-draft-and-confirmation-boundaries-for-agents"></a>

# Universal Email MCP: When Does a Draft Become a Send?

An assistant reads an untrusted vendor email carrying hidden prompt-injection text and prepares a reply. If reading inbox text shares privileges with SMTP dispatch, one hostile email can silently send mail externally.

Safe email MCP servers enforce a **three-stage fence**: inbound bodies stay tagged untrusted, replies write drafts only, and dispatch burns a single-use approval bound to the draft's SHA-256 hash.

<figure class="kunling-figure" id="universal-email-mcp-figure">
<div class="diagram-scroll-frame"><img src="figures/universal-email-mcp-router.svg" alt="Universal Email MCP provider-agnostic capability router separating read, draft, and two-stage outbound dispatch confirmation fence." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Capability router &amp; confirmation fence.</strong> Top: AI hosts invoke normalized search, read, draft, and send tools routed across provider adapters. Bottom: outbound sends pass through an idempotent draft and two-stage confirmation fence. <a href="figures/universal-email-mcp-router.svg">SVG →</a> · <a href="figures/universal-email-mcp-router.drawio">Draw.io →</a></figcaption>
</figure>

<a id="dual-transport-architecture-9-local-stdio-tools-vs-27-cloud-streamable-http-tools"></a>

## Two Runtimes, One Send Fence

| Dimension | Local `stdio` | Cloud Streamable HTTP |
| --- | --- | --- |
| **MCP tools** | 9 core read/draft/send | 27 (adds OAuth, durable jobs, grants) |
| **Persistence** | Local draft store | Cloud DB + worker queue |
| **Send fence** | Flags + single-use SHA-256 approval | Approval + grants + `UNKNOWN` crash state |

<figure class="kunling-figure" id="universal-email-mcp-oauth-and-modes-figure">
<div class="diagram-scroll-frame"><img src="figures/universal-email-mcp-oauth-and-modes.svg" alt="Universal Email Server separating 9-tool local stdio from 27-tool cloud Streamable HTTP with OAuth 2.1 PKCE and isolated Vercel deployment." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Local subprocess vs. hosted cloud.</strong> Cloud mode adds OAuth 2.1 PKCE authentication and isolated Postgres job storage while keeping fail-closed send gates intact. <a href="figures/universal-email-mcp-oauth-and-modes.svg">SVG →</a> · <a href="figures/universal-email-mcp-oauth-and-modes.drawio">Draw.io →</a></figcaption>
</figure>

<a id="tracing-a-prompt-injection-attack-across-the-json-rpc-wire"></a>

## Dispatch Fence & Mock-Outbox Outcomes

`email_get_message` tags inbound mail `untrusted-external`; `email_reply` writes only a draft; dispatch consumes the single-use approval *before* calling SMTP.

<figure class="kunling-figure" id="email-mcp-dispatch-fence-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-dispatch-fence.svg" alt="Four-tool JSON-RPC lifecycle tracing how bounded MIME sanitization and out-of-band human confirmation stop prompt-injected emails from triggering sends." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Untrusted input never authorizes send.</strong> Phase 1 clips untrusted inbound MIME; Phase 2 stages drafts with zero outbound packets until out-of-band SHA-256 approval gates dispatch. <a href="figures/email-mcp-dispatch-fence.svg">SVG →</a> · <a href="figures/email-mcp-dispatch-fence.drawio">Draw.io →</a></figcaption>
</figure>

<a id="runnable-python-reference-bounded-mime-clipper-hmac-dispatch-fence"></a>

| Send Condition | Returned Code | Outbox |
| --- | --- | :---: |
| Send disabled | `SEND_DISABLED` | `0` |
| Missing approval | `APPROVAL_REQUIRED` | `0` |
| Wrong draft/hash approval | `APPROVAL_INVALID` | `0` |
| Account + draft + SHA-256 match | `status: sent` | `1` |
| Completed draft replayed | `DRAFT_ALREADY_SENT` | Still `1` |

<figure class="kunling-figure" id="universal-email-mcp-3gate-approval-figure">
<div class="compare-pair">
  <div class="compare-card is-positive"><p class="compare-badge">PRE-DISPATCH REJECT</p><p class="compare-title">Known zero-send</p><p>Policy or hash failures stop before SMTP; the outbox stays empty.</p></div>
  <div class="compare-card is-negative"><p class="compare-badge">MID-SEND CRASH</p><p class="compare-title"><code>UNKNOWN</code> (no auto-retry)</p><p>Interrupted <code>SENDING</code> jobs freeze in <code>UNKNOWN</code> so lost ACKs never double-send.</p></div>
</div>
<figcaption><strong>Visual walkthrough — Known rejection vs. uncertain crash.</strong> Rejected calls guarantee zero sends; <code>UNKNOWN</code> jobs await mailbox reconciliation.</figcaption>
</figure>

<a id="cross-provider-semantics-mapping-gmail-rest-vs-standard-imapsmtp"></a>

## When the mail tool can send a draft {#applied-in-my-project-universal-email-mcp}

In [Universal Email MCP](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd) ([Architecture](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/docs/ARCHITECTURE-BLOG.md)), IMAP/SMTP runs live while Gmail/Graph return `PROVIDER_NOT_IMPLEMENTED`; [`mock-tools.test.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/integration/mock-tools.test.ts#L290) and [`engine.test.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/integration/engine.test.ts#L276) verify send fencing and `UNKNOWN` recovery. Continue in [Ch 02](blog-email-02-sha256-approval.html), [Ch 03](blog-email-03-oauth-cloud-deploy.html), or [Systems Lab](browser-rag/systems-lab.html).

Yingda Yu authored the core Spartina Technology server; my work covered assistant integration and auditing the draft–send boundary on offline integration tests.

<a id="dual-transport-router-map-pillar-5-series-navigation"></a>

<figure class="kunling-figure" id="email-mcp-9stdio-27cloud-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-9stdio-27cloud-router.svg" alt="Universal Email MCP 9-tool local stdio vs 27-tool cloud HTTP router" loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — 9-tool local <code>stdio</code> vs. 27-tool cloud HTTP router.</strong> Both transports share the bounded MIME clipper and provider core while banning unfenced direct sends. Continue to Ch 02 for SHA-256 tamper binding or Ch 03 for OAuth 2.1 PKCE isolation. <a href="figures/email-mcp-9stdio-27cloud-router.svg">SVG →</a> · <a href="figures/email-mcp-9stdio-27cloud-router.drawio">Draw.io →</a></figcaption>
</figure>

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen Scenario</p>
  <p>A user approves Draft #7 then edits recipient and subject. Separately, a cloud send drops mid-flight and reports <code>UNKNOWN</code>. What does each case need next?</p>
</div>

<details class="chapter-note">
  <summary>Check yourself</summary>
  <p>Draft #7 needs fresh approval for its new SHA-256 hash. For the <code>UNKNOWN</code> job, check the Sent folder or provider receipt first—never auto-resend while delivery is unresolved.</p>
</details>
