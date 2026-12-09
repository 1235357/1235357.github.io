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

// Site-wide unified Porcelain Light policy + vibrant accent switcher.
let currentAccent = 'cobalt';
if (document.documentElement?.dataset && canInspectManagedFrames) {
  const THEME_KEY = 'portfolioTheme';
  const ACCENT_KEY = 'portfolioAccent';
  const VALID_ACCENTS = new Set(['cobalt', 'emerald', 'coral', 'violet']);
  const rootEl = document.documentElement;
  const accentButtons = [...document.querySelectorAll('[data-accent-pick]')];

  try { if (typeof localStorage !== 'undefined') localStorage.removeItem(THEME_KEY); } catch {}
  rootEl.dataset.theme = 'light';

  const resolveInitialAccent = () => {
    try {
      const param = new URLSearchParams(window.location.search).get('accent');
      if (param && VALID_ACCENTS.has(param)) return param;
    } catch {}
    try {
      const saved = typeof localStorage !== 'undefined' ? localStorage.getItem(ACCENT_KEY) : null;
      if (saved && VALID_ACCENTS.has(saved)) return saved;
    } catch {}
    return 'cobalt';
  };

  const syncIframeAccents = (accent, { notifyLive = false } = {}) => {
    for (const iframe of document.querySelectorAll('iframe')) {
      try {
        const url = new URL(iframe.src, window.location.href);
        if (url.origin !== window.location.origin || url.pathname.endsWith('.archify.html')) continue;
        if (url.pathname.includes('/figures/')) {
          const curTheme = url.searchParams.get('theme');
          const curAccent = url.searchParams.get('accent') || 'cobalt';
          if (curTheme !== 'light' || curAccent !== accent) {
            url.searchParams.set('theme', 'light');
            url.searchParams.set('accent', accent);
            if (!notifyLive) iframe.src = url.href;
          }
          if (iframe === frame && fullPage) {
            const standaloneUrl = new URL(url.href);
            standaloneUrl.searchParams.set('theme', 'light');
            standaloneUrl.searchParams.set('accent', accent);
            standaloneUrl.searchParams.delete('embed');
            fullPage.href = standaloneUrl.href;
          }
        }
        if (notifyLive) {
          iframe.contentWindow?.postMessage?.({ type: 'portfolio-accent', accent }, window.location.origin);
        }
      } catch {}
    }
  };

  const applyAccent = (accent, options) => {
    rootEl.dataset.theme = 'light';
    if (accent && VALID_ACCENTS.has(accent)) {
      currentAccent = accent;
      rootEl.dataset.accent = accent;
      for (const btn of accentButtons) {
        btn.setAttribute('aria-pressed', String(btn.dataset.accentPick === accent));
      }
      syncIframeAccents(accent, options);
    }
  };

  applyAccent(resolveInitialAccent(), { notifyLive: false });

  for (const btn of accentButtons) {
    btn.addEventListener('click', () => {
      const next = btn.dataset.accentPick;
      if (!next || !VALID_ACCENTS.has(next)) return;
      try { if (typeof localStorage !== 'undefined') localStorage.setItem(ACCENT_KEY, next); } catch {}
      applyAccent(next, { notifyLive: true });
    });
  }

  window.addEventListener('storage', event => {
    if (event.key === ACCENT_KEY && event.newValue && VALID_ACCENTS.has(event.newValue)) {
      applyAccent(event.newValue, { notifyLive: true });
    }
  });
}

// Smoothly resize same-origin demo/showcase shells via postMessage and load fallback.
if (canInspectManagedFrames) {
  const managedIframes = [...document.querySelectorAll('.demo-frame-shell iframe')];
  for (const iframe of managedIframes) {
    iframe.addEventListener('load', () => {
      measureSameOriginFrame(iframe);
      try {
        iframe.contentWindow?.postMessage?.({ type: 'portfolio-accent', accent: currentAccent }, window.location.origin);
      } catch {}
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
      source.searchParams.set('accent', currentAccent);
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
