"""Dedicated Agent Continue showcase, public extension home, and privacy pages."""
from html import escape
from project_pages import BRAND_MARK_HTML


def _page_shell(title, description, *, active_nav, path_prefix='', stylesheet_href='style.css',
                demo_script_href='portfolio-demo.mjs', public_release=False, has_rag_guide=False, main_html=''):
    label = 'PERSONAL PORTFOLIO' if public_release else 'LOCAL REVIEW'
    license_link = f' · <a href="{path_prefix}SITE-LICENSE.txt">Site license</a>' if public_release else ''
    notebook_nav_href = f'{path_prefix}browser-rag/notebook.html' if has_rag_guide else f'{path_prefix}index.html#demo'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light"><meta name="theme-color" content="#fafaf8">
<title>{escape(title)} — Zhentong Ye</title>
<meta name="description" content="{escape(description, quote=True)}">
<link rel="stylesheet" href="{escape(stylesheet_href, quote=True)}"></head>
<body class="portfolio-page agent-continue-page">
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header portfolio-header">
<a class="wordmark" href="{path_prefix}index.html">{BRAND_MARK_HTML}<span class="wordmark-text">ZHENTONG YE <span>/ {label}</span></span></a>
<nav aria-label="Main navigation">
<a href="{path_prefix}index.html#projects">Projects</a>
<a href="{path_prefix}atlas.html">Mind-Map Atlas</a>
<a href="{notebook_nav_href}">Notebook RAG Lab</a>
<a href="{path_prefix}blog.html">Engineering Blogs</a>
<a href="{path_prefix}agent-continue.html"{' aria-current="page"' if active_nav == 'showcase' else ''}>Agent Continue</a>
</nav></header>
<main class="portfolio-main" id="main-content">{main_html}</main>
<footer class="portfolio-footer">© 2026 Zhentong Ye · <a href="https://github.com/1235357/1235357.github.io">Website source</a> · <a href="https://github.com/Spartina-Technology/agent-continue">Agent Continue</a>{license_link}<span>Learning in public. Building with evidence.</span></footer>
<script type="module" src="{escape(demo_script_href, quote=True)}"></script></body></html>'''


def render_agent_continue_showcase(*, public_release=False, stylesheet_href='style.css',
                                  demo_script_href='portfolio-demo.mjs',
                                  has_rag_guide=False, has_arch_figure=False,
                                  has_agent_continue_blog=False):
    blog_action = '<a href="agent-continue-blog.html">Engineering Blog →</a>' if has_agent_continue_blog else ''
    arch_action = '<a href="figures/agent-continue-architecture.html">Full Architecture Explorer →</a>' if has_arch_figure else ''
    arch_section = '''<section class="portfolio-section" aria-labelledby="ac-arch-title">
<div class="section-heading">
<p class="eyebrow">6-LAYER ARCHITECTURE</p>
<h2 id="ac-arch-title">Browser extension to private GPU workstations</h2>
<p>Interactive diagram: select any layer to inspect authentication, restart resilience, and where privileges intentionally stop.</p>
</div>
<div class="demo-frame-shell showcase-frame-shell">
<iframe title="Agent Continue 6-layer interactive architecture" src="figures/agent-continue-architecture.html?embed=1" loading="lazy"></iframe>
</div>
<div class="project-links showcase-asset-links">
<a href="figures/agent-continue-architecture.html">Open explorer in full page →</a>
<a href="figures/agent-continue-architecture.svg" download="agent-continue-architecture.svg">Download architecture SVG →</a>
<a href="figures/agent-continue-architecture.drawio" download="agent-continue-architecture.drawio">Download editable Draw.io XML →</a>
</div>
</section>''' if has_arch_figure else ''
    main_html = f'''
<section class="personal-hero showcase-hero" aria-labelledby="ac-hero-title">
<div>
<p class="eyebrow">OPEN-SOURCE SYSTEM · v5.9.1 · CHROME / EDGE / FIREFOX + WINDOWS BRIDGE</p>
<h1 id="ac-hero-title">Agent Continue<span>.</span></h1>
<p class="hero-intro">Autonomous multi-turn background scheduler for ChatGPT, Your Dot, Gemini, and Claude — paired with a local Windows + OpenSSH MCP control plane that auto-recovers after reboot.</p>
<p class="availability">Design principle: Windows stays the sole public-egress host. Private Linux servers (SSH Jump Host, GPU Compute Cluster, Local LLM Workstation) stay completely off the public internet behind Windows OpenSSH Agent Forwarding.</p>
<div class="hero-actions">
<a class="primary-link" href="https://github.com/Spartina-Technology/agent-continue/releases/latest">Download Latest Release <span>→</span></a>
<a href="projects/agent-continue.html">1-Page Project Brief →</a>
{blog_action}
<a href="agent-continue/index.html">Extension Portal →</a>
<a href="agent-continue/privacy.html">Privacy &amp; Security →</a>
{arch_action}
</div>
</div>
<aside class="ac-summary-panel">
<p class="eyebrow">SYSTEM INVARIANTS</p>
<ul class="ac-metric-list">
<li><strong>3 steps</strong><span>Install bridge via Win+R, pair OpenAI/HTTPS MCP, authorize client</span></li>
<li><strong>26 tools</strong><span>18 core PowerShell, file, PTY &amp; SSH tools + 8 toggleable Computer Use UIA tools</span></li>
<li><strong>Loopback only</strong><span>Control plane bound strictly to 127.0.0.1:39140..39150 with Operator PIN</span></li>
<li><strong>L1–L6 self-test</strong><span>6-layer diagnostics, targeted reboot recovery &amp; bounded <code>POST /ext/self-test</code></span></li>
</ul>
</aside>
</section>

