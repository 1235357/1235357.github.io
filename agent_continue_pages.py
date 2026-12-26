"""Dedicated Agent Continue showcase, public extension home, and privacy pages."""
from html import escape
from project_pages import BRAND_MARK_HTML, BRUSH_UNDERLINE_SVG, PAPER_BOOT_SCRIPT, render_main_navigation


def _page_shell(title, description, *, path_prefix='', stylesheet_href='style.css',
                demo_script_href='portfolio-demo.mjs', public_release=False, main_html=''):
    label = 'PERSONAL PORTFOLIO' if public_release else 'LOCAL REVIEW'
    license_link = f' · <a href="{path_prefix}SITE-LICENSE.txt">Site license</a>' if public_release else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light"><meta name="theme-color" content="#fbfaf8">
<title>{escape(title)} — Zhentong Ye</title>
<meta name="description" content="{escape(description, quote=True)}">
{PAPER_BOOT_SCRIPT}
<link rel="stylesheet" href="{escape(stylesheet_href, quote=True)}"></head>
<body class="portfolio-page agent-continue-page">
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header portfolio-header">
<a class="wordmark" href="{path_prefix}index.html">{BRAND_MARK_HTML}<span class="wordmark-text">ZHENTONG YE <span>/ {label}</span></span></a>
{render_main_navigation(path_prefix=path_prefix, current='projects')}</header>
<main class="portfolio-main" id="main-content">{main_html}</main>
<footer class="portfolio-footer">© 2026 Zhentong Ye · <a href="{path_prefix}index.html">Portfolio</a> · <a href="{path_prefix}index.html#universe">3D Universe</a> · <a href="https://1235357.github.io/agent-delivery-handbook/notes/">Engineering Notes</a> · <a href="https://spartina-technology.github.io/agent-continue/">Agent Continue site</a> · <a href="https://github.com/Spartina-Technology/agent-continue">GitHub</a> · <a href="https://github.com/1235357/1235357.github.io">Website source</a>{license_link}<span>Engineering notes.</span></footer>
<script type="module" src="{escape(demo_script_href, quote=True)}"></script></body></html>'''


def render_agent_continue_showcase(*, public_release=False, stylesheet_href='style.css',
                                  demo_script_href='portfolio-demo.mjs',
                                  has_arch_figure=False,
                                  has_agent_continue_blog=False):
    blog_action = '<a href="agent-continue-blog.html">How the self-test works →</a>' if has_agent_continue_blog else ''
    arch_action = '<a href="figures/agent-continue-architecture.html">Follow a request →</a>' if has_arch_figure else ''
    arch_section = '''<section class="portfolio-section" aria-labelledby="ac-arch-title">
<div class="section-heading">
<p class="eyebrow">6-LAYER ARCHITECTURE</p>
<h2 id="ac-arch-title">From browser tab to private Linux machines</h2>
<p>Select a step to follow a request from the browser to Windows. A remote job takes one more trip over SSH.</p>
</div>
<div class="demo-frame-shell showcase-frame-shell">
<iframe title="Agent Continue interactive request path" src="figures/agent-continue-architecture.html?embed=1" loading="lazy"></iframe>
</div>
<div class="project-links showcase-asset-links">
<a href="figures/agent-continue-architecture.html">Open diagram →</a>
<a href="figures/agent-continue-architecture.excalidraw" download>Edit in Excalidraw ↓</a>
<a href="figures/agent-continue-architecture.svg" download="agent-continue-architecture.svg">SVG →</a>
<a href="figures/agent-continue-architecture.drawio" download="agent-continue-architecture.drawio">Draw.io XML →</a>
</div>
</section>''' if has_arch_figure else ''
    main_html = f'''
