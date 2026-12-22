---
title: "Universal Email MCP 03 · What OAuth and preview isolation protect"
category: "Agents & MCP"
domain: "email-mcp-oauth-cloud"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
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

# Universal Email MCP 03 · What OAuth and Preview Isolation Protect

You sign in to a test copy of an email assistant. The Send button is disabled. Is it safe to save a draft?

Before you click Save, compare these two fictional previews. The team set aside a database called `mail-test` for this exercise. The last column shows which database the running app actually reached.

| Preview | Sign-in | Sending | Connected database |
| --- | --- | --- | --- |
| A | Passed | Off | `mail-test` |
| B | Passed | Off | `mail-live` |

<details>
<summary>Which preview would you stop?</summary>
<p>Stop B before saving anything. Saving a draft writes a record even if nobody sends the message. A passes the database check for this exercise. Both previews passed exactly the same sign-in check.</p>
</details>

When I reviewed the email server, I found it useful to follow one request across two connections. The assistant asks the Model Context Protocol (MCP) server for access. The server then opens its own connection to a database. Which connection does the login test exercise?

<a id="1-oauth-21-pkce-s256-previewprod-environment-isolation"></a>

## Follow the request from sign-in to storage

The assistant starts sign-in by creating a random value called a verifier. It sends a challenge derived from that value and keeps the verifier for later. When the assistant trades its authorization code for an access token, the server checks the verifier against the challenge. This is Proof Key for Code Exchange (PKCE). The `S256` method uses SHA-256 to derive the challenge.

In the top row, find `resource`. It identifies the server the assistant wants to call. Now look for the database. You have to move to the lower row because the deployment chooses where the server stores drafts.

<figure class="kunling-figure" id="email-mcp-oauth-isolation-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-oauth-pkce-neon-isolation.svg" alt="The upper row follows the PKCE challenge, code exchange, and scoped OAuth token. The lower row compares preview and production deployment settings and the tests that inspect them." loading="eager" decoding="async"></div>
<figcaption>Follow the authorization code across the top. Then trace the preview connection to its own database below. <a href="figures/email-mcp-oauth-pkce-neon-isolation.svg">SVG →</a> · <a href="figures/email-mcp-oauth-pkce-neon-isolation.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-oauth-21-pkce-s256-handshake-steps"></a>

## What can you learn from a successful login?

Read the first row as a successful exchange. For each remaining row, change one input. The same error can have several causes, so keep track of what you changed.

| Exchange attempt | Expected response | What the server checks |
| --- | --- | --- |
| Valid code + client + redirect + `S256` + `resource` | `200` + 1h scoped Bearer | End-to-end binding |
| Replay same authorization code | `400 invalid_grant` | Single-use code |
| Wrong `code_verifier` | `400 invalid_grant` | PKCE possession proof |
| Wrong `resource` audience | `400 invalid_grant` | Cross-server defense |

<a id="2-deployment-verification-matrix-local-vs-preview-vs-production"></a>

| Runtime Target | State Store | Outbound Send Guard |
| --- | --- | --- |
| **Local `stdio`** | Local draft store | Local flag (default off) |
| **Vercel Preview** | `EMAIL_PREVIEW_DB_URL` | Global send verified **off** in smoke test |
| **Vercel Production** | `EMAIL_ENGINE_DB_URL` | Manual deploy + separate send opt-in (off) |

The variable name `EMAIL_PREVIEW_DB_URL` tells you where the app looks for a setting. Someone can still put the wrong value there. Before testing a write, compare a read-only identifier from the active connection with the expected preview identifier from a separate deployment record. Keep credentials and connection strings out of the log. If you cannot identify the database, pause the test.

## Keeping preview and live mail separate {#applied-in-my-project-universal-email-mcp}

Yingda Yu built the core server and OAuth layer at Spartina Technology. I reviewed the OAuth routes and the deployment workflow. To follow that review, start with the local OAuth tests (`npm test -- test/unit/oauth.test.ts`), then open the deployment workflow below.

The tests let you inspect the rules for exchanging a code. The workflow shows which setting the deployment selects. To answer the question about preview B, you still need a readout from the running app.

- OAuth routes and tests: [Universal Email MCP repository](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd) and [`oauth-routes.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/auth/oauth-routes.ts).
- Deployment guards: [`vercel-deploy-email-engine.yml`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/.github/workflows/vercel-deploy-email-engine.yml) and [`deploy-workflow.test.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/deploy-workflow.test.ts).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What changes after a redeploy? {#quick-unseen-self-check}

Yesterday preview A connected to `mail-test`. Today a teammate redeploys it. Login works, all 27 tools appear, and you can see yesterday’s database check in the build log. Would you run a test that saves a draft?

<details>
<summary>Check yourself</summary>
<p>Wait for a fresh check from today’s deployment. Yesterday’s result belongs to a different running instance. Even if the database matches, check the sending setting separately before starting the exercise.</p>
</details>
