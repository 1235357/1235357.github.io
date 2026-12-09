// Keep the selected project in one native frame; changing it releases that page.
const stage = document.querySelector('.demo-stage');
const frame = stage?.querySelector('#project-demo');
const fullPage = stage?.querySelector('.demo-fullscreen-link');
const demoTitle = stage?.querySelector('#demo-title');
const demoSubtitle = stage?.querySelector('.demo-stage-subtitle');
const choices = [...(stage?.querySelectorAll('[data-demo-src]') ?? [])];
const expand = stage?.querySelector('.demo-expand-button');
const expandStatus = stage?.querySelector('.demo-expand-status');

// Site-wide unified Porcelain Light policy + vibrant accent switcher.
let currentAccent = 'cobalt';
if (document.documentElement?.dataset && typeof document.querySelectorAll === 'function') {
  const THEME_KEY = 'portfolioTheme';
  const ACCENT_KEY = 'portfolioAccent';
  const VALID_ACCENTS = new Set(['cobalt', 'emerald', 'coral', 'violet']);
  const rootEl = document.documentElement;
  const accentButtons = [...document.querySelectorAll('[data-accent-pick]')];

  try { if (typeof localStorage !== 'undefined') localStorage.removeItem(THEME_KEY); } catch {}
  rootEl.dataset.theme = 'light';

  const resolveInitialAccent = () => {
    try {
      const saved = typeof localStorage !== 'undefined' ? localStorage.getItem(ACCENT_KEY) : null;
      if (saved && VALID_ACCENTS.has(saved)) return saved;
    } catch {}
    return 'cobalt';
  };

  const syncInteractiveFigureAccents = accent => {
    for (const iframe of document.querySelectorAll('iframe')) {
      try {
        const url = new URL(iframe.src, window.location.href);
        if (url.origin === window.location.origin && url.pathname.includes('/figures/') && !url.pathname.endsWith('.archify.html')) {
          const curTheme = url.searchParams.get('theme');
          const curAccent = url.searchParams.get('accent') || 'cobalt';
          if (curTheme !== 'light' || curAccent !== accent) {
            url.searchParams.set('theme', 'light');
            url.searchParams.set('accent', accent);
            iframe.src = url.href;
          }
          if (iframe === frame && fullPage) {
            const standaloneUrl = new URL(url.href);
            standaloneUrl.searchParams.set('theme', 'light');
            standaloneUrl.searchParams.set('accent', accent);
            standaloneUrl.searchParams.delete('embed');
            fullPage.href = standaloneUrl.href;
          }
        }
      } catch {}
    }
  };

  const applyAccent = accent => {
    rootEl.dataset.theme = 'light';
    if (accent && VALID_ACCENTS.has(accent)) {
      rootEl.dataset.accent = accent;
      for (const btn of accentButtons) {
        btn.setAttribute('aria-pressed', String(btn.dataset.accentPick === accent));
      }
      syncInteractiveFigureAccents(accent);
    }
  };

  currentAccent = resolveInitialAccent();
  applyAccent(currentAccent);

  for (const btn of accentButtons) {
    btn.addEventListener('click', () => {
      const next = btn.dataset.accentPick;
      if (!next || !VALID_ACCENTS.has(next)) return;
      currentAccent = next;
      try { if (typeof localStorage !== 'undefined') localStorage.setItem(ACCENT_KEY, currentAccent); } catch {}
      applyAccent(currentAccent);
    });
  }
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
    if (frame.src === source.href) return;
    frame.src = source.href;
    frame.title = `${choice.dataset.demoTitle} browser lab`;
    if (demoTitle && choice.dataset.demoTitle) demoTitle.textContent = choice.dataset.demoTitle;
    if (demoSubtitle && choice.dataset.demoSubtitle) demoSubtitle.textContent = choice.dataset.demoSubtitle;
    const standaloneUrl = new URL(source.href);
    if (isInteractiveFigure) standaloneUrl.searchParams.delete('embed');
    fullPage.href = standaloneUrl.href;
    for (const item of choices) item.setAttribute('aria-pressed', String(item === choice));
  });
}
