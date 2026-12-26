// Both three-star tracks are solutions of the point-mass equations.
// The projects, moons and type sizes are a reading aid, not part of this system.
var ProjectSkyDynamics = (() => {
  'use strict';
  const TAU = 2 * Math.PI;
  const INNER = 0.104, OUTER = 0.45, YEAR = 4.8;
  const G = Math.pow(TAU / YEAR, 2) * INNER ** 3 / 0.70;
  const EIGHT_YEAR = 6.32591398;
  // Each state stores x, y, z, vx, vy, vz for the three stars in that order.
  function kick(b, masses, h) {
    for (let i = 0; i < 12; i += 6) {
      for (let j = i + 6; j < 18; j += 6) {
        const dx = b[j] - b[i], dy = b[j + 1] - b[i + 1], dz = b[j + 2] - b[i + 2];
        const r2 = dx * dx + dy * dy + dz * dz;
        const f = h / (r2 * Math.sqrt(r2));
        const a = masses[j / 6] * f, c = masses[i / 6] * f;
        b[i + 3] += dx * a;
        b[i + 4] += dy * a;
        b[i + 5] += dz * a;
        b[j + 3] -= dx * c;
        b[j + 4] -= dy * c;
        b[j + 5] -= dz * c;
      }
    }
  }

  // Fourth-order symmetric composition of kick / drift / kick steps.
  // Fixed integration intervals keep the orbit independent of display FPS.
  const W = 1 / (2 - Math.cbrt(2)), V = 1 - 2 * W;
  function drift(b, h) {
    for (let i = 0; i < 18; i += 6) {
      b[i] += b[i + 3] * h;
      b[i + 1] += b[i + 4] * h;
      b[i + 2] += b[i + 5] * h;
    }
  }
  function step(b, masses, g, h) {
    kick(b, masses, g * h * W / 2);
    drift(b, W * h);
    kick(b, masses, g * h * (W + V) / 2);
    drift(b, V * h);
    kick(b, masses, g * h * (W + V) / 2);
    drift(b, W * h);
    kick(b, masses, g * h * W / 2);
  }

  // Relative position and velocity on an inclined osculating ellipse.
  function ellipse(a, e, E, tilt, node, mu) {
    const q = Math.sqrt(1 - e * e);
    const rate = Math.sqrt(mu / (a * a * a)) / (1 - e * Math.cos(E));
    const orient = (x, z) => [
      x * Math.cos(node) + z * Math.cos(tilt) * Math.sin(node),
      -z * Math.sin(tilt),
      z * Math.cos(tilt) * Math.cos(node) - x * Math.sin(node),
    ];
    return [
      ...orient(a * (Math.cos(E) - e), a * q * Math.sin(E)),
      ...orient(-rate * a * Math.sin(E), rate * a * q * Math.cos(E)),
    ];
  }
  function triple(m) {
    const innerMass = m[0] + m[1], total = innerMass + m[2];
    const inner = ellipse(INNER, .14, 1.9, -.44, .40, G * innerMass);
    const outer = ellipse(OUTER, .067, 1.7, -.17, .84, G * total);
    const b = new Float64Array(18);
    for (let i = 0; i < 6; ++i) {
      const center = -outer[i] * m[2] / total;
      b[i] = center - inner[i] * m[1] / innerMass;
      b[6 + i] = center + inner[i] * m[0] / innerMass;
      b[12 + i] = outer[i] * innerMass / total;
    }
    return b;
  }

  // Simó initial data, G = m1 = m2 = m3 = 1.
  // https://people.ucsc.edu/~rmont/Nbdy/NbdyB.html
  function eight() {
    const x = -.97000436, z = .24308753, vx = .93240737, vz = .86473146;
    return new Float64Array([
       x, 0,  z, -vx / 2, 0, -vz / 2,
      -x, 0, -z, -vx / 2, 0, -vz / 2,
       0, 0,  0,  vx, 0, vz,
    ]);
  }

  // Cache one outer revolution for the ink paths. Only integrate newly
  // elapsed steps. Interpolation gives positions at arbitrary frame times.
  function track(initial, masses, g, dt, period = 0) {
    const slots = period || 4096;
    const frames = new Float64Array(slots * 18);
    const b = initial.slice();
    let newest = 0;
    const store = i => frames.set(b, (i & (slots - 1)) * 18);
    function reset() {
      newest = 0;
      b.set(initial);
      store(0);
      if (!period) {
        for (let i = 1; i < slots; ++i) {
          step(b, masses, g, -dt);
          store(-i);
        }
        b.set(initial);
      }
    }
    reset();
    if (period) {
      for (let i = 1; i < slots; ++i) {
        step(b, masses, g, dt);
        store(i);
      }
    }
    return function sample(t, out) {
      const at = t / dt;
      const n = Math.floor(at);
      if (!period) {
        if (n <= newest - slots) reset();
        while (newest <= n) {
          step(b, masses, g, dt);
          store(++newest);
        }
      }
      const a = (n & (slots - 1)) * 18, z = ((n + 1) & (slots - 1)) * 18;
      const w = at - n;
      for (let i = 0; i < 18; ++i) out[i] = frames[a + i] * (1 - w) + frames[z + i] * w;
      return out;
    };
  }
  function create(weights) {
    const masses = weights.length === 3 ? weights.slice() : [.36, .34, .30];
    const pair = masses[0] + masses[1];
    const year = TAU * Math.sqrt(OUTER ** 3 / (G * (pair + masses[2])));
    const buf = new Float64Array(18);
    let regular, dance;
    function sample(t, mode, out = new Float64Array(18)) {
      if (mode === 'figure8') {
        if (!dance) dance = track(eight(), [1, 1, 1], 1, EIGHT_YEAR / 4096, 4096);
        return dance(t, out);
      }
      if (!regular) regular = track(triple(masses), masses, G, YEAR / 384);
      return regular(t, out);
    }
    function frame(t, mode, scale) {
      const f8 = mode === 'figure8';
      const b = sample(t + (f8 ? .36 : 0), mode, buf);
      const positions = [];
      for (let i = 0; i < 18; i += 6) {
        const x = b[i], z = b[i + 2];
        // Rotate the plane of the eight, preserving distances in world space.
        const k = scale * (f8 ? .273 : 1);
        positions.push({
          wx: x * k,
          wy: (f8 ? z * Math.sin(.42) : b[i + 1]) * k,
          wz: (f8 ? z * Math.cos(.42) : z) * k,
        });
      }
      const center = key => f8 ? 0 : (positions[0][key] * masses[0] + positions[1][key] * masses[1]) / pair;
      return {positions, cIn: {wx: center('wx'), wy: center('wy'), wz: center('wz')}};
    }
    return {frame, sample, innerPeriod: YEAR, outerPeriod: year, eightPeriod: EIGHT_YEAR, gravity: G};
  }
  return {create};
})();
if (typeof module === 'object' && module.exports) module.exports = ProjectSkyDynamics;
