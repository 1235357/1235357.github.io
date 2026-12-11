// Keep the selected project in one native frame; changing it releases that page.
const stage = document.querySelector('.demo-stage');
const frame = stage?.querySelector('#project-demo');
const frameShell = frame?.closest?.('.demo-frame-shell') ?? null;
const fullPage = stage?.querySelector('.demo-fullscreen-link');
const demoTitle = stage?.querySelector('#demo-title');
const demoSubtitle = stage?.querySelector('.demo-stage-subtitle');
const choices = [...(stage?.querySelectorAll?.('[data-demo-src]') ?? [])];
const expand = stage?.querySelector('.demo-expand-button');
const expandStatus = stage?.querySelector('.demo-expand-status');

const DEFAULT_SHELL_HEIGHTS = new Map([
  ['nvidia-rag', 1480],
  ['rag-notebook', 1680],
  ['systems-lab', 1420],
  ['agent-continue', 720],
  ['forge-docs', 480],
]);
const shellHeights = new WeakMap();
const canInspectManagedFrames = typeof document.querySelectorAll === 'function'
  && typeof window?.addEventListener === 'function';
const canEnhanceReading = typeof document.createElement === 'function'
  && canInspectManagedFrames;

const calibratedHeightFor = (iframe, fallbackId = '') => {
  const demoId = fallbackId || iframe?.closest?.('.demo-frame-shell')?.dataset?.demoId || '';
  if (DEFAULT_SHELL_HEIGHTS.has(demoId)) return DEFAULT_SHELL_HEIGHTS.get(demoId);
  try {
    const pathname = new URL(iframe?.src || '', window.location.href).pathname;
    if (pathname.endsWith('forge-docs-workflow.html')) return 480;
    if (pathname.endsWith('agent-continue-architecture.html')) return 720;
    if (pathname.endsWith('notebook.html')) return 1680;
    if (pathname.endsWith('systems-lab.html')) return 1420;
    if (pathname.endsWith('inspector.html')) return 1480;
  } catch {}
  return 720;
};

let fallbackExpanded = false;
const isStageExpanded = () => Boolean(stage && (document.fullscreenElement === stage || fallbackExpanded));

const applyShellHeight = (shell, height) => {
  if (!shell || !Number.isFinite(height) || height <= 0) return;
  const next = Math.max(320, Math.ceil(height));
  shellHeights.set(shell, next);
  if (isStageExpanded() && shell === frameShell) return;
  if (shell.style) shell.style.height = `${next}px`;
};

const measureSameOriginFrame = iframe => {
  if (!canInspectManagedFrames) return;
  const shell = iframe?.closest?.('.demo-frame-shell');
  if (!shell || (isStageExpanded() && shell === frameShell)) return;
  try {
    const doc = iframe.contentDocument;
    if (!doc) return;
    const innerShell = doc.querySelector('.shell');
    if (innerShell) {
      const cs = iframe.contentWindow?.getComputedStyle(doc.body);
      const pad = cs ? (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0) : 24;
      applyShellHeight(shell, innerShell.getBoundingClientRect().height + pad + 4);
      return;
    }
    const main = doc.querySelector('main');
    const footer = doc.querySelector('footer');
    if (main) {
      const footerH = footer && iframe.contentWindow?.getComputedStyle(footer).display !== 'none'
        ? footer.getBoundingClientRect().height + 16
        : 0;
      applyShellHeight(shell, main.getBoundingClientRect().bottom + footerH + 12);
      return;
    }
    const bodyH = doc.body?.scrollHeight || doc.documentElement?.scrollHeight;
    if (bodyH) applyShellHeight(shell, bodyH);
  } catch {}
};

// Single Qingzhi light theme: clear legacy overrides.
if (document.documentElement?.dataset && canInspectManagedFrames) {
  try {
    if (typeof localStorage !== 'undefined') {
      localStorage.removeItem('portfolioTheme');
      localStorage.removeItem('portfolioAccent');
    }
  } catch {}
  delete document.documentElement.dataset.theme;
  delete document.documentElement.dataset.accent;
}

// Project card headers use zero-CPU static Sunlit Paper Swiss dot-matrix CSS art (no canvas loop).

