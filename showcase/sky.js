// Orthographic view. A single clock drives spin, revolution and the comet.
(() => {
  'use strict';
  const notes = window.knowledgeNotes;
  const host = document.querySelector('.system-slot');
  if (!host || !notes?.length) return;
  const $ = s => document.querySelector(s);
  const system = $('.system'), dialog = $('#sky'), menu = $('#sky select');
  const screen = $('.sky-window'), canvas = $('.sky-window canvas');
  const g = canvas.getContext('2d');
  if (!g || !dialog.showModal) return;
  const clockRate = .16; // 80 s for the inner orbit, ~8 min for the outer orbit.
  // Precompute pencil strokes at a fixed size so the lines remain still as the camera moves.
  const pencil = window.rough?.canvas(canvas);
  const marks = new Map();
  function sketch(key,scale,draw) {
    if (!pencil) return;
    if (!marks.has(key)) marks.set(key,draw(pencil.generator));
    g.save();
    g.scale(scale,scale);
    pencil.draw(marks.get(key));
    g.restore();
  }
  const controls = $('.sky-tools'), play = $('.motion'), expand = $('.expand');
  const reset = $('.fit'), hint = $('.sky-hint'), detail = $('.sky-details');
  const links = [...document.querySelectorAll('a[data-pick]')];
  const panels = links.map(a => document.getElementById(a.dataset.pick));
  const book = new URL('.', panels[0].querySelector('.links a:last-child').href);
  const pi = Math.PI, turn = 2*pi, sin = Math.sin, cos = Math.cos;
  const limit = (x,a,b) => Math.max(a,Math.min(b,x));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const partNames = [...new Set(notes.map(x=>x.part))];
  const colors = ['#2445a5','#a24627','#22625a','#895619'];
  const labelInk = ['#1d377e','#85351b','#174f49','#744303'];
  const tones = ['#a4bdff','#f8ac86','#93cec6','#f4cb77'];
  const ink = '#1d2b51';
  const chapterColors = ['#68818f','#b76643','#3151a5','#6d709b','#b88732','#377e79'];
  const worlds = links.map((a,i)=>({
    id:i, a:[.296,.49,.785,.976][i], phase:[-2.57,-1.11,.97,2.93][i],
    radius:[.082,.08,.096,.077][i], angle:[.34,-.45,-.37,.27][i],
    name:a.querySelector('b').textContent,
    note:notes.findIndex(n=>panels[i].querySelector('.links a:last-child').href.endsWith(n.url))
  }));
  const rocks = notes.map((note,i)=>({
    id:i+4, part:partNames.indexOf(note.part), a:.638+.031*sin(i*2.39),
    phase:turn*(i/notes.length)-1.49, size:.013+.009*(.5+.5*cos(i*4.67))
  }));
  const inverse = notes.map(()=>[]);
  notes.forEach((n,i)=>n.next.forEach(k=>inverse[k-1].push(i)));
  const current = ()=>Math.max(0,links.findIndex(a=>a.hasAttribute('aria-current')));
  let selected=current(), width=0,height=0, unit=0,zoom=1,dx=0,dy=0;
  let time=0,frame=0,last=0,seen=false,paused=reduced.matches,hover=null;
  let targets=[],comet,activePointers=new Map(),previous,dragged=false,labelsAt=[];
  let returnURL='',follow=false;
  const tilt=-.235, aspect=.682;
  function project(r,p) {
    const x=r*cos(p), y=r*aspect*sin(p);
    return {x:width/2+dx+unit*(x*cos(tilt)-y*sin(tilt)),
            y:height/2+dy+unit*(x*sin(tilt)+y*cos(tilt))};
  }
  function path(points,color,weight=1,fill=false) {
    g.beginPath();
    points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
    if(fill){g.closePath();g.fillStyle=color;g.fill();}
    else {g.lineWidth=weight;g.strokeStyle=color;g.stroke();}
  }
  function dot(x,y,r,color,stroke=0) {
    g.beginPath();g.arc(x,y,r,0,turn);
    if(stroke){g.strokeStyle=color;g.lineWidth=stroke;g.stroke();}
    else {g.fillStyle=color;g.fill();}
  }
  function ellipse(rx,ry,start,end,color,weight=1){
    g.beginPath();g.ellipse(0,0,rx,ry,0,start,end);
    g.strokeStyle=color;g.lineWidth=weight;g.stroke();
  }
  function track(world) {
    const active=selected===world.id;
    const c=active ? colors[world.id] : '#52638b';
    const a=world.a*unit;
    g.save();g.translate(width/2+dx,height/2+dy);g.rotate(tilt);
    g.globalAlpha=active?.87:.59;
    if (pencil) {
      sketch('path'+world.id+active,unit/320,pen=>pen.ellipse(0,0,640*world.a,640*world.a*aspect,{
        seed:133+world.id,stroke:c,strokeWidth:active?1.8:1.12,roughness:1.05,curveFitting:1,curveStepCount:32
      }));
    } else ellipse(a,a*aspect,0,turn,c,active?1.35:.95);
    const p=world.p+1.52;
    g.translate(a*cos(p),a*aspect*sin(p));
    g.rotate(Math.atan2(aspect*cos(p),-sin(p)));
    path([[-6,-4],[3,0],[-6,4]],c,1.9);
    g.restore();
  }
  function sun() {
    const r=.101*unit;
    g.save();g.translate(width/2+dx,height/2+dy);
    g.rotate(time*.34);
    for(let k=0;k<22;k++){
      g.rotate(turn/22);
      path([[r*1.12,0],[r*(k%2?1.32:1.55),0]],'#e3970b',Math.max(1,r*.075));
    }
    dot(0,0,r,'#ffe284');dot(0,0,r,'#b86b05',1.3);
    g.save();g.clip();
    for(let n=-7;n<=7;n++)path([[-r,n*r*.2-r*.45],[r,n*r*.2+r*.45]],'#ffe794',r*.072);
    g.restore();
    sketch('sun',r/50,pen=>pen.circle(0,0,100,{seed:521,stroke:'#a83d04',strokeWidth:2.2,
      fill:'#ef800b',fillWeight:2.6,hachureGap:8,roughness:1.4}));
    dot(-r*.26,r*.36,r*.15,'#ed9225');dot(-r*.49,r*.13,r*.069,'#e9752b');
    g.restore();
  }
  function globe(w) {
    const {x,y,r,id}=w;
    g.save();g.translate(x,y);g.rotate(w.angle);
    if(selected===id||hover===id) {
      dot(0,0,r+4,'#ffffff');
      dot(0,0,r+5,colors[id],1.6);
    }
    if(id===2) ellipse(1.56*r,.43*r,pi,turn,'#225951',r*.16);
    dot(0,0,r,tones[id]);g.save();g.clip();
    // Rotate marks on a sphere, clipping the far hemisphere. The light stays sun-facing.
    for(let band=-2;band<=2;band++){
      const lat=band*.34,span=r*Math.sqrt(1-lat*lat);
      g.beginPath();g.moveTo(-span,lat*r);g.quadraticCurveTo(0,(lat+.21)*r,span,lat*r);
      g.lineWidth=r*(id===2?.15:.062);g.strokeStyle='#ffffff8c';g.stroke();
    }
    const spin=time*(.81+.11*id)+id;
    for(let i=0;i<7;i++){
      const u=spin+i*turn/7, lat=sin(i*5.18)*.62;
      if(cos(u)<=0) continue;
      g.beginPath();
      g.ellipse(sin(u)*r*Math.sqrt(1-lat*lat),r*(lat+.06),r*.205*cos(u),r*.136,.1,0,turn);
      g.fillStyle=i%2?'#ffffffcc':colors[id];g.fill();
    }
    g.rotate(Math.atan2(height/2+dy-y,width/2+dx-x)-w.angle);
    // Ink the shaded side with short parallel strokes.
    for(let n=-6;n<=6;n++){
      const y=n*r/6;
      path([[-r,y],[-.42*r-.26*y,y-.21*r]],colors[id],r*.057);
    }
    g.restore();
    if(pencil) sketch('globe'+id,r/40,pen=>pen.circle(0,0,80,{
      seed:639+id,stroke:ink,strokeWidth:2.6,roughness:1.15,fill:colors[id]+'6a',
      fillWeight:1.4,hachureAngle:32+id*23,hachureGap:8
    }));
    else dot(0,0,r,colors[id],1.3);
    if(id===2){ellipse(1.56*r,.43*r,0,pi,'#225951',r*.18);ellipse(1.56*r,.43*r,0,pi,'#acded1',r*.082);}
    if(id===3){
      const m=spin*1.4;
      dot(1.5*r*cos(m),1.5*r*sin(m),.21*r,'#735407');
    }
    g.restore();
  }
  function asteroid(b) {
    const {x,y,r,id,part}=b;
    if(x<-18||y<-18||x>width+18||y>height+18)return;
    const color=chapterColors[part];
    g.save();g.translate(x,y);g.rotate(id+time*.37);
    if(selected===id || hover===id) {dot(0,0,r+5,'white');dot(0,0,r+5,color,1.7);}
    g.beginPath();
    for(let i=0;i<7;i++){
      const a=i*turn/7,v=r*(1+.23*cos(i*7.6+id));
      g.lineTo(cos(a)*v,sin(a)*v*.83);
    }
    g.closePath();g.fillStyle=color;g.fill();g.lineWidth=.9;g.strokeStyle=ink;g.stroke();
    dot(-.21*r,-.15*r,.27*r,'#ffffffad');
    g.restore();
    if(selected===id || (zoom>=1.6&&unit>=480)){
      if(selected===id){dot(x,y,10,'white');dot(x,y,11,ink,1.3);}
      label(String(id-3),x,selected===id?y:y+r+10,color,selected===id?12:10);
    }
  }
  function drawComet() {
    // Eccentric anomaly gives a quicker passage near the Sun.
    const e=.66,M=2.4+time*turn/32;
    let E=M;
    for(let k=0;k<5;k++) E-=(E-e*sin(E)-M)/(1-e*cos(E));
    const a=.57*unit, u=(cos(E)-e)*a, v=sin(E)*Math.sqrt(1-e*e)*a;
    const x=width/2+dx-u*.84+v*.54, y=height/2+dy+u*.54+v*.84;
    const angle=Math.atan2(y-height/2-dy,x-width/2-dx);
    const r=Math.max(4,.03*unit);
    comet={id:-1,x,y,r};
    g.save();g.translate(x,y);g.rotate(angle);
    for(let i=-1;i<=1;i++){
      const c=i?'#62b1d0':'#057aa0';
      const end=i<0?6:i>0?7:8;
      if(pencil) sketch('tail'+i,r/12,pen=>pen.curve([[0,4*i],[32,9*i],[end*12,12*(2*i+1)]],
        {stroke:c,strokeWidth:i?2.6:4,seed:512+i,roughness:1.2}));
      else path([[0,4*i],[end*r,r*(2*i+1)]],c,1.5);
    }
    dot(0,0,r,'#087ba2');dot(-.2*r,-.17*r,.52*r,'#d5ffff');g.restore();
  }
  function label(text,x,y,color,size) {
    g.font='590 '+size+'px "Atkinson Hyperlegible Next",sans-serif';g.textAlign='center';g.textBaseline='middle';
    g.strokeStyle='#fbf8ef';g.lineWidth=4;g.strokeText(text,x,y);g.fillStyle=color;g.fillText(text,x,y);
  }
  function labels(){
    labelsAt=[];
    const size=limit(width*.029,13,17);
    g.font='590 '+size+'px "Atkinson Hyperlegible Next",sans-serif';
    const boxes=[...worlds,comet,{x:width/2+dx,y:height/2+dy,r:unit*.135}].map(({x,y,r})=>[x-r-3,y-r-3,x+r+3,y+r+3]);
    for(const w of [...worlds].sort((a,b)=>Number(b.id===selected)-Number(a.id===selected))){
      if(w.x<0||w.x>width||w.y<0||w.y>height) continue;
      const half=g.measureText(w.name).width/2+4;
      const r=w.r+(w.id===2?21:16);
      const d=w.y<height/2?-1:1;
      const high=Math.max(9,size*.66);
      const clear=(x,y)=>x>=half&&x<=width-half&&y>=high&&y<=height-high&&
        !boxes.some(b=>x+half>b[0]&&x-half<b[2]&&y+high>b[1]&&y-high<b[3]);
      let point;
      for(const [ix,iy] of [[0,d],[0,-d],[1,0],[-1,0],[.7,d],[-.7,d],[.7,-d],[-.7,-d]]) {
        const x=limit(w.x+ix*(r+half),half+1,width-half-1), y=w.y+r*iy;
        if(clear(x,y)){point={x,y};break;}
      }
      // In a crowded phone view, the nearest gap touches an edge of another label
      // or body. Try those edges before hiding a name, then draw a leader.
      if(!point&&zoom===1){
        const xs=[w.x,half+1,width-half-1], ys=[w.y,high+1,height-high-1];
        for(const [l,t,r,b] of boxes){xs.push(l-half-1,r+half+1);ys.push(t-high-1,b+high+1);}
        let best=Infinity;
        for(const x of xs)for(const y of ys){
          const score=(x-w.x)**2+(y-w.y)**2;
          if(score<best&&clear(x,y)){point={x,y};best=score;}
        }
        if(point){
          const left=limit(w.x,point.x-half,point.x+half), top=limit(w.y,point.y-high,point.y+high);
          const angle=Math.atan2(top-w.y,left-w.x);
          path([[w.x+w.r*cos(angle),w.y+w.r*sin(angle)],[left,top]],labelInk[w.id],.85);
        }
      }
      if(!point)continue;
      const {x,y}=point;
      g.fillStyle='#fbf8ef';
      g.fillRect(x-half,y-high,half*2,high*2);
      label(w.name,x,y,labelInk[w.id],size);
      labelsAt.push({x,y,half,id:w.id});
      boxes.push([x-half,y-high,x+half,y+high]);
    }
  }
  function paint(){
    if(!width||!height)return;
    unit=Math.min(width*.444,height*.595)*zoom;
    if(follow&&zoom>1){
      const item=selected<4?worlds[selected]:rocks[selected-4];
      const pos=project(item.a,item.phase+time*.079/((selected<4?item.a:.638)**1.5));
      dx+=width/2-pos.x;dy+=height/2-pos.y;clampPan();
    }
    g.clearRect(0,0,width,height);
    g.lineJoin='round';g.lineCap='round';
    // A few hand-inked guide stars frame the map without a grid.
    for(let i=0;i<53;i++){
      const x=width*((i*.618+.123)%1)+dx*.09, y=height*((i*.413+.08)%1)+dy*.09;
      if(i%6) dot(x,y,i%3?.86:1.35,'#53689c98');
      else {
        const r=width<450?4:i%4?7:5;
        path([[x,y-r],[x+1,y-1],[x+r*.72,y],[x+1,y+1],[x,y+r],[x-1,y+1],[x-r*.72,y],[x-1,y-1]],i%4?'#29468f':'#bb662c',1,true);
      }
    }
    for(const w of worlds){
      w.p=w.phase+time*.079/(w.a**1.5);
      Object.assign(w,project(w.a,w.p),{r:unit*w.radius});track(w);
    }
    for(const b of rocks) Object.assign(b,project(b.a,b.phase+time*.079/(.638**1.5)),{r:unit*b.size});
    if(selected>=4){
      const src=rocks[selected-4], n=notes[selected-4];
      for(const [list,color] of [[inverse[selected-4],'#c65721'],[n.next.map(v=>v-1),'#385ccf']]){
        for(const i of list){
          const dest=rocks[i];
          g.beginPath();g.moveTo(src.x,src.y);
          const midX=(src.x+dest.x)*.5,midY=(src.y+dest.y)*.5;
          const bend=color==='#c65721'?.48:.18;
          g.quadraticCurveTo(midX+(width/2+dx-midX)*bend,midY+(height/2+dy-midY)*bend,dest.x,dest.y);
          g.strokeStyle=color;g.lineWidth=1.45;g.stroke();
          dot(dest.x,dest.y,dest.r+2.7,color,1);
        }
      }
    }
    rocks.forEach(asteroid);sun();drawComet();worlds.forEach(globe);labels();
    targets=[...worlds,comet,...rocks];
  }
  function clampPan(){
    const h=width*(zoom-1)/2,v=height*(zoom-1)/2;
    dx=limit(dx,-h,h);dy=limit(dy,-v,v);
  }
  function resize(){
    const rect=screen.getBoundingClientRect();
    width=rect.width;height=rect.height;
    const ratio=Math.min(2,window.devicePixelRatio||1);
    canvas.width=Math.round(width*ratio);canvas.height=Math.round(height*ratio);
    g.setTransform(ratio,0,0,ratio,0,0);
    clampPan();paint();
  }
  function moving(){
    return seen&&!paused&&!document.hidden&&hover===null&&!activePointers.size;
  }
  function tick(now){
    frame=0;
    if(!moving())return;
    if(last && now-last<1000/32){frame=requestAnimationFrame(tick);return;}
    time+=last?clockRate*Math.min((now-last)/1000,.1):0;last=now;
    paint();frame=requestAnimationFrame(tick);
  }
  function schedule(){
    if(!moving()){cancelAnimationFrame(frame);frame=0;last=0;}
    else if(!frame)frame=requestAnimationFrame(tick);
  }
  function playback(value){
    paused=value;play.textContent=paused?'Play':'Pause';
    schedule();
  }
  function clearHover(){
    hover=null;hint.hidden=true;canvas.style.cursor='';schedule();
  }
  function magnify(target,x=width/2,y=height/2){
    clearHover();
    follow=arguments.length===1 && target>1 && dialog.open;
    const k=limit(target,1,5)/zoom;
    dx=(dx+width/2-x)*k+x-width/2;
    dy=(dy+height/2-y)*k+y-height/2;
    zoom*=k;clampPan();
    reset.textContent=Math.round(zoom*100)+'%';
    canvas.classList.toggle('magnified',zoom>1);
    $('.out').disabled=zoom<=1;$('.in').disabled=zoom>=5;
    paint();
  }
  function el(parent,tag,label,cls){
    const node=document.createElement(tag);
    node.textContent=label;
    if(cls)node.className=cls;
    parent.append(node);return node;
  }
  function option(group,name,id){
    el(group,'option',name).value=String(id);
  }
  const group=el(menu,'optgroup','');group.label='Selected work';
  worlds.forEach(w=>option(group,w.name,w.id));
  partNames.forEach(part=>{
    const group=el(menu,'optgroup','');group.label=part;
    notes.forEach((note,i)=>{if(note.part===part)option(group,String(i+1).padStart(2,'0')+' · '+note.title,i+4);});
  });
  function cometTarget() {
    const index=selected>=4?selected-4:worlds[selected].note;
    return notes[index].next[0];
  }
  function choose(id){
    selected=id;menu.value=String(id);detail.replaceChildren();
    history.replaceState(null,'',id>=4?'#sky-'+(id-3):'#sky-'+links[id].dataset.pick);
    const isNote=id>=4,index=isNote?id-4:worlds[id].note;
    const item=notes[index],p=panels[id];
    const number=String(index+1).padStart(2,'0');
    $('.sky-guide span:last-child').textContent='Comet shortcut → Note '+String(cometTarget()).padStart(2,'0');
    el(detail,'small',isNote?String(index+1).padStart(2,'0')+' / '+item.part:links[id].querySelector('small').textContent);
    el(detail,'h3',isNote?item.title:worlds[id].name);
    el(detail,'p',isNote?item.intro:p.querySelector('.built').textContent);
    if(!isNote){
      const a=el(detail,'a','View demo →','go');
      a.href='#'+p.id;a.onclick=e=>{e.preventDefault();demo(id);};
    }
    const chapter=el(detail,'a','Read note ↗',isNote?'go':'');
    chapter.href=new URL(item.url,book);
    function related(title,ids,cls='',badge=''){
      if(!ids.length)return;
      el(detail,'h4',title,cls);
      for(const i of ids){
        const b=el(detail,'button','');
        b.type='button';
        el(b,'span',String(i+1).padStart(2,'0')+' · '+notes[i].title);
        if(badge){
          const tag=el(b,'span',badge,'sky-rel');
          tag.setAttribute('aria-label','Links both ways');
          tag.title='Links both ways';
        }
        b.onclick=()=>{choose(i+4);menu.focus({preventScroll:true});};
      }
    }
    if(!isNote)related('Project note',[index]);
    else {
      const work=worlds.find(w=>w.note===index);
      if(work)el(detail,'button','View '+work.name+' →').onclick=()=>demo(work.id);
    }
    const incomingAll=inverse[index], outgoingAll=item.next.map(x=>x-1);
    const outSet=new Set(outgoingAll), inSet=new Set(incomingAll);
    const mutual=outgoingAll.filter(i=>inSet.has(i));
    const incomingOnly=incomingAll.filter(i=>!outSet.has(i));
    const outgoingOnly=outgoingAll.filter(i=>!inSet.has(i));
    related('Mutual links with note '+number,mutual,'mutual','↔');
    related('Links to note '+number,incomingOnly,'incoming');
    related('Links from note '+number,outgoingOnly,'outgoing');
    for(const [i,a] of links.entries()){
      if(i===id)a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    }
    $('.sky-aside').scrollTop=0;
    follow=zoom>1;
    paint();
  }
  function demo(id){
    if(dialog.open){returnURL='#'+panels[id].id;dialog.close();}
    links[id].click();
  }
  function openSky(id){
    clearHover();
    if(!dialog.open) {
      returnURL=location.hash.startsWith('#sky')?'':location.hash;
      $('.sky-wide').append(system);
      expand.textContent='Close ×';
      dialog.showModal();
      expand.focus({preventScroll:true});
      resize();
    }
    choose(id);
  }
  function restore(){
    host.append(system);expand.textContent='Expand ↗';
    history.replaceState(null,'',location.pathname+location.search+returnURL);
    const requested=panels.some(p=>'#'+p.id===returnURL);
    selectProject(requested);selected=current();clearHover();magnify(1);resize();
    if(!requested)expand.focus({preventScroll:true});
  }
  dialog.addEventListener('close',restore);
  if (!('closedBy' in HTMLDialogElement.prototype)) {
    dialog.addEventListener('click', e => {
      if (e.target !== dialog || e.detail === 0) return;
      const r = dialog.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) {
        dialog.close();
      }
    });
  }
  expand.onclick=()=>dialog.open?dialog.close():openSky(current());
  menu.onchange=()=>choose(Number(menu.value));
  play.onclick=()=>playback(!paused);
  reset.onclick=()=>magnify(1);
  $('.out').onclick=()=>magnify(zoom/1.4);
  $('.in').onclick=()=>magnify(zoom*1.4);
  const sync=()=>{
    const route=location.hash.match(/^#sky(?:-([\w-]+))?$/);
    if(route){
      const n=Number(route[1]);
      const id=links.findIndex(a=>a.dataset.pick===route[1]);
      openSky(Number.isInteger(n)&&n>=1&&n<=notes.length?n+3:id<0?current():id);
    } else if(dialog.open){returnURL=location.hash;dialog.close();}
    else {selected=current();paint();}
  };
  new MutationObserver(()=>{if(!dialog.open){selected=current();paint();}}).observe(document.querySelector('.orbit'),{
    attributes:true,attributeFilter:['aria-current'],subtree:true
  });
  window.addEventListener('hashchange',sync);
  function point(e){
    const r=canvas.getBoundingClientRect();
    return {x:e.clientX-r.left,y:e.clientY-r.top};
  }
  function hit(p){
    let best,dist=Infinity;
    for(const target of targets){
      const d=Math.hypot(p.x-target.x,p.y-target.y);
      const radius=Math.max(target.r+4,target.id<4?15:dialog.open?11:7);
      if(d<radius&&d/radius<dist){best=target;dist=d/radius;}
    }
    if(best && best.id<4)return best;
    const label=labelsAt.find(t=>Math.abs(t.x-p.x)<=t.half&&Math.abs(t.y-p.y)<10);
    return label?worlds[label.id]:best;
  }
  function hoverAt(p){
    const body=hit(p);
    if(!body){if(hover!==null){clearHover();paint();}return;}
    const id=body.id;
    if(hover===id)return;
    hover=id;canvas.style.cursor='pointer';
    hint.textContent=id===-1?'Comet → '+cometTarget()+' · '+notes[cometTarget()-1].title:id<4?worlds[id].name+' →':(id-3)+' · '+notes[id-4].title;
    hint.hidden=false;
    hint.style.left=limit(p.x-hint.offsetWidth/2,4,width-hint.offsetWidth-4)+'px';
    hint.style.top=(p.y>hint.offsetHeight+30?p.y-hint.offsetHeight-23:p.y+20)+'px';
    schedule();paint();
  }
  function activate(target){
    if(!target)return;
    const id=target.id;clearHover();
    if(id===-1){
      openSky(cometTarget()+3);
    } else if(id<4&&!dialog.open)demo(id);
    else openSky(id);
  }
  function gesture(){
    const [a,b]=activePointers.values();
    if(!b)return a;
    return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)};
  }
  canvas.addEventListener('pointerdown',e=>{
    if(e.button!==0)return;
    activePointers.set(e.pointerId,point(e));
    canvas.setPointerCapture(e.pointerId);
    previous=gesture();dragged=activePointers.size>1;
    clearHover();
  });
  canvas.addEventListener('pointermove',e=>{
    const p=point(e);
    if(!activePointers.has(e.pointerId)){
      if(e.pointerType==='mouse'&&!activePointers.size)hoverAt(p);
      return;
    }
    activePointers.set(e.pointerId,p);
    const now=gesture();
    if(!dragged&&Math.hypot(now.x-previous.x,now.y-previous.y)<4)return;
    dragged=true;follow=false;
    if(now.d&&previous.d)magnify(zoom*now.d/previous.d,previous.x,previous.y);
    dx+=now.x-previous.x;dy+=now.y-previous.y;
    clampPan();previous=now;paint();
  });
  function release(e){
    if(!activePointers.delete(e.pointerId))return;
    if(!dragged&&e.type==='pointerup')activate(hit(point(e)));
    previous=gesture();schedule();
  }
  for(const name of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(name,release);
  canvas.addEventListener('pointerleave',clearHover);
  canvas.addEventListener('wheel',e=>{
    if(!dialog.open&&zoom===1&&!e.ctrlKey&&!e.metaKey)return;
    const p=point(e);e.preventDefault();
    magnify(zoom*Math.exp(-limit(e.deltaY*(e.deltaMode?16:1),-100,100)*.0037),p.x,p.y);
  },{passive:false});
  canvas.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey)return;
    if(e.key.startsWith('Arrow'))follow=false;
    switch(e.key){
      case '+':case '=':magnify(zoom*1.4);break;
      case '-':magnify(zoom/1.4);break;
      case '0':magnify(1);break;
      case ' ':playback(!paused);break;
      case 'ArrowLeft':dx+=42;break;
      case 'ArrowRight':dx-=42;break;
      case 'ArrowUp':dy+=42;break;
      case 'ArrowDown':dy-=42;break;
      default:return;
    }
    e.preventDefault();clampPan();paint();
  });
  reduced.addEventListener('change',e=>{if(e.matches)playback(true);});
  document.addEventListener('visibilitychange',schedule);
  new IntersectionObserver(events=>{seen=events.at(-1).isIntersecting;schedule();}).observe(canvas);
  new ResizeObserver(resize).observe(screen);
  system.classList.add('charted');controls.hidden=screen.hidden=false;
  document.fonts.ready.then(paint);
  resize();magnify(1);playback(paused);sync();
})();
