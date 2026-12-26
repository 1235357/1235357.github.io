import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const root = new URL('../../', import.meta.url);
const read = path => fs.readFileSync(new URL(path, root), 'utf8');
const figures = fs.readdirSync(new URL('figures/', root))
  .filter(name => name.endsWith('.archify.html')).sort();
const siteRoles = {
  paper: '#fbfaf8', panel: '#fffefa', ink: '#181715',
  muted: '#585653', accent: '#002fa7', line: '#c7c4c0',
  code: '#f5f4f1', scope: '#7d5612',
};
const archifyRoles = {
  paper: '#fafaf8', panel: '#ffffff', ink: '#0a0a0a',
  muted: '#525252', accent: '#002fa7', line: '#d4d4d2',
  code: '#f0f0ee', scope: '#7a4f0e',
};

// Deliberately bounded source check: inspect named declaration blocks, not a
// simulated CSS cascade. Actual browser and downloaded-image reviews are separate.
function withoutComments(css) {
  let result = '', quote = null;
  for (let index = 0; index < css.length; index++) {
    const char = css[index];
    if (quote) {
      result += char;
      if (char === '\\') result += css[++index] || '';
      else if (char === quote) quote = null;
    } else if (char === '"' || char === "'") {
      quote = char;
      result += char;
    } else if (char === '/' && css[index + 1] === '*') {
      const end = css.indexOf('*/', index + 2);
      assert.notEqual(end, -1, 'unterminated CSS comment');
      index = end + 1;
      result += ' ';
    } else result += char;
  }
  return result;
}

function declarations(css, selector) {
  const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const match = withoutComments(css).match(new RegExp('(?:^|[}\\n])\\s*' + escaped + '\\s*\\{([^{}]*)\\}'));
  assert.ok(match, `missing ${selector} declaration block`);
  return Object.fromEntries(match[1].split(';').flatMap(entry => {
    const colon = entry.indexOf(':');
    return colon < 0 ? [] : [[entry.slice(0, colon).trim(), entry.slice(colon + 1).trim()]];
  }));
}

function color(value) {
  return value?.toLowerCase().replace(/^#([0-9a-f])([0-9a-f])([0-9a-f])$/,
    (_, r, g, b) => '#' + r + r + g + g + b + b);
}

function assertRoles(actual, aliases, label, palette = siteRoles) {
  for (const [role, variable] of Object.entries(aliases)) {
    assert.equal(color(actual[variable]), palette[role], `${label}: ${role}`);
  }
}

test('declaration checks ignore commented rules and accept inline comments', () => {
  const css = '/* :root { --paper: #f7f8fa; } */\n' +
    ':root { /* intent: shared light surface */ color-scheme:light; --paper:#090909; }';
  const vars = declarations(css, ':root');
  assert.equal(vars['color-scheme'], 'light');
  assert.equal(vars['--paper'], '#090909');
  assert.throws(() => assertRoles(vars, {paper: '--paper'}, 'comment shadow'));
  assert.equal(withoutComments('x{content:"/* literal */"}/* real */'),
    'x{content:"/* literal */"} ');
});

function serializedPolicy(html, options) {
  const source = html.match(/      function serializeSvg\(scale, opts\) \{[\s\S]*?\n      \}\n/)?.[0];
  assert.ok(source, 'the complete actual serializer must be available');
  const element = () => ({attrs: {}, style: {}, children: [],
    setAttribute(key, value) { this.attrs[key] = value; },
    getAttribute(key) { return this.attrs[key] ?? null; },
    removeAttribute(key) { delete this.attrs[key]; },
    insertBefore(child) { this.children.push(child); },
  });
  const clone = element(), host = element();
  host.setAttribute('data-theme', 'dark');
  host.setAttribute('data-preset', 'classic');
  const palettes = {light: declarations(html, '[data-theme="light"]'),
    dark: {'--bg': '#090909', '--text': '#ffffff'}};
  const document = {
    documentElement: host,
    body: {appendChild() {}, removeChild() {}},
    styleSheets: [{cssRules: [{type: 1, selectorText: ':root',
      cssText: ':root { --bg: #090909; --text: #ffffff; }'}]}],
    querySelector: () => ({viewBox: {baseVal: {x: 0, y: 0, width: 600, height: 400}},
      cloneNode: () => clone}),
    createElement: element, createElementNS: element,
    getElementById: id => id === 'archify-fonts' ? {textContent: '/* fixture font */'} : null,
  };
  const context = vm.createContext({document, cleanExportClone: () => true,
    getComputedStyle: node => ({getPropertyValue: key =>
      palettes[node.getAttribute('data-theme')]?.[key] || ''}),
    XMLSerializer: class { serializeToString() { return '<svg/>'; } }, options,
  });
  vm.runInContext(source + '\nserializeSvg(1, options)', context, {timeout: 1000});
  return {clone, style: clone.children[0], background: clone.children[1]};
}