// Smoothly resize same-origin demo/showcase shells via postMessage and load fallback.
if (canInspectManagedFrames) {
  const managedIframes = [...document.querySelectorAll('.demo-frame-shell iframe')];
  for (const iframe of managedIframes) {
    iframe.addEventListener('load', () => {
      measureSameOriginFrame(iframe);
    });
    if (iframe.contentDocument?.readyState === 'complete') {
      measureSameOriginFrame(iframe);
    }
  }

  window.addEventListener('message', event => {
    if (event.origin !== window.location.origin) return;
    const data = event.data;
    if (!data || data.type !== 'portfolio-frame-height') return;
    if (!Number.isFinite(data.height) || data.height <= 0) return;
    const target = managedIframes.find(iframe => iframe.contentWindow === event.source);
    if (!target) return;
    applyShellHeight(target.closest?.('.demo-frame-shell'), data.height);
  });
}

// Expand the existing document, so its PDF, workers and accepted records stay
// in the same session. Browser Escape and this button both exit fullscreen or
// the seamless in-window viewport fallback (webviews, iOS Safari, headless Chromium).
if (expand && stage && (canInspectManagedFrames || (typeof stage.requestFullscreen === 'function' && document.fullscreenEnabled))) {
  expand.hidden = false;
  let pending = false;
  const updateExpansion = () => {
    if (document.fullscreenElement === stage) fallbackExpanded = false;
    const expanded = isStageExpanded();
    if (canInspectManagedFrames) {
      stage.classList?.toggle?.('is-expanded', fallbackExpanded);
      if (document.body?.style) document.body.style.overflow = fallbackExpanded ? 'hidden' : '';
    }
    expand.textContent = expanded ? 'Exit expanded workspace' : 'Expand workspace';
    expand.setAttribute('aria-expanded', String(expanded));
    if (frameShell?.style) {
      if (expanded) frameShell.style.height = '';
      else if (shellHeights.has(frameShell)) frameShell.style.height = `${shellHeights.get(frameShell)}px`;
      else measureSameOriginFrame(frame);
    }
  };
  const collapseFallback = () => {
    if (!fallbackExpanded) return;
    fallbackExpanded = false;
    updateExpansion();
  };
  document.addEventListener('fullscreenchange', updateExpansion);
  if (canInspectManagedFrames) {
    const onEscape = event => {
      if (event?.key === 'Escape' && fallbackExpanded) {
        event.preventDefault?.();
        collapseFallback();
      }
    };
    window.addEventListener('keydown', onEscape);
    const bindFrameEscape = () => {
      try {
        frame?.contentWindow?.removeEventListener?.('keydown', onEscape);
        frame?.contentWindow?.addEventListener?.('keydown', onEscape);
      } catch {}
    };
    frame?.addEventListener?.('load', bindFrameEscape);
    bindFrameEscape();
  }
  expand.addEventListener('click', async () => {
    expandStatus.textContent = '';
    if (canInspectManagedFrames) {
      if (document.fullscreenElement === stage || fallbackExpanded) {
        fallbackExpanded = false;
        updateExpansion();
        if (document.fullscreenElement === stage) {
          Promise.resolve(document.exitFullscreen?.()).catch(() => {});
        }
      } else {
        fallbackExpanded = true;
        updateExpansion();
        if (typeof stage.requestFullscreen === 'function' && document.fullscreenEnabled) {
          try {
            Promise.resolve(stage.requestFullscreen()).then(() => updateExpansion(), () => {});
          } catch {}
        }
      }
      return;
    }
    if (pending) return;
    pending = true;
    try {
      if (document.fullscreenElement === stage) await document.exitFullscreen();
      else await stage.requestFullscreen();
    } catch {
      expandStatus.textContent = 'This browser could not expand the workspace. Use Open in a full page.';
    } finally {
      pending = false;
      updateExpansion();
    }
  });
  updateExpansion();
}

for (const choice of choices) {
  choice.addEventListener('click', () => {
    const source = new URL(choice.dataset.demoSrc, window.location.href);
    if (source.origin !== window.location.origin || !['http:', 'https:'].includes(source.protocol)) return;
    const isInteractiveFigure = source.pathname.includes('/figures/') && !source.pathname.endsWith('.archify.html');
    if (isInteractiveFigure) {
      source.searchParams.delete('theme');
      source.searchParams.delete('accent');
    }
    const demoId = choice.dataset.demoId || '';
    if (frameShell) {
      if (demoId && frameShell.dataset) frameShell.dataset.demoId = demoId;
      applyShellHeight(frameShell, calibratedHeightFor(frame, demoId));
    }
    if (frame.src !== source.href) frame.src = source.href;
    else measureSameOriginFrame(frame);
    frame.title = `${choice.dataset.demoTitle} browser lab`;
    if (demoTitle && choice.dataset.demoTitle) demoTitle.textContent = choice.dataset.demoTitle;
    if (demoSubtitle && choice.dataset.demoSubtitle) demoSubtitle.textContent = choice.dataset.demoSubtitle;
    const standaloneUrl = new URL(source.href);
    if (isInteractiveFigure) standaloneUrl.searchParams.delete('embed');
    fullPage.href = standaloneUrl.href;
    for (const item of choices) item.setAttribute('aria-pressed', String(item === choice));
  });
}

