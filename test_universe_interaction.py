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

    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_button_zoom_after_picking_a_note_at_fit(self):
        subprocess.run(["node", "-e", r"""
            const code = require('fs').readFileSync('sky.js','utf8').replace(/\r/g,'');
            const assert = require('node:assert/strict');
            const MIN_ZOOM=.68, MAX_ZOOM=3, width=720, height=500;
            const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v)), clampPanValues=(x,y)=>[x,y];
            const paint=()=>{}, schedule=()=>{}, syncZoomControls=()=>{}, reduced={matches:false};
            const cam={targetZoom:1,targetPanX:0,targetPanY:0};
            let followUid=null, hoverUid='old-note';
            const clearHover=()=>{ hoverUid=null; };
            const source=code.slice(code.indexOf('  function setZoom('),code.indexOf('  function setPaused('));
            const api=eval(source+'\n;({flyToNode,setZoom,fitMap})');
            api.flyToNode({kind:'note',uid:'note-11'});
            api.setZoom(1.4);
            assert.equal(followUid,'note-11');
            assert.equal(hoverUid,null);
            cam.targetPanX=52;
            cam.targetPanY=-24;
            api.setZoom(1);
            assert.deepEqual([cam.targetPanX,cam.targetPanY],[0,0]);
            api.fitMap();
            assert.equal(followUid,null);
        """], cwd=SHOWCASE, check=True, timeout=15)

    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_full_view_reinstates_the_visible_map_control_after_reflow(self):
        subprocess.run(["node", "-e", r"""
            const assert = require("node:assert/strict");
            const code = require("fs").readFileSync("sky.js", "utf8");
            const source = code.slice(code.indexOf("  let theaterReturnTop"), code.indexOf("  // Hit-testing in projected"));
            const document = {body: {children: []}};
            const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
            class HTMLElement {}
            const sibling = new HTMLElement(), frozen = new HTMLElement();
            frozen.inert = true;
            let fixed = false, position = 422, moves = 0;
            const observatory = {parentElement:document.body,scrollTop:14,classList:{
                contains(){return fixed;}, toggle(key,on){fixed=on;}
            }};
            document.body.children = [observatory,sibling,frozen];
            const theaterBtn = {
                setAttribute(){},focus(){},
                getBoundingClientRect(){return {top:fixed?720:position,height:44};}
            };
            const window = {innerHeight:780,scrollBy({top,behavior}){
                assert.equal(behavior,"instant"); position-=top; moves++;
            }};
            const resize=()=>{};
            const toggle=eval("(()=>{"+source+";return toggleTheater})()");
            toggle(true);
            assert.equal(observatory.scrollTop,0);
            assert.equal(sibling.inert,true);
            position=2156;
            toggle(false);
            assert.equal(position,422);
            assert.equal(sibling.inert,false);
            assert.equal(frozen.inert,true);
            toggle(true);toggle(true);
            window.innerHeight=340;position=1500;
            toggle(false);toggle(false);
            assert.equal(position,288);
            assert.equal(moves,2);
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
            cam.targetZoom=1;
            assert.ok(wheel({deltaY:-2000}));
            assert.ok(cam.targetZoom > 1.19 && cam.targetZoom < 1.21);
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
    def test_storyline_stepper_cycles_stops_and_updates_active_caption(self):
        css = (SHOWCASE / 'sky.css').read_text(encoding='utf8')
        self.assertNotIn('.has-path .sky-story-caption{display:none}', css)
        self.assertIn('.sky-story-nav button', css)
        subprocess.run(["node", "-e", r"""
            const fs = require('node:fs');
            const assert = require('node:assert/strict');
            const code = fs.readFileSync('sky.js', 'utf8').replace(/\r/g, '');
            const universe = JSON.parse(fs.readFileSync('universe-graph.js', 'utf8').split(' = ')[1].replace(/;\s*$/, ''));
            const captionsBlock = code.slice(
              code.indexOf('  function stopCaptionFor('),
              code.indexOf('  function syncStoryStepActive()')
            );
            const stopCaptionFor = new Function(captionsBlock + '; return stopCaptionFor;')();
            assert.equal(universe.storylines.length, 4);
            assert.equal(stopCaptionFor(null, {}), '');
            for (const story of universe.storylines) {
              assert.equal(stopCaptionFor(story, {}), story.caption);
              const seen = new Set();
              for (const step of story.steps) {
                const cap = stopCaptionFor(story, step);
                    assert.equal(cap, step.edgeLabel);
                assert.ok(cap && cap.length > 35, story.id + ':' + step.id);
                assert.ok(!cap.includes('\u2014'), 'Em-dash in caption: ' + cap);
                seen.add(cap);
              }
              assert.equal(seen.size, story.steps.length, 'Captions must be distinct per stop in ' + story.id);
            }
            const stepFn = code.split('  function stepStoryline(delta) {')[1].split('\n  }')[0];
            let active = universe.storylines[0];
            let selectedUid = active.steps[0].id;
            const visited = [];
            const runner = new Function(
              'getActiveStoryline', 'dismissBadge', 'pauseStoryTour', 'resolveUid', 'selectNode', 'getSelected',
              'return function stepStoryline(delta) { const selectedUid = getSelected(); ' + stepFn + ' }'
            );
            const step = runner(
              () => active, () => {}, () => {}, id => id,
              id => { selectedUid = id; visited.push(id); },
              () => selectedUid
            );
            step(1); step(1); step(1); step(1); step(1);
            assert.deepEqual(visited, [
              active.steps[1].id, active.steps[2].id, active.steps[3].id, active.steps[4].id, active.steps[0].id
            ]);
            step(-1);
            assert.equal(selectedUid, active.steps[4].id);
        """], cwd=SHOWCASE, check=True, timeout=15)

    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_three_star_motion(self):
        subprocess.run(["node", "scripts/check-sky-dynamics.cjs"],
                       cwd=SHOWCASE.parent, check=True, timeout=15)

    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_projected_body_clearance(self):
        subprocess.run(["node", "scripts/check-sky-projection.cjs"],
                       cwd=SHOWCASE.parent, check=True, timeout=25)

    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_hover_popovers_and_sky_hint_never_clip_at_1440_or_390(self):
        subprocess.run(["node", "-e", r"""
            const fs = require('node:fs');
            const assert = require('node:assert/strict');
            const skyCode = fs.readFileSync('sky.js', 'utf8').replace(/\r/g, '');
            const resumeCode = fs.readFileSync('resume.js', 'utf8').replace(/\r/g, '');
            const cosmosCode = fs.readFileSync('case-cosmos.js', 'utf8').replace(/\r/g, '');

            assert.ok(skyCode.includes('Scroll inside map to zoom · Drag to tilt 3D'));
            assert.ok(resumeCode.includes("image.addEventListener('load'"));

            const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
            const placeHintBody = skyCode.split('  function placeHint(pt) {')[1].split('\n  }\n')[0];
            for (const [width, height] of [[1040, 560], [358, 328]]) {
              const hint = { hidden: false, offsetWidth: 260, offsetHeight: 46, style: {} };
              const obstacles = [];
              const placeHint = new Function('hint', 'width', 'height', 'clamp', 'hintKeepOut',
                'return function placeHint(pt) {' + placeHintBody + '}'
              )(hint, width, height, clamp, () => obstacles);
              for (const pt of [[2, 4], [width - 2, 4], [2, height - 2], [width - 2, height - 2], [width / 2, 16]]) {
                placeHint({ x: pt[0], y: pt[1] });
                const l = parseFloat(hint.style.left), t = parseFloat(hint.style.top);
                assert.ok(l >= 8 && l + hint.offsetWidth <= width - 8, `sky-hint x clipped at ${width}x${height}: ${l}`);
                assert.ok(t >= 8 && t + hint.offsetHeight <= height - 8, `sky-hint y clipped at ${width}x${height}: ${t}`);
              }
              obstacles.push([0, height/2 - 80, width, height/2 - 10]);
              placeHint({ x: width/2, y: height/2 });
              assert.ok(parseFloat(hint.style.top) > height/2, 'prefer the free area below a label');
            }

            const posCardBody = resumeCode.split('  function positionCard(link) {')[1].split('\n  }\n')[0];
            for (const [vw, vh, sb] of [[1440, 900, 17], [390, 844, 0], [390, 844, 17]]) {
              const effW = vw - sb;
              const preview = {
                offsetWidth: Math.min(392, effW - 24),
                offsetHeight: 340,
                dataset: {},
                style: { setProperty() {} },
              };
              const doc = { documentElement: { clientWidth: effW, clientHeight: vh } };
              const posCard = new Function('preview', 'document', 'innerWidth', 'innerHeight',
                'return function positionCard(link) {' + posCardBody + '}'
              )(preview, doc, vw, vh);
              for (const rect of [
                { left: 4, right: 90, top: 8, bottom: 28, width: 86 },
                { left: effW - 40, right: effW - 4, top: vh - 26, bottom: vh - 4, width: 36 },
                { left: 20, right: 200, top: vh - 60, bottom: vh - 36, width: 180 },
              ]) {
                posCard({ getBoundingClientRect: () => rect });
                const l = parseFloat(preview.style.left), t = parseFloat(preview.style.top);
                assert.ok(l >= 12 && l + preview.offsetWidth <= effW - 12 + 0.5, `resume peek x clipped at ${vw}x${vh} (sb=${sb}): ${l}`);
                assert.ok(t >= 12 && t + preview.offsetHeight <= vh - 12 + 0.5, `resume peek y clipped at ${vw}x${vh} (sb=${sb}): ${t}`);
              }
            }

            const posCaseBody = cosmosCode.split('    function position(anchor) {')[1].split('\n    }\n')[0];
            for (const [vw, vh, sb] of [[1440, 900, 17], [390, 844, 0], [390, 844, 17]]) {
              const effW = vw - sb;
              const card = { offsetWidth: Math.min(368, effW - 24), offsetHeight: 310, dataset: {}, style: {} };
              const doc = { documentElement: { clientWidth: effW, clientHeight: vh } };
              const posCase = new Function('card', 'document', 'innerWidth', 'innerHeight',
                'return function position(anchor) {' + posCaseBody + '}'
              )(card, doc, vw, vh);
              for (const [wing, rect] of [
                ['.wing-prev', { left: 10, right: 210, top: 20, bottom: 52 }],
                ['.wing-next', { left: effW - 210, right: effW - 10, top: vh - 40, bottom: vh - 10 }],
                [null, { left: effW - 20, right: effW - 2, top: 6, bottom: 28 }],
              ]) {
                posCase({ closest: sel => sel === wing, getBoundingClientRect: () => rect });
                const l = parseFloat(card.style.left), t = parseFloat(card.style.top);
                assert.ok(l >= 12 && l + card.offsetWidth <= effW - 12 + 0.5, `case-peek x clipped at ${vw}x${vh} (sb=${sb}): ${l}`);
                assert.ok(t >= 12 && t + card.offsetHeight <= vh - 12 + 0.5, `case-peek y clipped at ${vw}x${vh} (sb=${sb}): ${t}`);
              }
            }
        """], cwd=SHOWCASE, check=True, timeout=15)
