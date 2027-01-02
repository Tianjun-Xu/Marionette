/* app.js: everything on the page except the 3D scene: parts tables, cards, assembly steps, the verification
   section, motion table, charts and the motor calculator. All numbers come from MECH.run(). */
(function () {
  'use strict';
  const $ = i => document.getElementById(i);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const money = n => '$' + n.toFixed(2);
  const f = (x, d) => (x == null || !isFinite(x)) ? '—' : (+x).toFixed(d == null ? 1 : d);
  const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  const G = window.GL = { hl() {}, refresh() {}, view() {} };
  const r = MECH.run();
  const PARTS = GD.parts(r), STEPS = GD.steps(r), FN = ['Index', 'Middle', 'Ring', 'Little'];
  const A = window.APP = { r, PARTS, STEPS, asm: false, si: 0, cur: 'rail' };
  const ST = { pass: ['✓', 'Pass'], watch: ['!', 'Watch'], fail: ['✕', 'Fail'] };
  const stChip = s => `<span class="st st-${s}"><i aria-hidden="true">${ST[s][0]}</i>${ST[s][1]}</span>`;
  const fill = (cls, txt) => document.querySelectorAll('.' + cls).forEach(e => e.textContent = txt);

  /* ---------- parts list ---------- */
  let TOT = 0; const bySrc = {};
  $('bom').innerHTML = [...new Set(GD.BOM.map(b => b.g))].map(g => {
    let sub = 0;
    const rows = GD.BOM.filter(b => b.g === g).map(b => {
      const line = b.q*b.u; sub += line; bySrc[b.src] = (bySrc[b.src] || 0) + line;
      const w = b.url ? `<a href="${b.url}" target="_blank" rel="noopener">${b.w}</a>` : b.w;
      const alt = b.alt ? `<span class="sp">Or: <a href="${b.alt[1]}" target="_blank" rel="noopener">${b.alt[0]}</a></span>` : '';
      return `<tr id="bom-${b.id}"><td>${b.id}</td><td><b>${b.n}</b><span class="sp">${b.s}</span></td><td class="num">${b.use}</td><td>${b.buy}</td><td class="num">${money(b.u)}</td><td class="num">${money(line)}</td><td>${w}${alt}</td></tr>`;
    }).join('');
    TOT += sub;
    return `<tr class="grp"><td colspan="7">${g}</td></tr>${rows}<tr class="sub"><td></td><td colspan="4">Subtotal</td><td class="num">${money(sub)}</td><td></td></tr>`;
  }).join('') + `<tr class="tot"><td></td><td colspan="4">Total before tax and shipping</td><td class="num">${money(TOT)}</td><td></td></tr><tr class="sub"><td></td><td colspan="4">With 13% HST</td><td class="num">${money(TOT*1.13)}</td><td>Shipping depends on how you combine orders</td></tr>`;
  $('stores').innerHTML = Object.entries(bySrc).sort((a, b) => b[1] - a[1]).map(([s, v]) => `<div><b>${money(v)}</b>${s}</div>`).join('');
  fill('js-tot', '$' + Math.round(TOT)); fill('js-hst', '$' + Math.round(TOT*1.13));
  $('prints').innerHTML = GD.PRINTS.map(row => `<tr id="bom-${row[0]}">${row.map((c, i) => `<td${i === 3 || i === 6 ? ' class="num"' : ''}>${c}</td>`).join('')}</tr>`).join('');
  $('pins').innerHTML = GD.PINS.map(row => `<tr>${row.map(c => `<td>${c}</td>`).join('')}</tr>`).join('');
  let wHand = 0, wAll = 0;
  $('wb').innerHTML = GD.WB.map(([n, t, items], k) => {
    const s = items.reduce((a, b) => a + b[1], 0); wAll += s; if (!k) wHand = s;
    return `<div><h3>${n}</h3><div class="tot"><b>${s} g</b> of ${t} g target</div><div class="bar"><i style="width:${Math.min(100, s/t*100)}%"${s > t ? ' class="over"' : ''}></i></div><ul>${items.map(([a, g]) => `<li><span>${a}</span><span>${g} g</span></li>`).join('')}</ul></div>`;
  }).join('');
  fill('js-whand', wHand + ' g'); fill('js-wall', '≈' + Math.round(wAll/5)*5 + ' g');

  /* ---------- live numbers in the prose ---------- */
  const C = t => r.checks.find(c => c.t === t) || { val: NaN };
  const nSt = { pass: 0, watch: 0, fail: 0 }; r.checks.forEach(c => nSt[c.st]++);
  fill('js-T', f(r.stat[0].T) + ' N'); fill('js-Tb', f(r.stat[0].T/2) + ' N');
  fill('js-grip', r.P.gripAdd + ' N'); fill('js-npass', nSt.pass); fill('js-nwatch', nSt.watch); fill('js-nfail', nSt.fail); fill('js-nchk', r.checks.length);
  fill('js-rmcp', f(C('The knuckle flexes, not extends').val) + ' mm'); fill('js-sgain', f(r.stat[1].S, 2));
  fill('js-k', '×' + f(C('Friction from yoke to saddle').val, 2)); fill('js-tsp', f(Math.max(...r.stat.map(s => s.Tsp))) + ' N');
  fill('js-mcpz', Math.min(...r.geo.mcpZero) + '–' + Math.max(...r.geo.mcpZero) + '°'); fill('js-hous', r.P.housingLmain + ' mm');
  fill('js-arch', f(C('Housing arch over the wrist').val, 0) + ' mm'); fill('js-fistexc', f(Math.max(...r.geo.pose.fist.map(x => x.exc)), 0) + ' mm');
  fill('js-stroke', r.P.yokeStroke + ' mm'); fill('js-tau', f(r.stat[0].tau, 3) + ' N·m'); fill('js-gpc', f(C('Motor torque at the design point').val, 0) + '%');
  fill('js-release', f(C('Emergency release under full load').val, 0) + ' N'); fill('js-run', f(C('Run time').val, 1) + ' h');

  /* ---------- model parts ---------- */
  const LAYER = { hand: 'Hand and glove', glove: 'Straps and printed parts', tendons: 'Lines and housings', actuation: 'Pack', sensors: 'Sensors' };
  const sel = $('part');
  sel.innerHTML = Object.keys(PARTS).map(k => `<option value="${k}">${PARTS[k].t}</option>`).join('');
  function card(k) { const p = PARTS[k]; $('card').innerHTML = `<h3>${p.t}</h3><p>${p.d}</p><ul>${p.s.map(x => `<li>${x}</li>`).join('')}</ul>${p.b ? `<p class="note" style="margin:10px 0 0">Parts list: ${p.b.map(id => `<a href="#bom-${id}">${id}</a>`).join(', ')}</p>` : ''}<p class="note" style="margin:6px 0 0">Layer: ${LAYER[p.l]}</p>`; }
  function pick(k) { if (!PARTS[k]) return; if (A.asm) setMode('exp'); A.cur = k; sel.value = k; card(k); G.hl([k]); }
  A.pick = pick;
  sel.addEventListener('change', () => pick(sel.value));

  /* ---------- assembly steps ---------- */
  const PH = { Hand: 'Hand hardware', Pack: 'Motor pack', Integrate: 'Integration' };
  const body = (s, i) => `<p class="phase">${PH[s.ph]} · step ${i+1} of ${STEPS.length}</p><h3>${s.t}</h3><p class="need"><b>You need:</b> ${s.need}</p><ol>${s.d.map(x => `<li>${x}</li>`).join('')}</ol><p class="chk"><b>Check:</b> ${s.c}</p>`;
  $('guide').innerHTML = STEPS.map((s, i) => `<li>${body(s, i)}<button type="button" data-step="${i}">Show in 3D</button></li>`).join('');
  fill('js-nsteps', STEPS.length);
  A.stepParts = () => STEPS[A.si].p;
  function setStep(i) {
    A.si = Math.max(0, Math.min(STEPS.length - 1, i));
    $('s-card').innerHTML = body(STEPS[A.si], A.si); $('s-n').textContent = `Step ${A.si+1} of ${STEPS.length}`;
    $('s-prev').disabled = A.si === 0; $('s-next').disabled = A.si === STEPS.length - 1;
    if (A.asm) { G.refresh(); G.hl(STEPS[A.si].p); G.view(STEPS[A.si].v); }
  }
  function setMode(m) {
    A.asm = m === 'asm'; $('m-exp').setAttribute('aria-pressed', !A.asm); $('m-asm').setAttribute('aria-pressed', A.asm);
    $('explore').hidden = A.asm; $('asmbox').hidden = !A.asm;
    if (A.asm) setStep(A.si); else { G.refresh(); G.hl([A.cur]); }
  }
  A.setMode = setMode;
  $('m-exp').addEventListener('click', () => setMode('exp'));
  $('m-asm').addEventListener('click', () => setMode('asm'));
  $('s-prev').addEventListener('click', () => setStep(A.si - 1));
  $('s-next').addEventListener('click', () => setStep(A.si + 1));
  $('guide').addEventListener('click', e => { const b = e.target.closest('button[data-step]'); if (!b) return; setMode('asm'); setStep(+b.dataset.step); $('stage').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); });
  setStep(0); pick(A.cur);

  /* ---------- verification ---------- */
  $('vsum').innerHTML = ['pass', 'watch', 'fail'].map(s => `<div class="fig"><b>${nSt[s]}</b><span>${stChip(s)} ${s === 'pass' ? 'meet their limit with margin' : s === 'watch' ? 'meet it only with a mitigation, or need a test' : 'miss their limit'}</span></div>`).join('');
  const groups = [...new Set(r.checks.map(c => c.grp))];
  function drawChecks(filter) {
    $('vlist').innerHTML = groups.map(g => {
      const list = r.checks.filter(c => c.grp === g && (filter === 'all' || c.st === filter));
      if (!list.length) return '';
      return `<h3 class="vg">${g}</h3><div class="vcards">${list.map(c => `<article class="vc vc-${c.st}">
        <div class="vh">${stChip(c.st)}<h4>${esc(c.t)}</h4></div>
        <p class="vw">${esc(c.what)}</p>
        <div class="vr"><b>${f(c.val, c.dec == null ? 1 : c.dec)}</b> <span>${esc(c.unit)}</span></div>
        <p class="vl">Limit: ${esc(c.lim)}</p>
        <p class="vf">${esc(c.f)}</p>
        <p class="vi">${esc(c.inp)}</p>
        ${c.note ? `<p class="vn">${esc(c.note)}</p>` : ''}</article>`).join('')}</div>`;
    }).join('') || '<p class="note">No checks in this group.</p>';
  }
  document.querySelectorAll('#vfilter button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('#vfilter button').forEach(x => x.setAttribute('aria-pressed', x === b)); drawChecks(b.dataset.f);
  }));
  drawChecks('all');

  /* ---------- motion table ---------- */
  const PN = { open: 'Flat hand', relaxed: 'Relaxed', power: 'Power grasp', hook: 'Hook (carry)', pinch: 'Pinch', fist: 'Full fist', splay: 'Fingers spread 22°', hyper: 'Knuckles bent back' };
  const gp = r.geo.pose;
  $('mtab').innerHTML = Object.keys(PN).map(n => gp[n].map((x, i) => {
    const rM = Math.min(...x.rM), rP = Math.min(...x.rP), sk = n === 'open' ? null : x.skin;
    const st = n === 'open' || n === 'splay' || n === 'hyper' ? 'pass' : (rM <= 0 ? 'watch' : sk != null && sk < -2 ? 'watch' : 'pass');
    const why = n === 'fist' ? 'Past the lever reversal: your muscles finish a fist' : n === 'hyper' ? `Needs ${f(-x.exc)} mm of payout; ${r.P.parkSlack} mm parked` : n === 'splay' ? 'The loop slides round the yoke bearing; the finger isn’t pulled' : sk != null && sk < -2 ? 'Line presses the finger side: PTFE sleeve' : '';
    return `<tr${i === 0 ? ' class="mrow"' : ''}><td>${i === 0 ? PN[n] : ''}</td><td>${FN[i]}</td><td class="num">${f(x.exc)}</td><td class="num">${f(x.shift)}</td><td class="num">${f(rM)}</td><td class="num">${f(rP)}</td><td class="num">${sk == null ? '—' : f(sk)}</td><td>${stChip(st)}${why ? ' <span class="note">' + why + '</span>' : ''}</td></tr>`;
  }).join('')).join('');

  /* ---------- charts (hand-written SVG) ---------- */
  const NS = 'http://www.w3.org/2000/svg';
  function chart(el, o) {
    // o: {xl, yl, x:[min,max], y:[min,max], xt, yt, series:[{name, pts, cls}], refs:[{axis, v, label}], points:[{x, y, label, cls, hollow}], unitX, unitY}
    const W = 560, H = 300, m = { l: 52, r: 116, t: 16, b: 44 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
    const X = v => m.l + (v - o.x[0])/(o.x[1] - o.x[0])*pw, Y = v => m.t + ph - (v - o.y[0])/(o.y[1] - o.y[0])*ph;
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.title)}" class="ch">`;
    o.yt.forEach(v => { s += `<line class="cg" x1="${m.l}" x2="${m.l + pw}" y1="${Y(v)}" y2="${Y(v)}"/><text class="ct" x="${m.l - 8}" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
    o.xt.forEach(v => { s += `<text class="ct" x="${X(v)}" y="${m.t + ph + 18}" text-anchor="middle">${v}</text>`; });
    s += `<line class="ca" x1="${m.l}" x2="${m.l + pw}" y1="${m.t + ph}" y2="${m.t + ph}"/>`;
    s += `<text class="ct" x="${m.l + pw/2}" y="${H - 6}" text-anchor="middle">${esc(o.xl)}</text><text class="ct" transform="translate(13 ${m.t + ph/2}) rotate(-90)" text-anchor="middle">${esc(o.yl)}</text>`;
    (o.refs || []).forEach(rf => {
      if (rf.axis === 'y') s += `<line class="cr" x1="${m.l}" x2="${m.l + pw}" y1="${Y(rf.v)}" y2="${Y(rf.v)}"/><text class="ct cb" x="${m.l + pw + 6}" y="${Y(rf.v) + 4}">${esc(rf.label)}</text>`;
      else s += `<line class="cr" x1="${X(rf.v)}" x2="${X(rf.v)}" y1="${m.t}" y2="${m.t + ph}"/><text class="ct cb" x="${X(rf.v) + 4}" y="${m.t + 12 + (rf.dy || 0)}">${esc(rf.label)}</text>`;
    });
    o.series.forEach(se => {
      s += `<path class="cl ${se.cls}" d="${se.pts.map((p, i) => (i ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1)).join('')}"/>`;
      const e = se.pts[se.pts.length - 1];
      s += `<text class="ct cb" x="${X(e[0]) + 8}" y="${Y(e[1]) + 4 + (se.dy || 0)}">${esc(se.name)}</text>`;
    });
    (o.points || []).forEach(p => { s += `<circle class="cp ${p.cls}${p.hollow ? ' ho' : ''}" cx="${X(p.x)}" cy="${Y(p.y)}" r="5"/><text class="ct" x="${X(p.x) + (p.dx || 8)}" y="${Y(p.y) + (p.dy || -9)}" text-anchor="${p.anchor || 'start'}">${esc(p.label)}</text>`; });
    s += `<line class="cx" x1="0" x2="0" y1="${m.t}" y2="${m.t + ph}" style="display:none"/>`;
    o.series.forEach((se, i) => { s += `<circle class="cd ${se.cls}" r="5" data-i="${i}" style="display:none"/>`; });
    s += `<rect class="hit" x="${m.l}" y="${m.t}" width="${pw}" height="${ph}" fill="transparent"/></svg>`;
    el.innerHTML = `<div class="chw">${s}<div class="tip" hidden></div></div>`;
    if (o.series.length > 1) el.insertAdjacentHTML('afterbegin', `<div class="lg">${o.series.map(se => `<span><i class="${se.cls}"></i>${esc(se.name)}</span>`).join('')}</div>`);
    // table view
    const tb = document.createElement('details'); tb.className = 'tv';
    const xs = o.series[0].pts.map(p => p[0]);
    tb.innerHTML = `<summary>Table view</summary><div class="tblw"><table><thead><tr><th>${esc(o.xl)}</th>${o.series.map(se => `<th class="num">${esc(se.name)}</th>`).join('')}</tr></thead><tbody>${xs.map((x, i) => `<tr><td>${f(x, o.dx == null ? 0 : o.dx)}</td>${o.series.map(se => `<td class="num">${se.pts[i] ? f(se.pts[i][1], o.dy == null ? 1 : o.dy) : '—'}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
    el.appendChild(tb);
    // crosshair tooltip
    const svg = el.querySelector('svg'), tip = el.querySelector('.tip'), cx = svg.querySelector('.cx'), dots = [...svg.querySelectorAll('.cd')], hit = svg.querySelector('.hit');
    function move(ev) {
      const bb = svg.getBoundingClientRect(), sx = (ev.clientX - bb.left)/bb.width*W;
      const xv = o.x[0] + (sx - m.l)/pw*(o.x[1] - o.x[0]);
      let best = 0; xs.forEach((x, i) => { if (Math.abs(x - xv) < Math.abs(xs[best] - xv)) best = i; });
      const x = xs[best]; cx.setAttribute('x1', X(x)); cx.setAttribute('x2', X(x)); cx.style.display = '';
      dots.forEach((d, i) => { const p = o.series[i].pts[best]; if (!p) { d.style.display = 'none'; return; } d.setAttribute('cx', X(p[0])); d.setAttribute('cy', Y(p[1])); d.style.display = ''; });
      tip.innerHTML = `<b>${f(x, o.dx == null ? 0 : o.dx)} ${esc(o.unitX)}</b>` + o.series.map(se => se.pts[best] ? `<span><i class="${se.cls}"></i>${esc(se.name)}: ${f(se.pts[best][1], o.dy == null ? 1 : o.dy)} ${esc(o.unitY)}</span>` : '').join('');
      tip.hidden = false; const px = X(x)/W*bb.width; tip.style.left = Math.min(bb.width - 170, Math.max(0, px + 12)) + 'px'; tip.style.top = '8px';
    }
    hit.addEventListener('pointermove', move); hit.addEventListener('pointerdown', move);
    hit.addEventListener('pointerleave', () => { tip.hidden = true; cx.style.display = 'none'; dots.forEach(d => d.style.display = 'none'); });
  }
  const sw = r.geo.sweep, mid = 1;
  chart($('ch-lev'), { title: 'Middle-finger leverage against joint angle', xl: 'Joint angle (°)', yl: 'Lever (mm)', unitX: '°', unitY: 'mm', x: [-20, 105], y: [-20, 25], xt: [-20, 0, 20, 40, 60, 80, 100], yt: [-20, -10, 0, 10, 20],
    series: [{ name: 'Knuckle (MCP)', pts: sw.mcp[mid], cls: 's1' }, { name: 'Middle joint (PIP)', pts: sw.pip[mid], cls: 's2', dy: 0 }],
    refs: [{ axis: 'y', v: 0, label: '0 mm: no lever' }],
    points: [{ x: r.geo.mcpZero[mid], y: sw.mcp[mid].find(p => p[0] === r.geo.mcpZero[mid])[1], label: `Reverses past ${r.geo.mcpZero[mid]}°`, cls: 's1', dx: -8, dy: 22, anchor: 'end' }] });
  const re = r.re, M = r.P.motor, Ts = M.tauS/(re/1000), v0 = 2*Math.PI*re*M.n0/60, big = r.stat.reduce((a, s) => s.TspW > a.TspW ? s : a, r.stat[0]);
  const Tlim = r.tauLim/(re/1000), Tcap = r.P.gearCap/(re/1000), Tnom = Math.max(...r.stat.map(s => s.Tsp));
  const tens = []; for (let t = 0; t <= Math.ceil(Ts); t += 4) tens.push(Math.min(t, Ts));
  chart($('ch-spd'), { title: 'Line speed against spool tension', xl: 'Spool tension (N)', yl: 'Line speed (mm/s)', unitX: 'N', unitY: 'mm/s', x: [0, 84], y: [0, 18], xt: [0, 20, 40, 60, 80], yt: [0, 3, 6, 9, 12, 15, 18],
    series: [{ name: 'N20 at 6 V', pts: tens.map(t => [t, v0*Math.max(0, 1 - t/Ts)]), cls: 's1' }],
    refs: [{ axis: 'x', v: Tlim, label: `Current limit ${f(Tlim, 0)} N` }, { axis: 'x', v: Tcap, label: `Gearbox ${f(Tcap, 0)} N`, dy: 16 }],
    points: [{ x: Tnom, y: v0*(1 - Tnom/Ts), label: `Design ${f(Tnom, 0)} N`, cls: 's1', dx: -8, anchor: 'end', dy: -10 }, { x: big.TspW, y: v0*Math.max(0, 1 - big.TspW/Ts), label: `Worst ${f(big.TspW, 0)} N: held at the limit`, cls: 's1', hollow: true, dx: 8, dy: 28 }], dy: 1 });
  chart($('ch-cur'), { title: 'Motor current against spool tension', xl: 'Spool tension (N)', yl: 'Current (mA)', unitX: 'N', unitY: 'mA', x: [0, 84], y: [0, 600], xt: [0, 20, 40, 60, 80], yt: [0, 100, 200, 300, 400, 500, 600],
    series: [{ name: 'N20 at 6 V', pts: tens.map(t => [t, 1000*(M.i0 + (M.iS - M.i0)*t/Ts)]), cls: 's1' }],
    refs: [{ axis: 'y', v: 1000*r.P.vTrip/r.P.rSense, label: `Limit ${f(1000*r.P.vTrip/r.P.rSense, 0)} mA` }],
    points: [{ x: Tnom, y: 1000*(M.i0 + (M.iS - M.i0)*Tnom/Ts), label: `Design ${f(1000*(M.i0 + (M.iS - M.i0)*Tnom/Ts), 0)} mA`, cls: 's1', dx: -8, anchor: 'end' }], dy: 0 });

  /* ---------- motor calculator ---------- */
  function calc() {
    const g = +$('cg').value, mu = +$('cm').value, rl = +$('cr').value, rs = +$('cs').value;
    $('cg-v').textContent = g + ' N'; $('cm-v').textContent = mu.toFixed(2); $('cr-v').textContent = rl.toFixed(2) + ' mm'; $('cs-v').textContent = rs.toFixed(2) + ' Ω';
    const q = MECH.run({ gripAdd: g, muLiner: mu, spoolHub: rl - 0.3, rSense: rs });
    const T = q.stat[0].T, Tsp = Math.max(...q.stat.map(s => s.Tsp)), tau = Tsp*rl/1000, pc = tau/q.P.gearCap*100, lim = q.tauLim, limN = lim/(rl/1000);
    const vF = 2*Math.PI*rl*MECH.motor.n(0.012)/60, exc = Math.max(...q.geo.pose.power.map(x => x.exc));
    $('o-T').textContent = f(T) + ' N'; $('o-sp').textContent = f(Tsp) + ' N'; $('o-tq').textContent = f(tau, 3) + ' N·m';
    $('o-lim').textContent = f(limN, 0) + ' N'; $('o-t').textContent = f(exc/vF) + ' s'; $('o-k').textContent = '×' + f(Math.max(...q.stat.map(s => s.k)), 2);
    const b = $('o-bar'); b.style.width = Math.min(pc, 100) + '%'; b.className = pc > 100 ? 'over' : '';
    $('o-pc').textContent = Math.round(pc) + '% of the assumed 0.15 N·m gearbox limit' + (Tsp > limN ? `. Above the ${f(limN, 0)} N current limit: the motor stops at ${Math.round(limN/Tsp*100)}% of this grip.` : '.');
  }
  ['cg', 'cm', 'cr', 'cs'].forEach(i => $(i).addEventListener('input', calc)); calc();
})();
