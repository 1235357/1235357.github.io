import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';

const scriptSource = readFileSync(new URL('../../portfolio-demo.mjs', import.meta.url), 'utf8');

function toCamel(attr) {
  return attr.replace(/^data-/, '').replace(/-([a-z])/g, (_, ch) => ch.toUpperCase());
}

function toKebab(prop) {
  return 'data-' + prop.replace(/[A-Z]/g, ch => '-' + ch.toLowerCase());
}

class MockClassList {
  constructor(owner) {
    this.owner = owner;
    this.set = new Set();
  }
  syncFromString(value) {
    this.set = new Set(String(value || '').split(/\s+/).filter(Boolean));
  }
  toString() {
    return [...this.set].join(' ');
  }
  add(...names) {
    for (const n of names) if (n) this.set.add(n);
  }
  remove(...names) {
    for (const n of names) this.set.delete(n);
  }
  contains(name) {
    return this.set.has(name);
  }
  toggle(name, force) {
    if (force === undefined) {
      if (this.set.has(name)) { this.set.delete(name); return false; }
      this.set.add(name);
      return true;
    }
    if (force) { this.set.add(name); return true; }
    this.set.delete(name);
    return false;
  }
}

class MockElement {
  constructor(doc, tag) {
    this.ownerDocument = doc;
    this.tagName = String(tag).toUpperCase();
    this.parentElement = null;
    this.children = [];
    this.attrs = new Map();
    this.events = new Map();
    this.classList = new MockClassList(this);
    this._text = '';
    this.hidden = false;
    this.disabled = false;
    this.checked = false;
    this.readOnly = false;
    this.value = '';
    this.rows = 2;
    this.tabIndex = 0;
    this.title = '';
    this.type = '';
    this.selected = false;
    this.scrolledIntoView = 0;
    this._rectTop = 0;
    this.styleProps = new Map();
    this.style = {
      setProperty: (k, v) => this.styleProps.set(k, String(v)),
      getPropertyValue: k => this.styleProps.get(k) || '',
    };
    this.dataset = new Proxy({}, {
      get: (_, prop) => {
        if (typeof prop !== 'string') return undefined;
        return this.attrs.get(toKebab(prop));
      },
      set: (_, prop, val) => {
        if (typeof prop === 'string') this.attrs.set(toKebab(prop), String(val));
        return true;
      },
      deleteProperty: (_, prop) => {
        if (typeof prop === 'string') this.attrs.delete(toKebab(prop));
        return true;
      },
    });
  }
  get id() { return this.attrs.get('id') || ''; }
  set id(val) { this.attrs.set('id', String(val)); }
  get className() { return this.classList.toString(); }
  set className(val) { this.classList.syncFromString(val); }
  get href() { return this.attrs.get('href') || ''; }
  set href(val) { this.attrs.set('href', String(val)); }
  get isConnected() {
    return this.ownerDocument.root === this || Boolean(this.parentElement?.isConnected);
  }
  get visible() {
    return this.isConnected && !this.hidden && (!this.parentElement || this.parentElement.visible);
  }
  get textContent() {
    return this._text + this.children.map(child => child.textContent).join('');
  }
  set textContent(value) {
    this.replaceChildren();
    this._text = String(value);
  }
  set innerHTML(_) {
    throw new Error('Untrusted content must never be parsed via innerHTML');
  }
  setAttribute(name, value) {
    const val = String(value);
    this.attrs.set(name, val);
    if (name === 'class') this.classList.syncFromString(val);
    if (name === 'hidden') this.hidden = true;
    if (name === 'disabled') this.disabled = true;
  }
  getAttribute(name) {
    if (name === 'class') return this.className || null;
    return this.attrs.has(name) ? this.attrs.get(name) : null;
  }
  removeAttribute(name) {
    this.attrs.delete(name);
    if (name === 'hidden') this.hidden = false;
    if (name === 'disabled') this.disabled = false;
  }
  appendChild(child) {
    if (child.parentElement) child.remove();
    this.children.push(child);
    child.parentElement = this;
    return child;
  }
  append(...nodes) {
    for (const node of nodes) this.appendChild(node);
  }
  insertBefore(newNode, referenceNode) {
    if (!referenceNode) return this.appendChild(newNode);
    if (newNode.parentElement) newNode.remove();
    const idx = this.children.indexOf(referenceNode);
    if (idx < 0) return this.appendChild(newNode);
    this.children.splice(idx, 0, newNode);
    newNode.parentElement = this;
    return newNode;
  }
  remove() {
    if (this.parentElement) {
      this.parentElement.children = this.parentElement.children.filter(c => c !== this);
    }
    this.parentElement = null;
  }
  replaceChildren(...nodes) {
    for (const child of [...this.children]) child.remove();
    this._text = '';
    for (const node of nodes) this.appendChild(node);
  }
  matches(selector) {
    return selector.split(',').some(part => matchSimple(this, part.trim()));
  }
  closest(selector) {
    let cur = this;
    while (cur) {
      if (cur.matches(selector)) return cur;
      cur = cur.parentElement;
    }
    return null;
  }
  querySelectorAll(selector) {
    const out = [];
    const selectors = selector.split(',').map(s => s.trim()).filter(Boolean);
    const walk = node => {
      for (const child of node.children) {
        if (selectors.some(sel => matchSelector(child, sel, this))) out.push(child);
        walk(child);
      }
    };
    walk(this);
    return out;
  }
  querySelector(selector) {
    return this.querySelectorAll(selector)[0] || null;
  }
  addEventListener(type, fn) {
    if (!this.events.has(type)) this.events.set(type, new Set());
    this.events.get(type).add(fn);
  }
  removeEventListener(type, fn) {
    this.events.get(type)?.delete(fn);
  }
  dispatch(type, props = {}) {
    const event = {
      type,
      target: this,
      defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; },
      stopPropagation() {},
      ...props,
    };
    return Promise.all([...(this.events.get(type) || [])].map(fn => fn(event)));
  }
  focus() {
    this.ownerDocument.activeElement = this;
  }
  select() {
    this.selected = true;
  }
  scrollIntoView() {
    this.scrolledIntoView += 1;
  }
  getBoundingClientRect() {
    return { top: this._rectTop, width: this.visible ? 640 : 0, height: this.visible ? 120 : 0 };
  }
}