// Reading progress, section navigation, and SVG lightbox.
if (canEnhanceReading) {
  const isReadingPage = document.body?.classList?.contains('reading-page');
  const caseOutline = document.querySelector('.case-reading-nav');
  const outlineLinks = [...document.querySelectorAll(
    '.reading-toc a[href^="#"], .mobile-outline > nav a[href^="#"], .case-reading-nav a[href^="#"]'
  )];

  if (isReadingPage && (outlineLinks.length > 0 || document.querySelector('.docs-tree') || document.querySelector('.mobile-outline'))) {
    const bar = document.createElement('div');
    bar.className = 'reading-progress';
    bar.setAttribute('aria-hidden', 'true');
    const fill = document.createElement('div');
    fill.className = 'reading-progress-fill';
    bar.append(fill);
    document.body.prepend(bar);

    let scrollRaf = 0;
    const syncProgress = () => {
      scrollRaf = 0;
      const docEl = document.documentElement;
      const maxScroll = Math.max(1, (docEl?.scrollHeight || 0) - (window.innerHeight || 0));
      const ratio = Math.min(1, Math.max(0, (window.scrollY || 0) / maxScroll));
      fill.style.setProperty('--progress', ratio.toFixed(4));
    };
    const requestProgressSync = () => {
      if (!scrollRaf && typeof window.requestAnimationFrame === 'function') {
        scrollRaf = window.requestAnimationFrame(syncProgress);
      } else if (!scrollRaf) {
        syncProgress();
      }
    };
    window.addEventListener('scroll', requestProgressSync, { passive: true });
    window.addEventListener('resize', requestProgressSync, { passive: true });
    syncProgress();
  }

  if (outlineLinks.length > 0) {
    const headingFor = link => document.getElementById(decodeURIComponent(link.hash.slice(1)));
    const activeChapters = [...document.querySelectorAll('.docs-tree [data-doc-key][aria-current="page"]')];
    const mobileLocation = document.querySelector('[data-reading-location]');
    const sectionLinks = new Map();
    const chapterLinks = new Map();
    for (const link of outlineLinks) {
      const heading = headingFor(link);
      if (!heading) continue;
      if (!sectionLinks.has(heading)) sectionLinks.set(heading, []);
      sectionLinks.get(heading).push(link);
    }
    for (const chapter of activeChapters) {
      // At widths with an inline outline, showing that same list again inside the
      // mobile drawer would duplicate the visitor's current location.
      if (!chapter.closest('.reading-sidebar')) continue;
      const trail = document.createElement('ul');
      trail.className = 'docs-active-trail';
      trail.setAttribute('aria-label', 'Current chapter sections');
      for (const heading of sectionLinks.keys()) {
        if (heading.tagName !== 'H2') continue;
        const item = document.createElement('li');
        const link = document.createElement('a');
        link.href = '#' + encodeURIComponent(heading.id);
        link.textContent = heading.textContent.trim();
        item.append(link);
        trail.append(item);
        chapterLinks.set(heading, link);
      }
      if (trail.childElementCount) chapter.after(trail);
    }

    const headings = [...sectionLinks.keys()];
    const markCurrent = (link, current) => {
      link.classList.toggle('is-active', current);
      if (current) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    };
    let currentHeading;
    let scheduled = false;
    const syncOutline = () => {
      scheduled = false;
      let section = headings[0];
      let chapter = headings.find(heading => heading.tagName === 'H2');
      const readingLine = Math.min(160, window.innerHeight / 3);
      for (const heading of headings) {
        if (heading.getBoundingClientRect().top > readingLine) break;
        section = heading;
        if (heading.tagName === 'H2') chapter = heading;
      }
      if (window.scrollY > 0
          && window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2) {
        section = headings.at(-1);
        if (caseOutline || section?.tagName === 'H2') chapter = section;
        else chapter = headings.findLast(heading => heading.tagName === 'H2');
      }
      if (!section || currentHeading === section) return;
      const wasReading = Boolean(currentHeading);
      currentHeading = section;
      if (mobileLocation) {
        mobileLocation.textContent = section.textContent.trim();
        mobileLocation.hidden = !mobileLocation.textContent;
      }
      for (const [heading, links] of sectionLinks) {
        for (const link of links) markCurrent(link, heading === section);
      }
      for (const [heading, link] of chapterLinks) markCurrent(link, heading === chapter);
      for (const link of activeChapters) {
        const branch = link.closest('.docs-pillar');
        const exploring = branch?.parentElement?.querySelector('.docs-pillar[open]');
        if (wasReading && branch && !exploring?.contains(document.activeElement)) branch.open = true;
      }
      for (const link of [chapterLinks.get(chapter), ...sectionLinks.get(section)]) {
        const rail = link?.closest('.docs-tree-scroll, .reading-toc, .case-reading-nav');
        if (!rail?.clientHeight || !link.getClientRects().length) continue;
        const bounds = rail.getBoundingClientRect();
        const position = link.getBoundingClientRect();
        if (rail === caseOutline) {
          if (position.left < bounds.left) rail.scrollLeft += position.left - bounds.left - 8;
          else if (position.right > bounds.right) rail.scrollLeft += position.right - bounds.right + 8;
        } else if (position.top < bounds.top) {
          rail.scrollTop += position.top - bounds.top - 8;
        } else if (position.bottom > bounds.bottom) {
          rail.scrollTop += position.bottom - bounds.bottom + 8;
        }
      }
    };
    const scheduleOutline = () => {
      if (scheduled) return;
      scheduled = true;
      window.requestAnimationFrame(syncOutline);
    };
    window.addEventListener('scroll', scheduleOutline, { passive: true });
    window.addEventListener('resize', scheduleOutline, { passive: true });
    window.addEventListener('hashchange', scheduleOutline);
    window.addEventListener('pageshow', scheduleOutline);
    window.addEventListener('load', scheduleOutline, { once: true });
    scheduleOutline();
  }

  const kunlingFigures = [...document.querySelectorAll('.kunling-figure')];
  if (kunlingFigures.length > 0) {
    const dialog = document.createElement('dialog');
    dialog.className = 'diagram-lightbox';
    dialog.setAttribute('aria-label', 'Enlarged diagram viewer');

    const head = document.createElement('div');
    head.className = 'diagram-lightbox-head';
    const titleEl = document.createElement('p');
    titleEl.className = 'diagram-lightbox-title';
    const actionsEl = document.createElement('div');
    actionsEl.className = 'diagram-lightbox-actions';

    const scaleBtn = document.createElement('button');
    scaleBtn.type = 'button';
    scaleBtn.textContent = 'Actual size (100%)';

    const svgLink = document.createElement('a');
    svgLink.textContent = 'Open SVG →';
    svgLink.target = '_blank';
    svgLink.rel = 'noopener';

    const drawioLink = document.createElement('a');
    drawioLink.textContent = 'Download .drawio →';

    const diagramsNetLink = document.createElement('a');
    diagramsNetLink.textContent = 'Open in draw.io →';
    diagramsNetLink.target = '_blank';
    diagramsNetLink.rel = 'noopener';

    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'is-primary';
    closeBtn.textContent = 'Close (Esc)';

    actionsEl.append(scaleBtn, svgLink, drawioLink, diagramsNetLink, closeBtn);
    head.append(titleEl, actionsEl);

    const stageEl = document.createElement('div');
    stageEl.className = 'diagram-lightbox-stage';
    const stageImg = document.createElement('img');
    stageEl.append(stageImg);

    const capEl = document.createElement('p');
    capEl.className = 'diagram-lightbox-caption';

    dialog.append(head, stageEl, capEl);
    document.body.append(dialog);

    let lastTrigger = null;
    const setActualSize = on => {
      stageEl.classList.toggle('is-actual-size', on);
      scaleBtn.textContent = on ? 'Fit to screen' : 'Actual size (100%)';
    };
    scaleBtn.addEventListener('click', () => setActualSize(!stageEl.classList.contains('is-actual-size')));
    const closeLightbox = () => {
      if (dialog.open && typeof dialog.close === 'function') dialog.close();
    };
    closeBtn.addEventListener('click', closeLightbox);
    dialog.addEventListener('click', event => {
      if (event.target === dialog) closeLightbox();
    });
    dialog.addEventListener('close', () => {
      setActualSize(false);
      lastTrigger?.focus?.();
      lastTrigger = null;
    });

    const openLightbox = (img, captionText, drawioHref, triggerEl) => {
      lastTrigger = triggerEl || img;
      const src = img.getAttribute('src') || img.src || '';
      stageImg.src = src;
      stageImg.alt = img.getAttribute('alt') || 'Enlarged architecture diagram';
      titleEl.textContent = img.getAttribute('alt') || 'Architecture Diagram';
      capEl.textContent = captionText || '';
      capEl.hidden = !captionText;
      const isPng = /\.png(?:$|\?)/i.test(src);
      svgLink.href = src;
      svgLink.textContent = isPng ? 'Open full-resolution paper figure (PNG) →' : 'Open full-size SVG →';
      if (drawioHref) {
        const cleanDrawio = drawioHref.replace(/^(\.\.\/)+/, '');
        drawioLink.href = drawioHref;
        drawioLink.setAttribute('download', cleanDrawio.split('/').pop() || 'diagram.drawio');
        drawioLink.hidden = false;
        diagramsNetLink.href = `https://app.diagrams.net/?splash=0&url=${encodeURIComponent(`https://1235357.github.io/${cleanDrawio}`)}`;
        diagramsNetLink.hidden = false;
      } else {
        drawioLink.hidden = true;
        diagramsNetLink.hidden = true;
      }
      setActualSize(false);
      if (typeof dialog.showModal === 'function') dialog.showModal();
    };

    for (const fig of kunlingFigures) {
      const frame = fig.querySelector('.diagram-scroll-frame');
      const img = frame?.querySelector('img') || fig.querySelector('img');
      if (!img) continue;
      if (frame) frame.classList.add('is-zoomable');
      const figcaption = fig.querySelector('figcaption');
      const drawioAnchor = fig.querySelector('a[href$=".drawio"]');
      const drawioHref = drawioAnchor?.getAttribute('href') || '';
      const rawSrc = img.getAttribute('src') || '';
      const captionText = figcaption ? figcaption.textContent.trim() : '';

      img.addEventListener('click', () => openLightbox(img, captionText, drawioHref, img));

      if (!fig.querySelector('.diagram-tools') && typeof dialog.showModal === 'function') {
        const tools = document.createElement('div');
        tools.className = 'diagram-tools';
        const zoomBtn = document.createElement('button');
        zoomBtn.type = 'button';
        zoomBtn.className = 'diagram-zoom-btn';
        zoomBtn.textContent = 'Zoom diagram';
        zoomBtn.addEventListener('click', () => openLightbox(img, captionText, drawioHref, zoomBtn));
        tools.append(zoomBtn);
        const isPng = /\.png(?:$|\?)/i.test(rawSrc);
        const captionHasAsset = Boolean(figcaption?.querySelector('a[href$=".svg"], a[href$=".png"]'));
        const captionHasDrawio = Boolean(figcaption?.querySelector('a[href$=".drawio"]'));
        if (rawSrc && !captionHasAsset && !fig.querySelector('.showcase-asset-links')) {
          const openAsset = document.createElement('a');
          openAsset.href = rawSrc;
          openAsset.target = '_blank';
          openAsset.rel = 'noopener';
          openAsset.textContent = isPng ? 'Open full-resolution paper figure (PNG) →' : 'SVG →';
          tools.append(openAsset);
        }
        if (drawioHref) {
          if (!captionHasDrawio && !fig.querySelector('.showcase-asset-links')) {
            const dlDrawio = document.createElement('a');
            dlDrawio.href = drawioHref;
            dlDrawio.setAttribute('download', drawioHref.split('/').pop() || 'diagram.drawio');
            dlDrawio.textContent = '.drawio →';
            tools.append(dlDrawio);
          }
          const openDrawio = document.createElement('a');
          const cleanDrawio = drawioHref.replace(/^(\.\.\/)+/, '');
          openDrawio.href = `https://app.diagrams.net/?splash=0&url=${encodeURIComponent(`https://1235357.github.io/${cleanDrawio}`)}`;
          openDrawio.target = '_blank';
          openDrawio.rel = 'noopener';
          openDrawio.textContent = 'Open in draw.io →';
          tools.append(openDrawio);
        }
        if (figcaption) figcaption.before(tools);
        else fig.append(tools);
      }
    }
  }
}

