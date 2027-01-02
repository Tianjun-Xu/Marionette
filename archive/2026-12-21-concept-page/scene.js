/* scene.js: the 3D model. The hand is the skinned WebXR generic-hand mesh posed by rig.js; every glove part hangs
   off a bone, and the lines and housings are rebuilt from the same routes the checks in mech.js measure.
   Units: cm. Frame: +z toward the fingertips, +y out of the back of the hand, +x toward the thumb. */
(function () {
  'use strict';
  const $ = i => document.getElementById(i);
  const A = window.APP, GL = window.GL, R = window.RIG, MR = A.r, MP = MR.P;
  if (!window.THREE || !THREE.OrbitControls || !R) { $('load').textContent = 'The 3D viewer could not load. The checks, parts list and assembly steps on this page still apply.'; return; }
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const RV = R.V, M4 = R.M4, PI = Math.PI, D = PI/180, DS = THREE.DoubleSide;
  const v3 = a => new THREE.Vector3(a[0], a[1], a[2]);
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

  /* ---------- renderer, camera, lights ---------- */
  const stage = $('stage'), cv = $('cv'), lab = $('labels');
  const REN = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true });
  REN.setPixelRatio(Math.min(devicePixelRatio, 2)); REN.shadowMap.enabled = true; REN.shadowMap.type = THREE.PCFSoftShadowMap; REN.localClippingEnabled = true;
  const S = new THREE.Scene();
  const C = new THREE.PerspectiveCamera(35, 1, 0.2, 400);
  const O = new THREE.OrbitControls(C, cv); O.enableDamping = true; O.dampingFactor = 0.08; O.minDistance = 3; O.maxDistance = 110;
  S.add(new THREE.HemisphereLight(0xffffff, 0x6c7590, 0.62));
  const sun = new THREE.DirectionalLight(0xffffff, 0.74); sun.position.set(12, 30, 14); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -34, right: 34, top: 34, bottom: -34, near: 1, far: 100 }); sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.04; S.add(sun);
  const fillL = new THREE.DirectionalLight(0xffffff, 0.3); fillL.position.set(-10, -12, 8); S.add(fillL);
  const gnd = new THREE.Mesh(new THREE.PlaneGeometry(260, 260).rotateX(-PI/2), new THREE.ShadowMaterial({ opacity: 0.13 }));
  gnd.position.y = -9; gnd.receiveShadow = true; S.add(gnd);

  /* ---------- registry: materials and meshes by part ---------- */
  const mats = {}, meshes = {};
  const M = (p, c, o) => { const m = new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.6, metalness: 0 }, o || {})); (mats[p] = mats[p] || []).push(m); return m; };
  function reg(o, p, a) { o.userData.part = p; if (a) o.userData.a = a; o.castShadow = o.receiveShadow = true; (meshes[p] = meshes[p] || []).push(o); return o; }
  function mk(g, m, p, par, pos, a) { const x = new THREE.Mesh(g, m); if (pos) x.position.set(pos[0], pos[1], pos[2]); par.add(x); return reg(x, p, a); }
  const dyn = (m, p, a, par) => mk(new THREE.BufferGeometry(), m, p, par || S, null, a);
  function setGeo(mesh, g) { if (mesh.geometry) mesh.geometry.dispose(); mesh.geometry = g; }

  /* ---------- geometry helpers ---------- */
  const cylZ = (r0, r1, L, n) => new THREE.CylinderGeometry(r1, r0, L, n || 18).rotateX(PI/2);
  const cylY = (r, L, n) => new THREE.CylinderGeometry(r, r, L, n || 18);
  const cylX = (r, L, n) => new THREE.CylinderGeometry(r, r, L, n || 18).rotateZ(PI/2);
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  function rbox(w, h, d, r) {
    const b = Math.min(r, h/2)*0.9, x = w/2 - b, y = d/2 - b, c = Math.max(r - b, 0.02), s = new THREE.Shape();
    s.moveTo(-x + c, -y); s.lineTo(x - c, -y); s.quadraticCurveTo(x, -y, x, -y + c); s.lineTo(x, y - c); s.quadraticCurveTo(x, y, x - c, y); s.lineTo(-x + c, y); s.quadraticCurveTo(-x, y, -x, y - c); s.lineTo(-x, -y + c); s.quadraticCurveTo(-x, -y, -x + c, -y);
    const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(h - 2*b, 0.01), bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 2, curveSegments: 5 }); g.rotateX(PI/2); g.center(); return g;
  }
  const rrect = (w, h, r, n) => { const o = [], q = n || 3; [[1, 1], [-1, 1], [-1, -1], [1, -1]].forEach(([sx, sy], k) => { const cx = sx*(w/2 - r), cy = sy*(h/2 - r), a0 = k*PI/2; for (let i = 0; i <= q; i++) { const a = a0 + i/q*PI/2; o.push([cx + r*Math.cos(a), cy + r*Math.sin(a)]); } }); return o; };
  const circ = (r, n) => { const o = []; for (let i = 0; i < n; i++) { const a = i/n*2*PI; o.push([r*Math.cos(a), r*Math.sin(a)]); } return o; };
  // Sweep a closed 2D profile along a path. Profile x runs along S = T × U, y along U (U is given per point or once).
  function sweep(path, ups, prof, closed, caps) {
    const n = path.length, m = prof.length, P = [], I = [];
    for (let i = 0; i < n; i++) {
      const a = path[closed ? (i - 1 + n) % n : Math.max(0, i - 1)], b = path[closed ? (i + 1) % n : Math.min(n - 1, i + 1)];
      const T = RV.norm(RV.sub(b, a)); let U = Array.isArray(ups[0]) ? ups[i] : ups;
      U = RV.norm(RV.sub(U, RV.sc(T, RV.dot(U, T)))); const X = RV.cross(T, U), p = path[i];
      for (let j = 0; j < m; j++) { const q = prof[j]; P.push(p[0] + X[0]*q[0] + U[0]*q[1], p[1] + X[1]*q[0] + U[1]*q[1], p[2] + X[2]*q[0] + U[2]*q[1]); }
    }
    const NI = closed ? n : n - 1;
    for (let i = 0; i < NI; i++) { const i2 = (i + 1) % n; for (let j = 0; j < m; j++) { const j2 = (j + 1) % m, a = i*m + j, b = i*m + j2, c = i2*m + j, d = i2*m + j2; I.push(a, c, b, b, c, d); } }
    if (caps && !closed) [0, n - 1].forEach((ri, k) => { let cx = 0, cy = 0, cz = 0; for (let j = 0; j < m; j++) { cx += P[3*(ri*m + j)]; cy += P[3*(ri*m + j) + 1]; cz += P[3*(ri*m + j) + 2]; }
      const ci = P.length/3; P.push(cx/m, cy/m, cz/m); for (let j = 0; j < m; j++) { const a = ri*m + j, b = ri*m + (j + 1) % m; if (k) I.push(ci, a, b); else I.push(ci, b, a); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
  }
  // Piecewise-linear curve for tubes along already-smoothed point lists
  class Poly extends THREE.Curve {
    constructor(pts) { super(); this.p = pts.map(v3); this.c = [0]; for (let i = 1; i < this.p.length; i++) this.c.push(this.c[i-1] + this.p[i].distanceTo(this.p[i-1])); this.L = this.c[this.c.length - 1] || 1e-6; }
    getPoint(t, out) { out = out || new THREE.Vector3(); const s = t*this.L; let i = 1; while (i < this.c.length - 1 && this.c[i] < s) i++; const a = this.c[i-1], b = this.c[i], k = b > a ? (s - a)/(b - a) : 0; return out.copy(this.p[i-1]).lerp(this.p[i], clamp(k, 0, 1)); }
  }
  function tubeG(pts, r, radial) { if (pts.length < 2) return new THREE.BufferGeometry(); const c = new Poly(pts); return new THREE.TubeGeometry(c, Math.max(pts.length, Math.min(220, Math.ceil(c.L/0.06))), r, radial || 8, false); }
  // Round a polyline's corners: quadratic arcs of radius r at each interior vertex (limited by the neighbouring segments)
  function fillet(pts, rad) {
    const out = [pts[0]];
    for (let i = 1; i < pts.length - 1; i++) {
      const p = pts[i], a = RV.norm(RV.sub(p, pts[i-1])), b = RV.norm(RV.sub(pts[i+1], p)), th = Math.acos(clamp(RV.dot(a, b), -1, 1));
      if (th < 0.02) { out.push(p); continue; }
      const t = Math.min((Array.isArray(rad) ? rad[i] : rad)*Math.tan(th/2), 0.45*RV.dist(p, pts[i-1]), 0.45*RV.dist(p, pts[i+1]));
      const s = RV.sub(p, RV.sc(a, t)), e = RV.add(p, RV.sc(b, t));
      for (let k = 0; k <= 6; k++) { const u = k/6, w0 = (1-u)*(1-u), w1 = 2*u*(1-u), w2 = u*u; out.push([0, 1, 2].map(j => w0*s[j] + w1*p[j] + w2*e[j])); }
    }
    out.push(pts[pts.length - 1]); return out;
  }
  function catmull(pts, per, closed) { const c = new THREE.CatmullRomCurve3(pts.map(v3), !!closed, 'centripetal'); return c.getPoints(per*pts.length).map(p => [p.x, p.y, p.z]); }
  function gearGeo(z, m, face, bore) {
    const rp = m*z/2, ra = rp + m, rf = rp - 1.25*m, h = PI/z, s = new THREE.Shape();
    for (let i = 0; i < z; i++) { const a0 = i*2*h;
      [[rf, -0.95], [rf, -0.5], [ra, -0.24], [ra, 0.24], [rf, 0.5], [rf, 0.95]].forEach(([r, k], j) => { const a = a0 + k*h, x = r*Math.cos(a), y = r*Math.sin(a); (i === 0 && j === 0) ? s.moveTo(x, y) : s.lineTo(x, y); }); }
    s.closePath(); if (bore) { const hp = new THREE.Path(); hp.absarc(0, 0, bore, 0, 2*PI, true); s.holes.push(hp); }
    return new THREE.ExtrudeGeometry(s, { depth: face, bevelEnabled: false, curveSegments: 3 }).translate(0, 0, -face/2);
  }
  const lathe = (prof, n) => new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[0], p[1])), n || 28); // axis y
  function helix(c, ax, ux, r, turns, pitch, n) { // around centre c, axis ax, starting direction ux
    const vx = RV.cross(ax, ux), o = []; for (let i = 0; i <= n; i++) { const a = i/n*turns*2*PI, z = (i/n - 0.5)*turns*pitch; o.push([0, 1, 2].map(j => c[j] + ax[j]*z + r*(Math.cos(a)*ux[j] + Math.sin(a)*vx[j]))); } return o;
  }

  /* ---------- materials ---------- */
  const SKIN = 0xdcae8b, GLV = 0x3f4658, WEB = 0x262b3b, COB = 0x1240e0, TPU = 0x2f5cf0;
  const mSkin = M('hand', SKIN, { roughness: 0.55 }), mGlove = M('hand', GLV, { roughness: 0.95, side: DS }), mNail = M('hand', 0xeac3b4, { roughness: 0.3 }), mHem = M('hand', 0x2b303e, { roughness: 0.9 });
  const mArm = new THREE.MeshStandardMaterial({ color: SKIN, roughness: 0.55 });
  const mRing = M('rings', TPU, { roughness: 0.5 }), mFoamL = M('rings', 0xc9ccd4, { roughness: 0.95 }), mPtfe = M('rings', 0xf6f6f2, { roughness: 0.3 });
  const mSadW = M('saddle', WEB, { roughness: 0.92, side: DS }), mSadT = M('saddle', TPU, { roughness: 0.5 });
  const mSens = M('sensors', 0xffb000, { roughness: 0.4 }), mLead = M('sensors', 0x22252d, { roughness: 0.6 }), mHook = M('hook', 0xffd23f, { roughness: 0.4 });
  const mLine = M('tendons', 0xff4d2e, { roughness: 0.5 }), mSleeveT = M('tendons', 0xffffff, { roughness: 0.25, transparent: true, opacity: 0.45, depthWrite: false });
  const mRail = M('rail', TPU, { roughness: 0.5, side: DS }), mStrap = M('rail', WEB, { roughness: 0.92, side: DS }), mEye = M('rail', 0xf6f6f2, { roughness: 0.3 });
  const mSplit = M('split', COB, { roughness: 0.45 }), mFoam = M('split', 0x3a3f4d, { roughness: 0.95 });
  const mBr = M('branch', 0x2c2f37, { roughness: 0.38, metalness: 0.1 }), mCapS = M('branch', 0xb9bec8, { metalness: 0.7, roughness: 0.3 }), mClip = M('branch', TPU, { roughness: 0.5, side: DS });
  const mMain = M('main', 0x23262d, { roughness: 0.35, metalness: 0.1 }), mCapM = M('main', 0xb9bec8, { metalness: 0.7, roughness: 0.3 });
  const mCuff = M('cuff', WEB, { roughness: 0.92, side: DS });
  const mSleeve = M('pack', 0x2c303b, { roughness: 0.92, side: DS }), mPStrap = M('pack', WEB, { roughness: 0.9, side: DS }), mCover = M('pack', 0xffffff, { transparent: true, opacity: 0.16, roughness: 0.3, depthWrite: false, side: DS }), mPFoam = M('pack', 0x3a3f4d, { roughness: 0.95, side: DS });
  const mCr = M('cradle', COB, { roughness: 0.45, side: DS });
  const mBat = M('battery', 0x1b1e26, { roughness: 0.6 }), mCell = M('battery', 0xc8ccd6, { roughness: 0.35, metalness: 0.3 }), mWrap = M('battery', 0xf2c230, { roughness: 0.5, transparent: true, opacity: 0.85 }), mXT = M('battery', 0xf5d000, { roughness: 0.45 });
  const mBoard = M('pcb', 0xc4995a, { roughness: 0.75 }), mPico = M('pcb', 0x1f7a4d, { roughness: 0.55 }), mDrv = M('pcb', 0x1d3f9f, { roughness: 0.55 }), mChip = M('pcb', 0x16181d, { roughness: 0.5 }),
        mMux = M('pcb', 0x1c6d3a, { roughness: 0.55 }), mBuck = M('pcb', 0x1b4fbf, { roughness: 0.55 }), mGold = M('pcb', 0xd9b45a, { metalness: 0.8, roughness: 0.3 }), mSilver = M('pcb', 0xcfd3da, { metalness: 0.8, roughness: 0.25 }),
        mHdr = M('pcb', 0x111216, { roughness: 0.6 }), mCapE = M('pcb', 0x2a3c8f, { roughness: 0.4 }), mRes = M('pcb', 0xd8c49a, { roughness: 0.5 }), mMesh = M('pcb', 0x20242e, { roughness: 0.9, transparent: true, opacity: 0.35, depthWrite: false, side: DS }),
        mWr = M('pcb', 0xd03a2a, { roughness: 0.5 }), mWb = M('pcb', 0x1b1d22, { roughness: 0.5 }), mWy = M('pcb', 0xe7b416, { roughness: 0.5 });
  const mServo = M('lock', 0x2f6fd6, { roughness: 0.5 }), mCord = M('lock', 0x11131a, { roughness: 0.6 }), mLev = M('lock', 0xff4d2e, { roughness: 0.5 });
  // Pack module materials: module 0 gets its own set so the section cut can clip it alone.
  function modMats(clip) {
    const o = clip ? { clippingPlanes: [], clipShadows: true } : {}, X = (p, c, e) => M(p, c, Object.assign({}, o, e));
    return {
      can: X('motors', 0xb7bcc5, { metalness: 0.75, roughness: 0.32, side: DS }), mag: X('motors', 0x4a4d55, { roughness: 0.7 }), lam: X('motors', 0x8b9099, { metalness: 0.6, roughness: 0.4 }),
      cu: X('motors', 0xc8742e, { metalness: 0.7, roughness: 0.35 }), endcap: X('motors', 0x1b1e26, { roughness: 0.6, side: DS }), brass: X('motors', 0xd9b45a, { metalness: 0.8, roughness: 0.3 }),
      gear: X('motors', 0xd9a441, { metalness: 0.65, roughness: 0.35 }), plate: X('motors', 0xc0c5cd, { metalness: 0.7, roughness: 0.35, side: DS }),
      shaft: X('spool', 0xd0d4dc, { metalness: 0.85, roughness: 0.22 }), brg: X('spool', 0x9aa0ab, { metalness: 0.7, roughness: 0.28, side: DS }), ball: X('spool', 0xe4e7ec, { metalness: 0.9, roughness: 0.15 }),
      spool: X('spool', COB, { roughness: 0.45, side: DS }), coup: X('spool', 0x3557e8, { roughness: 0.5, side: DS }), pul: X('spool', 0x3557e8, { roughness: 0.45, side: DS }),
      rat: X('lock', 0x8a909c, { metalness: 0.8, roughness: 0.28 }), pawl: X('lock', 0xe3e6ec, { metalness: 0.8, roughness: 0.22 }), spring: X('lock', 0x6f747e, { metalness: 0.8, roughness: 0.3 }),
      yoke: X('yoke', COB, { roughness: 0.45, side: DS }), yb: X('yoke', 0x9aa0ab, { metalness: 0.7, roughness: 0.28 }), fuse: X('yoke', 0xffe2d6, { roughness: 0.5 }), elas: X('yoke', 0x14161b, { roughness: 0.7 }),
      line: X('tendons', 0xff4d2e, { roughness: 0.5 }), cr: X('cradle', COB, { roughness: 0.45, side: DS })
    };
  }
  const MM = [modMats(true), modMats(false)];
  const tensionCol = (m, T, Tref) => { const t = clamp(T/Tref, 0, 1); m.color.setRGB(0.50 + 0.5*t, 0.55 - 0.25*t, 0.64 - 0.46*t); };

  /* ---------- the hand: skinned mesh and glove shell ---------- */
  const H = R.H, NV = R.NV, hpos = new Float32Array(NV*3), hnor = new Float32Array(NV*3), gpos = new Float32Array(NV*3);
  const handG = new THREE.BufferGeometry(); handG.setAttribute('position', new THREE.BufferAttribute(hpos, 3)); handG.setAttribute('normal', new THREE.BufferAttribute(hnor, 3)); handG.setIndex(Array.from(H.idx));
  const hand = mk(handG, mSkin, 'hand', S);
  // Glove region: palm, back, metacarpals, the proximal ~40% of each finger's first segment and of the thumb's.
  const glovedV = new Uint8Array(NV), names = R.names;
  const thumbP = R.B['thumb-phalanx-proximal'], thumbL = RV.dist(R.jointPos(thumbP), R.jointPos(R.B['thumb-phalanx-distal']));
  for (let v = 0; v < NV; v++) {
    let bj = 0, bw = -1; for (let k = 0; k < 4; k++) if (H.sw[4*v+k] > bw) { bw = H.sw[4*v+k]; bj = H.si[4*v+k]; }
    const n = names[bj], p = [H.pos[3*v], H.pos[3*v+1], H.pos[3*v+2]];
    if (n === 'wrist' || n === 'forearm') glovedV[v] = p[2] > -6.75 ? 1 : 0;
    else if (n.endsWith('metacarpal')) glovedV[v] = 1;
    else if (n.endsWith('phalanx-proximal')) { const q = M4.pt(R.restInv[bj], p), f = R.FN.findIndex(x => n.startsWith(x)); const L = f < 0 ? thumbL : R.LEN[f][0]; glovedV[v] = -q[2] < 0.42*L ? 1 : 0; }
  }
  const gIdx = []; for (let i = 0; i < H.idx.length; i += 3) if (glovedV[H.idx[i]] && glovedV[H.idx[i+1]] && glovedV[H.idx[i+2]]) gIdx.push(H.idx[i], H.idx[i+1], H.idx[i+2]);
  const gloveG = new THREE.BufferGeometry(); gloveG.setAttribute('position', new THREE.BufferAttribute(gpos, 3)); gloveG.setAttribute('normal', new THREE.BufferAttribute(hnor, 3)); gloveG.setIndex(gIdx);
  mk(gloveG, mGlove, 'hand', S);

  // One group per bone, driven by the solved world matrices
  const BG = names.map(() => { const g = new THREE.Group(); g.matrixAutoUpdate = false; S.add(g); return g; });
  const ASM = (o, a) => { o.userData.asm = a; return o; }; // parts of one printed or sewn assembly: they may touch or nest
  const dirA = a => [-Math.sin(a), -Math.cos(a)];          // angle a from palmar, + toward local −X (the thumb side)
  // A band that hugs a bone: the convex hull of the skin under it (rest pose), offset out to the band's mid-surface
  const bandPath = (bi, s, hw, off, n) => R.hullSec(bi, s, hw).contour(off, n || 64).map(p => [p[0], p[1], -s]);
  // Thin patch that follows a bone's skin: centred at station s0 and angle a0, arc half-width ha and half-length hl (cm), between offsets o0 and o1
  function patchGeo(bi, s0, a0, ha, hl, o0, o1, nu, nv, disc) {
    const top = [], bot = [];
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      let u = -1 + 2*i/nu, v = -1 + 2*j/nv; if (disc) { const x = u*Math.sqrt(1 - v*v/2), y = v*Math.sqrt(1 - u*u/2); u = x; v = y; }
      const s = s0 + v*hl, Sx = R.hullSec(bi, s, 0.12), r0 = Math.max(0.3, Sx.ray(...dirA(a0)).r), d = dirA(a0 + u*ha/r0), h = Sx.ray(d[0], d[1]);
      const px = Sx.cx + h.r*d[0], py = Sx.cy + h.r*d[1];
      bot.push([px + h.n[0]*o0, py + h.n[1]*o0, -s]); top.push([px + h.n[0]*o1, py + h.n[1]*o1, -s]);
    }
    const P = [], I = [], W = nu + 1, nP = top.length; top.concat(bot).forEach(p => P.push(...p));
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j*W + i, b = a + 1, c = a + W, d = c + 1; I.push(a, b, c, b, d, c, nP + a, nP + c, nP + b, nP + b, nP + c, nP + d); }
    const edge = []; for (let i = 0; i < nu; i++) edge.push([i, i + 1]); for (let j = 0; j < nv; j++) edge.push([j*W + nu, (j + 1)*W + nu]);
    for (let i = nu; i > 0; i--) edge.push([nv*W + i, nv*W + i - 1]); for (let j = nv; j > 0; j--) edge.push([j*W, (j - 1)*W]);
    edge.forEach(([a, b]) => I.push(a, nP + a, b, b, nP + a, nP + b));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
  }
  // Eyelet boss: a rounded block standing on a band, bored along the bone for a PTFE liner (x across, y out of the skin, z along the bone)
  function bossGeo(w, h, d, holeR, holeY) {
    const s = new THREE.Shape(), r = Math.min(0.08, w/2 - 0.01), x0 = -w/2, x1 = w/2;
    s.moveTo(x0, 0); s.lineTo(x1, 0); s.lineTo(x1, h - r); s.quadraticCurveTo(x1, h, x1 - r, h); s.lineTo(x0 + r, h); s.quadraticCurveTo(x0, h, x0, h - r); s.lineTo(x0, 0);
    const hp = new THREE.Path(); hp.absarc(0, holeY, holeR, 0, 2*PI, true); s.holes.push(hp);
    return new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 14 }).translate(0, 0, -d/2);
  }
  // PTFE liner: a tube with flared mouths, inner radius ri (the line runs inside it)
  const linerGeo = (ri, ro, L) => lathe([[ri, -L/2 - 0.02], [ro + 0.03, -L/2 - 0.02], [ro + 0.03, -L/2 + 0.03], [ro, -L/2 + 0.06], [ro, L/2 - 0.06], [ro + 0.03, L/2 - 0.03], [ro + 0.03, L/2 + 0.02], [ri, L/2 + 0.02], [ri, -L/2 - 0.02]], 20).rotateX(PI/2);
  function place(o, bi, s, a, side, off) { // stand o on bone bi's hull at station s, angle a, side, base offset off; returns the hull point and normal
    const S0 = R.hullSec(bi, s, 0.3), d = [-side*Math.sin(a), -Math.cos(a)], h = S0.ray(d[0], d[1]), px = S0.cx + h.r*d[0], py = S0.cy + h.r*d[1];
    o.position.set(px + h.n[0]*off, py + h.n[1]*off, -s); o.rotation.z = Math.atan2(-h.n[0], h.n[1]); return { p: [px, py, -s], n: h.n };
  }
  // hems where the glove ends on each first segment, sewn on the glove's surface
  [0, 1, 2, 3].forEach(f => { const b = R.seg(f)[1], s = 0.42*R.LEN[f][0]; ASM(mk(sweep(bandPath(b, s, 0.15, 0.115), [0, 0, 1], rrect(0.1, 0.26, 0.04, 2), true), mHem, 'hand', BG[b]), 'glove'); });
  ASM(mk(sweep(bandPath(thumbP, 0.42*thumbL, 0.15, 0.115), [0, 0, 1], rrect(0.1, 0.26, 0.04, 2), true), mHem, 'hand', BG[thumbP]), 'glove');
  // nails: thin shells on the back of each fingertip
  function nail(bi, L) { const x = mk(patchGeo(bi, 0.62*L, PI, 0.42, 0.28*L, 0.004, 0.045, 8, 6, true), mNail, 'hand', BG[bi]); x.castShadow = false; }
  [0, 1, 2, 3].forEach(f => nail(R.seg(f)[3], R.LEN[f][2]));
  nail(R.B['thumb-phalanx-distal'], RV.dist(R.jointPos(R.B['thumb-phalanx-distal']), R.jointPos(R.B['thumb-tip'])));

  /* ---------- forearm: lofted from the hand mesh's open wrist rim ---------- */
  const armPos = new Float32Array(R.ARMN*(R.ARM_Z.length + 1)*3), armNor = new Float32Array(armPos.length);
  const armG = new THREE.BufferGeometry(); armG.setAttribute('position', new THREE.BufferAttribute(armPos, 3)); armG.setAttribute('normal', new THREE.BufferAttribute(armNor, 3)); armG.setIndex(R.armIdx);
  const arm = mk(armG, mArm, 'arm', S);
  function updateArm() { R.armLoft(hpos, armPos); R.vnormals(armPos, R.armIdx, armNor); armG.attributes.position.needsUpdate = armG.attributes.normal.needsUpdate = true; armG.computeBoundingSphere(); }
  const armSurf = (t, z, off) => R.armPoint(t, z, off);
  function armBand(z0, z1, off, m, p, n, a) { const N = n || 48; const g = []; for (let j = 0; j <= 3; j++) { const z = z0 + (z1 - z0)*j/3; for (let i = 0; i < N; i++) g.push(armSurf(i/N*2*PI, z, off)); }
    const P = [], I = []; g.forEach(q => P.push(...q)); for (let j = 0; j < 3; j++) for (let i = 0; i < N; i++) { const a0 = j*N + i, b0 = j*N + (i + 1) % N, c0 = a0 + N, d0 = b0 + N; I.push(a0, b0, c0, b0, d0, c0); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setIndex(I); geo.computeVertexNormals(); return mk(geo, m, p, S, null, a); }

  /* ---------- glove hardware on the fingers (static, in bone frames, shaped to the skin) ---------- */
  const RT = R.ROUTE, TAGA = {}, RO = (f, side) => Object.assign({}, RT, RT.over[f + ':' + side] || {}), HW = { rings: [], saddles: [] };
  [0, 1, 2, 3].forEach(f => {
    const s = R.seg(f), L = R.LEN[f];
    // P1 ring: 12 mm TPU band (1 mm wall) on a 0.6 mm foam liner, following the finger's own cross-section
    { const b = s[1], sz = RT.ringU*L[0], a = 'ring' + f;
      HW.rings.push({ b, s: sz, off: 0.16, w: 1.2 });
      ASM(mk(sweep(bandPath(b, sz, 0.7, 0.11), [0, 0, 1], rrect(0.1, 1.2, 0.04, 2), true), mRing, 'rings', BG[b]), a);
      ASM(mk(sweep(bandPath(b, sz, 0.7, 0.03), [0, 0, 1], rrect(0.06, 1.16, 0.02, 1), true), mFoamL, 'rings', BG[b]), a);
      [1, -1].forEach(side => { const ro = RO(f, side), sa = ro.ringU*L[0], hy = ro.eyeOff - 0.06;
        const boss = ASM(mk(bossGeo(0.36, hy + 0.13, 1.3, 0.1, hy), mRing, 'rings', BG[b]), a); place(boss, b, sa, ro.ringA, side, 0.06);
        const ln = ASM(mk(linerGeo(0.05, 0.1, 1.3), mPtfe, 'rings', BG[b]), a); const q = place(ln, b, sa, ro.ringA, side, ro.eyeOff); });
      if (f === 0) TAGA.rings = [BG[b], R.around(b, RT.ringU, PI, 0, 0.8), [0, 1, 0]]; }
    // P2 saddle: 20 mm hook-and-loop band, TPU tabs with a post each for the line's three turns, hook-load sensor under the band
    { const b = s[2], sz = RT.saddleU*L[1], a = 'saddle' + f;
      HW.saddles.push({ b, s: sz, off: 0.13, w: 2.0 });
      ASM(mk(sweep(bandPath(b, sz, 1.08, 0.085), [0, 0, 1], rrect(0.09, 2.0, 0.04, 2), true), mSadW, 'saddle', BG[b]), a);
      [1, -1].forEach(side => { const ro = RO(f, side), sa = ro.saddleU*L[1];
        const tab = ASM(mk(rbox(0.34, ro.eyeOff - 0.04, 0.95, 0.08).translate(0, (ro.eyeOff - 0.04)/2, 0), mSadT, 'saddle', BG[b]), a); place(tab, b, sa, ro.saddleA, side, 0.04);
        const post = ASM(mk(cylY(0.075, 0.34, 14).translate(0, 0.17, 0), mPtfe, 'saddle', BG[b]), a); place(post, b, sa, ro.saddleA, side, ro.eyeOff); });
      ASM(mk(patchGeo(b, 0.5*L[1], 0, 0.3, 0.38, 0.004, 0.036, 8, 6), mHook, 'hook', BG[b]), a);
      if (f === 1) { TAGA.saddle = [BG[b], R.around(b, RT.saddleU, PI, 0, 0.8), [0, 1, 0]]; TAGA.hook = [BG[b], R.around(b, 0.5, 0, 0, 0.9), [0, -1, 0]]; } }
    // fingertip force sensor: a thin disc that follows the fingertip pad
    { const b = s[3]; mk(patchGeo(b, 0.55*L[2], 0, 0.36, 0.36, 0.004, 0.034, 10, 10, true), mSens, 'sensors', BG[b]); if (f === 2) TAGA.sensors = [BG[b], R.around(b, 0.55, 0, 0, 0.9), [0, -1, 0]]; }
    // TPU pulley pad at the finger base, under each sleeved line where it bends over the skin
    [1, -1].forEach(side => { const b = s[1]; ASM(mk(patchGeo(b, 0.36*L[0], side*1.0, 0.4, 0.55, 0.07, 0.128, 8, 8), mRing, 'rings', BG[b]), 'pad' + f + side); });
  });
  // split block on the middle metacarpal, on a foam pad whose underside follows the back of the hand
  const SPB = R.seg(1)[0]; let splitBlock;
  { const sp = RT.split, Lm = R.metaLen(1), zc = -(Lm*sp.u), yb = R.splitBase(), nx = 18, nz = 6, P = [], I = [];
    for (let k = 0; k < 2; k++) for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const x = -sp.wid/2 + sp.wid*i/nx, z = zc - sp.len/2 + sp.len*j/nz; P.push(x, k ? yb - 0.002 : R.skinY(SPB, x, z, 1) + 0.03, z); }
    const W1 = nx + 1, nP = W1*(nz + 1);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j*W1 + i, b = a + 1, c = a + W1, d = c + 1; I.push(a, c, b, b, c, d, nP + a, nP + b, nP + c, nP + b, nP + d, nP + c); }
    const rimI = []; for (let i = 0; i < nx; i++) rimI.push([i, i + 1]); for (let j = 0; j < nz; j++) rimI.push([j*W1 + nx, (j + 1)*W1 + nx]); for (let i = nx; i > 0; i--) rimI.push([nz*W1 + i, nz*W1 + i - 1]); for (let j = nz; j > 0; j--) rimI.push([j*W1, (j - 1)*W1]);
    rimI.forEach(([a, b]) => I.push(a, b, nP + a, b, nP + b, nP + a));
    const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); pg.setIndex(I); pg.computeVertexNormals();
    ASM(mk(pg, mFoam, 'split', BG[SPB]), 'split');
    splitBlock = ASM(mk(rbox(sp.wid, sp.h, sp.len, 0.2), mSplit, 'split', BG[SPB], [0, yb + sp.h/2, zc]), 'split');
    for (let f = 0; f < 4; f++) { const a = R.splitLocal(f, 0); ASM(mk(cylZ(0.27, 0.27, 0.16, 14), mCapM, 'main', BG[SPB], [a[0], a[1], a[2] + 0.08]), 'main' + f);
      [1, -1].forEach(sd => { const b = R.splitLocal(f, 1, sd); ASM(mk(cylZ(0.18, 0.18, 0.12, 12), mCapS, 'branch', BG[SPB], [b[0], b[1], b[2] - 0.06]), 'br' + (f*2 + (sd > 0 ? 0 : 1))); }); }
    TAGA.split = [BG[SPB], [0, yb + 1.5, zc], [0, 1, 0]]; }
  mNail.side = mSens.side = mHook.side = mFoam.side = DS;

  /* ---------- dynamic hand parts (rebuilt every pose) ---------- */
  const brMesh = [], brCaps = [], lineMesh = [], sleeveMesh = [], eyeMesh = [], leadMesh = [];
  for (let k = 0; k < 8; k++) {
    brMesh.push(ASM(dyn(mBr, 'branch'), 'br' + k)); brCaps.push(ASM(mk(cylZ(0.18, 0.18, 0.14, 12), mCapS, 'branch', S), 'br' + k));
    lineMesh.push(ASM(dyn(mLine, 'tendons'), 'ln' + k)); sleeveMesh.push(ASM(dyn(mSleeveT, 'tendons'), 'ln' + k)); eyeMesh.push(ASM(mk(new THREE.TorusGeometry(0.11, 0.035, 6, 14), mEye, 'rail', S), 'ln' + k));
  }
  sleeveMesh.forEach(m => m.castShadow = false);
  const mainMesh = [0, 1, 2, 3].map(f => ASM(dyn(mMain, 'main'), 'main' + f)), mainCaps = [0, 1, 2, 3].map(f => ASM(mk(cylZ(0.28, 0.28, 0.2, 14), mCapM, 'main', S), 'main' + f));
  const railMesh = dyn(mRail, 'rail'), strapMesh = dyn(mStrap, 'rail'), clipMesh = [dyn(mClip, 'branch'), dyn(mClip, 'branch')], tethMesh = [dyn(mCuff, 'cuff'), dyn(mCuff, 'cuff')];
  for (let f = 0; f < 4; f++) leadMesh.push(dyn(mLead, 'sensors'));
  const bundleMesh = dyn(mLead, 'sensors'), connMesh = mk(rbox(1.0, 0.45, 0.7, 0.1), mLead, 'sensors', S), cuff = dyn(mCuff, 'cuff');
  TAGA.cuff = [S, armSurf(-1.45, -7.0, 1.0), [-1, 0.2, 0]];
  // dominant bone of each skin vertex (for sections that leave out the fingers or thumb)
  const DOM = new Int32Array(NV); for (let v = 0; v < NV; v++) { let bj = 0, bw = -1; for (let k = 0; k < 4; k++) if (H.sw[4*v+k] > bw) { bw = H.sw[4*v+k]; bj = H.si[4*v+k]; } DOM[v] = bj; }
  const PHAL = new Uint8Array(NV); for (let v = 0; v < NV; v++) { const n = names[DOM[v]]; PHAL[v] = /phalanx|tip/.test(n) ? 1 : 0; }
  // points where the posed skin (and forearm) crosses a plane, in the plane's (U, V) coordinates
  function sectionPts(P0, N, U, Vv, out, useArm) {
    const add = (Pp, I, skip) => { for (let t = 0; t < I.length; t += 3) { const ids = [I[t], I[t+1], I[t+2]]; if (skip && (skip[ids[0]] || skip[ids[1]] || skip[ids[2]])) continue;
      const d = ids.map(i => (Pp[3*i] - P0[0])*N[0] + (Pp[3*i+1] - P0[1])*N[1] + (Pp[3*i+2] - P0[2])*N[2]);
      for (let e = 0; e < 3; e++) { const i = ids[e], j = ids[(e + 1) % 3], di = d[e], dj = d[(e + 1) % 3]; if ((di > 0) === (dj > 0)) continue; const t2 = di/(di - dj);
        const p = [0, 1, 2].map(k => Pp[3*i+k] + (Pp[3*j+k] - Pp[3*i+k])*t2 - P0[k]); out.push([RV.dot(p, U), RV.dot(p, Vv)]); } } };
    add(hpos, H.idx, PHAL); if (useArm) add(armPos, R.armIdx, null); return out;
  }
  // a band around a section hull: loop in 3D at offset off (cm) from the hull, in plane (P0, U, V)
  const loop3 = (hl, off, P0, U, Vv, n) => hl.contour(off, n || 72).map(([u, v]) => RV.add(P0, RV.add(RV.sc(U, u), RV.sc(Vv, v))));
  // a closed solid from deep inside the body out to a band's outer surface, so routing goes over the band, never under it
  function filledBand(outer, centre, U, w) {
    const n = outer.length, inner = outer.map(p => RV.add(centre, RV.sc(RV.sub(p, centre), 0.35))), P = [], I = [];
    [outer, inner].forEach(L => L.forEach(p => { P.push(...RV.add(p, RV.sc(U, w/2))); P.push(...RV.sub(p, RV.sc(U, w/2))); }));
    const o = i => 2*(i % n), q = i => 2*n + 2*(i % n);
    for (let i = 0; i < n; i++) { const a = o(i), b = o(i + 1), c = q(i), d = q(i + 1);
      I.push(a, b, a + 1, b, b + 1, a + 1); I.push(c, c + 1, d, d, c + 1, d + 1); I.push(a, c, b, b, c, d); I.push(a + 1, b + 1, c + 1, b + 1, d + 1, c + 1); }
    const Pa = new Float32Array(P), N = R.vnormals(Pa, I);
    let far = 0; for (let i = 1; i < n; i++) if (RV.dist(outer[i], centre) > RV.dist(outer[far], centre)) far = i;
    const k = o(far), nn = [N[3*k], N[3*k+1], N[3*k+2]]; if (RV.dot(nn, RV.sub(outer[far], centre)) < 0) for (let i = 0; i < N.length; i++) N[i] = -N[i];
    return { P: Pa, N, I };
  }
  const centroid = L => RV.sc(L.reduce((a, p) => RV.add(a, p), [0, 0, 0]), 1/L.length);
  // bone-frame band (ring, saddle) as a filled solid in world space for this pose
  function worldBand(bd, Wm) { const loc = bandPath(bd.b, bd.s, bd.w/2 + 0.08, bd.off, 40).map(p => M4.pt(Wm[bd.b], p)), ax = RV.norm(M4.dir(Wm[bd.b], [0, 0, 1])); return filledBand(loc, M4.pt(Wm[bd.b], [0, 0, -bd.s]), ax, bd.w); }
  const lastPaths = {};

  /* ---------- forearm pack: four printed spool modules on a curved cradle (matches the 3D Builds model) ---------- */
  const PK = R.PACK, FOAM = PK.foam;
  armBand(-7.85, -29.0, 0.1, mSleeve, 'pack', 56);
  armBand(-7.8, -8.3, 0.17, mPStrap, 'pack', 56); armBand(-19.2, -19.8, 0.17, mPStrap, 'pack', 56); armBand(-28.0, -28.6, 0.17, mPStrap, 'pack', 56);
  const TA = [0, 1, 2, 3].map(R.modAngle), T0 = Math.max(...TA) + 0.3, T1 = Math.min(...TA) - 0.3;
  function arcPlate(t0, t1, z0, z1, off, th, m, p) { const N = 28, P = [], I = [];
    for (let k = 0; k < 2; k++) for (let j = 0; j <= 1; j++) for (let i = 0; i <= N; i++) P.push(...armSurf(t0 + (t1 - t0)*i/N, j ? z1 : z0, off + k*th));
    const W1 = N + 1, F = 2*W1;
    for (let i = 0; i < N; i++) { const a = i, b = i + 1, c = i + W1, d = c + 1; I.push(a, b, c, b, d, c, F + a, F + c, F + b, F + b, F + c, F + d); }
    for (let i = 0; i < N; i++) { [[i, i + 1], [W1 + i + 1, W1 + i]].forEach(([a, b]) => I.push(a, F + a, b, b, F + a, F + b)); }
    [[0, W1], [W1 + N, N]].forEach(([a, b]) => I.push(a, F + a, b, b, F + a, F + b));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return mk(g, m, p, S); }
  ASM(arcPlate(T0 + 0.06, T1 - 0.06, PK.zR - 0.1, PK.zF + 0.1, 0.12, FOAM - 0.12, mPFoam, 'pack'), 'foam');
  const MODL = PK.zF - PK.zR, YB0 = 0.15;                       // module length 10.5 cm; modules stand on a 1.5 mm cradle plate
  ASM(arcPlate(T0 + 0.02, T1 - 0.02, PK.zR - 0.05, PK.zF + 0.05, FOAM, 0.15, mCr, 'cradle'), 'cradle');
  // module frame: origin on the cradle surface at the rear of the module, z' along the forearm, y' out of the skin, x' toward the thumb
  function frameAt(t, z0, z1, off) {
    const B0 = armSurf(t, z0, off), F0 = armSurf(t, z1, off), Z = RV.norm(RV.sub(F0, B0)), N0 = R.armNormal(t, (z0 + z1)/2), Y = RV.norm(RV.sub(N0, RV.sc(Z, RV.dot(N0, Z)))), X = RV.cross(Y, Z);
    const g = new THREE.Group(), m = new THREE.Matrix4().makeBasis(v3(X), v3(Y), v3(Z)); g.quaternion.setFromRotationMatrix(m); g.position.set(B0[0], B0[1], B0[2]); S.add(g); g.updateMatrixWorld(true); return g;
  }
  const zW = zp => PK.zR + zp;
  const RE = MR.re/10, Y_AX = YB0 + 0.9, Y_CH = YB0 + 2.25, Z_SP = 1.2, Z_RAT = 0.6, Z_MID = 1.95, Z_GB = 2.05, Z_FRONT = MODL - 0.9, Z_BACK = 2.3, Z_PORT = MODL;
  const PUL = { x: RE, y: YB0 + 1.85, z: 2.6, r: 0.4 }, PAWL = { x: -0.56, y: YB0 + 1.77, z: Z_RAT };
  // printed ratchet: 16 teeth, tip radius 6.5 mm, root 5.2 mm, 5 mm face (radial face leading, sloped back)
  const ratchetGeo = (() => { const s = new THREE.Shape(), n = 16, rt = 0.65, rr = 0.52;
    for (let i = 0; i < n; i++) { const a0 = i/n*2*PI, a1 = (i + 0.82)/n*2*PI, a2 = (i + 1)/n*2*PI; const pts = [[rr, a0], [rt, a1], [rr, a1 + 0.001], [rr, a2 - 0.001]];
      pts.forEach(([r, a], j) => { const x = r*Math.cos(a), y = r*Math.sin(a); (i === 0 && j === 0) ? s.moveTo(x, y) : s.lineTo(x, y); }); }
    s.closePath(); const h = new THREE.Path(); h.absarc(0, 0, 0.16, 0, 2*PI, true); s.holes.push(h); return new THREE.ExtrudeGeometry(s, { depth: 0.5, bevelEnabled: false, curveSegments: 4 }).translate(0, 0, -0.25); })();
  const spoolGeo = lathe([[0.16, -0.42], [0.45, -0.42], [0.45, -0.32], [RE - 0.03, -0.3], [RE - 0.03, 0.3], [0.45, 0.32], [0.45, 0.4], [0.2, 0.42], [0.2, 0.84], [0.16, 0.84], [0.16, -0.42]], 30).rotateX(PI/2);
  // N20 motor outlines: 12 mm wide, 10 mm tall (round sides, flat top and bottom)
  function dShape(w, h, sc) { const r = w/2*sc, hh = h/2*sc, t0 = Math.asin(Math.min(1, hh/r)), s = new THREE.Shape(); s.moveTo(r*Math.cos(t0), hh); s.lineTo(-r*Math.cos(t0), hh); s.absarc(0, 0, r, PI - t0, PI + t0, false); s.lineTo(r*Math.cos(t0), -hh); s.absarc(0, 0, r, -t0, t0, false); return s; }
  const canG = new THREE.ExtrudeGeometry((() => { const s = dShape(1.2, 1.0, 1); s.holes.push(new THREE.Path(dShape(1.2, 1.0, 0.92).getPoints(24).reverse())); return s; })(), { depth: 1.5, bevelEnabled: false, curveSegments: 16 });
  const rotorG = new THREE.ExtrudeGeometry((() => { const s = new THREE.Shape(); for (let i = 0; i < 3; i++) { const a = i/3*2*PI; [[0.07, -0.06], [0.28, -0.06], [0.28, -0.25], [0.38, -0.23], [0.4, 0], [0.38, 0.23], [0.28, 0.25], [0.28, 0.06], [0.07, 0.06]].forEach(([x, y], j) => { const X = x*Math.cos(a) - y*Math.sin(a), Y = x*Math.sin(a) + y*Math.cos(a); (i === 0 && j === 0) ? s.moveTo(X, Y) : s.lineTo(X, Y); }); } s.closePath(); return s; })(), { depth: 0.8, bevelEnabled: false });
  // printed pawl: pivot boss, arm to a tip shaped to the tooth face, tail rising for the release cord (x across, y up, in the module's x'y' plane)
  const pawlG = new THREE.ExtrudeGeometry((() => { const s = new THREE.Shape(); [[-0.12, -0.1], [0.32, -0.26], [0.52, -0.3], [0.54, -0.2], [0.12, 0.1], [0.1, 0.62], [-0.1, 0.62]].forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); s.closePath();
    const h1 = new THREE.Path(); h1.absarc(0, 0, 0.11, 0, 2*PI, true); s.holes.push(h1); const h2 = new THREE.Path(); h2.absarc(0, 0.52, 0.045, 0, 2*PI, true); s.holes.push(h2); return s; })(), { depth: 0.46, bevelEnabled: false }).translate(0, 0, -0.23);
  const modules = [];
  function buildModule(f) {
    const ms = MM[R.SLOT[f] === 0 ? 0 : 1], t = TA[f], g = frameAt(t, PK.zR, PK.zF, FOAM + 0.15), ex = [], A_ = s => s + f;
    const part = (obj, d) => { ex.push({ o: obj, base: obj.position.clone(), d: new THREE.Vector3(...d) }); return obj; };
    const grp = (pos, d, asm) => { const q = new THREE.Group(); q.position.set(...pos); g.add(q); if (asm) q.userData.asm = asm; return part(q, d); };
    const ezs = zc => (zc - 4.4)*0.9;
    // printed frame (one PETG part): base, rear cap with the steel pin, mid wall carrying the spool journal, side walls, channel floor, front wall with the housing port
    const fr = grp([0, 0, 0], [0, -0.6, 0], A_('frame'));
    mk(box(1.4, 0.2, MODL), ms.cr, 'cradle', fr, [0, 0.1, MODL/2]);
    mk(box(0.9, 1.6, 0.25), ms.cr, 'cradle', fr, [0, YB0 + 0.8, 0.125]);                              // rear cap
    mk(box(0.3, 1.9, 0.1), ms.cr, 'cradle', fr, [-0.56, YB0 + 0.95, 0.3]);                            // pawl-screw bracket on the rear cap, behind the pawl
    { const s = new THREE.Shape(); s.moveTo(-0.62, 0.0); s.lineTo(-0.56, 0.0); s.lineTo(-0.56, 0.18); s.lineTo(-0.34, 0.18); s.lineTo(-0.34, 0.0); s.lineTo(0.34, 0.0); s.lineTo(0.34, 0.18); s.lineTo(0.56, 0.18); s.lineTo(0.56, 0.0); s.lineTo(0.62, 0.0); s.lineTo(0.62, 1.45); s.lineTo(-0.62, 1.45); s.lineTo(-0.62, 0); const h = new THREE.Path(); h.absarc(0, 0.9, 0.22, 0, 2*PI, true); s.holes.push(h);
      mk(new THREE.ExtrudeGeometry(s, { depth: 0.2, bevelEnabled: false, curveSegments: 16 }), ms.cr, 'cradle', fr, [0, YB0, Z_MID - 0.1]); }  // mid wall, bored for the journal
    [-1, 1].forEach(sx => mk(box(0.08, 2.75, MODL - Z_GB - 0.02), ms.cr, 'cradle', fr, [sx*0.66, YB0 + 1.375, (Z_GB + MODL)/2]));  // side walls
    mk(box(1.24, 0.1, MODL - 3.15 - 0.25), ms.cr, 'cradle', fr, [0, YB0 + 1.55, (3.15 + MODL - 0.25)/2]);  // yoke channel floor
    { const s = new THREE.Shape(); s.moveTo(-0.62, 0); s.lineTo(0.62, 0); s.lineTo(0.62, 2.75); s.lineTo(-0.62, 2.75); s.lineTo(-0.62, 0); const h = new THREE.Path(); h.absarc(0, Y_CH - YB0, 0.12, 0, 2*PI, true); s.holes.push(h);
      mk(new THREE.ExtrudeGeometry(s, { depth: 0.25, bevelEnabled: false, curveSegments: 14 }), ms.cr, 'cradle', fr, [0, YB0, MODL - 0.25]); }  // front wall with the port
    mk(box(1.24, 0.2, 0.3), ms.cr, 'cradle', fr, [0, YB0 + 0.1, 4.95]);                               // motor stop under the end cap
    // steel pin (bought, 3 × 12 mm) from the rear cap into the spool
    const pin = grp([0, Y_AX, 0.7], [0, 0, -0.6], A_('spool')); mk(cylZ(0.15, 0.15, 1.2, 12), ms.shaft, 'spool', pin);
    // printed spool: ratchet, drum with flanges, journal; it turns on the pin and is driven by the motor's D-shaft
    const spG = grp([0, Y_AX, Z_SP], [0, 0, ezs(Z_SP) - 0.2], A_('spool')); const spR = new THREE.Group(); spG.add(spR);
    mk(spoolGeo, ms.spool, 'spool', spR); mk(ratchetGeo, ms.rat, 'lock', spR, [0, 0, Z_RAT - Z_SP]);
    // N20 gearmotor (bought): gearbox against the mid wall, can, end cap; inside: magnets, armature, commutator, brushes
    const mtG = grp([0, Y_AX, Z_GB], [0, 0.0, 2.6], A_('motor'));
    mk(box(1.2, 1.0, 0.9).translate(0, 0, 0.45), ms.plate, 'motors', mtG);
    [0.2, 0.42, 0.64].forEach(z => mk(cylZ(0.42, 0.42, 0.04, 20), ms.gear, 'motors', mtG, [0, 0, z]));
    mk(cylZ(0.15, 0.15, 0.6, 10).translate(0, 0, -0.3), ms.shaft, 'motors', mtG);                  // output D-shaft into the spool
    const can = new THREE.Group(); can.position.z = 0.9; mtG.add(can); mk(canG, ms.can, 'motors', can);
    [1, -1].forEach(sx => { const sh = new THREE.Shape(); sh.absarc(0, 0, 0.545, sx > 0 ? -0.7 : PI - 0.7, sx > 0 ? 0.7 : PI + 0.7, false); sh.absarc(0, 0, 0.45, sx > 0 ? 0.7 : PI + 0.7, sx > 0 ? -0.7 : PI - 0.7, true);
      mk(new THREE.ExtrudeGeometry(sh, { depth: 1.1, bevelEnabled: false, curveSegments: 10 }), ms.mag, 'motors', can, [0, 0, 0.2]); });
    const rotG = new THREE.Group(); rotG.position.z = 0.25; can.add(rotG); part(rotG, [0, 0, 1.4]);
    mk(rotorG, ms.lam, 'motors', rotG); for (let i = 0; i < 3; i++) { const a = i/3*2*PI + PI/3, w = mk(box(0.12, 0.16, 0.8), ms.cu, 'motors', rotG, [0.17*Math.cos(a), 0.17*Math.sin(a), 0.4]); w.rotation.z = a; }
    mk(cylZ(0.12, 0.12, 0.14, 12), ms.cu, 'motors', rotG, [0, 0, 0.92]); mk(cylZ(0.05, 0.05, 1.3, 8), ms.shaft, 'motors', rotG, [0, 0, 0.45]);
    const ec = new THREE.Group(); ec.position.z = 1.5; can.add(ec); part(ec, [0, 0, 2.2]);
    mk(new THREE.ExtrudeGeometry(dShape(1.2, 1.0, 1), { depth: 0.4, bevelEnabled: false, curveSegments: 16 }), ms.endcap, 'motors', ec);
    [1, -1].forEach(sx => mk(box(0.12, 0.05, 0.25), ms.brass, 'motors', ec, [sx*0.28, 0.25, 0.52]));
    // printed pulley on an M2 screw across the side walls: carries the line from the drum up to the channel
    const puG = grp([PUL.x, PUL.y, PUL.z], [0, 0.9, ezs(PUL.z)], A_('pulley')); const pulRot = new THREE.Group(); puG.add(pulRot);
    mk(lathe([[0.1, -0.13], [0.4, -0.13], [0.4, -0.09], [0.33, -0.04], [0.33, 0.04], [0.4, 0.09], [0.4, 0.13], [0.1, 0.13], [0.1, -0.13]], 26).rotateZ(PI/2), ms.pul, 'spool', pulRot);
    mk(cylX(0.08, 1.4 - 0.04, 8), ms.shaft, 'spool', puG, [-PUL.x, 0, 0]);
    // yoke slider (printed) with a 683ZZ bearing lying flat on an M3 bolt, at the line height
    const ykG = grp([0, Y_CH, 6], [0, 1.4, 0], A_('yoke'));
    mk(box(1.1, 0.12, 1.2), ms.yoke, 'yoke', ykG, [0, 0.33, -0.05]); mk(box(1.1, 0.12, 1.2), ms.yoke, 'yoke', ykG, [0, -0.33, -0.05]); mk(box(1.1, 0.54, 0.18), ms.yoke, 'yoke', ykG, [0, 0, -0.56]);
    const ykB = new THREE.Group(); ykG.add(ykB); mk(lathe([[0.16, -0.13], [0.35, -0.13], [0.35, 0.13], [0.16, 0.13], [0.16, -0.13]], 24), ms.yb, 'yoke', ykB); mk(box(0.05, 0.03, 0.15), ms.yoke, 'yoke', ykB, [0.3, 0.14, 0]);
    mk(cylY(0.15, 0.78, 10), ms.shaft, 'yoke', ykG);
    mk(cylX(0.06, 0.5, 8), ms.shaft, 'yoke', ykG, [0.12, 0, -0.72]);                                  // stainless split pin: the emergency release
    // printed pawl on an M2 pivot screw from the rear cap, held on the teeth by a torsion spring
    const pwG = grp([PAWL.x, PAWL.y, PAWL.z], [0, 0.95, -0.3], A_('pawl')); const pwR = new THREE.Group(); pwG.add(pwR);
    mk(pawlG, ms.pawl, 'lock', pwR); mk(tubeG(helix([0, 0, 0], [0, 0, 1], [1, 0, 0], 0.15, 2.5, 0.06, 50), 0.016, 5), ms.spring, 'lock', pwG, [0, 0, 0.36]);
    mk(cylZ(0.1, 0.1, 1.0, 8), ms.shaft, 'lock', pwG, [0, 0, -0.1]);
    // lines: spool wraps, rise over the pulley, run to the yoke's split pin, branch loop round the yoke bearing, return elastic
    const L = { wrap: dyn(ms.line, 'tendons', 'main', g), run: dyn(ms.line, 'tendons', 'main', g), fuse: dyn(ms.fuse, 'yoke', null, g), loop: dyn(ms.line, 'tendons', 'main', g), elas: dyn(ms.elas, 'yoke', null, g) };
    modules.push({ f, g, ms, ex, spG, spR, ratG: spR, puG, pulRot, ykG, ykB, pwR, pwG, L, t });
  }
  [0, 1, 2, 3].forEach(buildModule);
  function moduleLines(m, yokeZ, wound, slide) {
    const sp = m.spG.position, pu = m.puG.position, yk = m.ykG.position;
    const turns = 3 + wound/(2*PI*RE*10), zA = sp.z - 0.26, zL = zA + Math.min(0.5, turns*0.062), th = turns*2*PI;
    const wr = helix([0, sp.y, zA + turns*0.031], [0, 0, 1], [Math.cos(-th), Math.sin(-th), 0], RE, turns, 0.062, Math.ceil(turns*20));
    setGeo(m.L.wrap, tubeG(wr, 0.03, 5));
    const up = [[RE, sp.y, zL]]; for (let k = 0; k <= 10; k++) { const a = -PI/2 + k/10*PI, q = [RE, pu.y + 0.375*Math.sin(a + PI), pu.z + 0.375*Math.cos(a + PI)]; if (k >= 3) up.push(q); }
    up.push([RE, Y_CH, pu.z + 0.4], [0.12, yk.y, yk.z - 1.05]);
    setGeo(m.L.run, tubeG(up, 0.03, 5));
    setGeo(m.L.fuse, tubeG([[0.12, yk.y, yk.z - 1.05], [0.12, yk.y, yk.z - 0.76]], 0.022, 5));
    const lp = [[-0.05, Y_CH, Z_PORT + 0.05], [-0.38, yk.y, yk.z]]; for (let k = 1; k < 12; k++) { const a = PI - k/12*PI; lp.push([0.38*Math.cos(a), yk.y, yk.z - 0.38*Math.sin(a)]); } lp.push([0.38, yk.y, yk.z], [0.05, Y_CH, Z_PORT + 0.05]);
    setGeo(m.L.loop, tubeG(lp, 0.03, 5));
    setGeo(m.L.elas, tubeG([[-0.4, yk.y - 0.25, yk.z - 0.6], [-0.4, YB0 + 1.7, Z_BACK + 0.2]], 0.028, 5));
    m.spR.rotation.z = -wound/(RE*10); m.pulRot.rotation.x = wound/(PUL.r*10); m.ykB.rotation.y = slide/(0.38*10);
  }
  // cover in two halves (thumb side, little-finger side), 3 mm clear of every module
  const cover = (() => { const N = 36, Mz = 12, P = [], I = [], lift = FOAM + 0.15 + 2.75 + YB0 + 0.35;
    for (let j = 0; j <= Mz; j++) for (let i = 0; i <= N; i++) { const u = i/N, t = T0 + 0.1 - (T0 - T1 + 0.2)*u, z = PK.zR - 0.2 + (MODL + 0.45)*j/Mz, e = Math.min(1, Math.min(u, 1 - u)/0.06);
      P.push(...armSurf(t, z, FOAM + 0.1 + (lift - FOAM - 0.1)*Math.sin(e*PI/2))); }
    for (let j = 0; j < Mz; j++) for (let i = 0; i < N; i++) { const a = j*(N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1; I.push(a, c, b, b, c, d); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const x = mk(g, mCover, 'pack', S); x.userData.glass = 1; x.castShadow = false; return x; })();
  // servo beside the rear of the cradle on the little-finger side, lever ahead of it, release cord through the four pawl tails
  const svF = frameAt(T1 - 0.5, PK.zR - 0.9, PK.zR + 1.1, FOAM);
  svF.userData.asm = 'servo'; mk(rbox(1.22, 1.15, 2.27, 0.12), mServo, 'lock', svF, [0, 0.6, 0.95]); mk(box(1.22, 0.12, 3.2), mServo, 'lock', svF, [0, 0.95, 0.95]); mk(cylY(0.25, 0.3, 14), mServo, 'lock', svF, [0, 1.3, 1.5]);
  const horn = new THREE.Group(); horn.position.set(0, 1.47, 1.5); svF.add(horn); mk(box(1.4, 0.08, 0.3), mLev, 'lock', horn, [-0.5, 0, 0]);
  const lvF = frameAt(T1 - 0.5, PK.zR + 2.0, PK.zR + 3.8, FOAM); lvF.userData.asm = 'lever';
  mk(box(0.5, 0.35, 0.6), mCr, 'cradle', lvF, [0, 0.18, 0.6]);
  const lever = new THREE.Group(); lever.position.set(0, 0.42, 0.6); lvF.add(lever); mk(rbox(0.34, 0.3, 1.5, 0.08), mLev, 'lock', lever, [0, 0.15, 0.55]);
  const cordMesh = [dyn(mCord, 'lock'), dyn(mCord, 'lock'), dyn(mCord, 'lock')]; cordMesh[1].userData.asm = 'lever'; cordMesh[2].userData.asm = 'servo';
  const wireMesh = [0, 1, 2, 3].map(() => [dyn(mWr, 'pcb'), dyn(mWb, 'pcb')]);

  /* ---------- electronics stack (back of the forearm, behind the pack) and battery (thumb side) ---------- */
  const TE = 0.04, TB = 1.52, ZE = -24.0, ZB = -12.9;
  const ef = frameAt(TE, ZE - 4.6, ZE + 4.6, 0.14), eLayers = [];
  const layer = (lift, asm) => { const q = new THREE.Group(); q.userData.asm = asm; ef.add(q); eLayers.push({ o: q, lift }); return q; };
  { const L0 = layer(0, 'tray'), L1 = layer(0, 'board'), L2 = layer(1.1, 'board'), L3 = layer(2.3, 'pico'), L4 = layer(3.7, 'pocket'), L5 = layer(4.6, 'power');
    const Y0 = 0.12, YB = Y0 + 0.36, ZC = 4.6;                                  // board top at YB; board runs z' 0.1 → 9.1
    mk(rbox(4.6, 0.2, 9.4, 0.08), mPFoam, 'pcb', L0, [0, 0.1, ZC]);             // foam under the board
    mk(box(4.2, 0.16, 9.0), mBoard, 'pcb', L1, [0, Y0 + 0.2 + 0.0, ZC]);        // 42 × 90 mm perfboard
    const holes = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.025, 0.025, 0.02, 6), mHdr, 16*35), mt = new THREE.Matrix4(); let k = 0;
    for (let i = 0; i < 16; i++) for (let j = 0; j < 35; j++) { mt.makeTranslation(-1.905 + i*0.254, Y0 + 0.29, ZC - 4.32 + j*0.254); holes.setMatrixAt(k++, mt); }
    L1.add(holes); reg(holes, 'pcb');
    // female headers for the Pico (two 20-pin rows, 17.8 mm apart) and, between them under the Pico, the two DRV8833 carriers
    const PZ = 2.75;                                                            // Pico centre along the board
    [-0.889, 0.889].forEach(x => mk(box(0.25, 0.85, 5.08), mHdr, 'pcb', L2, [x, YB + 0.425, PZ]));
    [1.75, 3.75].forEach(z => { mk(box(1.27, 0.16, 1.52), mDrv, 'pcb', L2, [0, YB + 0.26, z]); mk(box(0.4, 0.1, 0.5), mChip, 'pcb', L2, [0, YB + 0.39, z]);
      [-0.2, 0.2].forEach(dz => mk(box(0.32, 0.06, 0.16), mChip, 'pcb', L2, [0.42, YB + 0.37, z + dz]));           // 1206 sense resistors
      for (let p = 0; p < 6; p++) mk(box(0.06, 0.18, 0.06), mGold, 'pcb', L2, [-0.5, YB + 0.09, z - 0.635 + p*0.254]); });
    // beyond the Pico: the 16-channel multiplexer across the board, then the MP1584 5 V converter, capacitors, diode, resistors, buzzer
    mk(box(4.06, 0.16, 1.8), mMux, 'pcb', L2, [0, YB + 0.26, 6.35]); mk(box(1.0, 0.1, 0.6), mChip, 'pcb', L2, [0, YB + 0.39, 6.35]);
    for (let p = 0; p < 16; p++) mk(box(0.06, 0.18, 0.06), mGold, 'pcb', L2, [-1.905 + p*0.254, YB + 0.09, 5.6]);
    mk(box(2.2, 0.16, 1.7), mBuck, 'pcb', L2, [-0.85, YB + 0.26, 8.2]); mk(box(0.55, 0.32, 0.55), mChip, 'pcb', L2, [-1.15, YB + 0.5, 8.0]); mk(box(0.3, 0.1, 0.3), mChip, 'pcb', L2, [-0.4, YB + 0.39, 8.5]); mk(box(0.4, 0.38, 0.4), mBuck, 'pcb', L2, [-0.35, YB + 0.53, 7.75]);
    [[0.75, 7.75], [1.45, 7.75]].forEach(([x, z]) => { mk(cylY(0.25, 0.55, 16), mCapE, 'pcb', L2, [x, YB + 0.275, z]); mk(cylY(0.25, 0.02, 16), mSilver, 'pcb', L2, [x, YB + 0.56, z]); });
    mk(cylX(0.1, 0.4, 10), mChip, 'pcb', L2, [1.1, YB + 0.1, 8.55]);
    for (let p = 0; p < 6; p++) mk(cylZ(0.06, 0.06, 0.3, 8), mRes, 'pcb', L2, [1.45, YB + 0.06, 0.45 + p*0.28]);
    mk(cylY(0.45, 0.5, 18), mChip, 'pcb', L2, [-1.45, YB + 0.25, 0.75]);
    // Pico 2 W on the headers: board, RP2350, flash, CYW43439 radio can, antenna, USB, BOOTSEL, header pins
    const YP = YB + 0.85 + 0.05;
    mk(box(2.1, 0.1, 5.1), mPico, 'pcb', L3, [0, YP, PZ]);
    mk(box(0.7, 0.09, 0.7), mChip, 'pcb', L3, [0, YP + 0.095, PZ + 0.3]); mk(box(0.5, 0.08, 0.4), mChip, 'pcb', L3, [0, YP + 0.09, PZ + 1.2]);
    mk(box(1.05, 0.18, 1.05), mSilver, 'pcb', L3, [0.2, YP + 0.14, PZ - 1.4]); mk(box(0.9, 0.03, 0.55), mGold, 'pcb', L3, [0, YP + 0.065, PZ - 2.2]);
    mk(box(0.8, 0.28, 0.55), mSilver, 'pcb', L3, [0, YP + 0.19, PZ + 2.45]); mk(box(0.32, 0.16, 0.32), mRes, 'pcb', L3, [-0.55, YP + 0.13, PZ + 1.8]);
    const pins = new THREE.InstancedMesh(box(0.06, 0.62, 0.06), mGold, 40); k = 0;
    for (const x of [-0.889, 0.889]) for (let j = 0; j < 20; j++) { mt.makeTranslation(x, YP - 0.36, PZ - 2.413 + j*0.254); pins.setMatrixAt(k++, mt); }
    L3.add(pins); reg(pins, 'pcb');
    // mesh pocket over the stack
    const pk = mk(rbox(4.8, 2.4, 9.8, 0.5), mMesh, 'pcb', L4, [0, 1.25, ZC]); pk.userData.glass = 1; pk.castShadow = false;
    // switch and fuse holder ahead of the pocket
    mk(rbox(1.5, 0.9, 1.0, 0.12), mChip, 'pcb', L5, [0.9, 0.6, -0.85]); mk(box(0.9, 0.25, 0.6), mWb, 'pcb', L5, [0.9, 1.15, -0.85]);
    mk(rbox(0.7, 0.5, 2.0, 0.1), mChip, 'pcb', L5, [-1.0, 0.5, -1.2]);
    TAGA.pcb = [ef, [0, 3.0, ZC], [0, 1, 0]];
    A.subTags = [['Pico 2 W', L3, [0, YP + 0.5, PZ + 1.2], 'pcb'], ['CYW43439 radio', L3, [0.2, YP + 0.5, PZ - 1.4], 'pcb'], ['DRV8833 drivers ×2 (under the Pico)', L2, [0, YB + 0.7, 2.75], 'pcb'], ['Multiplexer', L2, [0, YB + 0.7, 6.35], 'pcb'], ['5 V converter', L2, [-0.85, YB + 0.9, 8.2], 'pcb'], ['Perfboard', L1, [-1.6, Y0 + 0.5, 0.6], 'pcb'], ['Sense resistors', L2, [0.6, YB + 0.7, 1.75], 'pcb']];
  }
  const bf = frameAt(TB, ZB - 2.9, ZB + 2.9, 0.14), bParts = [];
  { const q = (pos, lift, asm) => { const o = new THREE.Group(); o.position.set(...pos); o.userData.asm = asm; bf.add(o); bParts.push({ o, base: o.position.clone(), lift }); return o; };
    const c1 = q([0, 0.35, 2.9], 0, 'cell1'), c2 = q([0, 0.95, 2.9], 0.8, 'cell2'), wr = q([0, 0.65, 2.9], 2.0, 'wrap');
    [c1, c2].forEach(c => { mk(rbox(1.8, 0.55, 5.4, 0.12), mCell, 'battery', c); mk(box(0.5, 0.04, 0.3), mGold, 'battery', c, [-0.4, 0, 2.85]); mk(box(0.5, 0.04, 0.3), mSilver, 'battery', c, [0.4, 0, 2.85]); });
    const w = mk(sweep([[0, 0, -2.85], [0, 0, 2.85]], [0, 1, 0], rrect(2.0, 1.36, 0.25, 3), false, false), mWrap, 'battery', wr); w.userData.glass = 1; w.material.side = DS;
    const xt = q([0.3, 0.6, 7.2], 1.0, 'xt'); mk(rbox(0.85, 0.5, 1.0, 0.08), mXT, 'battery', xt);
    const bl = q([-0.6, 0.6, 6.8], 1.4, 'bal'); mk(box(0.6, 0.3, 0.45), mPtfe, 'battery', bl);
    [mWr, mWb].forEach((m, i) => ASM(mk(tubeG([[0.25 + i*0.25, 0.65, 5.75], [0.3 + i*0.2, 0.62, 6.4], [0.3 + i*0.1, 0.6, 6.7]], 0.07, 6), m, 'battery', bf), 'xt'));
    TAGA.battery = [bf, [0, 2.2, 2.9], [0, 1, 0]]; }

  /* ---------- tags ---------- */
  TAGA.rail = TAGA.rail || [S, [0, 0, 0], [0, -1, 0]];
  const railTagA = new THREE.Object3D(), branchTagA = new THREE.Object3D(), mainTagA = new THREE.Object3D(), tendTagA = new THREE.Object3D(); [railTagA, branchTagA, mainTagA, tendTagA].forEach(o => S.add(o));
  const tagsDef = [['rings', ...TAGA.rings], ['saddle', ...TAGA.saddle], ['hook', ...TAGA.hook], ['sensors', ...TAGA.sensors], ['split', ...TAGA.split], ['cuff', ...TAGA.cuff], ['pcb', ...TAGA.pcb], ['battery', ...TAGA.battery],
    ['rail', railTagA, [0, 0, 0], [0, -1, 0]], ['branch', branchTagA, [0, 0, 0], [1, 0.4, 0]], ['main', mainTagA, [0, 0, 0], [0, 1, 0]], ['tendons', tendTagA, [0, 0, 0], [0, -1, 0]],
    ['cradle', S, armSurf(T0 - 0.05, zW(5.5), FOAM + 0.9), [1, 0.6, 0]], ['lock', modules[0].g, [PAWL.x, PAWL.y + 1.2, PAWL.z], [0, 1, 0]], ['spool', modules[1].g, [0, Y_AX + 1.6, Z_SP], [0, 1, 0]],
    ['motors', modules[2].g, [0, Y_AX + 2.4, 3.6], [0, 1, 0]], ['yoke', modules[3].g, [0, Y_CH + 1.3, 6], [0, 1, 0]], ['pack', S, armSurf(T0 + 0.3, zW(1.0), 0.5), [0.9, 0.4, 0]]];
  const tags = tagsDef.map(([k, par, pos, n]) => { const a = new THREE.Object3D(); a.position.set(...pos); par.add(a); const el = document.createElement('button'); el.className = 'tag'; el.type = 'button'; el.textContent = A.PARTS[k].n; el.addEventListener('click', () => A.pick(k)); lab.appendChild(el); return { k, a, el, n: v3(n).normalize() }; });
  const subTags = [];
  function addSub(txt, par, pos, k, kind) { const a = new THREE.Object3D(); a.position.set(...pos); par.add(a); const el = document.createElement('button'); el.className = 'tag sub'; el.type = 'button'; el.textContent = txt; el.addEventListener('click', () => A.pick(k)); lab.appendChild(el); subTags.push({ a, el, kind }); }
  (A.subTags || []).forEach(([t, par, pos, k]) => addSub(t, par, pos, k, 'elec'));
  { const m0 = modules.find(m => R.SLOT[m.f] === 0); addSub('Motor can and magnets', m0.g, [0, Y_AX + 0.9, 3.7], 'motors', 'pack'); addSub('Armature and commutator', m0.g, [0, Y_AX - 0.9, 4.0], 'motors', 'pack'); addSub('Gearbox', m0.g, [0, Y_AX + 0.9, 2.5], 'motors', 'pack');
    addSub('Mid wall and journal', m0.g, [0, Y_AX + 0.9, Z_MID], 'spool', 'pack'); addSub('Steel pin (3 × 12)', m0.g, [0, Y_AX - 0.6, 0.3], 'spool', 'pack'); addSub('Printed ratchet and pawl', m0.g, [PAWL.x, PAWL.y + 0.8, PAWL.z], 'lock', 'pack');
    addSub('Spool', m0.g, [0, Y_AX - 0.8, Z_SP], 'spool', 'pack'); addSub('Pulley', m0.g, [PUL.x, PUL.y + 0.7, PUL.z], 'spool', 'pack'); addSub('Yoke, bearing and split pin', m0.g, [0, Y_CH + 0.9, 6], 'yoke', 'pack');
    addSub('Pouch cells ×2 (2S)', bf, [0, 2.0, 1.2], 'battery', 'elec'); }

  /* ---------- visibility, highlight, layers ---------- */
  const vis = { hand: true, glove: true, tendons: true, actuation: true, sensors: true }; let showL = true, upTo = new Set();
  const ALWAYS = new Set(['hand', 'arm']);
  const shown = o => { const p = o.userData.part, a = o.userData.a || p, l = A.PARTS[p] ? A.PARTS[p].l : 'hand'; return (vis[l] !== false) && (!A.asm || ALWAYS.has(p) || upTo.has(p) || upTo.has(a)); };
  function refresh() { upTo = new Set(); if (A.asm) A.STEPS.slice(0, A.si + 1).forEach(s => s.p.forEach(k => upTo.add(k))); for (const p in meshes) meshes[p].forEach(m => m.visible = shown(m)); cover.visible = shown(cover) && st.xp < 0.02 && !st.cut; }
  GL.hl = keys => { const K = new Set(keys); for (const p in mats) for (const m of mats[p]) { const on = K.has(p); m.emissive.setHex(on ? 0x2a4dff : 0); m.emissiveIntensity = on ? (p === 'hand' ? 0.08 : p === 'pack' || p === 'rail' ? 0.25 : 0.42) : 0; } tags.forEach(t => t.el.classList.toggle('on', K.has(t.k))); };
  GL.refresh = refresh;

  /* ---------- pose, assist, lock ---------- */
  const st = { grasp: 'power', grip: 0.35, spr: 0, wf: 0, wd: 0, assist: 0.6, locked: false, xp: 0, xe: 0, cut: false };
  let W = null, poseCur = null, dirty = true, tw = null, tour = null;
  const OPEN = R.solve(R.presetPose('open')), Lopen = [];
  for (let f = 0; f < 4; f++) for (const side of [1, -1]) { const g = R.guides(OPEN, f, side).map(x => x.w); Lopen.push(RV.dist(g[0], g[1]) + RV.dist(g[1], g[2])); }
  function poseFromState() { const P = R.blendPose(R.presetPose('open'), R.presetPose(st.grasp), st.grip); P.splay += st.spr*D; P.wristF = st.wf*D; P.wristD = st.wd*D; return P; }
  const TD = MR.stat[0].T, live = { T: 0.4 };
  function tension() { if (st.locked) return live.T; const contact = st.grasp === 'splay' || st.grasp === 'hyper' ? 0 : clamp((st.grip - 0.35)/0.4, 0, 1); return 0.4 + st.assist*TD*contact; }

  const nearest = (p) => { let best = 1e9, bd = 0; for (let v = 0; v < NV; v++) { const dx = p[0] - hpos[3*v], dy = p[1] - hpos[3*v+1], dz = p[2] - hpos[3*v+2], d2 = dx*dx + dy*dy + dz*dz; if (d2 < best) { best = d2; bd = dx*hnor[3*v] + dy*hnor[3*v+1] + dz*hnor[3*v+2]; } } return bd*10; };
  let frameN = 0;
  function applyPose() {
    const P = poseCur = poseFromState(); W = R.solve(P);
    R.skin(W, hpos, hnor); for (let i = 0; i < NV*3; i++) gpos[i] = hpos[i] + hnor[i]*0.065;
    handG.attributes.position.needsUpdate = handG.attributes.normal.needsUpdate = true; handG.computeBoundingSphere();
    gloveG.attributes.position.needsUpdate = true; gloveG.computeBoundingSphere();
    BG.forEach((g, i) => { g.matrix.fromArray(W[i]); g.matrixWorldNeedsUpdate = true; });
    updateArm();
    const T = live.T = tension(), Tb = T/2;
    tensionCol(mLine, Tb, TD/2);
    const fast = !!(tw || play), BF = R.bodyField(hpos, hnor);
    // palm strap: the hand's hull across a 22 mm band 13.5 mm behind the knuckles (fingers and thumb left out), sewn on the glove
    const mb = R.seg(1)[0], Lm1 = R.metaLen(1), Wm = W[mb], AX = RV.norm(M4.dir(Wm, [0, 0, -1])), UX = RV.norm(M4.dir(Wm, [1, 0, 0])), VY = RV.norm(M4.dir(Wm, [0, 1, 0]));
    const SF = R.strapFrame(W, hpos), Ps = SF.Ps, sl = n => Array.from({ length: n }, (_, i) => i/n*2*PI), strapLoop = sl(120).map(a => SF.at(a, 0.125, -(R.STRAP.d + 0.6)));
    // the strap as a closed band between its front edge (just behind the rail) and its back edge, which tapers through the thumb web
    function strapSolid(o0, o1, n, pad) { const P = [], I = [];
      for (let i = 0; i < n; i++) { const a = i/n*2*PI, d0 = -R.STRAP.d + pad, d1 = SF.back(a) - pad; [[o0, d0], [o1, d0], [o1, d1], [o0, d1]].forEach(([o, dz]) => P.push(...SF.at(a, o, dz))); }
      for (let i = 0; i < n; i++) { const a = 4*i, b = 4*((i + 1) % n); for (let k = 0; k < 4; k++) { const k2 = (k + 1) % 4; I.push(a + k, b + k, a + k2, a + k2, b + k, b + k2); } }
      const Pa = new Float32Array(P), N = R.vnormals(Pa, I); return { P: Pa, N, I }; }
    { const q = strapSolid(0.065, 0.185, 144, 0), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(q.P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q.N, 3)); g.setIndex(q.I); setGeo(strapMesh, g); }
    const strapF = (() => { const q = strapSolid(-0.6, 0.19, 96, -0.02), c = RV.add(Ps, RV.sc(AX, SF.cz(SF.h.cx) - 1.5)); let far = 0, fd = 0;
      for (let i = 0; i < q.P.length; i += 3) { const d = RV.dist([q.P[i], q.P[i+1], q.P[i+2]], c); if (d > fd) { fd = d; far = i; } } if ((q.P[far] - c[0])*q.N[far] + (q.P[far+1] - c[1])*q.N[far+1] + (q.P[far+2] - c[2])*q.N[far+2] < 0) for (let i = 0; i < q.N.length; i++) q.N[i] = -q.N[i]; return q; })();
    // wrist cuff: the hull of the wrist across its 12 mm band, recomputed as the wrist moves (it is elastic)
    const cpts = []; [-6.45, -6.85, -7.25, -7.65].forEach(z => sectionPts([0, 0, z], [0, 0, 1], [1, 0, 0], [0, 1, 0], cpts, true));
    const cHull = R.hull2D(cpts), C0 = [0, 0, -7.05];
    setGeo(cuff, sweep(loop3(cHull, 0.125, C0, [1, 0, 0], [0, 1, 0], 96), [0, 0, 1], rrect(0.12, 1.2, 0.05, 1), true));
    const cuffF = filledBand(loop3(cHull, 0.19, C0, [1, 0, 0], [0, 1, 0], 72), C0, [0, 0, 1], 1.24);
    // palm rail through the eight exits, 5 mm thick, lying on the strap
    const G8 = []; for (let f = 0; f < 4; f++) for (const side of [1, -1]) G8.push(R.guides(W, f, side).map(x => x.w));
    const exO = G8.map(g => g[0]).sort((p, q) => RV.dot(p, UX) - RV.dot(q, UX));
    const rEnds = [RV.add(exO[0], RV.sc(RV.norm(RV.sub(exO[0], exO[1])), 0.55)), RV.add(exO[7], RV.sc(RV.norm(RV.sub(exO[7], exO[6])), 0.55))];
    const railPath = catmull([rEnds[0], ...exO, rEnds[1]], 4, false), railG = sweep(railPath, RV.sc(AX, -1), rrect(0.5, 1.15, 0.2, 3), false, true); setGeo(railMesh, railG);
    const railF = (() => { const P = railG.attributes.position.array, I = Array.from(railG.index.array), N = R.vnormals(P, I), c = centroid(railPath); let far = 0, fd = 0;
      for (let i = 0; i < P.length; i += 3) { const d = RV.dist([P[i], P[i+1], P[i+2]], c); if (d > fd) { fd = d; far = i; } } if ((P[far] - c[0])*N[far] + (P[far+1] - c[1])*N[far+1] + (P[far+2] - c[2])*N[far+2] < 0) for (let i = 0; i < N.length; i++) N[i] = -N[i]; return { P, N, I }; })();
    railTagA.position.set(...RV.add(railPath[Math.floor(railPath.length*0.6)], RV.sc(VY, -0.9)));
    const HF = new R.SDF(0.5).add('strap', strapF.P, strapF.N, strapF.I).add('rail', railF.P, railF.N, railF.I).add('cuff', cuffF.P, cuffF.N, cuffF.I).build();
    // branch housings: start from the designed route, then let each settle clear of the hand, the strap, the rail and the housings before it
    const done = [], brPaths = [];
    for (let k = 0; k < 8; k++) { const f = k >> 1, side = k & 1 ? -1 : 1;
      let h = R.resample(R.housingPath(W, SF, f, side, BF.sdf).pts, 0.15); const n = h.length, fx = new Set([0, 1, 2, n - 3, n - 2, n - 1]);
      h = R.relax(h, [BF.sdf, HF], { clear: { hand: 0.09, arm: 0.09, strap: 0.02, rail: 0.02, cuff: 0.02 }, r: R.STRAP.r, others: done, gap: 0.03, fixed: fx, iters: fast ? 4 : 9, lambda: 0.1 });
      done.push({ pts: h, r: R.STRAP.r }); brPaths.push(h);
      let cut = 0, acc = 0; for (let i = h.length - 1; i > 0; i--) { acc += RV.dist(h[i], h[i-1]); if (acc >= 0.62) { cut = i; break; } }
      const ht = h.slice(0, cut + 1); setGeo(brMesh[k], tubeG(ht, R.STRAP.r, 10));
      const e = ht[ht.length - 1], dE = RV.norm(RV.sub(e, ht[ht.length - 2])); brCaps[k].position.set(...RV.sub(e, RV.sc(dE, 0.08))); brCaps[k].lookAt(v3(RV.add(e, dE))); }
    // edge clip: a TPU strip over both layers of housings where they round the little-finger edge of the hand, sewn to the strap
    { const offC = R.STRAP.glove + R.STRAP.t + 2*R.STRAP.r + R.STRAP.layer + 0.04 + 0.045, a = PI/2, d0 = -(R.STRAP.lead - 0.35), d1 = -(R.STRAP.lead + 3*R.STRAP.lane + 0.35), path = [];
      for (let i = 0; i <= 8; i++) path.push(SF.at(a, offC, d0 + (d1 - d0)*i/8));
      const tang = RV.norm(RV.sub(SF.at(a + 0.05, offC, d0), SF.at(a - 0.05, offC, d0)));
      setGeo(clipMesh[0], sweep(path, tang, rrect(0.08, 1.1, 0.03, 1), false, true)); setGeo(clipMesh[1], new THREE.BufferGeometry());
      branchTagA.position.set(...SF.at(a, offC + 0.8, (d0 + d1)/2)); }
    // tendons: wrapped over the hand where it is in the way, through the ring's PTFE liner, three turns round the saddle post
    const rows = [];
    for (let f = 0; f < 4; f++) {
      const row = { pull: 0, slide: 0, rM: 99, rP: 99, skin: 99 }, d = [];
      for (const side of [1, -1]) { const k = f*2 + (side > 0 ? 0 : 1), g = G8[k], s = R.seg(f), ro = RO(f, side);
        const segs = R.wrapLine(BF.sdf, g, fast ? 8 : 14), a = segs[0], b = segs[segs.length - 1];
        const dA = RV.norm(RV.sub(a[Math.min(4, a.length - 1)], a[0])), face = RV.add(g[0], RV.sc(dA, 0.6));
        const axR = RV.norm(M4.dir(W[s[1]], [0, 0, -1])), mIn = RV.sub(g[1], RV.sc(axR, 0.68)), mOut = RV.add(g[1], RV.sc(axR, 0.68));
        const aT = a.filter(p => RV.dist(p, g[0]) > 0.66 && RV.dist(p, g[1]) > 0.85), bT = b.filter(p => RV.dist(p, g[1]) > 0.85 && RV.dist(p, g[2]) > 0.25);
        const S2 = R.hullSec(s[2], ro.saddleU*R.LEN[f][1], 0.3), d2 = [-side*Math.sin(ro.saddleA), -Math.cos(ro.saddleA)], hh = S2.ray(d2[0], d2[1]);
        const nP = RV.norm(M4.dir(W[s[2]], [hh.n[0], hh.n[1], 0])), last = bT.length ? bT[bT.length - 1] : mOut, din = RV.norm(RV.sub(g[2], last));
        const vx = RV.norm(RV.sub(din, RV.sc(nP, RV.dot(din, nP)))), ux = RV.norm(RV.cross(vx, nP)), wrap = [];
        for (let i = 0; i <= 54; i++) { const t = i/54*6*PI, z = 0.07 + i/54*0.2; wrap.push([0, 1, 2].map(j => g[2][j] + nP[j]*z + 0.112*(Math.cos(t)*ux[j] + Math.sin(t)*vx[j]))); }
        setGeo(lineMesh[k], tubeG(fillet([face, ...aT, mIn, mOut, ...bT, wrap[0]], 0.1).concat(wrap.slice(1)), 0.032, 6));
        setGeo(sleeveMesh[k], tubeG([face, ...aT, RV.sub(mIn, RV.sc(axR, 0.06))], 0.1, 10));
        eyeMesh[k].position.set(...face); eyeMesh[k].lookAt(v3(RV.add(face, dA)));
        row.rM = Math.min(row.rM, R.levPath(a, R.jointOrigin(W, s[1]), R.flexAxis(W, s[1]))*10);
        row.rP = Math.min(row.rP, R.levPath(b, R.jointOrigin(W, s[2]), R.flexAxis(W, s[2]))*10);
        d.push(Lopen[k] - segs.reduce((acc, q) => acc + R.pathLen(q), 0));
        for (let i = 1; i < g.length; i++) for (let u = 0.15; u < 0.9; u += 0.15) row.skin = Math.min(row.skin, BF.sdf.gap(RV.lerp(g[i-1], g[i], u), { hand: 0 }, 0)*10);
      }
      row.pull = (d[0] + d[1])/2*10; row.slide = (d[0] - d[1])/2*10; rows.push(row);
    }
    tendTagA.position.set(...RV.add(exO[3], RV.sc(VY, -1.2)));
    // sensor connector on the little-finger side of the back of the hand, near the wrist
    const cy0 = R.skinY(mb, 1.6, -0.7, 1); connMesh.position.set(...M4.pt(Wm, [1.6, cy0 + 0.065 + 0.24, -0.7])); connMesh.quaternion.setFromRotationMatrix(new THREE.Matrix4().fromArray(Wm)); connMesh.updateMatrixWorld(true);
    const meshField = (o) => { const g = o.geometry, P = new Float32Array(g.attributes.position.array.length), Nn = new Float32Array(P.length), M = o.matrixWorld, N3 = new THREE.Matrix3().getNormalMatrix(M), v = new THREE.Vector3();
      for (let i = 0; i < P.length; i += 3) { v.fromArray(g.attributes.position.array, i).applyMatrix4(M); P[i] = v.x; P[i+1] = v.y; P[i+2] = v.z; v.fromArray(g.attributes.normal.array, i).applyMatrix3(N3).normalize(); Nn[i] = v.x; Nn[i+1] = v.y; Nn[i+2] = v.z; }
      return { P, N: Nn, I: g.index ? Array.from(g.index.array) : Array.from({ length: P.length/3 }, (_, i) => i) }; };
    BG.forEach((g, i) => g.updateMatrixWorld(true));
    const cF = meshField(connMesh), bF = meshField(splitBlock);
    const MF = new R.SDF(0.5).add('cuff', cuffF.P, cuffF.N, cuffF.I).add('conn', cF.P, cF.N, cF.I).build();
    // main housings over the wrist: fixed length, least-bending shape, then settled clear of the forearm sleeve, cuff and each other
    const mDone = [];
    for (let f = 0; f < 4; f++) { const hc = R.mainHousing(W, f, MP.housingLmain/10); let pts = []; for (let i = 0; i <= 50; i++) pts.push(hc.fn(i/50));
      pts = R.resample(pts, 0.2); const n = pts.length;
      pts = R.relax(pts, [BF.sdf, MF], { clear: { hand: 0.21, arm: 0.14, cuff: 0.03, conn: 0.03 }, r: 0.25, others: mDone, gap: 0.03, fixed: new Set([0, 1, 2, n - 3, n - 2, n - 1]), iters: fast ? 5 : 10, lambda: 0.2 });
      mDone.push({ pts, r: 0.25 }); { let acc = 0, cut = n - 1; for (let i = n - 1; i > 0; i--) { acc += RV.dist(pts[i], pts[i-1]); if (acc >= 0.1) { cut = i; break; } } setGeo(mainMesh[f], tubeG(pts.slice(0, cut + 1), 0.25, 10)); }
      mainCaps[f].position.set(...pts[0]); mainCaps[f].lookAt(v3(pts[2])); if (f === 1) mainTagA.position.set(...RV.add(pts[Math.floor(n/2)], [0, 0.6, 0])); }
    // tethers: flat webbing from each side of the strap back to the cuff, lying on the glove
    [1, -1].forEach((gS, gi) => { const sp = strapLoop.reduce((b, p) => (gS > 0 ? RV.dot(p, UX) < RV.dot(b, UX) : RV.dot(p, UX) > RV.dot(b, UX)) ? p : b, strapLoop[0]);
      const cl = loop3(cHull, 0.125, C0, [1, 0, 0], [0, 1, 0], 72), cp = cl.reduce((b, p) => (gS > 0 ? p[0] > b[0] : p[0] < b[0]) ? p : b, cl[0]);
      const a0 = RV.sub(sp, RV.sc(AX, 1.0)), a1 = RV.add(cp, [0, 0, 0.55]);
      let tp = R.resample([a0, RV.lerp(a0, a1, 0.5), a1], 0.2); tp = R.relax(tp, [BF.sdf], { clear: { hand: 0.115, arm: 0.115 }, r: 0, iters: 10, lambda: 0.4 });
      const ups = tp.map(p => { const q = BF.sdf.near(p, { hand: 0, arm: 0 }).filter(Boolean).sort((x, y) => x.d - y.d)[0]; return q ? q.n : VY; });
      setGeo(tethMesh[gi], sweep(tp, ups, rrect(1.4, 0.1, 0.04, 1))); });
    // sensor leads: from each fingertip sensor along the back of the finger, over the saddle and ring, to the connector
    const bands = HW.rings.concat(HW.saddles).map(bd => worldBand(bd, W)), LF = new R.SDF(0.5);
    bands.forEach((q, i) => LF.add('band' + i, q.P, q.N, q.I)); LF.add('strap', strapF.P, strapF.N, strapF.I).add('cuff', cuffF.P, cuffF.N, cuffF.I).add('block', bF.P, bF.N, bF.I).build();
    const lc = { hand: 0.1, arm: 0.1, strap: 0.02, cuff: 0.02, block: 0.02 }; bands.forEach((q, i) => lc['band' + i] = 0.02);
    const conn = connMesh.position.toArray(), lDone = [];
    for (let f = 0; f < 4; f++) { const s = R.seg(f), side = f < 2 ? -1 : 1, pts = [M4.pt(W[s[3]], R.around(s[3], 0.55, 0.9, side, 0.06))];
      [[s[3], 0.2], [s[2], 0.75], [s[2], 0.3], [s[1], 0.85], [s[1], 0.45], [s[1], 0.12]].forEach(([b, u]) => pts.push(M4.pt(W[b], R.around(b, u, 2.05, side, 0.15))));
      const mbf = s[0], Lmf = R.metaLen(f); pts.push(M4.pt(W[mbf], [0, R.skinY(mbf, 0, -Lmf*0.75, 1) + 0.2, -Lmf*0.75]), M4.pt(W[mbf], [0, R.skinY(mbf, 0, -Lmf*0.35, 1) + 0.2, -Lmf*0.35]), RV.add(conn, RV.sc(UX, (f - 1.5)*0.18 - 0.1)));
      let lp = R.resample(catmull(pts, 4, false), 0.15); lp = R.relax(lp, [BF.sdf, LF], { clear: lc, r: 0.03, others: done.concat(mDone, lDone), gap: 0.02, iters: fast ? 5 : 10, lambda: 0.3 });
      lDone.push({ pts: lp, r: 0.03 }); setGeo(leadMesh[f], tubeG(lp, 0.03, 5)); }
    const ep = ef.localToWorld(new THREE.Vector3(-1.2, 0.7, 7.6)).toArray();
    let bp = R.resample(catmull([conn, RV.add(conn, RV.sc(AX, -0.9)), armSurf(-1.1, -7.6, 0.4), armSurf(-1.95, -10, 0.35), armSurf(-1.95, -18.5, 0.35), armSurf(-1.2, -20.6, 0.35), ep], 6, false), 0.25);
    bp = R.relax(bp, [BF.sdf, MF], { clear: { hand: 0.18, arm: 0.21, cuff: 0.02, conn: 0 }, r: 0.09, others: mDone, gap: 0.02, iters: fast ? 4 : 8, lambda: 0.3 });
    setGeo(bundleMesh, tubeG(bp, 0.09, 7));
    // pack: yoke positions and lines from the finger pulls
    const k0 = Math.max(...MR.stat.map(s => s.k)), Tsp = T*k0;
    tensionCol(MM[0].line, Tsp, TD*k0); tensionCol(MM[1].line, Tsp, TD*k0);
    const strMain = T > 1 ? (Tsp/(Math.PI/4*0.36*MP.lineFill)/MP.lineE)*400 + (Tb/(Math.PI/4*0.36*MP.lineFill)/MP.lineE)*180 : 0;
    modules.forEach((m, f) => { const r = rows[f], dmm = clamp(r.pull + MP.parkSlack - 0.6 + strMain, 0, 57.8); r.yoke = dmm; r.T = T;
      const zy = Z_FRONT - dmm/10; m.ykG.userData.zy = zy; placeYoke(m); moduleLines(m, zy, dmm, r.slide); });
    readout(rows, T, strMain);
    frameN++;
  }
  function placeYoke(m) { const e = exOf(m.ykG); m.ykG.position.set(e.base.x + e.d.x*st.xp, e.base.y + e.d.y*st.xp, (m.ykG.userData.zy || 6) + e.d.z*st.xp); }
  const exOf = o => { for (const m of modules) for (const e of m.ex) if (e.o === o) return e; return null; };
  function explodePack() {
    modules.forEach(m => { m.ex.forEach(e => { if (e.o === m.ykG) return; e.o.position.set(e.base.x + e.d.x*st.xp, e.base.y + e.d.y*st.xp, e.base.z + e.d.z*st.xp); }); placeYoke(m); });
    eLayers.forEach(l => l.o.position.y = l.lift*st.xe);
    bParts.forEach(b => b.o.position.y = b.base.y + b.lift*st.xe);
    cover.position.y = 6*st.xp; cover.visible = shown(cover) && st.xp < 0.02 && !st.cut;
    dirty = true;
  }
  // pawls, cord and lever follow the lock state
  let pawlA = 0.32;
  function updateLockGeo() {
    modules.forEach(m => m.pwR.rotation.z = pawlA);
    const tails = modules.map(m => R.SLOT[m.f]).map((_, i) => i).sort((a, b) => R.SLOT[modules[a].f] - R.SLOT[modules[b].f]).map(i => modules[i]).map(m => m.g.localToWorld(new THREE.Vector3(PAWL.x - 0.62*Math.sin(pawlA), PAWL.y + 0.68*Math.cos(pawlA), PAWL.z)).toArray());
    const junction = armSurf(T1 - 0.05, zW(0.6), FOAM + 2.9), lv = lever.localToWorld(new THREE.Vector3(0, 0.2, 1.2)).toArray(), hn = horn.localToWorld(new THREE.Vector3(-1.1, 0, 0)).toArray();
    setGeo(cordMesh[0], tubeG(catmull([...tails, junction], 3, false), 0.022, 5));
    setGeo(cordMesh[1], tubeG(catmull([junction, RV.lerp(junction, lv, 0.5), lv], 4, false), 0.022, 5));
    setGeo(cordMesh[2], tubeG(catmull([junction, RV.add(RV.lerp(junction, hn, 0.5), [0, 0.4, 0]), hn], 4, false), 0.022, 5));
    lever.rotation.x = (0.32 - pawlA)*1.4; horn.rotation.y = (pawlA - 0.32)*1.6;
  }
  function motorWires() {
    modules.forEach((m, f) => [1, -1].forEach((sx, i) => {
      const L = (x, y, z) => m.g.localToWorld(new THREE.Vector3(x, y, z)).toArray(), zt = Z_GB + 0.9 + 1.5 + 0.55;
      const ep = ef.localToWorld(new THREE.Vector3(1.6 - R.SLOT[m.f]*0.5 - i*0.12, 0.62, 9.15)).toArray();
      setGeo(wireMesh[f][i], tubeG(catmull([L(sx*0.28, Y_AX + 0.25, zt - 0.1), L(sx*0.3, Y_AX + 0.25, zt + 0.12), L(sx*0.45, YB0 + 0.3, zt + 0.05), L(sx*0.45, YB0 + 0.28, Z_GB + 0.6), L(sx*0.45, YB0 + 0.09, Z_MID), L(sx*0.52, YB0 + 0.09, 0.9), L(sx*0.52, YB0 + 0.09, 0.1), L(sx*0.3, YB0 + 0.1, -0.5), ep], 5, false), 0.03, 5));
    }));
  }

  /* ---------- live readout ---------- */
  const FN = ['Index', 'Middle', 'Ring', 'Little'], fx = (x, d) => (x == null || !isFinite(x)) ? '—' : (+x).toFixed(d == null ? 1 : d);
  const stI = s => `<span class="st st-${s}"><i aria-hidden="true">${s === 'pass' ? '✓' : s === 'watch' ? '!' : '✕'}</i>${s === 'pass' ? 'OK' : s === 'watch' ? 'Watch' : 'Blocked'}</span>`;
  let lastRead = 0;
  function readout(rows, T, str) {
    const now = performance.now(); if (now - lastRead < 120 && tw) return; lastRead = now;
    $('live').innerHTML = rows.map((r, f) => { const s = r.rM <= 0 && st.grip > 0.5 && st.grasp !== 'hyper' ? 'watch' : r.skin < -2 ? 'watch' : r.yoke >= 57.7 ? 'fail' : 'pass';
      return `<tr><td>${FN[f]}</td><td class="num">${fx(r.pull)}</td><td class="num">${fx(r.slide)}</td><td class="num">${fx(r.rM)}</td><td class="num">${fx(r.rP)}</td><td class="num">${fx(r.skin)}</td><td>${stI(s)}</td></tr>`; }).join('');
    const wristR = []; for (let f = 0; f < 4; f++) { const h = R.mainHousing(W, f, MP.housingLmain/10), pts = []; for (let i = 0; i <= 30; i++) pts.push(h.fn(i/30)); wristR.push(R.bendStats(pts).rmin*10); }
    $('live-sum').textContent = `Tension ${fx(T)} N per finger (${fx(T/2)} N per branch), line stretch ${fx(str)} mm. Yokes ${rows.map(r => fx(r.yoke, 0)).join(' / ')} mm along their ${MP.yokeStroke} mm channels. Tightest wrist-housing bend ${fx(Math.min(...wristR), 0)} mm radius.`;
  }

  /* ---------- controls ---------- */
  const GRASP = { power: 'Power grasp', hook: 'Hook (carry)', pinch: 'Pinch', relaxed: 'Relaxed', fist: 'Full fist', splay: 'Fingers spread', hyper: 'Knuckles bent back' };
  const gs = $('grasp'); gs.innerHTML = Object.keys(GRASP).map(k => `<option value="${k}">${GRASP[k]}</option>`).join('');
  const out = (id, txt) => { const e = $(id); if (e) e.textContent = txt; };
  function syncOut() { out('grip-v', Math.round(st.grip*100) + '%'); out('spr-v', st.spr + '°'); out('wf-v', (st.wf > 0 ? 'flexed ' : st.wf < 0 ? 'back ' : '') + Math.abs(st.wf) + '°'); out('wd-v', (st.wd > 0 ? 'toward thumb ' : st.wd < 0 ? 'toward little finger ' : '') + Math.abs(st.wd) + '°'); out('as-v', Math.round(st.assist*100) + '%'); out('xp-v', Math.round(st.xp*100) + '%'); out('xe-v', Math.round(st.xe*100) + '%'); }
  const bindR = (id, key, sc) => $(id).addEventListener('input', e => { if (st.locked && (key === 'grip')) return; stopTour(); st[key] = +e.target.value*(sc || 1); syncOut(); if (key === 'xp' || key === 'xe') { explodePack(); refreshSubs(); } else dirty = true; });
  bindR('grip', 'grip', 0.01); bindR('spr', 'spr'); bindR('wf', 'wf'); bindR('wd', 'wd'); bindR('assist', 'assist', 0.01); bindR('xp', 'xp', 0.01); bindR('xe', 'xe', 0.01);
  gs.addEventListener('change', () => { stopTour(); st.grasp = gs.value; dirty = true; });
  let play = false, t0 = 0;
  function setPlay(on) { play = on; $('play').setAttribute('aria-pressed', on); $('play').textContent = on ? 'Stop' : 'Animate grip'; t0 = performance.now() - Math.acos(1 - 2*st.grip)/1.6*1000; }
  $('play').addEventListener('click', () => { if (!st.locked) { stopTour(); setPlay(!play); } });
  // motion tour: every check pose and the wrist range, one after another
  const TOUR = [['relaxed', 1, 0, 0, 0], ['power', 1, 0, 0, 0], ['hook', 1, 0, 0, 0], ['pinch', 1, 0, 0, 0], ['fist', 1, 0, 0, 0], ['splay', 1, 0, 0, 0], ['hyper', 1, 0, 0, 0], ['relaxed', 0.6, 0, 70, 0], ['relaxed', 0.6, 0, -60, 0], ['relaxed', 0.6, 0, 0, -30], ['relaxed', 0.6, 0, 0, 20], ['power', 0.35, 0, 0, 0]];
  function setTargets(g, grip, spr, wf, wd) { const from = { grip: st.grip, spr: st.spr, wf: st.wf, wd: st.wd, P: poseFromState() }; st.grasp = g; gs.value = g; tw = { t: performance.now(), from, to: { grip, spr, wf, wd } }; }
  function stopTour() { if (tour) { tour = null; $('tour').setAttribute('aria-pressed', false); $('tour').textContent = 'Tour every motion'; } }
  $('tour').addEventListener('click', () => { if (st.locked) return; if (tour) { stopTour(); return; } setPlay(false); tour = { i: 0, t: performance.now() }; $('tour').setAttribute('aria-pressed', true); $('tour').textContent = 'Stop tour'; setTargets(...TOUR[0]); });
  $('lock').addEventListener('click', () => { st.locked = !st.locked; if (st.locked) { setPlay(false); stopTour(); }
    $('lock').setAttribute('aria-pressed', st.locked); $('lock').textContent = st.locked ? 'Release carry lock' : 'Engage carry lock';
    ['grip', 'play', 'tour', 'grasp'].forEach(i => $(i).disabled = st.locked); $('badge').style.display = st.locked ? 'block' : 'none';
    $('lockst').textContent = st.locked ? 'Locked: the pawls hold every spool at 0 W. Release here or with the red lever.' : 'Released: the motors drive the grip.';
    if (!A.asm) A.pick('lock'); dirty = true; });
  $('cut').addEventListener('change', e => { st.cut = e.target.checked; MM[0] && Object.values(MM[0]).forEach(m => { m.clippingPlanes = st.cut ? [cutPlane] : []; m.needsUpdate = true; }); explodePack(); refreshSubs(); if (st.cut) view('cut'); });
  const cutPlane = new THREE.Plane(); { const g = modules.find(m => R.SLOT[m.f] === 0).g, n = new THREE.Vector3(-1, 0, 0).applyQuaternion(g.quaternion), p = g.localToWorld(new THREE.Vector3(0, Y_AX, 4)); cutPlane.setFromNormalAndCoplanarPoint(n, p); }
  Object.keys(vis).forEach(l => $('lay-' + l).addEventListener('change', e => { vis[l] = e.target.checked; refresh(); }));
  $('lay-labels').addEventListener('change', e => showL = e.target.checked);
  function refreshSubs() { subTags.forEach(s => s.on = s.kind === 'elec' ? st.xe > 0.3 : (st.xp > 0.3 || st.cut)); }

  /* ---------- views ---------- */
  const VIEWS = { iso: [[24, 17, 15], [0, -0.5, -5.5]], back: [[0, 31, -12], [0, 0, -5]], palm: [[5, -20, 9], [0, -1.2, 2.5]], tip: [[11, 3, 14], [0.6, -1.2, 4.5]], wrist: [[20, 6, -4], [0, 1, -6.5]], pack: [[8, 10, -6.5], [0, 2.6, -13.2]], elec: [[9, 13, -15], [0, 3.0, -22.6]] };
  { const t = Math.max(...TA), p = armSurf(t, -14.0, FOAM + 0.9), Y = R.armNormal(t, -14.0), X = [Y[1], -Y[0], 0]; VIEWS.cut = [[p[0] + X[0]*6 + Y[0]*4.5, p[1] + X[1]*6 + Y[1]*4.5, p[2] + 1.2], p]; }
  let camTw = null;
  function view(n, inst) { const [p, q] = VIEWS[n] || VIEWS.iso, asp = C.aspect || 1.5, fit = 1.3*Math.max(1, (1.3/asp)**0.7), qt = v3(q), pt = v3(p).sub(qt).multiplyScalar(fit).add(qt);
    Object.keys(VIEWS).forEach(k => { const b = $('v-' + k); if (b) b.setAttribute('aria-pressed', k === n); });
    if (inst || reduce) { C.position.copy(pt); O.target.copy(qt); camTw = null; return; } camTw = { t: performance.now(), p0: C.position.clone(), p1: pt, q0: O.target.clone(), q1: qt }; }
  Object.keys(VIEWS).forEach(k => { const b = $('v-' + k); if (b) b.addEventListener('click', () => view(k)); });
  GL.view = view; GL.cam = (p, q) => { C.position.set(...p); O.target.set(...q); camTw = null; };
  GL._dbg = { S, meshes, st, hand, BG, modules, cover, ef, bf, R, setPose(o) { Object.assign(st, o); applyPose(); explodePack(); updateLockGeo(); motorWires(); S.updateMatrixWorld(true); } };

  /* ---------- picking ---------- */
  const ray = new THREE.Raycaster(); let down = null;
  cv.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  cv.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return; down = null;
    const rc = cv.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - rc.left)/rc.width*2 - 1, -(e.clientY - rc.top)/rc.height*2 + 1), C);
    const objs = Object.values(meshes).flat().filter(o => o.visible && A.PARTS[o.userData.part] && !(o.isInstancedMesh));
    const hits = ray.intersectObjects(objs, false).filter(h => { let o = h.object; while (o) { if (o.visible === false) return false; o = o.parent; } return true; });
    const h = hits.find(x => !x.object.userData.glass) || hits[0]; if (h) A.pick(h.object.userData.part); });

  /* ---------- size and loop ---------- */
  let w = 1, h = 1;
  const ro = new ResizeObserver(() => { w = stage.clientWidth; h = stage.clientHeight; REN.setSize(w, h, false); C.aspect = w/h; C.updateProjectionMatrix(); }); ro.observe(stage);
  w = stage.clientWidth; h = stage.clientHeight; REN.setSize(w, h, false); C.aspect = w/h; C.updateProjectionMatrix();
  if (w < 560) { $('lay-labels').checked = false; showL = false; }
  syncOut(); applyPose(); explodePack(); updateLockGeo(); motorWires(); refresh(); refreshSubs();
  GL.hl(A.asm ? A.stepParts() : [A.cur]); view(A.asm ? A.STEPS[A.si].v : 'iso', true);
  const tv = new THREE.Vector3(), tq = new THREE.Quaternion(), tn = new THREE.Vector3();
  function loop(now) {
    requestAnimationFrame(loop);
    if (play) { st.grip = (1 - Math.cos((now - t0)/1000*1.6))/2; $('grip').value = Math.round(st.grip*100); syncOut(); dirty = true; }
    if (tw) { const k = Math.min(1, (now - tw.t)/(reduce ? 1 : 900)), e = k < 0.5 ? 2*k*k : 1 - ((-2*k + 2)**2)/2;
      ['grip', 'spr', 'wf', 'wd'].forEach(key => st[key] = tw.from[key] + (tw.to[key] - tw.from[key])*e);
      if (k < 1) { const Pt = poseFromState(); } // the preset blend itself moves with st.grip
      $('grip').value = Math.round(st.grip*100); $('spr').value = Math.round(st.spr); $('wf').value = Math.round(st.wf); $('wd').value = Math.round(st.wd); syncOut(); dirty = true;
      if (k === 1) { tw = null; if (tour) tour.t = now; } }
    if (tour && !tw && now - tour.t > 1300) { tour.i++; if (tour.i >= TOUR.length) stopTour(); else setTargets(...TOUR[tour.i]); }
    const ta = st.locked ? 0 : 0.32; if (Math.abs(pawlA - ta) > 0.001) { pawlA += (ta - pawlA)*(reduce ? 1 : 0.2); updateLockGeo(); }
    if (dirty) { dirty = false; applyPose(); }
    if (camTw) { const k = Math.min(1, (now - camTw.t)/650), e = k < 0.5 ? 2*k*k : 1 - ((-2*k + 2)**2)/2; C.position.lerpVectors(camTw.p0, camTw.p1, e); O.target.lerpVectors(camTw.q0, camTw.q1, e); if (k === 1) camTw = null; }
    O.update();
    const place = (el, a, n, on) => { if (!on) { el.style.display = 'none'; return; } a.getWorldPosition(tv); if (n) { tn.copy(n).applyQuaternion(a.getWorldQuaternion(tq)); if (tn.dot(C.position.clone().sub(tv)) < 0) { el.style.display = 'none'; return; } }
      tv.project(C); if (tv.z > 1 || Math.abs(tv.x) > 1.05 || Math.abs(tv.y) > 1.05) { el.style.display = 'none'; return; } el.style.display = 'block'; el.style.transform = `translate(${(tv.x + 1)/2*w}px,${(1 - tv.y)/2*h}px) translate(-50%,-50%)`; };
    tags.forEach(t => { const p = A.PARTS[t.k]; place(t.el, t.a, t.n, showL && vis[p.l] && (!A.asm || A.stepParts().includes(t.k))); });
    subTags.forEach(s => place(s.el, s.a, null, showL && s.on && vis.actuation));
    REN.render(S, C);
  }
  requestAnimationFrame(loop);
  $('load').remove();
})();
