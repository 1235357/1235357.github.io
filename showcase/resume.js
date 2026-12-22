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
    const stage = document.querySelector('.stage');
    if (stage.getBoundingClientRect().top < 0 || stage.getBoundingClientRect().top > innerHeight / 2)
      stage.scrollIntoView({block:'start'});
  }
}

if (projects.length) {
  for (const section of projects) {
    const buttons = [...section.querySelectorAll('[data-mode]')];
    for (const button of buttons) button.addEventListener('click', () => {
      for (const choice of buttons) choice.setAttribute('aria-pressed', String(choice === button));
      for (const node of section.querySelectorAll('[data-state]'))
        node.hidden = node.dataset.state !== button.dataset.mode;
    });
  }
  for (const link of [...choices,...document.querySelectorAll('[data-peer]')]) {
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
