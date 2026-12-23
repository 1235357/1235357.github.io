// Inline Paper-Craft 3D Knowledge Observatory.
// True 3D orbital projection with depth-sorted painter's order, spring camera inertia,
// Rough.js hand-inked globes, 3D curved Obsidian link arcs, and docked Node Inspector.
(() => {
  'use strict';

  const notes = window.knowledgeNotes;
  const universe = window.knowledgeUniverse;
  const observatory = document.getElementById('sky');
  if (!observatory || !notes?.length || !universe?.planets?.length) return;

  const q = (sel, root = observatory) => root.querySelector(sel);
  const qa = (sel, root = observatory) => [...root.querySelectorAll(sel)];

  const system = q('.system') || document.querySelector('.system');
  const screen = q('.sky-window');
  const canvas = screen && screen.querySelector('canvas');
  const g = canvas && canvas.getContext('2d');
  if (!system || !screen || !canvas || !g) return;

  const controls = q('.sky-tools');
  const playBtn = q('.motion');
  const outBtn = q('.out');
  const fitBtn = q('.fit');
  const inBtn = q('.in');
  const tiltBtn = q('.tilt-reset');
  const theaterBtn = q('.theater');
  const lensBtns = qa('.sky-lenses [data-lens]');
  const hint = q('.sky-hint');
  const badge3d = q('.sky-3d-badge');
  const menu = q('select.sky-jump') || q('select');
  const detail = q('.sky-details');
  const guide = q('.sky-guide');
  const inspector = q('.sky-inspector');

  const workLinks = [...document.querySelectorAll('a[data-pick]')];
  const workPanels = workLinks.map(a => document.getElementById(a.dataset.pick));
  const bookBase = universe.bookBase || 'https://1235357.github.io/agent-delivery-handbook/notes/';

  const PI = Math.PI;
  const TURN = 2 * PI;
  const sin = Math.sin;
  const cos = Math.cos;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  const INK = '#121417';
  const PAPER = '#fafaf8';
  const FOCAL = 4.2;
  const DEFAULT_YAW = -0.24;
  const DEFAULT_PITCH = 0.62;
  const MIN_PITCH = 0.15;
  const MAX_PITCH = 1.38;
  const MIN_ZOOM = 0.75;
  const MAX_ZOOM = 4.5;
  const CLOCK_RATE = 0.15;

  // Precompute Rough.js shapes at a fixed scale so ink hatching never shimmers during motion.
  const pencil = window.rough?.canvas(canvas);
  const marks = new Map();
  function sketch(key, scale, draw) {
    if (!pencil) return false;
    if (!marks.has(key)) marks.set(key, draw(pencil.generator));
    g.save();
    g.scale(scale, scale);
    pencil.draw(marks.get(key));
    g.restore();
    return true;
  }

  // Deterministic wobble tables for calm hand-inked 3D orbit rings.
  const RING_STEPS = 76;
  const ringWobbles = universe.planets.map((_, idx) => {
    const out = [];
    for (let k = 0; k <= RING_STEPS; k++) {
      const th = (k / RING_STEPS) * TURN;
      const rj = 1 + 0.0042 * sin(th * 5 + idx * 2.1) + 0.0024 * cos(th * 11 - idx * 1.4);
      const yj = 0.0035 * sin(th * 7 + idx * 3.3);
      out.push([th, rj, yj]);
    }
    return out;
  });

  // Cube wireframe geometry for Spartina Studio's rotating 3D prism halo.
  const CUBE_VERTS = [
    [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
    [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],
  ];
  const CUBE_EDGES = [
    [0, 1], [1, 2], [2, 3], [3, 0],
    [4, 5], [5, 6], [6, 7], [7, 4],
    [0, 4], [1, 5], [2, 6], [3, 7],
  ];

  // Build unified registry of all 72 celestial bodies + aliases.
  const partNames = [...new Set(notes.map(n => n.part))];
  const partBelts = universe.partBelts || {};
  const defaultBeltColors = ['#3b6659', '#7c4d42', '#3b557d', '#4f566b', '#4a5d8a', '#7a5e2f'];

  const sunNode = {
    ...universe.sun,
    uid: 'sun',
    kind: 'sun',
    wx: 0, wy: 0, wz: 0,
    x: 0, y: 0, zCam: 0, persp: 1, r: 24,
  };

  const planetNodes = universe.planets.map((p, idx) => ({
    ...p,
    uid: p.key,
    idx,
    kind: 'planet',
    a: p.orbitR,
    inc: p.inclination,
    asc: p.ascNode,
    basePhase: p.phase ?? (idx * 1.05 - 2.3),
    baseRadius: p.radius ?? 0.072,
    tilt: p.tilt ?? (idx % 2 ? -0.28 : 0.24),
    labelInk: p.labelInk || p.color,
    wx: 0, wy: 0, wz: 0, x: 0, y: 0, zCam: 0, persp: 1, r: 18, pAngle: 0,
  }));

  const satNodes = universe.satellites.map((s, idx) => ({
    ...s,
    uid: s.slug,
    idx,
    kind: s.kind || 'satellite',
    moonR: s.moonOrbitR ?? 0.135,
    moonPhase: s.moonPhase ?? (idx * 1.7),
    moonInc: s.moonInc ?? (idx % 2 ? 0.34 : -0.32),
    moonAsc: (idx * 1.13) % TURN,
    baseRadius: s.kind === 'lab' ? 0.032 : s.kind === 'education' ? 0.035 : 0.029,
    wx: 0, wy: 0, wz: 0, x: 0, y: 0, zCam: 0, persp: 1, r: 9,
  }));

  // Map notes to 6 inclined Part belts & build note asteroid nodes.
  const partCounts = new Map();
  notes.forEach(n => partCounts.set(n.part, (partCounts.get(n.part) || 0) + 1));
  const partSeen = new Map();

  const noteNodes = notes.map((note, idx) => {
    const partIdx = partNames.indexOf(note.part);
    const belt = partBelts[note.part] || {
      cluster: 'rag',
      orbitR: 0.64,
      inclination: -0.15,
      ascNode: partIdx * 1.04,
      color: defaultBeltColors[partIdx % defaultBeltColors.length],
    };
    const posInPart = partSeen.get(note.part) || 0;
    partSeen.set(note.part, posInPart + 1);
    const countInPart = partCounts.get(note.part) || 1;
    const radialJitter = 0.026 * sin(idx * 2.39 + partIdx * 1.7);
    const yOffset = 0.022 * cos(idx * 3.17);
    return {
      uid: 'note-' + (idx + 1),
      id: 'note-' + (idx + 1),
      noteNum: idx + 1,
      noteIdx: idx,
      kind: 'note',
      title: note.title,
      part: note.part,
      partIdx,
      url: note.url,
      intro: note.intro,
      next: note.next,
      cluster: belt.cluster,
      color: belt.color,
      a: belt.orbitR + radialJitter,
      inc: belt.inclination,
      asc: belt.ascNode,
      yOffset,
      basePhase: (posInPart / countInPart) * TURN + partIdx * 0.58 - 1.25,
      baseRadius: 0.0135 + 0.0065 * (0.5 + 0.5 * cos(idx * 4.67)),
      wx: 0, wy: 0, wz: 0, x: 0, y: 0, zCam: 0, persp: 1, r: 5,
    };
  });

  // Inverse note adjacency (incoming links).
  const noteIncoming = notes.map(() => []);
  notes.forEach((n, i) => {
    n.next.forEach(dest => {
      if (dest >= 1 && dest <= notes.length) noteIncoming[dest - 1].push(i);
    });
  });

  // Lookup maps (by uid, slug, chapter stem, and note number).
  const byId = new Map();
  const aliasToUid = new Map();
  byId.set('sun', sunNode);
  aliasToUid.set('sun', 'sun');

  for (const p of planetNodes) {
    byId.set(p.uid, p);
    aliasToUid.set(p.key, p.uid);
    aliasToUid.set(p.slug, p.uid);
  }
  for (const s of satNodes) {
    byId.set(s.uid, s);
    aliasToUid.set(s.slug, s.uid);
    aliasToUid.set(s.key, s.uid);
  }
  for (const n of noteNodes) {
    byId.set(n.uid, n);
    aliasToUid.set(String(n.noteNum), n.uid);
    aliasToUid.set(n.url.replace(/\.html$/, ''), n.uid);
  }

  // Build bidirectional conceptual edge lookup + note-to-body map.
  const edges = universe.edges || [];
  const edgesByUid = new Map();
  function addEdgeRef(uid, entry) {
    if (!edgesByUid.has(uid)) edgesByUid.set(uid, []);
    edgesByUid.get(uid).push(entry);
  }
  for (const e of edges) {
    addEdgeRef(e.from, { peer: e.to, label: e.label, dir: 'out', notes: e.notes || [] });
    addEdgeRef(e.to, { peer: e.from, label: e.label, dir: 'in', notes: e.notes || [] });
  }

  const bodiesByNoteNum = new Map();
  for (const body of [...planetNodes, ...satNodes]) {
    const nums = new Set(body.notes || []);
    if (body.chapterIndex) nums.add(body.chapterIndex);
    for (const num of nums) {
      if (!bodiesByNoteNum.has(num)) bodiesByNoteNum.set(num, []);
      bodiesByNoteNum.get(num).push(body);
    }
  }

  // Camera state with critically damped spring targets + drag inertia.
  const cam = {
    yaw: DEFAULT_YAW,
    pitch: DEFAULT_PITCH,
    zoom: 1,
    panX: 0,
    panY: 0,
    targetYaw: DEFAULT_YAW,
    targetPitch: DEFAULT_PITCH,
    targetZoom: 1,
    targetPanX: 0,
    targetPanY: 0,
    velYaw: 0,
    velPitch: 0,
  };

  let width = 0;
  let height = 0;
  let unit = 200;
  let time = 0;
  let raf = 0;
  let lastTs = 0;
  let seen = true;
  let paused = reduced.matches;
  let activeLens = 'all';
  let selectedUid = planetNodes[0].uid;
  let hoverUid = null;
  let followUid = null;
  let comet = { uid: 'comet', kind: 'comet', wx: 0, wy: 0, wz: 0, x: 0, y: 0, zCam: 0, persp: 1, r: 9 };
  let targets = [];
  let labelsAt = [];
  let activePointers = new Map();
  let dragStart = null;
  let prevGesture = null;
  let dragged = false;
  let dragShift = false;
  let lastMoveTs = 0;
  let hasInteracted = false;

  // Helpers for 3D math & projection.
  function orbit3D(a, inc, asc, phase, yExtra = 0) {
    const x0 = a * cos(phase);
    const z0 = a * sin(phase);
    const y1 = -z0 * sin(inc) + yExtra;
    const z1 = z0 * cos(inc);
    const ca = cos(asc);
    const sa = sin(asc);
    return {
      wx: x0 * ca + z1 * sa,
      wy: y1,
      wz: -x0 * sa + z1 * ca,
    };
  }

  function project3D(wx, wy, wz) {
    const cy = cos(cam.yaw);
    const sy = sin(cam.yaw);
    const rx = wx * cy + wz * sy;
    const rz0 = -wx * sy + wz * cy;
    const cp = cos(cam.pitch);
    const sp = sin(cam.pitch);
    const upCam = wy * cp + rz0 * sp;
    const zCam = rz0 * cp - wy * sp;
    const persp = FOCAL / Math.max(1.25, FOCAL + zCam);
    return {
      x: width * 0.5 + cam.panX + rx * unit * persp,
      y: height * 0.5 + cam.panY - upCam * unit * persp,
      zCam,
      persp,
    };
  }

  function computeUnit(zoomVal = cam.zoom, pitchVal = cam.pitch) {
    const vFactor = Math.max(0.68, sin(pitchVal) * 1.14 + 0.16);
    const base = Math.min(width * 0.39, (height * 0.455) / vFactor);
    return Math.max(70, base) * zoomVal;
  }

  function clampPanValues(px, py, z) {
    const limitX = Math.max(width * 0.14, width * (z - 0.72) * 0.52);
    const limitY = Math.max(height * 0.14, height * (z - 0.72) * 0.52);
    return [clamp(px, -limitX, limitX), clamp(py, -limitY, limitY)];
  }

  // Constellation lens matching.
  function matchesLens(node) {
    if (activeLens === 'all') return true;
    if (!node || node.kind === 'sun' || node.kind === 'comet') return true;
    if (node.cluster === activeLens) return true;
    if (node.secondaryClusters && node.secondaryClusters.includes(activeLens)) return true;
    if (node.kind === 'note') {
      const owners = bodiesByNoteNum.get(node.noteNum) || [];
      return owners.some(b => b.cluster === activeLens || (b.secondaryClusters && b.secondaryClusters.includes(activeLens)));
    }
    return false;
  }

  function nodeAlpha(node) {
    if (activeLens === 'all') return 1;
    if (node.uid === selectedUid || node.uid === hoverUid) return 1;
    return matchesLens(node) ? 1 : 0.18;
  }

  // Comet shortcut calculation (keeps "Comet shortcut" label in inspector guide).
  function cometTargetNum() {
    const cur = byId.get(selectedUid);
    if (cur?.kind === 'note' && cur.next?.length) return cur.next[0];
    if (cur?.chapterIndex) {
      const nextList = notes[cur.chapterIndex - 1]?.next;
      if (nextList?.length) return nextList[0];
      return cur.chapterIndex;
    }
    if (cur?.notes?.length) return cur.notes[0];
    return notes[0].next[0] || 1;
  }

  // Update all 3D positions & projected screen coordinates.
  function updatePositions() {
    unit = computeUnit();

    // Sun sits at origin.
    Object.assign(sunNode, { wx: 0, wy: 0, wz: 0 }, project3D(0, 0, 0));
    sunNode.r = clamp(unit * 0.092 * sunNode.persp, 11, 52);

    // 6 Flagship Planets.
    for (const p of planetNodes) {
      const omega = 0.082 / Math.pow(p.a, 1.38);
      p.pAngle = p.basePhase + time * omega;
      const w = orbit3D(p.a, p.inc, p.asc, p.pAngle);
      p.wx = w.wx;
      p.wy = w.wy;
      p.wz = w.wz;
      Object.assign(p, project3D(w.wx, w.wy, w.wz));
      p.r = clamp(unit * p.baseRadius * p.persp, 8, 44);
    }

    // 14 Satellites (moons, labs, and education beacons).
    for (const s of satNodes) {
      const parent = byId.get(s.parent) || sunNode;
      const speed = s.kind === 'education' ? 0.14 : 0.28;
      const localPhase = s.moonPhase + time * speed;
      const off = orbit3D(s.moonR, s.moonInc, s.moonAsc, localPhase);
      s.wx = parent.wx + off.wx;
      s.wy = parent.wy + off.wy;
      s.wz = parent.wz + off.wz;
      Object.assign(s, project3D(s.wx, s.wy, s.wz));
      s.r = clamp(unit * s.baseRadius * s.persp, 4.8, 20);
    }

    // 51 Note Asteroids across 6 inclined Part belts.
    for (const n of noteNodes) {
      const omega = 0.064 / Math.pow(n.a, 1.35);
      const w = orbit3D(n.a, n.inc, n.asc, n.basePhase + time * omega, n.yOffset);
      n.wx = w.wx;
      n.wy = w.wy;
      n.wz = w.wz;
      Object.assign(n, project3D(w.wx, w.wy, w.wz));
      n.r = clamp(unit * n.baseRadius * n.persp, 2.6, 11);
    }

    // Keplerian eccentric 3D Comet.
    const e = 0.62;
    const M = 2.15 + time * (TURN / 34);
    let E = M;
    for (let k = 0; k < 5; k++) E -= (E - e * sin(E) - M) / (1 - e * cos(E));
    const aC = 0.66;
    const uC = (cos(E) - e) * aC;
    const vC = sin(E) * Math.sqrt(1 - e * e) * aC;
    const incC = 0.34;
    const ascC = 2.05;
    const y1 = -vC * sin(incC);
    const z1 = vC * cos(incC);
    comet.wx = uC * cos(ascC) + z1 * sin(ascC);
    comet.wy = y1;
    comet.wz = -uC * sin(ascC) + z1 * cos(ascC);
    Object.assign(comet, project3D(comet.wx, comet.wy, comet.wz));
    comet.r = clamp(unit * 0.026 * comet.persp, 4, 15);
  }

  // Drawing primitives.
  function strokePolyline(pts, color, weight, alpha = 1, dash = null) {
    if (pts.length < 2) return;
    g.save();
    g.globalAlpha = alpha;
    g.strokeStyle = color;
    g.lineWidth = weight;
    if (dash) g.setLineDash(dash);
    g.beginPath();
    for (let i = 0; i < pts.length; i++) {
      if (i === 0) g.moveTo(pts[i].x, pts[i].y);
      else g.lineTo(pts[i].x, pts[i].y);
    }
    g.stroke();
    g.restore();
  }

  function fillCircle(x, y, r, color) {
    g.beginPath();
    g.arc(x, y, r, 0, TURN);
    g.fillStyle = color;
    g.fill();
  }

  function strokeCircle(x, y, r, color, weight) {
    g.beginPath();
    g.arc(x, y, r, 0, TURN);
    g.strokeStyle = color;
    g.lineWidth = weight;
    g.stroke();
  }

  function drawPath(points, color, weight = 1, fill = false) {
    g.beginPath();
    points.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
    if (fill) {
      g.closePath();
      g.fillStyle = color;
      g.fill();
    } else {
      g.lineWidth = weight;
      g.strokeStyle = color;
      g.stroke();
    }
  }

  function drawPaperShadow(x, y, r, zCam, alphaScale = 1) {
    const depthLift = clamp(1.15 - zCam * 0.35, 0.45, 1.55);
    const ox = r * 0.20 * depthLift;
    const oy = r * 0.26 * depthLift;
    g.save();
    g.globalAlpha = 0.11 * alphaScale;
    g.fillStyle = INK;
    g.beginPath();
    g.ellipse(x + ox, y + oy, r * 0.96, r * 0.84, 0.25, 0, TURN);
    g.fill();
    g.restore();
  }

  // Quiet paper sky backdrop with hand-inked 4-point stars + parallax.
  function drawSkyBackdrop() {
    const px = -cam.yaw * 34 + cam.panX * 0.12;
    const py = (cam.pitch - DEFAULT_PITCH) * 32 + cam.panY * 0.12;
    for (let i = 0; i < 48; i++) {
      const fx = ((i * 0.6180339 + 0.117) % 1) * width + px;
      const fy = ((i * 0.41391 + 0.083) % 1) * height + py;
      const x = ((fx % width) + width) % width;
      const y = ((fy % height) + height) % height;
      if (i % 7) {
        fillCircle(x, y, i % 3 ? 0.85 : 1.3, 'rgba(52, 62, 86, 0.28)');
      } else {
        const s = width < 440 ? 3.5 : i % 2 ? 5.8 : 4.2;
        drawPath(
          [
            [x, y - s], [x + 1, y - 1], [x + s * 0.72, y], [x + 1, y + 1],
            [x, y + s], [x - 1, y + 1], [x - s * 0.72, y], [x - 1, y - 1],
          ],
          i % 14 === 0 ? 'rgba(125, 86, 18, 0.50)' : 'rgba(0, 47, 167, 0.52)',
          1,
          true
        );
      }
    }
  }

  // Project and split 3D orbital rings into back (zCam > 0) and front (zCam <= 0) polylines.
  function buildRingSegments(p) {
    const wob = ringWobbles[p.idx];
    const backSegs = [];
    const frontSegs = [];
    let curSeg = [];
    let curBack = null;

    for (let k = 0; k < wob.length; k++) {
      const [th, rj, yj] = wob[k];
      const w = orbit3D(p.a * rj, p.inc, p.asc, th, yj);
      const pt = project3D(w.wx, w.wy, w.wz);
      const isBack = pt.zCam > 0;
      if (curBack === null) {
        curBack = isBack;
        curSeg = [pt];
      } else if (isBack !== curBack) {
        // Interpolate crossing point at zCam = 0 for clean split.
        const prev = curSeg[curSeg.length - 1];
        const t = prev.zCam / (prev.zCam - pt.zCam);
        const cross = {
          x: prev.x + (pt.x - prev.x) * t,
          y: prev.y + (pt.y - prev.y) * t,
          zCam: 0,
        };
        curSeg.push(cross);
        (curBack ? backSegs : frontSegs).push(curSeg);
        curBack = isBack;
        curSeg = [cross, pt];
      } else {
        curSeg.push(pt);
      }
    }
    if (curSeg.length > 1) (curBack ? backSegs : frontSegs).push(curSeg);
    return { backSegs, frontSegs };
  }

  function drawRingHalf(p, segs, isFront) {
    const focused = selectedUid === p.uid || hoverUid === p.uid;
    const match = matchesLens(p);
    const color = focused ? p.color : match ? '#6a7285' : '#8d93a3';
    const baseAlpha = focused ? (isFront ? 0.88 : 0.56) : match ? (isFront ? 0.54 : 0.30) : 0.11;
    const weight = focused ? (isFront ? 1.85 : 1.3) : isFront ? 1.15 : 0.9;

    for (const seg of segs) {
      strokePolyline(seg, color, weight, baseAlpha);
      if (focused || isFront) {
        // Subtle second fountain-pen pass for calm hand-inked texture.
        const offsetSeg = seg.map((pt, i) => ({
          x: pt.x + 0.55 * sin(i * 0.9 + p.idx),
          y: pt.y + 0.55 * cos(i * 0.7 + p.idx),
        }));
        strokePolyline(offsetSeg, color, weight * 0.62, baseAlpha * 0.38);
      }
    }

    // Directional chevron on the front-half (or wherever phase+1.45 lands).
    const arrowAngle = p.pAngle + 1.48;
    const w0 = orbit3D(p.a, p.inc, p.asc, arrowAngle);
    const w1 = orbit3D(p.a, p.inc, p.asc, arrowAngle + 0.045);
    const a0 = project3D(w0.wx, w0.wy, w0.wz);
    const a1 = project3D(w1.wx, w1.wy, w1.wz);
    if ((a0.zCam <= 0) === isFront && baseAlpha > 0.16) {
      const ang = Math.atan2(a1.y - a0.y, a1.x - a0.x);
      g.save();
      g.translate(a0.x, a0.y);
      g.rotate(ang);
      g.globalAlpha = baseAlpha;
      drawPath([[-5.5, -3.5], [2.5, 0], [-5.5, 3.5]], color, focused ? 1.8 : 1.25);
      g.restore();
    }
  }

  // Draw faint tether arcs connecting each satellite/lab to its parent planet.
  function drawSatelliteTethers() {
    for (const s of satNodes) {
      const parent = byId.get(s.parent);
      if (!parent) continue;
      const focused = selectedUid === s.uid || hoverUid === s.uid || selectedUid === parent.uid;
      const alpha = focused ? 0.45 : activeLens === 'all' ? 0.22 : matchesLens(s) ? 0.38 : 0.06;
      const mx = (parent.wx + s.wx) * 0.5;
      const my = (parent.wy + s.wy) * 0.5 + 0.035;
      const mz = (parent.wz + s.wz) * 0.5;
      const mp = project3D(mx, my, mz);
      g.save();
      g.globalAlpha = alpha;
      g.strokeStyle = focused ? s.color : '#6a7285';
      g.lineWidth = focused ? 1.25 : 0.85;
      g.setLineDash([3, 3.5]);
      g.beginPath();
      g.moveTo(parent.x, parent.y);
      g.quadraticCurveTo(mp.x, mp.y, s.x, s.y);
      g.stroke();
      g.restore();
    }
  }

  // Draw 3D arched Obsidian link arcs for the hovered (or selected) node.
  function drawObsidianArcs() {
    const focusUid = hoverUid && hoverUid !== 'comet' ? hoverUid : selectedUid;
    const src = byId.get(focusUid);
    if (!src) return;

    function arc3D(a, b, color, weight, lift = 0.15, dashed = false, alpha = 0.82) {
      const mx = (a.wx + b.wx) * 0.5;
      const my = (a.wy + b.wy) * 0.5 + lift;
      const mz = (a.wz + b.wz) * 0.5;
      const mp = project3D(mx, my, mz);
      g.save();
      g.globalAlpha = alpha;
      g.strokeStyle = color;
      g.lineWidth = weight;
      if (dashed) g.setLineDash([4.5, 3.5]);
      g.beginPath();
      g.moveTo(a.x, a.y);
      g.quadraticCurveTo(mp.x, mp.y, b.x, b.y);
      g.stroke();
      g.restore();
      return mp;
    }

    const ringedPeers = new Set();

    if (src.kind === 'note') {
      const idx = src.noteIdx;
      const inList = noteIncoming[idx];
      const outList = src.next.map(v => v - 1);
      const inSet = new Set(inList);
      const outSet = new Set(outList);

      for (const peerIdx of new Set([...inList, ...outList])) {
        const dest = noteNodes[peerIdx];
        if (!dest) continue;
        const isMutual = inSet.has(peerIdx) && outSet.has(peerIdx);
        if (isMutual) {
          arc3D(src, dest, '#9e3b28', 1.65, 0.18, false, 0.86);
          arc3D(src, dest, '#002fa7', 1.45, 0.13, false, 0.86);
          strokeCircle(dest.x, dest.y, dest.r + 3.2, '#002fa7', 1.4);
        } else if (inSet.has(peerIdx)) {
          arc3D(dest, src, '#9e3b28', 1.5, 0.17, false, 0.84);
          strokeCircle(dest.x, dest.y, dest.r + 2.8, '#9e3b28', 1.3);
        } else {
          arc3D(src, dest, '#002fa7', 1.5, 0.14, false, 0.84);
          strokeCircle(dest.x, dest.y, dest.r + 2.8, '#002fa7', 1.3);
        }
        ringedPeers.add(dest.uid);
      }

      // Connect note back to any parent flagship planet or satellite.
      const owners = bodiesByNoteNum.get(src.noteNum) || [];
      for (const owner of owners) {
        arc3D(src, owner, owner.color || '#155e4a', 1.4, 0.21, true, 0.72);
        ringedPeers.add(owner.uid);
      }
      return ringedPeers;
    }

    if (src.kind === 'sun') {
      // Gently illuminate connections from Sun to the 6 Flagship Planets.
      for (const p of planetNodes) {
        arc3D(sunNode, p, p.color, 1.15, 0.11, true, 0.42);
      }
      return ringedPeers;
    }

    // Planet or Satellite: draw conceptual edges to peer planets/satellites + arcs to linked notes.
    const linked = edgesByUid.get(src.uid) || [];
    for (const rel of linked) {
      const peer = byId.get(rel.peer);
      if (!peer) continue;
      const inLens = activeLens === 'all' || (matchesLens(src) && matchesLens(peer));
      const color = rel.dir === 'in' ? '#9e3b28' : '#002fa7';
      arc3D(src, peer, color, inLens ? 1.65 : 1.0, 0.19, !inLens, inLens ? 0.82 : 0.22);
      if (inLens) strokeCircle(peer.x, peer.y, peer.r + 3.8, color, 1.4);
      ringedPeers.add(peer.uid);
    }

    const noteNums = new Set(src.notes || []);
    if (src.chapterIndex) noteNums.add(src.chapterIndex);
    for (const num of noteNums) {
      const targetNote = noteNodes[num - 1];
      if (!targetNote) continue;
      const inLens = activeLens === 'all' || matchesLens(targetNote);
      const isPrimary = num === src.chapterIndex;
      arc3D(
        src,
        targetNote,
        isPrimary ? src.color : '#495163',
        isPrimary ? 1.55 : 1.05,
        isPrimary ? 0.16 : 0.11,
        !isPrimary,
        inLens ? (isPrimary ? 0.78 : 0.46) : 0.16
      );
      if (inLens) strokeCircle(targetNote.x, targetNote.y, targetNote.r + 2.6, src.color, isPrimary ? 1.4 : 0.9);
      ringedPeers.add(targetNote.uid);
    }

    return ringedPeers;
  }

  // Render Sun.
  function drawSun() {
    const { x, y, r, zCam } = sunNode;
    drawPaperShadow(x, y, r, zCam, 0.9);
    g.save();
    g.translate(x, y);

    if (selectedUid === 'sun' || hoverUid === 'sun') {
      fillCircle(0, 0, r + 5, PAPER);
      strokeCircle(0, 0, r + 5.5, '#002fa7', 1.8);
    }

    g.save();
    g.rotate(time * 0.28);
    for (let k = 0; k < 20; k++) {
      g.rotate(TURN / 20);
      drawPath([[r * 1.12, 0], [r * (k % 2 ? 1.30 : 1.50), 0]], '#c6973f', Math.max(1, r * 0.072));
    }
    g.restore();

    fillCircle(0, 0, r, '#f6ead0');
    strokeCircle(0, 0, r, '#8c6318', 1.25);

    g.save();
    g.beginPath();
    g.arc(0, 0, r, 0, TURN);
    g.clip();
    for (let n = -6; n <= 6; n++) {
      drawPath([[-r, n * r * 0.22 - r * 0.42], [r, n * r * 0.22 + r * 0.42]], '#fbf3e2', r * 0.068);
    }
    g.restore();

    sketch('sun-core', r / 50, pen =>
      pen.circle(0, 0, 100, {
        seed: 521,
        stroke: '#7d5612',
        strokeWidth: 2.2,
        fill: '#d6a13e',
        fillWeight: 2.4,
        hachureGap: 8.5,
        roughness: 1.35,
      })
    );
    fillCircle(-r * 0.26, r * 0.32, r * 0.14, '#c48c2c');
    fillCircle(-r * 0.46, r * 0.12, r * 0.07, '#b0781e');
    g.restore();
  }

  // Render 3D-tilted Saturn ring half for Financial RAG.
  function drawSaturnRingHalf(p, isFront) {
    const rx = p.r * 1.62;
    const ry = p.r * clamp(0.28 + sin(cam.pitch) * 0.34, 0.22, 0.62);
    const start = isFront ? 0 : PI;
    const end = isFront ? PI : TURN;
    g.save();
    g.translate(p.x, p.y);
    g.rotate(p.tilt);
    g.beginPath();
    g.ellipse(0, 0, rx, ry, 0, start, end);
    g.strokeStyle = '#14356e';
    g.lineWidth = Math.max(1.8, p.r * 0.16);
    g.stroke();
    g.beginPath();
    g.ellipse(0, 0, rx, ry, 0, start, end);
    g.strokeStyle = '#c9daf4';
    g.lineWidth = Math.max(0.9, p.r * 0.075);
    g.stroke();
    g.restore();
  }

  // Render live rotating 3D wireframe cube/prism halo for Spartina Studio.
  function drawSpartinaPrism(p, alpha) {
    const spinA = time * 0.95 + 0.5;
    const spinB = time * 0.62 + 0.4;
    const rad = p.r * 1.32;
    const projected = CUBE_VERTS.map(([vx, vy, vz]) => {
      // Rotate around Y then X.
      const x1 = vx * cos(spinA) + vz * sin(spinA);
      const z1 = -vx * sin(spinA) + vz * cos(spinA);
      const y2 = vy * cos(spinB) - z1 * sin(spinB);
      const z2 = vy * sin(spinB) + z1 * cos(spinB);
      const sc = 3.2 / (3.2 + z2 * 0.55);
      return { x: p.x + x1 * rad * 0.58 * sc, y: p.y + y2 * rad * 0.58 * sc, z: z2 };
    });

    g.save();
    g.globalAlpha = alpha * 0.72;
    for (const [i, j] of CUBE_EDGES) {
      const a = projected[i];
      const b = projected[j];
      const front = (a.z + b.z) * 0.5 < 0;
      g.strokeStyle = front ? '#0f4738' : '#6aa595';
      g.lineWidth = front ? 1.2 : 0.75;
      g.beginPath();
      g.moveTo(a.x, a.y);
      g.lineTo(b.x, b.y);
      g.stroke();
    }
    for (const v of projected) {
      if (v.z < 0.25) fillCircle(v.x, v.y, Math.max(1.2, p.r * 0.07), PAPER);
    }
    g.restore();
  }

  // Render one of the 6 Flagship Planets.
  function drawPlanet(p) {
    const alpha = nodeAlpha(p);
    const { x, y, r, zCam } = p;
    const active = selectedUid === p.uid || hoverUid === p.uid;

    g.save();
    g.globalAlpha = alpha;
    drawPaperShadow(x, y, r, zCam, alpha);

    if (p.ringed) drawSaturnRingHalf(p, false);

    g.save();
    g.translate(x, y);
    g.rotate(p.tilt);

    if (active) {
      fillCircle(0, 0, r + 4.5, PAPER);
      strokeCircle(0, 0, r + 5.2, p.color, 1.85);
    }

    // Pigment body + clipped latitude arcs & sun-facing shading.
    fillCircle(0, 0, r, p.pigment);
    g.save();
    g.beginPath();
    g.arc(0, 0, r, 0, TURN);
    g.clip();

    for (let band = -2; band <= 2; band++) {
      const lat = band * 0.34;
      const span = r * Math.sqrt(Math.max(0, 1 - lat * lat));
      g.beginPath();
      g.moveTo(-span, lat * r);
      g.quadraticCurveTo(0, (lat + 0.20) * r, span, lat * r);
      g.lineWidth = Math.max(0.8, r * (p.ringed ? 0.13 : 0.065));
      g.strokeStyle = 'rgba(255,255,255,0.55)';
      g.stroke();
    }

    const spin = time * (0.72 + 0.09 * p.idx) + p.idx * 1.1;
    for (let i = 0; i < 6; i++) {
      const u = spin + (i * TURN) / 6;
      const lat = sin(i * 4.8 + p.idx) * 0.58;
      if (cos(u) <= 0) continue;
      g.beginPath();
      g.ellipse(
        sin(u) * r * Math.sqrt(Math.max(0, 1 - lat * lat)),
        r * (lat + 0.05),
        r * 0.21 * cos(u),
        r * 0.13,
        0.1,
        0,
        TURN
      );
      g.fillStyle = i % 2 ? 'rgba(255,255,255,0.78)' : p.color;
      g.fill();
    }

    // Ink shading always opposite the projected Sun.
    const sunAngle = Math.atan2(sunNode.y - y, sunNode.x - x) - p.tilt;
    g.rotate(sunAngle);
    for (let n = -5; n <= 5; n++) {
      const yy = (n * r) / 5.5;
      drawPath([[-r, yy], [-0.40 * r - 0.24 * yy, yy - 0.18 * r]], p.color, Math.max(0.8, r * 0.056));
    }
    g.restore();

    const drewSketch = sketch('planet-' + p.idx, r / 40, pen =>
      pen.circle(0, 0, 80, {
        seed: 640 + p.idx * 17,
        stroke: INK,
        strokeWidth: 2.6,
        roughness: 1.15,
        fill: p.color + '5c',
        fillWeight: 1.35,
        hachureAngle: 30 + p.idx * 24,
        hachureGap: 8.5,
      })
    );
    if (!drewSketch) strokeCircle(0, 0, r, INK, 1.4);

    if (p.hasIntervals) {
      // Twin overlapping video-interval arcs around OSEF.
      g.beginPath();
      g.arc(0, 0, r + 2.8, -0.55, 0.72);
      g.strokeStyle = '#7d5612';
      g.lineWidth = 1.6;
      g.stroke();
      g.beginPath();
      g.arc(0, 0, r + 5.2, -0.1, 1.18);
      g.strokeStyle = '#002fa7';
      g.lineWidth = 1.4;
      g.stroke();
    }
    g.restore();

    if (p.ringed) drawSaturnRingHalf(p, true);
    if (p.hasPrism) drawSpartinaPrism(p, alpha);

    g.restore();
  }

  // Render one of the 14 Satellites (distinct silhouettes for moons, labs, and education beacons).
  function drawSatellite(s) {
    const alpha = nodeAlpha(s);
    const { x, y, r, zCam } = s;
    const active = selectedUid === s.uid || hoverUid === s.uid;

    g.save();
    g.globalAlpha = alpha;
    drawPaperShadow(x, y, r, zCam, alpha * 0.85);
    g.translate(x, y);

    if (active) {
      fillCircle(0, 0, r + 4.2, PAPER);
      strokeCircle(0, 0, r + 4.8, s.color, 1.65);
    }

    if (s.kind === 'lab') {
      // Octagonal drafting-station emblem for Browser Labs.
      const sides = 6;
      g.beginPath();
      for (let i = 0; i < sides; i++) {
        const a = (i * TURN) / sides - PI / 6;
        const px = cos(a) * (r * 1.12);
        const py = sin(a) * (r * 1.12);
        if (i === 0) g.moveTo(px, py);
        else g.lineTo(px, py);
      }
      g.closePath();
      g.fillStyle = s.pigment;
      g.fill();
      g.strokeStyle = INK;
      g.lineWidth = 1.25;
      g.stroke();
      // Miniature lab crosshair inside.
      drawPath([[-r * 0.45, 0], [r * 0.45, 0]], s.color, 1.15);
      drawPath([[0, -r * 0.45], [0, r * 0.45]], s.color, 1.15);
    } else if (s.kind === 'education') {
      // Crisp 4-point paper compass star for Education Beacons.
      const o = r * 1.22;
      const m = r * 0.42;
      drawPath(
        [
          [0, -o], [m, -m], [o, 0], [m, m],
          [0, o], [-m, m], [-o, 0], [-m, -m],
        ],
        s.pigment,
        1.2,
        true
      );
      drawPath(
        [
          [0, -o], [m, -m], [o, 0], [m, m],
          [0, o], [-m, m], [-o, 0], [-m, -m], [0, -o],
        ],
        s.color,
        1.35,
        false
      );
      fillCircle(0, 0, r * 0.26, s.color);
    } else {
      // Paper-cut moon badge for Project Satellites.
      fillCircle(0, 0, r, s.pigment);
      g.save();
      g.beginPath();
      g.arc(0, 0, r, 0, TURN);
      g.clip();
      fillCircle(r * 0.42, r * 0.25, r * 0.9, s.color + '55');
      g.restore();
      strokeCircle(0, 0, r, INK, 1.2);
      fillCircle(-r * 0.28, -r * 0.26, r * 0.24, PAPER);
    }

    g.restore();
  }

  // Render one of the 51 Note Asteroids.
  function drawNoteAsteroid(n, ringedPeers) {
    const { x, y, r } = n;
    if (x < -20 || y < -20 || x > width + 20 || y > height + 20) return;
    const active = selectedUid === n.uid || hoverUid === n.uid;
    const linked = ringedPeers && ringedPeers.has(n.uid);
    const alpha = active || linked ? 1 : nodeAlpha(n);

    g.save();
    g.globalAlpha = alpha;
    g.translate(x, y);
    g.rotate(n.noteNum * 0.7 + time * 0.3);

    if (active) {
      fillCircle(0, 0, r + 4.5, PAPER);
      strokeCircle(0, 0, r + 5, n.color, 1.7);
    }

    g.beginPath();
    for (let i = 0; i < 7; i++) {
      const a = (i * TURN) / 7;
      const v = r * (1 + 0.22 * cos(i * 6.9 + n.noteNum));
      const px = cos(a) * v;
      const py = sin(a) * v * 0.84;
      if (i === 0) g.moveTo(px, py);
      else g.lineTo(px, py);
    }
    g.closePath();
    g.fillStyle = n.color;
    g.fill();
    g.lineWidth = 0.85;
    g.strokeStyle = INK;
    g.stroke();
    fillCircle(-0.22 * r, -0.16 * r, 0.26 * r, 'rgba(255,255,255,0.68)');
    g.restore();

    if (active || (cam.zoom >= 1.75 && unit >= 420 && alpha > 0.5)) {
      if (active) {
        fillCircle(x, y, 9.5, PAPER);
        strokeCircle(x, y, 10.2, INK, 1.25);
      }
      drawLabelText(String(n.noteNum), x, active ? y : y + r + 9, n.color, active ? 11.5 : 9.5);
    }
  }

  // Render Comet with 3D-projected anti-solar hand-inked tail.
  function drawComet() {
    const { x, y, r } = comet;
    // Project a point radially outward from the Sun in 3D for physically accurate tail direction.
    const dist = Math.hypot(comet.wx, comet.wy, comet.wz) || 1;
    const tailTip = project3D(
      comet.wx + (comet.wx / dist) * 0.16,
      comet.wy + (comet.wy / dist) * 0.16,
      comet.wz + (comet.wz / dist) * 0.16
    );
    const tailAngle = Math.atan2(tailTip.y - y, tailTip.x - x);

    g.save();
    g.translate(x, y);
    g.rotate(tailAngle);
    for (let i = -1; i <= 1; i++) {
      const c = i ? '#8ea6e6' : '#4a6cc4';
      const end = i < 0 ? 5.6 : i > 0 ? 6.4 : 7.6;
      const drew = sketch('comet-tail-' + i, r / 12, pen =>
        pen.curve([[0, 3.6 * i], [28, 7.5 * i], [end * 11, 10 * (2 * i + 1)]], {
          stroke: c,
          strokeWidth: i ? 2.4 : 3.8,
          seed: 512 + i,
          roughness: 1.2,
        })
      );
      if (!drew) drawPath([[0, 3.5 * i], [end * r, r * (1.8 * i + 0.8)]], c, 1.4);
    }
    if (hoverUid === 'comet') {
      fillCircle(0, 0, r + 4, PAPER);
      strokeCircle(0, 0, r + 4.5, '#002fa7', 1.6);
    }
    fillCircle(0, 0, r, '#002fa7');
    fillCircle(-0.2 * r, -0.18 * r, 0.5 * r, '#eef2fc');
    g.restore();
  }

  function drawLabelText(text, x, y, color, size, weight = '600') {
    g.save();
    g.font = `${weight} ${size}px "Atkinson Hyperlegible Next",system-ui,sans-serif`;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.lineJoin = 'round';
    g.strokeStyle = PAPER;
    g.lineWidth = 4.6;
    g.strokeText(text, x, y);
    g.fillStyle = color;
    g.fillText(text, x, y);
    g.restore();
  }

  function fillRoundPill(x, y, w, h, rad) {
    const r = Math.min(rad, w * 0.5, h * 0.5);
    g.beginPath();
    g.moveTo(x + r, y);
    g.lineTo(x + w - r, y);
    g.quadraticCurveTo(x + w, y, x + w, y + r);
    g.lineTo(x + w, y + h - r);
    g.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    g.lineTo(x + r, y + h);
    g.quadraticCurveTo(x, y + h, x, y + h - r);
    g.lineTo(x, y + r);
    g.quadraticCurveTo(x, y, x + r, y);
    g.closePath();
  }

  // Exact segment-vs-box and segment-vs-circle checks to prevent leader lines from crossing bodies or labels.
  function segmentHitsCircle(x1, y1, x2, y2, cx, cy, r) {
    const dx = x2 - x1;
    const dy = y2 - y1;
    const len2 = dx * dx + dy * dy;
    if (len2 < 1e-4) return Math.hypot(cx - x1, cy - y1) < r;
    const t = clamp(((cx - x1) * dx + (cy - y1) * dy) / len2, 0, 1);
    const px = x1 + t * dx;
    const py = y1 + t * dy;
    return Math.hypot(cx - px, cy - py) < r;
  }

  function segmentHitsBox(x1, y1, x2, y2, box) {
    const [l, t, r, b] = box;
    for (let i = 1; i < 8; i++) {
      const f = i / 8;
      const px = x1 + (x2 - x1) * f;
      const py = y1 + (y2 - y1) * f;
      if (px >= l && px <= r && py >= t && py <= b) return true;
    }
    return false;
  }

  // Collision-aware label placement in two strict sub-passes:
  // Pass 1 computes non-overlapping outward-radial placements;
  // Pass 2 draws ALL leader lines; Pass 3 draws ALL opaque paper pills & text strictly on top.
  function drawLabels() {
    labelsAt = [];
    const narrow = width < 460;
    const baseSize = narrow ? clamp(width * 0.033, 11, 12.4) : clamp(width * 0.019, 12, 15.5);
    const satSize = narrow ? 10 : clamp(baseSize - 1.5, 10.5, 13);
    const bottomPad = !hasInteracted && badge3d ? (narrow ? 44 : 40) : 6;

    // Hard obstacle circles/boxes: Sun, 6 Flagship Planets, Comet.
    const coreBodies = [sunNode, comet, ...planetNodes];
    const coreBoxes = coreBodies.map(b => [
      b.x - b.r - 3.5, b.y - b.r - 3.5, b.x + b.r + 3.5, b.y + b.r + 3.5,
    ]);
    const satBoxes = satNodes.map(s => [
      s.x - s.r - 3.5, s.y - s.r - 3.5, s.x + s.r + 3.5, s.y + s.r + 3.5,
    ]);
    const labelBoxes = [];
    if (!hasInteracted && badge3d) {
      labelBoxes.push([0, height - bottomPad, Math.min(width, narrow ? width : 272), height]);
    }

    const placed = [];

    function overlapsAny(cx, cy, half, high, list) {
      return list.some(b => cx + half > b[0] && cx - half < b[2] && cy + high > b[1] && cy - high < b[3]);
    }

    function leaderCrossesObstacle(body, cx, cy, half, high) {
      const lx = clamp(body.x, cx - half, cx + half);
      const ly = clamp(body.y, cy - high, cy + high);
      const ang = Math.atan2(ly - body.y, lx - body.x);
      const sx = body.x + body.r * cos(ang);
      const sy = body.y + body.r * sin(ang);
      for (const other of coreBodies) {
        if (other.uid === body.uid) continue;
        if (segmentHitsCircle(sx, sy, lx, ly, other.x, other.y, other.r + 4)) return true;
      }
      for (const box of labelBoxes) {
        if (segmentHitsBox(sx, sy, lx, ly, box)) return true;
      }
      return false;
    }

    function tryPlace(body, text, color, size, weight, allowLeader) {
      if (body.x < -12 || body.x > width + 12 || body.y < -12 || body.y > height + 12) return false;
      g.font = `${weight} ${size}px "Atkinson Hyperlegible Next",system-ui,sans-serif`;
      const half = g.measureText(text).width * 0.5 + (narrow ? 5.5 : 7);
      const high = Math.max(8.5, size * 0.68);
      const pad = body.r + (body.ringed ? (narrow ? 13 : 20) : body.hasPrism ? (narrow ? 13 : 20) : (narrow ? 10 : 14));

      // Outward radial bias away from the Sun so upper-half planets label above and lower-half planets label below.
      const rvx = body.x - sunNode.x;
      const rvy = body.y - sunNode.y;
      const rlen = Math.hypot(rvx, rvy) || 1;
      const ux = rvx / rlen;
      const uy = rvy / rlen;
      const prefY = rvy < -8 ? -1 : rvy > 8 ? 1 : (body.y < height * 0.5 ? -1 : 1);
      const prefX = rvx >= 0 ? 1 : -1;

      const inBounds = (cx, cy) =>
        cx >= half + 3 && cx <= width - half - 3 &&
        cy >= high + 3 && cy <= height - bottomPad - high - 2;

      const clearHard = (cx, cy) =>
        inBounds(cx, cy) &&
        !overlapsAny(cx, cy, half, high, coreBoxes) &&
        !overlapsAny(cx, cy, half, high, labelBoxes);

      // Candidate local offsets ordered along outward radial direction first.
      const offsets = [
        [0, prefY],
        [prefX * 0.78, prefY],
        [prefX, 0],
        [ux, uy],
        [-prefX * 0.75, prefY],
        [0, prefY * 1.38],
        [prefX * 0.9, prefY * 1.25],
        [-prefX, 0],
        [0, -prefY],
        [prefX * 0.78, -prefY],
        [-prefX * 0.78, -prefY],
      ];

      let chosen = null;

      // Stage 1: clean local slot avoiding core bodies, labels, AND satellites.
      for (const [ix, iy] of offsets) {
        const cx = clamp(body.x + ix * (pad + (Math.abs(ix) > 0.2 ? half * 0.74 : 0)), half + 3, width - half - 3);
        const cy = clamp(body.y + iy * (pad + (Math.abs(iy) > 0.2 ? high * 0.42 : 0)), high + 3, height - bottomPad - high - 2);
        if (clearHard(cx, cy) && !overlapsAny(cx, cy, half, high, satBoxes)) {
          chosen = { x: cx, y: cy, leader: false };
          break;
        }
      }

      // Stage 2 (especially helpful on compact 390px screens): allow local outward slot overlapping only a tiny satellite moon
      // rather than throwing a flagship label into the wrong hemisphere across another planet!
      if (!chosen) {
        for (const [ix, iy] of offsets.slice(0, 8)) {
          const cx = clamp(body.x + ix * (pad + (Math.abs(ix) > 0.2 ? half * 0.74 : 0)), half + 3, width - half - 3);
          const cy = clamp(body.y + iy * (pad + (Math.abs(iy) > 0.2 ? high * 0.42 : 0)), high + 3, height - bottomPad - high - 2);
          if (clearHard(cx, cy)) {
            chosen = { x: cx, y: cy, leader: false };
            break;
          }
        }
      }

      // Stage 3: collision-free leader fallback that strongly penalizes crossing planets/labels or flipping hemisphere.
      if (!chosen && allowLeader) {
        const allBoxes = [...coreBoxes, ...labelBoxes];
        const xs = [body.x, body.x + prefX * (pad + half), half + 4, width - half - 4];
        const ys = [body.y + prefY * (pad + high), body.y, high + 4, height - bottomPad - high - 3];
        for (const [l, t, rB, bB] of allBoxes) {
          xs.push(l - half - 3, rB + half + 3);
          ys.push(t - high - 3, bB + high + 3);
        }
        let bestScore = Infinity;
        for (const cx of xs) {
          for (const cy of ys) {
            if (!clearHard(cx, cy)) continue;
            let score = (cx - body.x) ** 2 + (cy - body.y) ** 2;
            if (overlapsAny(cx, cy, half, high, satBoxes)) score += 18000;
            if (Math.abs(rvy) > 16 && (cy - sunNode.y) * rvy < 0) score += 60000;
            if (leaderCrossesObstacle(body, cx, cy, half, high)) score += 1000000;
            if (score < bestScore) {
              bestScore = score;
              chosen = { x: cx, y: cy, leader: Math.hypot(cx - body.x, cy - body.y) > pad + high + 6 };
            }
          }
        }
      }

      if (!chosen) return false;

      const box = [chosen.x - half, chosen.y - high, chosen.x + half, chosen.y + high];
      labelBoxes.push(box);
      labelsAt.push({ x: chosen.x, y: chosen.y, half, high, uid: body.uid });
      placed.push({ body, text, color, size, weight, x: chosen.x, y: chosen.y, half, high, leader: chosen.leader });
      return true;
    }

    // 1. Place all 6 Flagship Planet labels (selected, hovered & in-lens first, then front-most zCam).
    const sortedPlanets = [...planetNodes].sort((a, b) => {
      const aPrio = (a.uid === selectedUid ? 4 : 0) + (a.uid === hoverUid ? 2 : 0) + (matchesLens(a) ? 1 : 0);
      const bPrio = (b.uid === selectedUid ? 4 : 0) + (b.uid === hoverUid ? 2 : 0) + (matchesLens(b) ? 1 : 0);
      if (aPrio !== bPrio) return bPrio - aPrio;
      return a.zCam - b.zCam;
    });
    for (const p of sortedPlanets) {
      const weight = p.uid === selectedUid || p.uid === hoverUid ? '700' : '600';
      tryPlace(p, p.title, p.labelInk, baseSize, weight, true);
    }

    // 2. Place active/hovered non-planet node label (Satellite, Lab, Education, Sun, or Note).
    for (const specialUid of [hoverUid, selectedUid]) {
      if (!specialUid || specialUid === 'comet') continue;
      const body = byId.get(specialUid);
      if (!body || body.kind === 'planet') continue;
      if (labelsAt.some(l => l.uid === body.uid)) continue;
      const txt = body.kind === 'note'
        ? String(body.noteNum).padStart(2, '0') + ' · ' + body.title
        : body.title;
      tryPlace(body, txt, body.color || INK, satSize, '650', false);
    }

    // 3. When zoomed in (zoom >= 1.55) or a Constellation Lens is active, reveal satellite labels cleanly.
    if (cam.zoom >= 1.55 || activeLens !== 'all') {
      const visibleSats = satNodes
        .filter(s => !labelsAt.some(l => l.uid === s.uid) && matchesLens(s))
        .sort((a, b) => a.zCam - b.zCam);
      for (const s of visibleSats) {
        tryPlace(s, s.title, s.color || INK, satSize, '560', false);
      }
    }

    // Sub-pass A: draw ALL leader lines strictly BEFORE any label pills.
    for (const item of placed) {
      if (!item.leader) continue;
      const { body, x, y, half, high, color } = item;
      const lx = clamp(body.x, x - half, x + half);
      const ly = clamp(body.y, y - high, y + high);
      const ang = Math.atan2(ly - body.y, lx - body.x);
      g.save();
      g.globalAlpha = Math.max(0.32, nodeAlpha(body) * 0.85);
      drawPath(
        [[body.x + body.r * cos(ang), body.y + body.r * sin(ang)], [lx, ly]],
        color,
        0.95
      );
      g.restore();
    }

    // Sub-pass B: draw ALL opaque cream-paper pill backdrops & label text strictly ON TOP of leaders, rings, and comet tail.
    for (const item of placed) {
      const { body, text, color, size, weight, x, y, half, high } = item;
      const alpha = nodeAlpha(body);
      const isDimmed = alpha < 0.5;

      g.save();
      g.globalAlpha = 1;
      fillRoundPill(x - half, y - high, half * 2, high * 2, 6);
      g.fillStyle = PAPER;
      g.fill();
      if (!isDimmed && (body.uid === selectedUid || body.uid === hoverUid)) {
        g.strokeStyle = color;
        g.globalAlpha = 0.28;
        g.lineWidth = 1;
        g.stroke();
      }
      g.restore();

      g.save();
      g.globalAlpha = isDimmed ? 0.36 : 1;
      drawLabelText(text, x, y, color, size, weight);
      g.restore();
    }
  }

  // Main render pass with strict depth-sorted painter's algorithm.
  function paint() {
    if (!width || !height) return;
    updatePositions();

    // Smooth camera follow when zoomed in on a chosen body.
    if (followUid && cam.zoom > 1.05 && !activePointers.size) {
      const target = byId.get(followUid);
      if (target) {
        const wantX = cam.panX + (width * 0.5 - target.x);
        const wantY = cam.panY + (height * 0.5 - target.y);
        const [cx, cy] = clampPanValues(wantX, wantY, cam.zoom);
        cam.targetPanX = cx;
        cam.targetPanY = cy;
      }
    }

    g.clearRect(0, 0, width, height);
    g.lineJoin = 'round';
    g.lineCap = 'round';

    drawSkyBackdrop();

    // Compute back & front halves of all 6 flagship orbital rings.
    const ringHalves = planetNodes.map(p => ({ p, ...buildRingSegments(p) }));
    for (const r of ringHalves) drawRingHalf(r.p, r.backSegs, false);

    drawSatelliteTethers();
    const ringedPeers = drawObsidianArcs();

    // Depth-sorted painter queue: back-most (largest zCam) first, front-most last.
    const queue = [
      { kind: 'front-rings', zCam: -0.004 },
      { kind: 'sun', node: sunNode, zCam: sunNode.zCam },
      { kind: 'comet', node: comet, zCam: comet.zCam },
      ...planetNodes.map(node => ({ kind: 'planet', node, zCam: node.zCam })),
      ...satNodes.map(node => ({ kind: 'satellite', node, zCam: node.zCam })),
      ...noteNodes.map(node => ({ kind: 'note', node, zCam: node.zCam })),
    ];
    queue.sort((a, b) => b.zCam - a.zCam);

    for (const item of queue) {
      if (item.kind === 'front-rings') {
        for (const r of ringHalves) drawRingHalf(r.p, r.frontSegs, true);
      } else if (item.kind === 'sun') {
        drawSun();
      } else if (item.kind === 'planet') {
        drawPlanet(item.node);
      } else if (item.kind === 'satellite') {
        drawSatellite(item.node);
      } else if (item.kind === 'note') {
        drawNoteAsteroid(item.node, ringedPeers);
      } else if (item.kind === 'comet') {
        drawComet();
      }
    }

    drawLabels();
    targets = [...planetNodes, ...satNodes, sunNode, comet, ...noteNodes];
  }

  // Camera spring physics.
  function hasSpringWork() {
    return (
      Math.abs(cam.targetYaw - cam.yaw) > 0.0005 ||
      Math.abs(cam.targetPitch - cam.pitch) > 0.0005 ||
      Math.abs(cam.targetZoom - cam.zoom) > 0.0005 ||
      Math.abs(cam.targetPanX - cam.panX) > 0.25 ||
      Math.abs(cam.targetPanY - cam.panY) > 0.25 ||
      Math.abs(cam.velYaw) > 0.0004 ||
      Math.abs(cam.velPitch) > 0.0004
    );
  }

  function snapCamera() {
    cam.yaw = cam.targetYaw;
    cam.pitch = cam.targetPitch;
    cam.zoom = cam.targetZoom;
    cam.panX = cam.targetPanX;
    cam.panY = cam.targetPanY;
    cam.velYaw = 0;
    cam.velPitch = 0;
  }

  function stepCamera(dt) {
    if (reduced.matches) {
      snapCamera();
      return;
    }
    // Apply flick release inertia when no pointer is held.
    if (!activePointers.size) {
      if (Math.abs(cam.velYaw) > 0.0004 || Math.abs(cam.velPitch) > 0.0004) {
        cam.targetYaw += cam.velYaw * dt;
        cam.targetPitch = clamp(cam.targetPitch + cam.velPitch * dt, MIN_PITCH, MAX_PITCH);
        const decay = Math.exp(-7.5 * dt);
        cam.velYaw *= decay;
        cam.velPitch *= decay;
      } else {
        cam.velYaw = 0;
        cam.velPitch = 0;
      }
    }
    // Critically damped exponential spring toward targets.
    const k = 1 - Math.exp(-10.5 * dt);
    cam.yaw += (cam.targetYaw - cam.yaw) * k;
    cam.pitch += (cam.targetPitch - cam.pitch) * k;
    cam.zoom += (cam.targetZoom - cam.zoom) * k;
    cam.panX += (cam.targetPanX - cam.panX) * k;
    cam.panY += (cam.targetPanY - cam.panY) * k;

    if (!hasSpringWork()) snapCamera();
  }

  function shouldAnimate() {
    if (!seen || document.hidden) return false;
    if (hasSpringWork()) return true;
    return !paused && hoverUid === null && !activePointers.size;
  }

  function tick(now) {
    raf = 0;
    if (!shouldAnimate()) return;
    const dt = lastTs ? clamp((now - lastTs) / 1000, 0.001, 0.08) : 1 / 60;
    lastTs = now;

    if (!paused && hoverUid === null && !activePointers.size) {
      time += CLOCK_RATE * dt;
    }
    stepCamera(dt);
    syncZoomControls();
    paint();

    if (shouldAnimate()) raf = requestAnimationFrame(tick);
  }

  function schedule() {
    if (!shouldAnimate()) {
      if (raf) cancelAnimationFrame(raf);
      raf = 0;
      lastTs = 0;
    } else if (!raf) {
      lastTs = 0;
      raf = requestAnimationFrame(tick);
    }
  }

  function syncZoomControls() {
    const pct = Math.round(cam.targetZoom * 100);
    if (fitBtn) fitBtn.textContent = pct + '%';
    if (outBtn) outBtn.disabled = cam.targetZoom <= MIN_ZOOM + 0.01;
    if (inBtn) inBtn.disabled = cam.targetZoom >= MAX_ZOOM - 0.01;
    canvas.classList.toggle('magnified', cam.targetZoom > 1.03);
  }

  function setZoom(nextZoom, anchorX = width * 0.5, anchorY = height * 0.5, instant = false) {
    const z = clamp(nextZoom, MIN_ZOOM, MAX_ZOOM);
    const ratio = z / cam.targetZoom;
    const rawX = (cam.targetPanX + width * 0.5 - anchorX) * ratio + anchorX - width * 0.5;
    const rawY = (cam.targetPanY + height * 0.5 - anchorY) * ratio + anchorY - height * 0.5;
    const [px, py] = clampPanValues(rawX, rawY, z);
    cam.targetZoom = z;
    cam.targetPanX = px;
    cam.targetPanY = py;
    if (instant || reduced.matches) snapCamera();
    syncZoomControls();
    paint();
    schedule();
  }

  function reset3DView() {
    followUid = null;
    cam.targetYaw = DEFAULT_YAW;
    cam.targetPitch = DEFAULT_PITCH;
    cam.targetZoom = 1;
    cam.targetPanX = 0;
    cam.targetPanY = 0;
    cam.velYaw = 0;
    cam.velPitch = 0;
    if (reduced.matches) snapCamera();
    syncZoomControls();
    paint();
    schedule();
  }

  function flyToNode(node, desiredZoom = null) {
    if (!node) return;
    // Gently rotate yaw so the chosen body rotates toward the comfortable front-center arc.
    if (node.kind === 'planet' || node.kind === 'satellite' || node.kind === 'lab' || node.kind === 'education') {
      const angle = Math.atan2(node.wx, -node.wz);
      const target = -angle * 0.42 + DEFAULT_YAW * 0.58;
      // Shortest angular path.
      let delta = ((target - cam.targetYaw + PI) % TURN + TURN) % TURN - PI;
      cam.targetYaw += clamp(delta, -0.65, 0.65);
      cam.targetPitch = clamp(node.kind === 'education' ? 0.50 : 0.60, MIN_PITCH, MAX_PITCH);
    }
    if (desiredZoom !== null) {
      cam.targetZoom = clamp(desiredZoom, MIN_ZOOM, MAX_ZOOM);
      followUid = cam.targetZoom > 1.05 ? node.uid : null;
    } else if (cam.targetZoom > 1.05) {
      followUid = node.uid;
    } else {
      cam.targetPanX = 0;
      cam.targetPanY = 0;
    }
    if (reduced.matches) snapCamera();
    syncZoomControls();
    paint();
    schedule();
  }

  function setPaused(value) {
    paused = value;
    if (playBtn) {
      playBtn.textContent = paused ? 'Play' : 'Pause';
      playBtn.setAttribute('aria-pressed', String(paused));
    }
    schedule();
  }

  function clearHover() {
    hoverUid = null;
    if (hint) hint.hidden = true;
    canvas.style.cursor = '';
    schedule();
  }

  function dismissBadge() {
    if (!hasInteracted && badge3d) {
      hasInteracted = true;
      badge3d.classList.add('is-dismissed');
    }
  }

  // Synchronize Selected work panel below WITHOUT jarring scroll hijack.
  function syncWorkBelow(planetKey) {
    if (typeof window.selectFolioProject === 'function') {
      window.selectFolioProject(planetKey, false);
      return;
    }
    const idx = workLinks.findIndex(a => a.dataset.pick === planetKey);
    if (idx < 0) return;
    for (let i = 0; i < workLinks.length; i++) {
      if (i === idx) workLinks[i].setAttribute('aria-current', 'location');
      else workLinks[i].removeAttribute('aria-current');
      if (workPanels[i]) workPanels[i].hidden = i !== idx;
    }
  }

  function jumpToInteractiveDemo(planetKey) {
    if (observatory.classList.contains('is-theater')) toggleTheater(false);
    if (typeof window.selectFolioProject === 'function') {
      window.selectFolioProject(planetKey, true);
      return;
    }
    const link = workLinks.find(a => a.dataset.pick === planetKey);
    if (link) {
      link.click();
    } else {
      const target = document.getElementById(planetKey) || document.getElementById('projects');
      target?.scrollIntoView({ behavior: reduced.matches ? 'auto' : 'smooth', block: 'start' });
    }
  }

  // Build grouped <select class="sky-jump"> menu.
  function el(parent, tag, text, cls) {
    const node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = text;
    if (cls) node.className = cls;
    parent.append(node);
    return node;
  }

  if (menu) {
    menu.replaceChildren();
    function addGroup(label, items) {
      if (!items.length) return;
      const grp = el(menu, 'optgroup', '');
      grp.label = label;
      for (const [val, txt] of items) {
        const opt = el(grp, 'option', txt);
        opt.value = val;
      }
    }
    addGroup('Center', [['sun', '☀ ' + sunNode.title]]);
    addGroup('Flagship planets (6)', planetNodes.map(p => [p.uid, p.title + ' · ' + p.subject]));
    addGroup(
      'Satellites in orbit (9)',
      satNodes.filter(s => s.kind === 'satellite').map(s => [s.uid, s.title + ' · ' + s.subject])
    );
    addGroup(
      'Browser labs (3)',
      satNodes.filter(s => s.kind === 'lab').map(s => [s.uid, s.title + ' · ' + s.subject])
    );
    addGroup(
      'Education (2)',
      satNodes.filter(s => s.kind === 'education').map(s => [s.uid, s.title])
    );
    for (const part of partNames) {
      addGroup(
        part,
        noteNodes
          .filter(n => n.part === part)
          .map(n => [n.uid, String(n.noteNum).padStart(2, '0') + ' · ' + n.title])
      );
    }
  }

  // Populate docked .sky-inspector panel.
  function updateGuideComet() {
    if (!guide) return;
    const spans = guide.querySelectorAll('span');
    const lastSpan = spans[spans.length - 1];
    if (lastSpan) {
      const targetN = String(cometTargetNum()).padStart(2, '0');
      lastSpan.textContent = 'Comet shortcut → Note ' + targetN;
    }
  }

  function renderInspector(uid) {
    const node = byId.get(uid);
    if (!node || !detail) return;
    detail.replaceChildren();
    updateGuideComet();

    const kindLabels = {
      sun: 'Center · T-Shaped Profile',
      planet: 'Flagship Planet',
      satellite: 'Satellite Project',
      lab: 'Browser Lab',
      education: 'Education Beacon',
      note: 'Ch. ' + String(node.noteNum || 1).padStart(2, '0') + ' / ' + (node.part || ''),
    };

    const metaRow = el(detail, 'div', '', 'sky-meta-row');
    const kindPill = el(metaRow, 'span', kindLabels[node.kind] || node.kind, 'sky-kind-pill is-' + node.kind);
    if (node.color) kindPill.style.setProperty('--node-accent', node.color);
    if (node.cluster && universe.clusters?.[node.cluster]) {
      el(metaRow, 'span', universe.clusters[node.cluster].label, 'sky-cluster-pill');
    }

    el(detail, 'h3', node.title);
    if (node.subject) el(detail, 'p', node.subject, 'sky-subject');
    el(detail, 'p', node.kind === 'note' ? node.intro : node.summary, 'sky-summary');

    // Primary action buttons placed immediately above the fold before detail cues.
    const actions = el(detail, 'div', '', 'sky-actions');
    if (node.kind === 'planet') {
      const demoBtn = el(actions, 'a', 'Try interactive demo ↓', 'go');
      demoBtn.href = '#' + node.key;
      demoBtn.addEventListener('click', e => {
        e.preventDefault();
        jumpToInteractiveDemo(node.key);
      });

      const caseLink = el(actions, 'a', 'Open case study →', 'sky-secondary-link');
      caseLink.href = node.href;

      if (node.liveUrl) {
        const live = el(actions, 'a', node.key === 'spartina-studio' ? 'Live 3D studio ↗' : 'Live ↗', 'sky-secondary-link');
        live.href = node.liveUrl;
        if (/^https?:/.test(node.liveUrl)) {
          live.target = '_blank';
          live.rel = 'noopener';
        }
      }
      if (node.chapter) {
        const ch = el(actions, 'a', 'Read note ↗', 'sky-secondary-link');
        ch.href = new URL(node.chapter + '.html', bookBase).href;
      }
    } else if (node.kind === 'satellite' || node.kind === 'lab') {
      const openA = el(
        actions,
        'a',
        node.kind === 'lab' ? 'Open browser lab →' : 'Open case study →',
        'go'
      );
      openA.href = node.href;
      if (node.chapter) {
        const ch = el(actions, 'a', 'Read note ↗', 'sky-secondary-link');
        ch.href = new URL(node.chapter + '.html', bookBase).href;
      }
    } else if (node.kind === 'note') {
      const ch = el(actions, 'a', 'Read chapter ' + String(node.noteNum).padStart(2, '0') + ' ↗', 'go');
      ch.href = new URL(node.url, bookBase).href;
    } else {
      const bg = el(actions, 'a', 'Experience & education ↓', 'go');
      bg.href = '#background';
      bg.addEventListener('click', e => {
        e.preventDefault();
        if (observatory.classList.contains('is-theater')) toggleTheater(false);
        document.getElementById('background')?.scrollIntoView({
          behavior: reduced.matches ? 'auto' : 'smooth',
          block: 'start',
        });
      });
    }

    // Compact #c / #e / #d / #v learning cues when present.
    if (node.cues) {
      const cueList = el(detail, 'dl', '', 'sky-cues');
      const cueMeta = [
        ['c', 'Context'],
        ['e', 'Example'],
        ['d', 'Idea'],
        ['v', 'Verified'],
      ];
      for (const [key, label] of cueMeta) {
        if (!node.cues[key]) continue;
        const row = el(cueList, 'div', '', 'sky-cue is-' + key);
        el(row, 'dt', label);
        el(row, 'dd', node.cues[key]);
      }
    }

    // Obsidian link buttons helper.
    function addLinkList(heading, items, cls = '') {
      if (!items.length) return;
      el(detail, 'h4', heading, cls);
      for (const item of items) {
        const btn = el(detail, 'button', '', 'sky-link-btn');
        btn.type = 'button';
        const left = el(btn, 'span', item.text, 'sky-link-label');
        if (item.sub) el(left, 'small', item.sub, 'sky-link-sub');
        if (item.badge) {
          const tag = el(btn, 'span', item.badge, 'sky-rel');
          if (item.badgeTitle) {
            tag.title = item.badgeTitle;
            tag.setAttribute('aria-label', item.badgeTitle);
          }
        }
        btn.addEventListener('click', () => {
          selectNode(item.uid, { updateHash: true, fly: true });
          menu?.focus({ preventScroll: true });
        });
      }
    }

    if (node.kind === 'note') {
      const owners = bodiesByNoteNum.get(node.noteNum) || [];
      addLinkList(
        'Related planets & satellites',
        owners.map(o => ({ uid: o.uid, text: o.title, sub: o.subject, badge: '↗' })),
        'planets'
      );

      const idx = node.noteIdx;
      const inAll = noteIncoming[idx];
      const outAll = node.next.map(v => v - 1);
      const inSet = new Set(inAll);
      const outSet = new Set(outAll);
      const mutual = outAll.filter(i => inSet.has(i));
      const inOnly = inAll.filter(i => !outSet.has(i));
      const outOnly = outAll.filter(i => !inSet.has(i));
      const numStr = String(node.noteNum).padStart(2, '0');

      const mapNote = (i, badge, badgeTitle) => ({
        uid: 'note-' + (i + 1),
        text: String(i + 1).padStart(2, '0') + ' · ' + notes[i].title,
        badge,
        badgeTitle,
      });

      addLinkList('Mutual links with note ' + numStr, mutual.map(i => mapNote(i, '↔', 'Links both ways')), 'mutual');
      addLinkList('Links to note ' + numStr, inOnly.map(i => mapNote(i, '←', 'Incoming link')), 'incoming');
      addLinkList('Links from note ' + numStr, outOnly.map(i => mapNote(i, '→', 'Outgoing link')), 'outgoing');
    } else if (node.kind === 'sun') {
      addLinkList(
        '6 Flagship planets',
        planetNodes.map(p => ({ uid: p.uid, text: p.title, sub: p.subject, badge: '→' })),
        'planets'
      );
    } else {
      // Parent planet link for satellites.
      if (node.parent && byId.has(node.parent) && node.parent !== 'sun') {
        const parent = byId.get(node.parent);
        addLinkList(
          'Orbits flagship planet',
          [{ uid: parent.uid, text: parent.title, sub: parent.subject, badge: '↑' }],
          'planets'
        );
      }

      // Moons orbiting this planet.
      if (node.kind === 'planet') {
        const moons = satNodes.filter(s => s.parent === node.uid);
        addLinkList(
          'Satellites in local orbit',
          moons.map(m => ({ uid: m.uid, text: m.title, sub: m.subject, badge: m.kind === 'lab' ? 'Lab' : 'Moon' })),
          'planets'
        );
      }

      // Conceptual Obsidian edges across the universe.
      const rels = edgesByUid.get(node.uid) || [];
      const seenPeers = new Set();
      const peerItems = [];
      for (const r of rels) {
        if (seenPeers.has(r.peer)) continue;
        seenPeers.add(r.peer);
        const peer = byId.get(r.peer);
        if (!peer) continue;
        peerItems.push({
          uid: peer.uid,
          text: peer.title,
          sub: r.label,
          badge: r.dir === 'in' ? '←' : '→',
        });
      }
      addLinkList('Connected ideas & planets', peerItems, 'outgoing');

      // Linked handbook notes.
      const noteIds = [];
      if (node.chapterIndex) noteIds.push(node.chapterIndex);
      for (const num of node.notes || []) {
        if (!noteIds.includes(num)) noteIds.push(num);
      }
      addLinkList(
        'Linked engineering notes',
        noteIds.slice(0, 6).map(num => ({
          uid: 'note-' + num,
          text: String(num).padStart(2, '0') + ' · ' + notes[num - 1].title,
          badge: '↗',
        })),
        'incoming'
      );
    }

    if (detail) {
      detail.scrollTop = 0;
      syncInspectorScrollFade();
    }
  }

  function syncInspectorScrollFade() {
    if (!inspector || !detail) return;
    const scrollable = detail.scrollHeight > detail.clientHeight + 4;
    const atBottom = detail.scrollTop + detail.clientHeight >= detail.scrollHeight - 4;
    inspector.classList.toggle('has-more-below', scrollable && !atBottom);
  }

  if (detail) {
    detail.addEventListener('scroll', syncInspectorScrollFade, { passive: true });
  }

  function selectNode(uid, opts = {}) {
    const resolved = byId.has(uid) ? uid : aliasToUid.get(String(uid)) || planetNodes[0].uid;
    const node = byId.get(resolved);
    if (!node) return;

    selectedUid = resolved;
    if (menu) menu.value = resolved;

    if (opts.updateHash) {
      const hashVal = node.kind === 'note' ? '#sky-' + node.noteNum : '#sky-' + node.uid;
      history.replaceState(null, '', hashVal);
    }

    if (node.kind === 'planet' && opts.syncWork !== false) {
      syncWorkBelow(node.key);
    }

    renderInspector(resolved);

    if (opts.fly) {
      flyToNode(node, opts.zoom ?? null);
    } else {
      paint();
    }
  }

  // Constellation lens filter (auto-focuses matching primary flagship planet when switching lenses).
  function applyLens(lens) {
    activeLens = universe.clusters?.[lens] ? lens : 'all';
    for (const btn of lensBtns) {
      btn.setAttribute('aria-pressed', String(btn.dataset.lens === activeLens));
    }
    if (activeLens !== 'all') {
      const cur = byId.get(selectedUid);
      if (!cur || cur.cluster !== activeLens) {
        const matchPlanet = planetNodes.find(p => p.cluster === activeLens) || planetNodes.find(matchesLens);
        if (matchPlanet) {
          selectNode(matchPlanet.uid, { updateHash: false, fly: false, syncWork: true });
        }
      }
    }
    const cfg = universe.clusters?.[activeLens];
    if (cfg) {
      followUid = null;
      cam.targetYaw = cfg.yaw;
      cam.targetPitch = cfg.pitch;
      if (reduced.matches) snapCamera();
    }
    paint();
    schedule();
  }

  // In-place theater full-view toggle (zero modal dialog trap!).
  function toggleTheater(force) {
    const next = typeof force === 'boolean' ? force : !observatory.classList.contains('is-theater');
    observatory.classList.toggle('is-theater', next);
    if (theaterBtn) {
      theaterBtn.setAttribute('aria-pressed', String(next));
      theaterBtn.textContent = next ? 'Exit full view' : 'Full view';
    }
    resize();
  }

  // Hit-testing in projected 2D screen coordinates (front-most bodies win).
  function canvasPoint(e) {
    const r = canvas.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }

  function hitTest(pt) {
    // Check clickable labels first for crisp planet/satellite selection.
    for (const lbl of labelsAt) {
      if (Math.abs(pt.x - lbl.x) <= lbl.half && Math.abs(pt.y - lbl.y) <= lbl.high + 2) {
        const body = byId.get(lbl.uid);
        if (body) return body;
      }
    }

    let best = null;
    let bestScore = Infinity;
    for (const body of targets) {
      const d = Math.hypot(pt.x - body.x, pt.y - body.y);
      const pad = body.kind === 'planet' || body.kind === 'sun'
        ? Math.max(body.r + 7, 17)
        : body.kind === 'note'
          ? Math.max(body.r + 5, cam.zoom > 1.3 ? 11 : 8)
          : Math.max(body.r + 6, 13);
      if (d <= pad) {
        // Favor closer-to-camera bodies and tighter hit ratios.
        const prio = body.kind === 'planet' ? 0.85 : body.kind === 'note' ? 1.15 : 0.95;
        const score = (d / pad) * prio + (body.zCam + 2) * 0.08;
        if (score < bestScore) {
          bestScore = score;
          best = body;
        }
      }
    }
    return best;
  }

  function handleHover(pt) {
    const body = hitTest(pt);
    if (!body) {
      if (hoverUid !== null) {
        clearHover();
        paint();
      }
      return;
    }
    if (hoverUid === body.uid) return;
    hoverUid = body.uid;
    canvas.style.cursor = 'pointer';

    if (hint) {
      if (body.uid === 'comet') {
        const num = cometTargetNum();
        hint.textContent = 'Comet shortcut → ' + num + ' · ' + notes[num - 1].title;
      } else if (body.kind === 'note') {
        hint.textContent = String(body.noteNum).padStart(2, '0') + ' · ' + body.title;
      } else {
        hint.textContent = body.title + (body.subject ? ' · ' + body.subject : '');
      }
      hint.hidden = false;
      hint.style.left = clamp(pt.x - hint.offsetWidth * 0.5, 6, Math.max(6, width - hint.offsetWidth - 6)) + 'px';
      hint.style.top = (pt.y > hint.offsetHeight + 28 ? pt.y - hint.offsetHeight - 20 : pt.y + 18) + 'px';
    }
    schedule();
    paint();
  }

  function activateHit(body) {
    if (!body) return;
    dismissBadge();
    clearHover();
    if (body.uid === 'comet') {
      selectNode('note-' + cometTargetNum(), { updateHash: true, fly: true });
    } else {
      selectNode(body.uid, { updateHash: true, fly: true });
    }
  }

  // Pointer gestures: Drag -> 3D orbit (yaw + pitch), Shift+Drag -> pan, Pinch -> zoom, Click -> focus.
  function pointerGesture() {
    const pts = [...activePointers.values()];
    if (pts.length < 2) return pts[0] || null;
    const [a, b] = pts;
    return {
      x: (a.x + b.x) * 0.5,
      y: (a.y + b.y) * 0.5,
      d: Math.hypot(a.x - b.x, a.y - b.y),
    };
  }

  canvas.addEventListener('pointerdown', e => {
    if (e.button !== 0) return;
    const pt = canvasPoint(e);
    activePointers.set(e.pointerId, pt);
    canvas.setPointerCapture(e.pointerId);
    prevGesture = pointerGesture();
    dragStart = pt;
    dragShift = e.shiftKey;
    dragged = activePointers.size > 1;
    cam.velYaw = 0;
    cam.velPitch = 0;
    lastMoveTs = performance.now();
    clearHover();
  });

  canvas.addEventListener('pointermove', e => {
    const pt = canvasPoint(e);
    if (!activePointers.has(e.pointerId)) {
      if (e.pointerType === 'mouse' && !activePointers.size) handleHover(pt);
      return;
    }
    activePointers.set(e.pointerId, pt);
    const nowG = pointerGesture();
    if (!nowG || !prevGesture) return;

    const dx = nowG.x - prevGesture.x;
    const dy = nowG.y - prevGesture.y;
    if (!dragged && Math.hypot(nowG.x - dragStart.x, nowG.y - dragStart.y) < 4) return;

    dragged = true;
    followUid = null;
    dismissBadge();

    const nowTs = performance.now();
    const dt = Math.max(0.008, (nowTs - lastMoveTs) / 1000);
    lastMoveTs = nowTs;

    if (nowG.d && prevGesture.d) {
      // Two-finger pinch zoom + pan.
      setZoom(cam.targetZoom * (nowG.d / prevGesture.d), prevGesture.x, prevGesture.y, true);
      const [px, py] = clampPanValues(cam.targetPanX + dx, cam.targetPanY + dy, cam.targetZoom);
      cam.targetPanX = px;
      cam.targetPanY = py;
      cam.panX = px;
      cam.panY = py;
    } else if (dragShift || e.shiftKey) {
      // Shift+Drag -> pan in screen space.
      const [px, py] = clampPanValues(cam.targetPanX + dx, cam.targetPanY + dy, cam.targetZoom);
      cam.targetPanX = px;
      cam.targetPanY = py;
      cam.panX = px;
      cam.panY = py;
    } else {
      // Primary drag -> smooth 3D orbit (yaw & pitch).
      const dYaw = -dx * 0.0068;
      const dPitch = dy * 0.0062;
      cam.targetYaw += dYaw;
      cam.targetPitch = clamp(cam.targetPitch + dPitch, MIN_PITCH, MAX_PITCH);
      cam.yaw = cam.targetYaw;
      cam.pitch = cam.targetPitch;
      cam.velYaw = clamp(dYaw / dt, -4.5, 4.5);
      cam.velPitch = clamp(dPitch / dt, -3.5, 3.5);
    }

    prevGesture = nowG;
    paint();
  });

  function onPointerEnd(e) {
    if (!activePointers.delete(e.pointerId)) return;
    if (!dragged && e.type === 'pointerup') {
      activateHit(hitTest(canvasPoint(e)));
    }
    prevGesture = pointerGesture();
    schedule();
  }
  for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    canvas.addEventListener(ev, onPointerEnd);
  }
  canvas.addEventListener('pointerleave', clearHover);

  // Double-click flies smoothly in on a body (or resets zoom on empty space).
  canvas.addEventListener('dblclick', e => {
    const pt = canvasPoint(e);
    const body = hitTest(pt);
    dismissBadge();
    if (body && body.uid !== 'comet') {
      selectNode(body.uid, { updateHash: true, fly: true, zoom: cam.targetZoom < 1.65 ? 1.85 : 1 });
    } else if (cam.targetZoom > 1.1) {
      setZoom(1);
    } else {
      setZoom(1.65, pt.x, pt.y);
    }
  });

  // Scroll-safe wheel: keep normal vertical page scroll smooth unless zoomed, pinching, or in theater view.
  canvas.addEventListener('wheel', e => {
    const allowWheel = e.ctrlKey || e.metaKey || cam.targetZoom > 1.02 || observatory.classList.contains('is-theater');
    if (!allowWheel) return;
    e.preventDefault();
    const pt = canvasPoint(e);
    const step = clamp(e.deltaY * (e.deltaMode ? 16 : 1), -100, 100);
    setZoom(cam.targetZoom * Math.exp(-step * 0.0036), pt.x, pt.y);
  }, { passive: false });

  // Keyboard navigation on focused canvas.
  canvas.addEventListener('keydown', e => {
    if (e.ctrlKey || e.altKey || e.metaKey) return;
    switch (e.key) {
      case '+':
      case '=':
        setZoom(cam.targetZoom * 1.35);
        break;
      case '-':
        setZoom(cam.targetZoom / 1.35);
        break;
      case '0':
        followUid = null;
        setZoom(1);
        break;
      case 'r':
      case 'R':
        reset3DView();
        break;
      case ' ':
        setPaused(!paused);
        break;
      case 'ArrowLeft':
        followUid = null;
        if (e.shiftKey) cam.targetPanX = clampPanValues(cam.targetPanX + 40, cam.targetPanY, cam.targetZoom)[0];
        else cam.targetYaw += 0.16;
        break;
      case 'ArrowRight':
        followUid = null;
        if (e.shiftKey) cam.targetPanX = clampPanValues(cam.targetPanX - 40, cam.targetPanY, cam.targetZoom)[0];
        else cam.targetYaw -= 0.16;
        break;
      case 'ArrowUp':
        followUid = null;
        if (e.shiftKey) cam.targetPanY = clampPanValues(cam.targetPanX, cam.targetPanY + 40, cam.targetZoom)[1];
        else cam.targetPitch = clamp(cam.targetPitch - 0.12, MIN_PITCH, MAX_PITCH);
        break;
      case 'ArrowDown':
        followUid = null;
        if (e.shiftKey) cam.targetPanY = clampPanValues(cam.targetPanX, cam.targetPanY - 40, cam.targetZoom)[1];
        else cam.targetPitch = clamp(cam.targetPitch + 0.12, MIN_PITCH, MAX_PITCH);
        break;
      default:
        return;
    }
    e.preventDefault();
    if (reduced.matches) snapCamera();
    paint();
    schedule();
  });

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && observatory.classList.contains('is-theater')) {
      toggleTheater(false);
      theaterBtn?.focus({ preventScroll: true });
    }
  });

  // Wire UI toolbar & lens buttons.
  if (menu) menu.addEventListener('change', () => selectNode(menu.value, { updateHash: true, fly: true }));
  if (playBtn) playBtn.addEventListener('click', () => setPaused(!paused));
  if (outBtn) outBtn.addEventListener('click', () => setZoom(cam.targetZoom / 1.38));
  if (inBtn) inBtn.addEventListener('click', () => setZoom(cam.targetZoom * 1.38));
  if (fitBtn) fitBtn.addEventListener('click', () => { followUid = null; setZoom(1); });
  if (tiltBtn) tiltBtn.addEventListener('click', reset3DView);
  if (theaterBtn) theaterBtn.addEventListener('click', () => toggleTheater());
  for (const btn of lensBtns) {
    btn.addEventListener('click', () => applyLens(btn.dataset.lens));
  }

  // Hash routing (#sky, #sky-<1..51>, #sky-<key|slug>) + sync with Selected work below.
  function syncFromHash(scrollIfSky = true) {
    const hash = location.hash;
    const match = hash.match(/^#(?:sky(?:-([\w-]+))?|universe)$/);
    if (match) {
      const token = match[1];
      if (token) {
        const targetUid = aliasToUid.get(token) || (byId.has(token) ? token : null);
        if (targetUid) {
          selectNode(targetUid, { updateHash: false, fly: true });
        }
      }
      if (scrollIfSky) {
        observatory.scrollIntoView({ behavior: reduced.matches ? 'auto' : 'smooth', block: 'start' });
      }
      return;
    }
    const clean = hash.replace(/^#/, '');
    if (clean && aliasToUid.has(clean)) {
      const uid = aliasToUid.get(clean);
      if (byId.get(uid)?.kind === 'planet') {
        selectNode(uid, { updateHash: false, fly: false, syncWork: false });
      }
    }
  }

  window.addEventListener('hashchange', () => syncFromHash(true));

  // Ensure repeat clicks on in-page #sky, #sky-<id>, or #universe links always scroll and focus smoothly.
  document.addEventListener('click', e => {
    const link = e.target?.closest?.('a[href^="#sky"], a[href="#universe"]');
    if (!link || e.defaultPrevented || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button) return;
    const href = link.getAttribute('href');
    if (!href || !/^#(?:sky(?:-([\w-]+))?|universe)$/.test(href)) return;
    e.preventDefault();
    if (location.hash !== href) history.replaceState(null, '', href);
    syncFromHash(true);
  });

  window.addEventListener('folio:projectchange', e => {
    const key = e.detail?.key;
    if (key && key !== selectedUid && byId.has(key)) {
      selectNode(key, { updateHash: false, fly: false, syncWork: false });
    }
  });

  // Observe Selected work tab changes below so picking a project keeps the 3D observatory in sync.
  const orbitNav = document.querySelector('.orbit');
  if (orbitNav) {
    new MutationObserver(() => {
      const curLink = workLinks.find(a => a.hasAttribute('aria-current'));
      if (curLink && curLink.dataset.pick && curLink.dataset.pick !== selectedUid && byId.has(curLink.dataset.pick)) {
        selectNode(curLink.dataset.pick, { updateHash: false, fly: false, syncWork: false });
      }
    }).observe(orbitNav, { attributes: true, attributeFilter: ['aria-current'], subtree: true });
  }

  // Sizing & visibility lifecycle.
  function resize() {
    const rect = screen.getBoundingClientRect();
    width = Math.max(1, rect.width);
    height = Math.max(1, rect.height);
    if (badge3d) {
      badge3d.textContent = width < 460
        ? 'Drag to tilt 3D · Tap any node'
        : 'Drag to tilt 3D · Click any planet or note';
    }
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const [px, py] = clampPanValues(cam.panX, cam.panY, cam.zoom);
    cam.panX = px;
    cam.panY = py;
    const [tpx, tpy] = clampPanValues(cam.targetPanX, cam.targetPanY, cam.targetZoom);
    cam.targetPanX = tpx;
    cam.targetPanY = tpy;
    syncInspectorScrollFade();
    paint();
  }

  reduced.addEventListener('change', e => { if (e.matches) setPaused(true); });
  document.addEventListener('visibilitychange', schedule);
  new IntersectionObserver(entries => {
    seen = entries[entries.length - 1].isIntersecting;
    schedule();
  }).observe(canvas);
  new ResizeObserver(resize).observe(screen);

  // Boot inline observatory cleanly (replaces static orbit.svg fallback).
  system.classList.add('charted');
  screen.hidden = false;
  if (controls) controls.hidden = false;

  const initialWork = workLinks.find(a => a.hasAttribute('aria-current'))?.dataset.pick;
  if (initialWork && byId.has(initialWork)) selectedUid = initialWork;

  document.fonts?.ready?.then(paint);
  resize();
  syncZoomControls();
  selectNode(selectedUid, { updateHash: false, fly: false, syncWork: false });
  syncFromHash(false);
  setPaused(paused);
})();
