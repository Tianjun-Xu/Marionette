/* Collision audit for the concept scene (not shipped). Run in the page: await AUDIT.run(). */
(function () {
  const T = THREE;
  const POSES = [
    ['default', { grasp: 'power', grip: 0.35, spr: 0, wf: 0, wd: 0 }],
    ['open', { grasp: 'power', grip: 0, spr: 0, wf: 0, wd: 0 }],
    ['relaxed', { grasp: 'relaxed', grip: 1, spr: 0, wf: 0, wd: 0 }],
    ['power', { grasp: 'power', grip: 1, spr: 0, wf: 0, wd: 0 }],
    ['hook', { grasp: 'hook', grip: 1, spr: 0, wf: 0, wd: 0 }],
    ['pinch', { grasp: 'pinch', grip: 1, spr: 0, wf: 0, wd: 0 }],
    ['fist', { grasp: 'fist', grip: 1, spr: 0, wf: 0, wd: 0 }],
    ['splay', { grasp: 'splay', grip: 1, spr: 0, wf: 0, wd: 0 }],
    ['spread25', { grasp: 'power', grip: 0, spr: 25, wf: 0, wd: 0 }],
    ['hyper', { grasp: 'hyper', grip: 1, spr: 0, wf: 0, wd: 0 }],
    ['wristBack60', { grasp: 'relaxed', grip: 0.6, spr: 0, wf: -60, wd: 0 }],
    ['wristFlex70', { grasp: 'relaxed', grip: 0.6, spr: 0, wf: 70, wd: 0 }],
    ['tiltLittle30', { grasp: 'relaxed', grip: 0.6, spr: 0, wf: 0, wd: -30 }],
    ['tiltThumb20', { grasp: 'relaxed', grip: 0.6, spr: 0, wf: 0, wd: 20 }],
    ['backTilt', { grasp: 'relaxed', grip: 0.6, spr: 0, wf: -40, wd: -30 }]
  ];
  let NAMES = null;
  function names(dbg) {
    if (NAMES) return NAMES; NAMES = new Map();
    for (const p in dbg.meshes) dbg.meshes[p].forEach((m, k) => NAMES.set(m, `${p}#${k}`));
    return NAMES;
  }
  function bodies(dbg, tol, skipParts) {
    const out = [], nm = names(dbg), v = new T.Vector3(), nn = new T.Vector3();
    for (const p in dbg.meshes) for (const m of dbg.meshes[p]) {
      if (m.isInstancedMesh || (skipParts && skipParts.has(p))) continue;
      let o = m, vis = true; while (o) { if (o.visible === false) { vis = false; break; } o = o.parent; }
      if (!vis) continue;
      const g = m.geometry; if (!g || !g.attributes.position || !g.attributes.position.count) continue;
      const pos = g.attributes.position, nor = g.attributes.normal, n = pos.count;
      m.updateWorldMatrix(true, false);
      const M = m.matrixWorld, N = new T.Matrix3().getNormalMatrix(M), P = new Float64Array(n*3);
      const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
      for (let i = 0; i < n; i++) {
        v.fromBufferAttribute(pos, i).applyMatrix4(M);
        if (nor && tol) { nn.fromBufferAttribute(nor, i).applyMatrix3(N).normalize(); v.addScaledVector(nn, -tol); }
        P[3*i] = v.x; P[3*i+1] = v.y; P[3*i+2] = v.z;
        if (v.x < mn[0]) mn[0] = v.x; if (v.y < mn[1]) mn[1] = v.y; if (v.z < mn[2]) mn[2] = v.z;
        if (v.x > mx[0]) mx[0] = v.x; if (v.y > mx[1]) mx[1] = v.y; if (v.z > mx[2]) mx[2] = v.z;
      }
      const I = g.index ? g.index.array : null, nt = I ? I.length/3 : n/3;
      const col = m.material && m.material.color ? '#' + m.material.color.getHexString() : '';
      let asm = null; for (let q = m; q && !asm; q = q.parent) asm = q.userData && q.userData.asm; if (p === 'hand' && !asm) asm = 'glove';
      out.push({ part: p, asm, nm: nm.get(m) + ':' + g.type.replace('Geometry', '').replace('Buffer', '') + col, m, P, I, nt, mn, mx });
    }
    return out;
  }
  const tri = (b, t, o) => { const I = b.I, a = I ? I[3*t] : 3*t, c = I ? I[3*t+1] : 3*t+1, d = I ? I[3*t+2] : 3*t+2, P = b.P;
    o[0] = P[3*a]; o[1] = P[3*a+1]; o[2] = P[3*a+2]; o[3] = P[3*c]; o[4] = P[3*c+1]; o[5] = P[3*c+2]; o[6] = P[3*d]; o[7] = P[3*d+1]; o[8] = P[3*d+2]; return o; };
  // segment p→q against triangle (a,b,c): Möller–Trumbore
  function segTri(px, py, pz, qx, qy, qz, t) {
    const dx = qx - px, dy = qy - py, dz = qz - pz;
    const e1x = t[3] - t[0], e1y = t[4] - t[1], e1z = t[5] - t[2], e2x = t[6] - t[0], e2y = t[7] - t[1], e2z = t[8] - t[2];
    const hx = dy*e2z - dz*e2y, hy = dz*e2x - dx*e2z, hz = dx*e2y - dy*e2x, a = e1x*hx + e1y*hy + e1z*hz;
    if (Math.abs(a) < 1e-12) return false;
    const f = 1/a, sx = px - t[0], sy = py - t[1], sz = pz - t[2], u = f*(sx*hx + sy*hy + sz*hz); if (u < 0 || u > 1) return false;
    const qx2 = sy*e1z - sz*e1y, qy2 = sz*e1x - sx*e1z, qz2 = sx*e1y - sy*e1x, w = f*(dx*qx2 + dy*qy2 + dz*qz2); if (w < 0 || u + w > 1) return false;
    const s = f*(e2x*qx2 + e2y*qy2 + e2z*qz2); return s >= 0 && s <= 1;
  }
  function triTri(A, B) {
    for (let k = 0; k < 3; k++) { const i = 3*k, j = 3*((k + 1) % 3); if (segTri(A[i], A[i+1], A[i+2], A[j], A[j+1], A[j+2], B)) return true; if (segTri(B[i], B[i+1], B[i+2], B[j], B[j+1], B[j+2], A)) return true; }
    return false;
  }
  function pair(a, b, cell) {
    const lo = [0, 1, 2].map(i => Math.max(a.mn[i], b.mn[i])), hi = [0, 1, 2].map(i => Math.min(a.mx[i], b.mx[i]));
    if (lo[0] > hi[0] || lo[1] > hi[1] || lo[2] > hi[2]) return null;
    const grid = new Map(), ta = new Float64Array(9), tb = new Float64Array(9);
    const key = (x, y, z) => x*73856093 ^ y*19349663 ^ z*83492791;
    const cellsOf = (t, f) => { const x0 = Math.floor(Math.min(t[0], t[3], t[6])/cell), x1 = Math.floor(Math.max(t[0], t[3], t[6])/cell), y0 = Math.floor(Math.min(t[1], t[4], t[7])/cell), y1 = Math.floor(Math.max(t[1], t[4], t[7])/cell), z0 = Math.floor(Math.min(t[2], t[5], t[8])/cell), z1 = Math.floor(Math.max(t[2], t[5], t[8])/cell);
      if ((x1 - x0 + 1)*(y1 - y0 + 1)*(z1 - z0 + 1) > 512) return; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) f(key(x, y, z)); };
    const inR = t => !(Math.max(t[0], t[3], t[6]) < lo[0] || Math.min(t[0], t[3], t[6]) > hi[0] || Math.max(t[1], t[4], t[7]) < lo[1] || Math.min(t[1], t[4], t[7]) > hi[1] || Math.max(t[2], t[5], t[8]) < lo[2] || Math.min(t[2], t[5], t[8]) > hi[2]);
    for (let t = 0; t < b.nt; t++) { tri(b, t, tb); if (!inR(tb)) continue; cellsOf(tb, k => { let l = grid.get(k); if (!l) grid.set(k, l = []); l.push(t); }); }
    if (!grid.size) return null;
    let hits = 0, sx = 0, sy = 0, sz = 0; const seen = new Int32Array(b.nt).fill(-1);
    for (let t = 0; t < a.nt && hits < 400; t++) { tri(a, t, ta); if (!inR(ta)) continue;
      cellsOf(ta, k => { const l = grid.get(k); if (!l) return; for (const u of l) { if (seen[u] === t) continue; seen[u] = t; tri(b, u, tb); if (triTri(ta, tb)) { hits++; sx += ta[0]; sy += ta[1]; sz += ta[2]; } } }); }
    return hits ? { hits, at: [sx/hits, sy/hits, sz/hits].map(x => +x.toFixed(2)) } : null;
  }
  async function run(opt) {
    opt = opt || {}; const dbg = GL._dbg, tol = opt.tol == null ? 0.012 : opt.tol, cell = opt.cell || 0.25, res = new Map();
    const saved = Object.assign({}, dbg.st), poses = opt.poses ? POSES.filter(p => opt.poses.includes(p[0])) : POSES;
    for (const [pn, ps] of poses) {
      dbg.setPose(ps); const B = bodies(dbg, tol, opt.skip ? new Set(opt.skip) : null);
      for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) {
        const a = B[i], b = B[j]; if (opt.only && !opt.only.some(s => a.nm.startsWith(s) || b.nm.startsWith(s))) continue;
        if (a.asm && a.asm === b.asm) continue; // one printed or sewn assembly: its parts may touch or nest
        const r = pair(a.nt <= b.nt ? a : b, a.nt <= b.nt ? b : a, cell); if (!r) continue;
        const k = a.nm < b.nm ? a.nm + ' × ' + b.nm : b.nm + ' × ' + a.nm; let e = res.get(k); if (!e) res.set(k, e = { k, poses: [], hits: 0, at: r.at });
        e.poses.push(pn); if (r.hits > e.hits) { e.hits = r.hits; e.at = r.at; }
      }
      await new Promise(r => setTimeout(r, 0));
    }
    dbg.setPose(saved);
    return [...res.values()].sort((x, y) => x.k < y.k ? -1 : 1);
  }
  const fmt = list => list.map(e => `${e.k} | ${e.hits} | ${e.poses.length === POSES.length ? 'ALL' : e.poses.join(',')} | ${e.at.join(',')}`).join('\n');
  window.AUDIT = { run, fmt, POSES, bodies };
})();