<section class="personal-hero showcase-hero" aria-labelledby="ac-hero-title">
<div>
<p class="eyebrow">PART III · AGENT CONTINUE v6.7.0</p>
<h1 id="ac-hero-title">Agent <em class="brush-accent">Continue.{BRUSH_UNDERLINE_SVG}</em></h1>
<p class="hero-intro">I started Agent Continue so an AI assistant could run tools on my Windows PC and reach a private Linux machine. I worked with coding agents on the Windows bridge.</p>
<p class="availability">When a task stalls, I can see where it stopped. Did the browser connect? Did Windows accept the key? Did the tool reply?</p>
<div class="hero-actions">
<a class="primary-link" href="https://github.com/Spartina-Technology/agent-continue/releases/latest">Latest release <span>→</span></a>
<a href="https://spartina-technology.github.io/agent-continue/">Agent Continue site →</a>
<a href="projects/agent-continue.html">Project brief →</a>
{arch_action}
</div>
</div>
<aside class="ac-summary-panel">
<p class="eyebrow">AT A GLANCE</p>
<ul class="ac-metric-list">
<li><strong>3 steps</strong><span>Install on Windows, pair the relay, and authorize your AI client</span></li>
<li><strong>26 tools</strong><span>18 core tools for files and commands, plus 8 toggleable desktop tools</span></li>
<li><strong>Pairing</strong><span>A PIN pairs the browser with the Windows app</span></li>
<li><strong>6-layer self-test (L1–L6)</strong><span>Check the browser, device, transport, identity, tools and revocation. Test remote SSH separately.</span></li>
</ul>
</aside>
</section>

{arch_section}''' + '''

