// Inline Paper-Craft 3D Knowledge Observatory (Wave 9).
// True 3D orbital projection with analytical 3-body Trinary / Figure-8 star core,
// zero-pileup planetary longitude separation, 3-tier Semantic Zoom LOD,
// animated 3D career storylines, Rough.js hand-inked globes, and docked Node Inspector.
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
  const coreModeBtn = q('.core-mode');
  const outBtn = q('.out');
  const fitBtn = q('.fit');
  const inBtn = q('.in');
  const lodPill = q('.sky-lod-pill');
  const tiltBtn = q('.tilt-reset');
  const theaterBtn = q('.theater');
  const lensBtns = qa('.sky-lenses [data-lens]');
  const storyBar = q('.sky-story-bar');
  const storyPillsEl = q('.sky-story-pills');
  const storyNavEl = q('.sky-story-nav');
  const storyPrevBtn = q('.sky-story-prev');
  const storyNextBtn = q('.sky-story-next');
  const storyAutoBtn = q('.sky-story-auto');
  const storyCaptionEl = q('.sky-story-caption');
  const storyStepsEl = q('.sky-story-steps');
  const hint = q('.sky-hint');
  const orbitScale = q('.sky-scale');
  let scaleKey = '';
  const badge3d = q('.sky-3d-badge');
  const menu = q('select.sky-jump') || q('select');
  const detail = q('.sky-details');
  const guide = q('.sky-guide');
  const inspector = q('.sky-inspector');
  const openSelection = q('.sky-open-selection');
  const backToMap = q('.sky-back-map');

  const workLinks = [...document.querySelectorAll('a[data-pick]')];
  const workPanels = workLinks.map(a => document.getElementById(a.dataset.pick));
  const bookBase = universe.bookBase || 'https://1235357.github.io/agent-delivery-handbook/notes/';

  const PI = Math.PI;
  const TURN = 2 * PI;
  const sin = Math.sin;
  const cos = Math.cos;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const wrapAngle = a => ((a + PI) % TURN + TURN) % TURN - PI;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  let INK = '#181715';
  let PAPER = '#fbfaf8';
  let ELEVATED = '#fffefa';
  let ACCENT = '#002fa7';
  let ROLE_V = '#155e4a';
  let ROLE_T = '#7d5612';
  let ROLE_E = '#9e3b28';
  let ROLE_C = '#495163';
  let STAR_ACCENT_RGBA = 'rgba(0, 47, 167, 0.48)';
  let STAR_WARM_RGBA = 'rgba(140, 90, 24, 0.48)';
  let IS_FOREST = false;

  const FOCAL = 4.2;
  const DEFAULT_YAW = -0.24;
  const DEFAULT_PITCH = 0.72;
  // An edge-on projection stacked the core underneath the planets.
  const MIN_PITCH = 0.42;
  const MAX_PITCH = 1.38;
  const MIN_ZOOM = 0.68;
  const MAX_ZOOM = 4.5;
  const CLOCK_RATE = 0.06;
  const TOUR_INTERVAL = 14.0;
  const STEP_NUMERALS = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'];
  // Tilted 3D Lemniscate of Gerono (∞) sized to stay clear of inner planet orbits and sibling stars.
  const FIG8_AX = 0.205;
  const FIG8_AY = 0.028;
  const FIG8_AZ = 0.072;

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

  // Build unified registry of all celestial bodies (Barycenter, 3 Trinary Stars, 6 Planets, 14 Satellites, 51 Notes).
  const partNames = [...new Set(notes.map(n => n.part))];
  const partBelts = universe.partBelts || {};
  const defaultBeltColors = ['#3b6659', '#7c4d42', '#3b557d', '#4f566b', '#4a5d8a', '#7a5e2f'];
  const rawStars = Array.isArray(universe.trinaryStars) ? universe.trinaryStars : [];
  const storylines = Array.isArray(universe.storylines) ? universe.storylines : [];

  const sunNode = {
    ...universe.sun,
    uid: 'sun',
    kind: 'sun',
    wx: 0, wy: 0, wz: 0,
    x: 0, y: 0, zCam: 0, persp: 1, r: rawStars.length ? 12 : 24,
  };

  const starNodes = rawStars.map((st, idx) => {
    const baseColor = st.color || ['#002fa7', '#155e4a', '#8c5a18'][idx % 3];
    const basePigment = st.pigment || ['#dce6fa', '#d7ebe4', '#f3e5c4'][idx % 3];
    const baseLabelInk = st.labelInk || baseColor;
    return {
      ...st,
      uid: st.id || st.key || ('star-' + idx),
      idx,
      kind: 'star',
      symbol: st.symbol || ['α', 'β', 'γ'][idx] || '★',
      shortLabel: st.shortLabel || st.title,
      orbitRole: st.orbitRole || ['inner-a', 'inner-b', 'outer-c'][idx] || 'outer-c',
      mass: Number.isFinite(st.mass) && st.mass > 0 ? st.mass : 1,
      baseColor,
      basePigment,
      baseLabelInk,
      color: baseColor,
      pigment: basePigment,
      labelInk: baseLabelInk,
      baseRadius: 0.036,
      wx: 0, wy: 0, wz: 0, x: 0, y: 0, zCam: 0, persp: 1, r: 12,
    };
  });

  const planetNodes = universe.planets.map((p, idx) => ({
    ...p,
    uid: p.key,
    idx,
    kind: 'planet',
    a: p.orbitR,
    inc: p.inclination,
    asc: p.ascNode,
    basePhase: p.phase ?? (idx * 1.05 - 2.3),
    baseRadius: p.radius ?? 0.060,
    tilt: p.tilt ?? (idx % 2 ? -0.28 : 0.24),
    baseColor: p.color,
    basePigment: p.pigment,
    baseLabelInk: p.labelInk || p.color,
    labelInk: p.labelInk || p.color,
    wx: 0, wy: 0, wz: 0, x: 0, y: 0, zCam: 0, persp: 1, r: 16, pAngle: 0,
  }));

  function readPaperTokens() {
    const cs = getComputedStyle(document.documentElement);
    const tok = (name, fallback) => cs.getPropertyValue(name).trim() || fallback;
    IS_FOREST = document.documentElement.dataset.paper === 'forest';
    INK = tok('--ink', '#181715');
    PAPER = tok('--sheet', '#fbfaf8');
    ELEVATED = tok('--elevated', '#fffefa');
    ACCENT = tok('--blue', '#002fa7');
    ROLE_V = tok('--role-v', '#155e4a');
    ROLE_T = tok('--role-t', '#7d5612');
    ROLE_E = tok('--role-e', '#9e3b28');
    ROLE_C = tok('--role-c', '#495163');
    STAR_ACCENT_RGBA = IS_FOREST ? 'rgba(29, 59, 42, 0.44)' : 'rgba(0, 47, 167, 0.48)';
    STAR_WARM_RGBA = IS_FOREST ? 'rgba(184, 107, 30, 0.46)' : 'rgba(140, 90, 24, 0.48)';
    const mapAccent = hex => (hex && hex.toLowerCase() === '#002fa7' ? ACCENT : hex);
    const mapPigment = hex => (IS_FOREST && hex && hex.toLowerCase() === '#dce6fa' ? '#dce7dc' : hex);
    for (const st of starNodes) {
      st.color = mapAccent(st.baseColor);
      st.pigment = mapPigment(st.basePigment);
      st.labelInk = mapAccent(st.baseLabelInk);
    }
    for (const p of planetNodes) {
      p.color = mapAccent(p.baseColor);
      p.pigment = mapPigment(p.basePigment);
      p.labelInk = mapAccent(p.baseLabelInk);
    }
    for (const st of storylines) {
      if (!st._baseColor) st._baseColor = st.color || '#002fa7';
      st.color = mapAccent(st._baseColor);
    }
  }
  readPaperTokens();

  const satNodes = universe.satellites.map((s, idx) => ({
    ...s,
    uid: s.slug,
    idx,
    kind: s.kind || 'satellite',
    moonR: s.moonOrbitR ?? 0.084,
    moonPhase: s.moonPhase ?? (idx * 1.7),
    moonInc: s.moonInc ?? (idx % 2 ? 0.16 : -0.16),
    moonAsc: s.moonAsc ?? 0.35,
    baseRadius: s.kind === 'lab' ? 0.030 : s.kind === 'education' ? 0.033 : 0.027,
    wx: 0, wy: 0, wz: 0, x: 0, y: 0, zCam: 0, persp: 1, r: 8,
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

  for (const st of starNodes) {
    byId.set(st.uid, st);
    aliasToUid.set(st.uid, st.uid);
    if (st.id) aliasToUid.set(st.id, st.uid);
    if (st.key) aliasToUid.set(st.key, st.uid);
    if (st.slug) aliasToUid.set(st.slug, st.uid);
  }
  for (const p of planetNodes) {
    byId.set(p.uid, p);
    aliasToUid.set(p.key, p.uid);
    aliasToUid.set(p.slug, p.uid);
    if (p.id) aliasToUid.set(p.id, p.uid);
  }
  for (const s of satNodes) {
    byId.set(s.uid, s);
    aliasToUid.set(s.slug, s.uid);
    aliasToUid.set(s.key, s.uid);
    if (s.id) aliasToUid.set(s.id, s.uid);
  }
  for (const n of noteNodes) {
    byId.set(n.uid, n);
    aliasToUid.set(String(n.noteNum), n.uid);
    aliasToUid.set(n.url.replace(/\.html$/, ''), n.uid);
  }

  function resolveUid(idOrAlias) {
    if (!idOrAlias) return null;
    const key = String(idOrAlias);
    if (byId.has(key)) return key;
    return aliasToUid.get(key) || null;
  }

  // Build bidirectional conceptual edge lookup + note-to-body map.
  const edges = universe.edges || [];
  const edgesByUid = new Map();
  function addEdgeRef(uid, entry) {
    if (!edgesByUid.has(uid)) edgesByUid.set(uid, []);
    edgesByUid.get(uid).push(entry);
  }
  for (const e of edges) {
    const fromUid = resolveUid(e.from) || e.from;
    const toUid = resolveUid(e.to) || e.to;
    addEdgeRef(fromUid, { peer: toUid, label: e.label, dir: 'out', notes: e.notes || [] });
    addEdgeRef(toUid, { peer: fromUid, label: e.label, dir: 'in', notes: e.notes || [] });
  }

  const bodiesByNoteNum = new Map();
  for (const body of [...starNodes, ...planetNodes, ...satNodes]) {
    const nums = new Set(body.notes || []);
    if (body.chapterIndex) nums.add(body.chapterIndex);
    for (const num of nums) {
      if (!bodiesByNoteNum.has(num)) bodiesByNoteNum.set(num, []);
      bodiesByNoteNum.get(num).push(body);
    }
  }

  function getStarConnectedPlanets(starNode) {
    const seenIds = new Set();
    const out = [];
    for (const rel of edgesByUid.get(starNode.uid) || []) {
      const peer = byId.get(rel.peer);
      if (peer && peer.kind === 'planet' && !seenIds.has(peer.uid)) {
        seenIds.add(peer.uid);
        out.push(peer);
      }
    }
    const starClusters = new Set([starNode.cluster, ...(starNode.secondaryClusters || [])].filter(Boolean));
    for (const p of planetNodes) {
      if (seenIds.has(p.uid)) continue;
      if (
        starClusters.has(p.cluster) ||
        (p.secondaryClusters && p.secondaryClusters.some(c => starClusters.has(c)))
      ) {
        seenIds.add(p.uid);
        out.push(p);
      }
    }
    return out;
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
  let coreMode = 'trinary';
  let activeStorylineId = null;
  let autoTour = false;
  let tourElapsed = 0;
  let selectedUid = planetNodes[0].uid;
  let hoverUid = null;
  let followUid = null;
  let comet = { uid: 'comet', kind: 'comet', wx: 0, wy: 0, wz: 0, x: 0, y: 0, zCam: 0, persp: 1, r: 9 };
  let targets = [];
  let labelsAt = [];
  let lastTrinaryCenterIn = { wx: 0, wy: 0, wz: 0 };
  let activeStoryBadges = [];
  let storyBadgesSnapshot = [];
  let lastStoryGeom = null;
  let lastPlacedLeaders = [];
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
    const vFactor = Math.max(0.66, sin(pitchVal) * 1.03 + 0.145);
    const base = Math.min(width * 0.358, (height * 0.37) / vFactor);
    return Math.max(70, base) * zoomVal;
  }

  function clampPanValues(px, py, z) {
    const limitX = Math.max(width * 0.14, width * (z - 0.68) * 0.52);
    const limitY = Math.max(height * 0.14, height * (z - 0.68) * 0.52);
    return [clamp(px, -limitX, limitX), clamp(py, -limitY, limitY)];
  }

  function getLodLabel(z = cam.targetZoom) {
    if (z >= 2.15) return 'Note titles';
    if (z >= 1.28) return 'Moons & labs';
    return 'System view';
  }

  function getDefaultPitch() {
    return width > 0 && width < 460 ? 0.90 : DEFAULT_PITCH;
  }

  function getCoreScale() {
    return width > 0 && width < 460 ? 0.85 : 1.0;
  }

  // Analytical zero-drift 3-body kinematics (exact mass-weighted COM (0, 0, 0) at all t).
  function computeTrinaryState(tVal, mode = coreMode, coreScale = getCoreScale()) {
    const count = starNodes.length;
    if (!count) return { positions: [], cIn: { wx: 0, wy: 0, wz: 0 } };

    if (mode === 'figure8') {
      const positions = starNodes.map((_, k) => {
        const phi = tVal * 0.95 + 0.88 + (k * TURN) / Math.max(1, count);
        const s2 = sin(2 * phi);
        return {
          wx: FIG8_AX * coreScale * sin(phi),
          wy: FIG8_AY * coreScale * s2,
          wz: FIG8_AZ * coreScale * s2,
        };
      });
      return { positions, cIn: { wx: 0, wy: 0, wz: 0 } };
    }

    // Exact general-mass Lagrange Equilateral 3-Body Orbit:
    // Three stars at 120 deg intervals on circumcircle rTri, shifted by -COM so mass-weighted COM == (0, 0, 0)
    // and pairwise separation stays constant with zero star-on-star or star-on-barycenter overlap at all t >= 0.
    const rTri = 0.152 * coreScale;
    const rawPos = [];
    let totalMass = 0;
    let gx = 0;
    let gy = 0;
    let gz = 0;
    for (let k = 0; k < count; k++) {
      const phi = tVal * 0.68 + 0.38 + (k * TURN) / count;
      const w = orbit3D(rTri, -0.14, 0.45, phi);
      const m = starNodes[k]?.mass || 1;
      rawPos.push(w);
      totalMass += m;
      gx += m * w.wx;
      gy += m * w.wy;
      gz += m * w.wz;
    }
    const invM = totalMass > 0 ? 1 / totalMass : 1 / count;
    const cIn = { wx: -gx * invM, wy: -gy * invM, wz: -gz * invM };
    const positions = rawPos.map(w => ({
      wx: w.wx + cIn.wx,
      wy: w.wy + cIn.wy,
      wz: w.wz + cIn.wz,
    }));
    return { positions, cIn };
  }

  function starPillText(st) {
    const raw = st.shortLabel || st.title || '';
    return st.symbol && !raw.includes(st.symbol) ? st.symbol + ' · ' + raw : raw;
  }

  function starTitleText(st) {
    const raw = st.title || st.shortLabel || '';
    return st.symbol && !raw.includes(st.symbol) ? st.symbol + ' · ' + raw : raw;
  }

  // First distribute neighbours in world space, then check projected spacing.
  function resolvePlanetLongitudes(tVal) {
    const count = planetNodes.length;
    // Note: in orbit3D(a, inc, asc, phase), world ecliptic longitude atan2(wz, wx) is phase - asc.
    const lambdas = planetNodes.map(
      p => p.basePhase - p.asc + tVal * (0.056 / Math.pow(p.a, 0.72))
    );
    for (let pass = 0; pass < 8; pass++) {
      for (let i = 0; i < count; i++) {
        for (let j = i + 1; j < count; j++) {
          const rankDiff = Math.abs(i - j);
          const minSep = rankDiff === 1 ? 0.86 : rankDiff === 2 ? 0.68 : 0.50;
          const diff = wrapAngle(lambdas[j] - lambdas[i]);
          const absDiff = Math.abs(diff);
          if (absDiff < minSep) {
            const dir = absDiff > 1e-4 ? Math.sign(diff) : ((j - i) % 2 ? 1 : -1);
            const push = (minSep - absDiff) * 0.52;
            lambdas[i] -= dir * push;
            lambdas[j] += dir * push;
          }
        }
      }
    }
    // At low pitch two distinct longitudes can project onto the same pixel.
    // Move along the original ellipse using its projected tangent.
    const at = (p, a) => {
      const w = orbit3D(p.a, p.inc, p.asc, a + p.asc);
      const q = project3D(w.wx, w.wy, w.wz);
      return { ...q, r: clamp(unit * p.baseRadius * q.persp, 8, 38) };
    };
    for (let pass = 0; pass < 7; ++pass) {
      const centers = planetNodes.map((p, i) => at(p, lambdas[i]));
      const delta = planetNodes.map(() => 0);
      const all = [...starNodes, ...centers];
      let crowded = false;
      for (let i = 0; i < count; ++i) {
        const a = centers[i];
        const next = at(planetNodes[i], lambdas[i] + .012);
        for (const b of all) {
          if (a === b) continue;
          const dx = a.x - b.x, dy = a.y - b.y;
          const gap = Math.hypot(dx, dy);
          const shortage = a.r + b.r + (width < 460 ? 9 : 20) - gap;
          if (shortage <= 0) continue;
          const tangent = (dx * (next.x - a.x) + dy * (next.y - a.y)) / (.012 * Math.max(1, gap));
          delta[i] += shortage * tangent / (tangent * tangent + .035 * unit * unit);
          crowded = true;
        }
      }
      if (!crowded) break;
      delta.forEach((d, i) => { lambdas[i] += clamp(.56 * d, -.09, .09); });
    }
    return lambdas;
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

  function getActiveStoryline() {
    if (!activeStorylineId || !storylines.length) return null;
    return storylines.find(s => s.id === activeStorylineId) || null;
  }

  // Smooth circular-angle separation for outer education beacons against outer planets and each other.
  function resolveEducationLongitudes(tVal, planetLambdas) {
    const eduSats = satNodes.filter(s => s.kind === 'education');
    const eduLambdas = new Map();
    if (!eduSats.length) return eduLambdas;
    const lams = eduSats.map(s => s.moonPhase - s.moonAsc + tVal * 0.14);
    const outerPlanetLams = planetNodes
      .filter(p => p.a >= 0.95)
      .map(p => planetLambdas[p.idx]);
    const minSepEdu = 0.68;
    const minSepPlanet = 0.95;

    for (let pass = 0; pass < 8; pass++) {
      // Repel education beacons from each other.
      for (let i = 0; i < lams.length; i++) {
        for (let j = i + 1; j < lams.length; j++) {
          const diff = wrapAngle(lams[j] - lams[i]);
          const ad = Math.abs(diff);
          if (ad < minSepEdu) {
            const dir = ad > 1e-4 ? Math.sign(diff) : 1;
            const push = (minSepEdu - ad) * 0.52;
            lams[i] -= dir * push;
            lams[j] += dir * push;
          }
        }
      }
      // Repel each education beacon cleanly away from outer planets (osef-video, forge-docs).
      for (let i = 0; i < lams.length; i++) {
        for (const pLam of outerPlanetLams) {
          const diff = wrapAngle(lams[i] - pLam);
          const ad = Math.abs(diff);
          if (ad < minSepPlanet) {
            const dir = ad > 1e-4 ? Math.sign(diff) : (i % 2 ? 1 : -1);
            lams[i] += dir * (minSepPlanet - ad) * 0.72;
          }
        }
      }
    }
    for (let i = 0; i < eduSats.length; i++) {
      eduLambdas.set(eduSats[i].uid, lams[i]);
    }
    return eduLambdas;
  }

  // Update all 3D positions & projected screen coordinates.
  function updatePositions() {
    unit = computeUnit();
    // Projected length in the plane through the centre.
    const inner = planetNodes[0].a * unit;
    const den = inner > 288 ? 8 : inner > 144 ? 4 : inner > 78 ? 2 : 1;
    const length = Math.round(inner / den);
    if (orbitScale && scaleKey !== length + '/' + den) {
      scaleKey = length + '/' + den;
      orbitScale.style.setProperty('--ruler', length + 'px');
      orbitScale.firstElementChild.textContent = (den === 1 ? '' : '1/' + den + ' ') + 'Inner radius';
    }
    const narrow = width < 460;

    // Central Barycenter reticle (or classic Sun fallback when trinaryStars is absent).
    Object.assign(sunNode, { wx: 0, wy: 0, wz: 0 }, project3D(0, 0, 0));
    sunNode.r = starNodes.length
      ? clamp(unit * 0.022 * sunNode.persp, narrow ? 3.2 : 5.2, 9.5)
      : clamp(unit * 0.092 * sunNode.persp, 11, 52);

    // 3 Trinary Core Stars.
    if (starNodes.length) {
      const coreScale = getCoreScale();
      const state = computeTrinaryState(time, coreMode, coreScale);
      lastTrinaryCenterIn = state.cIn;
      for (let i = 0; i < starNodes.length; i++) {
        const st = starNodes[i];
        const pos = state.positions[i];
        st.wx = pos.wx;
        st.wy = pos.wy;
        st.wz = pos.wz;
        Object.assign(st, project3D(st.wx, st.wy, st.wz));
        st.r = clamp(unit * 0.041 * st.persp, narrow ? 5.5 : 10, narrow ? 8.2 : 17.5);
      }
    }

    // Project featured planets before placing satellites.
    const lambdas = resolvePlanetLongitudes(time);
    for (let i = 0; i < planetNodes.length; i++) {
      const p = planetNodes[i];
      p.pAngle = lambdas[i] + p.asc;
      const w = orbit3D(p.a, p.inc, p.asc, p.pAngle);
      p.wx = w.wx;
      p.wy = w.wy;
      p.wz = w.wz;
      Object.assign(p, project3D(w.wx, w.wy, w.wz));
      p.r = clamp(unit * p.baseRadius * p.persp, narrow ? 7.2 : 8, 38);
    }

    // Keep projected moons/labs visibly clear of their parent disc even under pitch foreshortening.
    function liftMoonFromParent(px, py, sx, sy, minSep) {
      const dx = sx - px;
      const dy = sy - py;
      const d = Math.hypot(dx, dy);
      if (d >= minSep) return { x: sx, y: sy };
      if (d < 1e-4) return { x: px + minSep, y: py };
      const k = minSep / d;
      return { x: px + dx * k, y: py + dy * k };
    }

    // 14 Satellites (moons, labs, and outer celestial-crown education beacons).
    const moonZoomScale = 1 + clamp((cam.zoom - 1.0) * 0.28, 0, 0.65);
    const moonGap = narrow ? 4.5 : 5.5;
    const eduLambdas = resolveEducationLongitudes(time, lambdas);
    const occupied = [...starNodes, ...planetNodes];
    for (const s of satNodes) {
      const parent = byId.get(s.parent) || sunNode;
      const speed = s.kind === 'education' ? 0.14 : 0.28;
      const localPhase = s.kind === 'education' && eduLambdas.has(s.uid)
        ? eduLambdas.get(s.uid) + s.moonAsc
        : s.moonPhase + time * speed;
      const baseMoonR = s.parent === 'sun' ? s.moonR : Math.max(s.moonR, 0.116);
      const effMoonR = s.parent === 'sun' ? baseMoonR : baseMoonR * moonZoomScale;
      const off = orbit3D(effMoonR, s.moonInc, s.moonAsc, localPhase);
      s.effMoonR = effMoonR;
      s.wx = parent.wx + off.wx;
      s.wy = parent.wy + off.wy;
      s.wz = parent.wz + off.wz;
      Object.assign(s, project3D(s.wx, s.wy, s.wz));
      s.r = clamp(unit * s.baseRadius * s.persp, 4.6, 18);
      if (s.parent !== 'sun') {
        const minSep = parent.r + s.r + moonGap;
        const lifted = liftMoonFromParent(parent.x, parent.y, s.x, s.y, minSep);
        // Reserve space for the primary bodies before placing the moons.
        let angle = Math.atan2(lifted.y - parent.y, lifted.x - parent.x);
        const radius = Math.hypot(lifted.x - parent.x, lifted.y - parent.y);
        for (let pass = 0; pass < 9; pass++) {
          const ux = cos(angle), uy = sin(angle);
          s.x = parent.x + radius * ux;
          s.y = parent.y + radius * uy;
          let turn = 0;
          for (const other of occupied) {
            if (other === parent) continue;
            const dx = s.x - other.x, dy = s.y - other.y;
            const gap = s.r + other.r + (narrow ? 2 : 4) - Math.hypot(dx, dy);
            if (gap <= 0) continue;
            const tangent = dy * ux - dx * uy;
            turn += (tangent < 0 ? -1 : 1) * gap / radius;
          }
          if (Math.abs(turn) < .001) break;
          angle += clamp(turn, -.38, .38);
        }
      }
      // A moon can be pinched between neighbours whose tangent corrections
      // cancel. Search the nearest clear spot on its projected ring before
      // considering a wider ring. Include the two education beacons.
      const free = (x, y) => occupied.every(b => {
        const gap = b.r + s.r + 1.5;
        return (b.x-x) ** 2 + (b.y-y) ** 2 >= gap * gap;
      });
      if (!free(s.x, s.y)) {
        const angle = Math.atan2(s.y-parent.y, s.x-parent.x);
        const radius = Math.hypot(s.x-parent.x, s.y-parent.y);
        const step = Math.min(.18, 3 / Math.max(1, radius));
        search: for (let ring = 0; ring < 3; ++ring) {
          const distance = radius + ring * (s.r + 2);
          for (let k = 1; k <= Math.ceil(PI / step); ++k) {
            for (const side of [-1, 1]) {
              const theta = angle + side * k * step;
              const x = parent.x + distance * cos(theta);
              const y = parent.y + distance * sin(theta);
              if (!free(x, y)) continue;
              s.x = x;
              s.y = y;
              break search;
            }
          }
        }
      }
      occupied.push(s);
    }

    // Leave room around planets, moons and the active note. Occluded
    // asteroids stay available from the chapter selector at every zoom.
    const reserved = [...occupied, sunNode];
    const activeNote = byId.get(hoverUid || selectedUid);
    // 51 Note Asteroids across 6 inclined Part belts.
    for (const n of noteNodes) {
      const omega = 0.064 / Math.pow(n.a, 1.35);
      const w = orbit3D(n.a, n.inc, n.asc, n.basePhase + time * omega, n.yOffset);
      n.wx = w.wx;
      n.wy = w.wy;
      n.wz = w.wz;
      Object.assign(n, project3D(w.wx, w.wy, w.wz));
      n.r = clamp(unit * n.baseRadius * n.persp, 2.5, 10.5);
    }
    if (activeNote?.kind === 'note') reserved.push(activeNote);
    for (const n of noteNodes) {
      n.occluded = n !== activeNote && n.uid !== selectedUid && reserved.some(b => {
        const pad = b.kind === 'planet' ? 7 : 3;
        return (n.x-b.x) ** 2 + (n.y-b.y) ** 2 < (n.r+b.r+pad) ** 2;
      });
      if (!n.occluded && n !== activeNote) reserved.push(n);
    }

    // Calm outer-belt 3D Comet so it stays clear of inner moon clusters and top mobile label corridors.
    const e = 0.20;
    const M = 3.90 + time * (TURN / 38);
    let E = M;
    for (let k = 0; k < 5; k++) E -= (E - e * sin(E) - M) / (1 - e * cos(E));
    const aC = 1.05;
    const uC = (cos(E) - e) * aC;
    const vC = sin(E) * Math.sqrt(1 - e * e) * aC;
    const incC = -0.16;
    const ascC = 2.75;
    const y1 = -vC * sin(incC);
    const z1 = vC * cos(incC);
    comet.wx = uC * cos(ascC) + z1 * sin(ascC);
    comet.wy = y1;
    comet.wz = -uC * sin(ascC) + z1 * cos(ascC);
    Object.assign(comet, project3D(comet.wx, comet.wy, comet.wz));
    comet.r = clamp(unit * 0.025 * comet.persp, 4, 14);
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
        fillCircle(x, y, i % 3 ? 0.85 : 1.3, IS_FOREST ? 'rgba(34, 53, 41, 0.24)' : 'rgba(52, 62, 86, 0.26)');
      } else {
        const s = width < 440 ? 3.5 : i % 2 ? 5.6 : 4.1;
        drawPath(
          [
            [x, y - s], [x + 1, y - 1], [x + s * 0.72, y], [x + 1, y + 1],
            [x, y + s], [x - 1, y + 1], [x - s * 0.72, y], [x - 1, y - 1],
          ],
          i % 14 === 0 ? STAR_WARM_RGBA : STAR_ACCENT_RGBA,
          1,
          true
        );
      }
    }
  }

  // Subtle dashed Asteroid Belt guide arcs for the 6 PART_BELTS.
  function drawPartBeltArcs() {
    const entries = Object.values(partBelts);
    if (!entries.length) return;
    const steps = 60;
    for (const belt of entries) {
      const inLens = activeLens === 'all' || belt.cluster === activeLens;
      const alpha = activeLens === 'all' ? 0.14 : inLens ? 0.24 : 0.04;
      const pts = [];
      for (let k = 0; k <= steps; k++) {
        const th = (k / steps) * TURN;
        const w = orbit3D(belt.orbitR, belt.inclination, belt.ascNode, th);
        pts.push(project3D(w.wx, w.wy, w.wz));
      }
      strokePolyline(pts, belt.color || '#6a7285', 0.85, alpha, [2.5, 6]);
    }
  }

  // Delicate dotted local Hill-sphere moon rings around parent planets that have moons/labs.
  function drawHillRings() {
    const narrow = width < 460;
    const moonGap = narrow ? 4.5 : 5.5;
    const byParent = new Map();
    for (const s of satNodes) {
      const parent = byId.get(s.parent);
      if (!parent || parent.kind !== 'planet') continue;
      const cur = byParent.get(parent.uid) || { parent, r: 0, maxSatR: 0 };
      cur.r = Math.max(cur.r, s.effMoonR || s.moonR);
      cur.maxSatR = Math.max(cur.maxSatR, s.r);
      byParent.set(parent.uid, cur);
    }
    const steps = 36;
    for (const { parent, r, maxSatR } of byParent.values()) {
      const focused = selectedUid === parent.uid || hoverUid === parent.uid;
      const match = matchesLens(parent);
      const alpha = focused ? 0.38 : match ? 0.22 : 0.06;
      const minSep = parent.r + maxSatR + moonGap;
      const pts = [];
      for (let k = 0; k <= steps; k++) {
        const th = (k / steps) * TURN;
        const off = orbit3D(r, parent.inc, parent.asc, th);
        const pt = project3D(parent.wx + off.wx, parent.wy + off.wy, parent.wz + off.wz);
        const dx = pt.x - parent.x;
        const dy = pt.y - parent.y;
        const d = Math.hypot(dx, dy);
        if (d < minSep) {
          const s = d > 1e-4 ? minSep / d : 1;
          pt.x = parent.x + (d > 1e-4 ? dx * s : minSep);
          pt.y = parent.y + (d > 1e-4 ? dy * s : 0);
        }
        pts.push(pt);
      }
      strokePolyline(pts, parent.color || '#6a7285', focused ? 1.15 : 0.85, alpha, [1.8, 3.6]);
    }
  }

  // Faint Lagrange circumcircle / Figure-8 guide curves, inscribed equilateral triangle, and 22-sample trails.
  function drawTrinaryCoreGuides() {
    if (!starNodes.length) return;
    const coreScale = getCoreScale();
    const coreGuideAlpha = activeLens === 'all' ? 1 : 0.45;

    if (coreMode === 'figure8') {
      const curvePts = [];
      const steps = 68;
      for (let k = 0; k <= steps; k++) {
        const th = (k / steps) * TURN;
        const s2 = sin(2 * th);
        curvePts.push(
          project3D(
            FIG8_AX * coreScale * sin(th),
            FIG8_AY * coreScale * s2,
            FIG8_AZ * coreScale * s2
          )
        );
      }
      strokePolyline(curvePts, '#8c5a18', 1.35, 0.44 * coreGuideAlpha, [5, 4]);
    } else {
      // Crisp dashed Lagrange equilateral circumcircle passing cleanly through all 3 core stars.
      const circlePts = [];
      for (let k = 0; k <= 52; k++) {
        const th = (k / 52) * TURN;
        const w = orbit3D(0.152 * coreScale, -0.14, 0.45, th);
        circlePts.push(
          project3D(
            w.wx + lastTrinaryCenterIn.wx,
            w.wy + lastTrinaryCenterIn.wy,
            w.wz + lastTrinaryCenterIn.wz
          )
        );
      }
      strokePolyline(circlePts, '#8c5a18', 0.95, 0.28 * coreGuideAlpha, [3.5, 4]);

      // Faint inscribed equilateral triangle connecting alpha - beta - gamma.
      if (starNodes.length === 3) {
        const triPts = [starNodes[0], starNodes[1], starNodes[2], starNodes[0]];
        strokePolyline(triPts, '#6a7285', 0.85, 0.22 * coreGuideAlpha, [2.5, 3.5]);
      }
    }

    // Subtle radial barycentric ticks connecting (0, 0, 0) to each of the 3 core stars.
    for (const st of starNodes) {
      const alpha = (selectedUid === st.uid || selectedUid === 'sun' ? 0.42 : 0.20) * nodeAlpha(st);
      strokePolyline([sunNode, st], st.color, 0.85, alpha, [2, 3.5]);
    }

    // 22-sample analytical fading ink trails behind each star (render immediately at t = 0 & on mode switch).
    const TRAIL_SAMPLES = 22;
    const trails = starNodes.map(() => []);
    for (let s = 0; s <= TRAIL_SAMPLES; s++) {
      const sample = computeTrinaryState(time - s * 0.11, coreMode, coreScale);
      for (let i = 0; i < starNodes.length; i++) {
        const pos = sample.positions[i];
        trails[i].push(project3D(pos.wx, pos.wy, pos.wz));
      }
    }

    for (let i = 0; i < starNodes.length; i++) {
      const st = starNodes[i];
      const pts = trails[i];
      const baseA = nodeAlpha(st);
      for (let s = 0; s < pts.length - 1; s++) {
        const frac = 1 - s / TRAIL_SAMPLES;
        const segAlpha = (0.06 + 0.62 * frac * frac) * baseA;
        const segW = 0.75 + 1.55 * frac;
        strokePolyline([pts[s], pts[s + 1]], st.color, segW, segAlpha);
      }
    }
  }

  // Lightweight translucent draftsman Barycenter crosshair reticle rendered strictly BEHIND the 3 core stars.
  function drawBarycenterReticle() {
    if (!starNodes.length) return;
    const { x, y, r } = sunNode;
    const active = selectedUid === 'sun' || hoverUid === 'sun';
    const alpha = active ? 0.95 : activeLens === 'all' ? 0.55 : 0.18;

    g.save();
    g.translate(x, y);
    g.globalAlpha = alpha;

    if (active) {
      strokeCircle(0, 0, r + 3.4, ACCENT, 1.6);
      strokeCircle(0, 0, r + 1.2, ROLE_T, 1.15);
    } else {
      g.save();
      g.setLineDash([2, 2.2]);
      strokeCircle(0, 0, r, '#8c5a18', 1.0);
      g.restore();
    }

    // Crisp draftsman '+' crosshairs + tiny 2px center pin (zero opaque gold fill).
    const arm = r * 1.45;
    const gap = r * 0.36;
    drawPath([[0, -arm], [0, -gap]], active ? '#7d5612' : '#6a5b3b', active ? 1.15 : 0.9);
    drawPath([[0, gap], [0, arm]], active ? '#7d5612' : '#6a5b3b', active ? 1.15 : 0.9);
    drawPath([[-arm, 0], [-gap, 0]], active ? '#7d5612' : '#6a5b3b', active ? 1.15 : 0.9);
    drawPath([[gap, 0], [arm, 0]], active ? '#7d5612' : '#6a5b3b', active ? 1.15 : 0.9);
    fillCircle(0, 0, active ? 2.2 : 1.7, active ? '#7d5612' : '#5e4b2b');
    g.restore();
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
    const hasStory = activeStorylineId !== null;
    const match = matchesLens(p);
    const color = focused ? p.color : match ? '#6a7285' : '#8d93a3';
    const baseAlpha = focused
      ? (hasStory ? (isFront ? 0.44 : 0.22) : (isFront ? 0.88 : 0.56))
      : match ? (isFront ? 0.48 : 0.26) : 0.11;
    const weight = focused
      ? (hasStory ? (isFront ? 1.2 : 0.9) : (isFront ? 1.85 : 1.3))
      : isFront ? 1.1 : 0.85;
    const ringDash = focused && hasStory ? [5, 4] : null;

    for (const seg of segs) {
      strokePolyline(seg, color, weight, baseAlpha, ringDash);
      if ((!hasStory && focused) || (!focused && isFront)) {
        const offsetSeg = seg.map((pt, i) => ({
          x: pt.x + 0.55 * sin(i * 0.9 + p.idx),
          y: pt.y + 0.55 * cos(i * 0.7 + p.idx),
        }));
        strokePolyline(offsetSeg, color, weight * 0.62, baseAlpha * 0.34);
      }
    }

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
      const alpha = focused ? 0.44 : activeLens === 'all' ? 0.20 : matchesLens(s) ? 0.36 : 0.06;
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
    if (!src) return new Set();
    const storyDim = activeStorylineId !== null && hoverUid === null ? 0.48 : 1.0;

    function arc3D(a, b, color, weight, lift = 0.15, dashed = false, alpha = 0.82) {
      const mx = (a.wx + b.wx) * 0.5;
      const my = (a.wy + b.wy) * 0.5 + lift;
      const mz = (a.wz + b.wz) * 0.5;
      const mp = project3D(mx, my, mz);
      g.save();
      g.globalAlpha = alpha * storyDim;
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
          arc3D(src, dest, ROLE_E, 1.65, 0.18, false, 0.86);
          arc3D(src, dest, ACCENT, 1.45, 0.13, false, 0.86);
          strokeCircle(dest.x, dest.y, dest.r + 3.2, ACCENT, 1.4);
        } else if (inSet.has(peerIdx)) {
          arc3D(dest, src, ROLE_E, 1.5, 0.17, false, 0.84);
          strokeCircle(dest.x, dest.y, dest.r + 2.8, ROLE_E, 1.3);
        } else {
          arc3D(src, dest, ACCENT, 1.5, 0.14, false, 0.84);
          strokeCircle(dest.x, dest.y, dest.r + 2.8, ACCENT, 1.3);
        }
        ringedPeers.add(dest.uid);
      }

      const owners = bodiesByNoteNum.get(src.noteNum) || [];
      for (const owner of owners) {
        arc3D(src, owner, owner.color || '#155e4a', 1.4, 0.21, true, 0.72);
        ringedPeers.add(owner.uid);
      }
      return ringedPeers;
    }

    if (src.kind === 'sun') {
      if (starNodes.length) {
        for (const st of starNodes) {
          arc3D(sunNode, st, st.color, 1.35, 0.08, false, 0.62);
          ringedPeers.add(st.uid);
        }
      }
      for (const p of planetNodes) {
        arc3D(sunNode, p, p.color, 1.05, 0.11, true, 0.34);
      }
      return ringedPeers;
    }

    if (src.kind === 'star') {
      const connectedPlanets = getStarConnectedPlanets(src);
      for (const p of connectedPlanets) {
        const inLens = activeLens === 'all' || matchesLens(p);
        arc3D(src, p, src.color, inLens ? 1.65 : 1.0, 0.18, false, inLens ? 0.76 : 0.24);
        if (inLens) strokeCircle(p.x, p.y, p.r + 3.6, src.color, 1.35);
        ringedPeers.add(p.uid);
      }
      for (const num of src.notes || []) {
        const targetNote = noteNodes[num - 1];
        if (!targetNote) continue;
        arc3D(src, targetNote, src.color, 1.1, 0.13, true, 0.48);
        strokeCircle(targetNote.x, targetNote.y, targetNote.r + 2.4, src.color, 1.0);
        ringedPeers.add(targetNote.uid);
      }
      return ringedPeers;
    }

    // Planet or Satellite: draw conceptual edges to peer planets/satellites + arcs to linked notes.
    const linked = edgesByUid.get(src.uid) || [];
    for (const rel of linked) {
      const peer = byId.get(rel.peer);
      if (!peer) continue;
      const inLens = activeLens === 'all' || (matchesLens(src) && matchesLens(peer));
      const color = rel.dir === 'in' ? ROLE_E : ACCENT;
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

  // Compute cusp-free, barycenter- and peer-step-safe elevated 3D quadratic Bezier hops for the active storyline.
  function computeActiveStoryGeometry() {
    const story = getActiveStoryline();
    if (!story || !Array.isArray(story.steps) || !story.steps.length) return null;

    const steps = [];
    for (let i = 0; i < story.steps.length; i++) {
      const rawStep = story.steps[i];
      const uid = resolveUid(rawStep.id);
      const node = uid ? byId.get(uid) : null;
      if (!node) continue;
      steps.push({ step: rawStep, num: i + 1, node });
    }
    if (!steps.length) return null;

    const hops = [];
    for (let i = 0; i < steps.length - 1; i++) {
      const A = steps[i].node;
      const B = steps[i + 1].node;
      const baseMx = (A.wx + B.wx) * 0.5;
      const baseMy = (A.wy + B.wy) * 0.5;
      const baseMz = (A.wz + B.wz) * 0.5;
      const dx = B.wx - A.wx;
      const dz = B.wz - A.wz;
      const dLen = Math.hypot(dx, dz) || 1;
      const nx = -dz / dLen;
      const nz = dx / dLen;

      const siblingStars = starNodes.filter(st => st.uid !== A.uid && st.uid !== B.uid);
      const peerSteps = steps
        .filter(s => s.node.uid !== A.uid && s.node.uid !== B.uid)
        .map(s => s.node);
      const checkSun = A.uid !== 'sun' && B.uid !== 'sun';

      function evaluateControl(cx, cy, cz) {
        const SAMPLES = 24;
        const pts = [];
        let minSunWorld = Infinity;
        let minStarWorld = Infinity;
        let minStarScreen = Infinity;
        let minPeerScreen = Infinity;

        for (let k = 0; k <= SAMPLES; k++) {
          const u = k / SAMPLES;
          const inv = 1 - u;
          const wx = inv * inv * A.wx + 2 * inv * u * cx + u * u * B.wx;
          const wy = inv * inv * A.wy + 2 * inv * u * cy + u * u * B.wy;
          const wz = inv * inv * A.wz + 2 * inv * u * cz + u * u * B.wz;
          const pt = project3D(wx, wy, wz);
          pts.push(pt);
          if (k >= 4 && k <= 20) {
            if (checkSun) {
              const sw = Math.hypot(wx, wz);
              if (sw < minSunWorld) minSunWorld = sw;
            }
            for (const st of siblingStars) {
              const wd = Math.hypot(wx - st.wx, wz - st.wz);
              const sd = Math.hypot(pt.x - st.x, pt.y - st.y) - (st.r + 6);
              if (wd < minStarWorld) minStarWorld = wd;
              if (sd < minStarScreen) minStarScreen = sd;
            }
            for (const ps of peerSteps) {
              const pd = Math.hypot(pt.x - ps.x, pt.y - ps.y) - (ps.r + 12);
              if (pd < minPeerScreen) minPeerScreen = pd;
            }
          }
        }

        let maxTurnRad = 0;
        for (let k = 1; k < pts.length - 1; k++) {
          const v1x = pts[k].x - pts[k - 1].x;
          const v1y = pts[k].y - pts[k - 1].y;
          const v2x = pts[k + 1].x - pts[k].x;
          const v2y = pts[k + 1].y - pts[k].y;
          const l1 = Math.hypot(v1x, v1y);
          const l2 = Math.hypot(v2x, v2y);
          if (l1 > 0.5 && l2 > 0.5) {
            const cosA = clamp((v1x * v2x + v1y * v2y) / (l1 * l2), -1, 1);
            const ang = Math.acos(cosA);
            if (ang > maxTurnRad) maxTurnRad = ang;
          }
        }

        const clear =
          (!checkSun || minSunWorld >= 0.095) &&
          minStarWorld >= 0.135 &&
          minStarScreen >= 0 &&
          minPeerScreen >= 0;

        const score =
          Math.min(minStarScreen, 45) * 1.4 +
          Math.min(minPeerScreen, 45) * 1.3 +
          Math.min(minSunWorld, 0.35) * 90 +
          Math.min(minStarWorld, 0.35) * 80 -
          (maxTurnRad > 0.55 ? (maxTurnRad - 0.55) * 180 : 0);

        return { cx, cy, cz, pts, clear, score, maxTurnRad };
      }

      // First test gentle elevated direct curves (prevents hairpin cusps on short star -> inner-planet hops).
      const gentleLift = Math.min(0.12, dLen * 0.34);
      const gentleBow = Math.min(0.075, dLen * 0.24);
      let chosen = null;
      for (const bow of [gentleBow, -gentleBow, 0]) {
        const res = evaluateControl(baseMx + nx * bow, baseMy + gentleLift, baseMz + nz * bow);
        if (res.clear && (!chosen || res.score > chosen.score)) {
          chosen = res;
        }
      }

      // Only when the gentle curve crosses near sun, a sibling star, or another step node,
      // search perpendicular bows strictly capped at <= dLen * 0.46 so cusps cannot occur.
      if (!chosen) {
        const detourLift = Math.min(0.16, dLen * 0.36);
        let best = null;
        for (const frac of [0.22, 0.30, 0.38, 0.46]) {
          const bow = dLen * frac;
          for (const sign of [1, -1]) {
            const res = evaluateControl(
              baseMx + sign * nx * bow,
              baseMy + detourLift,
              baseMz + sign * nz * bow
            );
            const adjustedScore = res.score - frac * 14 + (res.clear ? 40 : 0);
            if (!best || adjustedScore > best.adjustedScore) {
              best = { ...res, adjustedScore };
            }
          }
        }
        chosen = best;
      }

      hops.push({
        A,
        B,
        M: { wx: chosen.cx, wy: chosen.cy, wz: chosen.cz },
        pts: chosen.pts,
      });
    }

    return { story, color: story.color || '#002fa7', steps, hops };
  }

  function drawActiveStoryline(geom, phase = 'ribbons') {
    if (!geom) {
      if (phase === 'foreground') {
        activeStoryBadges = [];
        storyBadgesSnapshot = [];
      }
      return;
    }
    const { color, steps, hops } = geom;

    if (phase === 'ribbons') {
      for (const hop of hops) {
        // Bold warm paper halo + storyline-colored ink ribbon.
        strokePolyline(hop.pts, PAPER, 4.9, 0.90);
        strokePolyline(hop.pts, color, 2.35, 0.94);

        // Directional chevron near mid-span so order 1 -> 5 reads even when paused.
        const midIdx = Math.floor(hop.pts.length * 0.56);
        const p0 = hop.pts[Math.max(0, midIdx - 1)];
        const p1 = hop.pts[Math.min(hop.pts.length - 1, midIdx + 1)];
        const ang = Math.atan2(p1.y - p0.y, p1.x - p0.x);
        g.save();
        g.translate(hop.pts[midIdx].x, hop.pts[midIdx].y);
        g.rotate(ang);
        drawPath([[-5.2, -3.4], [2.8, 0], [-5.2, 3.4]], PAPER, 3.5);
        drawPath([[-5.2, -3.4], [2.8, 0], [-5.2, 3.4]], color, 1.85);
        g.restore();
      }
      return;
    }

    // Foreground pass: 2 animated ink-pulse beads gliding from 1 to N + non-overlapping rim badges.
    if (hops.length) {
      const H = hops.length;
      for (let b = 0; b < 2; b++) {
        const progress = ((time * 1.15 + b * 0.5) % 1) * H;
        const hopIdx = Math.min(H - 1, Math.floor(progress));
        const u = progress - hopIdx;
        const hop = hops[hopIdx];
        const inv = 1 - u;
        const wx = inv * inv * hop.A.wx + 2 * inv * u * hop.M.wx + u * u * hop.B.wx;
        const wy = inv * inv * hop.A.wy + 2 * inv * u * hop.M.wy + u * u * hop.B.wy;
        const wz = inv * inv * hop.A.wz + 2 * inv * u * hop.M.wz + u * u * hop.B.wz;
        const pt = project3D(wx, wy, wz);
        fillCircle(pt.x, pt.y, 5.2, PAPER);
        fillCircle(pt.x, pt.y, 3.6, color);
        fillCircle(pt.x, pt.y, 1.45, PAPER);
      }
    }

    const narrow = width < 460;
    const badgeR = narrow ? 6.6 : 7.4;
    const bottomPad = !hasInteracted && badge3d ? (narrow ? 42 : 38) : 6;
    const stepUidSet = new Set(steps.map(it => it.node.uid));

    // Initial open-quadrant badge positions: test 12 angles around each node rim to maximize clearance to peers & moons.
    const otherCheckDisks = [
      { uid: 'sun', x: sunNode.x, y: sunNode.y, r: sunNode.r + 2 },
      ...starNodes.map(s => ({ uid: s.uid, x: s.x, y: s.y, r: s.r + 3 })),
      ...planetNodes.map(p => ({ uid: p.uid, x: p.x, y: p.y, r: p.r + 3 })),
      ...satNodes.map(s => ({ uid: s.uid, x: s.x, y: s.y, r: s.r + 2.5 })),
    ];
    const placedBadges = [];
    for (const item of steps) {
      const { node, num } = item;
      if (node.x < -16 || node.x > width + 16 || node.y < -16 || node.y > height + 16) continue;

      g.save();
      g.globalAlpha = 0.45;
      strokeCircle(node.x, node.y, node.r + 3.2, color, 1.45);
      g.restore();

      let prefX = node.x - sunNode.x;
      let prefY = node.y - sunNode.y;
      if (node.parent && stepUidSet.has(node.parent)) {
        const par = byId.get(node.parent);
        if (par) {
          prefX = node.x - par.x;
          prefY = node.y - par.y;
        }
      } else if (node.kind === 'planet') {
        const childInStory = steps.find(it => it.node.parent === node.uid)?.node;
        if (childInStory) {
          prefX = node.x - childInStory.x;
          prefY = node.y - childInStory.y;
        }
      }
      const pLen = Math.hypot(prefX, prefY);
      if (pLen > 1) {
        prefX /= pLen;
        prefY /= pLen;
      } else {
        const fallbackA = (num * 1.35) - PI * 0.25;
        prefX = cos(fallbackA);
        prefY = sin(fallbackA);
      }

      const initDist = node.r + badgeR + (node.kind === 'star' ? 5.5 : 4.5);
      let bestCand = { score: -Infinity, x: node.x + prefX * initDist, y: node.y + prefY * initDist };
      for (let k = 0; k < 12; k++) {
        const ang = (k / 12) * TURN;
        const ux = cos(ang);
        const uy = sin(ang);
        const cx = clamp(node.x + ux * initDist, badgeR + 6, width - badgeR - 6);
        const cy = clamp(node.y + uy * initDist, badgeR + 6, height - bottomPad - badgeR - 4);
        let minPeerClear = Infinity;
        for (const obs of otherCheckDisks) {
          if (obs.uid === node.uid) continue;
          const cl = Math.hypot(cx - obs.x, cy - obs.y) - (obs.r + badgeR);
          if (cl < minPeerClear) minPeerClear = cl;
        }
        const outwardBonus = (ux * prefX + uy * prefY) * 10;
        const edgePenalty =
          (cx < badgeR + 10 || cx > width - badgeR - 10 || cy < badgeR + 10 || cy > height - bottomPad - badgeR - 8)
            ? -20
            : 0;
        const score = Math.min(minPeerClear, 48) + outwardBonus + edgePenalty;
        if (score > bestCand.score) bestCand = { score, x: cx, y: cy };
      }

      placedBadges.push({
        step: num,
        uid: node.uid,
        node,
        r: badgeR,
        x: bestCand.x,
        y: bestCand.y,
      });
    }

    // Hard disk obstacles: all 3 core stars, barycenter, all 6 flagship planets, all 14 satellites, and participating nodes.
    const obstacleDisks = [
      { uid: 'sun', x: sunNode.x, y: sunNode.y, r: sunNode.r + 2 },
      ...starNodes.map(s => ({ uid: s.uid, x: s.x, y: s.y, r: s.r + 3 })),
      ...planetNodes.map(p => ({ uid: p.uid, x: p.x, y: p.y, r: p.r + 2 })),
      ...satNodes.map(s => ({ uid: s.uid, x: s.x, y: s.y, r: s.r + 2.5 })),
    ];
    for (const b of placedBadges) {
      if (!obstacleDisks.some(o => o.uid === b.uid)) {
        obstacleDisks.push({ uid: b.uid, x: b.node.x, y: b.node.y, r: b.node.r + 2 });
      }
    }

    // 16-pass joint solver: pairwise badge repulsion AND obstacle disk projection + bounds clamp on EVERY pass,
    // guaranteeing zero badge-vs-moon/planet/star overlaps AND zero badge-vs-badge overlaps simultaneously.
    const minBadgeDist = 2 * badgeR + 5.5;
    for (let pass = 0; pass < 16; pass++) {
      for (let i = 0; i < placedBadges.length; i++) {
        for (let j = i + 1; j < placedBadges.length; j++) {
          const a = placedBadges[i];
          const b = placedBadges[j];
          let dx = b.x - a.x;
          let dy = b.y - a.y;
          let d = Math.hypot(dx, dy);
          if (d < minBadgeDist) {
            if (d < 0.01) {
              const ang = (i + j) * 1.1 + 0.4;
              dx = cos(ang);
              dy = sin(ang);
              d = 1;
            }
            const push = (minBadgeDist - d) * 0.55;
            const ux = dx / d;
            const uy = dy / d;
            a.x -= ux * push;
            a.y -= uy * push;
            b.x += ux * push;
            b.y += uy * push;
          }
        }
      }

      for (const b of placedBadges) {
        for (const obs of obstacleDisks) {
          const minObs = obs.r + badgeR + 3.2;
          let dx = b.x - obs.x;
          let dy = b.y - obs.y;
          let d = Math.hypot(dx, dy);
          if (d < minObs) {
            if (d < 0.01) {
              const ang = b.step * 1.25 - 0.6;
              dx = cos(ang);
              dy = sin(ang);
              d = 1;
            }
            b.x = obs.x + (dx / d) * minObs;
            b.y = obs.y + (dy / d) * minObs;
          }
        }
        b.x = clamp(b.x, badgeR + 6, width - badgeR - 6);
        b.y = clamp(b.y, badgeR + 6, height - bottomPad - badgeR - 4);
      }
    }

    activeStoryBadges = [];
    storyBadgesSnapshot = [];
    for (const b of placedBadges) {
      activeStoryBadges.push([b.x - badgeR - 2.2, b.y - badgeR - 2.2, b.x + badgeR + 2.2, b.y + badgeR + 2.2]);
      storyBadgesSnapshot.push({
        step: b.step,
        uid: b.uid,
        x: b.x,
        y: b.y,
        r: badgeR,
      });

      // Subtle attribution tick when a badge shifted clear of a cluster.
      const distFromNode = Math.hypot(b.x - b.node.x, b.y - b.node.y);
      if (distFromNode > b.node.r + badgeR + 7) {
        const ang = Math.atan2(b.y - b.node.y, b.x - b.node.x);
        const sx = b.node.x + cos(ang) * (b.node.r + 1.5);
        const sy = b.node.y + sin(ang) * (b.node.r + 1.5);
        const ex = b.x - cos(ang) * (badgeR + 1.2);
        const ey = b.y - sin(ang) * (badgeR + 1.2);
        strokePolyline([{ x: sx, y: sy }, { x: ex, y: ey }], color, 1.05, 0.72);
      }

      fillCircle(b.x, b.y, badgeR + 1.4, PAPER);
      fillCircle(b.x, b.y, badgeR, color);
      g.save();
      g.font = `700 ${narrow ? 9 : 9.6}px "Atkinson Hyperlegible Next",system-ui,sans-serif`;
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillStyle = PAPER;
      g.fillText(String(b.step), b.x, b.y + 0.4);
      g.restore();
    }
  }

  // Render Central Barycenter compass (or classic Sun fallback when trinaryStars is absent).
  function drawSun() {
    const { x, y, r, zCam } = sunNode;

    if (starNodes.length) {
      g.save();
      g.translate(x, y);

      if (selectedUid === 'sun' || hoverUid === 'sun') {
        fillCircle(0, 0, r + 4.5, PAPER);
        strokeCircle(0, 0, r + 5.2, ACCENT, 1.7);
      }

      // Crisp draftsman Barycenter compass ring + 4 cardinal hairlines + 4-point warm gold/ink star.
      g.save();
      g.globalAlpha = 0.88;
      fillCircle(0, 0, r * 0.88, PAPER);
      g.restore();

      g.save();
      g.setLineDash([2.2, 2.2]);
      strokeCircle(0, 0, r, '#8c5a18', 1.15);
      g.restore();

      const tickIn = r * 0.82;
      const tickOut = r * 1.24;
      drawPath([[0, -tickOut], [0, -tickIn]], '#6a5b3b', 1.0);
      drawPath([[0, tickIn], [0, tickOut]], '#6a5b3b', 1.0);
      drawPath([[-tickOut, 0], [-tickIn, 0]], '#6a5b3b', 1.0);
      drawPath([[tickIn, 0], [tickOut, 0]], '#6a5b3b', 1.0);

      const outer = r * 0.72;
      const inner = r * 0.24;
      const starPts = [
        [0, -outer], [inner, -inner], [outer, 0], [inner, inner],
        [0, outer], [-inner, inner], [-outer, 0], [-inner, -inner],
      ];
      drawPath(starPts, '#e8c474', 1, true);
      drawPath([...starPts, [0, -outer]], '#7d5612', 1.15, false);
      fillCircle(0, 0, Math.max(1.6, r * 0.15), INK);
      g.restore();
      return;
    }

    drawPaperShadow(x, y, r, zCam, 0.9);
    g.save();
    g.translate(x, y);

    if (selectedUid === 'sun' || hoverUid === 'sun') {
      fillCircle(0, 0, r + 5, PAPER);
      strokeCircle(0, 0, r + 5.5, ACCENT, 1.8);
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

  // Render one of the 3 Trinary Core Stars with fine rotating pen corona, Rough.js hachure core, and crisp Greek emblem.
  function drawTrinaryStar(st) {
    const alpha = nodeAlpha(st);
    const { x, y, r, zCam } = st;
    const active = selectedUid === st.uid || hoverUid === st.uid;

    g.save();
    g.globalAlpha = alpha;
    drawPaperShadow(x, y, r, zCam, alpha * 0.9);
    g.translate(x, y);

    if (active) {
      fillCircle(0, 0, r + 4.4, PAPER);
      strokeCircle(0, 0, r + 5.1, st.color, 1.85);
    }

    // Fine rotating pen corona rays.
    g.save();
    g.rotate(time * (0.44 + st.idx * 0.12) + st.idx * 0.9);
    for (let k = 0; k < 12; k++) {
      g.rotate(TURN / 12);
      const tip = k % 2 ? r * 1.48 : r * 1.28;
      drawPath([[r * 1.06, 0], [tip, 0]], st.color, Math.max(0.85, r * 0.078));
    }
    g.restore();

    fillCircle(0, 0, r, st.pigment);
    const drewSketch = sketch('trinary-star-' + st.idx, r / 36, pen =>
      pen.circle(0, 0, 72, {
        seed: 710 + st.idx * 29,
        stroke: INK,
        strokeWidth: 2.4,
        roughness: 1.15,
        fill: st.color + '5c',
        fillWeight: 1.65,
        hachureAngle: 24 + st.idx * 55,
        hachureGap: 8,
      })
    );
    if (!drewSketch) strokeCircle(0, 0, r, INK, 1.35);

    // Crisp alpha / beta / gamma emblem right on the star core.
    const fontSize = clamp(r * 0.92, 9.5, 14.5);
    drawLabelText(st.symbol, 0, 0.4, st.labelInk || st.color, fontSize, '700');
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
      drawPath([[-r * 0.45, 0], [r * 0.45, 0]], s.color, 1.15);
      drawPath([[0, -r * 0.45], [0, r * 0.45]], s.color, 1.15);
    } else if (s.kind === 'education') {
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

    if (active || (cam.zoom >= 1.75 && cam.zoom < 2.15 && unit >= 420 && alpha > 0.5)) {
      if (active) {
        fillCircle(x, y, 9.5, PAPER);
        strokeCircle(x, y, 10.2, INK, 1.25);
      }
      drawLabelText(String(n.noteNum), x, active ? y : y + r + 9, n.color, active ? 11.5 : 9.5);
    }
  }

  // Render Comet with 3D-projected anti-solar hand-inked tail (softly fades near active nodes/planets/badges).
  function drawComet() {
    const { x, y, r } = comet;
    const dist = Math.hypot(comet.wx, comet.wy, comet.wz) || 1;
    const tailTip = project3D(
      comet.wx + (comet.wx / dist) * 0.16,
      comet.wy + (comet.wy / dist) * 0.16,
      comet.wz + (comet.wz / dist) * 0.16
    );
    const tailAngle = Math.atan2(tailTip.y - y, tailTip.x - x);

    let minDistToActive = Infinity;
    const sel = byId.get(selectedUid);
    if (sel) minDistToActive = Math.min(minDistToActive, Math.hypot(x - sel.x, y - sel.y) - sel.r);
    for (const p of planetNodes) {
      minDistToActive = Math.min(minDistToActive, Math.hypot(x - p.x, y - p.y) - p.r);
    }
    if (lastStoryGeom?.steps) {
      for (const st of lastStoryGeom.steps) {
        minDistToActive = Math.min(minDistToActive, Math.hypot(x - st.node.x, y - st.node.y) - st.node.r);
      }
    }
    const cometAlpha = hoverUid === 'comet' ? 1 : clamp((minDistToActive - 18) / 28, 0.22, 1);

    g.save();
    g.globalAlpha = cometAlpha;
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

  function formatNotePill(n) {
    const raw = String(n.noteNum).padStart(2, '0') + ' · ' + n.title;
    if (raw.length <= 28) return raw;
    const cut = raw.slice(0, 27);
    const sp = cut.lastIndexOf(' ');
    return (sp > 13 ? cut.slice(0, sp) : cut).replace(/[\s,.;:!?-]+$/, '') + '…';
  }

  function segmentsIntersect(x1, y1, x2, y2, x3, y3, x4, y4) {
    const ccw = (ax, ay, bx, by, cx, cy) => (cy - ay) * (bx - ax) - (by - ay) * (cx - ax);
    const d1 = ccw(x1, y1, x2, y2, x3, y3);
    const d2 = ccw(x1, y1, x2, y2, x4, y4);
    const d3 = ccw(x3, y3, x4, y4, x1, y1);
    const d4 = ccw(x3, y3, x4, y4, x2, y2);
    return ((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) && ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0));
  }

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
    const dx = x2 - x1;
    const dy = y2 - y1;
    let t0 = 0;
    let t1 = 1;
    const checks = [
      [-dx, x1 - l],
      [dx, r - x1],
      [-dy, y1 - t],
      [dy, b - y1],
    ];
    for (const [p, q] of checks) {
      if (Math.abs(p) < 1e-8) {
        if (q < 0) return false;
      } else {
        const u = q / p;
        if (p < 0) {
          if (u > t1) return false;
          if (u > t0) t0 = u;
        } else {
          if (u < t0) return false;
          if (u < t1) t1 = u;
        }
      }
    }
    return t0 <= t1;
  }

  // Collision-aware label placement with 3-tier Semantic Zoom LOD:
  // Macro (< 1.28): 6 flagship planets + active/hovered node (+ Greek emblems on 3 stars).
  // Mid (>= 1.28 or lens active): + 3 Trinary Star pills + visible Satellite/Lab/Education pills.
  // Micro (>= 2.15): + up to 10 front-most in-view Asteroid Note pills (zero overlap).
  function drawLabels() {
    labelsAt = [];
    const narrow = width < 460;
    const baseSize = narrow ? clamp(width * 0.036, 11.5, 13) : clamp(width * 0.0185, 12.5, 14.8);
    const satSize = narrow ? 11.5 : clamp(baseSize - 1, 11.5, 13);
    const noteSize = narrow ? 11.5 : clamp(baseSize - 1.5, 11.5, 12.5);
    const bottomPad = !hasInteracted && badge3d ? (narrow ? 44 : 40) : 6;

    // Hard obstacle circles/boxes: Barycenter, 3 Trinary Core Stars, 6 Flagship Planets, Comet, & active step badges.
    const coreBodies = [sunNode, ...starNodes, comet, ...planetNodes];
    const coreBoxes = [
      ...coreBodies.map(b => [b.x - b.r - 3.5, b.y - b.r - 3.5, b.x + b.r + 3.5, b.y + b.r + 3.5]),
      ...activeStoryBadges,
    ];
    const satEntries = satNodes.map(s => {
      const effR = s.kind === 'education' ? s.r * 1.24 + 3.5 : s.kind === 'lab' ? s.r * 1.15 + 3.5 : s.r + 3.5;
      return { uid: s.uid, x: s.x, y: s.y, r: effR, box: [s.x - effR, s.y - effR, s.x + effR, s.y + effR] };
    });
    const satBoxes = satEntries.map(s => s.box);
    const inViewNoteEntries = cam.zoom >= 2.15
      ? noteNodes
        .filter(n => !n.occluded && n.x >= -10 && n.x <= width + 10 && n.y >= -10 && n.y <= height + 10)
        .map(n => ({ uid: n.uid, x: n.x, y: n.y, r: n.r + 2.5 }))
      : [];
    const labelBoxes = orbitScale ? [[0, 0, 135, 42]] : [];
    if (!hasInteracted && badge3d) {
      labelBoxes.push([0, height - bottomPad, Math.min(width, narrow ? width : 320), height]);
    }
    // Central Trinary Core exclusion circle so planet labels never drift under or over the 3-star core.
    const coreExclR = starNodes.length
      ? Math.max(...starNodes.map(st => Math.hypot(st.x - sunNode.x, st.y - sunNode.y) + st.r)) + (narrow ? 10 : 10)
      : sunNode.r + 10;

    const placed = [];
    const placedLeaders = [];

    function overlapsAny(cx, cy, half, high, list, margin = 0) {
      return list.some(
        b => cx + half + margin > b[0] && cx - half - margin < b[2] && cy + high + margin > b[1] && cy - high - margin < b[3]
      );
    }

    function rectHitsCircle(cx, cy, half, high, ox, oy, rad) {
      const nx = clamp(ox, cx - half, cx + half);
      const ny = clamp(oy, cy - high, cy + high);
      return Math.hypot(ox - nx, oy - ny) < rad;
    }

    function hitsAnyIcon(cx, cy, half, high, body, includeSats = true) {
      // Never overlap the label's own body disk (keeps Qwen Tool Controller & all satellites cleanly offset from rims).
      const selfPad = body.kind === 'education' ? body.r * 1.24 + 4 : body.kind === 'lab' ? body.r * 1.15 + 4 : body.r + 4.5;
      if (rectHitsCircle(cx, cy, half, high, body.x, body.y, selfPad)) return true;
      for (const other of coreBodies) {
        if (other.uid === body.uid) continue;
        if (rectHitsCircle(cx, cy, half, high, other.x, other.y, other.r + 4)) return true;
      }
      if (includeSats) {
        for (const se of satEntries) {
          if (se.uid === body.uid) continue;
          if (rectHitsCircle(cx, cy, half, high, se.x, se.y, se.r + 1.5)) return true;
        }
      }
      if (body.kind === 'note' && inViewNoteEntries.length) {
        for (const ne of inViewNoteEntries) {
          if (ne.uid === body.uid) continue;
          if (rectHitsCircle(cx, cy, half, high, ne.x, ne.y, ne.r)) return true;
        }
      }
      return false;
    }

    function leaderCrossesObstacle(body, cx, cy, half, high) {
      const lx = clamp(body.x, cx - half, cx + half);
      const ly = clamp(body.y, cy - high, cy + high);
      const ang = Math.atan2(ly - body.y, lx - body.x);
      const sx = body.x + (body.r + 4.5) * cos(ang);
      const sy = body.y + (body.r + 4.5) * sin(ang);
      for (const other of coreBodies) {
        if (other.uid === body.uid) continue;
        if (segmentHitsCircle(sx, sy, lx, ly, other.x, other.y, other.r + 4)) return true;
      }
      for (const box of labelBoxes) {
        if (segmentHitsBox(sx, sy, lx, ly, box)) return true;
      }
      for (const badgeBox of activeStoryBadges) {
        const padded = [badgeBox[0] - 2, badgeBox[1] - 2, badgeBox[2] + 2, badgeBox[3] + 2];
        if (segmentHitsBox(sx, sy, lx, ly, padded)) return true;
      }
      for (const [x1, y1, x2, y2] of placedLeaders) {
        if (segmentsIntersect(sx, sy, lx, ly, x1, y1, x2, y2)) return true;
      }
      if (lastStoryGeom?.hops) {
        for (const hop of lastStoryGeom.hops) {
          const pts = hop.pts;
          for (let k = 0; k < pts.length - 1; k++) {
            if (segmentsIntersect(sx, sy, lx, ly, pts[k].x, pts[k].y, pts[k + 1].x, pts[k + 1].y)) {
              return true;
            }
          }
        }
      }
      return false;
    }

    function tryPlace(body, text, color, size, weight, allowLeader) {
      if (body.x < -12 || body.x > width + 12 || body.y < -12 || body.y > height + 12) return false;
      g.font = `${weight} ${size}px "Atkinson Hyperlegible Next",system-ui,sans-serif`;
      const half = g.measureText(text).width * 0.5 + (narrow ? 5.2 : 6.8);
      const high = Math.max(8.2, size * 0.68);
      const isSecondary = body.kind === 'satellite' || body.kind === 'lab' || body.kind === 'education' || body.kind === 'star';
      const pad = body.r + (
        body.ringed
          ? (narrow ? 12 : 19)
          : body.hasPrism
            ? (narrow ? 12 : 19)
            : isSecondary
              ? (narrow ? 10 : 15)
              : (narrow ? 9 : 13)
      );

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

      function clearHard(cx, cy, includeSats = true, enforceVoronoi = true) {
        if (!inBounds(cx, cy)) return false;
        if (body.kind === 'planet') {
          if (rectHitsCircle(cx, cy, half, high, sunNode.x, sunNode.y, coreExclR)) return false;
          // Voronoi planet ownership: keep each planet's pill strictly closer to its own planet than any sibling planet.
          if (enforceVoronoi) {
            const ownDist = Math.hypot(cx - body.x, cy - body.y);
            for (const other of planetNodes) {
              if (other.uid === body.uid) continue;
              if (Math.hypot(cx - other.x, cy - other.y) < ownDist * 0.94) return false;
            }
          }
        }
        if (hitsAnyIcon(cx, cy, half, high, body, includeSats)) return false;
        if (overlapsAny(cx, cy, half, high, activeStoryBadges, 1.5)) return false;
        if (overlapsAny(cx, cy, half, high, labelBoxes, 1.5)) return false;
        if (placedLeaders.length) {
          const candBox = [cx - half - 2, cy - high - 2, cx + half + 2, cy + high + 2];
          if (placedLeaders.some(([x1, y1, x2, y2]) => segmentHitsBox(x1, y1, x2, y2, candBox))) return false;
        }
        return true;
      }

      // 16 compass directions ordered outward-radial first so every star/satellite/planet finds an unobstructed quadrant.
      const baseAngle = Math.atan2(uy, ux);
      const compass = [];
      for (let k = 0; k < 16; k++) {
        const step = k === 0 ? 0 : (k % 2 === 1 ? Math.ceil(k / 2) : -Math.ceil(k / 2));
        const ang = baseAngle + (step * TURN) / 16;
        compass.push([cos(ang), sin(ang)]);
      }
      const offsets = [
        [0, prefY],
        [prefX * 0.85, prefY * 0.85],
        [prefX, 0],
        ...compass,
      ];

      let chosen = null;

      // Stage 1: strictly icon-free local placement across radial distances (16 compass angles, avoiding all stars, planets, AND satellites/diamonds).
      const stage1Scales = body.kind === 'planet' && narrow ? [0.92, 1.08, 1.28, 1.50] : [1.0, 1.24, 1.50];
      for (const ringScale of stage1Scales) {
        for (const [ix, iy] of offsets) {
          const cx = clamp(
            body.x + ix * (pad * ringScale + (Math.abs(ix) > 0.18 ? half * 0.96 : 0)),
            half + 3,
            width - half - 3
          );
          const cy = clamp(
            body.y + iy * (pad * ringScale + (Math.abs(iy) > 0.18 ? high * 0.88 : 0)),
            high + 3,
            height - bottomPad - high - 2
          );
          if (clearHard(cx, cy, true)) {
            chosen = { x: cx, y: cy, leader: false };
            break;
          }
        }
        if (chosen) break;
      }

      // Stage 2: compact sat-clear leader fallback for flagship planets before any relaxed placement.
      if (!chosen && allowLeader) {
        const allBoxes = [...coreBoxes, ...labelBoxes];
        const candidates = [];
        for (const ringMul of [0.95, 1.18, 1.42, 1.68, 2.0, 2.35]) {
          for (let k = 0; k < 24; k++) {
            const ang = (k / 24) * TURN;
            const cx = clamp(body.x + cos(ang) * (pad * ringMul + half * 0.85), half + 3, width - half - 3);
            const cy = clamp(body.y + sin(ang) * (pad * ringMul + high * 0.95), high + 3, height - bottomPad - high - 2);
            candidates.push([cx, cy]);
          }
        }
        const xs = [body.x, body.x + prefX * (pad + half), body.x - prefX * (pad + half * 0.7)];
        const ys = [body.y + prefY * (pad + high), body.y - prefY * (pad + high), body.y];
        for (const [l, t, rB, bB] of allBoxes) {
          xs.push(l - half - 3, rB + half + 3);
          ys.push(t - high - 3, bB + high + 3);
        }
        for (const cx of xs) {
          for (const cy of ys) candidates.push([cx, cy]);
        }
        const edgeCandidates = [
          [body.x, high + 4],
          [body.x, height - bottomPad - high - 3],
          [half + 4, body.y],
          [width - half - 4, body.y],
          [half + 4, high + 4],
          [width - half - 4, high + 4],
        ];
        function pickBest(maxEdgeDist, requireSatClear, requireVoronoi = true, requireCleanLeader = true, allowEdge = false) {
          let bestScore = Infinity;
          let best = null;
          const pool = allowEdge ? [...candidates, ...edgeCandidates] : candidates;
          for (const [cx, cy] of pool) {
            if (!clearHard(cx, cy, requireSatClear, requireVoronoi)) continue;
            const lx = clamp(body.x, cx - half, cx + half);
            const ly = clamp(body.y, cy - high, cy + high);
            const edgeDist = Math.hypot(lx - body.x, ly - body.y);
            if (edgeDist > maxEdgeDist) continue;
            const crosses = leaderCrossesObstacle(body, cx, cy, half, high);
            if (requireCleanLeader && crosses) continue;
            const centerDist2 = (cx - body.x) ** 2 + (cy - body.y) ** 2;
            let score = edgeDist * edgeDist * 2.4 + centerDist2 * 0.22;
            if (!requireSatClear && overlapsAny(cx, cy, half, high, satBoxes)) score += 18000;
            if (Math.abs(rvy) > 16 && (cy - sunNode.y) * rvy < 0) score += 2800;
            if (Math.abs(rvx) > 16 && (cx - sunNode.x) * rvx < 0) score += 1800;
            if (crosses) score += 1000000;
            if (score < bestScore) {
              bestScore = score;
              best = { x: cx, y: cy, leader: edgeDist > pad + 4 };
            }
          }
          return best;
        }
        const capTight = narrow ? 58 : 72;
        const capMed = narrow ? 82 : 108;
        chosen =
          pickBest(capTight, true, true, true, false) ||
          pickBest(capTight, true, false, true, false) ||
          pickBest(capMed, true, true, true, false) ||
          pickBest(capMed, true, false, true, false) ||
          pickBest(capTight, true, false, false, false) ||
          pickBest(capMed, true, false, false, false) ||
          pickBest(narrow ? 115 : 150, true, false, true, false) ||
          pickBest(Infinity, true, false, true, true) ||
          pickBest(Infinity, true, false, false, true) ||
          pickBest(Infinity, false, false, false, true);
      }

      if (!chosen) return false;

      const box = [chosen.x - half, chosen.y - high, chosen.x + half, chosen.y + high];
      labelBoxes.push(box);
      if (chosen.leader) {
        const lx = clamp(body.x, chosen.x - half, chosen.x + half);
        const ly = clamp(body.y, chosen.y - high, chosen.y + high);
        const ang = Math.atan2(ly - body.y, lx - body.x);
        placedLeaders.push([body.x + (body.r + 4.5) * cos(ang), body.y + (body.r + 4.5) * sin(ang), lx, ly]);
      }
      labelsAt.push({ x: chosen.x, y: chosen.y, half, high, uid: body.uid });
      placed.push({ body, text, color, size, weight, x: chosen.x, y: chosen.y, half, high, leader: chosen.leader });
      return true;
    }

    // Leave space for the chosen path. A dimmed planet still reveals its name on hover.
    const sortedPlanets = [...planetNodes].sort((a, b) => {
      const aPrio = (a.uid === selectedUid ? 4 : 0) + (a.uid === hoverUid ? 2 : 0) + (matchesLens(a) ? 1 : 0);
      const bPrio = (b.uid === selectedUid ? 4 : 0) + (b.uid === hoverUid ? 2 : 0) + (matchesLens(b) ? 1 : 0);
      if (aPrio !== bPrio) return bPrio - aPrio;
      return a.zCam - b.zCam;
    });
    for (const p of sortedPlanets) {
      if (nodeAlpha(p) < 0.5) continue;
      const weight = p.uid === selectedUid || p.uid === hoverUid ? '700' : '600';
      tryPlace(p, p.title, p.labelInk, baseSize, weight, true);
    }

    // Active/hovered non-planet node label (Star, Satellite, Lab, Education, Barycenter, or Note).
    for (const specialUid of [hoverUid, selectedUid]) {
      if (!specialUid || specialUid === 'comet') continue;
      const body = byId.get(specialUid);
      if (!body || body.kind === 'planet') continue;
      if (labelsAt.some(l => l.uid === body.uid)) continue;
      const txt = body.kind === 'note'
        ? formatNotePill(body)
        : body.kind === 'star'
          ? starPillText(body)
          : body.title;
      tryPlace(body, txt, body.labelInk || body.color || INK, satSize, '650', false);
    }

    // When Barycenter is selected, also reveal Education Alma Mater beacons cleanly at 100% zoom.
    if (selectedUid === 'sun') {
      const eduBeacons = satNodes
        .filter(s => s.kind === 'education' && !labelsAt.some(l => l.uid === s.uid))
        .sort((a, b) => a.zCam - b.zCam);
      for (const s of eduBeacons) {
        tryPlace(s, s.title, s.color || INK, satSize, '560', false);
      }
    }

    // Tier 2 (Mid LOD: zoom >= 1.28 or Constellation Lens active): 3 Trinary Star pills + visible Satellites/Labs/Edu.
    if (cam.zoom >= 1.28 || activeLens !== 'all') {
      const visibleStars = starNodes
        .filter(st => !labelsAt.some(l => l.uid === st.uid) && (activeLens === 'all' || matchesLens(st)))
        .sort((a, b) => a.zCam - b.zCam);
      for (const st of visibleStars) {
        tryPlace(st, starPillText(st), st.labelInk || st.color, satSize, '620', false);
      }

      const visibleSats = satNodes
        .filter(s => !labelsAt.some(l => l.uid === s.uid) && matchesLens(s))
        .sort((a, b) => a.zCam - b.zCam);
      for (const s of visibleSats) {
        tryPlace(s, s.title, s.color || INK, satSize, '560', false);
      }
    }

    // Tier 3 (Micro LOD: zoom >= 2.15): reveal up to 10 front-most in-view Asteroid Note pills with zero overlaps.
    if (cam.zoom >= 2.15) {
      const curBody = byId.get(selectedUid);
      const preferredNotes = new Set(curBody?.notes || []);
      if (curBody?.chapterIndex) preferredNotes.add(curBody.chapterIndex);

      const candidateNotes = noteNodes
        .filter(
          n =>
            !n.occluded && !labelsAt.some(l => l.uid === n.uid) &&
            matchesLens(n) &&
            n.x >= 18 && n.x <= width - 18 &&
            n.y >= 18 && n.y <= height - bottomPad - 12
        )
        .sort((a, b) => {
          const ap = preferredNotes.has(a.noteNum) ? 1 : 0;
          const bp = preferredNotes.has(b.noteNum) ? 1 : 0;
          if (ap !== bp) return bp - ap;
          return a.zCam - b.zCam;
        });

      let placedNotes = 0;
      for (const n of candidateNotes) {
        if (placedNotes >= 10) break;
        if (tryPlace(n, formatNotePill(n), n.color || INK, noteSize, '540', false)) {
          placedNotes += 1;
        }
      }
    }

    // Sub-pass A: draw ALL leader lines as subtle dashed neutral drafting hairlines strictly BEFORE any label pills.
    lastPlacedLeaders = [];
    for (const item of placed) {
      if (!item.leader) continue;
      const { body, x, y, half, high } = item;
      const lx = clamp(body.x, x - half, x + half);
      const ly = clamp(body.y, y - high, y + high);
      const ang = Math.atan2(ly - body.y, lx - body.x);
      const startR = body.r + 4.5;
      if (Math.hypot(lx - body.x, ly - body.y) <= startR + 2) continue;
      const sx = body.x + startR * cos(ang);
      const sy = body.y + startR * sin(ang);
      lastPlacedLeaders.push({ uid: body.uid, x1: sx, y1: sy, x2: lx, y2: ly });
      g.save();
      g.globalAlpha = Math.max(0.28, nodeAlpha(body) * 0.72);
      g.setLineDash([2.5, 2.5]);
      drawPath([[sx, sy], [lx, ly]], '#5b6478', 0.9);
      g.restore();
    }

    // Sub-pass B: draw ALL opaque cream-paper pill backdrops & label text strictly ON TOP.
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

    // While zooming back to the overview, keep the centered pan target set by setZoom.
    if (followUid && cam.zoom > 1.05 && cam.targetZoom > 1.05 && !activePointers.size) {
      const target = byId.get(followUid);
      if (target) {
        const wantX = cam.panX + (width * 0.5 - target.x);
        const wantY = cam.panY + (height * 0.5 - target.y);
        const [cx, cy] = clampPanValues(wantX, wantY, cam.zoom);
        cam.targetPanX = cx;
        cam.targetPanY = cy;
        // There is no easing frame to finish the pan with reduced motion.
        if (reduced.matches && (cam.panX !== cx || cam.panY !== cy)) {
          snapCamera();
          updatePositions();
        }
      }
    }

    g.clearRect(0, 0, width, height);
    g.lineJoin = 'round';
    g.lineCap = 'round';

    drawSkyBackdrop();
    drawPartBeltArcs();

    const ringHalves = planetNodes.map(p => ({ p, ...buildRingSegments(p) }));
    for (const r of ringHalves) drawRingHalf(r.p, r.backSegs, false);

    drawHillRings();
    drawTrinaryCoreGuides();
    if (starNodes.length) drawBarycenterReticle();
    drawSatelliteTethers();
    const ringedPeers = drawObsidianArcs();
    const storyGeom = computeActiveStoryGeometry();
    lastStoryGeom = storyGeom;
    activeStoryBadges = [];
    drawActiveStoryline(storyGeom, 'ribbons');

    // Depth-sorted painter queue: back-most (largest zCam) first, front-most last.
    // When trinaryStars are active, the Barycenter reticle is drawn behind all stars above.
    const queue = [
      { kind: 'front-rings', zCam: -0.004 },
      ...(starNodes.length ? [] : [{ kind: 'sun', node: sunNode, zCam: sunNode.zCam }]),
      ...starNodes.map(node => ({ kind: 'star', node, zCam: node.zCam })),
      { kind: 'comet', node: comet, zCam: comet.zCam },
      ...planetNodes.map(node => ({ kind: 'planet', node, zCam: node.zCam })),
      ...satNodes.map(node => ({ kind: 'satellite', node, zCam: node.zCam })),
      ...noteNodes.filter(n => !n.occluded).map(node => ({ kind: 'note', node, zCam: node.zCam })),
    ];
    queue.sort((a, b) => b.zCam - a.zCam);

    for (const item of queue) {
      if (item.kind === 'front-rings') {
        for (const r of ringHalves) drawRingHalf(r.p, r.frontSegs, true);
      } else if (item.kind === 'sun') {
        drawSun();
      } else if (item.kind === 'star') {
        drawTrinaryStar(item.node);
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

    drawActiveStoryline(storyGeom, 'foreground');
    drawLabels();
    targets = [...starNodes, ...planetNodes, ...satNodes, sunNode, comet, ...noteNodes.filter(n => !n.occluded)];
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
      if (autoTour && storylines.length > 1 && !reduced.matches) {
        tourElapsed += dt;
        if (tourElapsed >= TOUR_INTERVAL) {
          tourElapsed = 0;
          const curIdx = storylines.findIndex(s => s.id === activeStorylineId);
          const nextStory = storylines[(curIdx + 1) % storylines.length];
          tourTo(nextStory);
        }
      }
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

  let lastZoomTarget;
  function syncZoomControls() {
    if (lastZoomTarget === cam.targetZoom) return;
    lastZoomTarget = cam.targetZoom;
    const pct = Math.round(cam.targetZoom * 100);
    if (fitBtn) {
      fitBtn.textContent = pct + '%';
      fitBtn.setAttribute('aria-description', 'Current zoom: ' + pct + '%.');
    }
    if (outBtn) outBtn.disabled = cam.targetZoom <= MIN_ZOOM + 0.01;
    if (inBtn) inBtn.disabled = cam.targetZoom >= MAX_ZOOM - 0.01;
    canvas.classList.toggle('magnified', cam.targetZoom > 1.03);
    if (lodPill) {
      const level = getLodLabel(cam.targetZoom);
      if (lodPill.textContent !== level) lodPill.textContent = level;
      lodPill.classList.toggle('is-mid', cam.targetZoom >= 1.28 && cam.targetZoom < 2.15);
      lodPill.classList.toggle('is-micro', cam.targetZoom >= 2.15);
    }
  }

  function setCoreMode(nextMode) {
    coreMode = nextMode === 'figure8' ? 'figure8' : 'trinary';
    if (coreModeBtn) {
      const isFig8 = coreMode === 'figure8';
      coreModeBtn.textContent = isFig8 ? 'Core: Figure-8 ∞' : 'Core: Trinary';
      coreModeBtn.setAttribute('aria-pressed', String(isFig8));
    }
    // Keep the focused control in the DOM when changing the stars' paths.
    const alternate = detail?.querySelector('.sky-action-btn');
    if (alternate) alternate.textContent = coreMode === 'trinary' ? 'Switch to Figure-8 ∞' : 'Switch to Trinary';
    paint();
    schedule();
  }

  function pauseStoryTour() {
    if (!autoTour) return;
    autoTour = false;
    tourElapsed = 0;
    if (storyAutoBtn) storyAutoBtn.setAttribute('aria-pressed', 'false');
  }

  const STORY_STOP_CAPTIONS = {
    'story-cross-os': {
      'star-agents': 'You send a command and nothing happens. How far did it get?',
      'agent-continue': 'Agent Continue shows whether the machine rejected the key or someone paused the job.',
      'weflow-harness': 'In WeFlow, two people can search for the same date. Their access determines which chats they see.',
      'forge-docs': 'A technician finds the right manual. Does the advice still work on the device in front of them?',
      'cs496-support-evidence-gate': 'When the software version is missing, the support prototype asks for it before giving advice.',
    },
    'story-grounded-rag': {
      'star-evidence': 'A number comes with a citation. How can you tell if it’s the right number?',
      'nvidia-rag': 'Follow a revenue figure up the column. The heading tells you which year it belongs to.',
      'lab-notebook': 'See which passage comes first when you search by exact words, by meaning, or by both.',
      'osef-video': 'Keep the video clip fixed. Rounding the timestamps can change whether it counts as a match.',
      'debate-engine': 'Two reviewers disagree. Compare their votes before looking at the final decision.',
    },
    'story-3d-ui': {
      'star-frontend': 'A customer wants to see how high the camera rim sits. A front view hides the answer.',
      'spartina-studio': 'Turn the phone case sideways. The light catches the raised edge around the camera.',
      'artisk-agent-product': 'At Artisk, four specialists see the same case history as a customer’s question changes hands.',
      'browser-rag-evidence-inspector': 'Switch PDFs while a search runs. A late answer should stay with the file you searched.',
      'lab-inspector': 'Open a PDF in the browser lab and select a result to see its exact wording on the page.',
    },
    'story-local-models': {
      'star-agents': 'The model is larger than the graphics card’s memory. What can stay on the card?',
      'heterogeneous-systems': 'See which parts of the model fit on the graphics card and which stay in system memory.',
      'qwen-tool-call-controller': 'A smaller model needs help with tool calls. Compare seven tasks before and after adding checks.',
      'llava-gi': 'A new question can hide a familiar image. Check whether the model saw that frame during training.',
      'newspulse-cs310': 'For a forecast, the dividing line is time. Train on earlier trading days and test on later ones.',
    },
  };

  function stopCaptionFor(story, step) {
    if (!story) return '';
    const map = STORY_STOP_CAPTIONS[story.id];
    const resolved = step ? (resolveUid(step.id) || String(step.id)) : '';
    if (map && step) {
      return map[step.id] || map[resolved] || step.edgeLabel || story.caption || story.title || '';
    }
    return step?.edgeLabel || story.caption || story.title || '';
  }

  function syncStoryStepActive() {
    const active = getActiveStoryline();
    const position = q('.sky-position');
    if (!storyStepsEl || !active || !active.steps?.length) {
      if (position) position.textContent = '';
      if (storyNavEl) storyNavEl.hidden = true;
      return;
    }
    const markers = [...storyStepsEl.querySelectorAll('button[data-step-uid]')];
    const at = markers.findIndex(b => b.dataset.stepUid === selectedUid);
    const total = markers.length || active.steps.length;
    if (position) position.textContent = at < 0 ? '1 / ' + total : (at + 1) + ' / ' + total;
    for (const btn of markers) {
      if (btn.dataset.stepUid === selectedUid) btn.setAttribute('aria-current', 'step');
      else btn.removeAttribute('aria-current');
    }
    if (storyNavEl) storyNavEl.hidden = total < 2;
    const activeIdx = at >= 0 ? at : 0;
    const activeStep = active.steps[activeIdx];
    if (storyCaptionEl) {
      storyCaptionEl.textContent = stopCaptionFor(active, activeStep);
    }
    if (storyPrevBtn && total >= 2) {
      const prevIdx = (activeIdx - 1 + total) % total;
      const prevStep = active.steps[prevIdx];
      const prevText = 'Previous step (' + (prevIdx + 1) + '/' + total + '): ' + (prevStep?.label || '');
      storyPrevBtn.title = prevText;
      storyPrevBtn.setAttribute('aria-label', prevText);
    }
    if (storyNextBtn && total >= 2) {
      const nextIdx = (activeIdx + 1) % total;
      const nextStep = active.steps[nextIdx];
      const nextText = (nextIdx === 0 ? 'Back to step 1' : 'Next step (' + (nextIdx + 1) + '/' + total + ')')
        + ': ' + (nextStep?.label || '');
      storyNextBtn.title = nextText;
      storyNextBtn.setAttribute('aria-label', nextText);
    }
  }

  function stepStoryline(delta) {
    const active = getActiveStoryline();
    if (!active?.steps?.length) return;
    dismissBadge();
    pauseStoryTour();
    const steps = active.steps;
    const curIdx = steps.findIndex(step => (resolveUid(step.id) || String(step.id)) === selectedUid);
    const nextIdx = curIdx < 0
      ? (delta > 0 ? 0 : steps.length - 1)
      : (curIdx + delta + steps.length) % steps.length;
    selectNode(steps[nextIdx].id, { updateHash: true, fly: true });
  }

  function renderStoryBar() {
    if (!storyBar || !storylines.length) return;
    const active = getActiveStoryline();

    storyBar.classList.toggle('has-path', !!active);
    for (const btn of lensBtns) {
      btn.setAttribute('aria-pressed', String(!active && btn.dataset.lens === activeLens));
    }
    if (storyPillsEl) {
      for (const btn of storyPillsEl.querySelectorAll('button[data-story]')) {
        btn.setAttribute('aria-pressed', String(btn.dataset.story === activeStorylineId));
      }
    }
    if (storyAutoBtn) {
      storyAutoBtn.setAttribute('aria-pressed', String(autoTour));
    }

    if (!active) {
      storyBar.style.removeProperty('--story-color');
      if (storyNavEl) storyNavEl.hidden = true;
      const position = q('.sky-position');
      if (position) position.textContent = '';
      if (storyCaptionEl) {
        storyCaptionEl.textContent = activeLens === 'research'
          ? 'Select a research project to inspect its evidence.'
          : 'Choose a star for a skill, a planet for a project or an asteroid for a note.';
      }
      if (storyStepsEl) storyStepsEl.replaceChildren();
      return;
    }

    storyBar.style.setProperty('--story-color', active.color || '#002fa7');
    if (storyStepsEl) {
      storyStepsEl.replaceChildren();
      const steps = active.steps || [];
      steps.forEach((step, idx) => {
        const resolved = resolveUid(step.id) || String(step.id);
        const btn = el(storyStepsEl, 'button', '');
        btn.type = 'button';
        btn.dataset.stepUid = resolved;
        if (step.edgeLabel) btn.title = step.edgeLabel;
        const numericBadge = Number(step.badge);
        const badgeText = Number.isInteger(numericBadge) && numericBadge >= 1 && numericBadge <= STEP_NUMERALS.length
          ? STEP_NUMERALS[numericBadge - 1]
          : (step.badge || STEP_NUMERALS[idx] || String(idx + 1));
        el(btn, 'span', badgeText, 'sky-step-badge');
        el(btn, 'span', step.label || resolved);
        btn.setAttribute('aria-label', (idx + 1) + ' · ' + step.label + (step.edgeLabel ? ' · ' + step.edgeLabel : ''));
        if (resolved === selectedUid) btn.setAttribute('aria-current', 'step');
        btn.addEventListener('click', () => {
          dismissBadge();
          pauseStoryTour();
          selectNode(step.id, { updateHash: true, fly: true });
        });
      });
    }
    syncStoryStepActive();
  }

  // Only an explicit user selection writes a fragment. Keep the tour
  // highlight and inspector together without replacing a shared URL.
  function tourTo(story, direct = false) {
    if (!story?.steps?.length) return;
    setLens('all');
    activeStorylineId = story.id;
    tourElapsed = 0;
    renderStoryBar();
    const start = story.steps[direct ? 0 : Math.min(1, story.steps.length - 1)];
    selectNode(start.id, { updateHash: direct, fly: false, syncWork: direct });
    fitMap();
    if (direct) followUid = selectedUid;
  }

  function selectStoryline(idOrNull) {
    const path = storylines.find(st => st.id === idOrNull);
    if (path) tourTo(path, true);
    else applyLens('all');
  }

  function setZoom(nextZoom, anchorX = width * 0.5, anchorY = height * 0.5, instant = false) {
    // A stationary mouse can still be over a different node after zooming.
    if (hoverUid !== null) clearHover();
    const z = clamp(nextZoom, MIN_ZOOM, MAX_ZOOM);
    const ratio = z / cam.targetZoom;
    const rawX = (cam.targetPanX + width * 0.5 - anchorX) * ratio + anchorX - width * 0.5;
    const rawY = (cam.targetPanY + height * 0.5 - anchorY) * ratio + anchorY - height * 0.5;
    const [px, py] = clampPanValues(rawX, rawY, z);
    cam.targetZoom = z;
    cam.targetPanX = px;
    cam.targetPanY = py;
    if (followUid && z <= 1.05) cam.targetPanX = cam.targetPanY = 0;
    if (instant || reduced.matches) snapCamera();
    syncZoomControls();
    paint();
    schedule();
  }

  function fitMap() {
    followUid = null;
    cam.targetPanX = 0;
    cam.targetPanY = 0;
    setZoom(1);
  }

  function reset3DView() {
    followUid = null;
    cam.targetYaw = DEFAULT_YAW;
    cam.targetPitch = getDefaultPitch();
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
    if (
      node.kind === 'planet' ||
      node.kind === 'star' ||
      node.kind === 'satellite' ||
      node.kind === 'lab' ||
      node.kind === 'education'
    ) {
      const angle = Math.atan2(node.wx, -node.wz);
      const target = -angle * 0.42 + DEFAULT_YAW * 0.58;
      const delta = wrapAngle(target - cam.targetYaw);
      cam.targetYaw += clamp(delta, -0.65, 0.65);
      const basePitch = width < 460 ? getDefaultPitch() : (node.kind === 'education' ? 0.56 : 0.60);
      cam.targetPitch = clamp(basePitch, MIN_PITCH, MAX_PITCH);
    }
    if (desiredZoom !== null) {
      cam.targetZoom = clamp(desiredZoom, MIN_ZOOM, MAX_ZOOM);
      followUid = cam.targetZoom > 1.05 ? node.uid : null;
      if (!followUid) cam.targetPanX = cam.targetPanY = 0;
    } else {
      // Remember an explicit pick even at 100%. Button and keyboard zoom will
      // follow it. Wheel and drag deliberately take over the focal point.
      followUid = node.uid;
      if (cam.targetZoom <= 1.05) cam.targetPanX = cam.targetPanY = 0;
    }
    if (reduced.matches) snapCamera();
    syncZoomControls();
    paint();
    schedule();
  }

  function setPaused(value) {
    paused = value;
    if (paused) pauseStoryTour();
    if (playBtn) {
      playBtn.textContent = paused ? 'Play' : 'Pause';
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

  function el(parent, tag, text, cls) {
    const node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = text;
    if (cls) node.className = cls;
    parent.append(node);
    return node;
  }

  // Build Storyline Bar pills when storylines exist.
  if (storyBar && storyPillsEl && storylines.length) {
    storyPillsEl.replaceChildren();
    for (const st of storylines) {
      const symbols = { 'story-cross-os': 'α Tools', 'story-grounded-rag': 'γ Sources',
        'story-3d-ui': 'β Interfaces', 'story-local-models': 'Local models' };
      const btn = el(storyPillsEl, 'button', symbols[st.id] || st.shortTitle || st.title);
      btn.type = 'button';
      btn.dataset.story = st.id;
      btn.title = st.title || st.shortTitle || '';
      btn.setAttribute('aria-pressed', String(st.id === activeStorylineId));
      if (st.color) btn.style.setProperty('--story-color', st.color);
      btn.addEventListener('click', () => {
        dismissBadge();
        pauseStoryTour();
        if (activeStorylineId === st.id) {
          selectStoryline(null, { userTriggered: true });
        } else {
          selectStoryline(st.id, { userTriggered: true });
        }
      });
    }
    // Replacing the step buttons during keyboard or pointer exploration loses the target.
    storyStepsEl?.addEventListener('focusin', pauseStoryTour);
    storyStepsEl?.addEventListener('pointerenter', pauseStoryTour);
    storyNavEl?.addEventListener('focusin', pauseStoryTour);
    storyNavEl?.addEventListener('pointerenter', pauseStoryTour);
    storyPrevBtn?.addEventListener('click', () => stepStoryline(-1));
    storyNextBtn?.addEventListener('click', () => stepStoryline(1));
    storyBar.addEventListener('keydown', e => {
      if (!activeStorylineId || e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        stepStoryline(-1);
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        stepStoryline(1);
      }
      if (e.defaultPrevented && storyStepsEl?.contains(e.target)) {
        storyStepsEl.querySelector('[aria-current="step"]')?.focus({ preventScroll: true });
      }
    });
    if (storyAutoBtn) {
      storyAutoBtn.disabled = reduced.matches;
      storyAutoBtn.addEventListener('click', () => {
        dismissBadge();
        autoTour = !autoTour;
        tourElapsed = 0;
        if (autoTour) {
          if (!activeStorylineId) tourTo(storylines[0]);
          if (paused && !reduced.matches) setPaused(false);
        }
        renderStoryBar();
        paint();
        schedule();
      });
    }
    renderStoryBar();
  }

  // Build grouped <select class="sky-jump"> menu with concise option labels so text never collides with the dropdown caret.
  function formatMenuLabel(text, maxLen = 40) {
    const clean = String(text || '').trim();
    return clean.length > maxLen ? clean.slice(0, maxLen - 1).trimEnd() + '…' : clean;
  }

  if (menu) {
    menu.replaceChildren();
    function addGroup(label, items) {
      if (!items.length) return;
      const grp = el(menu, 'optgroup', '');
      grp.label = label;
      for (const [val, txt] of items) {
        const opt = el(grp, 'option', formatMenuLabel(txt, 40));
        opt.value = val;
      }
    }
    if (starNodes.length) {
      addGroup('Trinary core (3 stars + barycenter)', [
        ...starNodes.map(s => [s.uid, starTitleText(s)]),
        ['sun', '✦ ' + sunNode.title + ' · Barycenter'],
      ]);
    } else {
      addGroup('Center', [['sun', '☀ ' + sunNode.title]]);
    }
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
  function showSelection() {
    pauseStoryTour();
    clearHover();
    const heading = detail?.querySelector('h3');
    if (!heading) return;
    heading.focus({ preventScroll: true });
    const stacked = matchMedia('(max-width: 60rem)').matches;
    inspector.scrollIntoView({ block: stacked ? 'start' : 'nearest', behavior: reduced.matches ? 'instant' : 'smooth' });
  }
  openSelection?.addEventListener('click', showSelection);
  backToMap?.addEventListener('click', () => {
    canvas.focus({ preventScroll: true });
    screen.scrollIntoView({ block: 'center', behavior: reduced.matches ? 'instant' : 'smooth' });
  });
  // The automatic tour must not replace a link under a reader's pointer or focus.
  inspector?.addEventListener('focusin', pauseStoryTour);
  inspector?.addEventListener('pointerenter', pauseStoryTour);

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
      sun: 'About me',
      star: 'Engineering skill',
      planet: 'Featured project',
      satellite: 'Related project',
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

    const localPath = node.kind === 'star' && activeStorylineId === 'story-local-models';
    const title = localPath ? 'α · Local models' : node.kind === 'star' ? starTitleText(node) : node.title;
    el(detail, 'h3', title).tabIndex = -1;
    if (openSelection) openSelection.querySelector('span').textContent = title;
    const subjectText = node.kind === 'sun' ? 'Applied AI and frontend engineering' : node.subject;
    if (subjectText) el(detail, 'p', subjectText, 'sky-subject');
    el(detail, 'p', localPath ? 'How can a model that exceeds GPU memory serve a request? Follow the split between the graphics card and host memory.' : node.kind === 'note' ? node.intro : node.summary, 'sky-summary');

    // Primary action buttons placed immediately above the fold before detail cues.
    const actions = el(detail, 'div', '', 'sky-actions');
    function addChoreographyToggle() {
      if (!starNodes.length) return;
      const toggleBtn = el(
        actions,
        'button',
        coreMode === 'trinary' ? 'Switch to Figure-8 ∞' : 'Switch to Trinary',
        'sky-action-btn'
      );
      toggleBtn.type = 'button';
      toggleBtn.addEventListener('click', () => {
        dismissBadge();
        setCoreMode(coreMode === 'trinary' ? 'figure8' : 'trinary');
      });
    }

    if (node.kind === 'star') {
      if (localPath) {
        const memory = byId.get('heterogeneous-systems');
        if (memory) el(actions, 'a', 'See the memory split →', 'go').href = memory.href;
      } else if (node.href) {
        const project = byId.get(node.href.slice(1));
        const anchorLink = el(actions, 'a', 'Try ' + (project?.title || 'a demo') + ' →', 'go');
        anchorLink.href = node.href;
        if (node.href.startsWith('#')) {
          const targetKey = node.href.slice(1);
          anchorLink.addEventListener('click', e => {
            e.preventDefault();
            if (workLinks.some(a => a.dataset.pick === targetKey)) {
              jumpToInteractiveDemo(targetKey);
            } else {
              if (observatory.classList.contains('is-theater')) toggleTheater(false);
              document.getElementById(targetKey)?.scrollIntoView({
                behavior: reduced.matches ? 'auto' : 'smooth',
                block: 'start',
              });
            }
          });
        }
      }
      addChoreographyToggle();
    } else if (node.kind === 'planet') {
      const demoBtn = el(actions, 'a', 'Try interactive demo ↓', 'go');
      demoBtn.href = '#' + node.key;
      demoBtn.addEventListener('click', e => {
        e.preventDefault();
        jumpToInteractiveDemo(node.key);
      });

      const caseLink = el(actions, 'a', 'Open case study →', 'sky-secondary-link');
      caseLink.href = node.href;

      if (node.liveUrl) {
        const separateTab = /^https?:/.test(node.liveUrl);
        const live = el(actions, 'a', (node.liveLabel || 'Open project') + (separateTab ? ' ↗' : ' →'), 'sky-secondary-link');
        live.href = node.liveUrl;
        if (separateTab) {
          live.target = '_blank';
          live.rel = 'noopener';
        }
      }
      if (node.chapter) {
        const ch = el(actions, 'a', 'Read note ↗', 'sky-secondary-link');
        ch.href = new URL(node.chapter + '.html' + (node.chapterFragment || ''), bookBase).href;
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
        ch.href = new URL(node.chapter + '.html' + (node.chapterFragment || ''), bookBase).href;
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
      if (node.kind === 'sun') addChoreographyToggle();
    }

    // Compact #c / #e / #d / #v learning cues when present.
    if (node.cues && !localPath) {
      const explanation = el(detail, 'details', '', 'sky-explanation');
      el(explanation, 'summary', 'How it works and what to check');
      explanation.addEventListener('toggle', syncInspectorScrollFade);
      const cueList = el(explanation, 'dl', '', 'sky-cues');
      const cueMeta = [
        ['c', 'Context'],
        ['e', 'Example'],
        ['d', 'Idea'],
        ['v', 'Evidence'],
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
          pauseStoryTour();
          selectNode(item.uid, { updateHash: true, fly: true });
          showSelection();
        });
      }
    }

    if (node.kind === 'note') {
      const owners = bodiesByNoteNum.get(node.noteNum) || [];
      addLinkList(
        'Related skills and projects',
        owners.map(o => ({
          uid: o.uid,
          text: o.kind === 'star' ? starTitleText(o) : o.title,
          sub: o.subject,
          badge: o.kind === 'star' ? o.symbol : '↗',
        })),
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
      if (starNodes.length) {
        addLinkList(
          'Three ways to explore',
          starNodes.map(s => ({ uid: s.uid, text: starTitleText(s), sub: s.subject, badge: s.symbol })),
          'planets'
        );
      }
      addLinkList(
        'Featured projects',
        planetNodes.map(p => ({ uid: p.uid, text: p.title, sub: p.subject, badge: '→' })),
        'outgoing'
      );
    } else if (node.kind === 'star') {
      // The same star starts two paths. Only the local path's four projects
      // explain its memory budget and the checks on its output.
      const connectedPlanets = localPath
        ? getActiveStoryline().steps.slice(1).map(s => byId.get(resolveUid(s.id))).filter(Boolean)
        : getStarConnectedPlanets(node);
      addLinkList(
        'Projects to try',
        connectedPlanets.map(p => ({ uid: p.uid, text: p.title, sub: p.subject, badge: '→' })),
        'outgoing'
      );

      const sourceNotes = localPath
        ? [...new Set(connectedPlanets.flatMap(project => project.notes || []))]
        : node.notes || [];
      const noteIds = sourceNotes.filter(num => num >= 1 && num <= notes.length);
      addLinkList(
        'Linked engineering notes',
        noteIds.slice(0, 6).map(num => ({
          uid: 'note-' + num,
          text: String(num).padStart(2, '0') + ' · ' + notes[num - 1].title,
          badge: '↗',
        })),
        'incoming'
      );
    } else {
      if (node.parent && byId.has(node.parent) && node.parent !== 'sun') {
        const parent = byId.get(node.parent);
        addLinkList(
          'Featured project',
          [{ uid: parent.uid, text: parent.title, sub: parent.subject, badge: '↑' }],
          'planets'
        );
      }

      if (node.kind === 'planet') {
        const moons = satNodes.filter(s => s.parent === node.uid);
        addLinkList(
          'Related projects and labs',
          moons.map(m => ({ uid: m.uid, text: m.title, sub: m.subject, badge: m.kind === 'lab' ? 'Lab' : 'Moon' })),
          'planets'
        );
      }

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
          text: peer.kind === 'star' ? starTitleText(peer) : peer.title,
          sub: r.label,
          badge: r.dir === 'in' ? '←' : '→',
        });
      }
      addLinkList('Follow the connection', peerItems, 'outgoing');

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
    inspector.classList.toggle('has-more-above', scrollable && detail.scrollTop > 6);
    inspector.classList.toggle('has-more-below', scrollable && !atBottom);
  }

  if (detail) {
    detail.addEventListener('scroll', syncInspectorScrollFade, { passive: true });
    if (typeof ResizeObserver === 'function') {
      new ResizeObserver(syncInspectorScrollFade).observe(detail);
    }
  }
  q('.map-key')?.addEventListener('toggle', syncInspectorScrollFade);

  function selectNode(uid, opts = {}) {
    const resolved = resolveUid(uid) || planetNodes[0].uid;
    const node = byId.get(resolved);
    if (!node) return;

    // A direct visit to a core star and a click on its filter follow the same path.
    if (node.kind === 'star' && opts.fly) {
      pauseStoryTour();
      const startsHere = story => story?.steps?.[0]?.id === node.uid;
      if (!startsHere(getActiveStoryline())) {
        activeStorylineId = storylines.find(startsHere)?.id || null;
        renderStoryBar();
      }
    }
    if ((node.kind === 'star' && opts.fly && activeLens !== 'all') || !matchesLens(node)) {
      setLens('all');
      renderStoryBar();
    }
    const route = getActiveStoryline();
    if (route && !route.steps.some(step => resolveUid(step.id) === resolved)) {
      activeStorylineId = null;
      renderStoryBar();
    }
    selectedUid = resolved;
    if (!opts.fly) followUid = null;
    if (menu) menu.value = resolved;

    if (opts.updateHash) {
      const hashVal = node.kind === 'star' && activeStorylineId === 'story-local-models'
        ? '#sky-local-models' : node.kind === 'note' ? '#sky-' + node.noteNum : '#sky-' + node.uid;
      history.replaceState(null, '', hashVal);
    }

    if (node.kind === 'planet' && opts.syncWork !== false) {
      syncWorkBelow(node.key);
    }

    renderInspector(resolved);
    syncStoryStepActive();

    if (opts.fly) {
      flyToNode(node, opts.zoom ?? null);
    } else {
      paint();
    }
  }

  function setLens(lens) {
    activeLens = universe.clusters?.[lens] ? lens : 'all';
    for (const btn of lensBtns) {
      btn.setAttribute('aria-pressed', String(btn.dataset.lens === activeLens));
    }
    syncInspectorScrollFade();
  }

  function applyLens(lens) {
    dismissBadge();
    pauseStoryTour();
    setLens(lens);
    // A field starts on its star. Research is a subset with a concrete project.
    const focus = activeLens === 'all' ? sunNode
      : starNodes.find(st => st.cluster === activeLens) ||
        planetNodes.find(p => p.cluster === activeLens) || planetNodes.find(matchesLens);
    if (focus) {
      const path = focus.kind === 'star' && storylines.find(st => st.steps?.[0]?.id === focus.uid);
      activeStorylineId = path?.id || null;
      renderStoryBar();
      selectNode(focus.uid, { updateHash: true, fly: false });
    }
    fitMap();
    const cfg = universe.clusters?.[activeLens];
    if (cfg) {
      followUid = null;
      cam.targetYaw = cfg.yaw;
      cam.targetPitch = clamp(cfg.pitch, MIN_PITCH, MAX_PITCH);
      if (reduced.matches) snapCamera();
    }
    paint();
    schedule();
  }

  // Fixed positioning takes the entire map out of the document flow.
  // Keep the trigger's on-screen position even if the selection changes height.
  let theaterReturnTop = null;
  // Remember only the siblings this overlay disabled, leaving other inert regions alone.
  const theaterBackground = new Set();
  function toggleTheater(force) {
    const next = typeof force === 'boolean' ? force : !observatory.classList.contains('is-theater');
    if (next === observatory.classList.contains('is-theater')) return;
    if (next && theaterBtn) theaterReturnTop = theaterBtn.getBoundingClientRect().top;
    observatory.classList.toggle('is-theater', next);
    if (next) {
      observatory.scrollTop = 0;
      for (let pane = observatory; pane && pane !== document.body; pane = pane.parentElement) {
        for (const sibling of pane.parentElement.children) {
          if (sibling !== pane && sibling instanceof HTMLElement && !sibling.inert) {
            sibling.inert = true;
            theaterBackground.add(sibling);
          }
        }
      }
      theaterBtn?.focus({ preventScroll: true });
    } else {
      for (const sibling of theaterBackground) sibling.inert = false;
      theaterBackground.clear();
    }
    if (theaterBtn) {
      theaterBtn.setAttribute('aria-pressed', String(next));
      theaterBtn.textContent = next ? 'Exit full view' : 'Full view';
    }
    resize();
    if (!next && theaterBtn && theaterReturnTop !== null) {
      const rect = theaterBtn.getBoundingClientRect();
      const top = clamp(theaterReturnTop, 8, Math.max(8, window.innerHeight - rect.height - 8));
      // Settle the anchor synchronously. A project link may scroll to its demo next.
      window.scrollBy({top: rect.top - top, behavior: 'instant'});
      theaterReturnTop = null;
    }
  }

  // Hit-testing in projected 2D screen coordinates (front-most bodies win).
  function canvasPoint(e) {
    const r = canvas.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }

  function hitTest(pt) {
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
      const pad = body.kind === 'planet'
        ? Math.max(body.r + 7, 17)
        : body.kind === 'star'
          ? Math.max(body.r + 7, 15)
          : body.kind === 'sun'
            ? Math.max(body.r + 5, 13)
            : body.kind === 'note'
              ? Math.max(body.r + 5, cam.zoom > 1.3 ? 11 : 8)
              : Math.max(body.r + 6, 13);
      if (d <= pad) {
        const prio = body.kind === 'star' ? 0.82 : body.kind === 'planet' ? 0.85 : body.kind === 'note' ? 1.15 : 0.95;
        const score = (d / pad) * prio + (body.zCam + 2) * 0.08;
        if (score < bestScore) {
          bestScore = score;
          best = body;
        }
      }
    }
    return best;
  }

  function placeHint(pt) {
    if (!hint || hint.hidden) return;
    const pad = 8;
    const hw = hint.offsetWidth || 0;
    const hh = hint.offsetHeight || 0;
    const left = clamp(pt.x - hw * 0.5, pad, Math.max(pad, width - hw - pad));
    const preferAbove = pt.y >= hh + 24;
    const rawTop = preferAbove ? pt.y - hh - 18 : pt.y + 18;
    const top = clamp(rawTop, pad, Math.max(pad, height - hh - pad));
    hint.style.left = Math.round(left) + 'px';
    hint.style.top = Math.round(top) + 'px';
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
    if (hoverUid === body.uid) {
      placeHint(pt);
      return;
    }
    hoverUid = body.uid;
    canvas.style.cursor = 'pointer';

    if (hint) {
      if (body.uid === 'comet') {
        const num = cometTargetNum();
        hint.textContent = 'Comet shortcut → ' + num + ' · ' + notes[num - 1].title;
      } else if (body.kind === 'note') {
        hint.textContent = String(body.noteNum).padStart(2, '0') + ' · ' + body.title;
      } else if (body.kind === 'star') {
        hint.textContent = starTitleText(body) + (body.subject ? ' · ' + body.subject : '');
      } else {
        hint.textContent = body.title + (body.subject ? ' · ' + body.subject : '');
      }
      hint.hidden = false;
      placeHint(pt);
    }
    schedule();
    paint();
  }

  function activateHit(body) {
    if (!body) return;
    dismissBadge();
    pauseStoryTour();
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
    pauseStoryTour();

    const nowTs = performance.now();
    const dt = Math.max(0.008, (nowTs - lastMoveTs) / 1000);
    lastMoveTs = nowTs;

    if (nowG.d && prevGesture.d) {
      cam.velYaw = cam.velPitch = 0;
      setZoom(cam.targetZoom * (nowG.d / prevGesture.d), prevGesture.x, prevGesture.y, true);
      const [px, py] = clampPanValues(cam.targetPanX + dx, cam.targetPanY + dy, cam.targetZoom);
      cam.targetPanX = px;
      cam.targetPanY = py;
      cam.panX = px;
      cam.panY = py;
    } else if (dragShift || e.shiftKey) {
      const [px, py] = clampPanValues(cam.targetPanX + dx, cam.targetPanY + dy, cam.targetZoom);
      cam.targetPanX = px;
      cam.targetPanY = py;
      cam.panX = px;
      cam.panY = py;
    } else {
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
    pauseStoryTour();
    if (body && body.uid !== 'comet') {
      selectNode(body.uid, { updateHash: true, fly: true, zoom: cam.targetZoom < 1.65 ? 1.85 : 1 });
    } else if (cam.targetZoom > 1.1) {
      fitMap();
    } else {
      setZoom(1.65, pt.x, pt.y);
    }
  });

  // Consume vertical wheel movement only while the canvas can zoom in that direction.
  canvas.addEventListener('wheel', e => {
    if (e.ctrlKey || e.metaKey) return;
    if (!e.cancelable || !e.deltaY || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    const scale = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? Math.max(120, height * 0.5) : 1;
    const step = clamp(e.deltaY * scale, -360, 360);
    const zoom = clamp(cam.targetZoom * Math.exp(-step * 0.0020), MIN_ZOOM, MAX_ZOOM);
    if (zoom === cam.targetZoom) return;
    e.preventDefault();
    dismissBadge();
    pauseStoryTour();
    followUid = null;
    const pt = canvasPoint(e);
    setZoom(zoom, pt.x, pt.y);
  }, { passive: false });

  // Keyboard navigation on focused canvas.
  canvas.addEventListener('keydown', e => {
    if (e.ctrlKey || e.altKey || e.metaKey) return;
    switch (e.key) {
      case 'Enter':
        e.preventDefault();
        showSelection();
        return;
      case '+':
      case '=':
        setZoom(cam.targetZoom * 1.35);
        break;
      case '-':
        setZoom(cam.targetZoom / 1.35);
        break;
      case '0':
        fitMap();
        break;
      case 'r':
      case 'R':
        reset3DView();
        break;
      case ' ':
        if (e.repeat) { e.preventDefault(); return; }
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
    dismissBadge();
    pauseStoryTour();
    if (reduced.matches) snapCamera();
    paint();
    schedule();
  });

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && hoverUid !== null) {
      clearHover();
      paint();
      return;
    }
    if (e.key === 'Escape' && observatory.classList.contains('is-theater')) {
      toggleTheater(false);
      theaterBtn?.focus({ preventScroll: true });
    }
  });

  // Wire UI toolbar & lens buttons.
  if (menu) {
    menu.addEventListener('change', () => {
      pauseStoryTour();
      selectNode(menu.value, { updateHash: true, fly: true });
    });
  }
  if (playBtn) playBtn.addEventListener('click', () => setPaused(!paused));
  if (coreModeBtn) {
    if (!starNodes.length) {
      coreModeBtn.hidden = true;
    } else {
      coreModeBtn.addEventListener('click', () => {
        dismissBadge();
        setCoreMode(coreMode === 'trinary' ? 'figure8' : 'trinary');
      });
    }
  }
  if (outBtn) outBtn.addEventListener('click', () => { dismissBadge(); pauseStoryTour(); setZoom(cam.targetZoom / 1.38); });
  if (inBtn) inBtn.addEventListener('click', () => { dismissBadge(); pauseStoryTour(); setZoom(cam.targetZoom * 1.38); });
  if (fitBtn) fitBtn.addEventListener('click', () => { dismissBadge(); fitMap(); });
  if (tiltBtn) tiltBtn.addEventListener('click', () => { dismissBadge(); reset3DView(); });
  if (theaterBtn) theaterBtn.addEventListener('click', () => toggleTheater());
  for (const btn of lensBtns) {
    btn.addEventListener('click', () => applyLens(btn.dataset.lens));
  }

  // Hash routing (#sky, #sky-<1..51>, #sky-<key|slug|star-*|sun>) + sync with Selected work below.
  function syncFromHash(scrollIfSky = true) {
    const hash = location.hash;
    const match = hash.match(/^#(?:sky(?:-([\w-]+))?|universe)$/);
    if (match) {
      const token = match[1];
      if (token === 'local-models') {
        tourTo(storylines.find(path => path.id === 'story-local-models'), true);
      } else if (token) {
        const targetUid = resolveUid(token);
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
    if (clean) {
      const uid = resolveUid(clean);
      if (uid && byId.get(uid)?.kind === 'planet') {
        selectNode(uid, { updateHash: false, fly: false, syncWork: false });
      }
    }
  }

  window.addEventListener('hashchange', () => syncFromHash(true));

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
    if (hoverUid !== null) clearHover();
    const wasDefaultPitch = Math.abs(cam.targetPitch - getDefaultPitch()) < 0.01;
    width = Math.max(1, rect.width);
    height = Math.max(1, rect.height);
    if (!hasInteracted && wasDefaultPitch) {
      const nextPitch = getDefaultPitch();
      cam.pitch = nextPitch;
      cam.targetPitch = nextPitch;
    }
    if (badge3d) {
      badge3d.textContent = matchMedia('(pointer: coarse)').matches
        ? 'Swipe across to turn · Pinch to zoom'
        : width < 460 ? 'Scroll to zoom · Drag to turn'
        : 'Scroll inside map to zoom · Drag to tilt 3D';
    }
    const inspectorHint = inspector?.querySelector('header small');
    if (inspectorHint) {
      inspectorHint.textContent = width < 460
        ? 'Tap any star, planet, or note'
        : 'Click any star, planet, or note';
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

  reduced.addEventListener('change', e => {
    if (storyAutoBtn) storyAutoBtn.disabled = e.matches;
    if (e.matches) {
      setPaused(true);
      pauseStoryTour();
    }
  });
  document.addEventListener('visibilitychange', schedule);
  function refreshPaperTokens() {
    readPaperTokens();
    if (storyPillsEl) {
      const btns = [...storyPillsEl.querySelectorAll('button')];
      storylines.forEach((st, idx) => {
        if (btns[idx] && st.color) btns[idx].style.setProperty('--story-color', st.color);
      });
    }
    const activeStory = storylines.find(st => st.id === activeStorylineId);
    if (storyBar && activeStory?.color) storyBar.style.setProperty('--story-color', activeStory.color);
    marks.clear();
    paint();
  }
  window.addEventListener('sunlit:paperchange', refreshPaperTokens);
  if (typeof MutationObserver === 'function') {
    new MutationObserver(refreshPaperTokens).observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-paper'],
    });
  }
  new IntersectionObserver(entries => {
    seen = entries[entries.length - 1].isIntersecting;
    schedule();
  }).observe(canvas);
  new ResizeObserver(resize).observe(screen);

  // Deterministic inspection hook for automated zero-overlap & kinematics verification.
  window.__skyDebug = {
    setTime(tVal) {
      time = Number(tVal) || 0;
      paint();
      return window.__skyDebug.getSnapshot();
    },
    setCoreMode(mode) {
      setCoreMode(mode);
      return window.__skyDebug.getSnapshot();
    },
    selectStoryline(idOrNull) {
      selectStoryline(idOrNull, { userTriggered: false });
      return window.__skyDebug.getSnapshot();
    },
    stepStoryline(delta) {
      stepStoryline(Number(delta) || 1);
      return window.__skyDebug.getSnapshot();
    },
    getSnapshot() {
      return {
        width,
        height,
        zoom: cam.zoom,
        targetZoom: cam.targetZoom,
        coreMode,
        activeStorylineId,
        selectedUid,
        storyCaption: storyCaptionEl ? storyCaptionEl.textContent : '',
        autoTour,
        lodLabel: lodPill ? lodPill.textContent : getLodLabel(cam.zoom),
        sun: {
          x: sunNode.x,
          y: sunNode.y,
          r: sunNode.r,
        },
        stars: starNodes.map(s => ({
          uid: s.uid,
          symbol: s.symbol,
          wx: s.wx,
          wy: s.wy,
          wz: s.wz,
          x: s.x,
          y: s.y,
          r: s.r,
        })),
        planets: planetNodes.map(p => ({
          uid: p.uid,
          x: p.x,
          y: p.y,
          r: p.r,
        })),
        satellites: satNodes.map(s => ({
          uid: s.uid,
          kind: s.kind,
          x: s.x,
          y: s.y,
          r: s.r,
        })),
        labels: labelsAt.map(l => ({
          uid: l.uid,
          l: l.x - l.half,
          t: l.y - l.high,
          r: l.x + l.half,
          b: l.y + l.high,
        })),
        storyBadges: storyBadgesSnapshot.map(b => ({
          step: b.step,
          uid: b.uid,
          x: b.x,
          y: b.y,
          r: b.r,
        })),
        storyHops: lastStoryGeom
          ? lastStoryGeom.hops.map(h => h.pts.map(p => [p.x, p.y]))
          : [],
        leaders: lastPlacedLeaders.map(l => ({ ...l })),
      };
    },
  };

  // Boot inline observatory cleanly (replaces static orbit.svg fallback).
  system.classList.add('charted');
  if (storyBar && storylines.length) storyBar.hidden = false;
  screen.hidden = false;
  if (controls) controls.hidden = false;

  const initialWork = workLinks.find(a => a.hasAttribute('aria-current'))?.dataset.pick;
  if (initialWork && byId.has(initialWork)) selectedUid = initialWork;

  document.fonts?.ready?.then(paint);
  resize();
  syncZoomControls();
  selectNode(selectedUid, { updateHash: false, fly: false, syncWork: false });
  syncFromHash(false);
  // The project and chapter targets sit inside a hidden fallback list.
  if (location.hash.startsWith('#sky-') && resolveUid(location.hash.slice(5))) {
    observatory.scrollIntoView({ block: 'start', behavior: 'instant' });
  }
  setPaused(paused);
})();
