// ===== SET cut: street above, station below, cut open along z = +W/2 =====
// CFG: tile, band, v (station variant), street: 'mitte'|'night'|'wall'|'kma'|'bornholmer', entr: [{x, state:'open'|'slabs'|'bricked', anim:evname}], signs, vents, trams, wall, people (ppl), trains
function setOpen() { // open-air S-Bahn station (Bornholmer Strasse): two island platforms, border fence between, steel bridge above, dusk
  const dusk = CFG.night ? 'street' : 'pre'; const gr = box(600, .2, 200, std({ map: noiseTex('#4a4a3a', .6, 9, 20000), color: 0x7a7a62, roughness: 1 })); add(gr, 0, -.1, 0);
  for (const pz of [-9, 9]) { add(box(120, 1.0, 6, M2.floor), 0, .5, pz); for (const sz of [-1, 1]) add(box(120, .02, .3, M2.line), 0, 1.01, pz + sz * 2.75); track(-300, 300, pz - 5, { third: -1 }); track(-300, 300, pz + 5, { third: 1 });
    for (let x = -54; x <= 54; x += 12) { add(box(.2, 3.4, .2, M2.steel), x, 2.7, pz); add(box(1.4, .1, .3, std({ color: 0xffffff, emissive: 0xffe8c0, emissiveIntensity: 2 })), x, 4.4, pz); const pl = new THREE.PointLight(0xffe8c8, 10, 14, 1.4); pl.position.set(x, 4.2, pz); G.add(pl); } }
  const fence = new THREE.Group(); for (let x = -300; x < 300; x += 3) { const p_ = box(.12, 4.5, .12, M2.steel); p_.position.set(x, 2.25, 0); fence.add(p_); } const mesh = box(600, 4.2, .04, std({ color: 0x8a9098, metalness: .5, roughness: .5, transparent: true, opacity: .45 })); mesh.position.set(0, 2.2, 0); fence.add(mesh); const top = coil(600, .3); top.position.set(-300, 4.6, 0); fence.add(top); G.add(fence);
  const br = new THREE.Group(); const deck = box(14, 1.2, 80, mat(0x3a3e40, { metalness: .5 })); deck.position.set(30, 9, 0); br.add(deck); for (const sx of [-1, 1]) { const tr = box(.5, 4, 80, steelM()); tr.position.set(30 + sx * 6.8, 11.5, 0); br.add(tr); for (let z = -40; z <= 40; z += 4) { const d = box(.3, 5.2, .3, steelM()); d.position.set(30 + sx * 6.8, 11.5, z); d.rotation.x = (z / 4 % 2 ? .6 : -.6); br.add(d); } } G.add(br);
  const sun = new THREE.DirectionalLight(0xffc8a0, CFG.night ? .3 : 1.4); sun.position.set(-80, 40, 60); G.add(sun);
  const TR = (CFG.trains || []).map(o => { const tr = train(o.cars || 6, { lit: true, body: std({ color: 0x8a2a20, roughness: .5 }) }); G.add(tr); return { tr, o }; });
  spawn(CFG.ppl); const crowd = CFG.crowd || 0;
  UPD = () => { applySky(A, dusk, dusk, 0); A.clouds.visible = !CFG.night; scene.fog.density = .004; for (const { tr, o } of TR) { placeTrain(tr, o.x0 + o.v * (T - o.t), o.z); tr.visible = T >= o.t; } hidePeople(); animPeople(); }; }
