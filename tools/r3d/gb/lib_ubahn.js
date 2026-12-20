// ===== Zonenzeit video 2: U-Bahn world builders (no text anywhere in 3D) =====
let UPD = () => {};
const FOLLOW = {};
if (!CFG.shadows) { renderer.shadowMap.enabled = false; A.sun.castShadow = false; }
const G = new THREE.Group(); scene.add(G);
const mat = (c, o = {}) => std(Object.assign({ color: c, roughness: .8 }, o));
const add = (m, x = 0, y = 0, z = 0, par = G) => { m.position.set(x, y, z); par.add(m); return m; };
const pop = (o, t0, d = .55) => { const k = cl((T - t0) / d); o.visible = k > 0; const s = k < 1 ? sm(k) * (1 + .12 * Math.sin(k * Math.PI)) : 1; o.scale.setScalar(Math.max(.001, s)); return k; };
const L0 = CFG.l0 || 0; const NL = TL.length;
const at = (n, f = 0) => { const i = n - L0; if (i < 0) return -1e9; if (i >= NL) return 1e9; return ls(i) + f * (le(i) - ls(i)); }; // time of a fraction through GLOBAL line n
const kAt = (n, f, d = .6) => sm(cl((T - at(n, f)) / d));       // 0..1 ramp starting at a fraction through global line n
const EVS = (CFG.evs || []); const ev = (name, d = .6) => { let k = 0; for (const e of EVS) if (e[1] === name) k = Math.max(k, sm(cl((T - e[0]) / (e[2] || d)))); return k; }; // [absTime, name, dur]
const evT = name => { for (const e of EVS) if (e[1] === name) return e[0]; return 1e9; };
SKY.under = { top: 0x05060a, hor: 0x0b0d12, glow: 0x000000, sun: [0xffffff, 0], hemi: [0xa8b4c0, 0x3a3226, .9], fog: 0x0a0b0e, dir: [.2, .8, .3], cloud: 0x000000, exp: 1.18, stars: 0, env: 0, water: 0x000000 };
SKY.street = { top: 0x0c1220, hor: 0x2a3040, glow: 0x5a4a3a, sun: [0xb8c4e0, .35], hemi: [0x8a96b0, 0x2a2622, .7], fog: 0x1c2230, dir: [.3, .6, .4], cloud: 0x2a3040, exp: 1.1, stars: 0, env: .05, water: 0x101820 };
scene.fog = new THREE.FogExp2(0x0a0b0e, .011);

