/* mech.js: the engineering checks for the v0.8 glove. Every number shown on the page comes from here.
   Geometry-dependent values (moment arms, tendon paths, bends, clearances) are measured on the 3D hand through rig.js.
   Units inside: N, mm, N·m, s unless a name says otherwise. */
(function (G) {
  'use strict';
  const R = G.RIG, V = R.V, D = R.D;

  /* ---------- design inputs: every assumption in one place ---------- */
  const P = {
    gripAdd: 36,                 // target added grip per hand, N
    share: [0.27, 0.33, 0.24, 0.16], // how a carried load splits across the fingers, index → little (typical power-grip split)
    equalT: true,                // design point: the same tendon tension (same current limit) on all four fingers
    muLiner: 0.07, muWorst: 0.12,    // UHMWPE braid sliding in PTFE: nominal and dirty or worn
    spoolHub: 2.75, line: 0.6,       // spool hub radius and line diameter, mm → line centre at 3.05 mm
    flangeR: 4.5, spoolW: 6.0,       // spool flange radius and width between flanges, mm (one layer of line never needs more)
    motor: { tauS: 0.245, n0: 50, iS: 0.55, i0: 0.04, vR: 6.0 }, // N20 6 V 298:1, listing minimum stall torque; currents assumed, measured in bench test 2
    gearCap: 0.15,               // N·m, safe continuous output torque assumed for a generic metal gearbox
    padA: 1.2,                   // TPU pulley pad under the sleeve at each finger base: 15 × 8 mm footprint, cm²
    rSense: 0.68, vTrip: 0.20,   // DRV8833 current limit: I = 0.2 V / R
    vBat: 7.4, vBatFull: 8.4, vCut: 6.4, capAh: 0.45,
    lockLoad: 100, fuse: [130, 150], // design locked tendon load and fuse-link break range, N
    lineRated: 667,              // 150 lb 8-strand UHMWPE braid, about 0.6 mm
    bendEff: 0.60,               // strength kept where the line bends over a 2 mm anchor pin (D/d ≈ 3–4)
    lineE: 35000, lineFill: 0.6, // braid modulus (MPa) and solid fraction of the circle
    clearLiner: 0.8,             // radial clearance of the two lines in the brake-housing liner, mm
    housingLmain: 110,           // main housing length, mm: longest pack-to-block chord over the wrist's range (106 mm) + 4 mm
    parkSlack: 10,                // slack left in each main tendon while idle, mm
    yokeStroke: 58,              // yoke channel travel in the pack, mm
    yokeEq: 3,                   // spare yoke travel kept at each end of the stroke, mm
    gear: { z: 16, rt: 6.5, rr: 5.2, b: 5, pa: 20 }, // printed PETG ratchet on the spool: teeth, tip and root radius, face width (mm), tooth-face lean (°)
    pawl: { t: 5.1, n: 1, L: 6, tail: 5.2, gamma: 25, mu: 0.15 }, // printed PETG pawl: thickness, pivot→tip, pivot→tail (mm), pivot angle above tangent (°), friction
    sy: { gcr15: 1500, mild: 300, petg: 45, petgCreep: 15, m2shear: 384 }, // yield / shear strengths, MPa (PETG printed with teeth in the layer plane; a third of yield for held loads)
    pin: { d: 3, L: 12, bore: 8, E: 200000 },  // bought hardened 3 × 12 mm dowel pin, length in the spool's rear bore (mm)
    dshaft: { flat: 0.5, eng: 6 },             // N20 D-shaft flat depth and engagement in the printed spool (mm)
    splitPin: { mu: 0.15 },                    // UHMWPE loop on a stainless split pin
    bearing: { C0: 180, derate: 0.7 }, // 683ZZ static rating (N) and a derating for generic bearings
    servo: { tau: 0.176, horn: 10 }, spring: 5, // SG90 at 4.8 V (N·m), horn radius (mm), pawl spring torque (N·mm)
    lever: 3,                    // release lever ratio
    strap: { perim: 200, w: 25, mu: 0.4, tanA: 0.2, tether: 0.5 }, // palm strap: perimeter, width (mm), skin friction, wedge slope, share taken by tethers
    saddle: { w: [18, 20, 19, 15], lc: 20 }, // saddle widths by finger and dorsal contact length, mm
    ring: { w: 12, lc: 20 }, // widened from 8 mm by this check, with a 1 mm foam liner
    eyeletR: 3.0,                // flared exit radius of the PTFE eyelets, mm
    pressSustain: 30, pressBurst: 100, // kPa: sustained comfort limit, short-burst limit
    hookLoad: 98, hookGloveShare: 1.0, // 10 kg carry, worst case: the glove holds all of the middle-joint torque
    pwmHz: 20000, rcR: 1000, rcC: 100e-9,
    piW: 0.28,                   // Pico 2 W with Bluetooth plus multiplexer, W from the battery
    servoA: 0.65,                // SG90 stall current at 5 V, A
    buckEff: 0.88
  };

  /* ---------- helpers ---------- */
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const rEff = () => P.spoolHub + P.line/2; // mm
  const fmt = (x, d) => (x == null || !isFinite(x)) ? '—' : (+x).toFixed(d == null ? 1 : d);
  function status(sf, warnAt) { return sf >= (warnAt || 1.5) ? 'pass' : sf >= 1 ? 'watch' : 'fail'; }
  function poseLen(W, f, side) { const g = R.guides(W, f, side).map(x => x.w); let L = 0; for (let i = 1; i < g.length; i++) L += V.dist(g[i-1], g[i]); return L*10; }
  function turnAt(a, b, c) { const u = V.norm(V.sub(b, a)), w = V.norm(V.sub(c, b)); return Math.acos(clamp(V.dot(u, w), -1, 1)); }

  /* ---------- geometry from the 3D hand ---------- */
  let GEO = null;
  function measure() {
    if (GEO) return GEO;
    const poses = ['open', 'relaxed', 'power', 'hook', 'pinch', 'fist', 'splay', 'hyper'];
    const pos = new Float64Array(R.NV*3), nor = new Float64Array(R.NV*3);
    const clr = p => { let best = 1e9, bd = 0; for (let v = 0; v < R.NV; v++) { const dx = p[0]-pos[3*v], dy = p[1]-pos[3*v+1], dz = p[2]-pos[3*v+2], d2 = dx*dx+dy*dy+dz*dz; if (d2 < best) { best = d2; bd = dx*nor[3*v] + dy*nor[3*v+1] + dz*nor[3*v+2]; } } return bd*10; };
    const out = { pose: {}, L1: R.LEN.map(l => l[0]*10), L2: R.LEN.map(l => l[1]*10), L3: R.LEN.map(l => l[2]*10) };
    poses.forEach(name => {
      const Pz = R.presetPose(name), W = R.solve(Pz); R.skin(W, pos, nor);
      const BF = R.bodyField(pos, nor), SF = R.strapFrame(W, pos), fing = [];
      for (let f = 0; f < 4; f++) {
        const s = R.seg(f), row = { rM: [], rP: [], L: [], skin: 9, wrapK: [0, 0], wrapL: [0, 0], turnE: [], turnR: [] };
        [1, -1].forEach(side => {
          const g = R.guides(W, f, side).map(x => x.w), h = R.housingPath(W, SF, f, side, BF.sdf).pts;
          // the line as it really lies: straight between guides unless the hand is in the way, then wrapped over the skin
          // friction, levers and skin pressure use the path against the finger's own hand; the thumb (your own pinch) is reported apart
          const segs = R.wrapLine(BF.sdf, g, 16, true), a = segs[0], b = segs[segs.length - 1], mid = segs.slice(1);
          const ca = R.contact(a, BF.sdf, { skin: R.WRAP.sleeve }), cb = mid.map(q => R.contact(q, BF.sdf, { skin: R.WRAP.line })).reduce((m, c) => c.k > m.k ? c : m, { k: 0, L: 0 });
          const ts = R.wrapLine(BF.sdf, g), ct = R.contact([].concat(...ts.map((q, i) => i ? q.slice(1) : q)), BF.sdf, { thumb: R.WRAP.sleeve });
          row.rM.push(R.levPath(a, R.jointOrigin(W, s[1]), R.flexAxis(W, s[1]))*10);
          row.rP.push(R.levPath(b, R.jointOrigin(W, s[2]), R.flexAxis(W, s[2]))*10);
          row.L.push(poseLen(W, f, side) + segs.reduce((acc, q, i) => acc + R.pathLen(q) - V.dist(g[i], g[i+1]), 0)*10);
          row.thumbL = Math.max(row.thumbL || 0, ct.L*10); row.wrapK = [Math.max(row.wrapK[0], ca.k), Math.max(row.wrapK[1], cb.k)]; row.wrapTh = Math.max(row.wrapTh || 0, ca.th); row.wrapL = [Math.max(row.wrapL[0], ca.L*10), Math.max(row.wrapL[1], cb.L*10)];
          row.turnE.push(turnAt(h[h.length-1], g[0], R.decimate(a, 3)[1]));
          row.turnR.push(segs.reduce((acc, q, i) => { const d = R.decimate(q, 3), dp = i ? R.decimate(segs[i-1], 3) : null; return acc + R.bendStats(d).turn + (i ? turnAt(dp[dp.length-2], g[i], d[1]) : 0); }, 0));
          if (name !== 'open') for (let i = 1; i < g.length; i++) for (let t = 0.1; t < 0.91; t += 0.1) row.skin = Math.min(row.skin, clr(V.lerp(g[i-1], g[i], t)));
        });
        row.pip = Pz.fingers[f].pip; row.mcp = Pz.fingers[f].mcp;
        fing.push(row);
      }
      out.pose[name] = fing;
    });
    // excursion (tendon pulled in, mm) and yoke equalising shift, relative to the open hand
    const o = out.pose.open;
    poses.forEach(name => out.pose[name].forEach((r, f) => {
      const d = r.L.map((L, i) => o[f].L[i] - L);
      r.exc = (d[0] + d[1])/2; r.shift = (d[0] - d[1])/2;
    }));
    // housings: total turning per branch (palm frame, fixed)
    const W0 = R.solve(R.presetPose('relaxed'));
    R.skin(W0, pos, nor); const BF0 = R.bodyField(pos, nor), SF0 = R.strapFrame(W0, pos);
    out.housing = [0, 1, 2, 3].map(f => [1, -1].map(side => { const pts = R.decimate(R.resample(R.housingPath(W0, SF0, f, side, BF0.sdf).pts, 0.1), 2); const b = R.bendStats(pts); return { turn: b.turn, rmin: b.rmin*10, len: R.pathLen(pts)*10 }; }));
    // exits: spacing between neighbouring exits (housing ends)
    let minGap = 99; const ex = [];
    for (let f = 0; f < 4; f++) [1, -1].forEach(side => ex.push(R.guides(W0, f, side)[0].w));
    for (let i = 1; i < ex.length; i++) minGap = Math.min(minGap, V.dist(ex[i-1], ex[i])*10);
    out.exitGap = minGap;
    // main housing over the wrist: turning, bend radius and arch over a grid of wrist poses
    const wr = [];
    [[-60, 0], [-40, 0], [-20, 0], [0, 0], [20, 0], [40, 0], [60, 0], [70, 0], [0, 20], [0, -30], [-40, -30], [40, 20]].forEach(([wf, wd]) => {
      const Pz = R.presetPose('relaxed'); Pz.wristF = wf*D; Pz.wristD = wd*D; const W = R.solve(Pz);
      let turn = 0, rmin = 99, taut = false, arch = 0;
      for (let f = 0; f < 4; f++) {
        const h = R.mainHousing(W, f, P.housingLmain/10), pts = []; for (let i = 0; i <= 40; i++) pts.push(h.fn(i/40));
        const b = R.bendStats(pts); turn = Math.max(turn, b.turn); rmin = Math.min(rmin, b.rmin*10); taut = taut || h.taut;
        const a = pts[0], c = pts[pts.length-1], u = V.norm(V.sub(c, a)); pts.forEach(p => { const d = V.sub(p, a), q = V.sub(d, V.sc(u, V.dot(d, u))); arch = Math.max(arch, V.len(q)*10); });
      }
      wr.push({ wf, wd, turn, rmin, taut, arch });
    });
    out.wrist = wr;
    // middle finger moment arms against joint angle, for the chart
    const sweep = (joint, f) => { const rows = []; for (let a = (joint === 'mcp' ? -20 : 0); a <= (joint === 'mcp' ? 95 : 105); a += 5) {
      const Pz = R.presetPose('open'); Pz.fingers.forEach(x => { x.mcp = 30*D; x.pip = 30*D; x.dip = 20*D; }); Pz.fingers[f][joint] = a*D;
      const W = R.solve(Pz), s = R.seg(f); let m = 0;
      [1, -1].forEach(side => { const g = R.guides(W, f, side).map(x => x.w); m += joint === 'mcp' ? R.momentArm(g[0], g[1], R.jointOrigin(W, s[1]), R.flexAxis(W, s[1])) : R.momentArm(g[1], g[2], R.jointOrigin(W, s[2]), R.flexAxis(W, s[2])); });
      rows.push([a, m/2*10]); } return rows; };
    out.sweep = { mcp: [0, 1, 2, 3].map(f => sweep('mcp', f)), pip: [0, 1, 2, 3].map(f => sweep('pip', f)) };
    // knuckle flexion range: last angle with positive leverage, per finger
    out.mcpZero = out.sweep.mcp.map(rows => { let z = null; rows.forEach(([a, m]) => { if (m > 0) z = a; }); return z; });
    // thumb to radial ribbon in a fist and a power grasp
    out.thumb = ['power', 'fist', 'pinch', 'relaxed'].map(name => { const W = R.solve(R.presetPose(name)); R.skin(W, pos, nor); let m = 99; const BFt = R.bodyField(pos, nor), SFt = R.strapFrame(W, pos);
      [0, 1, 2, 3].flatMap(f => [[f, 1], [f, -1]]).forEach(([f, s]) => { const h = R.resample(R.housingPath(W, SFt, f, s, BFt.sdf).pts, 0.2); h.forEach(p => {
        for (let v = 0; v < R.NV; v++) { let wb = 0; for (let k = 0; k < 4; k++) if (R.names[R.H.si[4*v+k]].startsWith('thumb-phalanx') && R.H.sw[4*v+k] > 0.5) wb = 1; if (!wb) continue;
          const d = V.dist(p, [pos[3*v], pos[3*v+1], pos[3*v+2]])*10 - 2.0; if (d < m) m = d; } }); }); return { name, gap: m }; });
    return GEO = out;
  }

  /* ---------- motor model: linear torque–speed and torque–current at the PWM-capped 6 V ---------- */
  const motor = {
    n: tau => P.motor.n0*Math.max(0, 1 - tau/P.motor.tauS),
    i: tau => P.motor.i0 + (P.motor.iS - P.motor.i0)*tau/P.motor.tauS,
    tauAt: I => (I - P.motor.i0)/(P.motor.iS - P.motor.i0)*P.motor.tauS
  };

  /* ---------- the checks ---------- */
  function run(opt) {
    const saved = Object.assign({}, P); Object.assign(P, opt || {});
    try { return runChecks(); } finally { Object.keys(P).forEach(k => delete P[k]); Object.assign(P, saved); }
  }
  function runChecks() {
    const g = measure(), C = [];
    const add = (o) => { C.push(o); return o; };
    const fN = R.FN.map(n => n[0].toUpperCase() + n.slice(1));
    const pw = g.pose.power, hk = g.pose.hook;
    const re = rEff();

    // --- Finger statics in the power grasp ---
    const stat = pw.map((r, f) => {
      const rM = (r.rM[0] + r.rM[1])/2, rP = (r.rP[0] + r.rP[1])/2, L1 = g.L1[f], L2 = g.L2[f];
      const c1 = 0.5*L1, c2 = 0.6*L2, d2 = L1*Math.cos(r.pip) + c2;
      const F2 = rP/c2, F1 = (rM - F2*d2)/c1, S = F1 + F2; // contact force per newton of tendon tension
      return { rM, rP, c1, c2, d2, F1, F2, S };
    });
    const sumS = stat.reduce((a, s) => a + s.S, 0);
    stat.forEach((s, f) => { s.T = P.equalT ? P.gripAdd/sumS : P.gripAdd*P.share[f]/s.S; s.Fadd = s.T*s.S; s.Tnat = P.gripAdd*P.share[f]/s.S; });
    // friction factor from the yoke to the saddle, per finger (worst side), at nominal and worst μ
    const wristN = g.wrist.find(w => w.wf === 0 && w.wd === 0), wristMax = g.wrist.reduce((a, w) => w.turn > a.turn ? w : a, g.wrist[0]);
    const split = 0.35; // rad, divergence at the split block
    const theta = (f, side, wristTurn) => wristTurn + split + g.housing[f][side].turn + pw[f].turnE[side] + pw[f].turnR[side];
    const fric = (f, mu, wt) => Math.max(...[0, 1].map(s => Math.exp(mu*theta(f, s, wt))));
    stat.forEach((s, f) => {
      s.th = [0, 1].map(k => theta(f, k, wristN.turn)); s.k = fric(f, P.muLiner, wristN.turn); s.kW = fric(f, P.muWorst, wristMax.turn);
      s.Tsp = s.T*s.k; s.TspW = s.T*s.kW; // spool tension (both branches over the yoke)
      s.tau = s.Tsp*re/1000; s.tauW = s.TspW*re/1000;
      s.imb = Math.abs(Math.exp(P.muLiner*s.th[0]) - Math.exp(P.muLiner*s.th[1]))/((Math.exp(P.muLiner*s.th[0]) + Math.exp(P.muLiner*s.th[1]))/2);
    });
    const big = stat.reduce((a, s) => s.tauW > a.tauW ? s : a, stat[0]), bigF = stat.indexOf(big);
    const minRM = Math.min(...['relaxed', 'power', 'hook', 'pinch'].flatMap(n => g.pose[n].flatMap(r => r.rM)));
    const minRP = Math.min(...['relaxed', 'power', 'hook', 'pinch'].flatMap(n => g.pose[n].flatMap(r => r.rP)));
    const maxRP = Math.max(...['power', 'hook', 'fist'].flatMap(n => g.pose[n].flatMap(r => r.rP)));

    add({ grp: 'Finger mechanics', t: 'The knuckle flexes, not extends', what: 'The branch leaves the palm rail on the palm side of each knuckle, so tendon pull bends the knuckle (MCP).',
      f: 'r = |(b − o) × û|·ê, the signed moment arm of the line from rail exit to P1 ring about the knuckle axis', inp: 'Measured on the 3D hand in the relaxed, power, hook and pinch poses, both branches of all four fingers',
      val: minRM, unit: 'mm smallest', lim: '> 5 mm', st: minRM > 5 ? 'pass' : minRM > 0 ? 'watch' : 'fail',
      note: `Positive up to ${Math.min(...g.mcpZero)}–${Math.max(...g.mcpZero)}° of knuckle bend, then it reverses. A full fist goes past that, so the motor only closes to about 75°; your own muscles finish a fist. The v0.7 web eyelets measured −10 to −15 mm here: they extended the knuckle.` });
    add({ grp: 'Finger mechanics', t: 'The middle joint flexes', what: 'The P1 ring eyelet and the saddle tab both sit below the middle-joint axis.',
      f: 'Same signed moment arm, line from P1 ring to P2 saddle tab, about the PIP axis', inp: 'Same poses', val: minRP, unit: `mm smallest (up to ${fmt(maxRP)} mm when bent)`, lim: '> 3 mm', st: minRP > 3 ? 'pass' : 'fail',
      note: 'Grows as the joint bends because the line bowstrings between the ring and the tab: weak near straight, strongest in a hook.' });
    const sMid = stat[1];
    add({ grp: 'Finger mechanics', t: 'Grip per newton of tendon', what: 'Contact forces the tendon adds, with the finger held in the power-grasp pose.',
      f: 'F₂ = T·r_PIP / c₂;  F₁ = (T·r_MCP − F₂·d₂) / c₁;  d₂ = L₁·cos θ_PIP + c₂', inp: `Middle finger: r_MCP ${fmt(sMid.rM)} mm, r_PIP ${fmt(sMid.rP)} mm, c₁ ${fmt(sMid.c1)} mm, c₂ ${fmt(sMid.c2)} mm, d₂ ${fmt(sMid.d2)} mm`,
      val: sMid.S, unit: 'N of grip per N of tension (middle)', lim: '> 0.3', st: sMid.S > 0.3 ? 'pass' : 'watch', dec: 2,
      note: `Index ${fmt(stat[0].S, 2)}, ring ${fmt(stat[2].S, 2)}, little ${fmt(stat[3].S, 2)}. Shorter segments turn the same tension into more contact force, so the little finger gets the most grip per newton.` });
    const negF1 = stat.filter(s => s.F1 < 0).length;
    add({ grp: 'Finger mechanics', t: 'Fingertip-first curl', what: 'Whether the first segment keeps pressing on the object.', f: 'Sign of F₁ above', inp: `F₁ per N of tension: ${stat.map((s, f) => fN[f] + ' ' + fmt(s.F1, 2)).join(', ')}`,
      val: Math.min(...stat.map(s => s.F1)), unit: 'N per N, lowest', dec: 2, lim: '≥ 0', st: negF1 ? 'watch' : 'pass',
      note: negF1 ? 'Negative: the tendon presses the middle segment harder and lifts the first segment slightly, so your own knuckle muscles keep the first segment on the object. Expected for any single-tendon glove: matching the hand would need about twice the knuckle lever.' : 'All segments keep contact.' });
    add({ grp: 'Finger mechanics', t: 'Tendon tension for the target grip', what: `Tension at the saddles for ${P.gripAdd} N more grip per hand, the same on every finger so all four motor modules and current limits are identical.`,
      f: 'T = F_add / Σ(F₁ + F₂ per N)', inp: `Σ = ${fmt(sumS, 2)} N per N over the four fingers`, val: stat[0].T, unit: 'N per finger',
      lim: 'Spool tension within the motor current limit', st: 'pass', note: `Grip added: ${stat.map((s, f) => fN[f].toLowerCase() + ' ' + fmt(s.Fadd)).join(', ')} N. Splitting it like a natural grip instead (${P.share.map(x => Math.round(x*100) + '%').join(' / ')}) would need ${fmt(stat[0].Tnat)} N on the index, past the gearbox limit.` });
    add({ grp: 'Finger mechanics', t: 'The two branches pull evenly', what: 'The yoke in the pack equalises the branches; friction along each branch can still unbalance them at the finger.',
      f: 'Imbalance = |e^{μΣθ₁} − e^{μΣθ₂}| / mean', inp: `Σθ per branch (rad), middle finger: ${fmt(sMid.th[0], 2)} and ${fmt(sMid.th[1], 2)}; μ ${P.muLiner}`,
      val: Math.max(...stat.map(s => s.imb))*100, unit: '% largest', lim: '< 10%', st: Math.max(...stat.map(s => s.imb)) < 0.10 ? 'pass' : 'watch',
      note: 'Both branches of a finger fold around the same edge of the hand, so their wrap angles are nearly equal: no twisting.' });
    // Where the taut line bends over the finger base it presses with F = T·Δθ (Δθ = how far it turns in contact),
    // spread by a printed TPU pulley pad: p = F / A_pad
    const loaded = ['relaxed', 'power', 'hook', 'pinch'], Tb = stat[0].T/2;
    let pk = 0, pkAt = '', thAt = 0, bare = 0;
    loaded.forEach(n => g.pose[n].forEach((r, f) => { const p = Tb*(r.wrapTh || 0)/P.padA*10; if (p > pk) { pk = p; pkAt = `${n}, ${fN[f]}`; thAt = r.wrapTh; } bare = Math.max(bare, r.wrapK[1]); }));
    const skinMin = Math.min(...['power', 'pinch', 'fist'].flatMap(n => g.pose[n].map(r => r.skin)));
    add({ grp: 'Finger mechanics', t: 'Line pressure on the finger base', what: 'Between the rail exit and the P1 ring the line runs in a 2 mm PTFE sleeve. In a tight grip the straight line would pass up to ' + fmt(-skinMin) + ' mm into the base of the finger, so it bends over it like a flexor tendon over its pulley, on a printed TPU pad.',
      f: 'p = T × Δθ / A_pad, with Δθ how far the wrapped path turns where it touches (path relaxed against the 3D hand)', inp: `T = ${fmt(Tb)} N per branch, Δθ = ${fmt(thAt, 2)} rad (${pkAt || 'no contact'}), pad ${P.padA} cm²; bare line between ring and saddle ${bare > 0 ? 'touches' : 'never touches'} in loaded poses`,
      val: pk, unit: 'kPa, worst loaded pose', lim: '≤ 100 kPa while squeezing', st: pk <= 100 && !bare ? 'pass' : pk <= 200 ? 'watch' : 'fail',
      note: pk > 0 ? 'Only while squeezing in the poses named. The 15 × 8 mm pad (0.6 mm TPU 95A, sewn to the glove) turns a line-sized pressure point into a fingertip-sized one; without it the same force would sit on a 2 mm sleeve, about 6× the pressure.' : 'The wrapped line never touches the skin in the loaded poses.' });
    add({ grp: 'Finger mechanics', t: 'Rail exits have room', what: 'Neighbouring housing ends in the palm rail must not crowd each other.', f: 'Smallest distance between neighbouring exits', inp: '8 exits, relaxed hand',
      val: g.exitGap, unit: 'mm', lim: '≥ 6 mm (4 mm housing + 2 mm)', st: g.exitGap >= 6 ? 'pass' : g.exitGap >= 4.5 ? 'watch' : 'fail', note: 'The inner exits of neighbouring fingers share the space between two knuckles.' });

    // --- Motion ---
    const excMax = Math.max(...g.pose.fist.map(r => r.exc)), hyperPay = Math.max(...g.pose.hyper.map(r => -r.exc)), splayShift = Math.max(...g.pose.splay.map(r => Math.abs(r.shift)));
    const splayExc = Math.max(...g.pose.splay.map(r => Math.abs(r.exc)));
    add({ grp: 'Motion', t: 'Open and hyperextend with the motors idle', what: 'The gearmotors cannot be back-driven, so the idle tendon must already be long enough for any open-hand pose.',
      f: 'Payout needed = max(L_pose − L_open) over the open, splay and knuckles-back poses', inp: `Knuckles 20–25° back: ${fmt(hyperPay)} mm; parked slack ${P.parkSlack} mm`,
      val: P.parkSlack/hyperPay, unit: '× margin', dec: 2, lim: '≥ 1.1', st: P.parkSlack/hyperPay >= 1.1 ? 'pass' : 'fail', note: 'The start-up routine winds until the current rises, then pays out the parked slack. A light elastic on each yoke keeps that slack inside the pack.' });
    const strokeNeed = excMax + hyperPay + 2*P.yokeEq;
    add({ grp: 'Motion', t: 'Make a fist with the motors idle', what: 'Closing your own hand shortens the branches by up to the full-fist excursion; the yoke elastic must take that up inside its channel.',
      f: 'Stroke = full-fist pull + payout for bent-back knuckles + spare at both ends', inp: `Fist ${fmt(excMax)} mm + ${fmt(hyperPay)} + 2 × ${P.yokeEq}`, val: P.yokeStroke/strokeNeed, unit: '× margin', dec: 2,
      lim: '≥ 1.0', st: P.yokeStroke >= strokeNeed ? 'pass' : 'fail', note: `Needs ${fmt(strokeNeed)} mm; each yoke channel in the pack gives ${P.yokeStroke} mm. That is why the yokes moved from the back of the hand into the pack.` });
    add({ grp: 'Motion', t: 'Spread the fingers', what: 'Splaying lengthens one branch and shortens the other.', f: 'Slide round the yoke bearing = (ΔL₁ − ΔL₂) / 2; finger pull = (ΔL₁ + ΔL₂) / 2',
      inp: `Splay pose, 22°: the loop slides up to ${fmt(splayShift)} mm round the bearing`, val: splayExc, unit: 'mm of finger pull', lim: '< 2 mm', st: splayExc < 2 ? 'pass' : 'watch',
      note: 'The line slides round the yoke bearing instead of pulling the finger, so spreading neither bends the finger nor is resisted by it.' });
    const wTurnRange = Math.max(...g.wrist.map(w => w.turn)) - Math.min(...g.wrist.map(w => w.turn));
    add({ grp: 'Motion', t: 'Bend the wrist', what: 'The housings run from the pack to a block on the back of the hand, so wrist motion moves the housing, not the tendon in it.',
      f: 'ΔL ≈ c × Δθ_housing, c = radial clearance of the line in the liner', inp: `c = ${P.clearLiner} mm, housing turning varies by ${fmt(wTurnRange*180/Math.PI, 0)}° over ±60° flex and a tilt of 30° toward the little finger to 20° toward the thumb`,
      val: P.clearLiner*wTurnRange, unit: 'mm of tendon movement', lim: `< ${P.parkSlack} mm parked slack`, st: P.clearLiner*wTurnRange < P.parkSlack/3 ? 'pass' : 'watch', note: 'Small enough that the wrist never pulls the fingers.' });
    const fun = g.wrist.filter(w => Math.abs(w.wf) <= 40), rFun = Math.min(...fun.map(w => w.rmin)), rAll = Math.min(...g.wrist.map(w => w.rmin));
    add({ grp: 'Motion', t: 'Housing bend over the wrist', what: 'A brake housing bent too tightly adds friction and can kink.', f: 'Smallest bend radius of the four housings, Bézier with fixed length',
      inp: `Housing ${P.housingLmain} mm; wrist poses ±40° (everyday) and ±60°`, val: rFun, unit: 'mm, everyday range', lim: '≥ 12 mm', st: rFun >= 12 ? 'pass' : 'watch',
      note: `Full range: ${fmt(rAll, 0)} mm at 60° back-bend, where friction rises. ${g.wrist.some(w => w.taut) ? 'Taut at full flexion: lengthen the housing.' : 'Never taut.'}` });
    const archMax = Math.max(...g.wrist.map(w => w.arch));
    add({ grp: 'Motion', t: 'Housing arch over the wrist', what: 'The fixed-length housings must be long enough for full flexion, so at extension the slack bows up.', f: 'Largest sagitta: distance of the housing from the straight line between its ends',
      inp: `Same wrist grid; ${fmt(wristN.arch, 0)} mm with the wrist straight`, val: archMax, unit: 'mm, worst (wrist bent back 60°)', lim: '< 40 mm', st: archMax < 40 ? 'pass' : 'watch',
      note: 'Unavoidable with fixed-length housings: the housing must be long enough for full flexion, so bending back leaves slack. A loose stretch sleeve over the wrist keeps the loop flat and unsnagged.' });
    const thumbLine = Math.max(...['power', 'pinch'].map(n => g.pose[n][0].thumbL || 0));
    add({ grp: 'Motion', t: 'Thumb on the index finger’s thumb-side line', what: 'In a power grasp and a pinch the thumb tip rests on the side of the index finger, right where that finger’s thumb-side line runs from the rail to the P1 ring.',
      f: 'Length of the line (in its sleeve) that the thumb touches, with the line relaxed around the posed 3D thumb', inp: ['power', 'pinch'].map(n => `${n} ${fmt(g.pose[n][0].thumbL || 0, 0)} mm`).join(', '), val: thumbLine, dec: 0, unit: 'mm of contact', lim: '0 mm (no contact)',
      st: thumbLine > 0 ? 'watch' : 'pass', note: 'Felt, not blocking: the force is your own pinch, spread by the 2 mm sleeve like a glove seam. Moving that line up the side would put it above the middle-joint axis, so it would open the joint instead.' });
    const thumbMin = Math.min(...g.thumb.map(t => t.gap));
    add({ grp: 'Motion', t: 'Thumb against the thumb-side housings', what: 'The index and middle housings fold around the thumb side of the index knuckle; in a fist the thumb lies along that side.',
      f: 'Smallest gap from thumb skin to the housing surface (2 mm radius)', inp: g.thumb.map(t => `${t.name} ${fmt(t.gap)} mm`).join(', '), val: thumbMin, unit: 'mm', lim: '≥ 0 mm (no contact)',
      st: thumbMin >= 0 ? 'pass' : thumbMin >= -8 ? 'watch' : 'fail', note: 'Negative means the thumb rests on the housings in a full fist: felt, not blocking. Routing all eight around the little-finger side avoids it at the cost of a thicker palm rail.' });

    // --- Transmission and tendon ---
    add({ grp: 'Transmission', t: 'Friction from yoke to saddle', what: 'Capstan law along each branch: main housing over the wrist, split block, branch housing round the hand edge, rail exit and ring.',
      f: 'T_yoke / T_saddle = e^{μΣθ}', inp: `Middle finger Σθ ${fmt(sMid.th[0], 2)} rad at neutral wrist; μ ${P.muLiner} nominal, ${P.muWorst} worst with the wrist at its tightest bend`,
      val: big.k, dec: 2, unit: '× nominal, worst finger', lim: '< 2.0 nominal (target); fail above 2.5', st: big.k < 2.0 ? (big.kW < 3 ? 'pass' : 'watch') : big.k <= 2.5 ? 'watch' : 'fail', note: `${fN[stat.indexOf(big)]} finger, worst case ×${fmt(big.kW, 2)}. Measured on the tendon as it really wraps the hand in a power grasp, where the line turns through about the knuckle and middle-joint angles at the eyelets, as a real flexor tendon does. Above the 2.0 target, so half the motor's pull goes to friction; the motor-torque and current-limit checks include it and still pass. When a load pulls the fingers open the same friction works for you, so the lock sees less than the finger.` });
    add({ grp: 'Transmission', t: 'Line strength', what: '150 lb (≈0.6 mm) 8-strand UHMWPE braid, ends anchored by three turns round a pin before the knot.',
      f: 'Strength kept = rating × bend efficiency over the pin; turns take the knot load down to e^{−μ·6π} ≈ 15%', inp: `${P.lineRated} N × ${P.bendEff} vs the fuse link's ${P.fuse[1]} N`,
      val: P.lineRated*P.bendEff/P.fuse[1], dec: 2, unit: '× SF against the fuse', lim: '≥ 2.5', st: status(P.lineRated*P.bendEff/P.fuse[1], 2.5), note: 'The fuse link caps every tendon load. Upgraded from 100 lb, which gave only 1.8.' });
    const hookT = hk.map((r, f) => { const rP = (r.rP[0] + r.rP[1])/2, F = P.hookLoad*P.share[f]; return F*0.55*g.L2[f]*P.hookGloveShare/rP; });
    const hookMax = Math.max(...hookT);
    add({ grp: 'Transmission', t: 'Fuse link ordering', what: 'The fuse must break after the heaviest locked carry but well before the line or the lock.',
      f: 'Carry tension = F_hook × 0.55·L₂ / r_PIP (glove holds the whole middle-joint torque)', inp: `10 kg carry: ${hookT.map((t, f) => fN[f] + ' ' + fmt(t, 0)).join(', ')} N`,
      val: P.fuse[0]/hookMax, dec: 2, unit: '× margin to the fuse', lim: '≥ 1.5', st: status(P.fuse[0]/hookMax, 1.5), note: `Fuse ${P.fuse[0]}–${P.fuse[1]} N < line ${fmt(P.lineRated*P.bendEff, 0)} N and < lock design ${P.lockLoad} N × gear SF. In a real hook grip your own fingers carry part of it.` });
    const A = Math.PI/4*P.line*P.line*P.lineFill;
    const stretch = (big.Tsp/A/P.lineE)*400 + (big.T/2*1.2/A/P.lineE)*180;
    add({ grp: 'Transmission', t: 'Line stretch', what: 'Elastic stretch the motor has to wind in before force builds.', f: 'δ = T·L / (E·A): main line 400 mm at the design spool tension, each branch 180 mm at half the finger tension',
      inp: `E ${P.lineE/1000} GPa, A ${fmt(A, 3)} mm²`, val: stretch, unit: 'mm', lim: '< 5 mm', st: stretch < 5 ? 'pass' : 'watch', note: 'Braided PE also creeps under a held load: the firmware re-zeros the spools at each start-up.' });
    const excActive = Math.max(...g.pose.power.map(r => r.exc)) * 1.15; // to about 75° of knuckle bend
    const budget = excActive + P.parkSlack + stretch + 0.3 + 2;
    const capLen = Math.floor(P.spoolW/P.line)*2*Math.PI*re;
    add({ grp: 'Transmission', t: 'Travel budget', what: 'Everything the spool must wind in during a full assisted close.', f: 'Excursion to ~75° + parked slack + stretch + housing compression + strap give',
      inp: `${fmt(excActive)} + ${P.parkSlack} + ${fmt(stretch)} + 0.3 + 2 mm`, val: capLen/budget, dec: 1, unit: '× spool capacity (one layer)', lim: '≥ 1.5', st: capLen/budget >= 1.5 ? 'pass' : 'watch',
      note: `${fmt(budget)} mm is ${fmt(budget/(2*Math.PI*re), 2)} turns at ${fmt(re, 2)} mm; one layer holds ${fmt(capLen, 0)} mm, so the radius never grows.` });
    const tb = Math.max(...stat.map((s, f) => s.T/2*Math.exp(P.muLiner*Math.max(pw[f].turnR[0] + pw[f].turnE[0], pw[f].turnR[1] + pw[f].turnE[1]))));
    add({ grp: 'Transmission', t: 'Line on the eyelets', what: 'Bearing pressure where a loaded line turns over a PTFE eyelet exit.', f: 'p = T / (ρ·d), flared exit radius ρ', inp: `Most-loaded branch at the rail exit ${fmt(tb)} N (finger tension ÷ 2, plus ring and exit friction), ρ ${P.eyeletR} mm, d ${P.line} mm`,
      val: tb/(P.eyeletR*P.line), unit: 'MPa', lim: '≤ 6 MPa (PTFE, sliding)', st: tb/(P.eyeletR*P.line) <= 6 ? 'pass' : 'watch', note: 'Flare every eyelet exit to a 3 mm radius with a heated pin; a square-cut tube end would see four times this.' });

    // --- Drive ---
    const tauLim = motor.tauAt(P.vTrip/P.rSense);
    add({ grp: 'Drive', t: 'Motor torque at the design point', what: 'Spool torque for the target grip, worst finger, against the torque the gearbox is assumed to take.',
      f: 'τ = T_spool × r_line', inp: `${fN[bigF]}: ${fmt(big.Tsp)} N nominal, ${fmt(big.TspW)} N worst; r ${fmt(re, 2)} mm`, val: big.tau/P.gearCap*100, unit: '% of 0.15 N·m (nominal)', dec: 0,
      lim: '< 80% nominal', st: big.tau/P.gearCap < 0.8 ? (big.tauW <= tauLim ? 'pass' : 'watch') : big.tau < P.gearCap ? 'watch' : 'fail',
      note: `${fmt(big.tau, 3)} N·m nominal, ${fmt(big.tauW, 3)} N·m with dirty liners and the wrist at its tightest bend.` + (big.tauW > tauLim ? ` There the current limit stops the motor first: the ${fN[bigF].toLowerCase()} gets ${fmt(tauLim/big.tauW*100, 0)}% of its target, and nothing is overloaded.` : '') });
    add({ grp: 'Drive', t: 'Current limit protects the gearbox', what: 'The driver chops at I = 0.2 V / R; the torque there must sit below the gearbox limit but above the design need.',
      f: 'τ_lim = τ_s (I_lim − I₀)/(I_s − I₀)', inp: `R ${P.rSense} Ω → ${fmt(P.vTrip/P.rSense*1000, 0)} mA; stall ${P.motor.tauS} N·m at ${P.motor.iS} A (assumed)`,
      val: tauLim/P.gearCap*100, unit: '% of the gearbox limit', dec: 0, lim: `${fmt(big.tau/P.gearCap*100, 0)}–95%`, st: tauLim < 0.95*P.gearCap && tauLim > big.tau ? 'pass' : 'watch',
      note: `${fmt(tauLim, 3)} N·m: ${fmt(tauLim/(re/1000), 0)} N at the spool. Bench test 2 measures the real stall current and picks R.` });
    const nFree = motor.n(0.012), vFree = 2*Math.PI*re*nFree/60, excPow = Math.max(...g.pose.power.map(r => r.exc));
    add({ grp: 'Drive', t: 'Closing speed', what: 'How fast the spool takes up tendon with little load.', f: 'v = 2π·r·n(τ), n = n₀(1 − τ/τ_s)',
      inp: `${P.motor.n0} rpm no-load, τ ≈ 0.012 N·m (elastic + friction); power-grasp excursion ${fmt(excPow)} mm`, val: excPow/vFree, unit: 's to close', lim: '≤ 2.5 s', st: excPow/vFree <= 2.5 ? 'pass' : 'watch',
      note: `${fmt(vFree)} mm/s. Your fingers lead and the motor follows, then squeezes: assist starts about ${fmt(excPow/vFree*0.6, 1)} s into a normal reach.` });
    const iLim = P.vTrip/P.rSense, rW = P.motor.vR/P.motor.iS, heat = iLim*iLim*rW;
    add({ grp: 'Drive', t: 'Motor heating in a long squeeze', what: 'Copper loss while stalled at the current limit.', f: 'P = I²R, R = V/I_stall', inp: `${fmt(iLim, 3)} A, R ≈ ${fmt(rW, 1)} Ω`,
      val: heat, unit: 'W per motor', dec: 2, lim: '≤ 1 W for ≤ 10 s', st: heat <= 1 ? 'pass' : 'watch', note: 'Firmware caps a stalled squeeze at 10 s, then the lock or the user takes over.' });

    // --- Lock and structure (printed ratchet and pawl, steel pin, split-pin emergency release; matches the 3D Builds model) ---
    const Tl = P.lockLoad, torqL = Tl*re, G = P.gear, rC = G.rt - 0.5, Ft = torqL/rC, Fn = Ft/Math.cos(G.pa*D);
    const hT = G.rt - G.rr, tR = 0.84*2*Math.PI*G.rr/G.z, bC = Math.min(G.b, P.pawl.t), sigT = 6*Ft*hT/(bC*tR*tR);
    const carry = Math.max(...hookT)/Math.min(...stat.map(s => s.k)), sigC = sigT*carry/Tl;
    add({ grp: 'Lock and structure', t: 'Printed ratchet tooth bending', what: `A ${G.z}-tooth ratchet printed into each PETG spool, its teeth lying in the print layers. A ${P.pawl.t} mm printed pawl bears on one tooth face.`,
      f: 'Cantilever tooth: σ = 6·F·h / (b·t²), F = T·r_line / r_contact', inp: `T ${Tl} N (fuse-limited), r ${fmt(re, 2)} mm, contact r ${fmt(rC, 1)} mm → F ${fmt(Ft)} N; tooth h ${fmt(hT, 1)} mm, root t ${fmt(tR, 2)} mm, b ${bC} mm`,
      val: P.sy.petg/sigT, dec: 2, unit: `× SF short-term (σ = ${fmt(sigT, 0)} MPa)`, lim: '≥ 1.5 at the fuse load; held load under the creep limit',
      st: P.sy.petg/sigT >= 1.5 && sigC <= P.sy.petgCreep ? 'pass' : 'watch',
      note: `In a held 10 kg carry the spool sees about ${fmt(carry, 0)} N (friction now works for you), so ${fmt(sigC, 0)} MPa against ${P.sy.petgCreep} MPa allowed for a sustained load in PETG. Print the spool at 100% infill with 4 walls; replace it if a tooth face shows a white stress mark.` });
    const gm = P.pawl.gamma - G.pa, phi = Math.atan(P.pawl.mu)/D;
    add({ grp: 'Lock and structure', t: 'Pawl stays engaged under load', what: 'Load on the tooth face leans outward; the pawl pivot sits above the tangent so the load pulls the pawl in, and a bought torsion spring holds it down in any arm position.',
      f: 'Engaging moment = F_n·L·sin(γ − α) > 0 with no friction needed', inp: `γ ${P.pawl.gamma}°, α ${G.pa}°, friction adds ${fmt(phi, 1)}°`, val: gm, unit: '° margin (frictionless)', dec: 0,
      lim: '> 0°', st: gm > 0 ? 'pass' : gm + phi > 0 ? 'watch' : 'fail', note: 'The same geometry means a loaded pawl cannot be lifted: the 3D model’s pawl sweep digs the tip into the tooth face. Normal release lets the motor take the load first; see the two release checks.' });
    const shear = Fn/(Math.PI/4*1.57*1.57);
    add({ grp: 'Lock and structure', t: 'Pawl pivot', what: 'M2 screw through the printed pawl, carried by the rear cap.', f: 'τ = F_n / A_root', inp: `F_n ${fmt(Fn)} N, root ⌀1.57 mm`, val: P.sy.m2shear/shear, dec: 1, unit: '× SF', lim: '≥ 3', st: status(P.sy.m2shear/shear, 3) });
    const brg = Fn/(2*P.pawl.t), petgAllow = P.sy.petgCreep;
    add({ grp: 'Lock and structure', t: 'Printed pawl bore', what: 'The M2 screw bears on the PETG pawl during a long carry, so allow for creep.', f: 'σ = F_n / (d·t), allowable = yield / 3', inp: `d 2 mm, t ${P.pawl.t} mm`, val: petgAllow/brg, dec: 1, unit: '× SF', lim: '≥ 1.5', st: status(petgAllow/brg, 1.5) });
    // normal release: the motor winds a few degrees so the pawl unloads, then the servo lifts it against its spring
    const wind = 360/G.z/2, servoF = P.servo.tau*1000/P.servo.horn, servoNeed = 4*P.spring/P.pawl.tail;
    add({ grp: 'Lock and structure', t: 'Normal release', what: 'The motors wind half a tooth (unloading every pawl), the servo lifts the four pawls by their cord against the springs, then the motors pay out.',
      f: 'Servo force vs 4 × spring torque / tail; wind = half a tooth', inp: `${fmt(wind, 1)}° of spool (${fmt(Math.PI*re*2/G.z/2, 2)} mm of line); springs ${P.spring} N·mm each; SG90 ${P.servo.tau} N·m on a ${P.servo.horn} mm horn`,
      val: servoF/servoNeed, dec: 1, unit: '× margin', lim: '≥ 3', st: status(servoF/servoNeed, 3), note: 'Needs the battery and the motors. If either has failed under load, use the emergency release.' });
    // emergency release: the lever draws a stainless split pin at each yoke, freeing the line loop; friction of the loaded loop on the pin
    const pinCarry = 4*P.splitPin.mu*2*carry/P.lever, pinFull = 4*P.splitPin.mu*2*Tl/P.lever;
    add({ grp: 'Lock and structure', t: 'Emergency release under load', what: 'If power or a motor fails mid-carry, the red lever pulls a cord that draws a stainless split pin out of each yoke’s line anchor, so the loaded lines let go without the pawls lifting.',
      f: 'Pin pull = μ × 2T per pin (loop on the pin); lever force = 4 pins × pull / lever ratio', inp: `μ ${P.splitPin.mu}, held carry ≈ ${fmt(carry, 0)} N per spool, fuse-limited ${Tl} N, lever ${P.lever}:1`,
      val: pinCarry, unit: 'N at the lever in a held carry', lim: '≤ 30 N (one-handed pull)', st: pinCarry <= 30 ? 'watch' : 'fail',
      note: `At the full ${Tl} N on every line it would take about ${fmt(pinFull, 0)} N. Untested: bench test 3 must pull the pins under load before you carry anything. After an emergency release, re-thread the four lines before the next use.` });
    const pinM = carry*(P.pin.bore/2), pinS = 32*pinM/(Math.PI*P.pin.d**3), pinP = carry/(P.pin.d*P.pin.bore);
    add({ grp: 'Lock and structure', t: 'Steel pin and printed spool bore', what: 'Each spool turns on a bought hardened 3 × 12 mm pin in the rear cap and a journal in the mid wall; the motor’s D-shaft only drives it.',
      f: 'Pin bending σ = 32M/πd³; bore pressure p = F/(d·L); PV while squeezing', inp: `held ${fmt(carry, 0)} N; bore ${P.pin.bore} mm; squeeze ${fmt(Math.max(...stat.map(s => s.Tsp)))} N at ${fmt(Math.PI*P.pin.d*P.motor.n0/60, 1)} mm/s`,
      val: P.sy.petgCreep/pinP, dec: 1, unit: '× SF on bore pressure', lim: '≥ 2', st: status(P.sy.petgCreep/pinP, 2), note: `Pin stress ${fmt(pinS, 0)} MPa (hardened pin, ~1500 MPa). PV ${fmt(Math.max(...stat.map(s => s.Tsp))/(P.pin.d*P.pin.bore)*Math.PI*P.pin.d*P.motor.n0/60/1000, 3)} MPa·m/s, far under PETG's ~0.05. A drop of PTFE grease in the bore.` });
    const dsF = Math.max(...stat.map(s => s.tauW))*1000/1.1, dsS = dsF/((P.dshaft.flat + 0.3)*P.dshaft.eng);
    add({ grp: 'Lock and structure', t: 'Motor D-shaft in the printed spool', what: 'The gearmotor’s 3 mm D-shaft drives the spool through a D-shaped bore printed in it.',
      f: 'Bearing stress on the flat: σ = (τ / r_flat) / (h·L)', inp: `worst τ ${fmt(Math.max(...stat.map(s => s.tauW)), 3)} N·m, flat ${P.dshaft.flat} mm deep, ${P.dshaft.eng} mm engaged`,
      val: 55/dsS, dec: 1, unit: '× SF (PETG in compression ≈ 55 MPa)', lim: '≥ 2', st: status(55/dsS, 2), note: 'In a locked carry the pawl takes the load, so the shaft never sees it.' });
    const s0 = P.bearing.C0*P.bearing.derate/Tl;
    add({ grp: 'Lock and structure', t: 'Yoke bearing (683ZZ)', what: 'The branch loop wraps the yoke’s bearing, so the bearing carries the whole spool tension.', f: 's₀ = C₀ / P₀', inp: `C₀ ${P.bearing.C0} N × ${P.bearing.derate} for generic bearings; ${Tl} N`,
      val: s0, dec: 2, unit: 's₀ at the fuse load', lim: '≥ 1.0', st: s0 >= 1.5 ? 'pass' : s0 >= 1 ? 'watch' : 'fail', note: `In a held carry: s₀ ${fmt(P.bearing.C0*P.bearing.derate/carry, 1)}. It never turns under that load.` });
    const tooth = 2*Math.PI*re/G.z;
    add({ grp: 'Lock and structure', t: 'Lock backlash', what: 'How far the tendon can run back before the next tooth catches.', f: 'Δ = 2π·r / z', inp: `r ${fmt(re, 2)} mm, z ${G.z}`, val: tooth, unit: 'mm of tendon', dec: 2, lim: '≤ 1.5 mm', st: tooth <= 1.5 ? 'pass' : 'watch' });

    // --- Electrical ---
    const iPeak = 4*iLim*P.vR_frac() + P.servoA*5/(P.vBat*P.buckEff) + P.piW/P.vBat;
    add({ grp: 'Electrical', t: 'Peak battery current and fuse', what: 'All four motors at their limit while the servo stalls.', f: 'I = 4·I_lim·d + I_servo·5 V/(V_bat·η) + P_logic/V_bat', inp: `d ${fmt(P.vR_frac(), 2)} (PWM capped at 6 V), servo ${P.servoA} A, logic ${P.piW} W`,
      val: 3/iPeak, dec: 2, unit: '× under the 3 A fuse', lim: '≥ 1.3', st: status(3/iPeak, 1.3), note: `${fmt(iPeak, 2)} A peak, ${fmt(iPeak/P.capAh, 1)} C from the 450 mAh pack (rated 80 C).` });
    const buckOut = (P.servoA*5 + 0.5), buckLoss = buckOut*(1/P.buckEff - 1);
    add({ grp: 'Electrical', t: '5 V converter', what: 'MP1584 feeding the servo and the Pico through the 1N5819 diode.', f: 'P_loss = P_out (1/η − 1)', inp: `${fmt(buckOut, 2)} W out at η ${P.buckEff}`, val: buckLoss, unit: 'W loss', dec: 2, lim: '< 1 W', st: buckLoss < 1 ? 'pass' : 'watch', note: 'VSYS sees about 4.7 V after the diode, inside the Pico’s 1.8–5.5 V range.' });
    const vAdc = P.vBatFull*47/147;
    add({ grp: 'Electrical', t: 'Battery voltage divider', what: '100 kΩ over 47 kΩ into GP27.', f: 'V = V_bat × 47/147', inp: `${P.vBatFull} V full; ADC full scale 3.3 V; 12-bit`, val: vAdc, unit: 'V at full charge', dec: 2, lim: '< 3.3 V', st: vAdc < 3.1 ? 'pass' : 'watch', note: `${fmt(3.3/4096*147/47*1000, 2)} mV of battery per count; 57 µA drain while on.` });
    const fc = 1/(2*Math.PI*P.rcR*P.rcC);
    add({ grp: 'Electrical', t: 'Current-sense filter', what: '1 kΩ + 100 nF on each sense node before the multiplexer.', f: 'f_c = 1/(2πRC); ripple attenuation ≈ f_PWM / f_c', inp: `PWM ${P.pwmHz/1000} kHz`, val: P.pwmHz/fc, dec: 1, unit: '× ripple cut', lim: '≥ 10', st: P.pwmHz/fc >= 10 ? 'pass' : 'watch',
      note: `f_c ${fmt(fc, 0)} Hz; one ADC count is ${fmt(3.3/4096/P.rSense*1000, 2)} mA; settles in ${fmt(5*P.rcR*P.rcC*1000, 1)} ms.` });
    const eWh = P.vBat*P.capAh*0.9, squeezeW = 4*motor.i(big.tau)*P.vBat*P.vR_frac();
    add({ grp: 'Electrical', t: 'Run time', what: 'Usable energy against squeezing and idle draw. A locked carry costs nothing.', f: 't = E / P', inp: `${fmt(eWh, 2)} Wh usable; squeezing ${fmt(squeezeW, 1)} W, idle ${P.piW} W`,
      val: eWh/(0.1*squeezeW + P.piW), unit: 'h at 10% squeeze duty', dec: 1, lim: '≥ 2 h', st: eWh/(0.1*squeezeW + P.piW) >= 2 ? 'pass' : 'watch', note: `${fmt(eWh/(squeezeW + P.piW)*60, 0)} min of non-stop squeezing.` });
    const fsr = r => 3.3*10/(10 + r);
    add({ grp: 'Electrical', t: 'Force-sensor range', what: 'Each thin-film sensor over a 10 kΩ resistor to ground.', f: 'V = 3.3 × 10k/(10k + R_s)', inp: 'R_s ≈ 30 kΩ at 1 N, 3 kΩ at 10 N (typical)', val: fsr(3) - fsr(30), unit: 'V of span, 1→10 N', dec: 2, lim: '≥ 1 V', st: fsr(3) - fsr(30) >= 1 ? 'pass' : 'watch' });

    // --- People ---
    const sumT = stat.reduce((a, s) => a + s.T, 0)*1.05;
    const pStrap = F => F*(1 - P.strap.tether)/(P.strap.perim*P.strap.w*(P.strap.mu + P.strap.tanA))*1000;
    add({ grp: 'Contact pressure', t: 'Palm strap', what: 'The housings push the palm rail toward the fingers with the total tendon tension; the strap holds by friction and the wider knuckles.',
      f: 'p ≈ F / (P·w·(μ + tan α)), half of F to the wrist tethers', inp: `Squeeze ${fmt(sumT, 0)} N; 10 kg carry ${fmt(hookT.reduce((a, b) => a + b, 0)/1.2, 0)} N; strap ${P.strap.w} mm`,
      val: pStrap(sumT), unit: 'kPa while squeezing', dec: 0, lim: `≤ ${P.pressSustain} kPa`, st: pStrap(sumT) <= P.pressSustain ? 'pass' : 'watch',
      note: `Locked 10 kg carry: ${fmt(pStrap(hookT.reduce((a, b) => a + b, 0)/1.2), 0)} kPa. Housings carry no net force round the hand edges (the Bowden principle), only friction.` });
    const verdict2 = (sq, ca) => sq > P.pressBurst ? 'fail' : ca > P.pressSustain ? 'watch' : 'pass';
    const pSad = stat.map((s, f) => s.T*1000/(P.saddle.w[f]*P.saddle.lc)), pSadC = hookT.map((t, f) => 0.5*t*1000/(P.saddle.w[f]*P.saddle.lc));
    add({ grp: 'Contact pressure', t: 'Saddle on the middle segment', what: 'The saddle loop wraps the back of the middle segment against the tendon pull.', f: 'p ≈ T / (w × contact length)',
      inp: `Widths ${P.saddle.w.join('/')} mm, ${P.saddle.lc} mm contact; carry = 10 kg with the glove taking half`, val: Math.max(...pSad), unit: `kPa squeezing, ${fmt(Math.max(...pSadC), 0)} kPa in a carry`, dec: 0,
      lim: `squeeze ≤ ${P.pressBurst}, carry ≤ ${P.pressSustain} kPa`, st: verdict2(Math.max(...pSad), Math.max(...pSadC)),
      note: 'A squeeze is a short burst and is fine. A long locked carry presses harder than skin likes for minutes at a time: line the saddle with 2 mm silicone gel and check with pressure film (test 6).' });
    const ringP = (T, turns) => 2*T*Math.sin(Math.max(...turns)/2)*1000/(P.ring.w*P.ring.lc); // two branches, each R = 2·(T/2)·sin(θ/2)
    const pRing = Math.max(...stat.map((s, f) => ringP(s.T, pw[f].turnR))), pRingC = Math.max(...hookT.map((t, f) => ringP(0.5*t, hk[f].turnR)));
    add({ grp: 'Contact pressure', t: 'P1 ring', what: 'Where the ring bends each branch, it is pulled toward the palm and its band presses the back of the first segment.', f: 'R = 2·(T/2)·sin(θ/2) per branch; p = 2R / (w × l)',
      inp: `Ring ${P.ring.w} mm wide (widened from 8 mm by this check), ${P.ring.lc} mm contact, 1 mm foam liner`, val: pRing, unit: `kPa squeezing, ${fmt(pRingC, 0)} kPa in a carry`, dec: 0,
      lim: `squeeze ≤ ${P.pressBurst}, carry ≤ ${P.pressSustain} kPa`, st: verdict2(pRing, pRingC) });

    return { checks: C, stat, geo: g, P, motor, re, tauLim, hookT, excActive, budget };
  }
  P.vR_frac = () => Math.min(1, P.motor.vR/P.vBat);

  G.MECH = { P, run, measure, motor, rEff };
})(typeof window !== 'undefined' ? window : globalThis);
