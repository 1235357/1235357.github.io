// Run after python build.py --public with jsdom available. No navigation or requests.
const { JSDOM, VirtualConsole } = require('jsdom');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const assert = require('node:assert/strict');
const read = path => readFileSync(join(__dirname,'..',path),'utf8');
const html = read('dist/index.html');
const script = read('showcase/resume.js');
const errors = [];
const open = (hash, saved = {reader:42}) => {
  const vc = new VirtualConsole();
  vc.on('jsdomError', err => errors.push(err));
  const {window:w} = new JSDOM(html, {url:'https://example.test/'+hash, runScripts:'outside-only', virtualConsole:vc});
  w.matchMedia = () => ({matches:true,addEventListener(){}});
  w.HTMLElement.prototype.scrollIntoView = () => {};
  w.history.replaceState(saved,'');
  w.eval(script);
  return w;
};
const mode = root => root.querySelector('[data-mode][aria-pressed="true"]').dataset.mode;
const map = {
  'qwen-tool-call-controller': [0,1,2],
  'agent-continue': [0,1,3],
  'weflow-harness': [0,1,2],
  'agent-review': ['fix','unreadable','neither','timeout']
};
let count=0;
for (const [slug, keys] of Object.entries(map)) {
  const hash='#'+slug;
  const w=open(hash);
  const demo = w.document.getElementById(slug);
  assert.equal(demo.hidden,false);
  for (const [index,key] of keys.entries()) {
    demo.querySelector('[data-mode="'+index+'"]').click();
    const a=demo.querySelector('[data-comparison],[data-review-link]');
    if (typeof key==='number') {
      assert.equal(a.hash,'#case-state-'+key);
      assert.equal(a.pathname,'/projects/'+slug+'.html');
    } else {
      assert.equal(a.hash,'#replay');
      assert.equal(a.search,'?reply='+key);
    }
    const replay=demo.querySelector('.try-again');
    if (replay) replay.click();
    assert.equal(w.history.length,1);
    assert.equal(w.history.state.reader,42);
    // A back navigation can reconstruct a document instead of resuming it.
    const restored=open(hash,w.history.state);
    const revived=restored.document.getElementById(slug);
    assert.equal(mode(revived),String(index));
    assert.equal(revived.querySelector('[data-comparison],[data-review-link]').href,a.href);
    assert.equal(revived.querySelectorAll('[data-state]:not([hidden])').length,1);
    if (replay) assert.equal(revived.querySelector('.replay').hidden,false);
    restored.close();
    count++;
  }
  w.close();
  const fresh=open(hash);
  assert.equal(mode(fresh.document.getElementById(slug)),'0');
  fresh.close();
}
const stale=open('#weflow-harness',{folioExample:{key:'weflow-harness',mode:29,after:true}});
assert.equal(mode(stale.document.querySelector('#weflow-harness')),'0');
stale.close();
assert.deepEqual(errors,[]);
console.log('Checked', count, 'comparison links, replay state, return visits, direct bookmarks and stale history.');