function matchSimple(el, sel) {
  if (!sel) return false;
  let rest = sel;
  const tagMatch = /^[a-zA-Z][a-zA-Z0-9-]*/.exec(rest);
  if (tagMatch) {
    if (el.tagName !== tagMatch[0].toUpperCase()) return false;
    rest = rest.slice(tagMatch[0].length);
  }
  while (rest.length) {
    if (rest[0] === '.') {
      const m = /^\.([a-zA-Z0-9_-]+)/.exec(rest);
      if (!m || !el.classList.contains(m[1])) return false;
      rest = rest.slice(m[0].length);
    } else if (rest[0] === '#') {
      const m = /^#([a-zA-Z0-9_-]+)/.exec(rest);
      if (!m || el.id !== m[1]) return false;
      rest = rest.slice(m[0].length);
    } else if (rest[0] === '[') {
      const m = /^\[([a-zA-Z0-9_-]+)(?:="([^"]*)")?\]/.exec(rest);
      if (!m) return false;
      const [, attr, expected] = m;
      const actual = el.getAttribute(attr);
      if (expected === undefined) {
        if (actual === null && !(attr === 'hidden' && el.hidden)) return false;
      } else if (actual !== expected) {
        return false;
      }
      rest = rest.slice(m[0].length);
    } else {
      return false;
    }
  }
  return true;
}

function matchSelector(el, selector, root) {
  const parts = selector.match(/(?:\[[^\]]*\]|[^\s])+/g) || [];
  if (!parts.length || !matchSimple(el, parts[parts.length - 1])) return false;
  let cur = el.parentElement;
  for (let i = parts.length - 2; i >= 0; i--) {
    let found = false;
    while (cur && cur !== root?.parentElement) {
      if (matchSimple(cur, parts[i])) { found = true; cur = cur.parentElement; break; }
      cur = cur.parentElement;
    }
    if (!found) return false;
  }
  return true;
}

function createMemoryStorage() {
  const map = new Map();
  return {
    getItem: k => (map.has(k) ? map.get(k) : null),
    setItem: (k, v) => { map.set(k, String(v)); },
    removeItem: k => { map.delete(k); },
    dump: () => Object.fromEntries(map),
  };
}

function createMockEnv({ search = '', clipboardImpl = null, localStore = null, sessionStore = null } = {}) {
  const doc = {
    activeElement: null,
    createElement(tag) { return new MockElement(doc, tag); },
    getElementById(id) { return doc.root.querySelector(`#${id}`); },
    querySelector(sel) { return doc.root.querySelector(sel); },
    querySelectorAll(sel) { return doc.root.querySelectorAll(sel); },
  };
  doc.root = doc.createElement('html');
  doc.documentElement = doc.root;
  doc.body = doc.createElement('body');
  doc.body.className = 'reading-page';
  doc.root.appendChild(doc.body);

  const winEvents = new Map();
  const scrollCalls = [];
  const win = {
    scrollY: 0,
    innerHeight: 800,
    location: { href: `https://example.test/01-two-lifecycles.html${search}`, origin: 'https://example.test', search },
    navigator: {
      clipboard: clipboardImpl === false ? null : { writeText: clipboardImpl || (async () => {}) },
    },
    scrollTo(x, y) {
      win.scrollY = y;
      scrollCalls.push([x, y]);
    },
    addEventListener(type, fn) {
      if (!winEvents.has(type)) winEvents.set(type, new Set());
      winEvents.get(type).add(fn);
    },
    removeEventListener(type, fn) {
      winEvents.get(type)?.delete(fn);
    },
    dispatch(type, props = {}) {
      const event = {
        type,
        defaultPrevented: false,
        preventDefault() { this.defaultPrevented = true; },
        stopPropagation() {},
        ...props,
      };
      return Promise.all([...(winEvents.get(type) || [])].map(fn => fn(event)));
    },
    requestAnimationFrame: fn => fn(),
  };

  const storage = localStore || createMemoryStorage();
  const sess = sessionStore || createMemoryStorage();
  return { doc, win, storage, sessionStore: sess, scrollCalls };
}

function loadReaderRuntime() {
  const sandbox = {
    document: { querySelector: () => null, querySelectorAll: () => [] },
    window: { location: { href: 'https://example.test/', origin: 'https://example.test' } },
    URL,
    URLSearchParams,
    setTimeout,
    clearTimeout,
    globalThis: {},
  };
  vm.runInNewContext(scriptSource, sandbox);
  return sandbox.globalThis.XuexiguanWebReader;
}

const SAMPLE_PRACTICE = {
  ask: 'Scenario <b>A</b>: Filing has FY2025 ($130B) and FY2024 ($61B). Which lifecycle owns keeping the year header bound?',
  check: 'Offline ingestion owns preserving table period headers before chunking.',
  retry: 'Condition shift: The chunk now retains the FY2025 header, yet retrieval returns FY2024 at rank #1. Which lifecycle is at fault now?',
  compare: 'Step 1 was an offline ingestion contract; Step 2 shifted to online retrieval filtering and ranking.',
};

