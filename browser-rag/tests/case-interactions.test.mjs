import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';

const script = readFileSync(new URL('../../showcase/case-cosmos.js', import.meta.url), 'utf8');

// Exercise the shipped script in a small controlled DOM. Browser layout and
// assistive-technology behavior still need separate checks on the real page.
function mount(hash = '', restricted = false, saved = {returnTo: 'map'}) {
  const events = {pageshow() {}};
  const buttons = Array.from({length: 3}, (_, index) => ({
    handlers: {},
    setAttribute(name, value) { this[name] = value; },
    addEventListener(name, callback) { this.handlers[name] = callback; },
    focus() { events.focus = index; },
  }));
  const primary = {hidden: false};
  const replayPanel = {hidden: true};
  const replay = {
    dataset: {replayLabel: 'Play'},
    closest() { return states[0]; },
    addEventListener(name, callback) { this[name] = callback; },
  };
  const states = buttons.map((_, index) => ({
    id: 'case-state-' + index,
    hidden: index !== 0,
    querySelector(selector) {
      if (index !== 0) return null;
      return {'.sb-primary': primary, '.sb-replay-panel': replayPanel, '.sb-replay-btn': replay}[selector];
    },
  }));
  const box = {
    querySelectorAll(selector) {
      return {'[data-sb-btn]': buttons, '[data-sb-state]': states, '.sb-replay-btn': [replay]}[selector] || [];
    },
    scrollIntoView() { events.scrolled = true; },
  };
  const desk = {dataset: {}, querySelector: () => null, querySelectorAll: () => []};
  const out = ['https://example.test/notes#fault', '#sec-compare', 'https://example.test/repo'].map((href, i) => ({
    click() {},
    getAttribute(name) { return name === 'href' ? href : null; },
    addEventListener(name, callback) { this[name] = callback; },
    focus() { events.returnFocus = i; },
  }));
  const more = {open: false, querySelectorAll: selector => selector === 'a[href]' ? out : []};
  const document = {
    documentElement: {dataset: {}},
    querySelector: selector => selector === '.planet-desk' ? desk : selector === '.hero-actions details' ? more : null,
    querySelectorAll: selector => selector === '.case-sandbox[data-sandbox]' ? [box] : [],
    addEventListener() {},
  };
  const location = {hash};
  const window = {
    history: {
      state: saved,
      replaceState(state, _, fragment) {
        if (restricted) throw new Error('history is unavailable');
        events.replaced = {state, fragment};
        this.state = state;
        if (fragment !== undefined) location.hash = fragment;
      },
    },
    addEventListener(name, callback) { events[name] = callback; },
  };
  runInNewContext(script, {window, document, location, matchMedia: () => ({matches: true})});
  return {buttons, states, events, location, primary, replayPanel, replay, more, out, history: window.history};
}

test('a shared comparison fragment reveals exactly that panel and keeps keyboard focus on the chosen control', () => {
  const {buttons, states, events, location} = mount('#case-state-2');
  assert.equal(events.scrolled, true);
  assert.deepEqual(states.map(p => p.hidden), [true, true, false]);
  assert.deepEqual(buttons.map(p => p['aria-pressed']), ['false', 'false', 'true']);
  const press = (index, key) => buttons[index].handlers.keydown({key, preventDefault() {}});
  press(2, 'ArrowRight');
  assert.equal(events.focus, 0);
  press(0, 'End');
  assert.equal(events.focus, 2);
  assert.equal(location.hash, '#case-state-2');
  press(2, 'Home');
  assert.equal(events.focus, 0);
  location.hash = '#case-state-1';
  events.hashchange();
  assert.deepEqual(states.map(p => p.hidden), [true, false, true]);
  location.hash = '#project-summary';
  events.hashchange();
  assert.deepEqual(states.map(p => p.hidden), [true, false, true]);
});

test('selecting a comparison yields the same view on a fresh visit without jumping', () => {
  const {buttons, events, location} = mount('#sec-compare');
  assert.equal(events.replaced, undefined);
  buttons[1].handlers.click();
  assert.equal(events.scrolled, undefined);
  assert.deepEqual(events.replaced, {state: {returnTo: 'map'}, fragment: '#case-state-1'});
  const visit = mount(location.hash);
  assert.equal(visit.events.replaced, undefined);
  assert.equal(visit.buttons[1]['aria-pressed'], 'true');
  assert.equal(visit.states[1].hidden, false);
});

test('the comparison still works when a preview blocks history updates', () => {
  const {buttons, location, states} = mount('#sec-compare', true);
  buttons[2].handlers.click();
  assert.equal(location.hash, '#sec-compare');
  assert.equal(states[2].hidden, false);
});

test('a replay changes only the sample and resets on a change of condition', () => {
  const {buttons, primary, replay, replayPanel} = mount();
  replay.click();
  assert.equal(primary.hidden, true);
  assert.equal(replayPanel.hidden, false);
  buttons[1].handlers.click();
  assert.equal(primary.hidden, false);
  assert.equal(replayPanel.hidden, true);
  assert.equal(replay.textContent, 'Play');
});

test('Back to the case reopens More links at the exact note, even on a rebuilt page', () => {
  const first = mount('#case-state-1');
  first.more.open = true;
  first.out[0].click({});
  assert.equal(first.location.hash, '#case-state-1');
  assert.equal(first.history.state.returnTo, 'map');
  const back = mount(first.location.hash, false, first.history.state);
  assert.equal(back.more.open, true);
  assert.equal(back.events.returnFocus, 0);
  assert.equal(back.states[1].hidden, false);
  assert.equal(back.history.state.returnTo, 'map');
  // The consumed hint must not reopen a drawer the reader has since closed.
  assert.equal(mount(back.location.hash, false, back.history.state).more.open, false);
  assert.equal(mount('#elsewhere', false, first.history.state).more.open, false);
  assert.equal(mount(first.location.hash).more.open, false);
});

test('Back from the cache returns focus, while bookmarks, new tabs and blocked storage stay native', () => {
  const m = mount();
  m.more.open = true;
  m.out[1].click({});
  m.out[2].click({metaKey: true});
  m.out[0].click({defaultPrevented: true});
  assert.equal(m.events.replaced, undefined);
  m.out[2].click({});
  m.events.pageshow({persisted: true});
  assert.equal(m.events.returnFocus, 2);
  assert.equal(m.history.state.returnTo, 'map');
  const sandbox = mount('', true);
  sandbox.more.open = true;
  assert.doesNotThrow(() => sandbox.out[0].click({}));
  assert.equal(sandbox.events.replaced, undefined);
});