{arch_section}''' + '''

<section class="portfolio-section" aria-labelledby="ac-steps-title">
<div class="section-heading">
<p class="eyebrow">ONE-PAGE ONBOARDING</p>
<h2 id="ac-steps-title">Three steps on a fresh Windows workstation</h2>
</div>
<div class="education-grid showcase-grid-3">
<article class="methodology-card ac-tier-cobalt">
<p class="eyebrow">STEP 01 · DIAGNOSTIC LADDER</p>
<h3>L1–L6 Probing &amp; Win+R Bootstrap</h3>
<p>Probing separates <code>L4</code> pairing expiry (re-pair only), <code>L3</code> tunnel drops, and Task Scheduler logon recovery before ever falling back to fresh installation. Paired with paired-button Gemini consent gating.</p>
</article>
<article class="methodology-card ac-tier-emerald">
<p class="eyebrow">STEP 02 · MULTI-CHANNEL RELAY</p>
<h3>Workers Relay (Default) or OpenAI Tunnel</h3>
<p>Supports persistent Cloudflare Workers OAuth 2.1 relays (default for Gemini &amp; Claude, with <code>198.18.0.0/15</code> TUN Fake-IP &amp; Error 1033 checks), official OpenAI Tunnel stdio, and local CLI presets.</p>
</article>
<article class="methodology-card ac-tier-coral">
<p class="eyebrow">STEP 03 · BOUNDED SELF-TEST</p>
<h3>&lt;5s Round-Trip &amp; SSH Forwarding</h3>
<p>One-click <code>POST /ext/self-test</code> checks <code>401</code> unauth denial, live <code>echo</code> + <code>windows_status</code> execution, <code>404</code> unknown session IDs, and <code>423</code> pause locks while forwarding Windows <code>ssh-agent</code>.</p>
</article>
</div>
</section>

<section class="portfolio-section" aria-labelledby="ac-tools-title">
<div class="section-heading">
<p class="eyebrow">CAPABILITY SURFACE &amp; HONEST BOUNDARIES</p>
<h2 id="ac-tools-title">26 MCP tools (18 core + 8 toggleable)</h2>
</div>
<div class="methodology-grid">
<article class="methodology-card ac-tier-cobalt">
<p class="eyebrow">CORE · 18 TOOLS</p>
<h3>Host PowerShell, Files, PTY &amp; SSH</h3>
<p>Structured PowerShell 7 execution, encoding-safe whole-disk file inspection/edits, long-lived interactive PTY processes, and named OpenSSH dispatch across lab machines.</p>
</article>
<article class="methodology-card ac-tier-violet">
<p class="eyebrow">TOGGLEABLE · 8 TOOLS</p>
<h3>Computer Use UIA &amp; Screen Capture</h3>
<p>Explicit Kill-Switch &amp; toggle-gated UI Automation inspection, element invocation, keyboard/mouse dispatch, clipboard, and browser launch — strictly for an unlocked interactive Windows session.</p>
</article>
</div>
<p class="course-bridge showcase-boundary"><strong>Operational boundaries:</strong> Toggleable Computer Use tools (8 tools: screenshot, windows, UI tree, mouse, keyboard, clipboard, browser open) require an unlocked interactive logon session; the 18 core PowerShell, file, PTY &amp; SSH tools continue headlessly while connected. Persistent Cloudflare Workers + DO relays avoid Quick Tunnel reboot URL churn, and extension storage never retains API keys or Operator PINs.</p>
</section>'''
    return _page_shell(
        'Agent Continue — Architecture & Setup',
        '6-layer Windows-Linux execution bridge, cross-platform AI connectors, and reboot-resilient extension onboarding.',
        active_nav='showcase',
        path_prefix='',
        stylesheet_href=stylesheet_href,
        demo_script_href=demo_script_href,
        public_release=public_release,
        has_rag_guide=has_rag_guide,
        main_html=main_html,
    )


def render_agent_continue_home(*, public_release=False, stylesheet_href='../style.css',
                               demo_script_href='../portfolio-demo.mjs', has_rag_guide=False,
                               has_agent_continue_blog=False):
    blog_link = '<a href="../agent-continue-blog.html">Engineering Blog →</a>' if has_agent_continue_blog else ''
    main_html = f'''
