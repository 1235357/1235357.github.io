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
  for (const button of buttons) button.addEventListener('click', () => select(button));
  select(controls.querySelector('[aria-pressed="true"]'));
  controls.hidden = false;
})();
