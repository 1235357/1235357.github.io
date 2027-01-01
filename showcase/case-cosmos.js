// Case-study planetary horizon runtime: 16 inline sandboxes, 5-role tag spotlighting,
// mini local constellation SVG, and Obsidian .case-peek hovercards.
(() => {
  'use strict';
  const desk = document.querySelector('.planet-desk');
  if (!desk) return;

  const slug = desk.dataset.slug || '';
  const parts = [...desk.querySelectorAll('[data-component]')];
  for (const part of parts) {
    part.addEventListener('click', () => {
      for (const peer of parts) peer.setAttribute('aria-pressed', String(peer === part));
      document.getElementById('component-detail').textContent = part.dataset.component;
    });
  }
  const universe = window.knowledgeUniverse || null;
  const notes = Array.isArray(window.knowledgeNotes) ? window.knowledgeNotes : [];
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const BOOK_BASE = 'https://1235357.github.io/agent-delivery-handbook/notes/';

  // Index handbook notes by filename for instant lookup.
  const notesByUrl = new Map();
  notes.forEach((n, idx) => {
    if (n && n.url) notesByUrl.set(n.url, { ...n, num: idx + 1 });
  });

  // Index universe planets & project satellites defensively across schema shapes.
  const bodiesBySlug = new Map();
  const bodiesById = new Map();
  if (universe) {
    const list = [
      ...(Array.isArray(universe.planets) ? universe.planets.map(p => ({ ...p, kindLabel: 'Flagship Planet' })) : []),
      ...(Array.isArray(universe.satellites)
        ? universe.satellites
          .filter(s => s && (s.kind === 'satellite' || String(s.href || '').startsWith('projects/')))
          .map(s => ({ ...s, kindLabel: 'Satellite Planet' }))
        : []),
    ];
    for (const item of list) {
      if (item.slug) bodiesBySlug.set(item.slug, item);
      if (item.key) bodiesById.set(item.key, item);
      if (item.id) bodiesById.set(item.id, item);
      if (item.slug) bodiesById.set(item.slug, item);
    }
  }

  function resolveBody(idOrSlug) {
    return bodiesBySlug.get(idOrSlug) || bodiesById.get(idOrSlug) || null;
  }

  // 0. Paper variant toggle ('klein' default | 'forest') shared across origin.
  function initPaperVariantToggle() {
    const STORAGE_KEY = 'sunlit-paper-variant';
    const root = document.documentElement;
    const getVariant = () => (root?.dataset?.paper === 'forest' ? 'forest' : 'klein');
    const syncButtons = variant => {
      const isForest = variant === 'forest';
      const meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute('content', isForest ? '#f8f9f5' : '#fbfaf8');
      for (const btn of document.querySelectorAll('.paper-variant-btn, [data-paper-toggle]')) {
        btn.setAttribute('aria-pressed', String(isForest));
        const label = btn.querySelector('.paper-label');
        if (label) label.textContent = isForest ? 'Klein ink' : 'Forest ink';
      }
    };
    const applyVariant = (variant, persist = true) => {
      const next = variant === 'forest' ? 'forest' : 'klein';
      if (root?.dataset) {
        if (next === 'forest') root.dataset.paper = 'forest';
        else delete root.dataset.paper;
      }
      if (persist) {
        try { if (typeof localStorage !== 'undefined') localStorage.setItem(STORAGE_KEY, next); } catch {}
      }
      syncButtons(next);
      window.dispatchEvent(new CustomEvent('sunlit:paperchange', { detail: { variant: next } }));
    };
    syncButtons(getVariant());
    if (!window.__sunlitPaperBound) {
      window.__sunlitPaperBound = true;
      document.addEventListener('click', event => {
        const btn = event.target?.closest?.('.paper-variant-btn, [data-paper-toggle]');
        if (!btn) return;
        applyVariant(getVariant() === 'forest' ? 'klein' : 'forest');
      });
      window.addEventListener('storage', event => {
        if (event.key === STORAGE_KEY) {
          applyVariant(event.newValue === 'forest' ? 'forest' : 'klein', false);
        }
      });
    }
  }

  // 1. Hydrate all inline interactive Condition-Shift Sandboxes.
  function initSandboxes() {
    const painting = desk.querySelector('[data-ink-path]');
    if (painting) {
      const captions = {
        screen: 'The sun sits beside the clock. Switch to the case and watch the top left corner.',
        case: 'The camera opening covers the sun. The picture has not moved.',
        shift: 'The sun clears the camera, but the boat is closer to the bottom. Check both edges before printing.'
      };
      const choices = painting.querySelectorAll('[data-ink]');
      for (const button of choices) {
        button.addEventListener('click', () => {
          painting.dataset.mode = button.dataset.ink;
          for (const choice of choices) choice.setAttribute('aria-pressed', String(choice === button));
          painting.querySelector('[role=status]').textContent = captions[button.dataset.ink];
        });
      }
    }


    const sandboxes = [...document.querySelectorAll('.case-sandbox[data-sandbox]')];
    for (const box of sandboxes) {
      const buttons = [...box.querySelectorAll('[data-sb-btn]')];
      const states = [...box.querySelectorAll('[data-sb-state]')];

      function activate(index) {
        buttons.forEach((btn, i) => btn.setAttribute('aria-pressed', String(i === index)));
        states.forEach((panel, i) => {
          panel.hidden = i !== index;
          // Reset any replay toggle when switching conditions.
          const primary = panel.querySelector('.sb-primary');
          const replayPanel = panel.querySelector('.sb-replay-panel');
          const replayBtn = panel.querySelector('.sb-replay-btn');
          if (primary && replayPanel && replayBtn) {
            primary.hidden = false;
            replayPanel.hidden = true;
            replayBtn.textContent = replayBtn.dataset.replayLabel || 'Try again →';
          }
          const cDef = panel.querySelector('[data-cinema-default]');
          const cRace = panel.querySelector('[data-cinema-race]');
          const cBtn = panel.querySelector('[data-cinema-switch]');
          if (cDef && cRace && cBtn) {
            cDef.hidden = false;
            cRace.hidden = true;
            cBtn.setAttribute('aria-pressed','false');
            cBtn.textContent = cBtn.dataset.defaultLabel || 'Simulate episode switch →';
          }
        });
      }

      // Keep the address shareable without scrolling away from the controls
      // or adding a Back entry for every arrow key.
      function selectCondition(index) {
        activate(index);
        const id = states[index]?.id;
        if (!id || location.hash === '#' + id) return;
        try {
          window.history.replaceState(window.history.state, '', '#' + id);
        } catch {
          // A sandboxed preview can disallow history changes. Keep it usable.
        }
      }

      buttons.forEach((btn, i) => {
        btn.addEventListener('click', () => selectCondition(i));
        btn.addEventListener('keydown', e => {
          if (e.altKey || e.ctrlKey || e.metaKey) return;
          if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) return;
          e.preventDefault();
          const next = e.key === 'Home' ? 0 : e.key === 'End' ? buttons.length - 1
            : (i + (e.key === 'ArrowRight' ? 1 : buttons.length - 1)) % buttons.length;
          selectCondition(next);
          buttons[next].focus();
        });
      });

      // A link to a particular comparison should also reveal its hidden panel;
      // links to folded drawers open their enclosing <details>.
      function revealCondition() {
        const index = states.findIndex(state => state.id && location.hash === '#' + state.id);
        if (index >= 0) {
          activate(index);
          box.scrollIntoView({block: 'center'});
          return;
        }
        revealHashTarget();
      }
      revealCondition();
      window.addEventListener('hashchange', revealCondition);

      // Replay / reset button (e.g., Agent Continue pairing retry).
      for (const replayBtn of box.querySelectorAll('.sb-replay-btn')) {
        const panel = replayBtn.closest('.sb-state');
        const primary = panel?.querySelector('.sb-primary');
        const replayPanel = panel?.querySelector('.sb-replay-panel');
        if (!primary || !replayPanel) continue;
        replayBtn.addEventListener('click', () => {
          const showingReplay = !replayPanel.hidden;
          replayPanel.hidden = showingReplay;
          primary.hidden = !showingReplay;
          replayBtn.textContent = showingReplay
            ? (replayBtn.dataset.replayLabel || 'Try again →')
            : '↺ Reset condition';
        });
      }

      // Interactive controls for Spartina Studio V28 4-mode sandbox.
      for (const slider of box.querySelectorAll('[data-angle-slider]')) {
        const card = slider.closest('.sb-case3d');
        const out = slider.closest('.sb-angle-control')?.querySelector('[data-angle-out]');
        const glareOut = card?.querySelector('[data-glare-out]');
        const shadowOut = card?.querySelector('[data-shadow-out]');
        if (!card) continue;
        slider.addEventListener('input', () => {
          const deg = Number(slider.value) || 0;
          const glint = 50 - deg;
          const shadowDx = Math.round(-deg * 0.45);
          card.style.setProperty('--yaw', deg + 'deg');
          card.style.setProperty('--glint', glint + '%');
          card.style.setProperty('--shadow-dx', shadowDx + 'px');
          if (out) out.textContent = deg + '°';
          if (glareOut) glareOut.textContent = glint + '% across back';
          if (shadowOut) shadowOut.textContent = (shadowDx >= 0 ? '+' : '') + shadowDx + ' px';
        });
      }

      for (const model of box.querySelectorAll('[data-fit-model]')) {
        const card = model.closest('.sb-case3d');
        const toggle = card.querySelector('[data-fit-enabled]');
        function renderCrop() {
          const {start, end, down} = model.selectedOptions[0].dataset;
          const active = toggle.checked;
          card.querySelector('[data-fit-zoom]').textContent = active ? '115%' : '100%';
          card.querySelector('[data-fit-y]').textContent = active ? down + '%' : '0%';
          card.querySelector('[data-fit-dpi]').textContent = active ? end : start;
          card.style.setProperty('--crop-y', active ? down + '%' : '0%');
          card.style.setProperty('--crop-scale', active ? '1.15' : '1');
        }
        model.addEventListener('change', renderCrop);
        toggle.addEventListener('change', renderCrop);
        renderCrop();
      }

      for (const slider of box.querySelectorAll('[data-split-slider]')) {
        const card = slider.closest('.sb-case3d');
        const out = slider.closest('.sb-angle-control')?.querySelector('[data-split-out]');
        if (!card) continue;
        slider.addEventListener('input', () => {
          const mm = Number(slider.value) || 0;
          card.style.setProperty('--split', (mm * 1.15).toFixed(1) + 'px');
          if (out) out.textContent = mm + ' mm';
        });
      }

      for (const slider of box.querySelectorAll('[data-light-slider]')) {
        const card = slider.closest('.sb-case3d');
        const out = slider.closest('.sb-angle-control')?.querySelector('[data-light-out]');
        const lenOut = card?.querySelector('[data-shadow-len-out]');
        const sunEl = card?.querySelector('[data-rim-sun]');
        const rayEl = card?.querySelector('[data-rim-ray]');
        const rectEl = card?.querySelector('[data-rim-shadow-rect]');
        if (!card) continue;
        slider.addEventListener('input', () => {
          const deg = Number(slider.value) || 0;
          const shadowMm = 1.40 * (1.1 + Math.abs(deg) * 0.05);
          const sunX = 160 + deg * 3.0;
          const span = 26 + Math.abs(deg) * 1.65;
          const shLeft = deg >= 0 ? Math.max(28, 132 - span) : 166;
          const shWidth = deg >= 0 ? 132 - shLeft : Math.min(292, 166 + span) - 166;
          if (out) out.textContent = (deg >= 0 ? '+' : '') + deg + '°';
          if (lenOut) lenOut.textContent = shadowMm.toFixed(2) + ' mm (varies)';
          if (sunEl) sunEl.setAttribute('cx', sunX.toFixed(1));
          if (rayEl) rayEl.setAttribute('x1', sunX.toFixed(1));
          if (rectEl) {
            rectEl.setAttribute('x', shLeft.toFixed(1));
            rectEl.setAttribute('width', Math.max(12, shWidth).toFixed(1));
          }
        });
      }

      for (const swBtn of box.querySelectorAll('[data-cinema-switch]')) {
        const panel = swBtn.closest('.sb-cinema-panel');
        const cDef = panel?.querySelector('[data-cinema-default]');
        const cRace = panel?.querySelector('[data-cinema-race]');
        if (!cDef || !cRace) continue;
        swBtn.addEventListener('click', () => {
          const showingRace = !cRace.hidden;
          cRace.hidden = showingRace;
          swBtn.setAttribute('aria-pressed',String(!showingRace));
          cDef.hidden = !showingRace;
          swBtn.textContent = showingRace
            ? (swBtn.dataset.defaultLabel || 'Simulate episode switch →')
            : (swBtn.dataset.activeLabel || '↺ Show autoplay fallback trace');
        });
      }
    }
  }

  // 2. Tag Spotlight filter pills (#c / #e / #d / #t / #v) + On This Planet scroll-spy.
  function initSpotlightAndOutline() {
    const passages = [...document.querySelectorAll('.passage[data-role]')];
    const pills = [...desk.querySelectorAll('[data-filter-role]')];
    const outlineLinks = [...desk.querySelectorAll('.outline-milestones a[href^="#"]')];

    function setSpotlight(role) {
      const next = desk.dataset.spotlight === role ? '' : role;
      if (next) desk.dataset.spotlight = next;
      else delete desk.dataset.spotlight;

      for (const btn of pills) {
        btn.setAttribute('aria-pressed', String(btn.dataset.filterRole === next));
      }
      let firstMatch = null;
      for (const sec of passages) {
        const match = Boolean(next && sec.dataset.role === next);
        sec.classList.toggle('lit', match);
        if (match && !firstMatch) firstMatch = sec;
      }
      if (firstMatch) {
        const rect = firstMatch.getBoundingClientRect();
        if (rect.top < 40 || rect.top > innerHeight * 0.72) {
          firstMatch.scrollIntoView({
            behavior: reducedMotion.matches ? 'auto' : 'smooth',
            block: 'start',
          });
        }
      }
    }

    for (const btn of pills) {
      btn.addEventListener('click', () => setSpotlight(btn.dataset.filterRole || ''));
    }
    for (const sec of passages) {
      sec.addEventListener('click', e => {
        if (!desk.dataset.spotlight || sec.classList.contains('lit')) return;
        if (e.target.closest('a,button,summary,input')) return;
        setSpotlight('');
      });
    }
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && desk.dataset.spotlight) setSpotlight('');
    });

    // Scroll-spy for the 5 milestones in left rail.
    if (outlineLinks.length && 'IntersectionObserver' in window) {
      const linkById = new Map(outlineLinks.map(a => [a.getAttribute('href').slice(1), a]));
      const visible = new Set();
      function updateCurrent() {
        let activeId = passages[0]?.id || '';
        for (const sec of passages) {
          if (visible.has(sec.id)) {
            activeId = sec.id;
            break;
          }
        }
        for (const [id, link] of linkById) {
          if (id === activeId) link.setAttribute('aria-current', 'location');
          else link.removeAttribute('aria-current');
        }
      }
      const observer = new IntersectionObserver(entries => {
        for (const entry of entries) {
          if (entry.isIntersecting) visible.add(entry.target.id);
          else visible.delete(entry.target.id);
        }
        updateCurrent();
      }, { rootMargin: '-12% 0px -58% 0px', threshold: 0.01 });
      passages.forEach(sec => observer.observe(sec));
      updateCurrent();
    }
  }

  // 3. Enrich right-wing notes & connected planets from window.knowledgeNotes / window.knowledgeUniverse.
  function enrichGraphPanels() {
    // Sync chapter numbers & titles with sky-index.js when available.
    for (const link of document.querySelectorAll('.note-links a[data-peek-note]')) {
      const info = notesByUrl.get(link.dataset.peekNote);
      if (!info) continue;
      const numEl = link.querySelector('.note-num');
      if (numEl) numEl.textContent = 'Ch. ' + String(info.num).padStart(2, '0');
    }

    // Merge extra connected planets from window.knowledgeUniverse.edges (strictly skipping archived).
    if (!universe || !Array.isArray(universe.edges)) return;
    const currentBody = resolveBody(slug);
    const currentIds = new Set([slug, currentBody?.key, currentBody?.id].filter(Boolean));
    const lists = [...document.querySelectorAll('.planet-links')];
    for (const ul of lists) {
      const existing = new Set([...ul.querySelectorAll('a[data-peek-planet]')].map(a => a.dataset.peekPlanet));
      for (const edge of universe.edges) {
        if (existing.size >= 4) break;
        const a = edge.from ?? edge.source ?? edge.a;
        const b = edge.to ?? edge.target ?? edge.b;
        const otherId = currentIds.has(a) ? b : currentIds.has(b) ? a : null;
        if (!otherId || typeof otherId !== 'string') continue;
        const target = resolveBody(otherId);
        if (!target || !target.slug || target.slug === slug) continue;
        if (target.href && !String(target.href).startsWith('projects/')) continue;
        if (existing.has(target.slug)) continue;
        existing.add(target.slug);
        const li = document.createElement('li');
        const link = document.createElement('a');
        link.href = target.slug + '.html';
        link.dataset.peekPlanet = target.slug;
        link.dataset.peekThumb = '../' + target.slug + '.svg';
        if (target.summary) link.dataset.caption = target.summary;
        const dot = document.createElement('span');
        dot.className = 'planet-dot';
        dot.setAttribute('aria-hidden', 'true');
        dot.style.setProperty('--dot-ink', target.color || '#002fa7');
        dot.style.setProperty('--dot-fill', target.pigment || '#a4bdff');
        const copy = document.createElement('span');
        copy.className = 'conn-copy';
        const strong = document.createElement('strong');
        strong.textContent = target.title || target.slug;
        const small = document.createElement('small');
        small.textContent = edge.label || target.subject || 'Related planet';
        copy.append(strong, small);
        link.append(dot, copy);
        li.append(link);
        ul.append(li);
      }
    }
  }

  const SHORT_LABELS = {
    'agent-continue': 'Agent Continue',
    'weflow-harness': 'WeFlow',
    'spartina-studio': 'Spartina 3D',
    'artisk-agent-product': 'Artisk',
    'financial-rag': 'Financial RAG',
    'browser-rag-evidence-inspector': 'PDF Inspector',
    'osef-video-evidence': 'OSEF v3',
    'llava-gi': 'LLaVA-GI',
    'zebra-techdocs': 'Forge × Zebra',
    'cs496-support-evidence-gate': 'CS 496 Gate',
    'heterogeneous-systems': 'Local MoE',
    'qwen-tool-call-controller': 'Qwen Ctrl',
    'debate-engine': 'DebateEngine',
    'newspulse-cs310': 'NewsPulse',
    'wku-overseas-lead-qualification': 'Sales Lead Review',
  };

  function shortPlanetLabel(targetSlug, fallback) {
    if (SHORT_LABELS[targetSlug]) return SHORT_LABELS[targetSlug];
    const clean = String(fallback || targetSlug || '').trim();
    return clean.length > 14 ? clean.slice(0, 14).trimEnd() : clean;
  }

  // 4. Render Mini Local Constellation SVG in left wing.
  function renderLocalConstellation() {
    const slot = desk.querySelector('.constellation-slot[data-constellation]');
    if (!slot) return;
    const ns = 'http://www.w3.org/2000/svg';
    const el = (tag, attrs = {}) => {
      const node = document.createElementNS(ns, tag);
      for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
      return node;
    };

    const cs = getComputedStyle(document.documentElement);
    const tok = (name, fb) => cs.getPropertyValue(name).trim() || fb;
    const accentInk = tok('--blue', '#002fa7');
    const elevatedBg = tok('--elevated', '#fffefc');
    const lineInk = tok('--line', '#dfe2e4');
    const lineSubtleInk = tok('--line-subtle', '#d8d6d2');
    const grayInk = tok('--gray', '#56616f');

    const centerName = shortPlanetLabel(slug, slot.dataset.planetName || slug);
    const rawCenterInk = slot.dataset.planetColor || '#002fa7';
    const centerInk = rawCenterInk.toLowerCase() === '#002fa7' ? accentInk : rawCenterInk;
    const centerFill = slot.dataset.planetPigment || '#a4bdff';

    // Gather up to 3 connected planets and up to 3 linked notes from the rendered graph panel.
    const siblingEls = [...desk.querySelectorAll('.wing-next .planet-links a[data-peek-planet]')].slice(0, 3);
    const noteEls = [...desk.querySelectorAll('.wing-next .note-links a[data-peek-note]')].slice(0, 3);

    const svg = el('svg', {
      viewBox: '0 0 244 194',
      role: 'group',
      'aria-label': 'Projects and notes related to ' + centerName,
    });

    const cx = 122, cy = 96;
    // Soft hand-inked orbital rings.
    svg.append(
      el('ellipse', { cx, cy, rx: 64, ry: 42, fill: 'none', stroke: lineInk, 'stroke-width': 1, 'stroke-dasharray': '3 3' }),
      el('ellipse', { cx, cy, rx: 94, ry: 65, fill: 'none', stroke: lineSubtleInk, 'stroke-width': 0.9 })
    );

    const edgesGroup = el('g');
    const nodesGroup = el('g');
    svg.append(edgesGroup, nodesGroup);

    // Inner ring: connected sibling planets with generous horizontal separation.
    const planetAngles = [-2.58, -0.56, 1.57];
    siblingEls.forEach((anchor, i) => {
      const a = planetAngles[i % planetAngles.length];
      const x = +(cx + 64 * Math.cos(a)).toFixed(1);
      const y = +(cy + 42 * Math.sin(a)).toFixed(1);
      const targetSlug = anchor.dataset.peekPlanet || '';
      const body = resolveBody(targetSlug);
      const dotEl = anchor.querySelector('.planet-dot');
      const rawInk = body?.color || dotEl?.style.getPropertyValue('--dot-ink') || '#002fa7';
      const ink = rawInk.toLowerCase() === '#002fa7' ? accentInk : rawInk;
      const fill = body?.pigment || dotEl?.style.getPropertyValue('--dot-fill') || '#a4bdff';
      const rawTitle = anchor.querySelector('strong')?.textContent?.trim() || targetSlug;
      const shortTitle = shortPlanetLabel(targetSlug, rawTitle);

      const mx = (cx + x) / 2 + (i === 1 ? 6 : -6);
      const my = (cy + y) / 2 - 5;
      edgesGroup.append(el('path', {
        d: `M ${cx} ${cy} Q ${mx.toFixed(1)} ${my.toFixed(1)} ${x} ${y}`,
        fill: 'none', stroke: ink, 'stroke-opacity': 0.55, 'stroke-width': 1.25,
      }));

      const gLink = el('a', { href: anchor.getAttribute('href') || '#', class: 'mini-node' });
      gLink.dataset.peekPlanet = targetSlug;
      gLink.setAttribute('aria-label', rawTitle);
      gLink.append(el('circle', { cx: x, cy: y, r: 13, fill: 'transparent' }));
      if (anchor.dataset.peekThumb) gLink.dataset.peekThumb = anchor.dataset.peekThumb;
      if (anchor.dataset.caption) gLink.dataset.caption = anchor.dataset.caption;
      gLink.append(
        el('circle', { cx: x, cy: y, r: 6.6, fill, stroke: ink, 'stroke-width': 1.5 }),
        el('circle', { cx: x - 2, cy: y - 2, r: 1.4, fill: elevatedBg })
      );
      const label = el('text', {
        x: x,
        y: y + (y >= cy ? 16 : -11),
        'text-anchor': 'middle',
      });
      label.textContent = shortTitle;
      gLink.append(label);
      nodesGroup.append(gLink);
    });

    // Outer arc: linked engineering note moons.
    const noteAngles = [-1.57, 0.36, 2.78];
    noteEls.forEach((anchor, i) => {
      const a = noteAngles[i % noteAngles.length];
      const x = +(cx + 94 * Math.cos(a)).toFixed(1);
      const y = +(cy + 65 * Math.sin(a)).toFixed(1);
      const url = anchor.dataset.peekNote || '';
      const info = notesByUrl.get(url);
      const numLabel = info ? 'Ch.' + info.num : (anchor.querySelector('.note-num')?.textContent?.replace(/\s+/g, '') || 'Note');

      edgesGroup.append(el('line', {
        x1: cx, y1: cy, x2: x, y2: y,
        stroke: grayInk, 'stroke-opacity': 0.36, 'stroke-width': 1, 'stroke-dasharray': '2.5 2.5',
      }));

      const gLink = el('a', { href: anchor.getAttribute('href') || (BOOK_BASE + url), class: 'mini-node' });
      gLink.dataset.peekNote = url;
      gLink.setAttribute('aria-label', info?.title || anchor.textContent.trim());
      gLink.append(el('circle', { cx: x, cy: y, r: 13, fill: 'transparent' }));
      gLink.append(el('polygon', {
        points: `${x},${y - 5.2} ${x + 5.2},${y} ${x},${y + 5.2} ${x - 5.2},${y}`,
        fill: elevatedBg, stroke: accentInk, 'stroke-width': 1.35,
      }));
      const label = el('text', {
        x: x,
        y: y + (y >= cy ? 14 : -8),
        'text-anchor': 'middle',
      });
      label.textContent = numLabel;
      gLink.append(label);
      nodesGroup.append(gLink);
    });

    // Center: current planet globe.
    const centerGroup = el('g');
    centerGroup.append(
      el('circle', { cx: cx + 1.5, cy: cy + 2, r: 13.5, fill: 'rgba(23,32,58,.11)' }),
      el('circle', { cx, cy, r: 13.2, fill: centerFill, stroke: centerInk, 'stroke-width': 2 }),
      el('path', {
        d: `M ${cx - 11} ${cy - 3} Q ${cx} ${cy + 3} ${cx + 11} ${cy - 4}`,
        fill: 'none', stroke: centerInk, 'stroke-opacity': 0.4, 'stroke-width': 1.1,
      }),
      el('circle', { cx: cx - 4.2, cy: cy - 4.2, r: 2.3, fill: elevatedBg })
    );
    const centerLabel = el('text', {
      x: cx,
      y: cy + 25,
      'text-anchor': 'middle',
      style: 'font:640 10px/1.15 var(--ui);fill:var(--ink);paint-order:stroke;stroke:var(--desk-bg,#f5f4f1);stroke-width:3.2px;stroke-linejoin:round',
    });
    centerLabel.textContent = centerName;
    centerGroup.append(centerLabel);
    nodesGroup.append(centerGroup);

    slot.replaceChildren(svg);
  }

  // 5. Obsidian .case-peek hovercards for planets, horizon wings, mini constellation, and handbook notes.
  function initObsidianPeek() {
    const trigger = '[data-peek-planet], [data-peek-note]';
    if (!document.querySelector(trigger)) return;

    const card = document.createElement('aside');
    card.id = 'case-peek';
    card.className = 'case-peek';
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-labelledby', 'case-peek-title');
    card.hidden = true;

    const body = document.createElement('div');
    body.className = 'case-peek-body';

    const head = document.createElement('div');
    head.className = 'case-peek-head';
    const pill = document.createElement('span');
    pill.className = 'case-peek-pill';
    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'case-peek-close';
    closeBtn.setAttribute('aria-label', 'Close preview');
    closeBtn.textContent = '×';
    head.append(pill, closeBtn);

    const titleEl = document.createElement('strong');
    titleEl.id = 'case-peek-title';
    titleEl.className = 'case-peek-title';
    const summaryEl = document.createElement('p');
    summaryEl.id = 'case-peek-summary';
    summaryEl.className = 'case-peek-summary';
    const thumbEl = document.createElement('img');
    thumbEl.className = 'case-peek-thumb';
    thumbEl.alt = '';
    thumbEl.hidden = true;

    const foot = document.createElement('div');
    foot.className = 'case-peek-foot';
    const jumpEl = document.createElement('a');
    jumpEl.className = 'case-peek-jump';
    foot.append(jumpEl);

    body.append(head, titleEl, summaryEl, thumbEl, foot);
    card.append(body);
    document.body.append(card);

    let active = null;
    let timer = 0;
    let lastHiddenAt = 0;

    function hide() {
      clearTimeout(timer);
      if (active) {
        active.removeAttribute('aria-describedby');
        active = null;
      }
      if (!card.hidden) {
        card.hidden = true;
        lastHiddenAt = Date.now();
      }
    }

    function position(anchor) {
      const r = anchor.getBoundingClientRect();
      const vw = document.documentElement.clientWidth || innerWidth;
      const vh = document.documentElement.clientHeight || innerHeight;
      const pad = 12;
      const cw = Math.min(card.offsetWidth || 340, Math.max(0, vw - pad * 2));
      const ch = Math.min(card.offsetHeight || 190, Math.max(0, vh - pad * 2));
      let side = 'below';
      let left = r.left;
      let top = r.bottom + 10;

      // Prefer side placement when triggered from left or right wings and horizontal room permits.
      if (anchor.closest('.wing-prev') && r.right + 12 + cw <= vw - pad) {
        side = 'right';
        left = r.right + 12;
        top = Math.max(pad, Math.min(r.top, vh - ch - pad));
      } else if (anchor.closest('.wing-next') && r.left - 12 - cw >= pad) {
        side = 'left';
        left = r.left - cw - 12;
        top = Math.max(pad, Math.min(r.top, vh - ch - pad));
      } else {
        const spaceAbove = r.top - pad - 10;
        const spaceBelow = vh - r.bottom - pad - 10;
        if (spaceAbove >= ch || (spaceBelow < ch && spaceAbove > spaceBelow)) {
          side = 'above';
          top = r.top - ch - 10;
        }
        left = Math.max(pad, Math.min(r.left, vw - cw - pad));
      }

      // Final viewport clamp so hovercards never clip off-screen at 1440x900 or 390x844.
      left = Math.max(pad, Math.min(left, vw - cw - pad));
      top = Math.max(pad, Math.min(top, vh - ch - pad));
      card.dataset.side = side;
      card.style.left = Math.round(left) + 'px';
      card.style.top = Math.round(top) + 'px';
    }

    function show(anchor) {
      // Avoid double tooltips if resume.js peer-preview is visible.
      const legacyPeek = document.getElementById('peer-preview');
      if (legacyPeek) legacyPeek.hidden = true;
      if (!anchor.isConnected || innerHeight < 420) return;

      const noteUrl = anchor.dataset.peekNote;
      const planetSlug = anchor.dataset.peekPlanet;
      const href = anchor.getAttribute('href') || '#';

      if (noteUrl) {
        const info = noteUrl.endsWith('#camera-rim')
          ? {num: 6, part: 'Checking shape and light', title: 'Can a shadow tell you how high the rim is?', intro: 'Move the light and the shadow changes length, even when the edge around the camera stays the same height.'}
          : notesByUrl.get(noteUrl);
        pill.textContent = info ? `Ch. ${String(info.num).padStart(2, '0')} · ${info.part}` : 'Engineering Note';
        titleEl.textContent = info?.title || anchor.querySelector('.note-title')?.textContent?.trim() || anchor.textContent.trim();
        summaryEl.textContent = info?.intro || 'Open this handbook chapter for the full worked example and diagram.';
        thumbEl.hidden = true;
        thumbEl.removeAttribute('src');
        card.style.setProperty('--peek-accent', 'var(--blue)');
        jumpEl.href = href;
        jumpEl.textContent = 'Read chapter in Engineering Notes ↗';
      } else if (planetSlug) {
        const info = resolveBody(planetSlug);
        const accent = info?.color || anchor.style.getPropertyValue('--wing-ink') || '#002fa7';
        pill.textContent = info ? `${info.kindLabel || 'Planet'} · ${info.subject || ''}`.replace(/\s*·\s*$/, '') : 'Connected Planet';
        titleEl.textContent = info?.title
          || anchor.querySelector('.horizon-name, strong')?.textContent?.trim()
          || anchor.textContent.trim();
        summaryEl.textContent = info?.summary || anchor.dataset.caption || 'Explore this case study in the planetary desk.';
        const thumb = anchor.dataset.peekThumb;
        if (thumb) {
          thumbEl.src = thumb;
          thumbEl.hidden = false;
        } else {
          thumbEl.hidden = true;
          thumbEl.removeAttribute('src');
        }
        card.style.setProperty('--peek-accent', accent);
        jumpEl.href = href;
        jumpEl.textContent = 'Open case study →';
      } else {
        return;
      }

      if (active && active !== anchor) active.removeAttribute('aria-describedby');
      active = anchor;
      anchor.setAttribute('aria-describedby', summaryEl.id);
      body.scrollTop = 0;
      card.hidden = false;
      position(anchor);
      if (typeof requestAnimationFrame === 'function') {
        requestAnimationFrame(() => {
          if (active === anchor && !card.hidden) position(anchor);
        });
      }
    }

    function scheduleShow(anchor) {
      clearTimeout(timer);
      const skipDelay = Date.now() - lastHiddenAt < 350 || !card.hidden;
      timer = setTimeout(() => show(anchor), skipDelay ? 0 : 190);
    }

    function scheduleHide() {
      clearTimeout(timer);
      timer = setTimeout(() => {
        if (!card.contains(document.activeElement)) hide();
      }, 180);
    }

    // Theme changes replace the miniature map. Delegate the events so the new
    // links still preview the correct case without binding another listener.
    let returningFocus = false;
    function dismiss() {
      const origin = active;
      const restore = card.contains(document.activeElement);
      hide();
      if (restore && origin?.isConnected) {
        returningFocus = true;
        origin.focus({preventScroll: true});
        returningFocus = false;
      }
    }
    document.addEventListener('pointerenter', e => {
      if (e.pointerType !== 'touch' && e.target.matches?.(trigger)
          && !card.contains(document.activeElement)) scheduleShow(e.target);
    }, true);
    document.addEventListener('pointerleave', e => {
      if (e.target.matches?.(trigger)) scheduleHide();
    }, true);
    document.addEventListener('focusin', e => {
      clearTimeout(timer);
      if (returningFocus || card.contains(e.target)) return;
      if (e.target.matches?.(trigger) && e.target.matches(':focus-visible')) show(e.target);
      else hide();
    });
    document.addEventListener('focusout', e => {
      if (card.contains(e.target) || e.target === active) scheduleHide();
    });
    document.addEventListener('keydown', e => {
      if (card.hidden) return;
      if (e.key === 'Escape') dismiss();
      if (e.key === 'ArrowDown' && e.target === active && !e.altKey && !e.metaKey && !e.ctrlKey) {
        e.preventDefault();
        jumpEl.focus({preventScroll: true});
      }
    });
    document.addEventListener('click', e => {
      if (!card.contains(e.target)) hide();
    });
    card.addEventListener('pointerenter', () => clearTimeout(timer));
    card.addEventListener('pointerleave', scheduleHide);
    thumbEl.addEventListener('load', () => { if (active) position(active); });
    closeBtn.addEventListener('click', dismiss);
    addEventListener('scroll', () => {
      if (!card.hidden && !card.contains(document.activeElement)) hide();
    }, {passive: true});
    for (const evt of ['resize', 'popstate', 'pagehide', 'sunlit:paperchange']) {
      addEventListener(evt, hide, {passive: true});
    }
  }

  // A link inside a closed drawer has no place to receive focus on Back.
  // Keep one hint on this history entry, never in the shareable URL.
  function initLinkReturn() {
    const drawer = document.querySelector('.hero-actions details');
    if (!drawer) return;
    const links = [...drawer.querySelectorAll('a[href]')];
    function restore() {
      let hint;
      try {
        const {caseReturn, ...rest} = window.history.state || {};
        if (!caseReturn) return;
        window.history.replaceState(rest, '');
        hint = caseReturn;
      } catch { return; }
      if (hint.slug !== slug || hint.hash !== location.hash) return;
      const link = links.find(a => a.getAttribute('href') === hint.href);
      if (!link) return;
      drawer.open = true;
      link.focus({preventScroll: true});
    }
    for (const link of links) {
      link.addEventListener('click', event => {
        if (!drawer.open || event.defaultPrevented || event.button || event.ctrlKey ||
            event.metaKey || event.shiftKey || event.altKey || link.target === '_blank') return;
        const href = link.getAttribute('href');
        if (!href || href.startsWith('#') || link.getAttribute('download') !== null) return;
        const caseReturn = {slug, hash: location.hash, href};
        try {
          window.history.replaceState({...window.history.state, caseReturn}, '');
        } catch { /* A link also works in a preview without history access. */ }
      });
    }
    restore();
    window.addEventListener('pageshow', e => { if (e.persisted) restore(); });
  }

  function revealHashTarget() {
    if (!location.hash || location.hash.length < 2) return;
    if (typeof document.getElementById !== 'function') return;
    let id = '';
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { id = location.hash.slice(1); }
    if (!id) return;
    const target = document.getElementById(id);
    if (!target) return;
    let opened = false;
    let node = target.tagName === 'DETAILS' ? target : target.parentElement;
    while (node) {
      if (node.tagName === 'DETAILS' && !node.open) {
        node.open = true;
        opened = true;
      }
      node = node.parentElement;
    }
    if (opened && typeof target.scrollIntoView === 'function') {
      target.scrollIntoView({ behavior: reducedMotion.matches ? 'auto' : 'smooth', block: 'start' });
    }
  }

  // Reflow can move a bookmarked diagram far beyond the saved pixel offset.
  if (location.hash === '#read-receipt' && window.performance?.getEntriesByType?.('navigation')[0]?.type === 'reload') {
    window.addEventListener('pageshow', () => requestAnimationFrame(() => {
      if (location.hash === '#read-receipt') document.getElementById('read-receipt')?.scrollIntoView({block:'start'});
    }), {once:true});
  }
  initPaperVariantToggle();
  initSandboxes();
  initLinkReturn();
  initSpotlightAndOutline();
  enrichGraphPanels();
  renderLocalConstellation();
  initObsidianPeek();
  window.addEventListener('sunlit:paperchange', renderLocalConstellation);
})();
