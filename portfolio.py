"""Public personal homepage; authored copy is separate from the static builder."""
from html import escape


def render_home(profile, *, public_release=False, stylesheet_href='style.css', demo_script_href='portfolio-demo.mjs',
                has_rag_guide=False):
    def text(value):
        return escape(value, quote=True)

    def links(items):
        return ''.join(f'<a href="{text(item["href"])}">{text(item["label"])} →</a>'
                       for item in items)

    def project_card(project, number):
        contributions = ''.join(f'<p>{text(item)}</p>' for item in project['details'])
        stack = ''.join(f'<span>{text(item)}</span>' for item in project['stack'])
        visible_links = project.get('featured_links', project['links'])
        resources = [item for item in project['links'] if item not in visible_links]
        return f'''<article class="portfolio-project" id="{text(project['id'])}">
<div class="project-heading"><span class="project-number">{number:02d}</span><p class="eyebrow">{text(project['category'])}</p></div>
<div class="project-copy"><h3>{text(project['title'])}</h3>
<p class="project-summary">{text(project.get('summary', project['description']))}</p>
<p class="project-phase">{text(project['phase'])}</p>
<div class="project-links">{links(visible_links)}</div>
<details class="contribution-record"><summary aria-label="My role &amp; results — {text(project['title'])}">My role &amp; results</summary>
<p class="project-role">{text(project['role'])}<br>{text(project['period'])}</p>
<p>{text(project['description'])}</p>{contributions}
<div class="technology-list" aria-label="Project technologies">{stack}</div>
<div class="project-resources">{links(resources)}</div></details></div></article>'''

    by_id = {project['id']: project for project in profile['projects']}
    selected_ids = profile.get('selected_projects', list(by_id)[:3])
    selected = [by_id[identifier] for identifier in selected_ids]
    more = [project for project in profile['projects'] if project['id'] not in selected_ids]
    selected_cards = ''.join(project_card(project, number) for number, project in enumerate(selected, 1))
    more_cards = ''.join(project_card(project, number) for number, project in enumerate(more, len(selected) + 1))
    more_projects = f'''<details class="more-projects"><summary>Explore {len(more)} more projects <span>Research prototypes, multi-agent systems, MCP tools &amp; course projects</span></summary>
<div class="project-list more-project-list">{more_cards}</div></details>''' if more else ''
    release_highlight = profile.get('release_highlight')
    flagship = profile.get('flagship_system')
    release_html = (f'<p>Open-source release · {links([release_highlight])}</p>'
                    if (release_highlight and not flagship) else '')
    flagship_html = ''
    if flagship:
        flagship_points = ''.join(f'<li>{text(point)}</li>' for point in flagship.get('highlights', []))
        flagship_stack = ''.join(f'<span>{text(item)}</span>' for item in flagship.get('stack', []))
        flagship_link_items = list(flagship.get('links', []))
        if release_highlight and all(item['href'] != release_highlight['href'] for item in flagship_link_items):
            flagship_link_items.append(release_highlight)
        flagship_links = links(flagship_link_items)
        flagship_html = f'''<section id="agent-continue" class="portfolio-section flagship-section" aria-labelledby="flagship-title">
<div class="section-heading"><p class="eyebrow">{text(flagship.get('eyebrow', 'OPEN-SOURCE SYSTEM'))}</p>
<h2 id="flagship-title">{text(flagship['title'])}</h2>
<p>{text(flagship['summary'])}</p></div>
<div class="flagship-card">
<p class="project-phase flagship-phase">{text(flagship.get('phase', ''))}</p>
<ul class="flagship-highlights">{flagship_points}</ul>
<div class="technology-list" aria-label="Agent Continue stack">{flagship_stack}</div>
<div class="project-links flagship-links">{flagship_links}</div>
</div></section>'''
    education = ''.join(f'''<article><p class="eyebrow">{text(item['period'])}</p>
<h3>{text(item['school'])}</h3><p>{text(item['degree'])}</p>
<details class="academic-record"><summary aria-label="Coursework &amp; academic details — {text(item['school'])}">Coursework &amp; academic details</summary><p class="secondary">{text(item['detail'])}</p></details></article>'''
                        for item in profile['education'])
    skills = ''.join(f'<article><h3>{text(item["title"])}</h3><p>{text(item["text"])}</p></article>'
                     for item in profile['skills'])
    methodology = profile.get('methodology')
    methodology_html = ''
    methodology_bridge = ''
    if methodology:
        methodology_bridge = '<p>Practice grounded in my <a href="#methodology">learning &amp; engineering methodology</a>.</p>'
        layers = ''.join(f'''<article class="methodology-card"><p class="eyebrow">{text(item['label'])}</p>
<h3>{text(item['title'])}</h3><p>{text(item['text'])}</p>
<p class="methodology-practice">{text(item['practice'])}</p>
<div class="methodology-links">{links(item['links'])}</div></article>'''
                         for item in methodology['layers'])
        steps = ''.join(f'<li><h3>{text(item["title"])}</h3><p>{text(item["text"])}</p></li>'
                        for item in methodology['steps'])
        repository = methodology.get('repository')
        repository_link = (f'<div class="methodology-links">{links([repository])}</div>'
                           if repository else '')
        methodology_html = f'''<section id="methodology" class="portfolio-section methodology-section" aria-labelledby="methodology-title">
<div class="section-heading"><p class="eyebrow">HOW I WORK</p><h2 id="methodology-title">{text(methodology['title'])}</h2>
<p>{text(methodology['intro'])}</p></div>
<details class="methodology-details"><summary>Explore my learning and engineering approach</summary>
<div class="methodology-grid">{layers}</div>
<h3 class="methodology-cycle-title">My working cycle</h3><ol class="methodology-cycle">{steps}</ol>
<p class="methodology-boundary">{text(methodology['boundary'])}</p>{repository_link}</details></section>'''
    label = 'PERSONAL PORTFOLIO' if public_release else 'LOCAL REVIEW'
    license_link = ' · <a href="SITE-LICENSE.txt">Site license</a>' if public_release else ''
    portrait = profile['portrait']
    demos = profile['demos']
    demo_choices = ''.join(f'<button type="button" data-demo-id="{text(item["id"])}" data-demo-src="{text(item["src"])}" '
        f'data-demo-title="{text(item["title"])}" '
        f'data-demo-subtitle="{text(item.get("subtitle", ""))}" aria-pressed="{"true" if number == 0 else "false"}" '
        f'aria-controls="project-demo">{text(item.get("tab_label", item["title"]))}</button>'
        for number, item in enumerate(demos))
    if len(demos) == 1:
        demo_choices = ''
    switcher_html = f'<div class="demo-switcher" role="group" aria-label="Switch workspace">{demo_choices}</div>' if demo_choices else ''
    rag_guide_nav = '<a href="browser-rag/index.html">RAG guide</a>' if has_rag_guide else ''
    return f'''<!doctype html>
<html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light"><meta name="theme-color" content="#f7f8fa">
<title>{text(profile['name'])} — AI projects &amp; engineering</title>
<meta name="description" content="Northwestern MSCS student. AI engineering, multimodal research, interactive financial RAG and a continuing project journal.">
<link rel="stylesheet" href="{text(stylesheet_href)}"></head><body class="portfolio-page">
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header portfolio-header"><a class="wordmark" href="index.html">ZHENTONG YE <span>/ {label}</span></a>
<nav aria-label="Main navigation"><a href="#projects">Work</a><a href="agent-continue.html">Agent Continue</a><a href="journal.html">Journal</a>{rag_guide_nav}<a href="#demo">RAG lab</a><div class="appearance-controls" aria-label="Accent color"><span class="accent-dots" role="group" aria-label="Accent color"><button type="button" class="accent-dot accent-dot-cobalt" data-accent-pick="cobalt" aria-pressed="true" aria-label="Cobalt accent" title="Cobalt"></button><button type="button" class="accent-dot accent-dot-emerald" data-accent-pick="emerald" aria-pressed="false" aria-label="Emerald accent" title="Emerald"></button><button type="button" class="accent-dot accent-dot-coral" data-accent-pick="coral" aria-pressed="false" aria-label="Coral accent" title="Coral"></button><button type="button" class="accent-dot accent-dot-violet" data-accent-pick="violet" aria-pressed="false" aria-label="Violet accent" title="Violet"></button></span></div></nav></header>
<main class="portfolio-main" id="main-content">
<section class="personal-hero" aria-labelledby="personal-title">
<div><p class="eyebrow">NORTHWESTERN MSCS / {text(profile['location']).upper()}</p>
<h1 id="personal-title">Zhentong<br><span>(Tony) Ye.</span></h1><p class="hero-intro">{text(profile['intro'])}</p>
<p class="availability">{text(profile['availability'])}</p>
<div class="hero-actions"><a class="primary-link" href="#projects">Explore my work <span>↓</span></a><a href="#demo">Try the RAG lab ↓</a></div></div>
<figure class="portrait-card"><a href="{text(portrait['profile'])}" aria-label="Visit Zhentong Ye on LinkedIn">
<img class="portrait-photo" src="{text(portrait['src'])}" width="2048" height="2048" alt="Portrait of Zhentong Ye" decoding="async"></a>
<figcaption><span>Zhentong / Evanston</span><a href="{text(portrait['profile'])}">LinkedIn →</a></figcaption></figure></section>
<section id="projects" class="portfolio-section selected-work" aria-labelledby="projects-title"><div class="section-heading"><p class="eyebrow">SELECTED WORK</p><h2 id="projects-title">Projects &amp; research</h2><p>Retrieval systems, multimodal research and applied AI.</p>{release_html}</div><div class="project-list selected-project-list">{selected_cards}</div>{more_projects}</section>
{flagship_html}
{methodology_html}
<section id="background" class="portfolio-section background-section" aria-labelledby="background-title"><div class="section-heading"><p class="eyebrow">BACKGROUND</p><h2 id="background-title">Education &amp; practice</h2>{methodology_bridge}</div><div class="education-grid">{education}</div>
<details class="background-more"><summary>Engineering toolkit <span>Models, interfaces &amp; evaluation</span></summary><div class="skills-grid">{skills}</div>
<p class="course-bridge">My RAG journal connects this work to language-model computation, agent workflows, scalable service boundaries and software design. Course connections describe what I am studying and applying as I build.</p></details></section>
<section class="demo-stage" id="demo" aria-labelledby="demo-title"><div class="demo-stage-head"><p class="eyebrow">INTERACTIVE WORKSPACES</p><h2 id="demo-title">{text(demos[0]['title'])}</h2><p class="demo-stage-subtitle">{text(demos[0].get('subtitle', 'Ask your PDF a question. Follow the evidence on your device.'))}</p></div>
<div class="demo-tabs" role="region" aria-label="Workspace controls">{switcher_html}<div class="demo-actions"><button class="demo-expand-button" type="button" aria-controls="project-demo" aria-expanded="false" hidden>Expand workspace</button><a class="demo-fullscreen-link" href="{text(demos[0]['src'])}" target="_blank" rel="noopener">Open in a full page →</a></div><p class="demo-expand-status" role="status" aria-live="polite"></p></div>
<div class="demo-frame-shell" data-demo-id="{text(demos[0]['id'])}"><iframe id="project-demo" title="{text(demos[0]['title'])} browser lab" src="{text(demos[0]['src'])}" loading="lazy" allow="webgpu; fullscreen"></iframe></div>
</section>
</main><footer class="portfolio-footer">© 2026 Zhentong Ye · <a href="https://github.com/1235357/1235357.github.io">Website source</a> · <a href="{text(portrait['profile'])}">LinkedIn</a>{license_link}<span>Learning in public. Building with evidence.</span></footer><script type="module" src="{text(demo_script_href)}"></script></body></html>'''
