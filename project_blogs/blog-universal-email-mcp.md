<a id="universal-email-mcp-standardizing-multi-provider-inbox-read-draft-and-confirmation-boundaries-for-agents"></a>

# Universal Email MCP: When Does a Draft Become a Send?

An assistant reads a vendor’s message and prepares a reply. It shows you the recipient, subject, and body. At this point the email is a proposal. What evidence tells you whether it has left the outbox?

Universal Email MCP is an open-source Spartina Technology project. Yingda Yu authored the core server. I worked on integrating it with assistant workflows and checking what happens between drafting and sending. Here I follow the repository’s offline tests to show that boundary. [Public source and local walkthrough](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd)

> Mail content can inform a reply. Authorization to send comes from the application policy and approval, outside of that message.

<figure class="kunling-figure" id="universal-email-mcp-figure">
<div class="diagram-scroll-frame"><a href="https://raw.githubusercontent.com/Spartina-Technology/universal-email-mcp/6c990d249c203b32185ec21d0224f2cf571afefd/docs/figures/01-system-overview.svg"><img src="https://raw.githubusercontent.com/Spartina-Technology/universal-email-mcp/6c990d249c203b32185ec21d0224f2cf571afefd/docs/figures/01-system-overview.svg" alt="Original project diagram showing the local stdio and cloud HTTP runtimes, shared mail policy, and separate persistence." width="1160" height="680" loading="eager" decoding="async"></a></div>
<figcaption><strong>Figure 1.</strong> Follow the local and cloud entry points to the shared provider and policy layer. Storage is separate for each runtime.</figcaption>
</figure>

<a id="dual-transport-architecture-9-local-stdio-tools-vs-27-cloud-streamable-http-tools"></a>

## Choose where the mail tools run

An assistant uses Model Context Protocol (MCP) to ask the server for mail operations. For a desktop setup, a local process receives the requests over standard input and output, or **stdio**. The cloud engine instead receives requests over **Streamable HTTP** and tracks work across requests in a durable job store.

| Question | Local stdio | Cloud Streamable HTTP |
| --- | --- | --- |
| How many tools does this snapshot offer? | 9 | 27 |
| Where is a draft kept? | In the local draft store. | In the cloud engine’s database. |
| What controls outbound work? | Send policy, recipient checks, and a single-use approval for the draft. | Draft sends require approval. The worker also evaluates matching, explicitly scoped grants for eligible jobs. |

<figure class="kunling-figure" id="universal-email-mcp-oauth-and-modes-figure">
<div class="diagram-scroll-frame"><a href="https://raw.githubusercontent.com/Spartina-Technology/universal-email-mcp/6c990d249c203b32185ec21d0224f2cf571afefd/docs/figures/03-vercel-isolation-and-mcp-modes.svg"><img src="https://raw.githubusercontent.com/Spartina-Technology/universal-email-mcp/6c990d249c203b32185ec21d0224f2cf571afefd/docs/figures/03-vercel-isolation-and-mcp-modes.svg" alt="Original deployment diagram contrasting local stdio with the authenticated cloud service and database boundary." width="1160" height="680" loading="lazy" decoding="async"></a></div>
<figcaption><strong>Figure 2.</strong> The cloud route adds a remote authentication and storage boundary. The local route runs through a process on the user’s machine.</figcaption>
</figure>

<a id="tracing-a-prompt-injection-attack-across-the-json-rpc-wire"></a>

## Follow a draft through the send checks

`email_get_message` marks the incoming body as `untrusted-external`, so the body is material for the assistant to interpret. `email_reply` prepares the response and its threading headers. It creates a local draft and leaves the provider outbox empty.

<figure class="kunling-figure" id="email-mcp-dispatch-fence-figure">
<div class="diagram-scroll-frame"><a href="https://raw.githubusercontent.com/Spartina-Technology/universal-email-mcp/6c990d249c203b32185ec21d0224f2cf571afefd/docs/figures/02-email-lifecycle-and-approval-gate.svg"><img src="https://raw.githubusercontent.com/Spartina-Technology/universal-email-mcp/6c990d249c203b32185ec21d0224f2cf571afefd/docs/figures/02-email-lifecycle-and-approval-gate.svg" alt="Original project lifecycle diagram connecting inbound content, drafting, policy, approval and audited delivery." width="1160" height="680" loading="lazy" decoding="async"></a></div>
<figcaption><strong>Figure 3.</strong> Start at the draft box and trace the separate approval path into dispatch. The table below shows when the mock outbox changes.</figcaption>
</figure>