// Phase 7: Client-side Blog Hub search + category filter pills (strictly guarded for VM tests)
if (canInspectManagedFrames) {
  const filterBtns = [...document.querySelectorAll('.blog-filter-pill')];
  const searchInput = document.querySelector('#blog-search-input');
  const postCards = [...document.querySelectorAll('.blog-post-card')];
  const statusEl = document.querySelector('#blog-filter-status');
  const emptyEl = document.querySelector('#blog-empty-state');

  if (postCards.length > 0 && (filterBtns.length > 0 || searchInput)) {
    const requestedTopic = new URLSearchParams(document.location?.search || '').get('topic');
    const initialFilter = filterBtns.find(btn => btn.dataset?.filter === requestedTopic);
    let activeCat = initialFilter?.dataset.filter || 'all';
    const applyBlogFilter = () => {
      const q = (searchInput?.value || '').trim().toLowerCase();
      const terms = q.split(/\s+/).filter(Boolean);
      let shown = 0;
      for (const card of postCards) {
        const cat = (card.dataset?.blogCategory || '').toLowerCase();
        const hay = (card.dataset?.blogSearch || card.textContent || '').toLowerCase();
        const catOk = activeCat === 'all' || cat === activeCat
          || (activeCat === 'retrieval-evidence' && card.dataset?.blogRetrieval === 'true');
        const queryOk = terms.every(term => hay.includes(term));
        const visible = catOk && queryOk;
        card.hidden = !visible;
        if (visible) shown += 1;
      }
      if (emptyEl) emptyEl.hidden = shown > 0;
      if (statusEl) {
        statusEl.textContent = q
          ? `Showing ${shown} of ${postCards.length} posts matching "${searchInput.value.trim()}".`
          : `Showing ${shown} of ${postCards.length} engineering blogs.`;
      }
    };
    for (const btn of filterBtns) {
      btn.setAttribute('aria-pressed', String(btn.dataset?.filter === activeCat));
      btn.addEventListener('click', () => {
        activeCat = (btn.dataset?.filter || 'all').toLowerCase();
        for (const item of filterBtns) item.setAttribute('aria-pressed', String(item === btn));
        applyBlogFilter();
      });
    }
    searchInput?.addEventListener('input', applyBlogFilter);
    applyBlogFilter();
  }

  // Phase R1: Hover-only ASCII-metaball Swiss banners (0% idle CPU at rest)
  const metaballBanners = [...document.querySelectorAll('.gz-art-banner')];
  if (metaballBanners.length > 0) {
    const glyphs = ' .·:-=+*#';
    const paletteMap = {
      ikb: { bg: '#e6edfa', fg: '#002fa7' },
      'safety-orange': { bg: '#fee8de', fg: '#c2410c' },
      'lemon-green': { bg: '#f2f8e1', fg: '#4a6400' },
      lemon: { bg: '#fbf6e1', fg: '#7a5f00' },
    };
    const prefersReduced = Boolean(window.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches);

    for (const banner of metaballBanners) {
      const canvas = banner.querySelector('.gz-metaball-canvas');
      const ctx = canvas?.getContext?.('2d');
      if (!canvas || !ctx) continue;
      const theme = paletteMap[banner.dataset?.gzTheme || 'ikb'] || paletteMap.ikb;
      const seed = Number(banner.dataset?.gzSeed || 1);
      let rafId = 0;
      let t = seed * 1.7;

      const drawFrame = phase => {
        const w = canvas.width || 220;
        const h = canvas.height || 160;
        ctx.fillStyle = theme.bg;
        ctx.fillRect(0, 0, w, h);
        ctx.fillStyle = theme.fg;
        ctx.font = '700 11px ui-monospace, Consolas, monospace';
        const cols = 20;
        const rows = 12;
        const cw = w / cols;
        const ch = h / rows;
        const b1x = 0.35 + 0.22 * Math.sin(phase * 0.9 + seed);
        const b1y = 0.45 + 0.25 * Math.cos(phase * 0.7 + seed);
        const b2x = 0.68 + 0.20 * Math.cos(phase * 1.1 + seed * 2);
        const b2y = 0.55 + 0.22 * Math.sin(phase * 0.8 + seed);
        for (let r = 0; r < rows; r++) {
          for (let c = 0; c < cols; c++) {
            const nx = (c + 0.5) / cols;
            const ny = (r + 0.5) / rows;
            const d1 = Math.hypot(nx - b1x, ny - b1y) + 0.08;
            const d2 = Math.hypot(nx - b2x, ny - b2y) + 0.08;
            const field = 0.14 / d1 + 0.12 / d2;
            const idx = Math.min(glyphs.length - 1, Math.max(0, Math.floor(field * 4.2)));
            const chGlyph = glyphs[idx];
            if (chGlyph !== ' ') ctx.fillText(chGlyph, c * cw + 2, r * ch + 11);
          }
        }
      };

      drawFrame(t);
      if (prefersReduced) continue;
      const card = banner.closest('.portfolio-project') || banner;
      const step = () => {
        t += 0.045;
        drawFrame(t);
        rafId = window.requestAnimationFrame(step);
      };
      const start = () => {
        if (!rafId) rafId = window.requestAnimationFrame(step);
      };
      const stop = () => {
        if (rafId) {
          window.cancelAnimationFrame(rafId);
          rafId = 0;
        }
      };
      card.addEventListener('mouseenter', start);
      card.addEventListener('mouseleave', stop);
      card.addEventListener('focusin', start);
      card.addEventListener('focusout', stop);
    }
  }

  for (const accordion of document.querySelectorAll('[data-pillar-accordion]')) {
    accordion.addEventListener('toggle', event => {
      const branch = event.target;
      if (!branch.matches('details.docs-pillar[open]')) return;
      for (const peer of accordion.querySelectorAll('details.docs-pillar[open]')) {
        if (peer !== branch) peer.open = false;
      }
    }, true);
  }

  // Phase R1: Dynamic Mind-Map / System Atlas interactive controller
  const atlasRoots = [...document.querySelectorAll('[data-atlas-root]')];
  for (const root of atlasRoots) {
    const svg = root.querySelector('.atlas-svg');
    const layer = root.querySelector('[data-atlas-layer]');
    const viewport = root.querySelector('[data-atlas-viewport]');
    const filterBtns = [...root.querySelectorAll('[data-atlas-filter]')];
    const crossBtn = root.querySelector('[data-atlas-cross]');
    const relationships = root.querySelector('[data-atlas-relationships]');
    const compareStatus = root.querySelector('[data-atlas-compare-status]');
    const compareRows = [...root.querySelectorAll('[data-atlas-relationships] [data-from][data-to]')];
    const compareEdges = [...root.querySelectorAll('.atlas-cross-edge[data-from][data-to]')];
    const zoomBtns = [...root.querySelectorAll('[data-atlas-zoom]')];
    const pillarNodes = [...root.querySelectorAll('[data-pillar-toggle]')];
    const inspectables = [...root.querySelectorAll('[data-node-title]')];
    const previewKicker = root.querySelector('[data-atlas-preview-kicker]');
    const previewTitle = root.querySelector('[data-atlas-preview-title]');
    const previewDesc = root.querySelector('[data-atlas-preview-desc]');
    const previewLink = root.querySelector('[data-atlas-preview-link]');

    let activePillar = 'all';
    let compared = [];
    let scale = 1;
    let panX = 0;
    let panY = 0;

    const applyTransform = () => {
      if (!layer || !svg) return;
      const box = svg.viewBox.baseVal;
      const centerX = box.x + box.width / 2;
      const centerY = box.y + box.height / 2;
      const x = panX + centerX * (1 - scale);
      const y = panY + centerY * (1 - scale);
      layer.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${scale.toFixed(3)})`);
    };

    const showPreview = node => {
      if (!node) return;
      if (previewKicker) previewKicker.textContent = node.dataset.nodePillar;
      if (previewTitle) previewTitle.textContent = node.dataset.nodeTitle;
      if (previewDesc) previewDesc.textContent = node.dataset.nodeDesc;
      if (previewLink) {
        previewLink.href = node.dataset.nodeHref;
        previewLink.textContent = node.dataset.nodeLinkLabel || 'Open →';
      }
    };

    const applyPillarFilter = (next, moveFocus = false) => {
      const previous = activePillar;
      activePillar = next || 'all';
      const isOverview = activePillar === 'all';
      for (const btn of filterBtns) {
        btn.setAttribute('aria-pressed', String(btn.dataset.atlasFilter === activePillar));
      }
      if (svg) {
        svg.dataset.atlasMode = isOverview ? 'overview' : 'focus';
        svg.classList.toggle('is-overview', isOverview);
        svg.classList.toggle('is-focus', !isOverview);
        for (const el of svg.querySelectorAll('.atlas-leaf-node,.atlas-leaf-edge,.atlas-focus-hub')) {
          const match = !isOverview && el.dataset.pillar === activePillar;
          el.classList.toggle('is-visible', match);
        }
        for (const el of svg.querySelectorAll('.atlas-pillar-node,.atlas-hub-edge')) {
          const match = isOverview || el.dataset.pillar === activePillar;
          el.classList.toggle('is-dimmed', !match);
          el.classList.toggle('is-focused-hub', !isOverview && el.dataset.pillar === activePillar);
          if (el.matches('.atlas-pillar-node')) el.setAttribute('aria-pressed', String(!isOverview && match));
        }
      }
      for (const card of root.querySelectorAll('.atlas-pillar-card')) {
        card.hidden = !isOverview && card.dataset.pillar !== activePillar;
      }
      const selected = isOverview
        ? svg?.querySelector('.atlas-root-node')
        : pillarNodes.find(node => node.classList.contains('atlas-focus-hub') && node.dataset.pillar === activePillar);
      if (svg) {
        const viewBox = selected?.dataset.focusViewbox || svg.dataset.overviewViewbox;
        svg.setAttribute('viewBox', viewBox);
        scale = 1;
        panX = 0;
        panY = 0;
        applyTransform();
        if (viewport) viewport.scrollLeft = 0;
      }
      showPreview(selected);
      if (moveFocus) {
        const target = isOverview
          ? pillarNodes.find(node => node.classList.contains('atlas-pillar-node') && node.dataset.pillar === previous)
          : selected;
        target?.focus();
        if (isOverview) showPreview(selected);
      }
    };

    const compareMode = () => crossBtn?.getAttribute('aria-pressed') === 'true';
    const renderComparison = () => {
      const enabled = compareMode();
      const matches = ({ dataset }) => compared.every(id => id === dataset.from || id === dataset.to);
      for (const btn of filterBtns) {
        const id = btn.dataset.atlasFilter;
        btn.setAttribute('aria-pressed', String(id === 'all' ? !compared.length : compared.includes(id)));
      }
      for (const node of pillarNodes) {
        if (node.matches('.atlas-pillar-node')) {
          node.setAttribute('aria-pressed', String(compared.includes(node.dataset.pillar)));
        }
      }
      for (const edge of compareEdges) edge.classList.toggle('is-unrelated', !matches(edge));
      for (const row of compareRows) row.hidden = !matches(row);
      const hasMatches = compareRows.some(row => !row.hidden);
      if (relationships) relationships.hidden = !enabled || !hasMatches;
      if (!compareStatus) return;
      compareStatus.hidden = !enabled;
      compareStatus.textContent = compared.length === 0
        ? 'Choose two projects to see where their lessons connect.'
        : compared.length === 1
          ? 'Choose a second project to narrow these connections.'
          : hasMatches
            ? 'Paired lessons for the two selected projects appear below the map.'
            : 'These projects have no paired lesson yet. Choose a different project.';
    };
    const selectComparison = id => {
      compared = id === 'all'
        ? []
        : compared.includes(id)
          ? compared.filter(project => project !== id)
          : [...compared.slice(0, 1), id];
      renderComparison();
    };
    for (const btn of filterBtns) {
      btn.addEventListener('click', () => {
        if (compareMode()) selectComparison(btn.dataset.atlasFilter);
        else applyPillarFilter(btn.dataset.atlasFilter);
      });
    }
    for (const node of pillarNodes) {
      const toggle = (moveFocus = false) => {
        const pid = node.dataset.pillarToggle;
        if (compareMode()) selectComparison(pid);
        else applyPillarFilter(activePillar === pid ? 'all' : pid, moveFocus);
      };
      node.addEventListener('click', () => toggle());
      node.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          toggle(true);
        }
      });
    }
    crossBtn?.addEventListener('click', () => {
      const show = !compareMode();
      crossBtn.setAttribute('aria-pressed', String(show));
      svg?.classList.toggle('is-cross-hidden', !show);
      if (activePillar !== 'all') applyPillarFilter('all');
      compared = [];
      renderComparison();
    });
    for (const btn of zoomBtns) {
      btn.addEventListener('click', () => {
        const op = btn.dataset.atlasZoom;
        if (op === 'in') scale = Math.min(1.85, scale + 0.18);
        else if (op === 'out') scale = Math.max(0.75, scale - 0.18);
        else { scale = 1; panX = 0; panY = 0; }
        applyTransform();
      });
    }
    if (viewport) {
      let dragging = false;
      let sx = 0;
      let sy = 0;
      viewport.addEventListener('pointerdown', e => {
        if (e.pointerType === 'touch' || e.target.closest('a,button,[data-pillar-toggle]')) return;
        dragging = true;
        sx = e.clientX - panX;
        sy = e.clientY - panY;
      });
      window.addEventListener('pointermove', e => {
        if (!dragging) return;
        panX = Math.max(-220, Math.min(220, e.clientX - sx));
        panY = Math.max(-160, Math.min(160, e.clientY - sy));
        applyTransform();
      });
      const stopDragging = () => { dragging = false; };
      window.addEventListener('pointerup', stopDragging);
      window.addEventListener('pointercancel', stopDragging);
    }
    for (const node of inspectables) {
      const show = () => showPreview(node);
      node.addEventListener('mouseenter', show);
      node.addEventListener('focus', show);
    }
  }
}