// ---------- textures ----------
function tileTex(base, seed, dirt = .3, cols = 16, rows = 22, band) { return canvasTex(512, 512, (g, w, h) => { const r = rng(seed); g.fillStyle = '#2e2e2a'; g.fillRect(0, 0, w, h);
  const tw = w / cols, th = h / rows; const b = new THREE.Color(base);
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { const v = (r() - .5) * .07; const c = b.clone().offsetHSL(0, (r() - .5) * .04, v); g.fillStyle = '#' + c.getHexString(); g.fillRect(x * tw + 1.1, y * th + 1.1, tw - 2.2, th - 2.2); g.fillStyle = 'rgba(255,255,255,.09)'; g.fillRect(x * tw + 2, y * th + 2, tw - 4, 1.5); }
  if (band) { const bc = new THREE.Color(band); for (const yy of [rows - 3, 2]) for (let x = 0; x < cols; x++) { g.fillStyle = '#' + bc.clone().offsetHSL(0, 0, (r() - .5) * .05).getHexString(); g.fillRect(x * tw + 1.1, yy * th + 1.1, tw - 2.2, th - 2.2); } }
  const gr = g.createLinearGradient(0, h, 0, h * .4); gr.addColorStop(0, `rgba(28,22,14,${dirt})`); gr.addColorStop(1, 'rgba(28,22,14,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(40,30,20,${r() * .1})`; g.fillRect(r() * w, r() * h * .3 + h * .7 * r(), 1 + r() * 10, 1 + r() * 30); } }, true); }
const concTex = noiseTex('#77746c', .3, 11, 9000);
const ballastTex = noiseTex('#4e4a44', .85, 13, 26000);
const terrazzo = canvasTex(512, 512, (g, w, h) => { const r = rng(17); g.fillStyle = '#8a857a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = 90 + r() * 90; g.fillStyle = `rgba(${v},${v - 4},${v - 10},.5)`; g.fillRect(r() * w, r() * h, 1 + r() * 2.5, 1 + r() * 2.5); }
  g.strokeStyle = 'rgba(30,28,24,.35)'; g.lineWidth = 2; for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(k * w / 4, 0); g.lineTo(k * w / 4, h); g.stroke(); g.beginPath(); g.moveTo(0, k * h / 4); g.lineTo(w, k * h / 4); g.stroke(); } }, true);
const M2 = {
  conc: std({ map: concTex, color: 0x8a867c, roughness: .95 }), ballast: std({ map: ballastTex, color: 0x6a665e, roughness: 1 }), floor: std({ map: terrazzo, roughness: .55 }),
  rail: std({ color: 0xb4bac0, roughness: .25, metalness: .9 }), railS: std({ color: 0x4a3e34, roughness: .9 }), sleeper: mat(0x2e2a26), steel: std({ color: 0x4a4f55, roughness: .5, metalness: .6 }),
  ceil: std({ color: 0xc8c4b8, roughness: .9 }), beam: std({ color: 0xb0aca0, roughness: .9 }),
  line: std({ color: 0xf4f2ea, roughness: .6, emissive: 0x1a1a1a }),
  tube: std({ color: 0xffffff, emissive: 0xf4f6ff, emissiveIntensity: 2.4 }), tubeDim: std({ color: 0xd8d2c0, emissive: 0xffe9b8, emissiveIntensity: .55 }), tubeOff: std({ color: 0x9a9890, roughness: .5 }),
  yellow: std({ color: 0xf0b400, roughness: .42, metalness: .1 }), yellowD: std({ color: 0xc88e00, roughness: .5 }), roof: std({ color: 0x6a6e72, roughness: .6, metalness: .3 }),
  win: std({ color: 0xbfc8c8, emissive: 0x302818, emissiveIntensity: .3, roughness: .05, metalness: .2, transparent: true, opacity: .32, depthWrite: false }), glassD: std({ color: 0x141a20, roughness: .08, metalness: .5 }), frame: std({ color: 0x2a2a2c, roughness: .5 }),
  seat: std({ color: 0x8a5a3a, roughness: .7 }), interior: std({ color: 0xd8d0c0, roughness: .8 }),
  head: std({ color: 0xffffff, emissive: 0xfff6e0, emissiveIntensity: 4 }), tail: std({ color: 0xff2a1a, emissive: 0xff2010, emissiveIntensity: 3 }),
  woodG: mat(0x4a3424), brick: std({ map: brickTex, color: 0xb8a898 }), wire: std({ color: 0x9aa0a6, roughness: .3, metalness: .85 }),
  red: std({ color: 0xff2020, emissive: 0xff1010, emissiveIntensity: 3 }), green: std({ color: 0x30ff60, emissive: 0x20ff50, emissiveIntensity: 3 }), amber: std({ color: 0xffb020, emissive: 0xff9a10, emissiveIntensity: 3 }),
  paintW: std({ color: 0xf2f0e8, emissive: 0x303030, roughness: .7 }), dark: mat(0x141416), black: mat(0x050506), grey: mat(0x6a6e66) };

// ---------- people (rigged, realistic proportions) ----------
const C_TRAPO = 0x34435c, C_GRENZ = 0x5b6646, C_BVG = 0x2a3550;
function guardP(kind = 'trapo', rifle = true) { const col = kind === 'trapo' ? C_TRAPO : C_GRENZ; return human({ coat: col, hat: 'cap', capc: col, rifle, belt: true, coatSkirt: true }); }
function civ(o = {}) { return human(Object.assign({ coat: 0x5a4a3c, dark: 0x1c1a18, coatSkirt: true }, o)); }
const PEOPLE = []; function person(fn, x, y, z, ry = 0, anim = 'idle', ph = 0, sp = 1) { const holder = new THREE.Group(); holder.position.set(x, y, z); holder.rotation.y = ry; G.add(holder);
  const rec = { holder, p: null, anim, ph, sp, walk: null }; whenModels(() => { rec.p = fn(); holder.add(rec.p); }); PEOPLE.push(rec); return rec; }
function animPeople() { for (const r of PEOPLE) { if (!r.p) continue; const a = typeof r.anim === 'function' ? r.anim() : r.anim; r.p.userData.play(a, T * r.sp + r.ph);
  if (r.walk) { const [x0, z0, x1, z1, t0, t1] = r.walk; const k = cl((T - t0) / (t1 - t0)); r.holder.position.x = lerp(x0, x1, k); r.holder.position.z = lerp(z0, z1, k); }
  if (r.path) { const [P, t0, t1, y0] = r.path; const k = cl((T - t0) / (t1 - t0)); let L = 0; const segs = []; for (let i = 0; i < P.length - 1; i++) { const d = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][2] - P[i][2]); segs.push(d); L += d; }
    let u = k * L, i = 0; while (i < segs.length - 1 && u > segs[i]) { u -= segs[i]; i++; } const f = segs[i] ? u / segs[i] : 0; const a = P[i], b = P[i + 1] || P[i];
    r.holder.position.set(lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f)); if (k < 1 && k > 0) r.holder.rotation.y = Math.atan2(b[0] - a[0], b[2] - a[2]); } } }

