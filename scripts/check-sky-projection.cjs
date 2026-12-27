// Exercise the shipping projection functions without a canvas or a simulated browser.
// Run from the repository root with node scripts/check-sky-projection.cjs.
const fs = require('node:fs'), assert = require('node:assert/strict');
globalThis.ProjectSkyDynamics = require('../showcase/sky-dynamics.js');
const script=fs.readFileSync('showcase/sky.js','utf8');
const universe=JSON.parse(fs.readFileSync('showcase/universe-graph.js','utf8').split(' = ')[1].replace(/;\s*$/,''));
const knowledgeNotes=JSON.parse(fs.readFileSync('showcase/sky-index.js','utf8').split(' = ')[1].replace(/;\s*$/,''));
const slice=(a,b)=>{
  const start=script.indexOf(a), end=script.indexOf(b,start);
  assert.ok(start>=0 && end>start, 'missing source markers: '+a+' / '+b);
  return script.slice(start,end);
};
const fixture = [
  slice('  const PI =','  const reduced ='),
  slice('  const FOCAL =','  // Precompute Rough'),
  'const notes='+JSON.stringify(knowledgeNotes.slice(0,universe.counts.notes).map(n=>({
    ...n, next:n.next.filter(i=>i>0 && i<=universe.counts.notes)
  })))+';',
  slice('  const partNames =','  const storylines ='),
  'const orbitScale=null; let selectedUid="sun",hoverUid=null,targets=[],labelsAt=[];',
  'const comet={uid:"comet",kind:"comet"};',
  slice('  const sunNode =','  function readPaperTokens'),
  slice('  const satNodes =','  // Build bidirectional conceptual edge lookup'),
  slice('  const cam =','  let width ='),
  'let width=0,height=0,unit=0,lastTrinaryCenterIn,coreMode="trinary",time=0;',
  slice('  function orbit3D','  function starPillText'),
  slice('  function resolvePlanetLongitudes','  // Constellation lens'),
  slice('  function cometTargetNum()', '  function getActiveStoryline()'),
  slice('  function locatorGeometry','  // Drawing primitives'),
  slice('  function hitTest(pt)', '  function hintKeepOut()'),
].join('\n');
const run=new Function('universe', fixture + `
  return function run(w,h,zoom,pitch,yaw,t,mode,selection='agent-continue') {
    selectedUid=selection;
    coreMode=mode;
    width=w; height=h; time=t;
    Object.assign(cam,{zoom,pitch,yaw,panX:0,panY:0});
    updatePositions();
    targets = visibleTargets();
    return {planetNodes,starNodes,satNodes,noteNodes,comet,hitTest,targets,resolveUid};
  }`)(universe);
// Old deployment bookmarks should select the one public Harness project.
{
 const view=run(320,330,1,.72,-.24,0,'trinary');
 const owner=view.planetNodes.find(p=>p.uid==='weflow-harness');
 assert.equal(view.resolveUid('grass'),owner.uid);
 assert.equal(view.hitTest(owner).uid,owner.uid);
 assert.ok(!view.satNodes.some(body=>body.uid==='grass'));
}
function audit(positions,mode){
 const counts=[0,0,0,0];let samples=0;
 for(const [w,h] of [[320,330],[620,420],[825,450],[1240,718]]){
 for(const z of [1,1.38,2.15]){
 for(const pitch of positions){
 for(let t=0;t<72;t+=1){
 const {planetNodes:p,starNodes:s,satNodes:m,comet,targets}=run(w,h,z,pitch,-.24+t*.167,t*.6,mode);
 const gap=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)-a.r-b.r;
 assert.deepEqual([p.length,s.length,m.length],[6,3,10]);
 for(const n of [...p,...s,...m])assert.ok([n.x,n.y,n.r].every(Number.isFinite));
 if(p.some((a,i)=>p.slice(i+1).some(b=>gap(a,b)<0)))counts[0]++;
 if(p.some(a=>s.some(b=>gap(a,b)<0)))counts[1]++;
 if(m.some((a,i)=>p.concat(s,m.slice(i+1)).some(b=>gap(a,b)<0)))counts[2]++;
 if(s.some((a,i)=>s.slice(i+1).some(b=>gap(a,b)<2)))counts[3]++;
 const drawn=[...s,...p,...m];
 for (let i=0;i<drawn.length;++i) {
   const a=drawn[i];
   for (let j=i+1;j<drawn.length;++j) {
     const b=drawn[j];
     assert.ok(Math.hypot(a.x-b.x,a.y-b.y)>=a.inkR+b.inkR, 'crowded ink: '+a.uid+' / '+b.uid);
   }
   if (comet.alpha>0) assert.ok(Math.hypot(a.x-comet.x,a.y-comet.y)>a.inkR+comet.r);
 }
 assert.equal(targets.includes(comet),comet.alpha>=.5);
 samples++;
 }}}}
 assert.equal(samples, 5184);return counts;
}
// Across four viewport sizes, three zoom levels and 72 rotations,
// count overlapping projects, project-star pairs, satellites and core glyphs.
for(const mode of ['trinary','figure8']) {
  assert.deepEqual(audit([.42,.55,.62,.72,.9,1.3],mode),[0,0,0,0],mode);
}
// A coarse sweep can pass even if a moon or education marker switches
// sides between neighbouring frames. Revisit the actual conjunctions at
// 60 frames per second, including a nearly edge-on view and minimum zoom.
let adjacentFrames=0, maxTravel=0;
for (const mode of ['trinary','figure8']) {
  for (const [w,h,z,pitch,yaw] of [
    [328,310,1,.9,-.24], [782,412,1,.72,-.24], [1240,718,1.38,.72,-.24], [320,330,.68,.42,2.74],
  ]) {
    for (const around of [7.285,15.72,18.8175,29.6225,30.5025,31.0825,32.2425,35.9325,38.84]) {
      let last;
      for (let i=-56;i<=56;++i) {
        const time=around+i*.15/60;
        const scene=run(w,h,z,pitch,yaw,time,mode);
        const bodies=[...scene.starNodes,...scene.planetNodes,...scene.satNodes];
        if (last) {
          ++adjacentFrames;
          for (let j=0;j<bodies.length;++j) {
            const a=bodies[j], d=Math.hypot(a.x-last[j][0],a.y-last[j][1]);
            maxTravel=Math.max(maxTravel,d);
            assert.ok(d<2,JSON.stringify({w,h,z,pitch,yaw,time,mode,body:a.uid,jump:d}));
          }
        }
        last=bodies.map(b=>[b.x,b.y]);
      }
    }
  }
}
console.log('Adjacent frame pairs',adjacentFrames,'max travel (px)',maxTravel);

