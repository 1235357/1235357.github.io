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

# Universal Email MCP 03 · What OAuth and Preview Isolation Protect

You point a test assistant at a preview email MCP deployment and OAuth login succeeds. Yet if a misconfigured env var points preview at the production database, your test still touches live customer mail.

Cloud MCP hosting needs **two orthogonal guards**: **OAuth 2.1 PKCE (`S256`) + resource binding** against code theft/replay, and **strict DB/send isolation** separating preview from production state.

<a id="1-oauth-21-pkce-s256-previewprod-environment-isolation"></a>

## PKCE `S256` Handshake & Environment Isolation

With **PKCE**, the client keeps a random `code_verifier`, sends `SHA256(code_verifier)` during authorization, and reveals `code_verifier` at token exchange. Enforcing `S256`, registered redirect URIs, explicit `resource` audience binding, and single-use codes blocks interception and cross-server token replay.

<figure class="kunling-figure" id="email-mcp-oauth-isolation-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-oauth-pkce-neon-isolation.svg" alt="The upper row follows the PKCE challenge, code exchange, and scoped OAuth token. The lower row compares preview and production deployment settings and the tests that inspect them." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Token auth vs. state isolation.</strong> Top: OAuth 2.1 binds codes to client, redirect, PKCE <code>S256</code> verifier, and target resource. Bottom: Vercel preview and prod bind separate Neon DBs and send opt-ins. <a href="figures/email-mcp-oauth-pkce-neon-isolation.svg">SVG →</a> · <a href="figures/email-mcp-oauth-pkce-neon-isolation.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-oauth-21-pkce-s256-handshake-steps"></a>

## Handshake & Runtime Isolation Matrices

| Token Exchange Attempt | HTTP Result | Property Enforced |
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

## Keeping preview and live mail separate {#applied-in-my-project-universal-email-mcp}

In [Universal Email MCP](https://github.com/Spartina-Technology/universal-email-mcp/tree/6c990d249c203b32185ec21d0224f2cf571afefd), [`oauth-routes.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/src/auth/oauth-routes.ts) stores only hashed API tokens (`npm test -- test/unit/oauth.test.ts`), while [`vercel-deploy-email-engine.yml`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/.github/workflows/vercel-deploy-email-engine.yml) and [`deploy-workflow.test.ts`](https://github.com/Spartina-Technology/universal-email-mcp/blob/6c990d249c203b32185ec21d0224f2cf571afefd/test/unit/deploy-workflow.test.ts) guard preview/prod DB separation and smoke checks.

Core server and OAuth authored by Yingda Yu (Spartina Technology); unit tests run against a temporary local DB, while hosted isolation requires verifying the live deployment's runtime database identity.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check yourself {#quick-unseen-self-check}

**Scenario:** A preview deployment passes every PKCE `S256` test and lists 27 tools, yet an ops typo points `EMAIL_PREVIEW_DB_URL` at the production Neon DB. What catches it?

<details>
<summary>Check yourself</summary>
<p>OAuth tests prove caller identity only, not database isolation. A runtime smoke check reading back and asserting the active deployment's database identity against the designated preview store catches the mismatch.</p>
</details>
