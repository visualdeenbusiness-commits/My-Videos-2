// ===== stylised 3D Berlin (1 unit = 10 m, x east, z south, origin 13.40E 52.52N) =====
// CFG.ev: [[t, cmd, ...args]]  cmds: wall, sectors, draw <line> [dur], dim <line>, ghost <names...>, lit <names...>, pin <name>, train <line> <from> <to> <dur> [dir], xray, flood
const CG = new THREE.Group(); scene.add(CG);
SKY.citynight = { top: 0x070b14, hor: 0x1a2230, glow: 0x3a3040, sun: [0xb8c8e8, 1.4], hemi: [0xa8b8d8, 0x3a3a40, 1.5], fog: 0x121822, dir: [.35, .75, .3], cloud: 0x1a2028, exp: 1.12, stars: 0, env: .05, water: 0x0e1824 };
const EV = (CFG.ev || []).map(e => e.map((x, i) => (i > 0 && typeof x === 'string' && x !== '' && !isNaN(+x)) ? +x : x)).sort((a, b) => a[0] - b[0]);
const evK = (cmd, arg, d = .8) => { let k = 0; for (const e of EV) if (e[1] === cmd && (arg == null || e[2] === arg)) k = Math.max(k, cl((T - e[0]) / (e[3] || d))); return k; };
const evOn = (cmd, arg) => EV.some(e => e[1] === cmd && (arg == null || e.slice(2).includes(arg)) && T >= e[0]);
const LCOL = { U6: 0x9b6cd8, U8: 0x3a86e8, S: 0x3fbf5a, U2: 0xe0443a, U5: 0x8a6a3a, WAISE: 0xffd23a };
const shapeOf = pts => { const s = new THREE.Shape(); pts.forEach((p, i) => i ? s.lineTo(p[0], -p[1]) : s.moveTo(p[0], -p[1])); return s; };
const flat = (geo, y) => { geo.rotateX(-Math.PI / 2); geo.translate(0, y, 0); return geo; };
// ground: painted map textures (robust, soft edges); overlay = sector tint
const GS = 3200, GPX = 4096; const gX = u => (u / GS + .5) * GPX;
function paintMap(g, tinted) { g.fillStyle = '#16181b'; g.fillRect(0, 0, GPX, GPX); const path = P => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(gX(p[0]), gX(p[1])) : g.moveTo(gX(p[0]), gX(p[1]))); g.closePath(); };
  path(CITY.city); g.fillStyle = tinted ? '#6a3428' : '#46423c'; g.fill(); path(CITY.west); g.fillStyle = tinted ? '#2e4c70' : '#46423c'; g.fill();
  g.beginPath(); CITY.spree.forEach((p, i) => i ? g.lineTo(gX(p[0]), gX(p[1])) : g.moveTo(gX(p[0]), gX(p[1]))); g.strokeStyle = '#2a5a86'; g.lineWidth = 8; g.lineJoin = g.lineCap = 'round'; g.stroke();
  const r = rng(9); for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(0,0,0,${r() * .07})`; g.fillRect(r() * GPX, r() * GPX, 3, 3); } }
const groundA = canvasTex(GPX, GPX, (g) => paintMap(g, false)), groundB = canvasTex(GPX, GPX, (g) => paintMap(g, true));
const gCity = new THREE.Mesh(flat(new THREE.PlaneGeometry(GS, GS), 0), std({ map: groundA, roughness: 1 })); gCity.receiveShadow = true; CG.add(gCity);
const gWest = new THREE.Mesh(flat(new THREE.PlaneGeometry(GS, GS), .3), std({ map: groundB, roughness: 1, transparent: true, opacity: 0, depthWrite: false })); CG.add(gWest);
const outer = new THREE.Mesh(flat(new THREE.PlaneGeometry(30000, 30000), -.5), std({ color: 0x16181b, roughness: 1 })); CG.add(outer);
// inside test for polygons
function inPoly(x, z, P) { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; }
function distSeg(x, z, P) { let m = 1e9; for (let i = 0; i < P.length - 1; i++) { const a = P[i], b = P[i + 1]; const dx = b[0] - a[0], dz = b[1] - a[1]; const t = cl(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)); m = Math.min(m, Math.hypot(x - a[0] - t * dx, z - a[1] - t * dz)); } return m; }
// buildings: blocks on a jittered grid, avoiding river, wall strip and line corridors are allowed (lines are underground)
const BLD = (() => { const r = rng(42); const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, .5, 0);
  const winTex = canvasTex(64, 64, (g, w, h) => { const rr = rng(77); g.fillStyle = '#3a3a40'; g.fillRect(0, 0, w, h); for (let y = 4; y < h; y += 10) for (let x = 3; x < w; x += 8) { const on = rr() < .35; g.fillStyle = on ? '#e8c890' : '#22242a'; g.fillRect(x, y, 4, 5); } }, true);
  const mt = std({ color: 0xb8b4ac, map: winTex, roughness: .85, emissive: 0x3a3020, emissiveMap: winTex, emissiveIntensity: 1.0 });
  const items = []; for (let x = -1100; x < 1100; x += 15) for (let z = -1100; z < 900; z += 15) { if (r() < .18) continue; const px = x + (r() - .5) * 4, pz = z + (r() - .5) * 4; const d = Math.hypot(px, pz);
    if (distSeg(px, pz, CITY.spree) < 16) continue; if (distSeg(px, pz, CITY.west) < 9) continue; if (!inPoly(px, pz, CITY.city)) continue; items.push([px, pz, 8 + r() * 4, 8 + r() * 4, (1.4 + r() * 1.6) * (d < 400 ? 1.1 : .8)]); }
  const im = new THREE.InstancedMesh(geo, mt, items.length); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), s3 = new THREE.Vector3(), p3 = new THREE.Vector3();
  items.forEach((it, i) => { m4.compose(p3.set(it[0], 0, it[1]), q, s3.set(it[2], it[4], it[3])); im.setMatrixAt(i, m4); }); im.castShadow = true; im.receiveShadow = true; CG.add(im); return im; })();
// the Wall: segments along the West ring (inner-city part and outer ring)
const WALL = (() => { const P = CITY.west; const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, .5, 0); const im = new THREE.InstancedMesh(geo, std({ color: 0xf4f0e6, roughness: .6, emissive: 0xb8b4aa, emissiveIntensity: .9 }), P.length);
  const strip = new THREE.InstancedMesh(geo, std({ color: 0xb8b2a2, roughness: 1, emissive: 0x3a3830 }), P.length); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; const dx = b[0] - a[0], dz = b[1] - a[1]; const L = Math.hypot(dx, dz); q.setFromEuler(e.set(0, -Math.atan2(dz, dx), 0));
    m4.compose(new THREE.Vector3((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), q, new THREE.Vector3(L + .3, 2.2, 1.4)); im.setMatrixAt(i, m4); m4.compose(new THREE.Vector3((a[0] + b[0]) / 2, .06, (a[1] + b[1]) / 2), q, new THREE.Vector3(L + .3, .1, 9)); strip.setMatrixAt(i, m4); }
  CG.add(strip, im); return { im, strip }; })();
// U-Bahn / S-Bahn lines as glowing tubes slightly above the ground (map style), stations as pucks
const LINES = {}; const STN = {};
for (const [k, st] of Object.entries(CITY.lines)) { const pts = st.map(s => new THREE.Vector3(s.p[0], 1.2, s.p[1])); const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal', .3);
  const geo = new THREE.TubeGeometry(curve, Math.max(60, pts.length * 30), k === 'WAISE' ? 1.6 : 2.6, 8, false); const m = std({ color: LCOL[k], emissive: LCOL[k], emissiveIntensity: .75, roughness: .4 });
  const mesh = new THREE.Mesh(geo, m); mesh.visible = false; CG.add(mesh); LINES[k] = { mesh, m, curve, total: geo.index.count };
  for (const s of st) { if (STN[s.n]) continue; const g = new THREE.Group(); const disc = new THREE.Mesh(new THREE.CylinderGeometry(5.5, 5.5, 2.4, 24), std({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: .9, roughness: .4 }));
    const ring = new THREE.Mesh(new THREE.TorusGeometry(8.5, .9, 6, 32), std({ color: 0xff2a1a, emissive: 0xff2010, emissiveIntensity: 2 })); ring.rotation.x = Math.PI / 2; ring.position.y = 1.4; ring.visible = false;
    const pulse = new THREE.Mesh(new THREE.TorusGeometry(8, .6, 6, 32), std({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 2, transparent: true })); pulse.rotation.x = Math.PI / 2; pulse.position.y = 1.4; pulse.visible = false;
    g.add(disc, ring, pulse); g.position.set(s.p[0], 1.2, s.p[1]); g.visible = false; CG.add(g); STN[s.n] = { g, disc, ring, pulse, line: k }; } }
const TRAINS = []; for (let i = 0; i < 3; i++) { const t = new THREE.Mesh(new THREE.CapsuleGeometry(2.6, 9, 4, 10), std({ color: 0xfff2c8, emissive: 0xffe0a0, emissiveIntensity: 2.2 })); t.rotation.z = Math.PI / 2; const h = new THREE.Group(); h.add(t); h.visible = false; CG.add(h); TRAINS.push(h); }
const cityLight = new THREE.DirectionalLight(0xd8e2ff, 2.2); cityLight.position.set(-300, 600, 400); CG.add(cityLight);
function updCity() { applySky(A, 'citynight', 'citynight', 0); A.clouds.visible = false; scene.fog.density = .00042;
  const ks = evK('sectors'); const kw = evK('wall', null, 1.6) * (1 - evK('wallfall', null, 2.5)); const kx = evK('xray');
  gWest.material.opacity = ks; gWest.visible = ks > 0;
  WALL.im.visible = kw > 0; WALL.im.scale.y = 1; WALL.im.material.opacity = 1; for (const m of [WALL.im]) m.scale.set(1, Math.max(.001, kw), 1); WALL.strip.visible = kw > 0;
  BLD.material.transparent = kx > 0; BLD.material.opacity = 1 - kx * .82; BLD.material.depthWrite = kx < .5;
  for (const [k, L] of Object.entries(LINES)) { const kd = evK('draw', k, 1.5); const on = kd > 0; L.mesh.visible = on; L.mesh.geometry.setDrawRange(0, Math.floor(L.total * kd / 3) * 3); const dim = evK('dim', k); L.m.emissiveIntensity = .75 * (1 - dim * .8); L.m.opacity = 1; }
  for (const [n, s] of Object.entries(STN)) { const L = LINES[s.line]; const kd = evK('draw', s.line, 1.5); s.g.visible = kd > .05; let gh = 0, li = 0; for (const e of EV) { if (T < e[0]) continue; if (e[1] === 'ghost' && e.slice(2).includes(n)) { gh = cl((T - e[0]) / .6); li = 0; } if (e[1] === 'lit' && e.slice(2).includes(n)) { li = cl((T - e[0]) / .6); gh = gh * (1 - li); } }
    s.disc.material.emissiveIntensity = .9 * (1 - gh) + li * .6; s.disc.material.color.setRGB(1 - gh * .75, 1 - gh * .75, 1 - gh * .72); s.ring.visible = gh > .02; s.ring.scale.setScalar(.6 + .4 * gh);
    const kp = (() => { let v = 0; for (const e of EV) if (e[1] === 'pin' && e[2] === n && T >= e[0]) v = (T - e[0]); return v; })(); s.pulse.visible = kp > 0 && kp < 2.4; if (s.pulse.visible) { const u = (kp % 1.2) / 1.2; s.pulse.scale.setScalar(1 + u * 1.8); s.pulse.material.opacity = 1 - u; } }
  let ti = 0; for (const h of TRAINS) h.visible = false; for (const e of EV) { if (e[1] !== 'train' || T < e[0]) continue; const L = LINES[e[2]]; const dur = e[5] || 6; const u = cl((T - e[0]) / dur); if (u >= 1 && !e[7]) continue; const f = lerp(e[3], e[4], sm(u)); const h = TRAINS[ti++ % TRAINS.length];
    const p = L.curve.getPointAt(cl(f)), tg = L.curve.getTangentAt(cl(f)); h.visible = true; h.position.copy(p); h.position.y = 3; h.rotation.y = -Math.atan2(tg.z, tg.x); }
}
const stnPos = n => STN[n].g.position;
