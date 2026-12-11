import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
const script=readFileSync(new URL('../../portfolio-demo.mjs',import.meta.url),'utf8');
function fixture({supported=true,reject=false}={}){
  const listeners={},attrs={},status={textContent:''},button={hidden:true,textContent:'Expand workspace',setAttribute:(k,v)=>attrs[k]=v,addEventListener:(k,v)=>listeners[k]=v};
  let writes=0,requests=0,exits=0,loads=0,childReads=0;
  const frame={get src(){return 'https://example.test/browser-rag/inspector.html';},set src(_v){writes++;},addEventListener:(k,fn)=>{if(k==='load')loads++;},get contentDocument(){childReads++;throw new Error('The lab owns its own presentation');},get contentWindow(){childReads++;throw new Error('The lab owns its own window');}};
  const document={fullscreenEnabled:supported,fullscreenElement:null,addEventListener:(k,fn)=>listeners[k]=fn,exitFullscreen:async()=>{exits++;document.fullscreenElement=null;listeners.fullscreenchange();},querySelector:()=>stage};
  const stage={querySelector:s=>({'#project-demo':frame,'.demo-fullscreen-link':{href:'unchanged'},'.demo-expand-button':button,'.demo-expand-status':status}[s]),querySelectorAll:()=>[],requestFullscreen:async()=>{requests++;if(reject)throw new Error('private exception');document.fullscreenElement=stage;listeners.fullscreenchange();}};
  vm.runInNewContext(script,{document,URL,window:{location:{href:'https://example.test/index.html',origin:'https://example.test'}}});
  return {document,stage,button,attrs,status,listeners,get writes(){return writes;},get requests(){return requests;},get exits(){return exits;},get loads(){return loads;},get childReads(){return childReads;}};
}
test('expansion and explicit exit retain the exact existing iframe document',async()=>{
  const f=fixture();assert.equal(f.button.hidden,false);assert.equal(f.loads,0);assert.equal(f.childReads,0);await f.listeners.click();assert.equal(f.document.fullscreenElement,f.stage);assert.equal(f.attrs['aria-expanded'],'true');assert.equal(f.button.textContent,'Exit expanded workspace');await f.listeners.click();assert.equal(f.document.fullscreenElement,null);assert.equal(f.attrs['aria-expanded'],'false');assert.equal(f.requests,1);assert.equal(f.exits,1);assert.equal(f.writes,0);assert.equal(f.childReads,0);
});
test('browser Escape updates the label without reloading or recreating the frame',async()=>{
  const f=fixture();await f.listeners.click();f.document.fullscreenElement=null;f.listeners.fullscreenchange();assert.equal(f.button.textContent,'Expand workspace');assert.equal(f.attrs['aria-expanded'],'false');assert.equal(f.writes,0);
});
test('unsupported fullscreen stays hidden and a rejected request gives a safe link fallback',async()=>{
  const unsupported=fixture({supported:false});assert.equal(unsupported.button.hidden,true);assert.equal(unsupported.listeners.click,undefined);
  const f=fixture({reject:true});await f.listeners.click();assert.match(f.status.textContent,/Open in a full page/);assert.doesNotMatch(f.status.textContent,/private exception/);assert.equal(f.attrs['aria-expanded'],'false');assert.equal(f.writes,0);await f.listeners.click();assert.equal(f.requests,2);
});

