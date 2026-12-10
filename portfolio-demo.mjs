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