// ---------- track / station ----------
function track(x0, x1, z, opt = {}) { const g = new THREE.Group(); const L = x1 - x0, cx = (x0 + x1) / 2;
  const bal = sh(new THREE.Mesh(new THREE.BoxGeometry(L, .2, 3.0), M2.ballast), false, true); bal.position.set(cx, .1, z); g.add(bal);
  const n = Math.floor(L / .7); const sl = new THREE.InstancedMesh(new THREE.BoxGeometry(.24, .14, 2.4), M2.sleeper, n); const m4 = new THREE.Matrix4();
  for (let i = 0; i < n; i++) { m4.makeTranslation(x0 + i * .7 + .3, .24, z); sl.setMatrixAt(i, m4); } sl.receiveShadow = true; g.add(sl);
  for (const dz of [-.72, .72]) { const r = box(L, .16, .07, M2.rail); r.position.set(cx, .39, z + dz); g.add(r); const w = box(L, .12, .14, M2.railS); w.position.set(cx, .33, z + dz); g.add(w); }
  if (opt.third !== false) { const s = opt.third || 1; const tr = box(L, .1, .1, M2.steel); tr.position.set(cx, .45, z + s * 1.42); g.add(tr); const cov = box(L, .04, .26, mat(0x6a5a3a)); cov.position.set(cx, .56, z + s * 1.45); g.add(cov); }
  G.add(g); return g; }
