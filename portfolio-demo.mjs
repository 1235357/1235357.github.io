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
    if (pathname.endsWith('inspector.html')) return 1480;
  } catch {}
  return 720;
};

const applyShellHeight = (shell, height) => {
  if (!shell || !Number.isFinite(height) || height <= 0) return;
  const next = Math.max(320, Math.ceil(height));
  shellHeights.set(shell, next);
  if (stage && document.fullscreenElement === stage && shell === frameShell) return;
  if (shell.style) shell.style.height = `${next}px`;
};

const measureSameOriginFrame = iframe => {
  if (!canInspectManagedFrames) return;
  const shell = iframe?.closest?.('.demo-frame-shell');
  if (!shell || (stage && document.fullscreenElement === stage && shell === frameShell)) return;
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

// Singular signature Sunlit Paper + Forest Ink light theme: clear legacy overrides.
if (document.documentElement?.dataset && canInspectManagedFrames) {
  try {
    if (typeof localStorage !== 'undefined') {
      localStorage.removeItem('portfolioTheme');
      localStorage.removeItem('portfolioAccent');
    }
  } catch {}
  document.documentElement.dataset.theme = 'light';
  delete document.documentElement.dataset.accent;
}

// Swiss Bauhaus ASCII-metaball canvas hydration: 1 static frame at rest, smooth flow on hover/focus.
if (canInspectManagedFrames) {
  const banners = [...document.querySelectorAll('.gz-art-banner')];
  const GLYPHS = ' .·:-=+*#';
  const motionQuery = typeof window.matchMedia === 'function'
    ? window.matchMedia('(prefers-reduced-motion: reduce)')
    : null;
  const isReducedMotion = () => Boolean(motionQuery?.matches);
  const canAnimate = typeof window.requestAnimationFrame === 'function'
    && typeof window.cancelAnimationFrame === 'function';

  for (const banner of banners) {
    const canvas = banner.querySelector('.gz-metaball-canvas');
    const ctx = canvas?.getContext?.('2d');
    if (!canvas || !ctx) continue;
    const hostCard = banner.closest('.portfolio-project') || banner;
    const theme = banner.dataset.gzTheme || 'ikb';
    const seed = Number(banner.dataset.gzSeed || 1) || 1;
    // High-contrast ink mapping: white on IKB blue (10.69:1); deep forest ink on coral/lemon-green/yellow (>6:1).
    const rgb = theme === 'ikb' ? [255, 255, 255] : [17, 24, 18];
    const cell = 8;
    const rnd = idx => {
      const v = Math.sin(seed * 97.13 + idx * 12.9898) * 43758.5453;
      return v - Math.floor(v);
    };
    const blobs = Array.from({ length: 5 }, (_, idx) => ({
      bx: 0.22 + rnd(idx) * 0.56,
      by: 0.28 + rnd(idx + 9) * 0.44,
      ax: 0.12 + rnd(idx + 3) * 0.14,
      ay: 0.12 + rnd(idx + 5) * 0.16,
      sp: 0.35 + rnd(idx + 7) * 0.45,
      ph: rnd(idx + 11) * 6.28,
      r: 0.11 + rnd(idx + 13) * 0.08,
    }));

    let t = 4 + seed * 2.3;
    let speed = 0;
    let target = 0;
    let raf = 0;
    let last = 0;
    let width = 0;
    let height = 0;
    let dpr = 1;

    const measure = () => {
      const rect = banner.getBoundingClientRect();
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = Math.round(rect.width);
      height = Math.round(rect.height);
      if (width <= 0 || height <= 0) return;
      canvas.width = Math.max(1, width * dpr);
      canvas.height = Math.max(1, height * dpr);
    };

    const draw = () => {
      if (!width || !height) return;
      const scale = Math.min(width, height * 1.6);
      const pts = blobs.map(b => [
        width * (b.bx + b.ax * Math.sin(t * b.sp + b.ph)),
        height * (b.by + b.ay * Math.cos(t * b.sp * 0.8 + b.ph * 1.3)),
        (b.r * scale) ** 2,
      ]);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, width, height);
      ctx.font = '600 8px "Cascadia Code", Consolas, ui-monospace, monospace';
      ctx.textBaseline = 'middle';
      ctx.textAlign = 'center';
      for (let y = cell / 2; y < height; y += cell) {
        for (let x = cell / 2; x < width; x += cell) {
          let field = 0;
          for (const [bx, by, r2] of pts) {
            const dx = x - bx;
            const dy = y - by;
            field += r2 / (dx * dx + dy * dy + 1);
          }
          if (field < 0.58) continue;
          const intensity = Math.min(1, (field - 0.58) / 2.5);
          const alpha = (0.38 + intensity * 0.58).toFixed(3);
          ctx.fillStyle = `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${alpha})`;
          const glyphIndex = 1 + Math.min(GLYPHS.length - 2, Math.floor(Math.sqrt(intensity) * (GLYPHS.length - 1)));
          ctx.fillText(GLYPHS[glyphIndex], x, y);
        }
      }
    };

    const loop = now => {
      if (isReducedMotion() || document.hidden) {
        raf = 0;
        speed = 0;
        target = 0;
        last = 0;
        return;
      }
      const dt = last ? Math.min(0.05, (now - last) / 1000) : 0;
      last = now;
      speed += (target - speed) * Math.min(1, dt * 4);
      t += dt * speed;
      draw();
      if (target > 0 || speed > 0.01) {
        raf = window.requestAnimationFrame(loop);
      } else {
        raf = 0;
        last = 0;
      }
    };

    const setActive = on => {
      if (!canAnimate || isReducedMotion()) return;
      target = on ? 1 : 0;
      if (on && !raf) {
        last = 0;
        raf = window.requestAnimationFrame(loop);
      }
    };

    hostCard.addEventListener('mouseenter', () => setActive(true));
    hostCard.addEventListener('mouseleave', () => setActive(false));
    hostCard.addEventListener('focusin', () => setActive(true));
    hostCard.addEventListener('focusout', () => setActive(false));
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && raf && canAnimate) {
        window.cancelAnimationFrame(raf);
        raf = 0;
        speed = 0;
        target = 0;
        last = 0;
      }
    });

    if (typeof window.ResizeObserver === 'function') {
      const ro = new window.ResizeObserver(() => {
        measure();
        draw();
      });
      ro.observe(banner);
    } else {
      window.addEventListener('resize', () => {
        measure();
        draw();
      });
    }
    measure();
    draw();
  }
}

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
// in the same session. Browser Escape and this button both exit fullscreen.
if (expand && typeof stage.requestFullscreen === 'function' && document.fullscreenEnabled) {
  expand.hidden = false;
  let pending = false;
  const updateExpansion = () => {
    const expanded = document.fullscreenElement === stage;
    expand.textContent = expanded ? 'Exit expanded workspace' : 'Expand workspace';
    expand.setAttribute('aria-expanded', String(expanded));
    if (frameShell?.style) {
      if (expanded) frameShell.style.height = '';
      else if (shellHeights.has(frameShell)) frameShell.style.height = `${shellHeights.get(frameShell)}px`;
      else measureSameOriginFrame(frame);
    }
  };
  document.addEventListener('fullscreenchange', updateExpansion);
  expand.addEventListener('click', async () => {
    if (pending) return;
    pending = true;
    expandStatus.textContent = '';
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
      source.searchParams.set('theme', 'light');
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

// Phase 6: Reading progress bar, right-rail IntersectionObserver TOC scroll-spy & SVG Lightbox
if (canEnhanceReading) {
  const isReadingPage = document.body?.classList?.contains('reading-page');
  const rightTocLinks = [...document.querySelectorAll('.reading-toc a[href^="#"]')];

  if (isReadingPage && (rightTocLinks.length > 0 || document.querySelector('.docs-tree') || document.querySelector('.mobile-outline'))) {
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

  if (rightTocLinks.length > 0) {
    const linkById = new Map();
    const sections = [];
    for (const link of rightTocLinks) {
      const rawHash = link.getAttribute('href') || '';
      const id = rawHash.startsWith('#') ? rawHash.slice(1) : '';
      const target = id ? document.getElementById(id) : null;
      if (id && target) {
        linkById.set(id, link);
        sections.push(target);
      }
    }
    let activeId = sections[0]?.id || '';
    const applyActiveToc = id => {
      if (!id || !linkById.has(id)) return;
      activeId = id;
      for (const [secId, anchor] of linkById) {
        const match = secId === id;
        anchor.classList.toggle('is-active', match);
        if (match) anchor.setAttribute('aria-current', 'location');
        else anchor.removeAttribute('aria-current');
      }
    };
    applyActiveToc(activeId);
    if (typeof window.IntersectionObserver === 'function' && sections.length > 0) {
      const visible = new Set();
      const observer = new window.IntersectionObserver(entries => {
        for (const entry of entries) {
          if (entry.isIntersecting) visible.add(entry.target.id);
          else visible.delete(entry.target.id);
        }
        const firstVisible = sections.find(sec => visible.has(sec.id));
        if (firstVisible) {
          applyActiveToc(firstVisible.id);
        } else {
          let passed = sections[0];
          for (const sec of sections) {
            if (sec.getBoundingClientRect().top <= 140) passed = sec;
          }
          if (passed) applyActiveToc(passed.id);
        }
      }, { rootMargin: '-72px 0px -65% 0px', threshold: [0, 0.25] });
      for (const sec of sections) observer.observe(sec);
    }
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
      svgLink.href = src;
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
        if (rawSrc && !fig.querySelector('.showcase-asset-links')) {
          const openSvg = document.createElement('a');
          openSvg.href = rawSrc;
          openSvg.target = '_blank';
          openSvg.rel = 'noopener';
          openSvg.textContent = 'SVG →';
          tools.append(openSvg);
        }
        if (drawioHref) {
          if (!fig.querySelector('.showcase-asset-links')) {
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
    let activeCat = 'all';
    const applyBlogFilter = () => {
      const q = (searchInput?.value || '').trim().toLowerCase();
      let shown = 0;
      for (const card of postCards) {
        const cat = (card.dataset?.blogCategory || '').toLowerCase();
        const hay = (card.dataset?.blogSearch || card.textContent || '').toLowerCase();
        const catOk = activeCat === 'all' || cat === activeCat;
        const queryOk = !q || hay.includes(q);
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
      btn.addEventListener('click', () => {
        activeCat = (btn.dataset?.filter || 'all').toLowerCase();
        for (const item of filterBtns) item.setAttribute('aria-pressed', String(item === btn));
        applyBlogFilter();
      });
    }
    searchInput?.addEventListener('input', applyBlogFilter);
    applyBlogFilter();
  }
}