function mountReadingFixture(doc, {
  unitId = '01-two-lifecycles',
  unitTitle = '01 · Two Lifecycles',
  partTitle = 'Part I · Document RAG',
  practice = SAMPLE_PRACTICE,
} = {}) {
  const main = doc.createElement('main');
  main.id = 'main-content';
  doc.body.appendChild(main);

  const article1 = doc.createElement('article');
  main.appendChild(article1);

  const h1 = doc.createElement('h1');
  h1.textContent = 'One financial question, two software lifecycles';
  article1.appendChild(h1);

  const guideBox = doc.createElement('section');
  guideBox.className = 'chapter-guide';
  guideBox.textContent = 'Reading guide summary';
  article1.appendChild(guideBox);

  const bar = doc.createElement('section');
  bar.className = 'xgr-web-bar';
  bar.setAttribute('data-xgr-unit', unitId);
  bar.setAttribute('data-xgr-title', unitTitle);
  bar.setAttribute('data-xgr-part', partTitle);
  bar.setAttribute('data-xgr-prev', '');
  bar.setAttribute('data-xgr-next', '02-contracts-before-services.html');
  article1.appendChild(bar);

  const row1 = doc.createElement('div');
  row1.className = 'xgr-bar-row xgr-bar-primary';
  bar.appendChild(row1);

  const select = doc.createElement('select');
  select.className = 'xgr-chapter-select';
  const opt1 = doc.createElement('option');
  opt1.value = '01-two-lifecycles.html';
  opt1.textContent = '01 · Two Lifecycles';
  const opt2 = doc.createElement('option');
  opt2.value = '02-contracts-before-services.html';
  opt2.textContent = '02 · Service Contracts';
  select.append(opt1, opt2);
  select.value = `${unitId}.html`;
  row1.appendChild(select);

  const mkBtn = (text, attrs = {}, cls = 'xgr-btn') => {
    const b = doc.createElement('button');
    b.type = 'button';
    b.className = cls;
    b.textContent = text;
    for (const [k, v] of Object.entries(attrs)) b.setAttribute(k, v);
    return b;
  };

  row1.append(
    mkBtn('↑ Block', { 'data-xgr-block-nav': '-1' }),
    mkBtn('Block ↓', { 'data-xgr-block-nav': '1' }),
    mkBtn('A−', { 'data-xgr-font': '-1' }),
    mkBtn('A+', { 'data-xgr-font': '1' }),
    mkBtn('Guide', { 'data-xgr-drawer': 'guide', 'aria-pressed': 'false' }),
    mkBtn('Concepts', { 'data-xgr-drawer': 'concepts', 'aria-pressed': 'false' }),
  );
  if (practice) {
    row1.appendChild(mkBtn('Try an exercise', {
      'data-xgr-practice-toggle': '',
      'aria-pressed': 'false',
    }, 'xgr-btn xgr-btn-primary xgr-practice-toggle'));
  }

  const row2 = doc.createElement('div');
  row2.className = 'xgr-bar-row xgr-bar-spotlight xgr-reading-only';
  bar.appendChild(row2);
  for (const [key, label] of [
    ['all', 'All'], ['d', 'Principles'], ['e', 'Examples'],
    ['t', 'Comparisons'], ['v', 'Checks'], ['c', 'Limits'],
  ]) {
    row2.appendChild(mkBtn(label, { 'data-xgr-type-filter': key, 'aria-pressed': key === 'all' ? 'true' : 'false' }, 'xgr-chip'));
  }
  const outlineWrap = doc.createElement('label');
  const outlineInput = doc.createElement('input');
  outlineInput.type = 'checkbox';
  outlineInput.setAttribute('data-xgr-outline-only', '');
  outlineWrap.appendChild(outlineInput);
  row2.appendChild(outlineWrap);
  const clearBtn = mkBtn('Clear', { 'data-xgr-clear-spotlight': '' }, 'xgr-btn xgr-clear-btn');
  clearBtn.hidden = true;
  clearBtn.disabled = true;
  row2.appendChild(clearBtn);

  const drawer = doc.createElement('aside');
  drawer.className = 'xgr-web-drawer';
  drawer.hidden = true;
  article1.appendChild(drawer);

  const dHead = doc.createElement('div');
  dHead.className = 'xgr-drawer-head';
  const dTitle = doc.createElement('strong');
  dTitle.setAttribute('data-xgr-drawer-title', '');
  dTitle.textContent = 'Reading guide';
  const dClose = mkBtn('Close ×', { 'data-xgr-drawer-close': '' });
  dHead.append(dTitle, dClose);
  drawer.appendChild(dHead);

  const guidePanel = doc.createElement('div');
  guidePanel.setAttribute('data-xgr-panel', 'guide');
  const cItem = doc.createElement('div');
  cItem.setAttribute('data-xgr-unit-concept', '');
  cItem.setAttribute('data-term', 'Offline Snapshot');
  cItem.setAttribute('data-def', 'Immutable SHA-256 indexed corpus prepared once before queries.');
  guidePanel.appendChild(cItem);
  drawer.appendChild(guidePanel);

  const conceptPanel = doc.createElement('div');
  conceptPanel.setAttribute('data-xgr-panel', 'concepts');
  conceptPanel.hidden = true;
  const conceptInput = doc.createElement('input');
  conceptInput.setAttribute('data-xgr-concept-input', '');
  const conceptResults = doc.createElement('div');
  conceptResults.setAttribute('data-xgr-concept-results', '');
  conceptPanel.append(conceptInput, conceptResults);
  drawer.appendChild(conceptPanel);

  let practiceHost = null;
  if (practice) {
    practiceHost = doc.createElement('section');
    practiceHost.className = 'xgr-web-practice';
    practiceHost.hidden = true;
    practiceHost.setAttribute('data-xgr-practice', '');
    practiceHost.setAttribute('data-xgr-ask', practice.ask);
    practiceHost.setAttribute('data-xgr-check', practice.check);
    practiceHost.setAttribute('data-xgr-retry', practice.retry);
    practiceHost.setAttribute('data-xgr-compare', practice.compare);
    article1.appendChild(practiceHost);
  }

  const lead = doc.createElement('p');
  lead.textContent = 'Lead opening paragraph before first H2.';
  article1.appendChild(lead);

  const addSection = (parent, id, headingText, bodyText, extraClass = '') => {
    const h2 = doc.createElement('h2');
    h2.id = id;
    h2.textContent = headingText;
    const p = doc.createElement('p');
    p.textContent = bodyText;
    parent.append(h2, p);
    if (extraClass) {
      const box = doc.createElement('div');
      box.className = extraClass;
      parent.appendChild(box);
    }
  };

  addSection(article1, 'offline-work', 'Offline work creates a reusable representation', 'Core mechanism prose.');
  addSection(article1, 'compare-triad', 'Choosing RAG vs. fine-tuning vs. long context', 'Trade-off comparison prose.');

  // Wide figure between articles (matching build.py render_page split)
  const fig = doc.createElement('figure');
  fig.className = 'kunling-figure';
  fig.textContent = 'Wide SVG diagram';
  main.appendChild(fig);

  const article2 = doc.createElement('article');
  main.appendChild(article2);

  const contP = doc.createElement('p');
  contP.textContent = 'Continuation text belonging to Compare section after wide diagram.';
  article2.appendChild(contP);

  addSection(article2, 'applied-project', 'Applied in my project', 'Concrete implementation in Financial RAG.');
  addSection(article2, 'verify-check', 'Quick Unseen Self-Check', 'Audit the period match.', 'gz-callout is-verify');
  addSection(article2, 'scope-notes', 'Scope & Attribution', 'Explicit scope boundaries.');

  const cta = doc.createElement('div');
  cta.className = 'xgr-practice-cta-wrap';
  const ctaBtn = mkBtn('Try an exercise', { 'data-xgr-practice-open': '' }, 'xgr-btn xgr-btn-primary');
  cta.appendChild(ctaBtn);
  article2.appendChild(cta);

  return { main, article1, article2, fig, bar, drawer, practiceHost, lead, cta, ctaBtn };
}