function tubeLight(x, y, z, len = 1.5, m = M2.tube) { const t = box(len, .07, .13, m); t.castShadow = false; t.position.set(x, y, z); G.add(t); const hs = box(len + .1, .05, .2, M2.steel); hs.position.set(x, y + .06, z); G.add(hs); return t; }
// island platform station along x; o: {tile, band, seed, len, pw, w, light:'full'|'dim'|'off', col}
function station(o) { const Lp = o.len || 84, pw = o.pw || 6, W = o.w || 17, H = 4.4; const tm = std({ map: tileTex(o.tile || '#7fae9a', o.seed || 3, .35, 18, 12, o.band), roughness: .55 }); tm.map.repeat.set(Lp / 9, 1);
  add(box(Lp + 220, .3, W + 2, M2.ballast), 0, -.15, 0);
  add(box(Lp, 1.0, pw, M2.floor), 0, .5, 0); M2.floor.map.repeat.set(Lp / 6, pw / 6);
  for (const sz of [-1, 1]) { add(box(Lp, .02, .3, M2.line), 0, 1.01, sz * (pw / 2 - .25)); add(box(Lp, .9, .06, M2.conc), 0, .45, sz * pw / 2); }
  for (const sz of [-1, 1]) { if (o.cut && sz > 0) continue; const wl = new THREE.Mesh(new THREE.PlaneGeometry(Lp, H), tm); wl.position.set(0, H / 2, sz * W / 2); wl.rotation.y = sz > 0 ? Math.PI : 0; wl.receiveShadow = true; G.add(wl);
    const tw = new THREE.Mesh(new THREE.PlaneGeometry(220, H + .4), std({ map: concTex, color: 0x4a4842, roughness: 1 })); tw.position.set(sz * (Lp / 2 + 110), (H + .4) / 2, sz * 0 + (sz) * W / 2 - sz * .01); tw.rotation.y = sz > 0 ? Math.PI : 0; G.add(tw);
    const tw2 = tw.clone(); tw2.position.x = -tw.position.x; G.add(tw2); }
  add(box(Lp + 220, .4, W, M2.ceil), 0, H + .2, 0); for (let x = -Lp / 2; x <= Lp / 2; x += 4) add(box(.3, .35, W, M2.beam), x, H - .15, 0);
  const cols = []; for (let x = -Lp / 2 + 4; x < Lp / 2 - 2; x += 6) { cols.push(add(box(.32, H - 1, .32, o.col || std({ color: new THREE.Color(o.tile || '#7fae9a').multiplyScalar(.55), roughness: .5, metalness: .3 })), x, 1 + (H - 1) / 2, 0)); }
  const lm = o.light === 'off' ? M2.tubeOff : o.light === 'dim' ? M2.tubeDim : M2.tube; const tubes = [];
  for (let x = -Lp / 2 + 3; x < Lp / 2; x += (o.light === 'full' ? 3.2 : 9)) tubes.push(tubeLight(x, H - .35, -1.3, 1.5, lm), tubeLight(x, H - .35, 1.3, 1.5, lm));
  const pi = o.light === 'full' ? 22 : o.light === 'dim' ? 7 : 2.2; for (let x = -Lp / 2 + 7; x < Lp / 2; x += 14) { const pl = new THREE.PointLight(o.light === 'full' ? 0xeef2f6 : 0xdfe2cf, pi, 20, 1.3); pl.position.set(x, H - .8, 0); G.add(pl); }
  for (const sz of [-1, 1]) { add(box(.4, H, 3.6, M2.conc), sz * (Lp / 2 + 110), H / 2, 0); }
  const ti = o.light === "full" ? 6 : o.light === "dim" ? 3.2 : 1.6; for (let x = -Lp / 2 - 20; x < Lp / 2 + 30; x += 42) for (const sz of [-1, 1]) { const pl = new THREE.PointLight(0xc8d0d8, ti, 14, 1.4); pl.position.set(x, H - .9, sz * (pw / 2 + 2.6)); G.add(pl); }
  track(-Lp / 2 - 110, Lp / 2 + 110, -(pw / 2 + 2.0), { third: -1 }); track(-Lp / 2 - 110, Lp / 2 + 110, pw / 2 + 2.0, { third: 1 });
  return { Lp, H, W, pw, tm, cols, tubes, tz: pw / 2 + 2.0 }; }
// staircase on the platform going up to +x, enclosed; o.bricked: a brick wall closes the top
function stairs(x, n = 14, bricked = true) { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const s = box(.32, .2 + i * .22, 2.6, M2.floor); s.position.set(i * .32, 1 + (.2 + i * .22) / 2, 0); g.add(s); }
  for (const sz of [-1, 1]) { const w = box(n * .32 + .4, 1.1 + n * .22, .12, M2.conc); w.position.set(n * .16, 1 + (1.1 + n * .22) / 2 - .3, sz * 1.36); g.add(w); const rl = box(n * .32, .05, .05, M2.steel); rl.position.set(n * .16, 1 + n * .11 + .95, sz * 1.25); rl.rotation.z = Math.atan2(.22, .32); g.add(rl); }
  if (bricked) { const bw = box(.35, 2.6, 2.6, M2.brick); bw.position.set(n * .32 - .1, 1 + n * .22 + .9, 0); g.add(bw); g.userData.brick = bw; }
  g.position.set(x, 0, 0); G.add(g); return g; }