function steelM() { return std({ color: 0x4a5058, metalness: .6, roughness: .45 }); }
function setCut() {
  if (CFG.open) return setOpen();
  const st = station({ tile: CFG.tile || '#c8b47c', band: CFG.band || '#7a5a2a', seed: CFG.seed || 4, len: CFG.len || 84, light: CFG.light || (CFG.v === 'ghost' ? 'dim' : 'full'), cut: true });
  const W2 = st.W / 2, Y = 9.4, zc = W2; const night = CFG.street !== 'day';
  // section face (earth) with hole for the station
  const earthM = std({ map: noiseTex('#6a5440', .5, 21, 20000), color: 0xb8946a, roughness: 1, emissive: 0x1c140c }); const asph = std({ color: 0x2e2e30, roughness: .9 });
  const face = (x0, x1, y0, y1) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0), earthM); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, zc + .02); G.add(m); };
  const LX = 160; face(-LX, -st.Lp / 2 - 110, -1, Y); face(st.Lp / 2 + 110, LX, -1, Y); face(-LX, LX, -4, -.3);
  { const holes = (CFG.entr || [{ x: 18 }, { x: -30 }]).map(e => [e.x - .3, e.x + 26 * .32 + .5]).sort((a, b) => a[0] - b[0]); let x0 = -st.Lp / 2 - 110; for (const [a, b] of holes) { face(x0, a, st.H + .4, Y - .3); x0 = b; } face(x0, st.Lp / 2 + 110, st.H + .4, Y - .3);
    const edge = box(2 * LX, .06, .06, std({ color: 0xffffff, emissive: 0x8a8a8a })); edge.position.set(0, Y - .02, zc + .06); G.add(edge); }
  const fr = box(2 * LX, .3, .3, asph); fr.position.set(0, Y - .15, zc + .05); G.add(fr);
  // street surface (z from far to the cut), sidewalks, kerbs
  const road = box(2 * LX, .3, 60, asph); road.position.set(0, Y - .15, zc - 30); G.add(road);
  const swM = std({ map: terrazzo, color: 0x9a968c, roughness: .9 }); for (const [z0, z1] of [[zc - 5, zc], [zc - 24, zc - 19]]) { const sw = box(2 * LX, .2, z1 - z0, swM); sw.position.set(0, Y + .1, (z0 + z1) / 2); G.add(sw); }
  for (let x = -LX; x < LX; x += 6) { const d = box(3, .02, .15, std({ color: 0xd8d4c8, emissive: 0x202020 })); d.position.set(x, Y + .01, zc - 12); G.add(d); }
  // buildings behind
  const bm = [0x6a625a, 0x7a6e60, 0x5e5a56, 0x847868, 0x6e6658]; const r = rng(11);
  for (let x = -LX + 8; x < LX; x += 16 + r() * 4) { const h = 14 + r() * 8; const b = box(14 + r() * 3, h, 12, std({ color: bm[Math.floor(r() * 5)], roughness: .9 })); b.position.set(x, Y + h / 2, zc - 32); G.add(b);
    for (let fy = 0; fy < 5; fy++) for (let fx = -2; fx <= 2; fx++) { const lit = r() < (night ? .45 : 0); const w = box(1.1, 1.5, .08, lit ? std({ color: 0xffe0a0, emissive: 0xffc870, emissiveIntensity: 1.1 }) : std({ color: 0x2a2e34, roughness: .3 })); w.position.set(x + fx * 2.6, Y + 3 + fy * 3, zc - 25.95); G.add(w); } }
  // street lights
  for (let x = -LX + 10; x < LX; x += 24) { const p = box(.15, 7, .15, M2.steel); p.position.set(x, Y + 3.5, zc - 4.5); G.add(p); const hd = box(.8, .2, .4, std({ color: 0xffffff, emissive: 0xffd8a0, emissiveIntensity: night ? 3 : .2 })); hd.position.set(x, Y + 7, zc - 5.3); G.add(hd); if (night) { const pl = new THREE.PointLight(0xffd8a0, 26, 22, 1.4); pl.position.set(x, Y + 6.5, zc - 6); G.add(pl); } }
  const moon = new THREE.DirectionalLight(0xa8bce0, night ? 1.1 : 2.4); moon.position.set(-40, 80, 60); G.add(moon);
  // entrances: stairs from the sidewalk down to the platform (cut open), with sign post
  const EN = [];
  for (const e of (CFG.entr || [{ x: 18 }, { x: -30 }])) { const g = new THREE.Group(); g.position.set(e.x, 0, 0); G.add(g); const n = 26;
    for (let i = 0; i < n; i++) { const s = box(.32, .3, 2.4, M2.floor); s.position.set(i * .32, 1 + i * .32 + .15, zc - 2.6); g.add(s); }
    const wl = box(n * .32 + .4, Y, .2, M2.conc); wl.position.set(n * .16, Y / 2, zc - 3.9); g.add(wl);
    const opening = box(3.2, .4, 2.6, mat(0x060606)); opening.position.set(n * .32 - 1.4, Y - .1, zc - 2.6); g.add(opening);
    for (const dz of [-1.35, 1.35]) { const rl = box(3.4, .06, .06, M2.steel); rl.position.set(n * .32 - 1.4, Y + 1.0, zc - 2.6 + dz); g.add(rl); for (const dx of [-1.6, 1.6]) { const po = box(.06, 1, .06, M2.steel); po.position.set(n * .32 - 1.4 + dx, Y + .5, zc - 2.6 + dz); g.add(po); } }
    const slabs = new THREE.Group(); for (let k = 0; k < 4; k++) { const sl = box(.85, .3, 2.8, M2.conc); sl.position.set(n * .32 - 2.7 + k * .86, Y + .15, zc - 2.6); slabs.add(sl); } g.add(slabs);
    const brick = box(.35, 2.8, 2.5, M2.brick); brick.position.set(1.0, 2.4, zc - 2.6); g.add(brick);
    const post = box(.12, 3.2, .12, M2.steel); post.position.set(n * .32 + .6, Y + 1.6, zc - 4.6); g.add(post); const sign = box(.9, .9, .12, std({ color: 0x2a4aa8, emissive: 0x1a3aa0, emissiveIntensity: night ? 1.6 : .3 })); sign.position.set(n * .32 + .6, Y + 3.5, zc - 4.6); g.add(sign);
    const ink = box(.5, .55, .14, std({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: night ? 1.2 : .3 })); ink.position.set(n * .32 + .6, Y + 3.5, zc - 4.58); g.add(ink);
    EN.push({ e, g, slabs, brick, sign, ink, post }); }
  // vents (grille in the sidewalk) with dust
  const vents = (CFG.vents || []).map(x => { const v = box(2.2, .05, 1.2, M2.steel); v.position.set(x, Y + .22, zc - 2.0); G.add(v); const d = []; for (let i = 0; i < 16; i++) { const s = sprite(0xc8b8a0, false); s.material.opacity = .3; s.scale.setScalar(.5); G.add(s); d.push(s); } return { v, d, x }; });
  // trams on the street
  const trams = (CFG.trams || []).map(q => { const g = new THREE.Group(); const b = box(14, 3.0, 2.4, std({ color: 0xe8c870, roughness: .5 })); b.position.y = 1.9; g.add(b); const band = box(14.05, .5, 2.45, std({ color: 0xc83a2a })); band.position.y = 1.1; g.add(band);
    for (let k = 0; k < 6; k++) { const w = box(1.5, .9, 2.46, std({ color: 0xffe8b0, emissive: 0xffd890, emissiveIntensity: night ? .9 : .1 })); w.position.set(-5.5 + k * 2.2, 2.5, 0); g.add(w); } const pg = box(.08, 1.6, .08, M2.steel); pg.position.set(0, 4.2, 0); pg.rotation.z = .5; g.add(pg); g.position.set(0, Y, zc - 12 + (q.lane || 0) * 3.4); G.add(g); return { g, q }; });
  // the Wall + border strip on the street (Bernauer / Moritzplatz area)
  let WALL = null; if (CFG.wall) { WALL = new THREE.Group(); const segM = std({ color: 0xdcd8cc, roughness: .8 }); for (let x = -LX; x < LX; x += 1.2) { const s = box(1.18, 3.6, .25, segM); s.position.set(x + .6, Y + 1.8, zc - 14); WALL.add(s); const cap = cyl(.3, .3, 1.2, segM, 10); cap.rotation.z = Math.PI / 2; cap.position.set(x + .6, Y + 3.7, zc - 14); WALL.add(cap); }
    const strip = box(2 * LX, .05, 10, std({ color: 0xb8ad98, roughness: 1 })); strip.position.set(0, Y + .03, zc - 8); WALL.add(strip); for (let x = -LX + 12; x < LX; x += 40) { const tw = box(2.2, 9, 2.2, mat(0xc8c4b8)); tw.position.set(x, Y + 4.5, zc - 9); WALL.add(tw); const lt = box(2.6, .9, 2.6, std({ color: 0x8a8a7a, emissive: 0xffe8b0, emissiveIntensity: night ? .6 : .05 })); lt.position.set(x, Y + 9.3, zc - 9); WALL.add(lt); }
    for (let x = -LX; x < LX; x += 9) { const lp = box(.12, 6, .12, M2.steel); lp.position.set(x, Y + 3, zc - 6); WALL.add(lp); if (night && x % 27 === 0) { const pl = new THREE.PointLight(0xfff0d0, 14, 18, 1.3); pl.position.set(x, Y + 6, zc - 6); WALL.add(pl); } } G.add(WALL); }
  // escape tunnels drawn in the section face: [{x0, x1, y, h, ev, dur}] growing from x0 toward x1
  const TUNS = (CFG.tuns || []).map(q => { const g = new THREE.Group(); const b = box(1, q.h || .9, .3, std({ color: 0x1c140c, emissive: 0xffc070, emissiveIntensity: .25 })); b.geometry.translate(.5, 0, 0); g.add(b); const lp = new THREE.PointLight(0xffc880, 3, 8); lp.position.set(0, 0, 1); g.add(lp); g.position.set(q.x0, q.y, zc + .2); G.add(g); return { g, b, q, lp }; });
  for (const c of (CFG.cellars || [])) { const r = box(8, 2.6, .3, std({ color: 0x2a2018, emissive: 0x6a4a28, emissiveIntensity: .5 })); add(r, c, Y - 1.6, zc + .15); }
  // trains below
  const TR = (CFG.trains || []).map(o => { const tr = train(o.cars || 4, { lit: o.lit !== false, seed: o.seed || 3 }); G.add(tr); return { tr, o }; });
  spawn(CFG.ppl);
  UPD = () => { applySky(A, 'street', 'street', 0); A.clouds.visible = false; scene.fog.density = .0035; A.hemi.intensity = night ? .95 : 1.3;
    for (const { tr, o } of TR) { const x = o.x0 + o.v * (T - o.t); tr.visible = T >= o.t; placeTrain(tr, x, (o.side || -1) * st.tz); }
    for (const q of EN) { const e = q.e; const ks = e.slabs ? ev(e.slabs, .7) : (e.state === 'slabs' ? 1 : 0); q.slabs.children.forEach((s, i) => { const k = cl(ks * 4 - i); s.visible = k > 0; s.position.y = Y + .15 + (1 - k) * 3; });
      const kb = e.brick ? ev(e.brick, 1.0) : (e.state === 'bricked' || e.state === 'slabs' ? 1 : 0); q.brick.scale.y = Math.max(.01, kb); q.brick.position.y = 1 + 1.4 * kb;
      const ko = e.signoff ? ev(e.signoff, .6) : (e.state === 'slabs' ? 1 : 0); q.sign.position.y = Y + 3.5 + ko * 4; q.ink.position.y = Y + 3.5 + ko * 4; q.sign.visible = q.ink.visible = ko < .98; q.post.visible = ko < .98; }
    for (const v of vents) { const k = ev('rumble'); v.d.forEach((s, i) => { const u = ((T * .6 + i / 16) % 1); s.visible = k > 0; s.position.set(v.x + (i % 4 - 1.5) * .4, Y + .3 + u * 2.4, zc - 2.0 + (i % 3 - 1) * .3); s.material.opacity = .35 * (1 - u) * k; }); }
    for (const { g, q } of trams) { g.position.x = q.x0 + q.v * (T - q.t); }
    for (const { g, b, q, lp } of TUNS) { const k = ev(q.ev, q.dur || 3); b.scale.x = Math.max(.01, Math.abs(q.x1 - q.x0) * k); g.scale.x = q.x1 < q.x0 ? -1 : 1; g.visible = k > 0; lp.position.x = Math.abs(q.x1 - q.x0) * k; }
    if (WALL && CFG.wallAnim) { const k = ev('wall', 1.5); WALL.scale.y = Math.max(.01, k); }
    hidePeople(); animPeople(); };
}
if (CFG.set === 'cut') setCut();
