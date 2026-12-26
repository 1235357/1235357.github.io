// Exercise the shipping projection functions without a canvas or a simulated browser.
// Run from the repository root with node scripts/check-sky-projection.cjs.
const fs = require('node:fs'), assert = require('node:assert/strict');
const script=fs.readFileSync('showcase/sky.js','utf8');
const universe=JSON.parse(fs.readFileSync('showcase/universe-graph.js','utf8').split(' = ')[1].replace(/;\s*$/,''));
const slice=(a,b)=>script.substring(script.indexOf(a),script.indexOf(b,script.indexOf(a)));
const fixture = [
  slice('  const PI =','  const reduced ='),
  slice('  const FOCAL =','  // Precompute Rough'),
  'const rawStars=universe.trinaryStars, noteNodes=[], orbitScale=null, selectedUid="sun",hoverUid=null;',
  slice('  const sunNode =','  function readPaperTokens'),
  slice('  const satNodes =','  // Map notes to'),
  'const byId=new Map([sunNode,...starNodes,...planetNodes].map(x=>[x.uid,x]));',
  slice('  const cam =','  let width ='),
  'let width=0,height=0,unit=0,lastTrinaryCenterIn,coreMode="trinary",time=0;',
  slice('  function orbit3D','  function starPillText'),
  slice('  function resolvePlanetLongitudes','  // Constellation lens'),
  slice('  function resolveEducationLongitudes','    // Calm outer-belt')+'}',
].join('\n');
const run=new Function('universe', fixture + `
  return function run(w,h,zoom,pitch,yaw,t) {
    width=w; height=h; time=t;
    Object.assign(cam,{zoom,pitch,yaw,panX:0,panY:0});
    updatePositions();
    return {planetNodes,starNodes,satNodes};
  }`)(universe);
function audit(positions){
 const counts=[0,0,0];let samples=0;
 for(const [w,h] of [[320,330],[620,420],[825,450],[1240,718]]){
 for(const z of [1,1.38,2.15]){
 for(const pitch of positions){
 for(let t=0;t<72;t+=1){
 const {planetNodes:p,starNodes:s,satNodes:m}=run(w,h,z,pitch,-.24+t*.167,t*.6);
 const gap=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)-a.r-b.r;
 assert.deepEqual([p.length,s.length,m.length],[6,3,14]);
 for(const n of [...p,...s,...m])assert.ok([n.x,n.y,n.r].every(Number.isFinite));
 if(p.some((a,i)=>p.slice(i+1).some(b=>gap(a,b)<0)))counts[0]++;
 if(p.some(a=>s.some(b=>gap(a,b)<0)))counts[1]++;
 if(m.some((a,i)=>p.concat(s,m.slice(i+1)).some(b=>gap(a,b)<0)))counts[2]++;
 samples++;
 }}}}
 assert.equal(samples, 5184);return counts;
}
// Across four viewport sizes, three zoom levels and 72 rotations,
 // count overlapping project pairs, project-star pairs and satellites.
assert.deepEqual(audit([.42,.55,.62,.72,.9,1.3]),[0,0,0]);

// Let the camera settle after every input. The first paint and later spring
// frames can change the pan target even after setZoom has reset it.
const createCamera = new Function('universe','reduced','w','h','canvas','inBtn','outBtn', [
  fixture,
  'width=w; height=h; cam.pitch=cam.targetPitch=getDefaultPitch();',
  'const activePointers=new Map(); let followUid=null;',
  'function schedule(){} function syncZoomControls(){} function dismissBadge(){} function pauseStoryTour(){}',
  slice('  function paint()', '    g.clearRect(') + '}',
  slice('  function hasSpringWork()', '  function shouldAnimate()'),
  slice('  function setZoom(', '  function setPaused('),
  slice("  canvas.addEventListener('keydown'", "  document.addEventListener('keydown'"),
  slice("  if (outBtn) outBtn.addEventListener", "  if (fitBtn) fitBtn.addEventListener"),
  'paint(); return {cam,planetNodes,sunNode,flyToNode,paint,stepCamera,hasSpringWork};'
].join('\n'));
for (const [w,h] of [[320,330],[1240,718]]) {
  for (const matches of [false,true]) for (const keyboard of [false,true]) {
    const handlers = {};
    const control = name => ({addEventListener(type, fn) { handlers[name]=fn; }});
    const view = createCamera(universe,{matches},w,h,control('key'),control('+'),control('-'));
    function settle() {
      for (let frame=0; view.hasSpringWork() && frame<300; ++frame) {
        view.stepCamera(1/60);
        view.paint();
      }
      assert.ok(!view.hasSpringWork(), 'camera failed to settle');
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
    }
  }
}