function poster(x, z, ry, col) { const g = new THREE.Group(); const p = box(1.9, 2.6, .03, mat(col, { roughness: .95 })); g.add(p);
  const blk = box(1.5, .5, .035, mat(0xf0e8d8)); blk.position.y = .7; g.add(blk); const blk2 = box(1.2, .9, .035, mat(new THREE.Color(col).multiplyScalar(.5))); blk2.position.y = -.4; g.add(blk2);
  const fr = box(2.05, 2.75, .02, mat(0x1e1e1e)); fr.position.z = -.02; g.add(fr); g.position.set(x, 2.3, z); g.rotation.y = ry; G.add(g); return g; }
function bench(x, z) { add(box(2.2, .1, .5, M2.woodG), x, 1.48, z); add(box(2.2, .5, .06, M2.woodG), x, 1.78, z - .25); for (const dx of [-.9, .9]) add(box(.08, .45, .45, M2.steel), x + dx, 1.25, z); }
function booth(x, z, ry = 0) { const g = new THREE.Group(); const b = box(2.0, 2.3, 1.5, mat(0x5e625a)); b.position.y = 1.15; g.add(b); const rf = box(2.2, .1, 1.7, M2.dark); rf.position.y = 2.35; g.add(rf);
  const w = box(1.3, .55, .04, std({ color: 0xffe6b0, emissive: 0xffcc70, emissiveIntensity: .9 })); w.position.set(0, 1.6, .77); g.add(w); const sl = box(.08, .3, .04, M2.black); sl.position.set(0, 1.6, .79); g.add(sl);
  const l = new THREE.PointLight(0xffd090, 3, 5); l.position.set(0, 1.6, 1.3); g.add(l); g.position.set(x, 1, z); g.rotation.y = ry; G.add(g); return g; }