test('pure helpers classify all 5 material types, compute spotlight visibility, keys, and leak-free transcripts', () => {
  const { classifySectionType, spotlightVisible, practiceKeyFor, formatPracticeTranscript } = loadReaderRuntime();

  assert.equal(classifySectionType('Offline work creates a reusable representation'), 'd');
  assert.equal(classifySectionType('Applied in My Project: WeFlow-Harness'), 'e');
  assert.equal(classifySectionType('Choosing RAG vs. fine-tuning vs. long context'), 't');
  assert.equal(classifySectionType('Quick Unseen Self-Check'), 'v');
  assert.equal(classifySectionType('Check yourself'), 'v');
  assert.equal(classifySectionType('Scope & Attribution'), 'c');
  assert.equal(classifySectionType('Limits and caveats'), 'c');

  // Check-yourself <details> disclosure classifies as 'v' even with a varied scenario H2
  const { doc: checkDoc } = createMockEnv();
  const bodyWrap = checkDoc.createElement('div');
  const det = checkDoc.createElement('details');
  const sum = checkDoc.createElement('summary');
  sum.textContent = 'Check yourself';
  det.appendChild(sum);
  bodyWrap.appendChild(det);
  assert.equal(classifySectionType('Two chats named Support', 'Scenario details', bodyWrap), 'v');

  assert.equal(spotlightVisible('d', 's1', [], []), true);
  assert.equal(spotlightVisible('d', 's1', ['d'], []), true);
  assert.equal(spotlightVisible('e', 's2', ['d'], []), false);
  assert.equal(spotlightVisible('d', 's1', ['d', 'e'], ['s1']), true);
  assert.equal(spotlightVisible('d', 's2', ['d', 'e'], ['s1']), false);

  const k1 = practiceKeyFor('01-two-lifecycles', SAMPLE_PRACTICE);
  const k2 = practiceKeyFor('02-contracts-before-services', SAMPLE_PRACTICE);
  const k3 = practiceKeyFor('01-two-lifecycles', { ...SAMPLE_PRACTICE, retry: 'Modified condition' });
  assert.notEqual(k1, k2);
  assert.notEqual(k1, k3);

  const t0 = formatPracticeTranscript({
    unitTitle: '01 · Two Lifecycles',
    practice: SAMPLE_PRACTICE,
    record: { attempts: [], draft: { answer: 'Offline', reason: 'Header lives there' } },
  });
  assert.match(t0, /Engineering Notes/);
  assert.doesNotMatch(t0, /6-Part/);
  assert.match(t0, /Scenario <b>A<\/b>/);
  assert.match(t0, /Draft \(Unlocked\)/);
  assert.doesNotMatch(t0, /Offline ingestion owns/);
  assert.doesNotMatch(t0, /Condition shift:/);
  assert.doesNotMatch(t0, /Step 1 was an offline/);
});

