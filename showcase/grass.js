// Each panel is server-rendered so the complete comparison survives without JS.
(() => {
  'use strict';
  const controls = document.querySelector('.receipt-controls');
  const buttons = [...controls.querySelectorAll('button')];
  function select(active) {
    for (const button of buttons) {
      const chosen = button === active;
      button.setAttribute('aria-pressed', String(chosen));
      document.getElementById(button.getAttribute('aria-controls')).hidden = !chosen;
    }
  }
  // Keep this particular visit intact when a reader follows a link and goes Back.
  // A fresh bookmark still starts with the default receipt and collapsed details.
  const notes = [...document.querySelectorAll('#deployment-replay details[id]')];
  function remember() {
    const receipt = buttons.find(button => button.getAttribute('aria-pressed') === 'true');
    const open = notes.filter(note => note.open).map(note => note.id);
    try {
      const grassReplay = {receipt: receipt.getAttribute('aria-controls'), open};
      history.replaceState({...history.state, grassReplay}, '');
    } catch {
      // Reading and switching receipts also work in restricted browser contexts.
    }
  }
  let saved;
  try { saved = history.state?.grassReplay; } catch { /* No history access. */ }
  for (const note of notes) {
    if (Array.isArray(saved?.open) && saved.open.includes(note.id)) note.open = true;
    note.addEventListener('toggle', remember);
    // A fast navigation may occur before the asynchronous toggle event.
    note.addEventListener('click', event => {
      if (event.target.closest('a[href]')) remember();
    });
  }
  for (const button of buttons) button.addEventListener('click', () => {
    select(button);
    remember();
  });
  const restored = buttons.find(button => button.getAttribute('aria-controls') === saved?.receipt);
  select(restored || controls.querySelector('[aria-pressed="true"]'));
  controls.hidden = false;
})();
