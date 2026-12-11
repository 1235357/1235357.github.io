import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const figures = new URL('../../figures/', import.meta.url);
const archify = fs.readdirSync(figures).filter(name => name.endsWith('.archify.html')).sort();
const standalone = ['agent-continue-architecture.html', 'forge-docs-workflow.html'];
const fontStack = /font-family:\s*var\(--font-reading, 'Atkinson Hyperlegible Next', Arial, sans-serif\)/;
const monoStack = /code, kbd, pre, samp\s*\{\s*font-family:\s*var\(--font-code, 'Atkinson Hyperlegible Mono', Consolas, monospace\);\s*\}/;
const svgStack = /\bsvg\s*\{[^{}]*font-family:\s*'Atkinson Hyperlegible Next', Arial, sans-serif\s*;[^{}]*\}/;

function readFigure(name) {
  return fs.readFileSync(new URL(name, figures), 'utf8');
}

function interfacePolicy(html) {
  return html.match(/<style id="site-figure-typography">([\s\S]*?)<\/style>/)?.[1] ?? '';
}

test('the interactive figures share reading and code fonts without inline font payloads', () => {
  assert.equal(archify.length, 10);
  for (const name of [...archify, ...standalone]) {
    const html = readFigure(name);
    assert.match(html, /<link rel="stylesheet" href="\.\.\/assets\/typography\/atkinson\.css">/, name);
    assert.match(html, fontStack, name);
    assert.match(html, monoStack, name);
    assert.doesNotMatch(html, /@font-face|data:font|Times New Roman|\bManrope\b|JetBrains Mono/, name);
  }
  for (const name of standalone) {
    assert.match(readFigure(name), /button\.[\w-]+\s*\{[^{}]*font:\s*inherit;/, name);
  }
  for (const name of archify) {
    const policy = interfacePolicy(readFigure(name));
    assert.match(policy, fontStack, name);
    assert.match(policy, svgStack, name);
    assert.match(policy, /button, input, select, textarea\s*\{\s*font-family:\s*inherit;\s*\}/, name);
    assert.match(policy, /\.card\s*\{\s*overflow-wrap:\s*anywhere;\s*\}/, name);
    assert.match(policy, /html\[data-preset\] h1\s*\{[^}]*font-weight:\s*700;/, name);
    assert.match(policy, /\.node-finder-result strong\s*\{\s*font-size:\s*0\.875rem;/, name);
    assert.match(policy, /\.node-finder-result small\s*\{\s*font-size:\s*0\.75rem;/, name);
  }
});

function serializeFigure(html, options) {
  const js = html.match(/      function serializeSvg\(scale, opts\) \{[\s\S]*?\n      \}\n/)?.[0];
  assert.ok(js, 'the viewer serializer is present');
  const css = interfacePolicy(html).match(svgStack)?.[0];
  assert.ok(css, 'the viewer SVG rule is present');

  const element = () => ({
    attributes: {}, style: {}, children: [],
    setAttribute(key, value) { this.attributes[key] = value; },
    getAttribute(key) { return this.attributes[key] ?? null; },
    removeAttribute(key) { delete this.attributes[key]; },
    insertBefore(child) { this.children.push(child); },
  });
  const clone = element();
  const host = element();
  host.setAttribute('data-theme', 'light');
  const document = {
    documentElement: host,
    body: {appendChild() {}, removeChild() {}},
    styleSheets: [{cssRules: [
      {type: 1, selectorText: ':root', cssText: ':root { --bg: #fafaf8; }'},
      {type: 1, selectorText: 'svg', cssText: css},
    ]}],
    querySelector: () => ({
      viewBox: {baseVal: {x: 0, y: 0, width: 600, height: 400}},
      cloneNode: () => clone,
    }),
    createElement: element,
    createElementNS: element,
  };
  const context = vm.createContext({
    document, cleanExportClone: () => true, options,
    getComputedStyle: () => ({getPropertyValue: () => '#fafaf8'}),
    XMLSerializer: class { serializeToString() { return '<svg/>'; } },
  });
  vm.runInContext(js + '\nserializeSvg(1, options)', context, {timeout: 1000});
  return clone.children[0].textContent;
}

for (const name of archify) {
  test(`${name}: SVG exports retain the viewer font stack and can use local fallback`, () => {
    const html = readFigure(name);
    for (const options of [{}, {theme: 'auto'}, {theme: 'light', figure: true}]) {
      const serializedCss = serializeFigure(html, options);
      assert.match(serializedCss, svgStack, name);
      assert.doesNotMatch(serializedCss, /@font-face|data:font/, name);
    }
    for (const entry of ['rasterize', 'renderShareCard', 'recordWebm']) {
      assert.match(html, new RegExp(`async function ${entry}\\(\\w+\\) \\{\\s*await waitForFigureTypography\\(\\);`));
    }
  });
}

test('raster export waits for layout fonts and continues with fallback on failure', async () => {
  const source = readFigure(archify[0])
    .match(/      async function waitForFigureTypography\(\) \{[\s\S]*?\n      \}/)?.[0];
  assert.ok(source, 'the raster font wait is present');
  let completeFontLoad;
  const document = {fonts: {ready: new Promise(resolve => { completeFontLoad = resolve; })}};
  const context = vm.createContext({document});
  vm.runInContext(source, context);
  let continued = false;
  const result = vm.runInContext('waitForFigureTypography()', context).then(() => {
    continued = true;
  });
  await Promise.resolve();
  assert.equal(continued, false);
  completeFontLoad();
  await result;
  assert.equal(continued, true);

  document.fonts = undefined;
  await assert.doesNotReject(vm.runInContext('waitForFigureTypography()', context));
  document.fonts = {ready: Promise.reject(new Error('Missing font'))};
  await assert.doesNotReject(vm.runInContext('waitForFigureTypography()', context));
});