test('default reading is uninterrupted and 5-type spotlight, Ctrl multi-select, Outline only, and Esc work across split articles', async () => {
  const { initXuexiguanWebReader } = loadReaderRuntime();
  const { doc, win, storage, sessionStore } = createMockEnv();
  const f = mountReadingFixture(doc);

  const reader = initXuexiguanWebReader({ doc, win, storage, sessionStore, practiceRecords: new Map() });

  // Uninterrupted default reading
  assert.equal(f.practiceHost.hidden, true);
  assert.equal(f.drawer.hidden, true);
  assert.equal(f.article1.textContent.includes(SAMPLE_PRACTICE.ask), false);
  assert.equal(f.article1.textContent.includes(SAMPLE_PRACTICE.check), false);

  // Original H2 IDs preserved across both split articles
  for (const id of ['offline-work', 'compare-triad', 'applied-project', 'verify-check', 'scope-notes']) {
    assert.ok(doc.getElementById(id), `Missing preserved heading id: ${id}`);
  }

  const segs = reader.getSegments();
  assert.deepEqual([...segs].map(s => s.type), ['d', 't', 'e', 'v', 'c']);
  assert.deepEqual([...segs].map(s => s.pill.textContent), ['Principle', 'Comparison', 'Example', 'Check', 'Limit']);
  assert.ok(segs.every(s => !s.el.classList.contains('xgr-muted')));
  assert.equal(f.fig.dataset.xgrType, 't');

  // Single type spotlight (#d)
  const chipD = f.bar.querySelector('[data-xgr-type-filter="d"]');
  const chipE = f.bar.querySelector('[data-xgr-type-filter="e"]');
  const clearBtn = f.bar.querySelector('[data-xgr-clear-spotlight]');
  await chipD.dispatch('click');
  assert.equal(segs[0].el.classList.contains('xgr-muted'), false);
  assert.equal(segs[1].el.classList.contains('xgr-muted'), true);
  assert.equal(f.fig.classList.contains('xgr-muted'), true);
  assert.equal(clearBtn.hidden, false);
  assert.equal(clearBtn.disabled, false);

  // Ctrl/⌘-click multi-select adds #e to #d
  await chipE.dispatch('click', { ctrlKey: true });
  assert.deepEqual([...reader.getState().selectedTypes], ['d', 'e']);
  assert.equal(segs[0].el.classList.contains('xgr-muted'), false);
  assert.equal(segs[2].el.classList.contains('xgr-muted'), false);
  assert.equal(segs[1].el.classList.contains('xgr-muted'), true);

  // Ctrl/⌘-click on a segment pill narrows spotlight to that exact segment
  await segs[2].pill.dispatch('click', { metaKey: true });
  assert.equal(segs[0].el.classList.contains('xgr-muted'), true);
  assert.equal(segs[2].el.classList.contains('xgr-muted'), false);
  assert.equal(segs[2].pill.getAttribute('aria-pressed'), 'true');

  // Outline only toggles xgr-names-only
  const outlineCheckbox = f.bar.querySelector('[data-xgr-outline-only]');
  outlineCheckbox.checked = true;
  await outlineCheckbox.dispatch('change');
  assert.equal(f.main.classList.contains('xgr-names-only'), true);
  assert.equal(f.article1.classList.contains('xgr-names-only'), true);

  // IME composing Escape must NOT clear spotlight
  await win.dispatch('keydown', { key: 'Escape', isComposing: true });
  assert.deepEqual([...reader.getState().selectedTypes], ['d', 'e']);

  // Real Escape clears spotlight
  await win.dispatch('keydown', { key: 'Escape' });
  assert.deepEqual([...reader.getState().selectedTypes], []);
  assert.deepEqual([...reader.getState().selectedSegments], []);
  assert.ok(segs.every(s => !s.el.classList.contains('xgr-muted')));

  // Block navigation (Block ↓ / ↑ Block)
  segs.forEach((s, i) => { s.el._rectTop = 260 + i * 300; });
  const nextBlockBtn = f.bar.querySelector('[data-xgr-block-nav="1"]');
  const prevBlockBtn = f.bar.querySelector('[data-xgr-block-nav="-1"]');
  await nextBlockBtn.dispatch('click');
  assert.equal(segs[0].el.scrolledIntoView, 1);
  assert.equal(segs[0].el.classList.contains('xgr-arrival'), true);
  await nextBlockBtn.dispatch('click');
  assert.equal(segs[1].el.scrolledIntoView, 1);
  assert.equal(segs[1].el.classList.contains('xgr-arrival'), true);
  await prevBlockBtn.dispatch('click');
  assert.equal(segs[0].el.scrolledIntoView, 2);
  assert.equal(segs[0].el.classList.contains('xgr-arrival'), true);

  reader.dispose();
});

test('font scale adjusts article CSS custom property locally and persists progress without leaking practice text', async () => {
  const { initXuexiguanWebReader } = loadReaderRuntime();
  const { doc, win, storage, sessionStore } = createMockEnv();
  const f = mountReadingFixture(doc);

  const reader = initXuexiguanWebReader({ doc, win, storage, sessionStore, practiceRecords: new Map() });
  const plus = f.bar.querySelector('[data-xgr-font="1"]');
  const minus = f.bar.querySelector('[data-xgr-font="-1"]');

  assert.equal(f.article1.style.getPropertyValue('--xgr-article-size'), '19px');
  assert.equal(doc.documentElement.style.getPropertyValue('--xgr-article-size'), '');

  for (let i = 0; i < 6; i++) await plus.dispatch('click');
  assert.equal(f.article1.style.getPropertyValue('--xgr-article-size'), '23px');
  assert.equal(f.article2.style.getPropertyValue('--xgr-article-size'), '23px');
  assert.equal(plus.disabled, true);

  for (let i = 0; i < 10; i++) await minus.dispatch('click');
  assert.equal(f.article1.style.getPropertyValue('--xgr-article-size'), '15px');
  assert.equal(minus.disabled, true);

  const saved = JSON.parse(storage.getItem('xgr-web-portfolio-v1'));
  assert.equal(saved.fontSize, 15);
  assert.equal(saved.lastUnit.unitId, '01-two-lifecycles');
  assert.equal(saved.lastUnit.href, '01-two-lifecycles.html');
  assert.equal(saved.lastUnit.title, '01 · Two Lifecycles');

  reader.dispose();
});

