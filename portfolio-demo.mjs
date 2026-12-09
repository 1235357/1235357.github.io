// Keep the selected project in one native frame; changing it releases that page.
const stage = document.querySelector('.demo-stage');
const frame = stage?.querySelector('#project-demo');
const fullPage = stage?.querySelector('.demo-fullscreen-link');
const choices = [...(stage?.querySelectorAll('[data-demo-src]') ?? [])];
const expand = stage?.querySelector('.demo-expand-button');
const expandStatus = stage?.querySelector('.demo-expand-status');

// Site-wide Light (default policy) / Dark + vibrant accent switcher.
let currentTheme = 'light';
if (document.documentElement?.dataset && typeof document.querySelectorAll === 'function') {
  const THEME_KEY = 'portfolioTheme';
  const ACCENT_KEY = 'portfolioAccent';
  const VALID_ACCENTS = new Set(['cobalt', 'emerald', 'coral', 'violet']);
  const rootEl = document.documentElement;
  const themeToggle = document.querySelectorAll('[data-theme-toggle]')[0] || null;
  const accentButtons = [...document.querySelectorAll('[data-accent-pick]')];

  const resolveInitialTheme = () => {
    try {
      const saved = typeof localStorage !== 'undefined' ? localStorage.getItem(THEME_KEY) : null;
      if (saved === 'light' || saved === 'dark') return saved;
    } catch {}
    return 'light';
  };

  const resolveInitialAccent = () => {
    try {
      const saved = typeof localStorage !== 'undefined' ? localStorage.getItem(ACCENT_KEY) : null;
      if (saved && VALID_ACCENTS.has(saved)) return saved;
    } catch {}
    return 'cobalt';
  };

  const syncInteractiveFigureThemes = theme => {
    for (const iframe of document.querySelectorAll('iframe')) {
      try {
        const url = new URL(iframe.src, window.location.href);
        if (url.origin === window.location.origin && url.pathname.includes('/figures/') && !url.pathname.endsWith('.archify.html')) {
          if (url.searchParams.get('theme') !== theme) {
            url.searchParams.set('theme', theme);
            iframe.src = url.href;
          }
        }
      } catch {}
    }
  };

  const applyAppearance = (theme, accent) => {
    if (theme === 'light' || theme === 'dark') {
      rootEl.dataset.theme = theme;
      if (themeToggle) {
        themeToggle.setAttribute('aria-pressed', String(theme === 'dark'));
        themeToggle.textContent = theme === 'dark' ? 'Dark' : 'Light';
      }
      syncInteractiveFigureThemes(theme);
    }
    if (accent && VALID_ACCENTS.has(accent)) {
      rootEl.dataset.accent = accent;
      for (const btn of accentButtons) {
        btn.setAttribute('aria-pressed', String(btn.dataset.accentPick === accent));
      }
    }
  };

  currentTheme = resolveInitialTheme();
  let currentAccent = resolveInitialAccent();
  applyAppearance(currentTheme, currentAccent);

  themeToggle?.addEventListener('click', () => {
    currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
    try { if (typeof localStorage !== 'undefined') localStorage.setItem(THEME_KEY, currentTheme); } catch {}
    applyAppearance(currentTheme, currentAccent);
  });

  for (const btn of accentButtons) {
    btn.addEventListener('click', () => {
      const next = btn.dataset.accentPick;
      if (!next || !VALID_ACCENTS.has(next)) return;
      currentAccent = next;
      try { if (typeof localStorage !== 'undefined') localStorage.setItem(ACCENT_KEY, currentAccent); } catch {}
      applyAppearance(currentTheme, currentAccent);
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
    if (source.pathname.includes('/figures/') && !source.pathname.endsWith('.archify.html')) {
      source.searchParams.set('theme', currentTheme);
    }
    if (frame.src === source.href) return;
    frame.src = source.href;
    frame.title = `${choice.dataset.demoTitle} browser lab`;
    fullPage.href = source.href;
    for (const item of choices) item.setAttribute('aria-pressed', String(item === choice));
  });
}
