const projects = [...document.querySelectorAll('.example')];
const choices = [...document.querySelectorAll('[data-pick]')];

function initPaperVariantToggle() {
  const STORAGE_KEY = 'sunlit-paper-variant';
  const root = document?.documentElement;
  const getVariant = () => (root?.dataset?.paper === 'forest' ? 'forest' : 'klein');
  const syncButtons = variant => {
    const isForest = variant === 'forest';
    const meta = document.querySelector?.('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', isForest ? '#f8f9f5' : '#fbfaf8');
    if (typeof document.querySelectorAll !== 'function') return;
    for (const btn of document.querySelectorAll('.paper-variant-btn, [data-paper-toggle]')) {
      btn.setAttribute('aria-pressed', String(isForest));
      const label = btn.querySelector?.('.paper-label');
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
    if (typeof window !== 'undefined' && typeof window.dispatchEvent === 'function' && typeof CustomEvent === 'function') {
      window.dispatchEvent(new CustomEvent('sunlit:paperchange', { detail: { variant: next } }));
    }
  };
  try {
    if (typeof localStorage !== 'undefined' && root?.dataset) {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored === 'forest') root.dataset.paper = 'forest';
      else if (stored === 'klein') delete root.dataset.paper;
    }
  } catch {}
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
initPaperVariantToggle();

function selectProject(interactive = false, forceId = null) {
  if (!projects.length) return;
  const targetHash = forceId ? '#' + forceId : location.hash;
  const current = projects.find(p => '#' + p.id === targetHash);
  const existing = projects.find(p => !p.hidden);
  // Section links (Work, Experience, Labs) should keep the reader's current demo.
  const selected = current || existing || projects[0];
  for (const section of projects) section.hidden = section !== selected;
  for (const link of choices) {
    if (link.dataset.pick === selected.id) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
  window.dispatchEvent(new CustomEvent('folio:projectchange', {detail: {key: selected.id}}));
  if (interactive && current) {
    current.querySelector('h2')?.focus({preventScroll: true});
    const stage = document.querySelector('#projects');
    if (stage && (stage.getBoundingClientRect().top < 0 || stage.getBoundingClientRect().top > innerHeight / 2))
      stage.scrollIntoView({block: 'start'});
  }
}

window.selectFolioProject = (key, scroll = false) => {
  if (!projects.some(p => p.id === key)) return;
  if (scroll && location.hash !== '#' + key) history.pushState(null, '', '#' + key);
  selectProject(scroll, key);
};

if (projects.length) {
  for (const section of projects) {
    const buttons = [...section.querySelectorAll('[data-mode]')];
    const retry = section.querySelector('.try-again');
    const replay = section.querySelector('.replay');
    const results = section.querySelector('.results');

    function activeMode() {
      return Math.max(0, buttons.findIndex(b => b.getAttribute('aria-pressed') === 'true'));
    }

    function showReplay(enabled) {
      if (!retry || !replay || !results) return;
      results.hidden = enabled;
      replay.hidden = !enabled;
      const mode = activeMode();
      const bridgeNode = replay.querySelector('[data-replay-bridge]');
      const sshNode = replay.querySelector('[data-replay-ssh]');
      const linuxNode = replay.querySelector('[data-replay-linux]');
      const strong = replay.querySelector('.explain strong');
      const tail = replay.querySelector('.explain span');
      if (enabled) {
        if (mode === 0) {
          if (bridgeNode) { bridgeNode.className = 'pass'; bridgeNode.querySelector('b').innerHTML = '<span>200<i> · </i></span>Paired'; }
          if (sshNode) { sshNode.className = 'idle'; sshNode.querySelector('b').textContent = 'Untested'; }
          if (linuxNode) { linuxNode.className = 'idle'; linuxNode.querySelector('b').textContent = 'Untested'; }
          strong.textContent = 'Windows accepted the re-paired browser key.';
          tail.textContent = 'Run the SSH probe next to verify Linux reachability.';
        } else if (mode === 1) {
          if (bridgeNode) { bridgeNode.className = 'pass'; bridgeNode.querySelector('b').innerHTML = '<span>200<i> · </i></span>Active'; }
          if (sshNode) { sshNode.className = 'idle'; sshNode.querySelector('b').textContent = 'Untested'; }
          if (linuxNode) { linuxNode.className = 'idle'; linuxNode.querySelector('b').textContent = 'Untested'; }
          strong.textContent = 'Windows cleared the L6 pause lock.';
          tail.textContent = 'Run the SSH probe next to verify Linux reachability.';
        } else {
          if (bridgeNode) { bridgeNode.className = 'pass'; bridgeNode.querySelector('b').innerHTML = '<span>200<i> · </i></span>Active'; }
          if (sshNode) { sshNode.className = 'pass'; sshNode.querySelector('b').innerHTML = '<span>200<i> · </i></span>Tunnel up'; }
          if (linuxNode) { linuxNode.className = 'pass'; linuxNode.querySelector('b').innerHTML = '<span>200<i> · </i></span>Ready'; }
          strong.textContent = 'The OpenSSH probe reconnected to Linux.';
          tail.textContent = 'All five hops cleared from browser to remote host.';
        }
      }
      if (enabled) {
        retry.textContent = '↺ Reset trace';
      } else if (mode === 0) {
        retry.textContent = 'Re-pair browser key →';
      } else if (mode === 1) {
        retry.textContent = 'Clear pause lock →';
      } else {
        retry.textContent = 'Reconnect OpenSSH tunnel →';
      }
    }

    if (retry) {
      retry.hidden = false;
      retry.addEventListener('click', () => showReplay(replay.hidden));
    }
    for (const button of buttons) {
      button.addEventListener('click', () => {
        for (const choice of buttons) choice.setAttribute('aria-pressed', String(choice === button));
        for (const node of section.querySelectorAll('[data-state]'))
          node.hidden = node.dataset.state !== button.dataset.mode;
        showReplay(false);
      });
    }
  }

  // Only intercept links that target one of the six flagship workbench sections.
  const projectIds = new Set(projects.map(p => '#' + p.id));
  for (const link of [...choices, ...document.querySelectorAll('[data-peer], .jump-work a, .cta, .cta-secondary')]) {
    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
      if (!link.hash || !projectIds.has(link.hash)) return;
      event.preventDefault();
      if (location.hash !== link.hash) history.pushState(null, '', link.hash);
      selectProject(true);
    });
  }

  for (const focusLink of document.querySelectorAll('a[data-sky-focus]')) {
    focusLink.addEventListener('click', () => {
      const sky = document.getElementById('sky');
      if (sky) sky.scrollIntoView({block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
    });
  }

  addEventListener('popstate', () => selectProject(true));
  addEventListener('hashchange', () => selectProject(true));
  selectProject();
}

for (const target of document.querySelectorAll('[data-legacy]')) {
  if ('#' + target.id === location.hash) location.replace(target.href);
}

// Tactile CSS-3D interactive phone-case card for Spartina Studio.
function attachStudio3D() {
  const widgets = document.querySelectorAll('.studio-3d');
  if (!widgets.length) return;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

  for (const widget of widgets) {
    const stage = widget.querySelector('.studio-stage');
    const slider = widget.querySelector('.studio-angle');
    const output = widget.querySelector('.studio-deg');
    const presets = widget.querySelectorAll('.studio-preset');
    let currentYaw = slider ? Number(slider.value) : 0;
    let currentPitch = widget.classList.contains('mode-mold') ? 13 : widget.classList.contains('mode-pbr') ? 10 : 0;

    function setAngles(yaw, pitch = currentPitch) {
      currentYaw = Math.round(clamp(yaw, -36, 36));
      currentPitch = Math.round(clamp(pitch, -14, 18));
      widget.style.setProperty('--yaw', currentYaw + 'deg');
      widget.style.setProperty('--pitch', currentPitch + 'deg');
      widget.style.setProperty('--glare-x', (50 + currentYaw * 1.1).toFixed(1) + '%');
      widget.style.setProperty('--shadow-x', (-currentYaw * 0.45).toFixed(1) + 'px');
      if (slider) slider.value = String(currentYaw);
      if (output) output.textContent = currentYaw + '°';
    }

    slider?.addEventListener('input', () => setAngles(Number(slider.value), currentPitch));
    for (const btn of presets) {
      btn.addEventListener('click', () => setAngles(Number(btn.dataset.yaw || 0), Number(btn.dataset.pitch || 10)));
    }

    if (stage?.dataset.interactive === 'true') {
      let drag = null;
      stage.addEventListener('pointerdown', e => {
        if (e.button !== 0) return;
        drag = {id: e.pointerId, x: e.clientX, y: e.clientY, yaw: currentYaw, pitch: currentPitch};
        stage.classList.add('is-dragging');
        stage.setPointerCapture(e.pointerId);
      });
      stage.addEventListener('pointermove', e => {
        if (!drag || e.pointerId !== drag.id) return;
        const nextYaw = drag.yaw + (e.clientX - drag.x) * 0.42;
        const nextPitch = drag.pitch - (e.clientY - drag.y) * 0.24;
        setAngles(nextYaw, nextPitch);
      });
      const endDrag = e => {
        if (!drag || e.pointerId !== drag.id) return;
        drag = null;
        stage.classList.remove('is-dragging');
      };
      for (const name of ['pointerup', 'pointercancel', 'lostpointercapture']) stage.addEventListener(name, endDrag);
    }
  }
}
attachStudio3D();

// Origin-aware Obsidian hovercards for any a[data-sketch] or a.wiki[data-node] link.
function attachSketches() {
  const selector = document.body.classList.contains('folio')
    ? 'a[data-sketch], a[data-node]'
    : '.pair a[data-sketch], a[data-sketch]:not([data-cosmos-peek])';
  const links = [...new Set(document.querySelectorAll(selector))];
  if (!links.length) return;

  const preview = document.createElement('aside');
  preview.id = 'peer-preview';
  preview.className = 'peer-preview peek';
  preview.setAttribute('role', 'tooltip');
  preview.hidden = true;

  const body = document.createElement('div');
  body.className = 'peek-body';

  const head = document.createElement('div');
  head.className = 'peek-head';
  const meta = document.createElement('div');
  meta.className = 'peek-meta';
  const pill = document.createElement('span');
  pill.className = 'peek-pill';
  const loc = document.createElement('span');
  loc.className = 'peek-loc';
  meta.append(pill, loc);
  head.append(meta);

  const titleEl = document.createElement('strong');
  titleEl.className = 'peek-title';
  const snippet = document.createElement('p');
  snippet.className = 'peek-snippet';

  const thumb = document.createElement('div');
  thumb.className = 'peek-thumb';
  thumb.hidden = true;
  const image = document.createElement('img');
  image.alt = '';
  image.decoding = 'async';
  thumb.append(image);

  const foot = document.createElement('div');
  foot.className = 'peek-foot';
  const jump = document.createElement('a');
  jump.className = 'peek-jump';
  jump.textContent = 'Open →';
  const escHint = document.createElement('span');
  escHint.className = 'peek-hint-key';
  escHint.textContent = 'Esc to close';
  foot.append(jump, escHint);

  body.append(head, titleEl, snippet, thumb, foot);
  preview.append(body);
  document.body.append(preview);

  function resolveMeta(link) {
    const nodeKey = link.dataset.node || link.dataset.peer || '';
    const universe = window.knowledgeUniverse;
    const notes = window.knowledgeNotes;
    let role = link.dataset.role || '';
    let kind = link.dataset.kind || '';
    let locText = link.dataset.loc || '';
    let title = link.dataset.title || '';
    let summary = link.dataset.summary || link.dataset.caption || '';
    let sketch = link.dataset.sketch || '';

    if (nodeKey.startsWith('note-') && Array.isArray(notes)) {
      const idx = Number(nodeKey.slice(5)) - 1;
      const note = notes[idx];
      if (note) {
        role = role || 'chapter';
        kind = kind || 'Chapter';
        locText = locText || ('Ch. ' + String(idx + 1).padStart(2, '0') + ' · ' + note.part);
        title = title || note.title;
        summary = summary || note.intro;
      }
    } else if (universe && nodeKey) {
      const planet = universe.planets?.find(p => p.key === nodeKey || p.slug === nodeKey);
      const sat = !planet && universe.satellites?.find(s => s.slug === nodeKey || s.id === nodeKey);
      const sun = !planet && !sat && nodeKey === 'sun' ? universe.sun : null;
      const item = planet || sat || sun;
      if (item) {
        const isLab = sat?.kind === 'lab';
        const isEdu = sat?.kind === 'education';
        role = role || (planet ? 'planet' : isLab ? 'lab' : isEdu ? 'c' : sun ? 'planet' : (item.roleTag || 'satellite'));
        kind = kind || (planet ? 'Planet' : isLab ? 'Lab' : isEdu ? 'Education' : sun ? 'Overview' : 'Satellite');
        locText = locText || item.subject || '';
        title = title || item.title || '';
        summary = summary || item.summary || item.role || '';
      }
    }

    if (!title) {
      const strong = link.querySelector('strong, b');
      title = (strong ? strong.textContent : link.textContent).replace(/[↗→↑↓]+/g, '').trim();
    }
    if (!kind) {
      kind = sketch ? 'Planet' : 'Note';
      role = role || (sketch ? 'planet' : 'c');
    }
    return {role: role || 'planet', kind, locText, title, summary, sketch};
  }

  let active = null;
  let openTimer = 0;
  let closeTimer = 0;
  let lastClosedAt = 0;

  function clearTimers() {
    clearTimeout(openTimer);
    clearTimeout(closeTimer);
    openTimer = 0;
    closeTimer = 0;
  }

  function hide(recordClose = true) {
    clearTimers();
    if (active) active.removeAttribute('aria-describedby');
    if (recordClose && !preview.hidden) lastClosedAt = performance.now();
    active = null;
    preview.hidden = true;
    preview.removeAttribute('data-instant');
  }

  function positionCard(link) {
    const r = link.getBoundingClientRect();
    const vw = document.documentElement.clientWidth || innerWidth;
    const vh = document.documentElement.clientHeight || innerHeight;
    const pad = 12;
    const w = Math.min(preview.offsetWidth || 340, Math.max(0, vw - pad * 2));
    const h = Math.min(preview.offsetHeight || 160, Math.max(0, vh - pad * 2));
    const left = Math.max(pad, Math.min(r.left, vw - w - pad));
    const spaceAbove = r.top - pad - 10;
    const spaceBelow = vh - r.bottom - pad - 10;
    const above = spaceAbove >= h ? true : spaceBelow >= h ? false : spaceAbove >= spaceBelow;
    const rawTop = above ? r.top - h - 10 : r.bottom + 10;
    const top = Math.max(pad, Math.min(rawTop, vh - h - pad));
    const side = above ? 'above' : 'below';
    const triggerCenterX = r.left + r.width / 2;
    const originX = Math.max(16, Math.min(Math.max(16, w - 16), triggerCenterX - left));

    preview.dataset.side = side;
    preview.style.left = Math.round(left) + 'px';
    preview.style.top = Math.round(top) + 'px';
    preview.style.setProperty('--peek-origin', `${Math.round(originX)}px ${above ? '100%' : '0%'}`);
  }

  function show(link, instant = false) {
    clearTimers();
    if (innerHeight < 420 || link.closest('[hidden]')) return;
    if (active && active !== link) active.removeAttribute('aria-describedby');
    const wasVisible = !preview.hidden;
    active = link;

    const info = resolveMeta(link);
    pill.textContent = info.kind;
    pill.dataset.role = info.role;
    loc.textContent = info.locText;
    loc.hidden = !info.locText;
    titleEl.textContent = info.title;
    snippet.textContent = info.summary;
    snippet.hidden = !info.summary;
    if (info.sketch) {
      image.src = info.sketch;
      thumb.hidden = false;
    } else {
      thumb.hidden = true;
      image.removeAttribute('src');
    }
    jump.href = link.href;
    jump.textContent = link.dataset.peer ? 'Jump to demo →' : 'Open →';

    if (instant || wasVisible) preview.setAttribute('data-instant', '');
    else preview.removeAttribute('data-instant');

    link.setAttribute('aria-describedby', preview.id);
    preview.hidden = false;
    positionCard(link);
    if (typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(() => {
        if (active === link && !preview.hidden) positionCard(link);
      });
    }
  }

  for (const link of links) {
    link.addEventListener('pointerenter', e => {
      if (e.pointerType !== 'mouse') return;
      clearTimers();
      const warm = !preview.hidden || (performance.now() - lastClosedAt) < 320;
      if (warm) show(link, true);
      else openTimer = setTimeout(() => show(link, false), 190);
    });
    link.addEventListener('pointerleave', e => {
      if (e.pointerType !== 'mouse') return;
      clearTimeout(openTimer);
      closeTimer = setTimeout(() => hide(true), 180);
    });
    link.addEventListener('focus', () => {
      if (link.matches(':focus-visible')) show(link, true);
    });
    link.addEventListener('blur', () => {
      closeTimer = setTimeout(() => {
        if (!preview.contains(document.activeElement)) hide(true);
      }, 60);
    });
    link.addEventListener('click', () => hide(false));
  }

  preview.addEventListener('pointerenter', () => clearTimers());
  preview.addEventListener('pointerleave', () => {
    closeTimer = setTimeout(() => hide(true), 160);
  });
  image.addEventListener('load', () => { if (active && !preview.hidden) positionCard(active); });
  jump.addEventListener('click', () => hide(false));
  for (const event of ['scroll', 'resize', 'popstate', 'pagehide']) addEventListener(event, () => hide(false));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') hide(false); });
}
attachSketches();

// Tap-to-zoom preview for project drawings (supports multiple .sketch-scroll figures per case page).
function attachSketchZoom() {
  const links = [...document.querySelectorAll('.sketch-scroll a')];
  if (!links.length || typeof HTMLDialogElement === 'undefined' || !('showModal' in HTMLDialogElement.prototype)) return;
  const dialog = document.createElement('dialog');
  dialog.id = 'sketch-zoom';
  dialog.className = 'sketch-dialog';
  dialog.setAttribute('closedby', 'any');
  dialog.setAttribute('aria-label', 'Zoomed project drawing');

  const inner = document.createElement('div');
  inner.className = 'sketch-dialog-inner';

  const bar = document.createElement('div');
  bar.className = 'sketch-dialog-bar';
  const title = document.createElement('span');
  title.className = 'sketch-dialog-title';
  title.textContent = 'Project drawing';

  const controls = document.createElement('div');
  controls.className = 'sketch-dialog-controls';
  controls.setAttribute('role', 'group');
  controls.setAttribute('aria-label', 'Drawing zoom controls');

  const zoomOut = document.createElement('button');
  zoomOut.type = 'button';
  zoomOut.className = 'sketch-zoom-step';
  zoomOut.setAttribute('aria-label', 'Zoom out');
  zoomOut.textContent = '−';

  const zoomLevel = document.createElement('button');
  zoomLevel.type = 'button';
  zoomLevel.className = 'sketch-zoom-level';
  zoomLevel.setAttribute('aria-label', 'Reset zoom');
  zoomLevel.title = 'Fit drawing';
  zoomLevel.textContent = '100%';

  const zoomIn = document.createElement('button');
  zoomIn.type = 'button';
  zoomIn.className = 'sketch-zoom-step';
  zoomIn.setAttribute('aria-label', 'Zoom in');
  zoomIn.textContent = '+';

  const openRaw = document.createElement('a');
  openRaw.textContent = 'Open SVG ↗';
  openRaw.target = '_blank';
  openRaw.rel = 'noopener';

  const closeBtn = document.createElement('button');
  closeBtn.type = 'button';
  closeBtn.className = 'sketch-dialog-close';
  closeBtn.setAttribute('aria-label', 'Close zoomed drawing');
  closeBtn.textContent = 'Close ×';

  controls.append(zoomOut, zoomLevel, zoomIn, openRaw, closeBtn);
  bar.append(title, controls);

  const stage = document.createElement('div');
  stage.className = 'sketch-dialog-stage';
  const canvas = document.createElement('div');
  canvas.className = 'sketch-dialog-canvas';
  const previewImg = document.createElement('img');
  previewImg.alt = '';
  canvas.append(previewImg);
  stage.append(canvas);

  const caption = document.createElement('p');
  caption.className = 'sketch-dialog-caption';
  caption.hidden = true;

  inner.append(bar, stage, caption);
  dialog.append(inner);
  document.body.append(dialog);

  let scale = 1;
  let trigger = null;
  let drag = null;

  function applyScale(next, keepCenter = false) {
    const prevWidth = canvas.offsetWidth || 1;
    const prevHeight = canvas.offsetHeight || 1;
    const cx = (stage.scrollLeft + stage.clientWidth / 2) / prevWidth;
    const cy = (stage.scrollTop + stage.clientHeight / 2) / prevHeight;
    scale = Math.max(1, Math.min(4, Math.round(next * 100) / 100));
    const base = Math.max(240, Math.min(stage.clientWidth - 32, 1080));
    canvas.style.width = Math.round(base * scale) + 'px';
    zoomLevel.textContent = Math.round(scale * 100) + '%';
    zoomOut.disabled = scale <= 1;
    zoomIn.disabled = scale >= 4;
    stage.classList.toggle('is-zoomed', scale > 1);
    if (keepCenter && scale > 1) {
      requestAnimationFrame(() => {
        stage.scrollLeft = Math.max(0, cx * canvas.offsetWidth - stage.clientWidth / 2);
        stage.scrollTop = Math.max(0, cy * canvas.offsetHeight - stage.clientHeight / 2);
      });
    } else if (scale <= 1) {
      stage.scrollLeft = 0;
      stage.scrollTop = 0;
    }
  }

  zoomOut.addEventListener('click', () => applyScale(scale / 1.35, true));
  zoomIn.addEventListener('click', () => applyScale(scale * 1.35, true));
  zoomLevel.addEventListener('click', () => applyScale(1));
  closeBtn.addEventListener('click', () => dialog.close());
  canvas.addEventListener('dblclick', () => applyScale(scale > 1.2 ? 1 : 2, true));

  stage.addEventListener('wheel', e => {
    if (!e.ctrlKey && !e.metaKey) return;
    e.preventDefault();
    const factor = Math.exp(-Math.max(-100, Math.min(100, e.deltaY * (e.deltaMode ? 16 : 1))) * 0.004);
    applyScale(scale * factor, true);
  }, {passive: false});

  stage.addEventListener('pointerdown', e => {
    if (e.pointerType !== 'mouse' || e.button !== 0 || scale <= 1) return;
    drag = {id: e.pointerId, x: e.clientX, y: e.clientY, left: stage.scrollLeft, top: stage.scrollTop};
    stage.classList.add('is-dragging');
    stage.setPointerCapture(e.pointerId);
  });
  stage.addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    stage.scrollLeft = drag.left - (e.clientX - drag.x);
    stage.scrollTop = drag.top - (e.clientY - drag.y);
  });
  function stopDrag(e) {
    if (!drag || e.pointerId !== drag.id) return;
    drag = null;
    stage.classList.remove('is-dragging');
  }
  for (const name of ['pointerup', 'pointercancel', 'lostpointercapture']) stage.addEventListener(name, stopDrag);

  dialog.addEventListener('keydown', e => {
    if (e.ctrlKey || e.altKey || e.metaKey) return;
    if (e.key === '+' || e.key === '=') { e.preventDefault(); applyScale(scale * 1.35, true); }
    else if (e.key === '-') { e.preventDefault(); applyScale(scale / 1.35, true); }
    else if (e.key === '0') { e.preventDefault(); applyScale(1); }
  });

  if (!('closedBy' in HTMLDialogElement.prototype)) {
    dialog.addEventListener('click', e => {
      if (e.target !== dialog || e.detail === 0) return;
      const r = dialog.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) {
        dialog.close();
      }
    });
  }

  dialog.addEventListener('close', () => {
    drag = null;
    stage.classList.remove('is-dragging');
    trigger?.focus({preventScroll: true});
  });

  addEventListener('resize', () => {
    if (dialog.open) applyScale(scale);
  });

  for (const [index, link] of links.entries()) {
    if (!link.getAttribute('aria-label')) {
      link.setAttribute('aria-label', links.length > 1 ? `Zoom project drawing ${index + 1}` : 'Zoom project drawing');
    }
    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
      const sourceImg = link.querySelector('img');
      if (!sourceImg) return;
      event.preventDefault();
      trigger = link;
      previewImg.src = sourceImg.currentSrc || sourceImg.src || link.href;
      previewImg.alt = sourceImg.alt || '';
      openRaw.href = link.href;
      const fig = link.closest('figure, .sketch');
      const figTitle = link.dataset.figureTitle || fig?.dataset.figureTitle;
      const heading = document.querySelector('main h1')?.textContent?.trim();
      title.textContent = figTitle || (links.length > 1 && heading ? `${heading} · Figure ${index + 1}` : heading || 'Project drawing');
      const figcap = fig?.querySelector('figcaption');
      if (figcap) {
        const clone = figcap.cloneNode(true);
        for (const a of clone.querySelectorAll('a')) a.remove();
        const text = clone.textContent.trim();
        caption.textContent = text;
        caption.hidden = !text;
      } else {
        caption.hidden = true;
      }
      dialog.showModal();
      const initial = innerWidth < 640 ? 1.8 : 1;
      applyScale(initial);
      stage.scrollLeft = 0;
      stage.scrollTop = 0;
      closeBtn.focus({preventScroll: true});
    });
  }
}
attachSketchZoom();
