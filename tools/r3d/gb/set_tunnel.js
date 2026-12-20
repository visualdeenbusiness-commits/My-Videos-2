// ===== SET tunnel: U-Bahn tunnels along a polyline (x,z), single or double track =====
// CFG.tun: {pts:[[x,z]...], double, w, h, lamps, lampI, tile(optional station band)}
// CFG.items: [{k:'signal'|'gate'|'door'|'whiteline'|'worklamp'|'obstacle'|'lampman'|'water'|'room'|'branch'|'bricks'|'plates', at:[x,z] or s, ...}]
// CFG.trains: [{t, s0, v, stop, dwell, cars, kind, lit, rev}] moving along the tunnel centre line (s = distance along path)
function polyLen(P) { let L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); return L; }
function polyAt(P, L, s) { s = cl(s, 0, L[L.length - 1]); let i = 1; while (i < L.length - 1 && L[i] < s) i++; const f = (s - L[i - 1]) / (L[i] - L[i - 1] || 1); const a = P[i - 1], b = P[i];
  return { x: lerp(a[0], b[0], f), z: lerp(a[1], b[1], f), ang: Math.atan2(b[1] - a[1], b[0] - a[0]) }; }
function setTunnel() {
  const o = CFG.tun || {}; const P = o.pts || [[-200, 0], [200, 0]]; const L = polyLen(P); const TL_ = L[L.length - 1]; const dbl = !!o.double;
  const W = o.w || (dbl ? 8.4 : 4.6), H = o.h || 4.3; const tex = std({ map: concTex, color: o.wallCol || 0x8c887e, roughness: .95 }); tex.map.repeat.set(6, 1);
  const seg = 3; const n = Math.ceil(TL_ / seg); const lamps = []; const gaps = (CFG.items || []).filter(it => it.k === 'platform').map(it => [it.s, it.s + (it.len || 80), it.side || -1]);
  for (let k = 0; k < n; k++) { const s = (k + .5) * seg; const p = polyAt(P, L, s); const g = new THREE.Group(); g.position.set(p.x, 0, p.z); g.rotation.y = -p.ang;
    const fl = box(seg + .05, .3, W, M2.ballast); fl.position.y = -.15; g.add(fl); const cl_ = box(seg + .05, .3, W, M2.conc); cl_.position.y = H + .15; g.add(cl_);
    for (const sz of [-1, 1]) { if (gaps.some(g => s > g[0] && s < g[1] && g[2] === sz)) continue; const wl = box(seg + .05, H, .3, tex); wl.position.set(0, H / 2, sz * (W / 2 + .15)); g.add(wl); const tray = box(seg + .05, .08, .3, M2.steel); tray.position.set(0, H - .7, sz * (W / 2 - .15)); g.add(tray);
      for (const yy of [H - .85, H - .95, H - 1.05]) { const cb = box(seg + .05, .04, .04, M2.black); cb.position.set(0, yy, sz * (W / 2 - .1)); g.add(cb); } }
    if (k % 2 === 0) { const bm = box(.35, .3, W, M2.conc); bm.position.y = H - .1; g.add(bm); }
    G.add(g); if ((o.lamps ?? 9) && k % Math.round((o.lamps || 9) / seg) === 0) { const lm = box(.3, .15, .2, std({ color: 0xffffff, emissive: 0xffe8c0, emissiveIntensity: 2.2 })); lm.position.set(0, H - .5, -(W / 2 - .2)); g.add(lm); if ((lamps.push(lm), lamps.length % 2 === 1)) { const pl = new THREE.PointLight(0xffe2b8, (o.lampI ?? 3.5) * 2.2, 22, 1.2); pl.position.set(0, H - .7, 0); g.add(pl); } } }
  // tracks along the path, as short straight pieces
  const tz = dbl ? [-2.05, 2.05] : [0]; const rails = [];
  for (const dz of tz) for (let k = 0; k < n; k++) { const s = (k + .5) * seg; const p = polyAt(P, L, s); const g = new THREE.Group(); g.position.set(p.x, 0, p.z); g.rotation.y = -p.ang;
    for (let j = 0; j < 4; j++) { const sl = box(.24, .14, 2.3, M2.sleeper); sl.position.set(-seg / 2 + .4 + j * .75, .09, dz); g.add(sl); }
    for (const rz of [-.72, .72]) { const r = box(seg + .06, .15, .07, M2.rail); r.position.set(0, .23, dz + rz); g.add(r); }
    const tr = box(seg + .06, .1, .1, M2.steel); tr.position.set(0, .3, dz + (dz < 0 || !dbl ? -1.42 : 1.42)); g.add(tr); const cv = box(seg + .06, .04, .26, mat(0x6a5a3a)); cv.position.set(0, .4, dz + (dz < 0 || !dbl ? -1.45 : 1.45)); g.add(cv); G.add(g); }
  // closed ends
  for (const [sx, idx] of [[0, 0], [TL_, 1]]) { const p = polyAt(P, L, sx); if ((o.openEnds || []).includes(idx)) continue; const e = box(.4, H, W, mat(0x0a0a0c)); e.position.set(p.x, H / 2, p.z); e.rotation.y = -p.ang; G.add(e); }
  // ---- items
  const IT = {};
  for (const it of (CFG.items || [])) { const p = it.s != null ? polyAt(P, L, it.s) : { x: it.at[0], z: it.at[1], ang: it.ang || 0 }; const g = new THREE.Group(); g.position.set(p.x, 0, p.z); g.rotation.y = -p.ang; G.add(g); IT[it.id || it.k] = g; g.userData.it = it;
    const side = it.side || -1;
    if (it.k === 'signal') { const post = box(.12, 2.4, .12, M2.steel); post.position.set(0, 1.2, side * (W / 2 - .45)); g.add(post); const head = box(.3, .7, .28, M2.dark); head.position.set(0, 2.3, side * (W / 2 - .45)); g.add(head);
      const red = cyl(.08, .08, .05, M2.red, 12); red.rotation.z = Math.PI / 2; red.position.set(-.16, 2.48, side * (W / 2 - .45)); const grn = cyl(.08, .08, .05, M2.green, 12); grn.rotation.z = Math.PI / 2; grn.position.set(-.16, 2.15, side * (W / 2 - .45)); g.add(red, grn); g.userData.red = red; g.userData.grn = grn;
      const gl = new THREE.PointLight(0x40ff70, 3, 6); gl.position.set(-.5, 2.2, side * (W / 2 - .6)); g.add(gl); g.userData.gl = gl; }
    if (it.k === 'gate') { const fr = box(.6, H, W, mat(0x3a3c40, { metalness: .6, roughness: .4 })); fr.position.y = H / 2; const hole = box(.65, H - .6, W - 1.2, mat(0x060607)); hole.position.y = (H - .6) / 2 + .1; g.add(fr); fr.visible = false;
      const plate = box(.25, H - .3, W - .3, std({ color: 0x5a5e62, metalness: .75, roughness: .38 })); plate.position.set(0, (H - .3) / 2, 0); g.add(plate); for (let r = 0; r < 6; r++) { const rib = box(.32, .1, W - .4, M2.steel); rib.position.set(0, .4 + r * .65, 0); g.add(rib); }
      const top = box(1.6, .9, W, M2.conc); top.position.set(0, H - .2, 0); g.add(top); g.userData.plate = plate; }
    if (it.k === 'door') { const d = box(.08, 2.1, 1.1, mat(0x3e4a42, { metalness: .4 })); d.position.set(0, 1.05 + (it.y || 0), side * (W / 2 + .02)); g.add(d); const lk = box(.12, .2, .12, M2.steel); lk.position.set(.05, 1.0 + (it.y || 0), side * (W / 2 - .05) + .4); g.add(lk); g.userData.d = d;
      const lt = new THREE.PointLight(0xffd8a0, it.light || 0, 5); lt.position.set(0, 1.8 + (it.y || 0), side * (W / 2 - .6)); g.add(lt); g.userData.lt = lt; }
    if (it.k === 'whiteline') { for (const sz of [-1, 1]) { const a = box(.7, H, .03, std({ color: 0xffffff, emissive: 0xd8d8d0, emissiveIntensity: .9 })); a.position.set(0, H / 2, sz * (W / 2 - .01)); g.add(a); } const f = box(.7, .03, W, std({ color: 0xffffff, emissive: 0xc8c8c0, emissiveIntensity: .7 })); f.position.y = .33; g.add(f); }
    if (it.k === 'worklamp') { const st_ = box(.06, 2.2, .06, M2.steel); st_.position.set(0, 1.1, side * (W / 2 - .6)); const hd = box(.35, .25, .25, std({ color: 0xffffff, emissive: 0xfff0c8, emissiveIntensity: 3 })); hd.position.set(0, 2.25, side * (W / 2 - .6)); g.add(st_, hd); const pl = new THREE.PointLight(0xfff0d0, (it.i || 16) * 1.8, 24, 1.2); pl.position.set(.4, 2.2, side * (W / 2 - 1)); g.add(pl); }
    if (it.k === 'obstacle') { const b = box(.5, .5, 1.6, M2.woodG); b.position.set(0, .45, it.dz || 0); g.add(b); }
    if (it.k === 'bricks') { const bw = box(.45, H, W, M2.brick); bw.position.y = H / 2; g.add(bw); g.userData.bw = bw; }
    if (it.k === 'plates') { for (let j = 0; j < 3; j++) { const pl = box(1.5, .06, .7, M2.woodG); pl.position.set(-2 + j * 2.1, .3, (it.dz || 0) + (j % 2 ? .35 : -.35)); g.add(pl); } const al = cyl(.12, .12, .1, M2.amber, 12); al.rotation.z = Math.PI / 2; al.position.set(0, H - 1.2, side * (W / 2 - .05)); g.add(al); g.userData.al = al; }
    if (it.k === 'water') { const wm = new THREE.Mesh(new THREE.BoxGeometry(it.len || 60, 1, W - .1), std({ color: 0x1c3a48, roughness: .1, metalness: .3, transparent: true, opacity: .86, emissive: 0x061218 })); wm.position.set((it.len || 60) / 2, 0, 0); g.add(wm); g.userData.wm = wm; }
    if (it.k === 'branch') { const b = box(it.len || 20, H, .5, mat(0x060607)); b.position.set(0, H / 2, side * (W / 2 + .1)); g.add(b); }
    if (it.k === 'platform') { const len = it.len || 80, pw = it.pw || 3.6; const tm = std({ map: tileTex(it.tile || '#b8a878', it.seed || 4, .3, 18, 12, it.band || '#6a5a3a'), roughness: .55 }); tm.map.repeat.set(len / 9, 1);
      const pl = box(len, 1.0, pw, M2.floor); pl.position.set(len / 2, .5, side * (W / 2 + pw / 2)); g.add(pl); const ed = box(len, .02, .3, M2.line); ed.position.set(len / 2, 1.01, side * (W / 2 + .25)); g.add(ed);
      const wl = new THREE.Mesh(new THREE.PlaneGeometry(len, H), tm); wl.position.set(len / 2, H / 2, side * (W / 2 + pw)); wl.rotation.y = side < 0 ? 0 : Math.PI; g.add(wl);
      const cl2 = box(len, .3, pw, M2.ceil); cl2.position.set(len / 2, H + .15, side * (W / 2 + pw / 2)); g.add(cl2);
      for (let x = 3; x < len; x += 4) { const t = box(1.5, .07, .13, M2.tube); t.position.set(x, H - .3, side * (W / 2 + pw / 2)); g.add(t); } for (let x = 8; x < len; x += 16) { const l = new THREE.PointLight(0xf2eee0, it.li || 16, 16, 1.3); l.position.set(x, H - .8, side * (W / 2 + pw / 2)); g.add(l); }
      for (let x = 10; x < len; x += 22) { const b = box(2, .1, .5, M2.woodG); b.position.set(x, 1.48, side * (W / 2 + pw - .5)); g.add(b); } }
    if (it.k === 'room') { const r = box(3, 1.6, W - .6, mat(0x2a2c2e)); r.position.set(1.2, H + .2, 0); g.add(r); }
  }
  // ---- trains along the path
  const TR = (CFG.trains || []).map(q => { const tr = train(q.cars || 4, { lit: q.lit !== false, seed: q.seed || 3, body: q.kind === 'east' ? std({ color: 0xe8d8a8, roughness: .5 }) : (q.kind === 's' ? std({ color: 0x8a2a20, roughness: .5 }) : null), headlight: true }); G.add(tr); FOLLOW['train' + (q.id ?? 0)] = tr; return { tr, q }; });
  const sAt = q => { const t = T - q.t; if (q.stop == null) return q.s0 + q.v * t; const D = q.stop - q.s0; const tb = 2 * D / q.v; if (t < tb) return q.s0 + q.v * t - q.v * t * t / (2 * tb); const td = t - tb - (q.dwell ?? 1e9); if (td < 0) return q.stop; return q.stop + .5 * 1.2 * td * td; };
  const people = spawn(CFG.ppl);
  // hand lamp (red) held by the lamp man; torch
  const lamps2 = (CFG.handlamps || []).map(h => { const l = new THREE.PointLight(h.col || 0xff2a1a, h.i || 6, 8, 1.4); const s = sprite(h.col || 0xff3020); s.scale.setScalar(.6); const gg = new THREE.Group(); gg.add(l, s); G.add(gg); return { gg, h, s }; });
  UPD = () => { applySky(A, 'under', 'under', 0); A.clouds.visible = false; scene.fog.density = (o.fog ?? .02) * .7; A.hemi.intensity = 1.7;
    for (const { tr, q } of TR) { const s = sAt(q); const p = polyAt(P, L, q.rev ? TL_ - s : s); tr.visible = T >= q.t && (q.t1 == null || T < q.t1); const dz = q.track ?? (dbl ? -2.05 : 0);
      const fx = tr.userData.front; tr.rotation.set(0, -p.ang + (q.rev ? Math.PI : 0), 0); const vv = new THREE.Vector3(fx, 0, -dz).applyEuler(tr.rotation); tr.position.set(p.x - vv.x, .05, p.z - vv.z); }
    for (const [id, g] of Object.entries(IT)) { const it = g.userData.it;
      if (it.k === 'signal') { const red = it.red != null && T >= it.red && !(it.green != null && T >= it.green); g.userData.red.material = red ? M2.red : M2.dark; g.userData.grn.material = red ? M2.dark : M2.green; g.userData.gl.color.set(red ? 0xff3020 : 0x40ff70); }
      if (it.k === 'gate' && it.lift != null) { const k = ev(it.lift, 1.4); g.userData.plate.position.y = (H - .3) / 2 + k * 3.2; }
      if (it.k === 'door' && it.open) { const k = ev(it.open, .7); g.userData.d.rotation.y = k * 1.3; g.userData.lt.intensity = k * 4; }
      if (it.k === 'bricks' && it.brk) { const k = ev(it.brk, .5); g.userData.bw.scale.y = 1 - k * .55; g.userData.bw.position.y = H / 2 - k * H * .27; }
      if (it.k === 'plates' && it.alarm) { const on = ev(it.alarm) > 0 && Math.floor(T * 5) % 2 === 0; g.userData.al.material = on ? M2.red : M2.amber; }
      if (it.k === 'water') { const k = ev(it.flood || 'flood', it.dur || 4); g.userData.wm.scale.y = Math.max(.01, k * (it.hmax || 2.2)); g.userData.wm.position.y = k * (it.hmax || 2.2) / 2 + .05; g.userData.wm.scale.x = Math.max(.01, k); g.userData.wm.position.x = (it.len || 60) * k / 2; } }
    for (const { gg, h, s } of lamps2) { const r = PEOPLE[h.who]; gg.visible = T >= (h.t0 ?? -1) && T < (h.t1 ?? 1e9); if (r) { gg.position.copy(r.holder.position); gg.position.y += h.y ?? 1.5; } else gg.position.set(...h.at); if (h.blink) s.material.opacity = .6 + .4 * Math.sin(T * 9); }
    hidePeople(); animPeople(); };
}
if (CFG.set === 'tunnel') setTunnel();