<a id="runnable-python-reference-bounded-mime-clipper-hmac-dispatch-fence"></a>

## Read the result of the mock send

The repository's offline integration tests call the same handlers as the local stdio server and inspect a fake outbox. Each row describes a test condition and its asserted result.

| Test condition | What the handler returns | Messages in the mock outbox |
| --- | --- | ---: |
| Sending is disabled | `SEND_DISABLED` | 0 |
| Sending is enabled and the draft has no approval | `APPROVAL_REQUIRED` | 0 |
| The approval belongs to a different draft | `APPROVAL_INVALID` | 0 |
| The account, draft, content hash, and approval all match | `status: sent` and a mock provider receipt | 1 |
| The same completed draft is submitted again | `DRAFT_ALREADY_SENT` | Still 1 |

An approval is bound to an account, a draft ID, and a SHA-256 hash of the saved content. A successful authorization consumes the single-use approval before the provider call. The fake outbox establishes what this adapter accepted in the test. A real delivery needs its own evidence. [Local integration tests](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/integration/mock-tools.test.ts#L290)

<figure class="kunling-figure" id="universal-email-mcp-3gate-approval-figure">
<div class="compare-pair">
  <div class="compare-card is-positive"><p class="compare-title">A rejected request has a known outcome</p><p>The handler rejects it before provider dispatch. The mock outbox stays empty.</p></div>
  <div class="compare-card is-negative"><p class="compare-title">An interrupted send can have an unknown outcome</p><p>A cloud job interrupted after dispatch starts may be marked <code>UNKNOWN</code>. Job status alone cannot tell you whether the provider accepted it.</p></div>
</div>
<figcaption><strong>Figure 4.</strong> Read the policy result for a rejected request. For an interrupted send, look for evidence from the original mailbox or provider.</figcaption>
</figure>

The cloud worker test recovers a simulated interrupted job from `SENDING` to `UNKNOWN`. It then drains the queue and confirms that the job stays there, so a lost result does not trigger another send. [Cloud worker test](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/integration/engine.test.ts#L276)

<a id="cross-provider-semantics-mapping-gmail-rest-vs-standard-imapsmtp"></a>

## Check what the provider supports

At this source revision, the working remote mail provider uses IMAP to read and SMTP to dispatch. The local `email_get_thread` tool reconstructs a conversation from message headers as best it can, sometimes with subject fallback. Gmail API and Microsoft Graph are reserved provider interfaces that return `PROVIDER_NOT_IMPLEMENTED`. Look for the local draft record when following the workflow in this article. [Provider support and tool reference](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/README.md)

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Try a new case</p>
  <p>A person approves a draft and then corrects its recipient and subject. Meanwhile, a different, already dispatched cloud job loses its connection and the worker reports <code>UNKNOWN</code>. Which case needs fresh approval, and which needs delivery evidence first?</p>
</div>

<details class="chapter-note">
  <summary>Check yourself</summary>
  <p>The edited draft needs approval for the new content. For the interrupted job, first check the original Sent folder or provider receipt. The worker’s <code>UNKNOWN</code> state leaves both delivery outcomes open.</p>
</details>

<a id="dual-transport-router-map-pillar-5-series-navigation"></a>

## Continue with approval and cloud deployment

<figure class="kunling-figure" id="email-mcp-9stdio-27cloud-figure">
<figcaption><strong>Trace the runtime you need.</strong> Find the approval implementation for a reviewed draft or the cloud guide for remote authentication and durable jobs.</figcaption>
</figure>

[Draft approval and content binding](blog-email-02-sha256-approval.html) · [Cloud authentication and deployment](blog-email-03-oauth-cloud-deploy.html) · [Interactive systems lab](browser-rag/systems-lab.html) · [Repository architecture guide](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/docs/ARCHITECTURE-BLOG.md)
