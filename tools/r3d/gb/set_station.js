// ===== SET station: island-platform U-Bahn station, variants via CFG.v =====
// CFG: v ('ghost'|'ghost61'|'west'|'reopen'|'modern'|'sbahn'), tile, band, light, len
//      trains: [{t, x0, v, side, cars, kind, stop, dwell, lit, dec}] (x0 = front x at t; v m/s; stop = front x to stop at)
//      ppl: [[x, z, ry, kind, anim, ph, walk]] kind: trapo|grenz|bvg|civ|civw|worker ; walk = [x0,z0,x1,z1,t0,t1]
//      sec: ['line','mats','plates','grille','barrier','coil','switch','door','rail','booth','slit'] ; evs names: sec_<name>, brick, posters_off, tiles, alarm, power_off, weld, torch, clean
function setStation() {
  const v = CFG.v || 'ghost'; const dark = v === 'ghost' || v === 'ghost61'; const sb = v === 'sbahn';
  const st = station({ tile: CFG.tile || '#6fa898', band: CFG.band || '#2e5d50', seed: CFG.seed || 5, len: CFG.len || 84, light: CFG.light || (v === 'ghost' ? 'dim' : v === 'ghost61' ? 'dim' : v === 'reopen' ? 'off' : 'full'), w: sb ? 20 : 17, pw: sb ? 9 : 6 });
  const W2 = st.W / 2, Lp = st.Lp;
  // posters & benches & clock
  const posters = []; if (v !== 'modern') { const pc = [0xb84a32, 0x2f5f8a, 0xd8b24a, 0x5a7a3a, 0xa83a5a, 0x6a4a8a]; for (let k = 0; k < 6; k++) for (const sz of [-1, 1]) posters.push(poster(-36 + k * 14 + (sz > 0 ? 5 : 0), sz * (W2 - .04), sz > 0 ? Math.PI : 0, pc[(k * 2 + (sz > 0 ? 1 : 0)) % 6])); }
  if (v === 'modern') for (let k = 0; k < 6; k++) for (const sz of [-1, 1]) { const ad = box(2.6, 1.8, .05, std({ color: 0xffffff, emissive: [0x3a6aa8, 0xa83a3a, 0x3a8a5a, 0xc89a2a][(k + (sz > 0 ? 1 : 0)) % 4], emissiveIntensity: .9 })); add(ad, -36 + k * 14 + (sz > 0 ? 5 : 0), 2.4, sz * (W2 - .05)); ad.rotation.y = sz > 0 ? Math.PI : 0; }
  for (const x of [-8, 26]) bench(x, 1.7); for (const x of [-26, 10]) bench(x, -1.7);
  const clk = new THREE.Group(); const face = cyl(.42, .42, .06, mat(0xf4f2ea), 24); face.rotation.x = Math.PI / 2; clk.add(face); const hh = box(.04, .26, .02, M2.black); hh.position.set(0, .1, .04); clk.add(hh); const mh = box(.03, .36, .02, M2.black); mh.position.set(0, .15, .045); clk.add(mh); clk.position.set(2, 3.7, 0); G.add(clk);
  // stairs (bricked on ghost)
  const stA = stairs(14, 14, v === 'ghost'); const stB = stairs(-44, 14, v === 'ghost'); stB.rotation.y = Math.PI; stB.position.x = -12;
  // booth + guard light
  if (v === 'ghost' || (CFG.sec || []).includes('booth')) { booth(-30, 1.4, 0); tubeLight(-20.5, st.H - .35, -1.3, 1.5, M2.tube); const kl = new THREE.PointLight(0xe8efe0, 9, 10, 1.3); kl.position.set(-20, 3.4, 1.2); G.add(kl); }
  // ---- security features
  const SEC = new Set(CFG.sec || (v === 'ghost' ? ['coil', 'line'] : [])); const S = {};
  if (SEC.has('coil')) for (const sz of [-1, 1]) { const c = coil(Lp, .2); c.position.set(-Lp / 2, 1.2, sz * (st.pw / 2 - .18)); G.add(c); (S.coil = S.coil || []).push(c); }
  if (SEC.has('line')) { const ln = new THREE.Group(); for (const sz of [-1, 1]) { const a = box(.8, st.H, .03, std({ color: 0xffffff, emissive: 0xd8d8d0, emissiveIntensity: .9 })); a.position.set(-Lp / 2 - 14, st.H / 2, sz * (W2 - .03)); ln.add(a); } const fl = box(.8, .03, st.W, std({ color: 0xffffff, emissive: 0xc8c8c0, emissiveIntensity: .7 })); fl.position.set(-Lp / 2 - 14, .27, 0); ln.add(fl); const wl = new THREE.PointLight(0xfff0d8, 14, 16, 1.3); wl.position.set(-Lp / 2 - 10, 3.6, -3); ln.add(wl); G.add(ln); S.line = ln; }
  if (SEC.has('mats')) { const g = new THREE.Group(); const cone = new THREE.ConeGeometry(.045, .22, 4); const n = 1400; const im = new THREE.InstancedMesh(cone, M2.wire, n); const m4 = new THREE.Matrix4(); const r = rng(5);
    for (let i = 0; i < n; i++) { const x = -30 + r() * 26, z = -(st.tz + 1.9 + r() * .7); m4.makeTranslation(x, .38, z); im.setMatrixAt(i, m4); } const base = box(26, .06, .8, mat(0x6a6e72, { metalness: .5, roughness: .5 })); base.position.set(-17, .25, -(st.tz + 2.25)); g.add(base, im); const ml = new THREE.PointLight(0xe8ecf0, 10, 12, 1.3); ml.position.set(-17, 3.2, -(st.tz + 1)); g.add(ml); G.add(g); S.mats = g; }
  if (SEC.has('plates')) { const g = new THREE.Group(); for (let k = 0; k < 4; k++) { const p = box(1.6, .06, .8, M2.woodG); p.position.set(-40 + k * 2.2, .35, -st.tz + (k % 2 ? .35 : -.35)); g.add(p); const cb = box(.12, .1, .12, M2.amber); cb.position.set(-39.2 + k * 2.2, .4, -st.tz + 1.05); g.add(cb); } const pl2 = new THREE.PointLight(0xe8ecf0, 9, 10, 1.3); pl2.position.set(-37, 3, -st.tz + 1); g.add(pl2); G.add(g); S.plates = g; }
  if (SEC.has('grille')) { const g = new THREE.Group(); for (let k = 0; k < 22; k++) { const sl = box(.04, 2.3, 2.6, M2.steel); sl.position.set(0, 0, 0); sl.position.y = 1.15; sl.scale.z = 1; const bar = box(.05, .06, 2.6, M2.steel); bar.position.y = k * .11; g.add(bar); } G.add(g); g.position.set(14 - .3, 1, 0); S.grille = g; }
  if (SEC.has('barrier')) { const g = new THREE.Group(); const beams = []; for (const sz of [-1, 1]) for (const y of [.6, 1.2, 1.8]) { } for (const sz of [-1]) { const post = box(.14, 2.2, .14, M2.steel); post.position.set(-Lp / 2 - 6, 1.1, -(st.tz + 1.6)); g.add(post); const post2 = post.clone(); post2.position.z = -(st.tz - 1.6); g.add(post2);
      for (const y of [.55, 1.1, 1.65]) { const bm = box(.03, .03, 3.2, std({ color: 0xff3020, emissive: 0xff2010, emissiveIntensity: 4, transparent: true, opacity: .9 })); bm.position.set(-Lp / 2 - 6, y, -st.tz); g.add(bm); beams.push(bm); const em = box(.12, .12, .12, M2.red); em.position.set(-Lp / 2 - 6, y, -(st.tz + 1.55)); g.add(em); } } G.add(g); S.barrier = g; S.beams = beams; }
  if (SEC.has('switch')) { const g = new THREE.Group(); const b = box(.9, 1.2, .35, mat(0x5e6a58, { metalness: .3, roughness: .5 })); g.add(b); const pl = box(.7, .25, .04, mat(0xd8d4c0)); pl.position.set(0, .4, .19); g.add(pl); const cd = box(.12, 2.2, .12, M2.steel); cd.position.set(-.3, 1.6, 0); g.add(cd); const lv = box(.1, .7, .1, M2.red); lv.position.set(.15, -.1, .22); lv.geometry.translate(0, .32, 0); g.add(lv); const kn = cyl(.09, .09, .14, M2.black, 10); kn.rotation.z = Math.PI / 2; kn.position.set(.15, -.1, .22); g.add(kn); g.userData.lv = lv; g.position.set(-23, 2.2, .3); G.add(g); S.sw = g; }
  if (SEC.has('door')) { const g = new THREE.Group(); const d = box(1.4, 2.3, .08, mat(0x4a4e48, { metalness: .5, roughness: .45 })); g.add(d); const ab = box(.3, .2, .1, M2.red); ab.position.set(.9, .9, 0); g.add(ab); const lk = box(.2, .3, .12, M2.steel); lk.position.set(.5, 0, .05); g.add(lk); g.position.set(27, 2.15, -(W2 - .06)); G.add(g); S.door = g;
    const sp = []; for (let i = 0; i < 18; i++) { const s = sprite(0xffc070); s.scale.setScalar(.12); g.add(s); sp.push(s); } S.sparks = sp; }
  if (SEC.has('slit')) { const g = new THREE.Group(); const w = box(.4, 3.4, st.pw + .2, M2.conc); w.position.set(0, 1 + 1.7, 0); g.add(w); for (const dz of [-1.2, 1.2]) { const sl = box(.42, .08, .5, std({ color: 0xffe0a0, emissive: 0xffc870, emissiveIntensity: 1.6 })); sl.position.set(0, 2.55, dz); g.add(sl); }
    const rl = new THREE.PointLight(0xffd8a0, 3, 4); rl.position.set(.8, 2.5, 0); g.add(rl); g.position.set(Lp / 2 - .6, 0, 0); G.add(g); S.slit = g; }
  const railGlow = box(Lp + 60, .06, .14, std({ color: 0xff3a10, emissive: 0xff2a00, emissiveIntensity: 3, transparent: true })); railGlow.position.set(0, .52, -(st.tz + 1.42)); G.add(railGlow);
  // ---- Friedrichstrasse split: wall across the platform, control booths, Intershop, ticket window
  if (CFG.fri) { const wl = box(.4, st.H, st.pw / 2, mat(0x8a8e88)); add(wl, 4, st.H / 2 + .5, st.pw / 4); for (let k = 0; k < 3; k++) { const b = booth(9 + k * 3.2, 1.0, Math.PI); }
    const shop = new THREE.Group(); const ctr = box(5, 1.1, .8, mat(0x6a5040)); ctr.position.set(0, .55, 0); shop.add(ctr); const sh = box(5, 2.4, .4, mat(0x4a3a30)); sh.position.set(0, 1.7, -1.0); shop.add(sh);
      const r = rng(3); for (let i = 0; i < 60; i++) { const c = [0xc8202a, 0xf0f0e8, 0x2a5aa8, 0xd8a820, 0x2a8a4a][i % 5]; const bx = box(.22, .3, .2, std({ color: c, roughness: .5, emissive: c, emissiveIntensity: .15 })); bx.position.set(-2.3 + (i % 20) * .24, .8 + Math.floor(i / 20) * .55, -.75); shop.add(bx); }
      const sl = new THREE.PointLight(0xfff0c8, 10, 8); sl.position.set(0, 3, 1); shop.add(sl); shop.position.set(-22, 1, 1.9); shop.rotation.y = Math.PI; G.add(shop);
    const tk = box(2.2, 2.4, .3, mat(0x5a5e58)); add(tk, -32, 2.2, -1.5); add(box(.8, .5, .32, std({ color: 0xffe8b0, emissive: 0xffd890, emissiveIntensity: 1 })), -32, 2.4, -1.4); }
  // ---- trains
  const TR = (CFG.trains || []).map(o => { const tr = train(o.cars || 4, { lit: o.lit !== false, seed: o.seed || 3, body: sb || o.kind === 's' ? std({ color: 0x8a2a20, roughness: .5 }) : (o.kind === 'east' ? std({ color: 0xf0e8d0, roughness: .5 }) : null) }); if (sb || o.kind === 's') { const band = box(tr.userData.len, .6, 2.96, std({ color: 0xd8c08a, roughness: .5 })); band.position.set(tr.userData.len / 2 - 6.4, 3.0, 0); tr.add(band); } G.add(tr); FOLLOW['train' + (CFG.trains.indexOf(o))] = tr; return { tr, o }; });
  const trainX = (o) => { const t = T - o.t; if (o.stop == null) return o.x0 + o.v * t; // decelerate to stop then dwell then leave
    const D = o.stop - o.x0; const tb = 2 * D / o.v; if (t < tb) return o.x0 + o.v * t - o.v * t * t / (2 * tb); const td = t - tb - (o.dwell || 4); if (td < 0) return o.stop; return o.stop + .5 * 1.1 * td * td; };
  // ---- people
  const mk = { trapo: () => guardP('trapo'), grenz: () => guardP('grenz'), trapo0: () => guardP('trapo', false), bvg: () => human({ coat: C_BVG, hat: 'cap', capc: C_BVG, coatSkirt: false }), civ: () => civ({ coat: 0x5a4a3c, hat: 'hat' }), civ2: () => civ({ coat: 0x3a3a44 }), civw: () => civ({ coat: 0x7a3a34, h: 1.66 }), worker: () => human({ coat: 0x3a4a6a, dark: 0x22262c, hat: 'none' }), off: () => guardP('trapo', false) };
  for (const p of (CFG.ppl || [])) { if (!Array.isArray(p)) continue; const r = person(mk[p[3]] || mk.civ, p[0], 1, p[1], p[2] || 0, p[4] || 'idle', p[5] || 0); if (p[6]) r.walk = p[6]; if (p[7]) r.anim = () => (T >= p[7][0] ? p[7][1] : (p[4] || 'idle')); }
  spawn((CFG.ppl || []).filter(p => !Array.isArray(p)));
  // ---- 1989 torches / work lights
  const torches = []; for (const tq of (CFG.torch || [])) { const sl = new THREE.SpotLight(0xfff0d0, 40, 30, .35, .6, 1.4); sl.position.set(tq[0], 2.0, tq[1]); sl.target.position.set(tq[2], 2.2, tq[3]); G.add(sl, sl.target); torches.push(sl); }
  for (const wl of (CFG.worklights || [])) { const pl = new THREE.PointLight(0xffe0b0, 16, 22, 1.3); pl.position.set(wl[0], 3, wl[1]); G.add(pl); const lamp = box(.3, .3, .3, std({ color: 0xffffff, emissive: 0xffe8c0, emissiveIntensity: 3 })); lamp.position.copy(pl.position); G.add(lamp); }
  const tileSeq = (CFG.tiles || []).map((c, i) => std({ map: tileTex(c, 10 + i, .3, 18, 12, CFG.band || '#2e5d50'), roughness: .55 }));
  tileSeq.forEach(m => m.map.repeat.set(Lp / 9, 1));
  UPD = () => { applySky(A, 'under', 'under', 0); A.clouds.visible = false; scene.fog.density = dark ? .016 : .008;
    for (const { tr, o } of TR) { const x = trainX(o); tr.visible = T >= o.t - .01 && (o.t1 == null || T < o.t1); placeTrain(tr, x, (o.side || -1) * st.tz); }
    // bricks rising on the stairs
    if (stA.userData.brick) { const kb = CFG.brickAnim ? ev('brick', 1.2) : 1; stA.userData.brick.scale.y = Math.max(.01, kb); stA.userData.brick.position.y = 1 + 14 * .22 + .9 - (1 - kb) * 1.3; }
    const kp = ev('posters_off', .8); posters.forEach((p, i) => { const ki = cl(kp * 1.6 - i * .05); p.visible = ki < .99; p.rotation.z = ki * .6 * (i % 2 ? 1 : -1); p.position.y = 2.3 - ki * 2.2; });
    if (S.grille) { const kg = ev('sec_grille', 1.2); S.grille.scale.y = 1; S.grille.position.y = 1 + (1 - kg) * 2.4; S.grille.visible = kg > 0; }
    for (const nm of ['mats', 'plates', 'barrier', 'door', 'sw', 'slit', 'line']) { const o = S[nm]; if (!o) continue; const e = CFG.secAnim && CFG.secAnim.includes(nm === 'sw' ? 'switch' : nm) ? ev('sec_' + (nm === 'sw' ? 'switch' : nm), .6) : 1; o.visible = e > .01; if (nm === 'mats' || nm === 'plates' || nm === 'barrier') { o.scale.y = Math.max(.01, e); } else o.scale.setScalar(Math.max(.01, e)); }
    if (S.coil && CFG.secAnim && CFG.secAnim.includes('coil')) { const kc = ev('sec_coil', 1.4); S.coil.forEach(c => { c.scale.x = Math.max(.001, kc); }); }
    if (S.beams) { const fl = ev('alarm') > 0 && Math.floor(T * 6) % 2; S.beams.forEach((b, i) => { b.material.emissiveIntensity = 4; b.visible = !(ev('beam_cut') > 0 && i === 1); }); }
    if (S.sw) { S.sw.userData.lv.rotation.x = -ev('power_off', .4) * 1.2; }
    if (S.sparks) { const on = ev('weld') > 0 && T < evT('weld') + 3; S.sparks.forEach((s, i) => { s.visible = on; const r = rng(i * 13 + Math.floor(T * 15)); s.position.set(.45 + (r() - .5) * .3, -.1 + r() * .4, .1 + r() * .2); }); }
    const alarm = ev('alarm') > 0 && Math.floor(T * 5) % 2 === 0; if (S.plates) S.plates.children.forEach(c => { if (c.material === M2.amber) c.material.emissiveIntensity = alarm ? 6 : 1.5; });
    if (ev('power_off') > 0) st.tubes.forEach(t => t.material = M2.tubeDim);
    if (tileSeq.length) { const k = (T - evT('tiles')) / ((CFG.tileStep) || .9); const idx = k < 0 ? -1 : Math.min(tileSeq.length - 1, Math.floor(k)); if (idx >= 0) G.traverse(o => { if (o.isMesh && o.geometry.type === 'PlaneGeometry' && o.material.map && o.material.map.image && o.material.userData.tile !== false && o.position.y === st.H / 2) o.material = tileSeq[idx]; }); }
    const mm = new Date(0); hh.rotation.z = -(T * .02); mh.rotation.z = -(T * .2);
    const kr = ev('rail', .5); railGlow.visible = kr > 0; railGlow.material.opacity = kr * (.55 + .45 * Math.sin(T * 7));
    hidePeople(); animPeople(); };
}
if (CFG.set === 'station') setStation();
