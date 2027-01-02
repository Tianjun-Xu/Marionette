/* rig.js: hand skeleton, posing, CPU skinning and the glove's tendon routes.
   Shared by the page (scene.js) and by the offline checks. Units: cm, radians.
   Page frame: +z toward the fingertips, +y out of the back of the hand, +x toward the thumb (right hand). */
(function (G) {
  'use strict';
  const H = G.HAND_MODEL;

  /* ---------- 4×4 matrices, column-major like three.js ---------- */
  const M4 = {
    id() { return [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]; },
    mul(a, b) {
      const o = new Array(16);
      for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
        o[c*4+r] = a[r]*b[c*4] + a[4+r]*b[c*4+1] + a[8+r]*b[c*4+2] + a[12+r]*b[c*4+3];
      }
      return o;
    },
    inv(m) { // rigid transforms only: transpose the rotation, rotate the translation back
      const o = [m[0],m[4],m[8],0, m[1],m[5],m[9],0, m[2],m[6],m[10],0, 0,0,0,1];
      o[12] = -(o[0]*m[12] + o[4]*m[13] + o[8]*m[14]);
      o[13] = -(o[1]*m[12] + o[5]*m[13] + o[9]*m[14]);
      o[14] = -(o[2]*m[12] + o[6]*m[13] + o[10]*m[14]);
      return o;
    },
    rx(t) { const c = Math.cos(t), s = Math.sin(t); return [1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]; },
    ry(t) { const c = Math.cos(t), s = Math.sin(t); return [c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]; },
    rz(t) { const c = Math.cos(t), s = Math.sin(t); return [c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1]; },
    pt(m, p) { return [m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12], m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13], m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]]; },
    dir(m, d) { return [m[0]*d[0]+m[4]*d[1]+m[8]*d[2], m[1]*d[0]+m[5]*d[1]+m[9]*d[2], m[2]*d[0]+m[6]*d[1]+m[10]*d[2]]; }
  };
  const V = {
    sub: (a, b) => [a[0]-b[0], a[1]-b[1], a[2]-b[2]],
    add: (a, b) => [a[0]+b[0], a[1]+b[1], a[2]+b[2]],
    sc: (a, s) => [a[0]*s, a[1]*s, a[2]*s],
    dot: (a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2],
    cross: (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]],
    len: a => Math.hypot(a[0], a[1], a[2]),
    norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0]/l, a[1]/l, a[2]/l]; },
    lerp: (a, b, t) => [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t],
    dist: (a, b) => Math.hypot(a[0]-b[0], a[1]-b[1], a[2]-b[2])
  };

  /* ---------- skeleton: the WebXR joints, given a parent chain ---------- */
  const names = H.bones.map(b => b.n), B = {};
  names.forEach((n, i) => B[n] = i);
  const FN = ['index', 'middle', 'ring', 'pinky'];
  const parent = names.map(n => {
    if (n === 'forearm') return -1;
    if (n === 'wrist') return B.forearm;
    const m = n.match(/^(thumb|index-finger|middle-finger|ring-finger|pinky-finger)-(.*)$/);
    const chain = m[1] === 'thumb' ? ['metacarpal','phalanx-proximal','phalanx-distal','tip'] : ['metacarpal','phalanx-proximal','phalanx-intermediate','phalanx-distal','tip'];
    const k = chain.indexOf(m[2]);
    return k === 0 ? B.wrist : B[m[1] + '-' + chain[k-1]];
  });
  const restW = H.bones.map(b => b.m.slice());
  const restInv = restW.map(M4.inv);
  const restL = restW.map((m, i) => parent[i] < 0 ? m : M4.mul(restInv[parent[i]], m));
  const order = []; (function walk() { const seen = new Set(); while (order.length < names.length) names.forEach((n, i) => { if (!seen.has(i) && (parent[i] < 0 || seen.has(parent[i]))) { seen.add(i); order.push(i); } }); })();
  const fb = (f, part) => B[FN[f] + '-finger-' + part];
  const seg = (f) => ['metacarpal','phalanx-proximal','phalanx-intermediate','phalanx-distal','tip'].map(p => fb(f, p));
  const jointPos = i => [restW[i][12], restW[i][13], restW[i][14]];
  const LEN = FN.map((_, f) => { const s = seg(f); return [1,2,3].map(k => V.dist(jointPos(s[k]), jointPos(s[k+1]))); }); // L1, L2, L3 in cm

  /* ---------- poses ---------- */
  const D = Math.PI / 180;
  // Splay direction per finger (+ = toward the thumb) and how much each finger takes of the splay value
  const SPLAY = [1.0, 0.15, -0.55, -1.1];
  function defaultPose() {
    return { fingers: FN.map(() => ({ mcp: 10*D, pip: 12*D, dip: 8*D, abd: 0 })), splay: 0, wristF: 0, wristD: 0,
             thumb: { opp: 0.15, mcp: 10*D, ip: 10*D }, cup: 0 };
  }
  // Grip 0..1 morphs from the relaxed hand to a power-grasp posture; preset blends set other targets.
  // Each preset was searched so the hand mesh doesn't pass through itself (thumb clear of the index, fingertips clear of
  // the palm); in the full fist the fingers still press side to side, as real fingers do.
  const PRESET = {
    open:   { f: [[0,4,2],[0,4,2],[0,4,2],[0,4,2]], splay: 0, th: [0.05, 0, 0], cup: 0, wf: 0, wd: 0 },
    relaxed:{ f: [[18,22,12],[20,28,15],[24,32,18],[28,36,20]], splay: 2, th: [0.2, 12, 10], cup: 0.2, wf: -10, wd: 0 },
    power:  { f: [[50,72,40],[52,76,42],[54,78,44],[56,80,46]], splay: -3, th: [0.6, 20, 30], cup: 0.7, wf: -15, wd: 0 },
    hook:   { f: [[12,95,60],[12,98,62],[14,98,62],[16,95,60]], splay: -4, th: [0.1, 5, 5], cup: 0.3, wf: 0, wd: 0 },
    pinch:  { f: [[48,55,30],[30,40,25],[35,50,30],[40,55,35]], splay: 0, th: [0.6, 20, 20], cup: 0.4, wf: -15, wd: 0 },
    fist:   { f: [[72,85,55],[75,87,58],[75,87,60],[75,85,60]], splay: -3, th: [0.6, 20, 50], cup: 1, wf: 0, wd: 0 },
    splay:  { f: [[0,5,3],[0,5,3],[0,5,3],[0,5,3]], splay: 22, th: [0.0, 0, 0], cup: 0, wf: 0, wd: 0 },
    hyper:  { f: [[-20,0,0],[-22,0,0],[-22,0,0],[-25,0,0]], splay: 4, th: [0.0, -5, -5], cup: 0, wf: 0, wd: 0 }
  };
  function presetPose(name) {
    const p = PRESET[name], o = defaultPose();
    o.fingers = p.f.map(a => ({ mcp: a[0]*D, pip: a[1]*D, dip: a[2]*D, abd: 0 }));
    o.splay = p.splay*D; o.thumb = { opp: p.th[0], mcp: p.th[1]*D, ip: p.th[2]*D }; o.cup = p.cup; o.wristF = p.wf*D; o.wristD = p.wd*D;
    return o;
  }
  function blendPose(a, b, t) {
    const L = (x, y) => x + (y - x)*t, o = defaultPose();
    o.fingers = a.fingers.map((f, i) => ({ mcp: L(f.mcp, b.fingers[i].mcp), pip: L(f.pip, b.fingers[i].pip), dip: L(f.dip, b.fingers[i].dip), abd: L(f.abd, b.fingers[i].abd) }));
    o.splay = L(a.splay, b.splay); o.cup = L(a.cup, b.cup); o.wristF = L(a.wristF, b.wristF); o.wristD = L(a.wristD, b.wristD);
    o.thumb = { opp: L(a.thumb.opp, b.thumb.opp), mcp: L(a.thumb.mcp, b.thumb.mcp), ip: L(a.thumb.ip, b.thumb.ip) };
    return o;
  }

  // Joint rotations in each bone's own frame: local +Z points back to the wrist, +Y out of the back,
  // so flexion is a negative turn about local X and splay a turn about local Y.
  function localRot(i, P) {
    const n = names[i];
    if (n === 'wrist') return M4.mul(M4.ry(P.wristD), M4.rx(-P.wristF));
    for (let f = 0; f < 4; f++) {
      const s = seg(f), F = P.fingers[f];
      if (i === s[0]) return M4.rx(-(f === 2 ? 0.05 : f === 3 ? 0.16 : 0) * P.cup); // ring and little metacarpals cup in a fist
      if (i === s[1]) return M4.mul(M4.ry(SPLAY[f]*P.splay + F.abd), M4.rx(-F.mcp));
      if (i === s[2]) return M4.rx(-F.pip);
      if (i === s[3]) return M4.rx(-F.dip);
    }
    const T = P.thumb;
    if (n === 'thumb-metacarpal') return M4.mul(M4.rz(0.55*T.opp), M4.mul(M4.ry(-0.30*T.opp), M4.rx(-0.55*T.opp)));
    if (n === 'thumb-phalanx-proximal') return M4.rx(-T.mcp);
    if (n === 'thumb-phalanx-distal') return M4.rx(-T.ip);
    return null;
  }
  function solve(P) {
    const W = new Array(names.length);
    order.forEach(i => {
      const r = localRot(i, P), L = r ? M4.mul(restL[i], r) : restL[i];
      W[i] = parent[i] < 0 ? L : M4.mul(W[parent[i]], L);
    });
    return W;
  }

  /* ---------- skinning ---------- */
  const NV = H.pos.length / 3;
  function skin(W, out, outN) {
    const S = W.map((m, i) => M4.mul(m, restInv[i]));
    const P = H.pos, N = H.nor, J = H.si, Wt = H.sw;
    for (let v = 0; v < NV; v++) {
      let x = 0, y = 0, z = 0, nx = 0, ny = 0, nz = 0;
      const px = P[3*v], py = P[3*v+1], pz = P[3*v+2], qx = N[3*v], qy = N[3*v+1], qz = N[3*v+2];
      for (let k = 0; k < 4; k++) {
        const w = Wt[4*v+k]; if (!w) continue;
        const m = S[J[4*v+k]];
        x += w*(m[0]*px + m[4]*py + m[8]*pz + m[12]); y += w*(m[1]*px + m[5]*py + m[9]*pz + m[13]); z += w*(m[2]*px + m[6]*py + m[10]*pz + m[14]);
        nx += w*(m[0]*qx + m[4]*qy + m[8]*qz); ny += w*(m[1]*qx + m[5]*qy + m[9]*qz); nz += w*(m[2]*qx + m[6]*qy + m[10]*qz);
      }
      out[3*v] = x; out[3*v+1] = y; out[3*v+2] = z;
      if (outN) { const l = Math.hypot(nx, ny, nz) || 1; outN[3*v] = nx/l; outN[3*v+1] = ny/l; outN[3*v+2] = nz/l; }
    }
  }

  /* ---------- finger cross-sections, measured from the mesh in each bone's frame ---------- */
  // section(bone, s): half-width (x), dorsal (+y) and palmar (−y) extents at distance s cm along the bone (toward the tip).
  const secCache = {};
  function section(bi, s) {
    const key = bi + ':' + s.toFixed(2); if (secCache[key]) return secCache[key];
    const inv = restInv[bi], P = H.pos; let ax = 0, dy = -1e9, py = 1e9, cx = 0, n = 0;
    const pts = [];
    for (let v = 0; v < NV; v++) {
      let w = 0; for (let k = 0; k < 4; k++) if (H.si[4*v+k] === bi) w = H.sw[4*v+k];
      if (w < 0.35) continue;
      const q = M4.pt(inv, [P[3*v], P[3*v+1], P[3*v+2]]);
      if (Math.abs(-q[2] - s) > 0.32) continue;
      pts.push(q);
    }
    pts.forEach(q => { cx += q[0]; n++; });
    cx = n ? cx/n : 0;
    pts.forEach(q => { ax = Math.max(ax, Math.abs(q[0]-cx)); dy = Math.max(dy, q[1]); py = Math.min(py, q[1]); });
    const r = n ? { cx, hw: ax, top: dy, bot: py, n } : { cx: 0, hw: 0.8, top: 0.7, bot: -0.7, n: 0 };
    secCache[key] = r; return r;
  }
  // Convex hull of 2D points, with a ray-cast radius from its centroid and an offset contour (resampled by direction)
  function hull2D(pts) {
    pts.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0])*(b[1] - o[1]) - (a[1] - o[1])*(b[0] - o[0]), lo = [], up = [];
    for (const p of pts) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (let i = pts.length - 1; i >= 0; i--) { const p = pts[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    const hull = lo.slice(0, -1).concat(up.slice(0, -1));
    let A = 0, cx = 0, cy = 0;
    for (let i = 0; i < hull.length; i++) { const a = hull[i], b = hull[(i + 1) % hull.length], c = a[0]*b[1] - b[0]*a[1]; A += c; cx += (a[0] + b[0])*c; cy += (a[1] + b[1])*c; }
    cx /= 3*A; cy /= 3*A;
    // radius along any direction from the centroid
    function ray(dx, dy) {
      let best = 0, bn = [dx, dy];
      for (let i = 0; i < hull.length; i++) {
        const a = hull[i], b = hull[(i + 1) % hull.length], ex = b[0] - a[0], ey = b[1] - a[1], den = dx*ey - dy*ex;
        if (Math.abs(den) < 1e-12) continue;
        const t = ((a[0] - cx)*ey - (a[1] - cy)*ex)/den, u = ((a[0] - cx)*dy - (a[1] - cy)*dx)/den;
        if (t > 0 && u >= -1e-9 && u <= 1 + 1e-9) { if (t > best) { best = t; const l = Math.hypot(ex, ey); bn = [ey/l, -ex/l]; } }
      }
      if (bn[0]*dx + bn[1]*dy < 0) bn = [-bn[0], -bn[1]];
      return { r: best, n: bn };
    }
    // contour resampled by direction, offset outward along the hull normal (smoothed so corners round off)
    function contour(off, n) {
      n = n || 64; const o = [];
      for (let i = 0; i < n; i++) { const a = i/n*2*Math.PI, dx = Math.sin(a), dy = -Math.cos(a), h = ray(dx, dy); o.push({ p: [cx + h.r*dx, cy + h.r*dy], n: h.n }); }
      const sm = o.map((q, i) => { const a = o[(i + n - 1) % n].n, b = o[(i + 1) % n].n, x = a[0] + 2*q.n[0] + b[0], y = a[1] + 2*q.n[1] + b[1], l = Math.hypot(x, y); return [x/l, y/l]; });
      return o.map((q, i) => [q.p[0] + sm[i][0]*off, q.p[1] + sm[i][1]*off]);
    }
    return { cx, cy, hull, ray, contour };
  }
  // Conformal cross-section: the convex hull of the finger's own skin within ±hw of station s, in the bone's rest frame.
  // It is what a ring, band or strap actually rests on (it bridges creases, never cuts into the skin).
  const hullCache = {};
  function hullSec(bi, s, hw) {
    hw = hw || 0.3; const key = bi + ':' + s.toFixed(3) + ':' + hw.toFixed(2); if (hullCache[key]) return hullCache[key];
    const f = [0, 1, 2, 3].find(g => seg(g).includes(bi)), chain = f == null ? [bi] : seg(f);
    const inv = restInv[bi], P = H.pos, pts = [];
    for (let v = 0; v < NV; v++) {
      let w = 0; for (let k = 0; k < 4; k++) if (chain.includes(H.si[4*v+k])) w += H.sw[4*v+k];
      if (w < 0.5) continue;
      const q = M4.pt(inv, [P[3*v], P[3*v+1], P[3*v+2]]);
      if (Math.abs(-q[2] - s) > hw) continue;
      pts.push([q[0], q[1]]);
    }
    if (pts.length < 8 && hw < 1.2) return hullCache[key] = hullSec(bi, s, hw*1.8); // too few skin points in a thin slab: widen it
    const r = Object.assign(hull2D(pts), { n: pts.length });
    hullCache[key] = r; return r;
  }
  // Point on the skin around a bone at fraction u of its length, angle a from palmar (0) through the side (π/2) to dorsal (π);
  // side = +1 thumb side, −1 little-finger side. Local X points to the little-finger side, so the thumb side is −X.
  // The point lies on the conformal hull, pushed out by off along its normal.
  function around(bi, u, a, side, off) {
    const k = [0,1,2,3].find(f => seg(f).includes(bi));
    const j = seg(k).indexOf(bi), L = LEN[k][j-1];
    const s = u*L, S = hullSec(bi, s, 0.3), dx = -side*Math.sin(a), dy = -Math.cos(a), h = S.ray(dx, dy);
    return [S.cx + h.r*dx + (off||0)*h.n[0], S.cy + h.r*dy + (off||0)*h.n[1], -s];
  }

  /* ---------- skin lookups in a bone's rest frame ---------- */
  // Palmar (dir −1) or dorsal (dir +1) skin height at (x, z) of bone bi's rest frame, from nearby mesh vertices.
  const skinCache = {};
  function skinY(bi, x, z, dir) {
    const key = [bi, x.toFixed(2), z.toFixed(2), dir].join(':'); if (key in skinCache) return skinCache[key];
    const inv = restInv[bi], P = H.pos; let best = dir > 0 ? -1e9 : 1e9, wsum = 0, acc = 0;
    for (let v = 0; v < NV; v++) {
      const q = M4.pt(inv, [P[3*v], P[3*v+1], P[3*v+2]]);
      const d = Math.hypot(q[0]-x, q[2]-z); if (d > 0.45) continue;
      if (dir > 0 ? q[1] > best : q[1] < best) best = q[1];
      const w = 1/(0.05 + d); wsum += w; acc += w*q[1];
    }
    return skinCache[key] = best;
  }

  /* ---------- glove routing: every guide point is fixed in some bone's frame ---------- */
  // Side-fold layout (v0.8). Each finger's yoke sits in the forearm pack. Both branches share one brake housing
  // over the wrist to a fixed split block on the back of the hand; from there each branch runs in its own short
  // housing around the nearest edge of the hand (index and middle: thumb side; ring and little: little-finger side)
  // into a soft palm rail at the distal palmar crease. The branches leave the rail palm-side of each knuckle, so the
  // knuckle (MCP) flexes, then run through the P1 ring to the P2 saddle tabs.
  const ROUTE = {
    exitBack: 0.30,    // rail exit: this far behind the knuckle centre, cm
    exitSide: 0.45,    // ... this fraction of the knuckle half-width out to the side (narrow enough that the line misses the next finger)
    rail: 0.45,        // exit centre stands off the palm skin, cm: glove 0.65 + strap 1.2 + half the 5 mm rail
    ringU: 0.70, ringA: 1.10,     // P1 ring: fraction of segment, eyelet angle from palmar (rad)
    saddleU: 0.38, saddleA: 1.15, // P2 saddle tabs
    eyeOff: 0.24,      // eyelet centre stands off the skin, cm: liner 0.6 + wall 1.0 + bore radius 1.0 − overlap
    edgeOut: 0.32,     // housing ribbon stands off the side of the hand, cm
    over: {},          // per-branch overrides, key 'finger:side', e.g. {'0:1': {ringA, saddleA, exitSide}}
    group: [-1, -1, -1, -1], // every housing goes round the little-finger side: the resting thumb lies against the palm beside the index knuckle // which hand edge each finger's housings fold around (+1 thumb side, −1 little side)
    split: { u: 0.22, w: 0.92, bp: 0.36, len: 1.4, h: 1.15, wid: 2.4, foam: 0.25 } // split block on the middle metacarpal: fraction along it, main and branch port pitch, length, height, width, foam pad (cm)
  };
  const SLOT = [2, 0, 3, 1]; // pack modules thumb side → little side: middle, little, index, ring (matches the split block's 2 × 2 main ports)
  const metaLen = f => V.dist(jointPos(seg(f)[0]), jointPos(seg(f)[1]));
  // Rail exit for finger f, side s, in the metacarpal frame of that finger.
  function exitLocal(f, side) {
    const s = seg(f), Lm = metaLen(f), z = -(Lm - ROUTE.exitBack), S = section(s[0], Lm - ROUTE.exitBack);
    const o = ROUTE.over[f + ':' + side] || {}, x = S.cx - side*S.hw*(o.exitSide == null ? ROUTE.exitSide : o.exitSide);
    return [x, skinY(s[0], x, z, -1) - ROUTE.rail, z];
  }
  function guides(W, f, side) {
    const s = seg(f), R = Object.assign({}, ROUTE, ROUTE.over[f + ':' + side] || {});
    const pts = [
      { id: 'exit',   b: s[0], p: exitLocal(f, side) },
      ...(R.baseU ? [{ id: 'base', b: s[1], p: around(s[1], R.baseU, R.baseA, side, R.eyeOff) }] : []),
      { id: 'ring',   b: s[1], p: around(s[1], R.ringU, R.ringA, side, R.eyeOff) },
      { id: 'saddle', b: s[2], p: around(s[2], R.saddleU, R.saddleA, side, R.eyeOff) }
    ];
    return pts.map(g => ({ id: g.id, b: g.b, w: M4.pt(W[g.b], g.p) }));
  }
  // Split block ports in the middle metacarpal's frame. end 0: main housing (one per finger); end 1: branch housings (two per finger).
  function splitLocal(f, end, side) {
    const sp = ROUTE.split, Lm = metaLen(1), zc = -(Lm*sp.u);
    // Main ports (end 0) in a 2 × 2 grid, 9.2 mm across and 5.6 mm up: middle and little on the thumb side, index and ring on the
    // little-finger side, index and middle on top. Branch ports (end 1) in two rows of four, 4.6 mm apart: the bottom row feeds the
    // inner lanes (ring, little), the top row the outer lanes (middle, index); the column nearest the little-finger edge takes the
    // lane farthest from the knuckles, so no housing crosses another. Local X points to the little-finger side.
    let x, y;
    if (end) { const ln = laneOf(f, side), col = 3 - ln % 4; x = 1.5*sp.bp - col*sp.bp; y = splitBase() + (ln >= 4 ? 0.33 + STRAP.layer : 0.33); }
    else { x = f === 1 || f === 3 ? -sp.w/2 : sp.w/2; y = splitBase() + (f <= 1 ? 0.86 : 0.30); }
    const z = end ? zc - sp.len/2 : zc + sp.len/2;
    return [x, y, z];
  }
  // Underside of the split block: the highest skin under its footprint (rest pose), plus the foam pad
  let splitBaseY = null;
  function splitBase() {
    if (splitBaseY != null) return splitBaseY;
    const sp = ROUTE.split, b = seg(1)[0], Lm = metaLen(1), zc = -(Lm*sp.u), inv = restInv[b], P = H.pos; let top = -1e9;
    for (let v = 0; v < NV; v++) { const q = M4.pt(inv, [P[3*v], P[3*v+1], P[3*v+2]]); if (Math.abs(q[0]) < sp.wid/2 + 0.1 && Math.abs(q[2] - zc) < sp.len/2 + 0.1) top = Math.max(top, q[1]); }
    return splitBaseY = top + sp.foam;
  }
  // Housing path for one branch, as control points (bone index, local point) from the block to the rail exit.
  function housingCtrl(f, side) {
    const g = ROUTE.group[f], ef = g > 0 ? 0 : 3, se = seg(ef), Lm = metaLen(ef);
    const lane = g > 0 ? f*2 + (side > 0 ? 0 : 1) : (3 - f)*2 + (side < 0 ? 0 : 1); // 0 = outermost lane, ends first
    const k = lane*0.36;
    // Lanes lie side by side along the hand, 4.4 mm apart (4 mm housings): lane 0 folds nearest the knuckles and reaches the
    // nearest rail exit, so the four housings on each edge never cross.
    const zE = -(Lm - 1.25) + lane*0.44;
    const S = section(se[0], Lm - 1.25 - lane*0.44), xs = S.cx - g*(S.hw + ROUTE.edgeOut);
    const yTop = skinY(se[0], S.cx - g*S.hw*0.55, zE, 1), yBot = skinY(se[0], S.cx - g*S.hw*0.55, zE, -1);
    const mid = (yTop + yBot)/2, half = (yTop - yBot)/2;
    const start = { b: seg(1)[0], p: splitLocal(f, 1, side) };
    return [
      start,
      { b: se[0], p: [S.cx - g*S.hw*0.45, yTop + 0.34 + k*0.05, zE + 0.9] },
      { b: se[0], p: [xs, mid + half*0.55, zE] },
      { b: se[0], p: [xs, mid - half*0.55, zE - 0.10] },
      { b: se[0], p: [S.cx - g*S.hw*0.55, yBot - ROUTE.rail - k*0.02, zE - 0.25] },
      { b: seg(f)[0], p: (() => { const e = exitLocal(f, side); return [e[0] - g*0.12, e[1] - 0.03, e[2] + 0.75]; })() }, // straight lead-in, so the housing points along the finger at the exit
      { b: seg(f)[0], p: exitLocal(f, side) }
    ];
  }
  // World control points: straight out of the port for 5 mm (so neighbouring housings leave parallel), then each lane takes its own
  // diagonal to its own fold. With a strap frame SF (from the posed hand) the folds lie on the strap's hull round the hand's edge,
  // lane k at its own place along the hand, so the four lanes of an edge stay in order and clear of the skin.
  function housingPts(W, f, side, SF) {
    const c = housingCtrl(f, side), w = c.map(q => M4.pt(W[q.b], q.p)), Wm = W[seg(1)[0]], sp = splitLocal(f, 1, side);
    const out = M4.pt(Wm, [sp[0], sp[1], sp[2] - 0.5]), up = V.norm(M4.dir(Wm, [0, 1, 0]));
    if (SF) {
      const g = ROUTE.group[f], lane = laneOf(f, side), off = STRAP.glove + STRAP.t + 0.2 + 0.025, dz = -(STRAP.lead + lane*STRAP.lane), e = 3*Math.PI/2, u = Math.PI/2;
      const A = g > 0 ? [e - 0.55, e + 0.45, e + 0.95] : [u + 0.55, u - 0.45, u - 0.95];
      w[2] = SF.at(A[0], off, dz); w[3] = SF.at(A[1], off, dz); w[4] = SF.at(A[2], off, dz - 0.1);
    }
    const mid = V.add(V.lerp(out, w[2], 0.5), V.sc(up, 0.12));
    return [w[0], out, mid, w[2], w[3], w[4], w[5], w[6]];
  }
  function splitPort(W, f, end, side) { return M4.pt(W[seg(1)[0]], splitLocal(f, end, side)); }


  /* ---------- forearm and pack (forearm frame = world while the forearm is still) ---------- */
  // Forearm cross-sections behind the wrist: [z, half-width, half-height], cm. Joins the hand mesh's open rim near z −6.6.
  const ARM = [[-6.6, 2.62, 1.90], [-9, 2.95, 2.05], [-13, 3.45, 2.42], [-18, 3.85, 2.78], [-24, 4.02, 2.98], [-31, 3.92, 2.92]];
  function armSection(z) {
    let i = 0; while (i < ARM.length - 2 && z < ARM[i+1][0]) i++;
    const a = ARM[i], b = ARM[i+1], t = Math.max(0, Math.min(1, (z - a[0])/(b[0] - a[0]))), s = t*t*(3 - 2*t);
    const hw = a[1] + (b[1] - a[1])*s, hh = a[2] + (b[2] - a[2])*s;
    return { cx: -0.25, cy: 0.05 + (hh - 1.9)*0.12, a: hw, b: hh };
  }
  // Point on the forearm surface at angle t (0 = top/dorsal, + toward the thumb side) and z, pushed out by off.
  function armPoint(t, z, off) {
    const S = armSection(z), x = S.cx + S.a*Math.sin(t), y = S.cy + S.b*Math.cos(t);
    const nx = Math.sin(t)/S.a, ny = Math.cos(t)/S.b, nl = Math.hypot(nx, ny);
    return [x + (off||0)*nx/nl, y + (off||0)*ny/nl, z];
  }
  function armNormal(t, z) { const S = armSection(z), nx = Math.sin(t)/S.a, ny = Math.cos(t)/S.b, nl = Math.hypot(nx, ny); return [nx/nl, ny/nl, 0]; }
  // Pack: four spool modules across the top of the forearm on an arc; index on the thumb side.
  const PACK = { zF: -8.4, zR: -18.9, pitch: 1.42, foam: 0.42, modH: 1.05, portUp: 1.9 }; // 105 mm long, as the 3D Builds module: 58 mm of yoke stroke over the motor
  // Angle on the forearm ellipse for module f (arc length spacing = pitch at the pack's mid z)
  function modAngle(f) { const S = armSection((PACK.zF + PACK.zR)/2), r = (S.a + S.b)/2; return (1.5 - SLOT[f])*PACK.pitch/r; } // module slots match the split-block order
  function packPort(f) { // front port of finger f's main housing (both branches inside), forearm frame
    const t = modAngle(f), p = armPoint(t, PACK.zF, PACK.foam + PACK.portUp);
    return [p[0], p[1], PACK.zF + 0.15];
  }
  // Cubic Bézier between two ends with given unit directions, its handles scaled so the curve has length L (a housing does not stretch).
  function bezier(p0, d0, p3, d3, h0, h1) { const p1 = V.add(p0, V.sc(d0, h0)), p2 = V.sub(p3, V.sc(d3, h1)); return t => { const u = 1 - t; return [0,1,2].map(k => u*u*u*p0[k] + 3*u*u*t*p1[k] + 3*u*t*t*p2[k] + t*t*t*p3[k]); }; }
  function curveLen(fn, n) { let L = 0, a = fn(0); for (let i = 1; i <= n; i++) { const b = fn(i/n); L += V.dist(a, b); a = b; } return L; }
  // Fixed-length housing: a Bézier whose handles run along the end directions (lengths h0, h1), plus an outward bulge k.
  // For each pair of handle lengths, bisection finds the bulge that gives the housing its length; the pair with the least
  // bending energy (∫κ² ds, what a real elastic housing minimises) wins. So the shape is close to a clamped elastica.
  function housingCurve(p0, d0, p3, d3, L, up) {
    const D = V.dist(p0, p3);
    const mk = (h0, h1, k) => { const p1 = V.add(V.add(p0, V.sc(d0, h0)), V.sc(up, k)), p2 = V.add(V.sub(p3, V.sc(d3, h1)), V.sc(up, k));
      return t => { const u = 1 - t; return [0,1,2].map(j => u*u*u*p0[j] + 3*u*u*t*p1[j] + 3*u*t*t*p2[j] + t*t*t*p3[j]); }; };
    let best = null;
    const HF = [0.15, 0.28, 0.42, 0.58];
    for (const f0 of HF) for (const f1 of HF) {
      const h0 = D*f0, h1 = D*f1;
      if (curveLen(mk(h0, h1, 0), 16) >= L) { if (!best) best = { fn: mk(h0, h1, 0), taut: true, bulge: 0, E: 1e9 }; continue; }
      let lo = 0, hi = L;
      for (let i = 0; i < 18; i++) { const m = (lo + hi)/2; if (curveLen(mk(h0, h1, m), 16) > L) hi = m; else lo = m; }
      const fn = mk(h0, h1, lo), pts = []; for (let i = 0; i <= 24; i++) pts.push(fn(i/24));
      let E = 0; for (let i = 1; i < 24; i++) { const a = V.sub(pts[i], pts[i-1]), b = V.sub(pts[i+1], pts[i]), la = V.len(a), lb = V.len(b), ds = (la + lb)/2;
        const th = Math.acos(Math.max(-1, Math.min(1, V.dot(a, b)/(la*lb)))); E += th*th/ds; }
      if (!best || best.taut || E < best.E) best = { fn, taut: false, bulge: lo, E };
    }
    return best;
  }
  // Main housing for finger f: pack port → split block, length Lmain (cm).
  function mainHousing(W, f, Lmain) {
    const p0 = packPort(f), p3 = splitPort(W, f, 0), d3 = V.norm(M4.dir(W[seg(1)[0]], [0, 0, -1]));
    const up = V.norm(V.add([0, 1, 0], M4.dir(W[B.wrist], [0, 1, 0])));
    return housingCurve(p0, V.norm([0, 0.3, 1]), p3, d3, Lmain, up);
  }
  // Total turning (rad) and smallest bend radius (cm) of a sampled curve
  function bendStats(pts) {
    let turn = 0, rmin = 1e9;
    for (let i = 1; i < pts.length - 1; i++) {
      const a = V.sub(pts[i], pts[i-1]), b = V.sub(pts[i+1], pts[i]), la = V.len(a), lb = V.len(b);
      if (la < 1e-6 || lb < 1e-6) continue;
      const c = Math.max(-1, Math.min(1, V.dot(a, b)/(la*lb))), th = Math.acos(c);
      turn += th; if (th > 1e-4) rmin = Math.min(rmin, ((la + lb)/2)/th);
    }
    return { turn, rmin };
  }
  // Fair a control polygon with a clamped cubic B-spline: passes through both ends, leaves along the end legs, and cuts
  // the corners in between the way a stiff housing does (no overshoot loops, unlike an interpolating spline).
  function fair(ctrl, per) {
    const n = ctrl.length; if (n < 4) return smooth(ctrl, per);
    const m = n - 3, knot = [0, 0, 0]; for (let i = 0; i <= m; i++) knot.push(i); knot.push(m, m, m);
    const out = [], N = m*per;
    for (let s = 0; s <= N; s++) {
      const t = Math.min(m - 1e-9, s/per); let k = 3; while (k < n - 1 && knot[k+1] <= t) k++;
      const d = []; for (let j = 0; j <= 3; j++) d.push(ctrl[k - 3 + j].slice());
      for (let r = 1; r <= 3; r++) for (let j = 3; j >= r; j--) { const i = k - 3 + j, a = (t - knot[i])/(knot[i + 4 - r] - knot[i]);
        d[j] = [0, 1, 2].map(q => (1 - a)*d[j-1][q] + a*d[j][q]); }
      out.push(d[3]);
    }
    return out;
  }
  // Smooth a control polyline with a Catmull-Rom spline
  function smooth(ctrl, per) {
    const out = [], n = ctrl.length;
    for (let i = 0; i < n - 1; i++) {
      const p0 = ctrl[Math.max(0, i-1)], p1 = ctrl[i], p2 = ctrl[i+1], p3 = ctrl[Math.min(n-1, i+2)];
      for (let k = 0; k < per; k++) { const t = k/per, t2 = t*t, t3 = t2*t;
        out.push([0,1,2].map(j => 0.5*((2*p1[j]) + (-p0[j] + p2[j])*t + (2*p0[j] - 5*p1[j] + 4*p2[j] - p3[j])*t2 + (-p0[j] + 3*p1[j] - 3*p2[j] + p3[j])*t3))); }
    }
    out.push(ctrl[n-1]); return out;
  }

  /* ---------- tendon path and joint moment arms ---------- */
  function pathLen(pts) { let L = 0; for (let i = 1; i < pts.length; i++) L += V.dist(pts[i-1], pts[i]); return L; }
  // Signed moment arm of a straight segment a→b (pulling b toward a) about a joint axis (point o, unit axis e), in cm.
  // Positive = flexion, given e chosen so a positive turn flexes.
  function momentArm(a, b, o, e) {
    const F = V.norm(V.sub(a, b)), r = V.sub(b, o);
    return V.dot(V.cross(r, F), e);
  }
  // Flexion axis of a joint in world space: the bone's local −X turned into world (flexion = −θ about local X).
  function flexAxis(W, bi) { return V.norm(M4.dir(W[bi], [-1, 0, 0])); }
  function jointOrigin(W, bi) { return [W[bi][12], W[bi][13], W[bi][14]]; }

  /* ---------- obstacle field: signed distance to closed triangle meshes (skin, forearm, hardware) ---------- */
  // Each surface is a closed mesh with outward vertex normals. A query returns, per surface, the distance to the nearest
  // point (negative inside) and the outward normal there, from the triangles in the 3×3×3 cells around the point.
  function SDF(cell) { this.cell = cell || 0.5; this.surf = []; this.map = new Map(); this.ts = []; this.to = []; }
  const sdfKey = (x, y, z) => ((x + 600)*1201 + (y + 600))*1201 + (z + 600);
  SDF.prototype.add = function (id, P, N, I) { this.surf.push({ id, P, N, I }); return this; };
  SDF.prototype.build = function () {
    const c = this.cell, m = this.map; m.clear(); this.ts = []; this.to = []; const bb = [];
    this.surf.forEach((S, si) => { const P = S.P, I = S.I;
      for (let t = 0; t < I.length; t += 3) {
        const a = 3*I[t], b = 3*I[t+1], d = 3*I[t+2], ti = this.ts.length; this.ts.push(si); this.to.push(t);
        bb.push(Math.min(P[a], P[b], P[d]), Math.min(P[a+1], P[b+1], P[d+1]), Math.min(P[a+2], P[b+2], P[d+2]), Math.max(P[a], P[b], P[d]), Math.max(P[a+1], P[b+1], P[d+1]), Math.max(P[a+2], P[b+2], P[d+2]));
        const x0 = Math.floor(Math.min(P[a], P[b], P[d])/c), x1 = Math.floor(Math.max(P[a], P[b], P[d])/c);
        const y0 = Math.floor(Math.min(P[a+1], P[b+1], P[d+1])/c), y1 = Math.floor(Math.max(P[a+1], P[b+1], P[d+1])/c);
        const z0 = Math.floor(Math.min(P[a+2], P[b+2], P[d+2])/c), z1 = Math.floor(Math.max(P[a+2], P[b+2], P[d+2])/c);
        for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) { const k = sdfKey(x, y, z); let l = m.get(k); if (!l) m.set(k, l = []); l.push(ti); }
      } });
    this.bb = new Float32Array(bb); this.stamp = new Uint32Array(this.ts.length); this.qn = 0;
    return this;
  };
  // closest point on triangle abc to p (Ericson), barycentrics into o = [x, y, z, u, v, w]
  function cpTri(px, py, pz, P, a, b, c, o) {
    const ax = P[a], ay = P[a+1], az = P[a+2], abx = P[b] - ax, aby = P[b+1] - ay, abz = P[b+2] - az, acx = P[c] - ax, acy = P[c+1] - ay, acz = P[c+2] - az;
    const apx = px - ax, apy = py - ay, apz = pz - az, d1 = abx*apx + aby*apy + abz*apz, d2 = acx*apx + acy*apy + acz*apz;
    let u, v, w;
    if (d1 <= 0 && d2 <= 0) { u = 1; v = 0; w = 0; }
    else { const bpx = px - P[b], bpy = py - P[b+1], bpz = pz - P[b+2], d3 = abx*bpx + aby*bpy + abz*bpz, d4 = acx*bpx + acy*bpy + acz*bpz;
      if (d3 >= 0 && d4 <= d3) { u = 0; v = 1; w = 0; }
      else { const vc = d1*d4 - d3*d2;
        if (vc <= 0 && d1 >= 0 && d3 <= 0) { const t = d1/(d1 - d3); u = 1 - t; v = t; w = 0; }
        else { const cpx = px - P[c], cpy = py - P[c+1], cpz = pz - P[c+2], d5 = abx*cpx + aby*cpy + abz*cpz, d6 = acx*cpx + acy*cpy + acz*cpz;
          if (d6 >= 0 && d5 <= d6) { u = 0; v = 0; w = 1; }
          else { const vb = d5*d2 - d1*d6;
            if (vb <= 0 && d2 >= 0 && d6 <= 0) { const t = d2/(d2 - d6); u = 1 - t; v = 0; w = t; }
            else { const va = d3*d6 - d5*d4;
              if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { const t = (d4 - d3)/((d4 - d3) + (d5 - d6)); u = 0; v = 1 - t; w = t; }
              else { const dn = 1/(va + vb + vc); v = vb*dn; w = vc*dn; u = 1 - v - w; } } } } } }
    o[0] = ax + abx*v + acx*w; o[1] = ay + aby*v + acy*w; o[2] = az + abz*v + acz*w; o[3] = u; o[4] = v; o[5] = w; return o;
  }
  // nearest point per surface: returns [{d, n, c}] indexed by surface (undefined where nothing lies within reach)
  SDF.prototype.near = function (p, only) {
    const c = this.cell, X = Math.floor(p[0]/c), Y = Math.floor(p[1]/c), Z = Math.floor(p[2]/c), best = [], o = [0, 0, 0, 0, 0, 0], bb = this.bb, st = this.stamp, q = ++this.qn, lim = c*c;
    for (let x = X - 1; x <= X + 1; x++) for (let y = Y - 1; y <= Y + 1; y++) for (let z = Z - 1; z <= Z + 1; z++) {
      const l = this.map.get(sdfKey(x, y, z)); if (!l) continue;
      for (const ti of l) { if (st[ti] === q) continue; st[ti] = q; const si = this.ts[ti], S = this.surf[si]; if (only && !(S.id in only)) continue;
        // skip triangles whose box is farther than the best so far (or than one cell)
        const j = 6*ti, ex = Math.max(bb[j] - p[0], 0, p[0] - bb[j+3]), ey = Math.max(bb[j+1] - p[1], 0, p[1] - bb[j+4]), ez = Math.max(bb[j+2] - p[2], 0, p[2] - bb[j+5]), db = ex*ex + ey*ey + ez*ez;
        if (db > lim || (best[si] && db >= best[si].dd)) continue;
        const t = this.to[ti], a = 3*S.I[t], b = 3*S.I[t+1], d = 3*S.I[t+2]; cpTri(p[0], p[1], p[2], S.P, a, b, d, o);
        const dx = p[0] - o[0], dy = p[1] - o[1], dz = p[2] - o[2], dd = dx*dx + dy*dy + dz*dz;
        if (!best[si] || dd < best[si].dd) best[si] = { dd, c: [o[0], o[1], o[2]], a, b, d, u: o[3], v: o[4], w: o[5] }; } }
    best.forEach((q, si) => { if (!q) return; const N = this.surf[si].N;
      let nx = q.u*N[q.a] + q.v*N[q.b] + q.w*N[q.d], ny = q.u*N[q.a+1] + q.v*N[q.b+1] + q.w*N[q.d+1], nz = q.u*N[q.a+2] + q.v*N[q.b+2] + q.w*N[q.d+2];
      const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
      const dist = Math.sqrt(q.dd), sg = (p[0] - q.c[0])*nx + (p[1] - q.c[1])*ny + (p[2] - q.c[2])*nz < 0 ? -1 : 1;
      q.d = sg*dist; q.n = [nx, ny, nz]; q.id = this.surf[si].id; });
    return best;
  };
  // move p out until it clears each surface named in clear by clear[id] + r; returns the worst deficit before moving
  SDF.prototype.push = function (p, clear, r) {
    let worst = 0;
    for (let rep = 0; rep < 3; rep++) {
      const q = this.near(p, clear); let k = -1, def = 0;
      q.forEach((e, si) => { if (!e) return; const need = clear[e.id] + r - e.d; if (need > def) { def = need; k = si; } });
      if (k < 0) break; if (!rep) worst = def; const n = q[k].n; p[0] += n[0]*def; p[1] += n[1]*def; p[2] += n[2]*def;
    }
    return worst;
  };
  // clearance of p from the surfaces in clear (min over them of d − clear − r): negative = collides
  SDF.prototype.gap = function (p, clear, r) { const q = this.near(p, clear); let g = 1e9; q.forEach(e => { if (e) g = Math.min(g, e.d - clear[e.id] - (r || 0)); }); return g; };
  function resample(pts, ds) {
    const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i-1] + V.dist(pts[i-1], pts[i]));
    const tot = L[L.length - 1], n = Math.max(2, Math.ceil(tot/ds) + 1), o = []; let j = 1;
    for (let i = 0; i < n; i++) { const s = tot*i/(n - 1); while (j < L.length - 1 && L[j] < s) j++; const t = L[j] > L[j-1] ? (s - L[j-1])/(L[j] - L[j-1]) : 0; o.push(V.lerp(pts[j-1], pts[j], Math.max(0, Math.min(1, t)))); }
    return o;
  }
  // Relax a flexible path around obstacles: smoothing pulls it taut, the field pushes it out, and other paths repel it.
  // o: {clear: {surface: cm}, r, fixed: Set of indices, iters, lambda, others: [{pts, r}], gap}
  function relax(pts, sdf, o) {
    const n = pts.length, fixed = o.fixed || new Set([0, n - 1]), it = o.iters == null ? 14 : o.iters, lam = o.lambda == null ? 0.4 : o.lambda, gap = o.gap == null ? 0.02 : o.gap;
    let P = pts.map(p => p.slice());
    // the other paths, hashed once: each point carries its tube radius
    let grid = null, gc = 0.6;
    if (o.others && o.others.length) { grid = new Map(); for (const O of o.others) for (const q of O.pts) { const k = sdfKey(Math.floor(q[0]/gc), Math.floor(q[1]/gc), Math.floor(q[2]/gc)); let l = grid.get(k); if (!l) grid.set(k, l = []); l.push([q[0], q[1], q[2], O.r]); } }
    for (let k = 0; k <= it; k++) {
      if (k < it && lam) { const Q = P.map(p => p.slice()); for (let i = 1; i < n - 1; i++) if (!fixed.has(i)) for (let j = 0; j < 3; j++) Q[i][j] = P[i][j] + lam*((P[i-1][j] + P[i+1][j])/2 - P[i][j]); P = Q; }
      if (grid) for (let i = 0; i < n; i++) { if (fixed.has(i)) continue; const p = P[i], X = Math.floor(p[0]/gc), Y = Math.floor(p[1]/gc), Z = Math.floor(p[2]/gc);
        for (let x = X - 1; x <= X + 1; x++) for (let y = Y - 1; y <= Y + 1; y++) for (let z = Z - 1; z <= Z + 1; z++) { const l = grid.get(sdfKey(x, y, z)); if (!l) continue;
          for (const q of l) { const need = o.r + q[3] + gap, dx = p[0] - q[0], dy = p[1] - q[1], dz = p[2] - q[2]; if (Math.abs(dx) > need || Math.abs(dy) > need || Math.abs(dz) > need) continue; const d = Math.hypot(dx, dy, dz); if (d < need && d > 1e-6) { const s = (need - d)/d; p[0] += dx*s; p[1] += dy*s; p[2] += dz*s; } } } }
      if (sdf) { const F = Array.isArray(sdf) ? sdf : [sdf]; for (let i = 0; i < n; i++) if (!fixed.has(i)) for (const f of F) f.push(P[i], o.clear, o.r); }
    }
    return P;
  }
  // vertex normals of a triangle mesh (area-weighted)
  function vnormals(P, I, out) {
    const N = out || new Float32Array(P.length); N.fill(0);
    for (let t = 0; t < I.length; t += 3) { const a = 3*I[t], b = 3*I[t+1], c = 3*I[t+2];
      const ux = P[b] - P[a], uy = P[b+1] - P[a+1], uz = P[b+2] - P[a+2], vx = P[c] - P[a], vy = P[c+1] - P[a+1], vz = P[c+2] - P[a+2];
      const nx = uy*vz - uz*vy, ny = uz*vx - ux*vz, nz = ux*vy - uy*vx; for (const k of [a, b, c]) { N[k] += nx; N[k+1] += ny; N[k+2] += nz; } }
    for (let i = 0; i < N.length; i += 3) { const l = Math.hypot(N[i], N[i+1], N[i+2]) || 1; N[i] /= l; N[i+1] /= l; N[i+2] /= l; }
    return N;
  }
  // The forearm, lofted from the hand mesh's open wrist rim back to a rounded end near the elbow (needs skinned hand positions)
  const ARM_Z = [-7.6, -8.6, -10, -12, -14.5, -17, -20, -23, -26, -28.6, -30.2, -31.1, -31.55, -31.65];
  const armRing = (() => { const rim = H.rim, RN = rim.length, c0 = armSection(-6.6), t = rim.map(i => Math.atan2((H.pos[3*i] - c0.cx)/c0.a, (H.pos[3*i+1] - c0.cy)/c0.b)), o = [];
    for (let k = 0; k < RN; k++) { const a = t[k]; let d = t[(k + 1) % RN] - a; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; o.push(a, a + d/2); } return o; })();
  const ARMN = armRing.length, armIdx = (() => { const I = []; for (let j = 0; j < ARM_Z.length; j++) for (let i = 0; i < ARMN; i++) { const a = j*ARMN + i, b = j*ARMN + (i + 1) % ARMN, c = a + ARMN, d = b + ARMN; I.push(a, b, c, b, d, c); }
    const cap = (ARM_Z.length)*ARMN; return I; })();
  function armLoft(hp, out) {
    const rim = H.rim, RN = rim.length, P = out || new Float32Array(ARMN*(ARM_Z.length + 1)*3), rp = k => [hp[3*rim[k]], hp[3*rim[k]+1], hp[3*rim[k]+2]];
    for (let i = 0; i < ARMN; i++) { const k = i >> 1, p = i & 1 ? V.lerp(rp(k), rp((k + 1) % RN), 0.5) : rp(k); P[3*i] = p[0]; P[3*i+1] = p[1]; P[3*i+2] = p[2]; }
    ARM_Z.forEach((z, j) => { const sh = z < -30 ? Math.sqrt(Math.max(0, 1 - ((-30 - z)/1.65)**2)) : 1, S = armSection(Math.max(z, -30));
      for (let i = 0; i < ARMN; i++) { const t = armRing[i], o = 3*((j + 1)*ARMN + i); let x = S.cx + S.a*sh*Math.sin(t), y = S.cy + S.b*sh*Math.cos(t);
        if (j === 0) { x = 0.45*P[3*i] + 0.55*x; y = 0.45*P[3*i+1] + 0.55*y; } P[o] = x; P[o+1] = y; P[o+2] = z; } });
    return P;
  }
  // hand + forearm obstacle field for a pose (positions and normals of the skinned hand)
  // The thumb's two phalanges are a surface of their own, so contact with the thumb (set by your own pinch) can be told
  // apart from a line pressing the finger it runs along.
  const THUMB_I = [], SKIN_I = [];
  (() => { const tb = new Set([B['thumb-phalanx-proximal'], B['thumb-phalanx-distal'], B['thumb-tip']]), dm = v => { let bj = 0, bw = -1; for (let k = 0; k < 4; k++) if (H.sw[4*v+k] > bw) { bw = H.sw[4*v+k]; bj = H.si[4*v+k]; } return bj; };
    for (let t = 0; t < H.idx.length; t += 3) { const a = H.idx[t], b = H.idx[t+1], c = H.idx[t+2], n = [a, b, c].filter(v => tb.has(dm(v))).length; (n >= 2 ? THUMB_I : SKIN_I).push(a, b, c); } })();
  function bodyField(hp, hn) {
    const ap = armLoft(hp), an = vnormals(ap, armIdx);
    return { sdf: new SDF(0.5).add('hand', hp, hn, H.idx).add('skin', hp, hn, SKIN_I).add('thumb', hp, hn, THUMB_I).add('arm', ap, an, armIdx).build(), ap, an };
  }

  // A tendon is taut: between its guides it runs straight unless the hand is in the way, and then it wraps over the skin.
  // Segment 1 (rail exit → P1 ring) rides in a 2 mm PTFE sleeve; segment 2 (ring → saddle) is bare 0.6 mm line.
  const WRAP = { sleeve: 0.225, line: 0.035, ds: 0.1 }; // sleeve radius 1 mm + glove 0.65 mm + 0.6 mm TPU pulley pad (below the 2.4 mm eyelets); bare line radius 0.3 mm + 0.05
  function wrapLine(sdf, g, iters, noThumb) {
    // one wrapped path per segment between consecutive guides: the first rides in the sleeve, the rest are bare line
    const it = iters == null ? 16 : iters, cl = (r) => noThumb ? { skin: r, arm: r } : { hand: r, arm: r }, out = [];
    for (let i = 1; i < g.length; i++) { const r = i === 1 ? WRAP.sleeve : WRAP.line; out.push(relax(resample([g[i-1], g[i]], WRAP.ds), sdf, { clear: cl(r), r: 0, iters: it, lambda: 0.5 })); }
    return out;
  }
  // Lever of a path about a joint axis (o, e): at the path point nearest the axis, using the local direction of pull
  function levPath(pts, o, e) {
    let bi = 1, bd = 1e9;
    for (let i = 1; i < pts.length - 1; i++) { const r = V.sub(pts[i], o), ax = V.sc(e, V.dot(r, e)), d = V.len(V.sub(r, ax)); if (d < bd) { bd = d; bi = i; } }
    if (pts.length === 2) return momentArm(pts[0], pts[1], o, e);
    const t = V.norm(V.sub(pts[bi-1], pts[bi+1])), r = V.sub(pts[bi], o);
    return V.dot(V.cross(r, t), e);
  }
  // Thin a dense relaxed path to every k-th point (keeps the ends), so angle sums measure the bend, not point-to-point jitter
  function decimate(pts, k) { const o = []; for (let i = 0; i < pts.length - 1; i += k) o.push(pts[i]); o.push(pts[pts.length - 1]); return o; }
  // Where a wrapped path touches the skin: largest curvature (1/cm), contact length (cm), and how far the line turns while touching (rad,
  // from the chord into the first contact to the chord out of the last, on a thinned path)
  function contact(pts, sdf, clear, tol) {
    const q = decimate(pts, 3), on = q.map(p => sdf.gap(p, clear, 0) <= (tol || 0.012));
    let kmax = 0, Lc = 0, th = 0;
    for (let i = 1; i < q.length - 1; i++) {
      if (!on[i]) continue;
      const a = V.sub(q[i], q[i-1]), b = V.sub(q[i+1], q[i]), la = V.len(a), lb = V.len(b);
      const t = Math.acos(Math.max(-1, Math.min(1, V.dot(a, b)/(la*lb || 1)))); kmax = Math.max(kmax, t/((la + lb)/2)); Lc += (la + lb)/2;
    }
    for (let i = 1; i < q.length - 1; i++) { if (!on[i] || on[i-1]) continue; let j = i; while (j < q.length - 2 && on[j+1]) j++;
      const din = V.norm(V.sub(q[i], q[i-1])), dout = V.norm(V.sub(q[j+1], q[j])); th += Math.acos(Math.max(-1, Math.min(1, V.dot(din, dout)))); i = j; }
    return { k: kmax, L: Lc, th };
  }

  /* ---------- palm strap and the housing lanes it carries ---------- */
  // The strap is the hull of the hand across its width (fingers and thumb left out), on the glove. The eight branch housings
  // lie on it in four lanes per edge, 4.6 mm apart along the hand: lane 0 nearest the knuckles reaches the nearest rail exit,
  // so the lanes never cross on the back of the hand, round its edges or on the palm.
  const STRAP = { c: 1.6, t: 0.12, glove: 0.065, lane: 0.35, lead: 1.6, d: 0.6, pr: 1.2, pu: 3.05, layer: 0.36, r: 0.15 }; // branch tubes are 3 mm PTFE (r 1.5 mm), lanes 3.5 mm apart // two layers of four lanes: ring and little inside, middle and index on top // lanes from 12 mm behind the exit line, 4.6 mm apart; strap from 6 mm behind it to 20.5 mm (thumb side, two lanes) or 38.5 mm (little-finger side, six lanes) // lead: lane 0 runs 12 mm behind the line of rail exits // lead: lane 0 runs this far behind the exit line, leaving room to turn into the rail // centre behind the knuckles, width, thickness (cm); branch ports angle out 0.7 rad
  const PHALV = (() => { const m = new Uint8Array(NV); for (let v = 0; v < NV; v++) { let bj = 0, bw = -1; for (let k = 0; k < 4; k++) if (H.sw[4*v+k] > bw) { bw = H.sw[4*v+k]; bj = H.si[4*v+k]; } m[v] = /phalanx|tip/.test(names[bj]) ? 1 : 0; } return m; })();
  function sectionPts(hp, P0, N, U, Vv, out, mask) {
    const I = H.idx;
    for (let t = 0; t < I.length; t += 3) { const a = I[t], b = I[t+1], c = I[t+2]; if (mask && (mask[a] || mask[b] || mask[c])) continue;
      const ids = [a, b, c], d = ids.map(i => (hp[3*i] - P0[0])*N[0] + (hp[3*i+1] - P0[1])*N[1] + (hp[3*i+2] - P0[2])*N[2]);
      for (let e = 0; e < 3; e++) { const i = ids[e], j = ids[(e + 1) % 3], di = d[e], dj = d[(e + 1) % 3]; if ((di > 0) === (dj > 0)) continue; const t2 = di/(di - dj);
        const p = [0, 1, 2].map(k => hp[3*i+k] + (hp[3*j+k] - hp[3*i+k])*t2 - P0[k]); out.push([V.dot(p, U), V.dot(p, Vv)]); } }
    return out;
  }
  // The strap follows the knuckle line: its centre runs parallel to the line of rail exits (fitted per pose, since the ring and
  // little metacarpals cup), 15 mm behind it, so lane 0 always clears the rail's back face.
  function strapFrame(W, hp) {
    const mb = seg(1)[0], Lm = metaLen(1), Wm = W[mb], AX = V.norm(M4.dir(Wm, [0, 0, -1])), UX = V.norm(M4.dir(Wm, [1, 0, 0])), VY = V.norm(M4.dir(Wm, [0, 1, 0]));
    const Ps = M4.pt(Wm, [0, 0, -(Lm - STRAP.c)]), ex = [];
    for (let f = 0; f < 4; f++) for (const side of [1, -1]) { const r = V.sub(M4.pt(W[seg(f)[0]], exitLocal(f, side)), Ps); ex.push([V.dot(r, UX), V.dot(r, AX)]); }
    const mu = ex.reduce((a, e) => a + e[0], 0)/8, mz = ex.reduce((a, e) => a + e[1], 0)/8;
    const k = ex.reduce((a, e) => a + (e[0] - mu)*(e[1] - mz), 0)/ex.reduce((a, e) => a + (e[0] - mu)**2, 0), b = mz - k*mu;
    const cz = u => k*u + b; // the line of rail exits, as dz along the hand at lateral position u (strap positions are measured back from it)
    const pts = [];
    for (let v = 0; v < NV; v++) { if (PHALV[v]) continue; const r = [hp[3*v] - Ps[0], hp[3*v+1] - Ps[1], hp[3*v+2] - Ps[2]], u = V.dot(r, UX), z = V.dot(r, AX);
      const dz = z - cz(u); if (dz <= -STRAP.d + 0.3 && dz >= -STRAP.pu - 0.3) pts.push([u, V.dot(r, VY)]); }
    const h = hull2D(pts);
    // point on the strap: angle a (0 palmar, π/2 little-finger side, π dorsal, 3π/2 thumb side), offset off from the hull, dz across the band
    const cache = {}, ring = off => cache[off] || (cache[off] = h.contour(off, 180)); // smoothed offset contour, 2° steps
    const at = (a, off, dz) => { const C = ring(off), t = ((a/(2*Math.PI))%1 + 1)%1*180, i = Math.floor(t), w = t - i, p = C[i % 180], q = C[(i + 1) % 180], u = p[0] + (q[0] - p[0])*w, v = p[1] + (q[1] - p[1])*w;
      return V.add(Ps, V.add(V.sc(AX, cz(u) + dz), V.add(V.sc(UX, u), V.sc(VY, v)))); };
    const angOf = p => { const r = V.sub(p, Ps), u = V.dot(r, UX) - h.cx, v = V.dot(r, VY) - h.cy; let a = Math.atan2(u, -v); if (a < 0) a += 2*Math.PI; return a; };
    // the strap's back edge: narrow on the thumb side (it passes the thumb web), wide on the little-finger side
    const back = a => { const c = Math.cos(a - Math.PI/2); return -(STRAP.pr + (STRAP.pu - STRAP.pr)*Math.min(1, Math.max(0, (c + 0.25)/0.5))); };
    return { AX, UX, VY, Ps, h, at, angOf, cz, k, back };
  }
  const laneOf = (f, side) => ROUTE.group[f] > 0 ? f*2 + (side > 0 ? 0 : 1) : (3 - f)*2 + (side < 0 ? 0 : 1);
  // Branch housing centreline, built piece by piece so it is exact where it matters: 5 mm straight out of its split-block port,
  // a smooth run over the back of the hand to its lane, its lane round the hand's edge on the strap (lane k at its own place along
  // the hand), onto the palm, then a smooth run into the back of its rail exit. Lanes nearest the knuckles reach the nearest exits.
  function cubic(p0, p1, p2, p3, n) { const o = []; for (let i = 0; i <= n; i++) { const t = i/n, u = 1 - t; o.push([0, 1, 2].map(k => u*u*u*p0[k] + 3*u*u*t*p1[k] + 3*u*t*t*p2[k] + t*t*t*p3[k])); } return o; }
  function housingPath(W, SF, f, side, sdf) {
    const g = ROUTE.group[f], lane = laneOf(f, side), off = STRAP.glove + STRAP.t + STRAP.r + 0.02 + (lane >= 4 ? STRAP.layer : 0), dz = -(STRAP.lead + (lane % 4)*STRAP.lane);
    // columns nearer the middle run straight on further before turning, so each housing turns clear of its outer neighbours
    const Wm = W[seg(1)[0]], sp = splitLocal(f, 1, side), col = 3 - lane % 4, P0 = M4.pt(Wm, sp), P1 = M4.pt(Wm, [sp[0], sp[1], sp[2] - 0.4 - col*0.36]), d0 = V.norm(V.sub(P1, P0));
    const ex = M4.pt(W[seg(f)[0]], exitLocal(f, side)), E = V.add(ex, V.sc(SF.AX, -0.62));
    const e = 3*Math.PI/2, u = Math.PI/2, aTop = g > 0 ? e - 0.75 : u + 0.75;
    // leave the edge where the lane passes over its exit (matched by position across the hand, which is monotonic on the palm)
    const exU = V.dot(V.sub(ex, SF.Ps), SF.UX); let aPal = g > 0 ? e + 0.6 : u - 0.6, best = 1e9;
    for (let i = 0; i <= 60; i++) { const a = g > 0 ? e + 0.4 + i*0.03 : u - 0.4 - i*0.03, q = V.dot(V.sub(SF.at(a, off, dz), SF.Ps), SF.UX), d = Math.abs(q - exU); if (d < best) { best = d; aPal = a; } }
    aPal += g > 0 ? -0.12 : 0.12;
    const arc = [], n = Math.max(10, Math.ceil(Math.abs(aPal - aTop)/0.1)); for (let i = 0; i <= n; i++) arc.push(SF.at(aTop + (aPal - aTop)*i/n, off, dz));
    const tA = V.norm(V.sub(arc[1], arc[0])), tB = V.norm(V.sub(arc[n], arc[n-1]));
    const dors = cubic(P1, V.add(P1, V.sc(d0, 0.3)), V.sub(arc[0], V.sc(tA, 0.7)), arc[0], 10);
    const palm = cubic(arc[n], V.add(arc[n], V.sc(tB, 0.5)), V.sub(E, V.sc(SF.AX, 0.55)), E, 12);
    if (sdf) [dors, palm].forEach(q => q.forEach((p, i) => { if (i && i < q.length - 1) sdf.push(p, { hand: off, arm: off }, 0); }));
    // fair the whole run as a tube would lie (no kinks), keeping both ends and their directions, then keep it off the hand
    const raw = resample([P0, ...dors, ...arc.slice(1), ...palm.slice(1)], 0.1), dec = decimate(raw, 3), ctrl = [dec[0], P1, ...dec.slice(2, -2), V.sub(E, V.sc(SF.AX, 0.4)), E];
    let pts = fair(ctrl, 5);
    // then let it settle like a stiff tube: smoothing takes out kinks, the hand pushes it back out (ends and their directions held)
    if (sdf) { pts = resample(pts, 0.12); const n = pts.length; pts = relax(pts, sdf, { clear: { hand: off - STRAP.r - 0.02, arm: off - STRAP.r - 0.02 }, r: STRAP.r, fixed: new Set([0, 1, 2, n - 3, n - 2, n - 1]), iters: 10, lambda: 0.35 }); }
    return { pts, lane, E, ex };
  }

  G.RIG = { H, M4, V, D, FN, B, names, parent, restW, restInv, LEN, seg, fb, NV, PRESET, ROUTE, SPLAY,
            defaultPose, presetPose, blendPose, solve, skin, section, hullSec, around, guides, exitLocal, housingCtrl, housingPts, splitPort, splitLocal, skinY, metaLen, ARM, armSection, armPoint, armNormal, PACK, modAngle, packPort, bezier, curveLen, housingCurve, mainHousing, bendStats, smooth, fair,
            pathLen, momentArm, flexAxis, jointOrigin, jointPos, SLOT, splitBase, hull2D, decimate, STRAP, sectionPts, strapFrame, laneOf, housingPath, WRAP, wrapLine, levPath, contact, SDF, relax, resample, vnormals, armLoft, armIdx, ARMN, ARM_Z, bodyField };
})(typeof window !== 'undefined' ? window : globalThis);