// The shortcut crosses Qwen's disc. The same position used to open a
// different note. Away from the crossing the comet itself is still a target.
{
  const view=t=>run(782,412,1,.72,-.24,t,'trinary');
  const crossing=view(17.665);
  const qwen=crossing.planetNodes.find(p=>p.uid==='qwen-tool-call-controller');
  assert.ok(Math.hypot(qwen.x-crossing.comet.x,qwen.y-crossing.comet.y)<qwen.r);
  assert.equal(crossing.comet.alpha,0);
  assert.equal(crossing.hitTest(crossing.comet).uid,qwen.uid);
  const start=view(0);
  assert.ok(start.comet.alpha>=.5);
  assert.equal(start.hitTest(start.comet).uid,'comet');
  for (const [w,h] of [[320,330],[782,412]]) {
    const atRest=()=>{
      const scene=run(w,h,1,.72,-.24,0,'trinary');
      return [...scene.starNodes,...scene.planetNodes,...scene.satNodes].map(n=>[n.x,n.y]);
    };
    const initial=atRest();
    for (let n=1;n<=universe.counts.notes;++n) {
      const scene=run(w,h,1,.72,-.24,0,'trinary','note-'+n);
      const note=scene.noteNodes[n-1];
      assert.ok(!note.occluded && scene.targets.includes(note));
      for (const planet of scene.planetNodes) {
        assert.ok(Math.hypot(planet.x-note.x,planet.y-note.y)>planet.inkR+note.inkR);
        assert.equal(scene.hitTest(planet).uid,planet.uid);
      }
    }
    assert.deepEqual(atRest(),initial,'paused note changes left stale offsets on project markers');
  }
}
const locator = new Function('return (' + slice('  function locatorGeometry','  function updateLocator') + ')')();
for (const [w,h] of [[340,328],[900,500]]) {
  const a=locator(w,h,{zoom:1,panX:0,panY:0},[{x:w/2,y:h/2}]);
  assert.deepEqual(a.points,[[48,30]]);
  const b=locator(w,h,{zoom:2,panX:w/4,panY:-h/4},[{x:3*w/4,y:h/4}]);
  assert.deepEqual(a.points,b.points);
  assert.equal(a.frame[2]/2,b.frame[2]);
  assert.equal(a.frame[3]/2,b.frame[3]);
  assert.ok(b.frame[0]+b.frame[2]/2 < 48 && b.frame[1]+b.frame[3]/2 > 30);
}