<section class="personal-hero showcase-hero" aria-labelledby="ac-sub-title">
<div>
<p class="eyebrow">AGENT CONTINUE · PUBLIC EXTENSION PORTAL</p>
<h1 id="ac-sub-title">Agent Continue<span> Home</span></h1>
<p class="hero-intro">Background multi-turn prompt automation and optional Windows + OpenSSH MCP control plane for ChatGPT, Your Dot, Google Gemini, and Anthropic Claude.</p>
<div class="hero-actions">
<a class="primary-link" href="../agent-continue.html">Architecture &amp; Setup Guide <span>→</span></a>
{blog_link}
<a href="privacy.html">Privacy Policy →</a>
<a href="https://github.com/Spartina-Technology/agent-continue">Spartina Repository →</a>
</div>
</div>
</section>
<section class="portfolio-section">
<div class="methodology-grid">
<article class="methodology-card ac-tier-emerald">
<p class="eyebrow">PLATFORMS</p>
<h3>Chrome · Edge · Firefox</h3>
<p>Unified Manifest V3 developer bundle and Chrome Web Store package with EN / 简体中文 switcher and automatic disconnect detection on install or reload.</p>
<div class="methodology-links">
<a href="https://github.com/Spartina-Technology/agent-continue/releases/latest">Latest GitHub Release →</a>
<a href="https://github.com/1235357/agent-continue">Upstream Origin Repo →</a>
</div>
</article>
<article class="methodology-card ac-tier-cobalt">
<p class="eyebrow">DOCUMENTATION &amp; SUPPORT</p>
<h3>Maintainer &amp; Issue Tracker</h3>
<p>Maintained by Zhentong Ye (Northwestern University MSCS). Report issues, inspect release checksums, or read full privacy guarantees.</p>
<div class="methodology-links">
<a href="https://github.com/Spartina-Technology/agent-continue/issues">GitHub Issues →</a>
<a href="privacy.html">Privacy &amp; Data Handling →</a>
<a href="../index.html">Back to Portfolio →</a>
</div>
</article>
</div>
</section>'''
    return _page_shell(
        'Agent Continue — Extension Home',
        'Public extension portal for Agent Continue, Chrome/Edge/Firefox MV3 extension and Windows-Linux MCP bridge.',
        active_nav='home',
        path_prefix='../',
        stylesheet_href=stylesheet_href,
        demo_script_href=demo_script_href,
        public_release=public_release,
        has_rag_guide=has_rag_guide,
        main_html=main_html,
    )


def render_agent_continue_privacy(*, public_release=False, stylesheet_href='../style.css',
                                  demo_script_href='../portfolio-demo.mjs', has_rag_guide=False):
    main_html = '''
<section class="personal-hero showcase-hero" aria-labelledby="ac-priv-title">
<div>
<p class="eyebrow">AGENT CONTINUE · PRIVACY &amp; DATA HANDLING</p>
<h1 id="ac-priv-title">Privacy<span> &amp; Trust</span></h1>
<p class="hero-intro">Local-first processing with zero developer telemetry, zero prompt upload to author servers, and explicit user consent for every optional host and native permission.</p>
<div class="hero-actions">
<a class="primary-link" href="index.html">Extension Portal <span>→</span></a>
<a href="../agent-continue.html">Architecture Showcase →</a>
<a href="https://github.com/Spartina-Technology/agent-continue/blob/main/PRIVACY.md">Canonical PRIVACY.md →</a>
</div>
</div>
</section>
<section class="portfolio-section">
<div class="education-grid showcase-grid-3">
<article class="methodology-card ac-tier-cobalt">
<p class="eyebrow">01 · LOCAL EXTENSION STATE</p>
<h3>No Third-Party Analytics</h3>
<p>Scheduled prompts, queues, templates, and task state remain strictly inside browser extension storage (<code>chrome.storage.local</code> / <code>session</code>) and are never sent to the developer.</p>
</article>
<article class="methodology-card ac-tier-emerald">
<p class="eyebrow">02 · CREDENTIAL BOUNDARY</p>
<h3>Keys Never Saved in Chrome</h3>
<p>OpenAI API keys and Local Operator PINs pass directly to the loopback Windows bridge on <code>127.0.0.1:39140</code> and are never persisted inside extension storage.</p>
</article>
<article class="methodology-card ac-tier-coral">
<p class="eyebrow">03 · EXPLICIT PERMISSIONS</p>
<h3>Optional Host &amp; Tool Scopes</h3>
<p>Gemini, Claude, localhost bridge access, computer-use tools, and keep-awake permissions require explicit user grant and can be revoked anytime via browser extension controls.</p>
</article>
</div>
</section>'''
    return _page_shell(
        'Agent Continue — Privacy & Security',
        'Privacy, data handling, credential boundaries, and optional permissions for Agent Continue.',
        active_nav='privacy',
        path_prefix='../',
        stylesheet_href=stylesheet_href,
        demo_script_href=demo_script_href,
        public_release=public_release,
        has_rag_guide=has_rag_guide,
        main_html=main_html,
    )
