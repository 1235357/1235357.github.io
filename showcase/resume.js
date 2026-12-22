const projects = [...document.querySelectorAll('.example')];
const choices = [...document.querySelectorAll('[data-pick]')];

function selectProject(interactive = false) {
  const current = projects.find(p => '#' + p.id === location.hash);
  const selected = current || projects[0];
  for (const section of projects) section.hidden = section !== selected;
  for (const link of choices) {
    if (link.dataset.pick === selected.id) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
  if (interactive && current) {
    current.querySelector('h2').focus({preventScroll: true});
    const stage = document.querySelector('#projects');
    if (stage.getBoundingClientRect().top < 0 || stage.getBoundingClientRect().top > innerHeight / 2)
      stage.scrollIntoView({block:'start'});
  }
}

if (projects.length) {
  for (const section of projects) {
    const buttons = [...section.querySelectorAll('[data-mode]')];
    // Only the small example changes. A successful local check leaves Linux untested.
    const retry = section.querySelector('.try-again');
    const replay = section.querySelector('.replay');
    const results = section.querySelector('.results');
    function showReplay(enabled) {
      if (!retry) return;
      results.hidden = enabled;
      replay.hidden = !enabled;
      const paired = buttons[1].getAttribute('aria-pressed') === 'true';
      if (enabled) {
        replay.querySelector('strong').textContent = paired
          ? 'After you resumed commands, Windows was ready.'
          : 'After retry, Windows accepted the key.';
      }
      retry.textContent = enabled ? '↺ Reset example' :
        paired ? 'Resume commands in this example →' : 'Pair again in this example →';
    }
    if (retry) {
      retry.hidden = false;
      retry.addEventListener('click', () => showReplay(replay.hidden));
    }
    for (const button of buttons) button.addEventListener('click', () => {
      for (const choice of buttons) choice.setAttribute('aria-pressed', String(choice === button));
      for (const node of section.querySelectorAll('[data-state]'))
        node.hidden = node.dataset.state !== button.dataset.mode;
      showReplay(false);
    });
  }
  for (const link of [...choices,...document.querySelectorAll('[data-peer], .cta')]) {
    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
      event.preventDefault();
      if (location.hash !== link.hash) history.pushState(null, '', link.hash);
      selectProject(true);
    });
  }
  addEventListener('popstate', () => selectProject(true));
  addEventListener('hashchange', () => selectProject(true));
  selectProject();
}
for (const target of document.querySelectorAll('[data-legacy]')) {
  if ('#' + target.id === location.hash) location.replace(target.href);
}

// One small preview for a related project. The link itself always navigates.
function attachSketches() {
  const links = document.querySelectorAll('a[data-sketch]');
  if (!links.length) return;
  const preview = document.createElement('aside');
  preview.id = 'peer-preview';
  preview.className = 'peer-preview';
  preview.setAttribute('role', 'tooltip');
  preview.hidden = true;
  const caption = document.createElement('div');
  const image = document.createElement('img');
  image.alt = '';
  image.width = 906;
  image.height = 263;
  preview.append(caption,image);
  document.body.append(preview);
  let active, timer;
  function hide() {
    clearTimeout(timer);
    active?.removeAttribute('aria-describedby');
    active = null;
    preview.hidden = true;
  }
  function show(link) {
    hide();
    if (innerHeight < 450 || link.closest('[hidden]')) return;
    active = link;
    caption.textContent = link.dataset.caption;
    image.src = link.dataset.sketch;
    link.setAttribute('aria-describedby',preview.id);
    preview.hidden = false;
    const r = link.getBoundingClientRect();
    const h = preview.offsetHeight;
    preview.style.left = Math.max(12,Math.min(r.left,innerWidth-preview.offsetWidth-16))+'px';
    preview.style.top = Math.max(8,r.top > h+16 ? r.top-h-8 : r.bottom+8)+'px';
  }
  function delay(fn,ms) {
    clearTimeout(timer);
    timer = setTimeout(fn,ms);
  }
  for (const link of links) {
    link.addEventListener('pointerenter',e=>{
      if(e.pointerType==='mouse') delay(()=>show(link),240);
    });
    link.addEventListener('pointerleave',()=>delay(hide,200));
    link.addEventListener('focus',()=>{ if(link.matches(':focus-visible')) show(link); });
    link.addEventListener('blur',hide);
    link.addEventListener('click',hide);
  }
  preview.addEventListener('pointerenter',()=>clearTimeout(timer));
  preview.addEventListener('pointerleave',hide);
  for(const event of ['scroll','resize','popstate','pagehide']) addEventListener(event,hide);
  document.addEventListener('keydown',e=>{ if(e.key==='Escape') hide(); });
}
attachSketches();

// Tap-to-zoom preview for project drawings. Without JS, the anchor opens the standalone SVG.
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

  for (const link of links) {
    link.setAttribute('aria-label', 'Zoom project drawing');
    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
      const sourceImg = link.querySelector('img');
      if (!sourceImg) return;
      event.preventDefault();
      trigger = link;
      previewImg.src = sourceImg.currentSrc || sourceImg.src || link.href;
      previewImg.alt = sourceImg.alt || '';
      openRaw.href = link.href;
      const heading = document.querySelector('main h1')?.textContent?.trim();
      title.textContent = heading || 'Project drawing';
      const figcap = link.closest('.sketch')?.querySelector('figcaption');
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
