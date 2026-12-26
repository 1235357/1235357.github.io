// Run with node scripts/check-sky-dynamics.cjs. Check the three stars in
// physical coordinates before the separate, legibility-first screen layout.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {create} = require('../showcase/sky-dynamics.js');
const masses = [.36, .34, .30];
const scene = create(masses);
const base = fs.readFileSync(require.resolve('../showcase/sky.js'), 'utf8');
const rate = Number(base.match(/const CLOCK_RATE = ([.\d]+)/)[1]);
const rates = base.match(/const RATES = \[([^\]]+)\]/)[1].split(',').map(Number);
const maxAbs = a => Math.max(...a.map(Math.abs));
const sub = (a,b) => Array.from(a,(v,k) => v-b[k]);
const dist = (s,i,j) => Math.hypot(...[0,1,2].map(k => s[i+k]-s[j+k]));
function invariants(b,m,g) {
  const center=[0,0,0,0,0,0], angular=[0,0,0];
  let energy=0;
  for (let i=0;i<3;++i) {
    const n=i*6;
    for (let k=0;k<6;++k) center[k]+=m[i]*b[n+k];
    for (let k=0;k<3;++k) {
      const a=n+(k+1)%3,c=n+(k+2)%3;
      angular[k]+=m[i]*(b[a]*b[c+3]-b[c]*b[a+3]);
      energy+=m[i]*b[n+k+3]**2/2;
    }
    for (let j=i+1;j<3;++j) energy-=g*m[i]*m[j]/dist(b,n,j*6);
  }
  return {energy,center,angular};
}
function acceleration(b,i,axis,m,g) {
  let a=0;
  for (let j=0;j<3;++j) {
    if(i!==j) a+=g*m[j]*(b[j*6+axis]-b[i*6+axis])/dist(b,i*6,j*6)**3;
  }
  return a;
}
assert.equal(scene.innerPeriod/rate,32);
assert.deepEqual(rates.map(scale=>scene.innerPeriod/(rate*scale)).sort((a,b)=>a-b),[16,32,64]);
assert.ok(scene.outerPeriod/rate>230 && scene.outerPeriod/rate<250);
for(const mode of ['trinary','figure8']) {
  const eight=mode==='figure8';
  const dt=eight ? scene.eightPeriod/4096 : scene.innerPeriod/384;
  const m=eight ? [1,1,1] : masses, g=eight ? 1 : scene.gravity;
  const at=t=>scene.sample(t,mode);
  const home=at(0), ref=invariants(home,m,g);
  const maxima=[0,0,0,0,0];
  let span=[Infinity,0];
  // Cover many revolutions and cache wraparounds. Check at integration nodes,
  // then check interpolation separately from the numerical solver.
  const count=eight ? 8192 : 98304;
  for(let n=13;n<count;n+=29) {
    const t=n*dt,b=at(t),pre=at(t-dt),post=at(t+dt);
    const {energy,center,angular}=invariants(b,m,g);
    const sep=dist(b,0,6);
    span=[Math.min(sep,span[0]),Math.max(sep,span[1])];
    maxima[0]=Math.max(maxima[0],maxAbs(center));
    maxima[1]=Math.max(maxima[1],Math.abs(energy/ref.energy-1));
    maxima[2]=Math.max(maxima[2],maxAbs(sub(angular,ref.angular)));
    for (let i=0;i<3;++i) for (let k=0;k<3;++k) {
      const q=i*6+k;
      const v=(post[q]-pre[q])/(2*dt);
      const a=(post[q+3]-pre[q+3])/(2*dt);
      maxima[3]=Math.max(maxima[3],Math.abs(v-b[q+3]));
      maxima[4]=Math.max(maxima[4],Math.abs(a-acceleration(b,i,k,m,g)));
    }
    const half=at(t+dt*.5);
    assert.ok(maxAbs(sub(half,b.map((v,k)=>(v+post[k])/2)))<1e-10);
  }
  console.log(mode,'maximum errors [center and momentum, relative energy, angular momentum, velocity, acceleration]',maxima);
  assert.ok(span[1]>span[0]*1.15,'the close pair must not rotate as a rigid disc');
  const limits=eight ? [1e-11,1e-6,1e-6,3e-5,1e-4] : [1e-10,1e-6,1e-8,2e-5,4e-5];
  maxima.forEach((v,k)=>assert.ok(v<limits[k],mode+' invariant '+k+' = '+v));
  if (eight) {
    for (let shift of [1,2,3]) {
      const rot=at(scene.eightPeriod*shift/3);
      const expected=home.map((_,k)=>home[(k+18-6*shift)%18]);
      assert.ok(maxAbs(sub(rot,expected)) < 3e-6,'one orbit shared by three stars');
    }
    assert.ok(maxAbs(sub(at(-dt),at(scene.eightPeriod-dt))) < 1e-11);
    assert.ok(maxAbs(sub(at(-1e-6),at(1e-6))) < 1e-5);
  } else {
    // A backwards seek after cache eviction must reproduce the initial state.
    assert.ok(maxAbs(sub(at(0),home)) < 1e-12);
    const fine=create(masses),coarse=create(masses);
    for(let i=0;i<240;i++) fine.sample(i*rate/60,mode);
    assert.deepEqual(fine.sample(4*rate,mode),coarse.sample(4*rate,mode));
  }
}
