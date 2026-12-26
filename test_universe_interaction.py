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

    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_wheel_hands_off_at_limits_and_fit_clears_pan(self):
        subprocess.run(["node", "-e", r"""
            const code = require('fs').readFileSync('sky.js','utf8').replace(/\r/g,'');
            const assert = require('node:assert/strict');
            const MIN_ZOOM=.68, MAX_ZOOM=3, height=500;
            const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
            const dismissBadge=()=>{}, pauseStoryTour=()=>{}, canvasPoint=()=>({x:17,y:35});
            const cam={targetZoom:1,targetPanX:50,targetPanY:-70};
            let followUid='agent-continue', captured, anchor;
            const setZoom=(zoom,x,y)=>{ cam.targetZoom=zoom; anchor=[x,y]; };
            const body=code.split("canvas.addEventListener('wheel', ")[1].split(', { passive: false });')[0];
            const handler=eval('('+body+')');
            const wheel=(event)=>{
              captured=false;
              handler({deltaX:0,deltaY:90,deltaMode:0,cancelable:true,
                preventDefault(){captured=true;},...event});
              return captured;
            };
            for (const event of [{ctrlKey:true},{metaKey:true},{deltaX:100},{cancelable:false}])
              assert.equal(wheel(event),false);
            assert.equal(followUid,'agent-continue');
            assert.ok(wheel({deltaY:-3,deltaMode:1}));
            assert.ok(cam.targetZoom>1);
            assert.equal(followUid,null);
            assert.deepEqual(anchor,[17,35]);
            cam.targetZoom=MAX_ZOOM;
            assert.equal(wheel({deltaY:-1}),false);
            assert.ok(wheel({deltaY:1}));
            cam.targetZoom=MIN_ZOOM;
            assert.equal(wheel({deltaY:10}),false);
            followUid='sun';
            const fit=eval('(function (){'+code.split('  function fitMap() {')[1].split('\n  }')[0]+'})');
            fit();
            assert.deepEqual([followUid,cam.targetPanX,cam.targetPanY,cam.targetZoom],[null,0,0,1]);
        """], cwd=SHOWCASE, check=True, timeout=15)

    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_pause_cancels_tour_until_explicit_restart(self):
        subprocess.run(["node", "-e", r"""
            const code = require('fs').readFileSync('sky.js','utf8');
            const assert = require('node:assert/strict');
            let paused=false, autoTour=true, tourElapsed=5, pressed='true';
            const storyAutoBtn={setAttribute(k,v){pressed=v}}, playBtn=null, schedule=()=>{};
            const fn = name => code.split('  function '+name+'(')[1].split('\n  }')[0];
            const pauseStoryTour=eval('(function ('+fn('pauseStoryTour')+'})');
            const setPaused=eval('(function ('+fn('setPaused')+'})');
            setPaused(true);
            setPaused(false);
            assert.deepEqual([autoTour,tourElapsed,pressed],[false,0,'false']);
        """], cwd=SHOWCASE, check=True, timeout=15)

    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_projected_body_clearance(self):
        subprocess.run(["node", "scripts/check-sky-projection.cjs"],
                       cwd=SHOWCASE.parent, check=True, timeout=25)