test('profile, articles and lab retain the same semantic colors and UI family', () => {
  const style = read('style.css');
  const sharedType = declarations(read('assets/typography/atkinson.css'), ':root');
  assert.match(sharedType['--font-reading'], /^"Atkinson Hyperlegible Next",/);
  assert.match(sharedType['--font-code'], /^"Atkinson Hyperlegible Mono",/);
  assert.equal(declarations(style, ':root')['--mono'], 'var(--font-code)');
  const siteAliases = {paper: '--paper', panel: '--panel', ink: '--ink',
    muted: '--muted', accent: '--accent', line: '--line'};
  for (const selector of [':root', '.portfolio-page']) {
    const vars = declarations(style, selector);
    assertRoles(vars, siteAliases, selector, siteRoles);
    assert.equal(vars['color-scheme'], 'light');
    assert.equal(vars['--ui'], 'var(--font-reading)');
  }
  const lab = declarations(read('browser-rag/inspector.css'), ':root');
  assertRoles(lab, {paper: '--bg', panel: '--surface', ink: '--text',
    muted: '--muted', accent: '--accent', line: '--line'}, 'lab', siteRoles);
  assert.equal(lab['color-scheme'], 'light');
  assert.equal(lab['--ui'], 'var(--font-reading)');
  const notebook = declarations(read('browser-rag/notebook.css'), ':root');
  assertRoles(notebook, {paper: '--bg', panel: '--surface', ink: '--text',
    muted: '--muted', accent: '--accent', line: '--line', code: '--code', scope: '--warm'}, 'notebook', siteRoles);
  assert.equal(notebook['color-scheme'], 'light');
  assert.equal(notebook['--ui'], 'var(--font-reading)');
  assertRoles(declarations(style, ':root'), {code: '--soft', scope: '--scope-ink'}, 'reading', siteRoles);
  assertRoles(lab, {code: '--code', scope: '--warm'}, 'lab', siteRoles);
  for (const path of ['build.py', 'portfolio.py', 'browser-rag/inspector.html', 'browser-rag/notebook.html', 'browser-rag/systems-lab.html']) {
    assert.match(read(path), /<meta name="color-scheme" content="light">/, path);
  }
});

