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
