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

// Light-locked Sunlit Paper policy: clear legacy dark/accent overrides and bind optional Klein <-> Forest toggle.
if (document.documentElement?.dataset && canInspectManagedFrames) {
  const PAPER_STORAGE_KEY = 'sunlit-paper-variant';
  try {
    if (typeof localStorage !== 'undefined') {
      localStorage.removeItem('portfolioTheme');
      localStorage.removeItem('portfolioAccent');
      if (localStorage.getItem(PAPER_STORAGE_KEY) === 'forest') {
        document.documentElement.dataset.paper = 'forest';
      }
    }
  } catch {}
  delete document.documentElement.dataset.theme;
  delete document.documentElement.dataset.accent;

  const getPaperVariant = () => (document.documentElement.dataset.paper === 'forest' ? 'forest' : 'klein');
  const syncPaperButtons = variant => {
    const isForest = variant === 'forest';
    const meta = document.querySelector?.('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', isForest ? '#f8f9f5' : '#fbfaf8');
    for (const btn of document.querySelectorAll('.paper-variant-btn, [data-paper-toggle]')) {
      btn.setAttribute('aria-pressed', String(isForest));
      const label = btn.querySelector?.('.paper-label');
      if (label) label.textContent = isForest ? 'Klein ink' : 'Forest ink';
    }
  };
  const applyPaperVariant = (variant, persist = true) => {
    const next = variant === 'forest' ? 'forest' : 'klein';
    if (next === 'forest') document.documentElement.dataset.paper = 'forest';
    else delete document.documentElement.dataset.paper;
    if (persist) {
      try { if (typeof localStorage !== 'undefined') localStorage.setItem(PAPER_STORAGE_KEY, next); } catch {}
    }
    syncPaperButtons(next);
    if (typeof window.dispatchEvent === 'function' && typeof CustomEvent === 'function') {
      window.dispatchEvent(new CustomEvent('sunlit:paperchange', { detail: { variant: next } }));
    }
  };
  syncPaperButtons(getPaperVariant());
  if (!window.__sunlitPaperBound) {
    window.__sunlitPaperBound = true;
    document.addEventListener?.('click', event => {
      const btn = event.target?.closest?.('.paper-variant-btn, [data-paper-toggle]');
      if (!btn) return;
      applyPaperVariant(getPaperVariant() === 'forest' ? 'klein' : 'forest');
    });
    window.addEventListener('storage', event => {
      if (event.key === PAPER_STORAGE_KEY) {
        applyPaperVariant(event.newValue === 'forest' ? 'forest' : 'klein', false);
      }
    });
  }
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

      img.addEventListener('click', event => {
        event?.preventDefault?.();
        openLightbox(img, captionText, drawioHref, img);
      });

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
          ? `Showing ${shown} of ${postCards.length} notes matching "${searchInput.value.trim()}".`
          : `Showing ${shown} of ${postCards.length} engineering notes.`;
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

// Phase 3B: Embedded obsidian-xuexiguan-reader v1.0.0 Web Runtime (Sunlit Paper "晴纸")
const XGR_STORAGE_KEY = 'xgr-web-portfolio-v1';
const XGR_SESSION_KEY = 'xgr-web-practice-session-v1';
const XGR_MIN_FONT = 15;
const XGR_MAX_FONT = 23;
const XGR_DEFAULT_FONT = 19;
const XGR_MATERIAL_TYPES = ['d', 'e', 't', 'v', 'c'];
const XGR_TYPE_LABELS = {
  d: 'Principle',
  e: 'Example',
  t: 'Comparison',
  v: 'Check',
  c: 'Limit',
};

function classifySectionType(headingText, bodyText = '', element = null) {
  const h = String(headingText || '').trim().toLowerCase();
  const b = String(bodyText || '').trim().toLowerCase();
  const summaries = [...(element?.querySelectorAll?.('details summary') || [])];
  const hasCheckDisclosure = summaries.some(s =>
    /\b(check yourself|check your reasoning|check your answer)\b/i.test(s.textContent || ''),
  );
  if (
    /\b(self[- ]?check|verify|verification|audit|eval(?:uation)?|rubric|metric|canary|test|triage|receipt|check yourself|unseen|quorum|abstain|regression|held-out|backtest|blind|what if|try a different|try it yourself)\b/i.test(h)
    || Boolean(element?.querySelector?.('.gz-callout.is-verify'))
    || hasCheckDisclosure
  ) {
    return 'v';
  }
  if (/\b(scope|attribution|limitation|limits|caveat|non-goal|disclaimer|privacy|license|out of scope|where this stops|what this does not|my role)\b/i.test(h)) {
    return 'c';
  }
  if (
    /\b(applied in|in my project|project case|implementation|reference implementation|recorded run|real failure|real workflow|walk one|follow one|follow the|production|cutover|deployment|runnable|python|javascript|typescript|sql|case study|in practice|weflow|strata|agent continue|zebra|osef|llava|newspulse|debateengine|reviewreceipt|cs 496|qwen)\b/i.test(h)
  ) {
    return 'e';
  }
  if (
    /\b(compare|comparison|vs\.?|versus|trade[- ]?off|contrast|anti[- ]?pattern|table|matrix|walkthrough|visual walkthrough|pre-filter|post-filter|shortcut|differ|different|sensitivity|scoring rule|ranking|hybrid|rrf|reordering)\b/i.test(h)
    || Boolean(element?.querySelector?.('.compare-pair, .subsystem-table, .rank-comparison-table'))
  ) {
    return 't';
  }
  if (/\bscope\s*(?:&|and)\s*attribution\b/i.test(b) && h.length < 36) {
    return 'c';
  }
  return 'd';
}

function spotlightVisible(type, id, selectedTypes = [], selectedSegments = []) {
  const types = Array.isArray(selectedTypes) ? selectedTypes : [];
  const segs = Array.isArray(selectedSegments) ? selectedSegments : [];
  return (!types.length || types.includes(type)) && (!segs.length || segs.includes(id));
}

function practiceKeyFor(unitId, practice) {
  const p = practice && typeof practice === 'object' ? practice : {};
  return JSON.stringify([
    String(unitId || ''),
    String(p.ask || ''),
    String(p.check || ''),
    String(p.retry || ''),
    String(p.compare || ''),
  ]);
}

function formatPracticeResponse(attempt) {
  if (!attempt || typeof attempt !== 'object') return '';
  const lines = [];
  if (attempt.unknown) lines.push('Not sure yet');
  if (String(attempt.answer || '').trim()) lines.push('Answer: ' + String(attempt.answer));
  if (String(attempt.reason || '').trim()) lines.push('Reasoning: ' + String(attempt.reason));
  return lines.join('\n');
}

function formatPracticeTranscript(session) {
  const bookTitle = session?.bookTitle || 'Engineering Notes';
  const unitTitle = session?.unitTitle || '';
  const practice = session?.practice || {};
  const record = session?.record || { attempts: [], draft: { answer: '', reason: '' } };
  const [first, second] = record.attempts || [];
  const lines = [
    `${bookTitle} · ${unitTitle} · Exercise`,
    `Step 1 — Try the question\n${practice.ask || ''}`,
  ];
  if (first) {
    lines.push(
      `Attempt 1 (Locked)\n${formatPracticeResponse(first)}`,
      `What to check\n${practice.check || ''}`,
      `Step 2 — Now change one condition\n${practice.retry || ''}`,
    );
  }
  if (second) {
    lines.push(
      `Attempt 2 (Locked)\n${formatPracticeResponse(second)}`,
      `What changed between the two cases\n${practice.compare || ''}`,
    );
  }
  const draft = formatPracticeResponse(record.draft);
  if (draft) lines.push(`Draft (Unlocked)\n${draft}`);
  return lines.join('\n\n');
}

const xgrSharedPracticeRecords = new Map();
let xgrCachedReaderManifestPromise = null;

function initXuexiguanWebReader(options = {}) {
  const doc = options.doc || (typeof document !== 'undefined' ? document : null);
  const win = options.win || (typeof window !== 'undefined' ? window : null);
  if (!doc || typeof doc.querySelector !== 'function') return null;

  const storage = options.storage !== undefined
    ? options.storage
    : (() => { try { return typeof localStorage !== 'undefined' ? localStorage : null; } catch { return null; } })();
  const sessionStore = options.sessionStore !== undefined
    ? options.sessionStore
    : (() => { try { return typeof sessionStorage !== 'undefined' ? sessionStorage : null; } catch { return null; } })();
  const fetcher = options.fetcher !== undefined
    ? options.fetcher
    : (typeof fetch === 'function' ? fetch.bind(globalThis) : null);
  const practiceRecords = options.practiceRecords || xgrSharedPracticeRecords;

  const readStoredProgress = () => {
    if (!storage || typeof storage.getItem !== 'function') {
      return { version: 1, fontSize: XGR_DEFAULT_FONT, lastUnit: null, positions: {} };
    }
    try {
      const parsed = JSON.parse(storage.getItem(XGR_STORAGE_KEY) || '{}');
      const fontSize = Math.max(XGR_MIN_FONT, Math.min(XGR_MAX_FONT, Number(parsed?.fontSize) || XGR_DEFAULT_FONT));
      const positions = parsed && typeof parsed.positions === 'object' && parsed.positions ? { ...parsed.positions } : {};
      const lastUnit = parsed?.lastUnit && typeof parsed.lastUnit === 'object' ? parsed.lastUnit : null;
      return { version: 1, fontSize, lastUnit, positions };
    } catch {
      return { version: 1, fontSize: XGR_DEFAULT_FONT, lastUnit: null, positions: {} };
    }
  };

  const writeStoredProgress = state => {
    if (!storage || typeof storage.setItem !== 'function') return;
    try {
      storage.setItem(XGR_STORAGE_KEY, JSON.stringify({
        version: 1,
        fontSize: Math.max(XGR_MIN_FONT, Math.min(XGR_MAX_FONT, Number(state.fontSize) || XGR_DEFAULT_FONT)),
        lastUnit: state.lastUnit || null,
        positions: state.positions || {},
      }));
    } catch {}
  };

  const safeLocalHtmlHref = value => {
    const raw = String(value || '').trim();
    return /^[a-z0-9][a-z0-9-]*\.html$/i.test(raw) ? raw : '';
  };

  // GitBook Home strip (blog.html & journal.html): update Resume reading + Practice shortcut
  const homeStrip = doc.querySelector('.xgr-home-strip');
  if (homeStrip) {
    const saved = readStoredProgress();
    const resumeHref = safeLocalHtmlHref(saved.lastUnit?.href);
    const resumeTitle = String(saved.lastUnit?.title || '').trim();
    if (resumeHref && resumeTitle) {
      const resumeLink = homeStrip.querySelector('[data-xgr-resume]');
      if (resumeLink) {
        resumeLink.setAttribute('href', resumeHref);
        resumeLink.href = resumeHref;
        resumeLink.textContent = `Resume reading: ${resumeTitle}`;
      }
      const practiceEntry = homeStrip.querySelector('[data-xgr-practice-entry]');
      if (practiceEntry) {
        const practiceHref = `${resumeHref}?practice=1`;
        practiceEntry.setAttribute('href', practiceHref);
        practiceEntry.href = practiceHref;
      }
    }
  }

  const bar = doc.querySelector('.xgr-web-bar');
  if (!bar) {
    return { dispose() {}, getState: readStoredProgress };
  }

  const unitId = bar.dataset?.xgrUnit || bar.getAttribute?.('data-xgr-unit') || '';
  const unitTitle = bar.dataset?.xgrTitle || bar.getAttribute?.('data-xgr-title') || unitId;
  const unitPart = bar.dataset?.xgrPart || bar.getAttribute?.('data-xgr-part') || '';
  const unitHref = safeLocalHtmlHref(`${unitId}.html`) || '';
  const mainEl = bar.closest?.('main') || null;
  const primaryArticle = bar.closest?.('article') || doc.querySelector('article');
  const scopeRoot = mainEl || primaryArticle || doc;
  const drawer = scopeRoot.querySelector?.('.xgr-web-drawer') || doc.querySelector('.xgr-web-drawer');
  const practiceHost = scopeRoot.querySelector?.('.xgr-web-practice') || doc.querySelector('.xgr-web-practice');

  const rawPractice = practiceHost ? {
    ask: practiceHost.dataset?.xgrAsk ?? practiceHost.getAttribute?.('data-xgr-ask') ?? '',
    check: practiceHost.dataset?.xgrCheck ?? practiceHost.getAttribute?.('data-xgr-check') ?? '',
    retry: practiceHost.dataset?.xgrRetry ?? practiceHost.getAttribute?.('data-xgr-retry') ?? '',
    compare: practiceHost.dataset?.xgrCompare ?? practiceHost.getAttribute?.('data-xgr-compare') ?? '',
  } : null;
  const practice = rawPractice && ['ask', 'check', 'retry', 'compare'].every(k => typeof rawPractice[k] === 'string' && rawPractice[k].trim())
    ? Object.freeze({ ...rawPractice })
    : null;

  const articles = mainEl
    ? [...mainEl.children].filter(el => el.tagName === 'ARTICLE')
    : (primaryArticle ? [primaryArticle] : []);
  const wideFigures = mainEl
    ? [...mainEl.children].filter(el => el.tagName === 'FIGURE' && (el.classList?.contains('kunling-figure') || el.classList?.contains('architecture-figure')))
    : [];

  let disposed = false;
  const cleanups = [];
  const listen = (target, type, handler, opts) => {
    if (!target || typeof target.addEventListener !== 'function') return;
    target.addEventListener(type, handler, opts);
    cleanups.push(() => target.removeEventListener?.(type, handler, opts));
  };

  // Load persisted font size & progress
  const progress = readStoredProgress();
  let fontSize = progress.fontSize;
  let selectedTypes = [];
  let selectedSegments = [];
  let namesOnly = false;
  let activeDrawerTab = '';
  let practiceSession = null;
  let currentSegIndex = -1;
  let scrollSaveTimer = null;

  // Auto-segment H2 blocks non-destructively across all articles inside main
  const segments = [];
  const leadBlocks = [];
  const SKIP_CLASSES = [
    'mobile-reading-nav', 'chapter-guide', 'project-article-links',
    'xgr-web-bar', 'xgr-web-drawer', 'xgr-web-practice',
    'xgr-practice-cta-wrap', 'chapter-pagination', 'related-engineering', 'reading-return',
  ];
  const isFooterBoundary = el => Boolean(
    el && (
      el.classList?.contains('xgr-practice-cta-wrap')
      || el.classList?.contains('chapter-pagination')
      || el.classList?.contains('related-engineering')
      || el.classList?.contains('reading-return')
    ),
  );
  const isChromeBlock = el => Boolean(
    el && (el.tagName === 'H1' || SKIP_CLASSES.some(cls => el.classList?.contains(cls))),
  );

  if (primaryArticle && primaryArticle.dataset?.xgrSegmented !== 'true' && typeof doc.createElement === 'function') {
    const flowNodes = mainEl
      ? [...mainEl.children].filter(el =>
        el.tagName === 'ARTICLE'
        || (el.tagName === 'FIGURE' && (el.classList?.contains('kunling-figure') || el.classList?.contains('architecture-figure'))),
      )
      : (primaryArticle ? [primaryArticle] : []);

    let segCounter = 0;
    let lastSeg = null;
    let passedPracticeHost = false;

    for (const flowNode of flowNodes) {
      if (flowNode.tagName === 'FIGURE') {
        if (lastSeg) {
          flowNode.dataset.xgrType = lastSeg.type;
          flowNode.dataset.xgrSegId = lastSeg.id;
          lastSeg.figures.push(flowNode);
        }
        continue;
      }
      const children = [...flowNode.children];
      let i = 0;
      while (i < children.length) {
        const child = children[i];
        if (child === practiceHost || child === drawer || child === bar) {
          passedPracticeHost = true;
          i += 1;
          continue;
        }
        if (isChromeBlock(child)) {
          i += 1;
          continue;
        }
        if (child.tagName === 'H2') {
          const h2 = child;
          const bodyNodes = [];
          let j = i + 1;
          while (j < children.length && children[j].tagName !== 'H2' && !isFooterBoundary(children[j]) && !isChromeBlock(children[j])) {
            bodyNodes.push(children[j]);
            j += 1;
          }
          const section = doc.createElement('section');
          const segHead = doc.createElement('div');
          segHead.className = 'xgr-seg-head';
          const segBody = doc.createElement('div');
          segBody.className = 'xgr-seg-body';
          for (const node of bodyNodes) segBody.appendChild(node);
          const type = classifySectionType(h2.textContent, segBody.textContent, segBody);
          const segId = `${unitId || 'note'}-seg-${++segCounter}`;
          section.className = `xgr-web-seg xgr-type-${type}`;
          section.dataset.xgrType = type;
          section.dataset.xgrSegId = segId;

          const pill = doc.createElement('button');
          pill.type = 'button';
          pill.className = `xgr-seg-pill xgr-type-${type}`;
          pill.dataset.xgrSegSelect = segId;
          pill.setAttribute('aria-pressed', 'false');
          pill.title = 'Click to focus this section; Ctrl/⌘-click to filter sections';
          pill.textContent = XGR_TYPE_LABELS[type] || type;

          flowNode.insertBefore(section, h2);
          segHead.appendChild(pill);
          segHead.appendChild(h2);
          section.appendChild(segHead);
          section.appendChild(segBody);

          const meta = { id: segId, type, el: section, h2, pill, continuations: [], figures: [] };
          segments.push(meta);
          lastSeg = meta;
          i = j;
          continue;
        }
        if (flowNode !== primaryArticle && lastSeg) {
          const contNodes = [];
          let j = i;
          while (j < children.length && children[j].tagName !== 'H2' && !isFooterBoundary(children[j]) && !isChromeBlock(children[j])) {
            contNodes.push(children[j]);
            j += 1;
          }
          if (contNodes.length) {
            const cont = doc.createElement('div');
            cont.className = `xgr-web-seg-cont xgr-type-${lastSeg.type}`;
            cont.dataset.xgrType = lastSeg.type;
            cont.dataset.xgrSegId = lastSeg.id;
            flowNode.insertBefore(cont, contNodes[0]);
            for (const node of contNodes) cont.appendChild(node);
            lastSeg.continuations.push(cont);
          }
          i = j;
          continue;
        }
        if (flowNode === primaryArticle && (passedPracticeHost || !practiceHost)) {
          leadBlocks.push(child);
        }
        i += 1;
      }
    }
    primaryArticle.dataset.xgrSegmented = 'true';
  }

  // Font scale (local to reading articles only, never mutating global layout)
  const fontMinusBtn = bar.querySelector('[data-xgr-font="-1"]');
  const fontPlusBtn = bar.querySelector('[data-xgr-font="1"]');
  const applyFontSize = next => {
    fontSize = Math.max(XGR_MIN_FONT, Math.min(XGR_MAX_FONT, Number(next) || XGR_DEFAULT_FONT));
    for (const art of articles) {
      art.style?.setProperty?.('--xgr-article-size', `${fontSize}px`);
    }
    if (mainEl) mainEl.style?.setProperty?.('--xgr-article-size', `${fontSize}px`);
    if (fontMinusBtn) fontMinusBtn.disabled = fontSize <= XGR_MIN_FONT;
    if (fontPlusBtn) fontPlusBtn.disabled = fontSize >= XGR_MAX_FONT;
  };
  applyFontSize(fontSize);

  listen(fontMinusBtn, 'click', () => {
    applyFontSize(fontSize - 1);
    progress.fontSize = fontSize;
    writeStoredProgress(progress);
  });
  listen(fontPlusBtn, 'click', () => {
    applyFontSize(fontSize + 1);
    progress.fontSize = fontSize;
    writeStoredProgress(progress);
  });

  // Record last visited reading note for blog.html / journal.html Resume reading
  const saveVisitProgress = () => {
    if (disposed || practiceSession || !unitId || !unitHref) return;
    const scrollTop = Math.max(0, Math.round(Number(win?.scrollY) || 0));
    progress.fontSize = fontSize;
    progress.positions[unitId] = scrollTop;
    progress.lastUnit = {
      unitId,
      title: unitTitle,
      href: unitHref,
      scrollTop,
      updatedAt: Date.now(),
    };
    writeStoredProgress(progress);
  };
  saveVisitProgress();

  listen(win, 'scroll', () => {
    if (disposed || practiceSession) return;
    if (scrollSaveTimer) clearTimeout(scrollSaveTimer);
    scrollSaveTimer = setTimeout(() => {
      scrollSaveTimer = null;
      saveVisitProgress();
    }, 220);
  }, { passive: true });

  // Chapter select navigation
  const chapterSelect = bar.querySelector('.xgr-chapter-select');
  listen(chapterSelect, 'change', () => {
    const target = safeLocalHtmlHref(chapterSelect?.value);
    if (target && win?.location) {
      win.location.href = target;
    }
  });

  // 5-Type Material Spotlight & Outline-Only controls
  const typeChips = [...bar.querySelectorAll('[data-xgr-type-filter]')];
  const outlineCheckbox = bar.querySelector('[data-xgr-outline-only]');
  const clearBtn = bar.querySelector('[data-xgr-clear-spotlight]');
  const availableTypes = new Set(segments.map(seg => seg.type));

  for (const chip of typeChips) {
    const key = chip.dataset?.xgrTypeFilter || chip.getAttribute?.('data-xgr-type-filter');
    if (key !== 'all' && XGR_MATERIAL_TYPES.includes(key)) {
      const hasMatches = availableTypes.has(key);
      chip.hidden = !hasMatches;
      chip.disabled = !hasMatches;
    }
  }

  const applySpotlight = () => {
    selectedTypes = selectedTypes.filter(type => availableTypes.has(type));
    for (const seg of segments) {
      const visible = spotlightVisible(seg.type, seg.id, selectedTypes, selectedSegments);
      const isSelected = selectedSegments.includes(seg.id);
      seg.el.classList.toggle('xgr-muted', !visible);
      seg.el.classList.toggle('xgr-segment-selected', isSelected);
      seg.pill.setAttribute('aria-pressed', String(isSelected));
      for (const cont of seg.continuations) cont.classList.toggle('xgr-muted', !visible);
      for (const fig of seg.figures) fig.classList.toggle('xgr-muted', !visible);
    }
    if (mainEl) mainEl.classList.toggle('xgr-names-only', namesOnly);
    for (const art of articles) art.classList.toggle('xgr-names-only', namesOnly);

    for (const chip of typeChips) {
      const key = chip.dataset?.xgrTypeFilter || chip.getAttribute?.('data-xgr-type-filter');
      const active = key === 'all' ? selectedTypes.length === 0 : selectedTypes.includes(key);
      chip.classList.toggle('is-active', active);
      chip.setAttribute('aria-pressed', String(active));
    }
    if (outlineCheckbox) outlineCheckbox.checked = namesOnly;
    const hasFilter = selectedTypes.length > 0 || selectedSegments.length > 0 || namesOnly;
    if (clearBtn) {
      clearBtn.hidden = !hasFilter;
      clearBtn.disabled = !hasFilter;
    }
  };

  const clearSpotlight = () => {
    selectedTypes = [];
    selectedSegments = [];
    namesOnly = false;
    applySpotlight();
  };

  const focusSegment = seg => {
    if (!seg) return;
    for (const item of segments) item.el.classList.toggle('xgr-arrival', item === seg);
    currentSegIndex = segments.indexOf(seg);
    seg.el.scrollIntoView?.({ behavior: 'smooth', block: 'start' });
    seg.h2.tabIndex = -1;
    seg.h2.focus?.({ preventScroll: true });
  };

  for (const seg of segments) {
    listen(seg.pill, 'click', event => {
      if (event?.ctrlKey || event?.metaKey) {
        selectedSegments = selectedSegments.includes(seg.id)
          ? selectedSegments.filter(id => id !== seg.id)
          : [...selectedSegments, seg.id];
        applySpotlight();
      } else {
        focusSegment(seg);
      }
    });
  }

  for (const chip of typeChips) {
    listen(chip, 'click', event => {
      const key = chip.dataset?.xgrTypeFilter || chip.getAttribute?.('data-xgr-type-filter');
      if (key === 'all') {
        selectedTypes = [];
      } else if (XGR_MATERIAL_TYPES.includes(key) && availableTypes.has(key)) {
        if (event?.ctrlKey || event?.metaKey) {
          selectedTypes = selectedTypes.includes(key)
            ? selectedTypes.filter(item => item !== key)
            : [...selectedTypes, key];
        } else {
          selectedTypes = (selectedTypes.length === 1 && selectedTypes[0] === key) ? [] : [key];
        }
      }
      applySpotlight();
    });
  }

  listen(outlineCheckbox, 'change', () => {
    namesOnly = Boolean(outlineCheckbox?.checked);
    applySpotlight();
  });
  listen(clearBtn, 'click', clearSpotlight);

  // Block navigation (↑ Block / Block ↓)
  const moveBlock = delta => {
    if (!segments.length || practiceSession) return;
    const activeList = segments.filter(seg => spotlightVisible(seg.type, seg.id, selectedTypes, selectedSegments));
    const pool = activeList.length ? activeList : segments;
    let idx = currentSegIndex >= 0 ? pool.indexOf(segments[currentSegIndex]) : -1;
    if (idx < 0) {
      let best = 0;
      let bestTop = -Infinity;
      for (let k = 0; k < pool.length; k++) {
        const top = pool[k].el.getBoundingClientRect?.().top;
        if (Number.isFinite(top) && top <= 120 && top > bestTop) {
          bestTop = top;
          best = k;
        }
      }
      idx = bestTop === -Infinity ? (delta > 0 ? -1 : pool.length) : best;
    }
    const nextIdx = Math.max(0, Math.min(pool.length - 1, idx + delta));
    focusSegment(pool[nextIdx]);
  };
  for (const navBtn of bar.querySelectorAll('[data-xgr-block-nav]')) {
    const delta = Number(navBtn.dataset?.xgrBlockNav || navBtn.getAttribute?.('data-xgr-block-nav')) || 0;
    listen(navBtn, 'click', () => moveBlock(delta));
  }

  // Reading guide & Book-Wide Concept Index Drawer
  const drawerButtons = [...bar.querySelectorAll('[data-xgr-drawer]')];
  const drawerTitleEl = drawer?.querySelector('[data-xgr-drawer-title]') || null;
  const drawerCloseBtn = drawer?.querySelector('[data-xgr-drawer-close]') || null;
  const drawerPanels = [...(drawer?.querySelectorAll('[data-xgr-panel]') || [])];
  const conceptInput = drawer?.querySelector('[data-xgr-concept-input]') || null;
  const conceptResultsEl = drawer?.querySelector('[data-xgr-concept-results]') || null;

  const embeddedConcepts = [...(drawer?.querySelectorAll('[data-xgr-unit-concept]') || [])].map(node => ({
    term: node.dataset?.term || node.getAttribute?.('data-term') || '',
    definition: node.dataset?.def || node.getAttribute?.('data-def') || '',
    unitId,
    unitTitle,
    href: unitHref || '#',
    partTitle: unitPart,
  })).filter(item => item.term && item.definition);

  let allConcepts = embeddedConcepts.slice();
  let conceptsLoadedFromJson = false;

  const renderConceptsList = query => {
    if (!conceptResultsEl) return;
    conceptResultsEl.replaceChildren();
    const needle = String(query || '').trim().toLowerCase();
    const matches = allConcepts.filter(item => {
      if (!needle) return true;
      const hay = `${item.term} ${item.definition} ${item.unitTitle || ''} ${item.partTitle || ''}`.toLowerCase();
      return hay.includes(needle);
    });
    if (!matches.length) {
      const empty = doc.createElement('p');
      empty.className = 'xgr-empty';
      empty.textContent = 'No matching concepts found.';
      conceptResultsEl.appendChild(empty);
      return;
    }
    for (const item of matches.slice(0, 80)) {
      const card = doc.createElement('div');
      card.className = 'xgr-concept-card';
      const link = doc.createElement('a');
      link.className = 'xgr-concept-term';
      const href = safeLocalHtmlHref(item.href) || unitHref || '#';
      link.setAttribute('href', href);
      link.href = href;
      link.textContent = item.term;
      if (item.unitId === unitId) {
        link.addEventListener('click', event => {
          event.preventDefault?.();
          closeDrawer();
          const matchSeg = segments.find(s => s.el.textContent.toLowerCase().includes(item.term.toLowerCase()));
          if (matchSeg) focusSegment(matchSeg);
        });
      }
      const def = doc.createElement('p');
      def.className = 'xgr-concept-def';
      def.textContent = item.definition;
      const source = doc.createElement('span');
      source.className = 'xgr-concept-source';
      source.textContent = `${item.partTitle ? item.partTitle + ' · ' : ''}${item.unitTitle || item.unitId}`;
      card.appendChild(link);
      card.appendChild(def);
      card.appendChild(source);
      conceptResultsEl.appendChild(card);
    }
  };

  const loadBookWideConcepts = async () => {
    if (conceptsLoadedFromJson || !fetcher) return;
    try {
      if (!options.fetcher && xgrCachedReaderManifestPromise) {
        const data = await xgrCachedReaderManifestPromise;
        if (!disposed && Array.isArray(data?.concepts) && data.concepts.length) {
          allConcepts = data.concepts;
          conceptsLoadedFromJson = true;
          if (activeDrawerTab === 'concepts') renderConceptsList(conceptInput?.value || '');
        }
        return;
      }
      const loader = (async () => {
        const resp = await fetcher('gitbook-reader.json');
        if (!resp || !resp.ok) return null;
        return resp.json();
      })();
      if (!options.fetcher) xgrCachedReaderManifestPromise = loader;
      const data = await loader;
      if (!disposed && Array.isArray(data?.concepts) && data.concepts.length) {
        allConcepts = data.concepts;
        conceptsLoadedFromJson = true;
        if (activeDrawerTab === 'concepts') renderConceptsList(conceptInput?.value || '');
      }
    } catch {
      if (!options.fetcher) xgrCachedReaderManifestPromise = null;
    }
  };

  const closeDrawer = () => {
    activeDrawerTab = '';
    if (drawer) drawer.hidden = true;
    for (const btn of drawerButtons) btn.setAttribute('aria-pressed', 'false');
  };

  const openDrawer = tab => {
    if (!drawer || practiceSession) return;
    if (activeDrawerTab === tab && !drawer.hidden) {
      closeDrawer();
      return;
    }
    activeDrawerTab = tab;
    drawer.hidden = false;
    if (drawerTitleEl) {
      drawerTitleEl.textContent = tab === 'concepts'
        ? 'Concepts across all 51 notes'
        : 'Reading guide';
    }
    for (const btn of drawerButtons) {
      const btnTab = btn.dataset?.xgrDrawer || btn.getAttribute?.('data-xgr-drawer');
      btn.setAttribute('aria-pressed', String(btnTab === tab));
    }
    for (const panel of drawerPanels) {
      const panelTab = panel.dataset?.xgrPanel || panel.getAttribute?.('data-xgr-panel');
      panel.hidden = panelTab !== tab;
    }
    if (tab === 'concepts') {
      renderConceptsList(conceptInput?.value || '');
      void loadBookWideConcepts();
      conceptInput?.focus?.({ preventScroll: true });
    }
  };

  for (const btn of drawerButtons) {
    const tab = btn.dataset?.xgrDrawer || btn.getAttribute?.('data-xgr-drawer');
    listen(btn, 'click', () => openDrawer(tab));
  }
  listen(drawerCloseBtn, 'click', closeDrawer);
  listen(conceptInput, 'input', () => {
    if (!disposed) renderConceptsList(conceptInput?.value || '');
  });

  // Tab-memory session storage for 2-Step Practice (NEVER persisted to localStorage)
  const loadPracticeRecord = key => {
    if (practiceRecords.has(key)) return practiceRecords.get(key);
    let record = { attempts: [], draft: { answer: '', reason: '' } };
    if (sessionStore && typeof sessionStore.getItem === 'function') {
      try {
        const bag = JSON.parse(sessionStore.getItem(XGR_SESSION_KEY) || '{}');
        const stored = bag && typeof bag === 'object' ? bag[key] : null;
        if (stored && Array.isArray(stored.attempts)) {
          record = {
            attempts: stored.attempts.slice(0, 2).map(item => Object.freeze({
              answer: String(item?.answer || ''),
              reason: String(item?.reason || ''),
              unknown: Boolean(item?.unknown),
            })),
            draft: {
              answer: String(stored.draft?.answer || ''),
              reason: String(stored.draft?.reason || ''),
            },
          };
        }
      } catch {}
    }
    practiceRecords.set(key, record);
    return record;
  };

  const savePracticeRecord = (key, record) => {
    practiceRecords.set(key, record);
    if (!sessionStore || typeof sessionStore.setItem !== 'function') return;
    try {
      const bag = JSON.parse(sessionStore.getItem(XGR_SESSION_KEY) || '{}');
      const next = bag && typeof bag === 'object' ? bag : {};
      next[key] = {
        attempts: record.attempts.map(a => ({ answer: a.answer, reason: a.reason, unknown: a.unknown })),
        draft: { answer: record.draft.answer, reason: record.draft.reason },
      };
      sessionStore.setItem(XGR_SESSION_KEY, JSON.stringify(next));
    } catch {}
  };

  // Focus-Isolated Two-Step Condition-Shift Practice (试一题)
  const togglePracticeBtn = bar.querySelector('[data-xgr-practice-toggle]');
  const openPracticeBtns = [...(scopeRoot.querySelectorAll?.('[data-xgr-practice-open]') || [])];

  const makeNode = (parent, tag, className, text) => {
    const el = doc.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = String(text);
    parent.appendChild(el);
    return el;
  };

  const makeBtn = (parent, text, label, callback, extraClass = '') => {
    const el = makeNode(parent, 'button', `xgr-btn ${extraClass}`.trim(), text);
    el.type = 'button';
    el.title = label || text;
    el.setAttribute('aria-label', label || text);
    el.addEventListener('click', callback);
    return el;
  };

  const renderPractice = (focusHeading = true) => {
    const session = practiceSession;
    if (!session || !practiceHost) return;
    const { key, record } = session;
    const { ask, check, retry, compare } = session.practice;
    const [first, second] = record.attempts;

    practiceHost.replaceChildren();
    const card = session.card = makeNode(practiceHost, 'div', 'xgr-practice-card');
    const isCurrent = () => !disposed && practiceSession === session && session.card === card;

    makeNode(card, 'p', 'xgr-practice-meta', `Exercise · ${unitTitle}`);
    makeNode(card, 'p', 'xgr-practice-meta', 'Your drafts and locked answers stay only in this browser tab. Use Copy transcript to save your notes.');

    let targetHeading = makeNode(card, 'h3', 'xgr-practice-heading', 'Try the question');
    makeNode(card, 'p', 'xgr-practice-text', ask);

    if (first) {
      makeNode(card, 'h4', 'xgr-practice-subhead', 'Attempt 1 · Locked');
      makeNode(card, 'p', 'xgr-practice-response', formatPracticeResponse(first));
      targetHeading = makeNode(card, 'h4', 'xgr-practice-subhead', 'What to check');
      makeNode(card, 'p', 'xgr-practice-text', check);
      makeNode(card, 'h3', 'xgr-practice-heading', 'Now change one condition');
      makeNode(card, 'p', 'xgr-practice-text', retry);
    }

    if (second) {
      makeNode(card, 'h4', 'xgr-practice-subhead', 'Attempt 2 · Locked');
      makeNode(card, 'p', 'xgr-practice-response', formatPracticeResponse(second));
      targetHeading = makeNode(card, 'h4', 'xgr-practice-subhead', 'What changed between the two cases');
      makeNode(card, 'p', 'xgr-practice-text', compare);
      makeNode(card, 'p', 'xgr-practice-meta', 'Compare both locked answers above. Which changed detail made you keep or revise your reasoning?');
    } else {
      const warning = doc.createElement('p');
      warning.className = 'xgr-practice-warning';
      warning.setAttribute('role', 'alert');

      const buildField = (name, label, rows) => {
        const wrap = makeNode(card, 'label', 'xgr-practice-field');
        makeNode(wrap, 'span', '', label);
        const area = makeNode(wrap, 'textarea', 'xgr-practice-input');
        area.setAttribute('aria-label', label);
        area.setAttribute('autocomplete', 'off');
        area.rows = rows;
        area.value = record.draft[name] || '';
        area.addEventListener('input', () => {
          if (!isCurrent()) return;
          record.draft[name] = area.value;
          savePracticeRecord(key, record);
          warning.textContent = '';
          statusEl.textContent = '';
        });
        return area;
      };

      const answerEl = buildField('answer', 'Your answer', 2);
      const reasonEl = buildField('reason', 'Your reasoning', 3);
      makeNode(card, 'p', 'xgr-practice-meta', 'Locked answers cannot be edited. Press Ctrl + Enter or ⌘ + Enter to lock.');
      card.appendChild(warning);

      const commit = unknown => {
        if (!isCurrent()) return;
        const missing = !String(answerEl.value || '').trim()
          ? answerEl
          : !String(reasonEl.value || '').trim() ? reasonEl : null;
        if (!unknown && missing) {
          warning.textContent = missing === answerEl
            ? 'Please write your answer, or choose "Not sure yet".'
            : 'Please write your reasoning, or choose "Not sure yet".';
          missing.focus?.();
          return;
        }
        record.attempts.push(Object.freeze({
          answer: String(answerEl.value || ''),
          reason: String(reasonEl.value || ''),
          unknown: Boolean(unknown),
        }));
        record.draft = { answer: '', reason: '' };
        savePracticeRecord(key, record);
        renderPractice(true);
      };

      const actions = makeNode(card, 'div', 'xgr-practice-actions');
      const primaryLabel = first ? 'Lock 2nd answer & compare' : 'Lock 1st answer & see what to check';
      const unknownLabel = first ? 'Not sure yet & compare' : 'Not sure yet & see what to check';
      makeBtn(actions, primaryLabel, primaryLabel, () => commit(false), 'xgr-btn-primary');
      makeBtn(actions, unknownLabel, unknownLabel, () => commit(true));

      for (const inputEl of [answerEl, reasonEl]) {
        inputEl.addEventListener('keydown', event => {
          if (!isCurrent() || event.defaultPrevented || event.repeat || event.isComposing || event.keyCode === 229) return;
          if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
            event.preventDefault?.();
            event.stopPropagation?.();
            commit(false);
          }
        });
      }
    }

    const footer = makeNode(card, 'div', 'xgr-practice-actions xgr-practice-footer');
    const statusEl = makeNode(card, 'p', 'xgr-practice-meta xgr-practice-status');
    statusEl.setAttribute('role', 'status');

    const copyBtn = makeBtn(footer, 'Copy transcript', 'Copy transcript', async () => {
      if (!isCurrent() || copyBtn.disabled) return;
      const text = formatPracticeTranscript(session);
      copyBtn.disabled = true;
      try {
        const clipboard = win?.navigator?.clipboard;
        if (!clipboard || typeof clipboard.writeText !== 'function') {
          throw new Error('Clipboard unavailable');
        }
        await clipboard.writeText(text);
        if (isCurrent() && text === formatPracticeTranscript(session)) {
          statusEl.textContent = 'Transcript copied to clipboard.';
        }
      } catch {
        if (!isCurrent() || text !== formatPracticeTranscript(session)) return;
        statusEl.textContent = 'Clipboard unavailable. Copy the selected transcript below.';
        const fallback = makeNode(card, 'textarea', 'xgr-practice-input xgr-practice-copy-fallback');
        fallback.setAttribute('aria-label', 'Manual copy transcript');
        fallback.readOnly = true;
        fallback.rows = 6;
        fallback.value = text;
        fallback.focus?.();
        fallback.select?.();
        fallback.addEventListener('blur', () => {
          fallback.remove?.();
          if (isCurrent()) statusEl.textContent = '';
        });
      } finally {
        if (isCurrent()) copyBtn.disabled = false;
      }
    });

    const exitLabel = second ? 'Back to article' : 'Skip & back to article';
    makeBtn(footer, exitLabel, exitLabel, () => {
      if (isCurrent()) leavePractice(true);
    });

    targetHeading.tabIndex = -1;
    if (focusHeading) {
      if (doc.activeElement?.classList?.contains?.('skip-link')) {
        doc.activeElement.blur?.();
      }
      targetHeading.focus?.({ preventScroll: true });
      targetHeading.scrollIntoView?.({ block: 'nearest' });
    }
  };

  const enterPractice = () => {
    if (disposed || !practice || !practiceHost || practiceSession) return;
    if (scrollSaveTimer) {
      clearTimeout(scrollSaveTimer);
      scrollSaveTimer = null;
    }
    const savedScrollY = Math.max(0, Number(win?.scrollY) || 0);
    const drawerWasOpen = Boolean(drawer && !drawer.hidden && activeDrawerTab);
    const previousDrawerTab = activeDrawerTab;
    closeDrawer();

    const hiddenRestore = [];
    const hideElement = el => {
      if (!el || el === bar || el === practiceHost || el === primaryArticle) return;
      hiddenRestore.push([el, Boolean(el.hidden)]);
      el.hidden = true;
    };

    for (const seg of segments) {
      hideElement(seg.el);
      for (const cont of seg.continuations) hideElement(cont);
      for (const fig of seg.figures) hideElement(fig);
    }
    for (const lead of leadBlocks) hideElement(lead);
    for (const art of articles) {
      if (art !== primaryArticle) hideElement(art);
    }
    for (const fig of wideFigures) {
      if (!hiddenRestore.some(([el]) => el === fig)) hideElement(fig);
    }
    for (const selector of [
      '.chapter-guide', '.project-article-links', '.mobile-reading-nav',
      '.xgr-practice-cta-wrap', '.chapter-pagination', '.related-engineering',
      '.reading-return', '.reading-toc',
    ]) {
      for (const el of scopeRoot.querySelectorAll?.(selector) || []) {
        if (!hiddenRestore.some(([existing]) => existing === el)) hideElement(el);
      }
    }

    if (primaryArticle) primaryArticle.classList.add('xgr-practicing');
    if (mainEl) mainEl.classList.add('xgr-practicing');
    practiceHost.hidden = false;
    if (togglePracticeBtn) {
      togglePracticeBtn.textContent = 'Back to article (Esc)';
      togglePracticeBtn.title = 'Back to article (Esc)';
      togglePracticeBtn.setAttribute('aria-pressed', 'true');
    }

    const key = practiceKeyFor(unitId, practice);
    const record = loadPracticeRecord(key);
    practiceSession = {
      key,
      record,
      unitId,
      unitTitle,
      bookTitle: 'Engineering Notes',
      practice,
      savedScrollY,
      drawerWasOpen,
      previousDrawerTab,
      hiddenRestore,
      card: null,
    };
    practiceHost.scrollIntoView?.({ block: 'start' });
    renderPractice(true);
  };

  const leavePractice = (restore = true) => {
    const session = practiceSession;
    if (!session) return;
    practiceSession = null;
    if (practiceHost) {
      practiceHost.replaceChildren();
      practiceHost.hidden = true;
    }
    if (primaryArticle) primaryArticle.classList.remove('xgr-practicing');
    if (mainEl) mainEl.classList.remove('xgr-practicing');
    for (const [el, wasHidden] of session.hiddenRestore) {
      el.hidden = wasHidden;
    }
    if (togglePracticeBtn) {
      togglePracticeBtn.textContent = 'Try an exercise';
      togglePracticeBtn.title = 'Try the question, then change one condition';
      togglePracticeBtn.setAttribute('aria-pressed', 'false');
    }
    if (!restore || disposed) return;
    if (session.drawerWasOpen && session.previousDrawerTab) {
      openDrawer(session.previousDrawerTab);
    }
    win?.scrollTo?.(0, session.savedScrollY);
    togglePracticeBtn?.focus?.({ preventScroll: true });
  };

  listen(togglePracticeBtn, 'click', () => {
    if (practiceSession) leavePractice(true);
    else enterPractice();
  });
  for (const btn of openPracticeBtns) {
    listen(btn, 'click', () => enterPractice());
  }

  // Global Escape handling (IME composition safe)
  listen(win, 'keydown', event => {
    if (disposed || !event || event.defaultPrevented || event.isComposing || event.keyCode === 229) return;
    if (event.key !== 'Escape') return;
    if (practiceSession) {
      event.preventDefault?.();
      event.stopPropagation?.();
      leavePractice(true);
      return;
    }
    if (drawer && !drawer.hidden) {
      event.preventDefault?.();
      closeDrawer();
      return;
    }
    if (selectedTypes.length > 0 || selectedSegments.length > 0) {
      event.preventDefault?.();
      selectedTypes = [];
      selectedSegments = [];
      applySpotlight();
    }
  });

  applySpotlight();

  // Auto-open practice when ?practice=1 is present
  try {
    const params = new URLSearchParams(win?.location?.search || '');
    if (params.get('practice') === '1' && practice) {
      enterPractice();
    }
  } catch {}

  const dispose = () => {
    if (disposed) return;
    if (practiceSession) leavePractice(false);
    disposed = true;
    if (scrollSaveTimer) {
      clearTimeout(scrollSaveTimer);
      scrollSaveTimer = null;
    }
    for (const cleanup of cleanups.splice(0)) cleanup();
  };

  return {
    dispose,
    enterPractice,
    leavePractice,
    clearSpotlight,
    openDrawer,
    closeDrawer,
    getState: () => ({
      unitId,
      fontSize,
      selectedTypes: [...selectedTypes],
      selectedSegments: [...selectedSegments],
      namesOnly,
      activeDrawerTab,
      practicing: Boolean(practiceSession),
    }),
    getSegments: () => segments,
    getPracticeSession: () => practiceSession,
  };
}

if (typeof globalThis !== 'undefined') {
  globalThis.XuexiguanWebReader = {
    initXuexiguanWebReader,
    classifySectionType,
    spotlightVisible,
    practiceKeyFor,
    formatPracticeResponse,
    formatPracticeTranscript,
  };
}

if (canEnhanceReading && (document.querySelector('.xgr-web-bar') || document.querySelector('.xgr-home-strip'))) {
  initXuexiguanWebReader();
}