test('Reading guide drawer and lazy cross-note Concept search work offline and with gitbook-reader.json', async () => {
  const { initXuexiguanWebReader } = loadReaderRuntime();
  const { doc, win, storage, sessionStore } = createMockEnv();
  const f = mountReadingFixture(doc);
  let fetchCount = 0;
  const fetcher = async url => {
    fetchCount += 1;
    assert.equal(url, 'gitbook-reader.json');
    return {
      ok: true,
      json: async () => ({
        concepts: [
          { term: 'Offline Snapshot', definition: 'Immutable SHA-256 indexed corpus.', unitId: '01-two-lifecycles', unitTitle: '01 · Two Lifecycles', href: '01-two-lifecycles.html', partTitle: 'Part I · Document RAG' },
          { term: 'Pre-Filter RBAC', definition: 'Enforce SQL WHERE role predicates before LIMIT k.', unitId: 'blog-weflow-02-rbac-ledger', unitTitle: 'WeFlow · Ch 02', href: 'blog-weflow-02-rbac-ledger.html', partTitle: 'Part II · Context & Harnesses' },
        ],
      }),
    };
  };

  const reader = initXuexiguanWebReader({ doc, win, storage, sessionStore, fetcher, practiceRecords: new Map() });
  const guideBtn = f.bar.querySelector('[data-xgr-drawer="guide"]');
  const conceptsBtn = f.bar.querySelector('[data-xgr-drawer="concepts"]');
  const conceptInput = f.drawer.querySelector('[data-xgr-concept-input]');
  const conceptResults = f.drawer.querySelector('[data-xgr-concept-results]');

  await guideBtn.dispatch('click');
  assert.equal(f.drawer.hidden, false);
  assert.equal(guideBtn.getAttribute('aria-pressed'), 'true');

  await conceptsBtn.dispatch('click');
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(fetchCount, 1);
  assert.match(conceptResults.textContent, /Pre-Filter RBAC/);

  conceptInput.value = 'sql where';
  await conceptInput.dispatch('input');
  assert.match(conceptResults.textContent, /Pre-Filter RBAC/);
  assert.doesNotMatch(conceptResults.textContent, /Offline Snapshot/);

  conceptInput.value = 'nonexistent-xyz-term';
  await conceptInput.dispatch('input');
  assert.match(conceptResults.textContent, /No matching concepts found/);

  // Escape closes drawer
  await win.dispatch('keydown', { key: 'Escape' });
  assert.equal(f.drawer.hidden, true);
  assert.equal(conceptsBtn.getAttribute('aria-pressed'), 'false');

  reader.dispose();
});

test('2-step practice enforces empty-input guard, Ctrl/Meta+Enter, immutable locks, XSS-safe plain text, and Esc scroll restore', async () => {
  const { initXuexiguanWebReader } = loadReaderRuntime();
  const copied = [];
  const { doc, win, storage, sessionStore, scrollCalls } = createMockEnv({
    clipboardImpl: async text => { copied.push(text); },
  });
  const f = mountReadingFixture(doc);
  const reader = initXuexiguanWebReader({ doc, win, storage, sessionStore, practiceRecords: new Map() });

  // Open guide drawer and scroll down before entering practice
  await f.bar.querySelector('[data-xgr-drawer="guide"]').dispatch('click');
  win.scrollY = 485;

  const toggleBtn = f.bar.querySelector('[data-xgr-practice-toggle]');
  await toggleBtn.dispatch('click');

  // Focus isolation: reading segments, wide figure, lead, CTA, and drawer are hidden
  assert.equal(f.practiceHost.hidden, false);
  assert.equal(f.article1.classList.contains('xgr-practicing'), true);
  assert.equal(f.drawer.hidden, true);
  assert.equal(f.fig.hidden, true);
  assert.equal(f.lead.hidden, true);
  assert.equal(f.article2.hidden, true);
  assert.equal(toggleBtn.textContent, 'Back to article (Esc)');
  assert.equal(toggleBtn.getAttribute('aria-pressed'), 'true');

  // Only Step 1 ask is visible; check/retry/compare are NOT revealed yet
  assert.ok(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.ask));
  assert.equal(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.check), false);
  assert.equal(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.retry), false);
  assert.equal(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.compare), false);

  const judgment1 = f.practiceHost.querySelector('textarea[aria-label="Your answer"]');
  const reason1 = f.practiceHost.querySelector('textarea[aria-label="Your reasoning"]');
  const lock1Btn = f.practiceHost.querySelector('button[aria-label="Lock 1st answer & see what to check"]');

  // Empty-input guard: empty judgment focuses judgment and blocks commit
  judgment1.value = '   ';
  await judgment1.dispatch('input');
  await lock1Btn.dispatch('click');
  assert.equal(doc.activeElement, judgment1);
  assert.equal(reader.getPracticeSession().record.attempts.length, 0);

  // Filled judgment + empty reasoning focuses reasoning and blocks commit
  judgment1.value = '<script>alert(1)</script> Offline ingestion';
  await judgment1.dispatch('input');
  await lock1Btn.dispatch('click');
  assert.equal(doc.activeElement, reason1);
  assert.equal(reader.getPracticeSession().record.attempts.length, 0);

  // Plain Enter or IME composing Ctrl+Enter does NOT lock
  reason1.value = 'Headers must be attached before chunk splitting.';
  await reason1.dispatch('input');
  await reason1.dispatch('keydown', { key: 'Enter' });
  await reason1.dispatch('keydown', { key: 'Enter', ctrlKey: true, isComposing: true });
  await reason1.dispatch('keydown', { key: 'Enter', ctrlKey: true, keyCode: 229 });
  assert.equal(reader.getPracticeSession().record.attempts.length, 0);

  // Copy before locking copies Step 1 + draft ONLY
  await f.practiceHost.querySelector('button[aria-label="Copy transcript"]').dispatch('click');
  assert.equal(copied.length, 1);
  assert.ok(copied[0].includes('Offline ingestion'));
  assert.equal(copied[0].includes(SAMPLE_PRACTICE.check), false);

  // Real Ctrl+Enter locks Attempt 1
  await reason1.dispatch('keydown', { key: 'Enter', ctrlKey: true });
  // Stale input/click on detached Step 1 controls must be ignored
  judgment1.value = 'MUTATED LATE';
  await judgment1.dispatch('input');
  await lock1Btn.dispatch('click');

  const rec = reader.getPracticeSession().record;
  assert.equal(rec.attempts.length, 1);
  assert.ok(Object.isFrozen(rec.attempts[0]));
  assert.ok(f.practiceHost.textContent.includes('<script>alert(1)</script> Offline ingestion'));
  assert.ok(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.check));
  assert.ok(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.retry));
  assert.equal(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.compare), false);
  assert.equal(f.practiceHost.textContent.includes('MUTATED LATE'), false);

  // Step 2: Meta+Enter locks Attempt 2 and reveals compare with NO auto-grading score
  const judgment2 = f.practiceHost.querySelector('textarea[aria-label="Your answer"]');
  const reason2 = f.practiceHost.querySelector('textarea[aria-label="Your reasoning"]');
  judgment2.value = 'Online retrieval';
  await judgment2.dispatch('input');
  reason2.value = 'Year filter was missing before top-k scoring.';
  await reason2.dispatch('input');
  await judgment2.dispatch('keydown', { key: 'Enter', metaKey: true });

  assert.equal(rec.attempts.length, 2);
  assert.ok(Object.isFrozen(rec.attempts[1]));
  assert.equal(f.practiceHost.querySelectorAll('textarea').length, 0);
  assert.ok(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.compare));
  assert.equal(doc.activeElement?.textContent, 'What changed between the two cases');
  assert.doesNotMatch(f.practiceHost.textContent, /\b\d+\s*\/\s*\d+\b|\bscore\b|\b100%\b/i);

  // Copy after Step 2 includes both attempts + check + retry + compare
  await f.practiceHost.querySelector('button[aria-label="Copy transcript"]').dispatch('click');
  assert.equal(copied.length, 2);
  assert.ok(copied[1].includes(SAMPLE_PRACTICE.compare));
  assert.ok(copied[1].includes('Online retrieval'));

  // localStorage MUST NEVER contain user practice answers or check/compare text
  const persisted = JSON.stringify(storage.dump());
  assert.equal(persisted.includes('Offline ingestion'), false);
  assert.equal(persisted.includes('Online retrieval'), false);

  // Escape exits practice cleanly and restores scrollY + previously open drawer
  await win.dispatch('keydown', { key: 'Escape' });
  assert.equal(reader.getPracticeSession(), null);
  assert.equal(f.practiceHost.hidden, true);
  assert.equal(f.article1.classList.contains('xgr-practicing'), false);
  assert.equal(f.fig.hidden, false);
  assert.equal(f.lead.hidden, false);
  assert.equal(f.article2.hidden, false);
  assert.equal(f.drawer.hidden, false);
  assert.equal(toggleBtn.textContent, 'Try an exercise');
  assert.deepEqual(scrollCalls.at(-1), [0, 485]);
  assert.equal(doc.activeElement, toggleBtn);

  reader.dispose();
});