test('a case study follows the reading position and keeps the current section link in view', () => {
  const scheduledFrames = [];
  const listeners = new Map();
  const window = {
    innerHeight: 400,
    scrollY: 0,
    addEventListener: (event, callback) => listeners.set(event, callback),
    requestAnimationFrame: callback => scheduledFrames.push(callback),
  };
  const rail = {
    clientHeight: 48,
    scrollLeft: 0,
    getBoundingClientRect: () => ({ left: 0, right: 145 }),
  };
  const stops = [['project-summary', 100], ['decisions-title', 640], ['project-scope', 1110]];
  const headings = new Map(stops.map(([id, offset]) => [
    id, { getBoundingClientRect: () => ({ top: offset - window.scrollY }) },
  ]));
  const links = stops.map(([id], index) => {
    const attributes = new Map();
    const left = () => index * 100 - rail.scrollLeft;
    return {
      attributes,
      hash: '#' + id,
      classList: { toggle() {} },
      closest: () => rail,
      setAttribute: (key, value) => attributes.set(key, value),
      removeAttribute: key => attributes.delete(key),
      getClientRects: () => [{}],
      getBoundingClientRect: () => ({ left: left(), right: left() + 100 }),
    };
  });
  const document = {
    body: { classList: { contains: () => false } },
    documentElement: { scrollHeight: 1250 },
    createElement() {},
    getElementById: id => headings.get(id),
    querySelector: selector => selector === '.case-reading-nav' ? rail : null,
    querySelectorAll: selector => selector.includes('.case-reading-nav a') ? links : [],
  };
  const active = () => links.filter(link => link.attributes.get('aria-current') === 'location');
  const scroll = offset => {
    window.scrollY = offset;
    listeners.get('scroll')();
    scheduledFrames.shift()();
  };

  vm.runInNewContext(script, { document, window });
  scheduledFrames.shift()();
  assert.deepEqual(active(), [links[0]]);
  scroll(560);
  assert.deepEqual(active(), [links[1]]);
  assert.ok(rail.scrollLeft > 0);
  const previousRailScroll = rail.scrollLeft;
  scroll(850);
  assert.deepEqual(active(), [links[2]]);
  assert.ok(rail.scrollLeft > previousRailScroll);
  scroll(0);
  assert.deepEqual(active(), [links[0]]);
  assert.ok(rail.scrollLeft < previousRailScroll);
});

test('project comparison keeps both selected projects and shows only their paired lessons', () => {
  function button(id, pressed = 'false') {
    return {
      dataset: { atlasFilter: id },
      getAttribute: () => pressed,
      setAttribute: (_, value) => { pressed = value; },
      addEventListener(event, listener) {
        if (event === 'click') this.click = listener;
      },
    };
  }

  const filters = ['all', 'rag', 'weflow', 'zebra', 'writing'].map(id => button(id));
  const [, rag, weflow, zebra, writing] = filters;
  const compare = button();
  const status = { hidden: true, textContent: '' };
  const relationships = { hidden: true };
  const rows = [
    { dataset: { from: 'rag', to: 'weflow' } },
    { dataset: { from: 'rag', to: 'zebra' } },
  ];
  const root = {
    querySelector: selector => ({
      '[data-atlas-cross]': compare,
      '[data-atlas-relationships]': relationships,
      '[data-atlas-compare-status]': status,
    })[selector] ?? null,
    querySelectorAll: selector => ({
      '[data-atlas-filter]': filters,
      '[data-atlas-relationships] [data-from][data-to]': rows,
    })[selector] ?? [],
  };
  const document = {
    createElement() {},
    querySelector: () => null,
    querySelectorAll: selector => selector === '[data-atlas-root]' ? [root] : [],
  };
  const selected = () => filters.filter(filter => filter.getAttribute('aria-pressed') === 'true')
    .map(filter => filter.dataset.atlasFilter);

  vm.runInNewContext(script, { document, window: { addEventListener() {} } });
  compare.click();
  rag.click();
  zebra.click();
  assert.deepEqual(selected(), ['rag', 'zebra']);
  assert.deepEqual(rows.map(row => row.hidden), [true, false]);
  assert.equal(relationships.hidden, false);
  writing.click();
  assert.deepEqual(selected(), ['rag', 'writing']);
  assert.equal(relationships.hidden, true);
  assert.match(status.textContent, /no paired lesson yet/);
  zebra.click();
  assert.deepEqual(selected(), ['rag', 'zebra']);
  assert.equal(relationships.hidden, false);
  compare.click();
  assert.deepEqual(selected(), ['all']);
  assert.equal(status.hidden, true);
  weflow.click();
  assert.deepEqual(selected(), ['weflow']);
});
