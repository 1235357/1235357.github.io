// After python build.py --public, run with jsdom available. This tests the
// navigation DOM, including resume.js, without networking or pixel rendering.
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { JSDOM, VirtualConsole } = require('jsdom');
const read = name => readFileSync(join(__dirname, '..', name), 'utf8');
const html = read('dist/index.html');
const scripts = ['sky-index', 'universe-graph', 'resume', 'sky-dynamics', 'sky']
  .map(name => read('showcase/' + name + '.js'));
const errors = [];
const query = (win, sel) => win.document.querySelector(sel);

function open(hash, width) {
  const vc = new VirtualConsole();
  vc.on('jsdomError', err => errors.push(err));
  const { window: w } = new JSDOM(html, {
    url: 'https://example.test/' + hash, runScripts: 'outside-only', virtualConsole: vc
  });
  const noop = () => {};
  w.matchMedia = q => ({matches:q.includes('reduced-motion') || width === 320, addEventListener:noop});
  w.IntersectionObserver = w.ResizeObserver = class { observe() {} };
  w.requestAnimationFrame = () => 1;
  w.cancelAnimationFrame = noop;
  w.innerWidth = width;
  w.HTMLElement.prototype.scrollIntoView = function () { w.lastScrolled = this.id; };
  query(w, '.sky-window').getBoundingClientRect = () => ({width, height:420, top:0, left:0});
  w.HTMLCanvasElement.prototype.getContext = () => new Proxy({
    measureText: s => ({width: s.length * 7}),
    createRadialGradient: () => ({addColorStop: noop}),
  }, { get: (obj, key) => obj[key] ?? noop });
  for (const script of scripts) w.eval(script);
  return w;
}

function check(w, path, i) {
  const steps = path.steps;
  const active = query(w, '[data-story][aria-pressed="true"]');
  const step = query(w, '.sky-story-steps [aria-current="step"]');
  assert.equal(active?.dataset.story, path.id, w.location.hash);
  assert.equal(step?.dataset.stepUid, steps[i].id, w.location.hash);
  assert.equal(query(w, '.sky-position').textContent, (i + 1) + ' / ' + steps.length);
  assert.equal(query(w, '.sky-story-caption').textContent, steps[i].edgeLabel);
  assert.equal(query(w, '.sky-story-nav').hidden, false);
  for (const [side, offset] of [['prev', -1], ['next', 1]]) {
    const adjacent = steps[(i + offset + steps.length) % steps.length];
    assert.ok(query(w, '.sky-story-' + side).getAttribute('aria-label').endsWith(adjacent.label));
  }
}

async function run() {
  let checked = 0;
  for (const width of [320, 1280]) {
    const w = open('', width);
    const bookmarks = new Set();
    for (const path of w.knowledgeUniverse.storylines) {
      query(w, '[data-story="' + path.id + '"]').click();
      for (let i = 0; i < path.steps.length; i++) {
        check(w, path, i);
        const hash = w.location.hash;
        assert.ok(!bookmarks.has(hash), 'ambiguous stop ' + hash);
        bookmarks.add(hash);
        const restored = open(hash, width);
        await Promise.resolve(); // Flush work panel attribute observers.
        check(restored, path, i);
        assert.equal(restored.lastScrolled, 'sky');
        assert.equal(restored.location.hash, hash);
        query(restored, '.sky-story-prev').click();
        check(restored, path, (i + path.steps.length - 1) % path.steps.length);
        query(restored, '.sky-story-next').click();
        await Promise.resolve();
        check(restored, path, i);
        assert.equal(restored.location.hash, hash);
        restored.close();
        query(w, '.sky-story-next').click();
        checked++;
      }
    }
    assert.equal(bookmarks.size, 20);
    assert.ok(bookmarks.has('#sky-local-models'));
    assert.ok(bookmarks.has('#sky-star-agents'));
    assert.equal(w.history.length, 1);
    for (const [hash, uid, story] of [
      ['#sky-local-models', 'star-agents', 'story-local-models'],
      ['#sky-star-agents', 'star-agents', 'story-cross-os'],
      ['#sky-agent-continue--story-local-models', 'agent-continue', 'story-local-models'],
      ['#sky-agent-continue', 'agent-continue', null],
      ['#sky-1', 'note-1', null],
      ['#sky-lab-systems--story-grounded-rag', 'lab-systems', 'story-grounded-rag'],
      ['#sky-lab-systems--story-local-models', 'lab-systems', null],
      ['#sky-lab-systems--stale-path', 'lab-systems', null],
      ['#sky-sun', 'sun', null]
    ]) {
      w.history.replaceState(null, '', hash);
      w.dispatchEvent(new w.HashChangeEvent('hashchange'));
      await Promise.resolve();
      const snapshot = w.__skyDebug.getSnapshot();
      assert.equal(snapshot.selectedUid, uid, hash);
      assert.equal(snapshot.activeStorylineId, story, hash);
    }
    w.close();
  }
  assert.deepEqual(errors, []);
  console.log('Restored', checked, 'path stops at 320/1280 with previous, next, legacy and stale links.');
}
run().catch(error => { console.error(error); process.exitCode = 1; });
