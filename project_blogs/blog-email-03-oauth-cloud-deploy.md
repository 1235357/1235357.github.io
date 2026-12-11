---
title: "Universal Email MCP 03 · What OAuth and preview isolation protect"
category: "Agents & MCP"
domain: "email-mcp-oauth-cloud"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Universal Email MCP
  - OAuth 2.1 PKCE
  - Streamable HTTP
  - Vercel Isolation
  - Neon Postgres
  - Vitest CI
---

<a id="universal-email-mcp-ch-03-oauth-21-pkce-s256-323-test-isolated-cloud-deployment"></a>

# Universal Email MCP 03 · What OAuth and preview isolation protect

An assistant connects to the test version of an email service to check whether it can list folders. Two things have to be right for that to be a safe test. The service needs to issue a token for the intended client, server, and tools. The test deployment needs to use its own mailbox configuration and data store. Each boundary needs its own evidence.

Yingda Yu authored the Universal Email MCP core server. This walkthrough follows the authorization route and deployment workflow at the pinned revision. Its OAuth cases run against a temporary local test database. [Pinned repository](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd)

<a id="1-oauth-21-pkce-s256-previewprod-environment-isolation"></a>

## Follow one authorization code

**PKCE** ties an authorization code to the client that started the request. The client keeps a random verifier and sends its SHA-256 challenge at authorization. The server later checks the submitted verifier against the saved challenge. **Scopes** describe which kinds of tool calls the resulting token can authorize.

<figure class="kunling-figure" id="email-mcp-oauth-isolation-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-oauth-pkce-neon-isolation.svg" alt="The upper row follows the PKCE challenge, code exchange, and scoped OAuth token. The lower row compares preview and production deployment settings and the tests that inspect them." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — A checked token exchange and separate deployment settings.</strong> Read the upper row for an authorization request. Read the lower row for what the repository configures in each environment and what its tests examine. <a href="figures/email-mcp-oauth-pkce-neon-isolation.svg">Full-size SVG</a> · <a href="figures/email-mcp-oauth-pkce-neon-isolation.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="exact-oauth-21-pkce-s256-handshake-steps"></a>

### Compare a successful exchange with three rejections

The test client registers a callback URL and requests read scopes for the server’s resource. The authorization route checks the callback against the registration, requires `S256`, and returns the code with the client’s `state` at the callback. The token route checks the client, redirect, expiry, verifier, and resource before it consumes the code and creates the tokens.

| Change in the local test | Result |
| --- | --- |
| Exchange the valid code for the registered client with the matching verifier and resource | HTTP 200 with a Bearer access token, a one-hour lifetime, and read scopes. |
| Try to exchange the same code again | HTTP 400 with `invalid_grant`. |
| Use a fresh code with a different verifier | HTTP 400 with `invalid_grant`. |
| Use a fresh code for a different resource | HTTP 400 with `invalid_grant`. |

The server stores hashes of the tokens it issues for access to its MCP API. These tokens govern this client’s access to MCP tools. The server’s connections to mail providers are a separate boundary. Run the test from a checkout with its locked dependencies installed using `npm test -- test/unit/oauth.test.ts`. [OAuth route](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/auth/oauth-routes.ts) · [OAuth fixture](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/oauth.test.ts)

<a id="2-deployment-verification-matrix-local-vs-preview-vs-production"></a>

## See where each version reads its state

| Mode | Where it runs | What the configuration checks |
| --- | --- | --- |
| Local `stdio` | A local subprocess that talks to its MCP client through stdin and stdout. | Local account settings and local persistence apply. |
| Vercel preview | A remote service using Streamable HTTP. | The deployment workflow checks the Email Engine project identity and sets `EMAIL_PREVIEW_DB_URL` to the preview database. Smoke checks verify the preview database identity, disabled global send, initialization, and tool discovery. |
| Vercel production | The production target of the Email Engine project. | The production job takes an explicit manual opt-in and uses `EMAIL_ENGINE_DB_URL`. Enabling production send has its own opt-in, which defaults to off. |

The preview and production jobs reference separate database names. Sharing that workflow code is compatible with keeping their state apart. The local workflow tests inspect the configuration. The Node 22 CI job runs the test suite along with type checking, lint, and a build. Runtime checks establish the configuration of a specific hosted deployment. [Deployment workflow](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/.github/workflows/vercel-deploy-email-engine.yml) · [Workflow tests](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/deploy-workflow.test.ts)

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What to check when the token test passes

> **Try a new case.** A preview deployment passes the verifier test and lists the expected tools. A deployment setting now points preview at the production database. Which evidence would reveal the problem?

The verifier test says that the authorization exchange checked the client’s verifier. To detect the configuration mistake, inspect which database the preview deployment actually uses and verify independently that it is the designated preview state store. The two checks answer different questions even when the same request exercises both.