test('Not sure yet locks explicit unknown state, Skip preserves draft, and ?practice=1 auto-opens', async () => {
  const { initXuexiguanWebReader } = loadReaderRuntime();
  const { doc, win, storage, sessionStore } = createMockEnv({ search: '?practice=1' });
  const f = mountReadingFixture(doc);
  const reader = initXuexiguanWebReader({ doc, win, storage, sessionStore, practiceRecords: new Map() });

  // ?practice=1 auto-entered practice
  assert.ok(reader.getPracticeSession());
  assert.equal(f.practiceHost.hidden, false);

  const judgment = f.practiceHost.querySelector('textarea[aria-label="Your answer"]');
  judgment.value = 'Partial hunch';
  await judgment.dispatch('input');

  // Skip & back to article preserves draft on re-entry via bottom CTA
  await f.practiceHost.querySelector('button[aria-label="Skip & back to article"]').dispatch('click');
  assert.equal(reader.getPracticeSession(), null);

  await f.ctaBtn.dispatch('click');
  assert.equal(f.practiceHost.querySelector('textarea[aria-label="Your answer"]').value, 'Partial hunch');

  // Not sure yet locks with unknown: true and retains draft text
  await f.practiceHost.querySelector('button[aria-label="Not sure yet & see what to check"]').dispatch('click');
  assert.equal(reader.getPracticeSession().record.attempts[0].unknown, true);
  assert.ok(f.practiceHost.textContent.includes('Not sure yet'));
  assert.ok(f.practiceHost.textContent.includes('Partial hunch'));
  assert.ok(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.check));

  await f.practiceHost.querySelector('button[aria-label="Not sure yet & compare"]').dispatch('click');
  assert.equal(reader.getPracticeSession().record.attempts[1].unknown, true);
  assert.ok(f.practiceHost.textContent.includes(SAMPLE_PRACTICE.compare));

  reader.dispose();
});

test('clipboard denial renders selectable read-only fallback and stale rejection after chapter switch is ignored', async () => {
  const { initXuexiguanWebReader } = loadReaderRuntime();
  let rejectPending;
  let mode = 'reject-now';
  const { doc, win, storage, sessionStore } = createMockEnv({
    clipboardImpl: () => {
      if (mode === 'reject-now') return Promise.reject(new Error('Permission denied'));
      return new Promise((_, reject) => { rejectPending = reject; });
    },
  });
  const sharedMap = new Map();
  const f1 = mountReadingFixture(doc, { unitId: '01-two-lifecycles', unitTitle: '01 · Two Lifecycles' });
  const r1 = initXuexiguanWebReader({ doc, win, storage, sessionStore, practiceRecords: sharedMap });

  await f1.bar.querySelector('[data-xgr-practice-toggle]').dispatch('click');
  const j1 = f1.practiceHost.querySelector('textarea[aria-label="Your answer"]');
  j1.value = 'Chapter 1 draft';
  await j1.dispatch('input');

  await f1.practiceHost.querySelector('button[aria-label="Copy transcript"]').dispatch('click');
  const fallback = f1.practiceHost.querySelector('textarea[aria-label="Manual copy transcript"]');
  assert.ok(fallback);
  assert.equal(fallback.readOnly, true);
  assert.equal(fallback.selected, true);
  assert.ok(fallback.value.includes('Chapter 1 draft'));
  assert.equal(fallback.value.includes(SAMPLE_PRACTICE.check), false);
  await fallback.dispatch('blur');
  assert.equal(f1.practiceHost.querySelector('textarea[aria-label="Manual copy transcript"]'), null);

  // Start a slow clipboard write, then switch/dispose before it rejects
  mode = 'pending';
  const pendingCopy = f1.practiceHost.querySelector('button[aria-label="Copy transcript"]').dispatch('click');
  r1.dispose();

  // Mount chapter 2 with same shared tab store -> must be completely isolated from chapter 1
  const env2 = createMockEnv({ localStore: storage, sessionStore });
  const f2 = mountReadingFixture(env2.doc, { unitId: '02-contracts-before-services', unitTitle: '02 · Service Contracts' });
  const r2 = initXuexiguanWebReader({ doc: env2.doc, win: env2.win, storage, sessionStore, practiceRecords: sharedMap });
  await f2.bar.querySelector('[data-xgr-practice-toggle]').dispatch('click');

  rejectPending(new Error('Late denied'));
  await pendingCopy;

  assert.equal(f2.practiceHost.querySelector('textarea[aria-label="Manual copy transcript"]'), null);
  assert.equal(f2.practiceHost.querySelector('textarea[aria-label="Your answer"]').value, '');

  r2.dispose();
});

