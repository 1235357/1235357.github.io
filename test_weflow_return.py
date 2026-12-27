"""Back from the public WeFlow example should keep the selected deployment evidence."""
from pathlib import Path
import shutil
import subprocess
import unittest


class ReturnToSource(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js required")
    def test_replay_is_per_history_entry(self):
        script = Path(__file__).parent / 'showcase' / 'grass.js'
        subprocess.run([shutil.which('node'), '-e', r"""
const assert = require('node:assert/strict');
const vm = require('node:vm');
const source = require('node:fs').readFileSync(process.argv[1], 'utf8');
const history = {state: {folioExample: 'keep'}, replaceState(s) {this.state = s;}};
function mount(history) {
  const panels = {};
  function make(id, current = false) {
    panels[id] = {};
    const attrs = {'aria-pressed': String(current), 'aria-controls': id};
    return {id, open:false, getAttribute:k=>attrs[k], setAttribute:(k,v)=>attrs[k]=v,
            addEventListener(name, fn) {this[name] = fn;}};
  }
  const buttons = [make('lost'), make('foreign', true), make('matched')];
  const notes = [make('pickup-example'), make('launch-example'), make('reconnect-example')];
  const controls = {querySelectorAll:()=>buttons, querySelector:()=>buttons[1]};
  const document = {querySelector:()=>controls, querySelectorAll:()=>notes, getElementById:id=>panels[id]};
  vm.runInNewContext(source, {history, document});
  return {buttons, notes, panels};
}
let page = mount(history);
page.buttons[2].click();
page.notes[0].open = true;
page.notes[0].click({target:{closest:()=>true}});
page = mount(history);
assert.equal(page.notes[0].open, true);
assert.equal(page.notes[1].open, false);
assert.equal(page.panels.matched.hidden, false);
assert.equal(history.state.folioExample, 'keep');
assert.equal(mount({state:null}).notes[0].open, false);
page.notes[0].open = false;
page.notes[0].toggle();
assert.equal(mount(history).notes[0].open, false);
page.notes[2].open = true;
page.notes[2].click({target:{closest:()=>true}});
assert.deepEqual(mount(history).notes.map(n => n.open), [false, false, true]);
const restricted = mount({get state(){throw Error('blocked');}});
restricted.buttons[0].click();
assert.equal(restricted.panels.lost.hidden, false);
""", str(script)], check=True, timeout=15)
