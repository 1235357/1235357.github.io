"""Keyboard and routing contracts for the portfolio and Universe overlay."""
from pathlib import Path
import shutil
import subprocess
import unittest


SHOWCASE = Path(__file__).resolve().parent / 'showcase'


class UniverseInteraction(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node is needed to run the demo routing code")
    def test_section_navigation_keeps_active_demo(self):
        subprocess.run(["node", "-e", """
            const assert = require('node:assert/strict');
            const vm = require('node:vm');
            const fs = require('node:fs');
            const items = ['first', 'second'].map(id => ({
              id, hidden: false, querySelector: () => null, querySelectorAll: () => []
            }));
            const listeners = {};
            const ctx = {
              window: { dispatchEvent() {} }, location: { hash: '#second' },
              CustomEvent: class {},
              addEventListener(type, handler) { listeners[type] = handler; },
              document: {
                body: {classList: {contains: () => true}},
                querySelectorAll: s => s === '.example' ? items : [], querySelector: () => null
              }
            };
            vm.runInNewContext(fs.readFileSync('resume.js', 'utf8'), ctx);
            for (const hash of ['#projects','#background','#labs','#sky','#universe']) {
              ctx.location.hash = hash;
              listeners.hashchange();
              assert.deepEqual(items.map(p => p.hidden), [true, false], hash);
            }
            ctx.location.hash = '#first';
            listeners.popstate();
            assert.deepEqual(items.map(p => p.hidden), [false, true]);
        """], cwd=SHOWCASE, check=True, timeout=15)

    def test_overlay_input_contracts(self):
        code = (SHOWCASE / 'sky.js').read_text(encoding='utf8')
        wheel = code.split("canvas.addEventListener('wheel'", 1)[1].split('e.preventDefault()', 1)[0]
        self.assertIn("if (e.ctrlKey || e.metaKey) return", wheel)
        for event in ('focusin', 'pointerenter'):
            self.assertIn(f"storyStepsEl?.addEventListener('{event}', pauseStoryTour)", code)
        self.assertIn("storyAutoBtn.disabled = reduced.matches", code)
        self.assertIn("storyAutoBtn.disabled = e.matches", code)
        self.assertIn("!sibling.inert", code)
        self.assertIn("theaterBackground.add(sibling)", code)
        self.assertIn("for (const sibling of theaterBackground) sibling.inert = false", code)