function coil(len, r = .28) { const g = new THREE.Group(); const n = Math.floor(len / .3); const geo = new THREE.TorusGeometry(r, .01, 4, 16); for (let i = 0; i < n; i++) { const t = new THREE.Mesh(geo, M2.wire); t.position.x = i * .3; t.rotation.y = Math.PI / 2 + .3; t.rotation.z = (i % 3) * .2; g.add(t); } return g; }
// ---------- trains ----------
// BVG large-profile D-type style car, 12.8 m, coupled in pairs; dir +x is the front
function train(cars = 4, o = {}) { const g = new THREE.Group(); const CL = 12.8, lit = o.lit !== false; const winM = lit ? M2.win : M2.glassD; const body = o.body || M2.yellow;
  const prof = new THREE.Shape(); prof.moveTo(-1.32, 0); prof.lineTo(1.32, 0); prof.lineTo(1.34, 2.3); prof.quadraticCurveTo(1.32, 2.85, .9, 2.98); prof.lineTo(-.9, 2.98); prof.quadraticCurveTo(-1.32, 2.85, -1.34, 2.3); prof.lineTo(-1.32, 0);
  for (let i = 0; i < cars; i++) { const c = new THREE.Group(); const ex = new THREE.ExtrudeGeometry(prof, { depth: CL - .4, bevelEnabled: true, bevelSize: .12, bevelThickness: .12, bevelSegments: 3 }); ex.translate(0, 0, -(CL - .4) / 2); ex.rotateY(Math.PI / 2);
    const bm = sh(new THREE.Mesh(ex, body)); bm.position.y = .62; c.add(bm);
    const rf = box(CL - .6, .08, 1.7, M2.roof); rf.position.y = 3.63; c.add(rf); const sk = box(CL - .6, .32, 2.5, M2.dark); sk.position.y = .5; c.add(sk);
    for (const sz of [-1, 1]) { for (let k = 0; k < 4; k++) { const wx = -CL / 2 + 1.9 + k * 3.0 + (k > 1 ? .6 : 0); const w = box(1.5, .95, .04, winM); w.position.set(wx, 2.42, sz * 1.475); c.add(w); for (const [dx, dy, ww, hh] of [[0, .5, 1.62, .07], [0, -.5, 1.62, .07], [.78, 0, .07, 1.07], [-.78, 0, .07, 1.07]]) { const f = box(ww, hh, .05, M2.frame); f.position.set(wx + dx, 2.42 + dy, sz * 1.475); c.add(f); } }
      for (const dx of [-3.3, 3.3]) { const d = box(1.3, 2.15, .03, M2.yellowD); d.position.set(dx, 1.9, sz * 1.47); c.add(d); for (const ddx of [-.32, .32]) { const dw = box(.42, .75, .035, winM); dw.position.set(dx + ddx, 2.45, sz * 1.485); c.add(dw); } const seam = box(.02, 2.1, .04, M2.frame); seam.position.set(dx, 1.9, sz * 1.485); c.add(seam); }
      const bl = box(CL - .7, .05, .03, M2.frame); bl.position.set(0, 1.55, sz * 1.475); c.add(bl); }
    if (lit) { const inM = std({ color: 0xd8ccb0, roughness: .8, emissive: 0x3a3020, emissiveIntensity: .6 }); const fl = box(CL - .6, .06, 2.6, mat(0x6a5a4a)); fl.position.y = 1.05; c.add(fl); const ce = box(CL - .6, .06, 2.4, std({ color: 0xf0e8d8, emissive: 0xc8b890, emissiveIntensity: .7 })); ce.position.y = 3.35; c.add(ce);
      const opens = []; for (let k = 0; k < 4; k++) { const wx = -CL / 2 + 1.9 + k * 3.0 + (k > 1 ? .6 : 0); opens.push([wx - .75, wx + .75]); } for (const dx of [-3.3, 3.3]) opens.push([dx - .62, dx + .62]);
      for (const sz of [-1, 1]) { const lo = box(CL - .6, .85, .06, inM); lo.position.set(0, 1.5, sz * 1.3); c.add(lo); const up = box(CL - .6, .45, .06, inM); up.position.set(0, 3.1, sz * 1.3); c.add(up);
        let run = null; for (let x = -CL / 2 + .3; x <= CL / 2 - .3 + 1e-6; x += .1) { const open = opens.some(o => x > o[0] && x < o[1]); if (!open && run == null) run = x; if ((open || x >= CL / 2 - .31) && run != null) { const w_ = x - run; if (w_ > .05) { const pb = box(w_, 1.0, .06, inM); pb.position.set(run + w_ / 2, 2.4, sz * 1.3); c.add(pb); } run = null; } } }
      for (let k = 0; k < 4; k++) { const sx = -CL / 2 + 1.9 + k * 3.0 + (k > 1 ? .6 : 0); for (const sz of [-1, 1]) { const se = box(1.3, .45, .55, M2.seat); se.position.set(sx, 1.35, sz * .95); c.add(se); const sb = box(1.3, .6, .1, M2.seat); sb.position.set(sx, 1.8, sz * 1.2); c.add(sb); } }
      const pl = new THREE.PointLight(0xffe2b0, 3.5, 6, 1.6); pl.position.set(0, 2.8, 0); c.add(pl); }
    for (const bx of [-4.4, 4.4]) { const bg = box(2.4, .45, 2.2, M2.dark); bg.position.set(bx, .32, 0); c.add(bg); for (const wz of [-.72, .72]) for (const wx of [-.8, .8]) { const wh = cyl(.36, .36, .1, M2.steel, 14); wh.rotation.x = Math.PI / 2; wh.position.set(bx + wx, .36, wz); c.add(wh); } }
    c.position.x = i * CL; g.add(c); }
  // driver cab front (last car) and rear: windscreens, lights
  const fx = (cars - 1) * CL + CL / 2 + .05, rx = -CL / 2 - .05; const F = new THREE.Group();
  for (const [x, s] of [[fx, 1], [rx, -1]]) { for (const sz of [-.55, .55]) { const ws = box(.04, 1.0, .95, std({ color: 0x9aa8b0, roughness: .05, metalness: .3, transparent: true, opacity: .18, depthWrite: false })); ws.position.set(x, 2.45, sz); F.add(ws); for (const [dy, dzz, hh, ww] of [[.52, 0, .08, 1.05], [-.52, 0, .08, 1.05], [0, .5, 1.1, .07], [0, -.5, 1.1, .07]]) { const bb = box(.05, hh, ww, M2.frame); bb.position.set(x, 2.45 + dy, sz + dzz); F.add(bb); } }
    const dest = box(.04, .28, .9, std({ color: 0xfff6dc, emissive: 0xffeab0, emissiveIntensity: lit ? 1.2 : .2 })); dest.position.set(x, 3.22, 0); F.add(dest);
    for (const sz of [-.85, .85]) { const h = cyl(.12, .12, .06, s > 0 ? M2.head : M2.tail, 14); h.rotation.z = Math.PI / 2; h.position.set(x, 1.25, sz); F.add(h); } }
  for (const [x, s] of [[fx, 1], [rx, -1]]) { const dash = box(.5, .9, 2.3, M2.dark); dash.position.set(x - s * .35, 1.55, 0); F.add(dash); const ctl = box(.25, .12, .3, M2.steel); ctl.position.set(x - s * .5, 2.05, .5); F.add(ctl); const bw = box(.06, 2.2, 2.5, mat(0x6a6a62)); bw.position.set(x - s * 1.7, 2.2, 0); F.add(bw); const cl = box(1.7, .05, 2.5, mat(0x9a968a)); cl.position.set(x - s * .85, 3.3, 0); F.add(cl); const cpl = new THREE.PointLight(0xffd8a0, .6, 3); cpl.position.set(x - s * .9, 3.0, 0); F.add(cpl); }
  g.add(F); if (o.headlight !== false) { const hl = new THREE.SpotLight(0xfff4dc, 80, 60, .45, .5, 1.2); hl.position.set(fx + .2, 1.4, 0); hl.target.position.set(fx + 12, .4, 0); g.add(hl, hl.target); }
  g.userData.len = cars * CL; g.userData.front = fx; return g; }