<section class="portfolio-section" aria-labelledby="ac-steps-title">
<div class="section-heading">
<p class="eyebrow">ONBOARDING</p>
<h2 id="ac-steps-title">Troubleshoot a Windows connection</h2>
<div class="project-links showcase-asset-links">
''' + blog_action + '''
<a href="agent-continue/index.html">Extension home →</a>
<a href="agent-continue/privacy.html">Privacy →</a>
</div>
</div>
<div class="education-grid showcase-grid-3">
<article class="methodology-card ac-tier-cobalt">
<p class="eyebrow">01 · DIAGNOSE</p>
<h3>Check the exact layer</h3>
<p>A missing app, a broken relay and an expired pairing key each call for a different fix.</p>
</article>
<article class="methodology-card ac-tier-emerald">
<p class="eyebrow">02 · CONNECT</p>
<h3>Persistent relay or tunnel</h3>
<p>The relay carries requests to Windows. ChatGPT and OpenAI Your Dot (ChatGPT's cloud desktop agent) can also connect through the OpenAI tunnel.</p>
</article>
<article class="methodology-card ac-tier-coral">
<p class="eyebrow">03 · VERIFY</p>
<h3>Look for a reply</h3>
<p>The self-test asks Windows to echo a message. It also checks that Windows rejects a request with no authorization.</p>
<details><summary>Response codes</summary><code>POST /ext/self-test</code> checks for 401 without authorization, 404 for a missing session and 423 while paused.</details>
</article>
</div>
</section>

<section class="portfolio-section" aria-labelledby="ac-tools-title">
<div class="section-heading">
<p class="eyebrow">CAPABILITIES</p>
<h2 id="ac-tools-title">What works when Windows is locked?</h2>
</div>
<div class="methodology-grid">
<article class="methodology-card ac-tier-cobalt">
<p class="eyebrow">18 CORE TOOLS</p>
<h3>Shell, files, terminals &amp; SSH</h3>
<p>A command can keep running while the screen is locked. The agent can read a log or check a remote job through SSH.</p>
</article>
<article class="methodology-card ac-tier-violet">
<p class="eyebrow">8 TOGGLEABLE TOOLS</p>
<h3>Desktop clicks &amp; screen reading</h3>
<p>The agent needs an unlocked desktop to read a window or click a button. You can switch those controls off.</p>
</article>
</div>
<p class="course-bridge showcase-boundary">I created Agent Continue at Spartina Technology.</p>
</section>'''
    return _page_shell(
        'Agent Continue — Architecture & Setup',
        'Browser scheduling, Windows bridge diagnostics and optional SSH connections.',
        path_prefix='',
        stylesheet_href=stylesheet_href,
        demo_script_href=demo_script_href,
        public_release=public_release,
        main_html=main_html,
    )


def render_agent_continue_home(*, public_release=False, stylesheet_href='../style.css',
                               demo_script_href='../portfolio-demo.mjs',
                               has_agent_continue_blog=False):
    blog_link = '<a href="../agent-continue-blog.html">How the self-test works →</a>' if has_agent_continue_blog else ''
    main_html = f'''
<section class="personal-hero showcase-hero" aria-labelledby="ac-sub-title">
<div>
<p class="eyebrow">AGENT CONTINUE · EXTENSION PORTAL</p>
<h1 id="ac-sub-title">Agent Continue <em class="brush-accent">Home{BRUSH_UNDERLINE_SVG}</em></h1>
<p class="hero-intro">Run multi-step prompts across ChatGPT, Gemini, and Claude, with an optional local bridge to Windows tools and private Linux hosts.</p>
<div class="hero-actions">
<a class="primary-link" href="../agent-continue.html">Architecture &amp; Setup <span>→</span></a>
<a href="https://spartina-technology.github.io/agent-continue/">Agent Continue site →</a>
{blog_link}
<a href="privacy.html">Privacy Policy →</a>
<a href="https://github.com/Spartina-Technology/agent-continue">GitHub →</a>
</div>
</div>
</section>
<section class="portfolio-section">
<div class="methodology-grid">
<article class="methodology-card ac-tier-emerald">
<p class="eyebrow">PLATFORMS</p>
<h3>Chrome · Edge · Firefox</h3>
<p>One browser extension package (MV3) with English/Chinese controls and automatic disconnect detection.</p>
<div class="methodology-links">
<a href="https://spartina-technology.github.io/agent-continue/">Product Site →</a>
<a href="https://github.com/Spartina-Technology/agent-continue/releases/latest">Latest Release →</a>
<a href="https://github.com/1235357/agent-continue">Upstream Repo →</a>
</div>
</article>
<article class="methodology-card ac-tier-cobalt">
<p class="eyebrow">SUPPORT</p>
<h3>Maintainer &amp; Issues</h3>
<p>Maintained by Zhentong Ye (Northwestern MSCS). File bugs, inspect checksums, or audit privacy guarantees.</p>
<div class="methodology-links">
<a href="https://github.com/Spartina-Technology/agent-continue/issues">GitHub Issues →</a>
<a href="privacy.html">Privacy &amp; Data →</a>
<a href="../index.html">Portfolio →</a>
</div>
</article>
</div>
</section>'''
    return _page_shell(
        'Agent Continue — Extension Home',
        'Public extension portal for Agent Continue MV3 extension and Windows-Linux MCP bridge.',
        path_prefix='../',
        stylesheet_href=stylesheet_href,
        demo_script_href=demo_script_href,
        public_release=public_release,
        main_html=main_html,
    )


def render_agent_continue_privacy(*, public_release=False, stylesheet_href='../style.css',
                                  demo_script_href='../portfolio-demo.mjs'):
    main_html = f'''
<section class="personal-hero showcase-hero" aria-labelledby="ac-priv-title">
<div>
<p class="eyebrow">AGENT CONTINUE · PRIVACY</p>
<h1 id="ac-priv-title">Privacy <em class="brush-accent">&amp; Trust{BRUSH_UNDERLINE_SVG}</em></h1>
<p class="hero-intro">When you send a prompt, it goes to the AI service you chose. Agent Continue stores the queue in your browser.</p>
<div class="hero-actions">
<a class="primary-link" href="index.html">Extension Portal <span>→</span></a>
<a href="https://spartina-technology.github.io/agent-continue/">Agent Continue site →</a>
<a href="../agent-continue.html">Architecture Showcase →</a>
<a href="https://github.com/Spartina-Technology/agent-continue/blob/main/PRIVACY.md">Canonical PRIVACY.md →</a>
</div>
</div>
</section>
<section class="portfolio-section">
<div class="education-grid showcase-grid-3">
<article class="methodology-card ac-tier-cobalt">
<p class="eyebrow">01 · LOCAL STATE</p>
<h3>No Analytics</h3>
<p>The extension saves your queue and templates in browser storage. It has no developer server that collects them.</p>
</article>
<article class="methodology-card ac-tier-emerald">
<p class="eyebrow">02 · CREDENTIALS</p>
<h3>No Keys in Chrome</h3>
<p>API keys and Operator PINs pass straight to loopback <code>127.0.0.1:39140</code> and are never saved in extension storage.</p>
</article>
<article class="methodology-card ac-tier-coral">
<p class="eyebrow">03 · PERMISSIONS</p>
<h3>Explicit Scopes</h3>
<p>Host access, localhost bridge, computer-use tools, and keep-awake require explicit grant and can be revoked anytime.</p>
</article>
</div>
</section>'''
    return _page_shell(
        'Agent Continue — Privacy & Security',
        'Privacy, credential boundaries, and optional permissions for Agent Continue.',
        path_prefix='../',
        stylesheet_href=stylesheet_href,
        demo_script_href=demo_script_href,
        public_release=public_release,
        main_html=main_html,
    )