// Let the camera settle after every input. The first paint and later spring
// frames can change the pan target even after setZoom has reset it.
const createCamera = new Function('universe','reduced','w','h','canvas','inBtn','outBtn', [
  fixture,
  'width=w; height=h; cam.pitch=cam.targetPitch=getDefaultPitch();',
  'const activePointers=new Map(); let followUid=null, paused=false, autoTour=false, rateIndex=0;',
  'const playBtn=null, inspector=null, badge3d=null, guide=null, g={setTransform(){}}, window={devicePixelRatio:1};',
  'const document={hidden:false}, screen={getBoundingClientRect(){return {width:w,height:h}}};',
  'let seen=true, raf=0, lastTs=0, clock=0, next=null, hasInteracted=true, opens=0;',
  'function requestAnimationFrame(fn){next=fn; return 1} function cancelAnimationFrame(){next=null}',
  'function syncZoomControls(){} function syncInspectorScrollFade(){} function dismissBadge(){} function pauseStoryTour(){}',
  'function clearHover(){hoverUid=null} function showSelection(){opens++}',
  'function selectNode(uid){selectedUid=uid; updateGuideComet(); flyToNode(byId.get(uid))}',
  slice('  function paint()', '    g.clearRect(') + '}',
  slice('  function hasSpringWork()', '  let lastZoomTarget;'),
  slice('  function setZoom(', '  function clearHover()'),
  slice('  function resize()', '  reduced.addEventListener('),
  slice('  function updateGuideComet()', '  function renderInspector('),
  slice('  function activateHit(', '  // Pointer gestures:'),
  slice("  canvas.addEventListener('keydown'", "  document.addEventListener('keydown'"),
  slice("  if (outBtn) outBtn.addEventListener", "  if (fitBtn) fitBtn.addEventListener"),
  // Use the production scheduler. A test that forces camera steps forever
  // misses a resize that paints once and never requests the next frame.
  `setPaused(true); resize();
   return {cam,planetNodes,sunNode,flyToNode,hasSpringWork,selectNode,cometTargetNum,
     viewport(x,y){w=x;h=y;resize()},
     state(){return {paused,time,selectedUid,opens}},
     drain(){
       for (let i=0;next && i<300;++i) {
         const callback=next; next=null;
         callback(clock+=1000/60);
       }
       if (next) throw Error('camera kept animating while paused');
     }
   };`
].join('\n'));
for (const [w,h] of [[320,330],[1240,718]]) {
  for (const matches of [false,true]) for (const keyboard of [false,true]) {
    const handlers = {};
    const attrs={};
    const control = name => ({addEventListener(type, fn) { handlers[name]=fn; },setAttribute(k,v) {attrs[k]=v;}});
    const view = createCamera(universe,{matches},w,h,control('key'),control('+'),control('-'));
    function settle() {
      view.drain();
      assert.ok(!view.hasSpringWork(), 'camera failed to settle');
      assert.equal(view.state().time,0);
      assert.equal(view.state().paused,true);
    }
    function zoom(key) {
      if (keyboard) handlers.key({key,preventDefault() {}});
      else handlers[key]();
      settle();
    }
    for (const planet of view.planetNodes) {
      const description = JSON.stringify({w,h,matches,keyboard,planet:planet.uid});
      view.flyToNode(planet);
      settle();
      // A second cycle checks that returning to 100% retains the selection.
      for (let cycle=0; cycle<2; ++cycle) {
        zoom('+');
        assert.ok(view.cam.zoom>1 && Math.hypot(view.cam.panX,view.cam.panY)>1, description);
        zoom('-');
        assert.deepEqual([view.cam.zoom,view.sunNode.x,view.sunNode.y],[1,w/2,h/2],description);
      }
      view.selectNode(planet.uid);
      view.flyToNode(planet,2.2);
      settle();
      for (const [x,y] of [[782,412],[902,536],[1240,718],[320,330],[w,h]]) {
        view.viewport(x,y);
        settle();
        assert.equal(view.state().selectedUid,planet.uid);
        assert.ok(Math.hypot(planet.x-x/2,planet.y-y/2)<.5, description+' lost focus at '+x+'x'+y);
      }
      handlers.key({key:'0',preventDefault() {}});
      settle();
    }
    // Keyboard access is independent of the comet's transient visibility.
    view.selectNode('agent-continue');
    for (const key of ['c','C']) {
      const target=view.cometTargetNum(), opens=view.state().opens;
      assert.equal(attrs['aria-keyshortcuts'],'C');
      assert.ok(attrs['aria-description'].includes('note '+target+','));
      handlers.key({key,ctrlKey:true,preventDefault(){throw Error('captured browser shortcut')}});
      handlers.key({key,repeat:true,preventDefault(){}});
      assert.equal(view.state().opens,opens);
      handlers.key({key,preventDefault(){}});
      settle();
      assert.equal(view.state().selectedUid,'note-'+target);
      assert.equal(view.state().opens,opens+1);
    }
  }
}