// moving train helper: position by distance along x (front at s)
const placeTrain = (tr, s, z, y = .3) => { tr.position.set(s - tr.userData.front, y, z); };
// ---------- people from config dicts: {k, x, y, z, ry, a, ph, sp, path:[[x,y,z]..], pt:[t0,t1], sched:[[t, anim]..], hide:[t0,t1]} ----------
const MK = { trapo: () => guardP('trapo'), grenz: () => guardP('grenz'), trapo0: () => guardP('trapo', false), grenz0: () => guardP('grenz', false), bvg: () => human({ coat: C_BVG, hat: 'cap', capc: C_BVG }),
  civ: () => civ({ coat: 0x5a4a3c, hat: 'hat' }), civ2: () => civ({ coat: 0x3a3a44, hat: 'hat', hatc: 0x2a2a2e }), civ3: () => civ({ coat: 0x2e3a2e, hat: 'hat', hatc: 0x3a3028 }), civw: () => civ({ coat: 0x6a4038, h: 1.66, female: 1 }), civw2: () => civ({ coat: 0x4a5a6a, h: 1.64, female: 1 }),
  child: () => civ({ coat: 0x5a5a6a, h: 1.18, female: 1 }), worker: () => human({ coat: 0x3a4a6a, dark: 0x22262c, hat: 'cap', capc: 0x2a3040 }), workerO: () => human({ coat: 0xb86a20, dark: 0x22262c, hat: 'cap', capc: 0x3a3a3a }), stasi: () => civ({ coat: 0x3a3a3a, hat: 'hat', hatc: 0x222222 }),
  driver: () => human({ coat: C_BVG, hat: 'cap', capc: C_BVG }), wendt: () => human({ coat: 0x3e4236, dark: 0x1c1c18, coatSkirt: false, hat: 'cap', capc: 0x2e3028 }) };
function spawn(list) { const out = []; for (const p of (list || [])) { const r = person(MK[p.k] || MK.civ, p.x || 0, p.y ?? 1, p.z || 0, p.ry || 0, p.a || 'idle', p.ph || 0, p.sp || 1);
    if (p.path) r.path = [p.path, p.pt[0], p.pt[1]]; if (p.walk) r.walk = p.walk;
    if (p.sched) { const sc = p.sched; const a0 = p.a || 'idle'; r.anim = () => { let a = a0; for (const [t, n] of sc) if (T >= t) a = n; return a; }; }
    if (p.hide) { r.hide = p.hide; } if (p.vis) r.vis = p.vis; out.push(r); } return out; }
function hidePeople() { for (const r of PEOPLE) { let v = true; if (r.hide) v = !(T >= r.hide[0] && T < r.hide[1]); if (r.vis) v = v && T >= r.vis[0] && T < r.vis[1]; r.holder.visible = v; } }