test('sunlit-paper.json replaces dark mode with optional Forest Ink light variant and zero dark hexes', () => {
  const raw = read('tokens/sunlit-paper.json');
  assert.doesNotMatch(raw, /Midnight Ink|#100f0d|#161513|#faf8ef/i);
  const tokens = JSON.parse(raw);
  assert.equal(tokens.theme.dark, undefined, 'dark theme object must be purged');
  assert.equal(tokens.theme.light.sheet.$value, '#fbfaf8');
  assert.equal(tokens.theme.light.accent.$value, '#002fa7');
  assert.equal(tokens.theme.forest.sheet.$value, '#f8f9f5');
  assert.equal(tokens.theme.forest.elevated.$value, '#ffffff');
  assert.equal(tokens.theme.forest.surface.$value, '#f3f6f0');
  assert.equal(tokens.theme.forest.surface2.$value, '#eff3ec');
  assert.equal(tokens.theme.forest.ink.$value, '#18261d');
  assert.equal(tokens.theme.forest.body.$value, '#223529');
  assert.equal(tokens.theme.forest.muted.$value, '#5b6d62');
  assert.equal(tokens.theme.forest.accent.$value, '#1d3b2a');
  assert.equal(tokens.theme.forest.accentHover.$value, '#13281c');
  assert.equal(tokens.theme.forest.accentSoft.$value, '#e8efe6');
  assert.equal(tokens.theme.forest.line.$value, '#dce3da');
  assert.equal(tokens.theme.forest.lineSubtle.$value, '#e5ece3');
  assert.equal(tokens.theme.forest.lineStrong.$value, '#c5d1c3');
  assert.equal(tokens.theme.forest.ok.$value, '#1b6e3d');
  assert.equal(tokens.theme.forest.warn.$value, '#b86b1e');
  assert.equal(tokens.theme.forest.danger.$value, '#9e3b28');
  assert.equal(tokens.theme.forest.context.$value, '#4a5d52');

  for (const cssPath of [
    'showcase/paper.css',
    'style.css',
    'browser-rag/inspector.css',
    'browser-rag/notebook.css',
    'browser-rag/systems-lab.css',
  ]) {
    const css = read(cssPath);
    assert.doesNotMatch(css, /prefers-color-scheme\s*:\s*dark|html\[data-theme="dark"\]/i, cssPath);
    assert.match(css, /html\[data-paper="forest"\]/, cssPath);
    assert.match(css, /#f8f9f5/, cssPath);
    assert.match(css, /#1d3b2a/, cssPath);
    assert.match(css, /h1\s+em\.brush-accent/, cssPath);
  }
  const drawingCss = read('showcase/drawing.css');
  assert.doesNotMatch(drawingCss, /html\[data-theme="dark"\]/i);
  assert.match(drawingCss, /color-scheme:\s*light/);
});

test('every tracked figure carries the shared light palette and interface policy', () => {
  assert.ok(figures.length > 0, 'the figure directory must not silently disappear');
  for (const name of figures) {
    const html = read('figures/' + name);
    assert.match(html, /<html\b[^>]*data-theme="light"/, name);
    const base = declarations(html, '[data-theme="light"]');
    const aliases = {
      paper: '--bg', panel: '--panel', ink: '--text', muted: '--text-muted',
      accent: '--arrow-emphasis', line: '--panel-border',
    };
    assertRoles(base, aliases, name, archifyRoles);
    for (const preset of ['signal-flow', 'blueprint', 'editorial']) {
      const override = declarations(html, `[data-preset="${preset}"][data-theme="light"]`);
      assertRoles({...base, ...override}, aliases, `${name}/${preset}`, archifyRoles);
    }
    const policy = html.match(/<style id="site-light-policy">([\s\S]*?)<\/style>/)?.[1];
    assert.ok(policy, `${name}: missing site light policy after generation`);
    assert.equal(declarations(policy, ':root')['color-scheme'], 'light');
    const type = html.match(/<style id="site-figure-typography">([\s\S]*?)<\/style>/)?.[1];
    assert.match(type || '', /font-family:\s*[\x27"]Atkinson Hyperlegible Next[\x27"]/, name);
  }
});

for (const name of figures) {
  test(`${name}: actual first paint ignores legacy dark inputs and preserves presentation flags`, () => {
    const html = read('figures/' + name);
    const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
    assert.ok(script, 'a first-paint theme script is required');
    for (const search of ['', '?theme=dark', '?theme=dark&embed=1&present=1']) {
      const attrs = {'data-theme': 'dark'};
      const context = vm.createContext({
        document: {documentElement: {setAttribute: (key, value) => { attrs[key] = value; }}},
        window: {location: {search}, localStorage: {getItem: () => 'dark'},
          matchMedia: () => ({matches: true})},
        localStorage: {getItem: () => 'dark'},
        matchMedia: () => ({matches: true}), URLSearchParams,
      });
      vm.runInContext(script, context, {timeout: 1000});
      assert.equal(attrs['data-theme'], 'light', search);
      assert.equal(attrs['data-embed'], search.includes('embed=1') ? 'true' : undefined);
      assert.equal(attrs['data-present'], search.includes('present=1') ? 'true' : undefined);
    }
  });

  test(`${name}: actual theme API cannot reintroduce dark; SVG source binding stays light`, () => {
    const html = read('figures/' + name);
    const theme = html.match(/Archify\.theme = \(function \(\) \{([\s\S]*?)\n    \}\)\(\);/)?.[0];
    assert.ok(theme, 'the viewer theme entry point must remain testable');
    const attrs = {'data-theme': 'dark'}, buttonAttrs = {}, button = {
      hidden: false, disabled: false,
      setAttribute: (key, value) => { buttonAttrs[key] = value; },
    }, label = {textContent: ''};
    const context = vm.createContext({Archify: {}, viewerText: key => key, document: {
      documentElement: {setAttribute: (key, value) => { attrs[key] = value; }},
      getElementById: id => ({'btn-theme': button, 'theme-label': label}[id]),
    }});
    vm.runInContext(theme, context, {timeout: 1000});
    assert.equal(attrs['data-theme'], 'light');
    for (let index = 0; index < 3; index++) {
      vm.runInContext('Archify.theme.toggle()', context, {timeout: 1000});
      assert.equal(attrs['data-theme'], 'light');
    }
    assert.equal(button.hidden, true);
    assert.equal(button.disabled, true);
    assert.equal(buttonAttrs.tabindex, '-1');
    assert.equal(buttonAttrs['aria-hidden'], 'true');
    assert.equal(label.textContent, 'viewer.theme.light');

    // Execute the full source with controlled DOM/color resolution. This proves
    // policy data flow in the fixture, not a browser cascade or output pixels.
    for (const options of [{}, {theme: 'dark'}, {autoTheme: true},
      {theme: 'dark', autoTheme: true}]) {
      const output = serializedPolicy(html, options);
      assert.equal(output.clone.attrs['data-theme'], 'light');
      assert.equal(output.background.attrs.fill, archifyRoles.paper);
      assert.match(output.style.textContent, /:root, svg \{ --bg: #fafaf8; --text: #0a0a0a; \}/);
      assert.doesNotMatch(output.style.textContent, /@media\s*\(prefers-color-scheme/);
    }
  });
}

test('long labs open a deep link without animating past the introduction', () => {
  for (const name of ['notebook', 'systems-lab']) {
    const css = read('browser-rag/' + name + '.css');
    assert.doesNotMatch(css, /(?:^|[;{\s])scroll-behavior\s*:\s*smooth\b/i);
  }
});
