// Shared Sunlit Paper variant boot & toggle ('klein' default | 'forest').
(() => {
  'use strict';
  const STORAGE_KEY = 'sunlit-paper-variant';

  function getVariant() {
    return document.documentElement?.dataset?.paper === 'forest' ? 'forest' : 'klein';
  }

  function syncButtons(variant) {
    const isForest = variant === 'forest';
    const meta = document.querySelector?.('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', isForest ? '#f8f9f5' : '#fbfaf8');
    if (typeof document.querySelectorAll !== 'function') return;
    for (const btn of document.querySelectorAll('.paper-variant-btn, [data-paper-toggle]')) {
      btn.setAttribute('aria-pressed', String(isForest));
      const label = btn.querySelector?.('.paper-label');
      if (label) label.textContent = isForest ? 'Klein ink' : 'Forest ink';
    }
  }

  function applyVariant(variant, persist = true) {
    const next = variant === 'forest' ? 'forest' : 'klein';
    const root = document.documentElement;
    if (root && root.dataset) {
      if (next === 'forest') root.dataset.paper = 'forest';
      else delete root.dataset.paper;
    }
    if (persist) {
      try {
        if (typeof localStorage !== 'undefined') localStorage.setItem(STORAGE_KEY, next);
      } catch {}
    }
    syncButtons(next);
    if (typeof window !== 'undefined' && typeof window.dispatchEvent === 'function' && typeof CustomEvent === 'function') {
      window.dispatchEvent(new CustomEvent('sunlit:paperchange', { detail: { variant: next } }));
    }
  }

  // Zero-FOUC early read before paint.
  try {
    if (typeof localStorage !== 'undefined' && localStorage.getItem(STORAGE_KEY) === 'forest') {
      if (document.documentElement?.dataset) document.documentElement.dataset.paper = 'forest';
    }
  } catch {}

  function bind() {
    syncButtons(getVariant());
    if (typeof window === 'undefined' || window.__sunlitPaperBound) return;
    window.__sunlitPaperBound = true;
    if (typeof document.addEventListener === 'function') {
      document.addEventListener('click', event => {
        const btn = event.target?.closest?.('.paper-variant-btn, [data-paper-toggle]');
        if (!btn) return;
        applyVariant(getVariant() === 'forest' ? 'klein' : 'forest');
      });
    }
    if (typeof window.addEventListener === 'function') {
      window.addEventListener('storage', event => {
        if (event.key === STORAGE_KEY) {
          applyVariant(event.newValue === 'forest' ? 'forest' : 'klein', false);
        }
      });
    }
  }

  if (document.readyState === 'loading' && typeof document.addEventListener === 'function') {
    document.addEventListener('DOMContentLoaded', bind, { once: true });
  } else {
    bind();
  }
})();
