---
title: "Universal Email MCP Ch. 03 — OAuth 2.1 PKCE S256 & 323-Test Isolated Cloud Deployment"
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

# Universal Email MCP Ch. 03 — OAuth 2.1 `PKCE S256` & 323-Test Isolated Cloud Deployment

> **Scope & attribution note:** `Spartina-Technology/universal-email-mcp` is authored by Yingda Yu; this chapter traces the OAuth 2.1 PKCE and isolated preview/production cloud deployment verified across `323/323` Linux Vitest checks.

Start with a cloud-deployment mistake that silently breaks production MCP servers the first time you open a pull request.

Suppose you deploy a remote Streamable HTTP MCP server on serverless hosting (`Vercel`) connected to a cloud Postgres database (`Neon`). If your preview deployments share the **same** database connection string or the **same** OAuth client secrets as production—or if your OAuth callback accepts bare `code` exchanges without `PKCE S256`—two real incidents happen fast:
1. **Preview-to-Prod state contamination:** A PR test run migrates a schema column or revokes a test OAuth refresh token inside the shared database, taking down live production users before the PR is even merged.
2. **Authorization-code interception:** Without `PKCE S256` (`code_challenge = BASE64URL(SHA256(code_verifier))`) and strict `redirect_uri` / `state` validation, a leaked authorization code in browser history or logs can be redeemed by a third party.

Chapter 03 walks through how **Universal Email MCP** isolates local stdio (`9` tools) from cloud Streamable HTTP (`27` tools), enforces **OAuth 2.1 `PKCE S256`**, separates Preview and Production Neon Postgres branches strictly, and gates every PR behind **`323/323` Vitest + TypeScript + lint checks**.

---

## 1. OAuth 2.1 `PKCE S256` & Preview/Prod Environment Isolation

Read **Figure 1** to trace the full authentication and deployment isolation boundary:

<figure class="kunling-figure" id="email-mcp-oauth-isolation-figure">
<div class="diagram-scroll-frame"><img src="figures/email-mcp-oauth-pkce-neon-isolation.svg" alt="Universal Email MCP cloud architecture showing OAuth 2.1 PKCE S256 authorization flow, isolated Vercel preview versus production projects, separate Preview and Production Neon Postgres databases, and 323-test Linux CI gate" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — OAuth 2.1 <code>PKCE S256</code> Flow &amp; Strict Preview/Production Database Isolation.</strong> Preview builds validate against an isolated Neon branch and preview secrets, keeping production OAuth refresh tokens and approval ledgers completely unreachable from PR branches. <a href="figures/email-mcp-oauth-pkce-neon-isolation.svg">Open full-size SVG →</a> · <a href="figures/email-mcp-oauth-pkce-neon-isolation.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Exact OAuth 2.1 `PKCE S256` Handshake Steps

1. **Client generates secret verifier:** The MCP host creates a high-entropy `code_verifier` (43–128 chars) kept strictly in client memory and derives `code_challenge = BASE64URL(SHA256(code_verifier))`.
2. **Authorization request:** Sends `code_challenge`, `code_challenge_method=S256` (`plain` rejected!), exact allowlisted `redirect_uri`, and single-use CSRF `state`.
3. **Token exchange:** On callback, the server verifies `BASE64URL(SHA256(submitted_verifier)) === stored_challenge` in constant time, burns the authorization code immediately (single-use), and issues scoped short-lived Bearer tokens.
4. **Encrypted refresh storage:** Upstream provider refresh tokens (Gmail / Outlook) are encrypted before persisting into the isolated Neon Postgres database—never returned in MCP tool outputs or server logs.

---

## 2. Deployment & Verification Matrix (Local vs. Preview vs. Production)

| Environment | Transport / Tools | Database Boundary | Secret Scope | Verification Gate |
| :--- | :--- | :--- | :--- | :--- |
| **Local Stdio** | `9` core tools over stdin/stdout | Local config / OS keychain | Local user `.env` (never committed) | `npm run lint && npm run typecheck && npm run build` |
| **PR Preview (Vercel)** | `27` Streamable HTTP tools | **Dedicated Preview Neon DB branch** | Preview-only OAuth test client | `Verify (Node 22)`: **`323/323` Vitest** + Vercel preview `success` |
| **Production (Vercel)** | `27` Streamable HTTP tools | **Isolated Production Neon DB** | Production-only encrypted secrets | Post-merge `main` CI green + live `HTTP 200` health probe |

---

## 3. Honest Boundary & Unseen Diagnostic Self-Check (`学习观`)

**Honest boundary:** `323/323` Vitest tests verify protocol contracts, OAuth PKCE validation, MIME sanitization, and SHA-256 approval gates deterministically using mocked provider responses—they do not replace periodic live sandbox checks against real Gmail/IMAP rate limits or upstream OAuth policy changes.

> **Unseen transfer check:** A developer configures a Vercel project for an OAuth 2.1 MCP server and sets `DATABASE_URL` once at the "All Environments (Production + Preview + Development)" level so PR previews "just work." During a PR test, a migration script resets the `oauth_tokens` table.
> 1. What happens to live production users immediately upon opening that PR?
> 2. If the same developer allows `code_challenge_method=plain` "for easier curl debugging," what security property of `PKCE S256` is broken?
>
> *Check yourself:* (1) Because Preview and Production share `DATABASE_URL`, the PR preview wipes the live production `oauth_tokens` table before any human even reviews the PR! Preview MUST use a separate Neon branch/database. (2) Under `plain`, `code_challenge == code_verifier`, so any attacker who intercepts the authorization URL or server access log immediately possesses the raw `code_verifier` needed to redeem the stolen code.