test('blog.html home strip updates Resume reading and Practice links from localStorage and rejects unsafe hrefs', () => {
  const { initXuexiguanWebReader } = loadReaderRuntime();
  const storage = createMemoryStorage();
  storage.setItem('xgr-web-portfolio-v1', JSON.stringify({
    version: 1,
    fontSize: 20,
    lastUnit: {
      unitId: 'blog-weflow-02-rbac-ledger',
      title: 'WeFlow-Harness · Ch 02 · Search and context access',
      href: 'blog-weflow-02-rbac-ledger.html',
      scrollTop: 320,
      updatedAt: 1766313900000,
    },
    positions: {},
  }));

  const { doc, win } = createMockEnv({ localStore: storage });
  const strip = doc.createElement('section');
  strip.className = 'xgr-home-strip';
  const resume = doc.createElement('a');
  resume.setAttribute('data-xgr-resume', '');
  resume.setAttribute('href', '01-two-lifecycles.html');
  resume.textContent = 'Resume reading';
  const practiceEntry = doc.createElement('a');
  practiceEntry.setAttribute('data-xgr-practice-entry', '');
  practiceEntry.setAttribute('href', '01-two-lifecycles.html?practice=1');
  strip.append(resume, practiceEntry);
  doc.body.appendChild(strip);

  initXuexiguanWebReader({ doc, win, storage });
  assert.equal(resume.getAttribute('href'), 'blog-weflow-02-rbac-ledger.html');
  assert.equal(resume.textContent, 'Resume reading: WeFlow-Harness · Ch 02 · Search and context access');
  assert.equal(practiceEntry.getAttribute('href'), 'blog-weflow-02-rbac-ledger.html?practice=1');

  // Unsafe href in localStorage must NOT overwrite default safe href
  const badStorage = createMemoryStorage();
  badStorage.setItem('xgr-web-portfolio-v1', JSON.stringify({
    version: 1,
    lastUnit: { unitId: 'xss', title: 'Evil', href: 'javascript:alert(1)' },
  }));
  const envBad = createMockEnv({ localStore: badStorage });
  const stripBad = envBad.doc.createElement('section');
  stripBad.className = 'xgr-home-strip';
  const resumeBad = envBad.doc.createElement('a');
  resumeBad.setAttribute('data-xgr-resume', '');
  resumeBad.setAttribute('href', '01-two-lifecycles.html');
  resumeBad.textContent = 'Resume reading';
  stripBad.appendChild(resumeBad);
  envBad.doc.body.appendChild(stripBad);

  initXuexiguanWebReader({ doc: envBad.doc, win: envBad.win, storage: badStorage });
  assert.equal(resumeBad.getAttribute('href'), '01-two-lifecycles.html');
  assert.equal(resumeBad.textContent, 'Resume reading');
});

test('filter chips matching zero sections on the current page are hidden and disabled', () => {
  const { initXuexiguanWebReader } = loadReaderRuntime();
  const { doc, win, storage, sessionStore } = createMockEnv();
  const main = doc.createElement('main');
  main.id = 'main-content';
  doc.body.appendChild(main);
  const article = doc.createElement('article');
  main.appendChild(article);

  const bar = doc.createElement('section');
  bar.className = 'xgr-web-bar';
  bar.setAttribute('data-xgr-unit', '01-two-lifecycles');
  bar.setAttribute('data-xgr-title', '01 · Two lifecycles');
  for (const [key, label] of [
    ['all', 'All'], ['d', 'Principles'], ['e', 'Examples'],
    ['t', 'Comparisons'], ['v', 'Checks'], ['c', 'Limits'],
  ]) {
    const b = doc.createElement('button');
    b.type = 'button';
    b.className = 'xgr-chip';
    b.setAttribute('data-xgr-type-filter', key);
    b.textContent = label;
    bar.appendChild(b);
  }
  article.appendChild(bar);

  const h2a = doc.createElement('h2');
  h2a.textContent = 'Offline work creates a reusable representation';
  const pa = doc.createElement('p');
  pa.textContent = 'Core principle.';
  const h2b = doc.createElement('h2');
  h2b.textContent = 'Applied in my project';
  const pb = doc.createElement('p');
  pb.textContent = 'Concrete example.';
  article.append(h2a, pa, h2b, pb);

  const reader = initXuexiguanWebReader({ doc, win, storage, sessionStore, practiceRecords: new Map() });
  assert.equal(bar.querySelector('[data-xgr-type-filter="all"]').hidden, false);
  assert.equal(bar.querySelector('[data-xgr-type-filter="d"]').hidden, false);
  assert.equal(bar.querySelector('[data-xgr-type-filter="e"]').hidden, false);
  for (const missing of ['t', 'v', 'c']) {
    const chip = bar.querySelector(`[data-xgr-type-filter="${missing}"]`);
    assert.equal(chip.hidden, true, `Expected ${missing} chip to be hidden`);
    assert.equal(chip.disabled, true, `Expected ${missing} chip to be disabled`);
  }
  reader.dispose();
});
