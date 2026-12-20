// ===== Dust Bowl documentary helpers (16:9, dissolves, Cinzel labels) =====
const OFF = CFG.off == null ? 0.25 : CFG.off;
let FONT_OK = false; const labelQ = [];
window.READY = (async () => { const f = new FontFace('Cinzel', 'url(data:font/ttf;base64,' + window.CINZEL + ')', { weight: '400 900' }); await f.load(); document.fonts.add(f); FONT_OK = true; labelQ.forEach(fn => fn()); })();
function label(text, h = 10, col = '#ffffff') { const c = document.createElement('canvas'), g = c.getContext('2d'); const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, depthTest: false, fog: false })); sp.renderOrder = 30;
  const draw = () => { g.font = '700 120px Cinzel'; const tw = g.measureText(text).width + text.length * 10; const w = Math.ceil(tw) + 90; c.width = w; c.height = 190; g.font = '700 120px Cinzel'; g.letterSpacing = '10px'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 22; g.shadowOffsetY = 5; g.fillStyle = col; g.fillText(text, w / 2, 98); tex.needsUpdate = true; sp.scale.set(h * w / 190, h, 1); };
  if (FONT_OK) draw(); else labelQ.push(draw); return sp; }
const labFade = (sp, k) => { sp.visible = k > .01; sp.material.opacity = k; };

// ---------- shadows centred where the camera is working ----------
function shadowAt(Wd, c, half, dist = 400) { const d = Wd.skyM.uniforms.sd.value; Wd.sun.target.position.copy(c); Wd.sun.position.copy(c).addScaledVector(d, dist); Wd.sun.target.updateMatrixWorld();
  const sc = Wd.sun.shadow.camera; if (sc.right !== half || sc.userData.dist !== dist) { sc.left = -half; sc.right = half; sc.top = half; sc.bottom = -half; sc.near = 1; sc.far = dist * 2 + half; sc.userData.dist = dist; sc.updateProjectionMatrix(); } }
SKY.storm = { top: 0x1e140c, hor: 0x4a3220, glow: 0x6a4a2a, sun: [0xb08a60, .5], hemi: [0x7a5e44, 0x2a2018, .55], fog: 0x3a2818, dir: [.4, .5, .6], cloud: 0x3a2a1c, exp: 1.0, stars: 0, env: .1, water: 0x2a2a20 };
SKY.hot = { top: 0x2f6cc0, hor: 0xe8dcc0, glow: 0xfff0c0, sun: [0xfff0d0, 3.4], hemi: [0xd8e4ff, 0x8a7450, 1.0], fog: 0xe2d6bc, dir: [.45, .7, .4], cloud: 0xffffff, exp: 1.02, stars: 0, env: .5, water: 0x2f7f86 };
SKY.haze = { top: 0x5a6e88, hor: 0xc8b090, glow: 0xffd9a0, sun: [0xffd8a8, 2.2], hemi: [0xc8c0b0, 0x6a5a44, 1.0], fog: 0xbca688, dir: [.5, .45, .5], cloud: 0xd8c8b0, exp: 1.0, stars: 0, env: .3, water: 0x4a6a6a };
SKY.rain = { top: 0x4a5664, hor: 0x9aa4ac, glow: 0xc8ccd0, sun: [0xd0d8e0, 1.3], hemi: [0xb8c4d0, 0x4a4a40, 1.15], fog: 0x8a949c, dir: [.3, .7, .4], cloud: 0x8a929a, exp: 1.05, stars: 0, env: .3, water: 0x3a5a60 };

// ---------- shots with dissolves ----------
// shot = [line, fracFrom, fracTo, camFrom, camTo, lookFrom, lookTo, fov, near]
let SH = [], LOVR = null; const XD = 0; const FD = 1.15;
const _lineAt = () => { let k = 0; for (let i = 0; i < TL.length; i++) if (T >= ls(i)) k = i; return k; };
const LN = () => (LOVR == null ? _lineAt() : LOVR);
const shotAt = () => { const L = LN(); let s = null; for (const x of SH) if (x[0] === L && P(L) >= x[1]) s = x; if (!s) for (const x of SH) if (x[0] <= L) s = x; return s || SH[0]; };
const shotStart = s => ls(s[0]) + s[1] * (le(s[0]) - ls(s[0]));
const shotEnd = s => ls(s[0]) + s[2] * (le(s[0]) - ls(s[0]));
function poseOf(s, k) { const q = (a, b) => lerp(a, b, k); return { p: [q(s[3][0], s[4][0]), q(s[3][1], s[4][1]), q(s[3][2], s[4][2])], l: [q(s[5][0], s[6][0]), q(s[5][1], s[6][1]), q(s[5][2], s[6][2])], f: s[7], n: s[8] || CFG.near || .1 }; }
function camShot(s) { const k = sm(P(s[0], s[1], s[2]) * .94 + .03); let o = poseOf(s, k);
  const i = SH.indexOf(s); const st = shotStart(s); const fd = Math.min(FD, Math.max(.5, (shotEnd(s) - st) * .45));
  if (i > 0 && T - st < fd && !s[9]) { const a = poseOf(SH[i - 1], sm(.97)); const u = sm((T - st) / fd); const e = u * u * (3 - 2 * u);
    const L3 = (x, y) => x.map((v, j) => lerp(v, y[j], e)); const arc = Math.sin(Math.PI * e) * Math.min(60, Math.hypot(...a.p.map((v, j) => v - o.p[j])) * .18);
    o = { p: L3(a.p, o.p), l: L3(a.l, o.l), f: lerp(a.f, o.f, e), n: Math.min(a.n, o.n) }; o.p[1] += arc; }
  camera.position.set(...o.p); camera.up.set(0, 1, 0); camera.lookAt(...o.l);
  camera.fov = o.f; camera.near = o.n; camera.far = 9000; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); }
const outC = document.getElementById('out'), og = outC.getContext('2d');
let SCENE_FN = () => scene; // returns the THREE.Scene to draw for the current state
function drawState(s) { camShot(s); update(s); renderer.render(SCENE_FN(), camera); }
window.frame = function (t, q) { const tt = Math.max(0, t - OFF); T = tt; LOVR = null; const cur = shotAt(); const st = shotStart(cur); let prev = null;
  if (tt - st < XD && st > .01) { T = st - .001; LOVR = null; const ps = shotAt(); if (ps !== cur) { prev = ps; } T = tt; }
  if (prev) { LOVR = prev[0]; T = tt; drawState(prev); og.globalAlpha = 1; og.drawImage(renderer.domElement, 0, 0); LOVR = null; T = tt; drawState(cur); og.globalAlpha = sm((tt - st) / XD); og.drawImage(renderer.domElement, 0, 0); og.globalAlpha = 1; }
  else { drawState(cur); og.globalAlpha = 1; og.drawImage(renderer.domElement, 0, 0); }
  return outC.toDataURL('image/jpeg', q || .92); };

// ---------- ground ----------
function plains(sc, size, seg, hf, cf, rep = 120) { const g = new THREE.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2); const p = g.attributes.position, col = new Float32Array(p.count * 3), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = hf(x, z); p.setY(i, y); cf(x, z, y, c); col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); const t = groundTex.clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.needsUpdate = true;
  const m = sh(new THREE.Mesh(g, std({ vertexColors: true, map: t })), false, true); sc.add(m); return m; }
const nz2 = (x, z) => Math.sin(x * .013 + z * .007) * .6 + Math.sin(x * .031 - z * .023 + 1.3) * .3 + Math.sin(x * .071 + z * .057 + 2.1) * .12;

// ---------- grass (instanced blades with wind) ----------
const GRASS_U = { uT: { value: 0 } };
function grass(sc, n, area, hf, opts = {}) { const geo = new THREE.ConeGeometry(.035, 1, 3, 1); geo.translate(0, .5, 0);
  const mat = std({ color: 0xffffff, roughness: .85 }); mat.onBeforeCompile = s => { s.uniforms.uT = GRASS_U.uT; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vec4 ip = instanceMatrix[3]; transformed.x += sin(uT*2.1 + ip.x*.35 + ip.z*.21)*.22*position.y*position.y; transformed.z += cos(uT*1.7 + ip.x*.19)*.1*position.y;'); };
  const im = new THREE.InstancedMesh(geo, mat, n); im.receiveShadow = true; im.castShadow = !!opts.cast; const d = new THREE.Object3D(), r = rng(opts.seed || 5); const pos = [];
  for (let i = 0; i < n; i++) { const [x, z] = area(r); const y = hf(x, z); const hh = (opts.h || .35) * (.55 + r() * .9); d.position.set(x, y - .02, z); d.rotation.set((r() - .5) * .5, r() * 6.3, (r() - .5) * .5); d.scale.set(1 + r(), hh, 1 + r()); d.updateMatrix(); im.setMatrixAt(i, d.matrix); pos.push([r(), hh]); }
  im.userData.v = pos; sc.add(im); return im; }
const _gc = new THREE.Color(), _gA = new THREE.Color(), _gB = new THREE.Color();
function tintGrass(im, a, b, k, spread = .35) { const v = im.userData.v; for (let i = 0; i < v.length; i++) { const kk = cl(k * (1 + spread) - v[i][0] * spread); _gA.set(a[i % a.length]); _gB.set(b[i % b.length]); _gc.copy(_gA).lerp(_gB, kk).multiplyScalar(.82 + v[i][0] * .36); im.setColorAt(i, _gc); } im.instanceColor.needsUpdate = true; }

// ---------- people ----------
Object.assign(M, { overall: std({ color: 0x4f6488 }), shirtW: std({ color: 0xe4dccb }), shirtP: std({ color: 0x9a6a5a }), dressB: std({ color: 0x6a7fa0 }), dressF: std({ color: 0xa8645a }), apron: std({ color: 0xe8e2d2 }), straw: std({ color: 0xc8a86a }), felt: std({ color: 0x4a3a2c }), khaki: std({ color: 0x8a7a5a }), grey: std({ color: 0x6a6a66 }), hairG: std({ color: 0xb8b4ac }), hairB: std({ color: 0x5a3a22 }) });
function folk(kind = 'man', o = {}) { const p = person2({ coat: o.coat || (kind === 'woman' ? M.shirtW : M.shirtP), legs: o.legs || M.overall, s: o.s || (kind === 'child' ? .44 : .68) });
  if (kind === 'woman' || o.dress) { const dr = sh(new THREE.Mesh(new THREE.CylinderGeometry(.3, .5, 1.15, 14), o.dressM || M.dressB)); dr.position.y = .78; p.add(dr); if (o.apron !== false) { const ap = sh(new THREE.Mesh(new THREE.CylinderGeometry(.31, .47, .9, 14, 1, true, -.9, 1.8), M.apron)); ap.position.y = .72; ap.scale.set(1.03, 1, 1.03); p.add(ap); }
    const bun = sh(new THREE.Mesh(new THREE.SphereGeometry(.13, 10, 8), o.hairM || M.hairB)); bun.position.set(0, 2.2, -.24); p.add(bun); p.children.forEach(c => { if (c.material === M.hair) c.material = o.hairM || M.hairB; }); }
  if (o.hat === 'brim' || (kind === 'man' && o.hat !== 'none' && o.hat !== 'cap')) { const hm = o.hatM || M.straw; const br = cyl(.44, .44, .04, hm, 18); br.position.y = 2.3; const cr = cyl(.25, .28, .26, hm, 14); cr.position.y = 2.43; const band = cyl(.285, .285, .06, M.dark, 14); band.position.y = 2.34; p.add(br, cr, band); }
  if (o.grey) p.children.forEach(c => { if (c.material === M.hair) c.material = M.hairG; });
  return p; }
const posePerson = (p, x, y, z, ry = 0, s) => { p.visible = true; p.position.set(x, y, z); p.rotation.set(0, ry, 0); if (s) p.scale.setScalar(s); };
const walkCycle = (p, sp = 9, ph = 0, amp = .7) => { const s = Math.sin(T * sp + ph); armsUp(p, s * amp, -s * amp); p.position.y += Math.abs(s) * .05; };

// ---------- buildings ----------
const woodTint = c => std({ map: woodTex, color: c });
function falseFront(w, h, d, col, trim = 0xe8e0cc) { const g = new THREE.Group(); const wm = woodTint(col); const b = box(w, h, d, wm); b.position.y = h / 2; g.add(b);
  const ff = box(w + .2, h + 1.6, .25, wm); ff.position.set(0, (h + 1.6) / 2, d / 2 + .1); g.add(ff); const cap = box(w + .5, .25, .45, std({ color: trim })); cap.position.set(0, h + 1.65, d / 2 + .1); g.add(cap);
  const sign = box(w * .7, .8, .08, std({ color: trim })); sign.position.set(0, h + .55, d / 2 + .27); g.add(sign); const sign2 = box(w * .6, .5, .09, std({ color: 0x5a3a2a })); sign2.position.set(0, h + .55, d / 2 + .3); g.add(sign2);
  const aw = box(w + .2, .12, 2.2, woodTint(0x8a7a6a)); aw.position.set(0, h * .62, d / 2 + 1.2); aw.rotation.x = .12; g.add(aw); for (const sx of [-1, 1]) { const po = cyl(.07, .07, h * .62, M.wood, 6); po.position.set(sx * (w / 2 - .1), h * .31, d / 2 + 2.2); g.add(po); }
  const dr = box(1.0, 2.1, .1, M.dark); dr.position.set(0, 1.05, d / 2 + .25); g.add(dr); for (const sx of [-1, 1]) { const wi = box(1.3, 1.4, .08, std({ color: 0x20262c, roughness: .2, metalness: .3 })); wi.position.set(sx * w * .28, 1.6, d / 2 + .25); g.add(wi); const fr = box(1.45, 1.55, .06, std({ color: trim })); fr.position.set(sx * w * .28, 1.6, d / 2 + .22); g.add(fr); }
  const walk = box(w + .2, .15, 2.4, woodTint(0x9a8a72)); walk.position.set(0, .07, d / 2 + 1.3); g.add(walk); return g; }
function farmhouse(col = 0xd8d0c0) { const g = new THREE.Group(); const wm = woodTint(col); const b = box(7, 3.2, 5.5, wm); b.position.y = 1.6; g.add(b);
  const s = new THREE.Shape(); s.moveTo(-3.9, 0); s.lineTo(3.9, 0); s.lineTo(0, 2.3); s.closePath(); const rg = new THREE.ExtrudeGeometry(s, { depth: 6.3, bevelEnabled: false }); rg.translate(0, 0, -3.15); const r = sh(new THREE.Mesh(rg, M.roof)); r.position.y = 3.2; g.add(r);
  const ch = box(.6, 1.6, .6, M.brick); ch.position.set(2, 4.7, 0); g.add(ch); const pr = box(7.2, .15, 2, woodTint(0x8a7a6a)); pr.position.set(0, 2.5, 3.8); g.add(pr); for (const x of [-3.3, 0, 3.3]) { const po = cyl(.07, .07, 2.5, M.white, 6); po.position.set(x, 1.25, 4.6); g.add(po); }
  const dr = box(1, 2.1, .1, woodTint(0x6a4a30)); dr.position.set(-.8, 1.05, 2.78); g.add(dr); for (const x of [1.6, -2.6]) { const wi = box(1, 1.2, .08, std({ color: 0x20262c, roughness: .2 })); wi.position.set(x, 1.7, 2.78); g.add(wi); } return g; }
function windmill() { const g = new THREE.Group(); const H = 11; for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const lg = beam3(V(x * 1.3, 0, z * 1.3), V(x * .25, H, z * .25), .09, M.iron); g.add(lg); }
  for (let k = 1; k < 5; k++) { const y = k * H / 5, w = lerp(1.3, .25, y / H); for (const [a, b] of [[[-w, -w], [w, -w]], [[w, -w], [w, w]], [[w, w], [-w, w]], [[-w, w], [-w, -w]]]) g.add(beam3(V(a[0], y, a[1]), V(b[0], y, b[1]), .05, M.iron)); }
  const head = new THREE.Group(); head.position.y = H + .3; g.add(head); const hub = cyl(.25, .25, .5, M.iron, 10); hub.rotation.x = Math.PI / 2; hub.position.z = .5; head.add(hub);
  const fan = new THREE.Group(); fan.position.z = .75; head.add(fan); const bl = std({ color: 0xd8d4cc, metalness: .3, roughness: .5 }); for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2; const b = box(.32, 1.9, .03, bl); b.position.set(Math.cos(a) * 1.3, Math.sin(a) * 1.3, 0); b.rotation.z = a - Math.PI / 2; b.rotation.y = .35; fan.add(b); }
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.2, .04, 6, 40), M.iron); fan.add(ring); const tail = box(.05, 1.3, 2.4, bl); tail.position.set(0, .2, -1.8); head.add(tail); const tb = beam3(V(0, 0, 0), V(0, 0, -1.6), .06, M.iron); head.add(tb);
  g.userData.fan = fan; return g; }
function beam3(p1, p2, th, mat) { const d = new THREE.Vector3().subVectors(p2, p1), L = d.length(); const m = box(th, L, th, mat); m.position.copy(p1).add(p2).multiplyScalar(.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return m; }

// ---------- old car (1920s jalopy) ----------
const tireM = std({ color: 0x1a1a1a, roughness: .9 }), spokeM = std({ color: 0x5a4030 }), glassM = new THREE.MeshStandardMaterial({ color: 0x8aa0b0, roughness: .1, metalness: .2, transparent: true, opacity: .35 });
function wheel(r = .42) { const g = new THREE.Group(); const t = sh(new THREE.Mesh(new THREE.TorusGeometry(r - .06, .07, 8, 24), tireM)); g.add(t); for (let i = 0; i < 10; i++) { const s = box(.035, r * 1.7, .04, spokeM); s.rotation.z = i / 10 * Math.PI; g.add(s); } const hb = cyl(.08, .08, .14, M.iron, 10); hb.rotation.x = Math.PI / 2; g.add(hb); return g; }
function jalopy(col = 0x262a2e) { const g = new THREE.Group(); const pm = std({ color: col, roughness: .45, metalness: .35 }), dk = M.dark;
  const ch = box(3.7, .18, 1.25, dk); ch.position.y = .58; g.add(ch); const hood = box(1.15, .62, 1.0, pm); hood.position.set(1.35, 1.0, 0); g.add(hood);
  const rad = box(.12, .78, .98, std({ color: 0x3a3a38, metalness: .6, roughness: .35 })); rad.position.set(1.98, 1.04, 0); g.add(rad); const cowl = box(.25, .75, 1.3, pm); cowl.position.set(.7, 1.12, 0); g.add(cowl);
  const body = box(2.1, .78, 1.42, pm); body.position.set(-.45, 1.06, 0); g.add(body); const roofM = std({ color: 0x1c1c1c, roughness: .8 }); const roof = box(2.4, .07, 1.5, roofM); roof.position.set(-.35, 2.18, 0); g.add(roof);
  for (const [x, z] of [[.72, .68], [.72, -.68], [-1.45, .68], [-1.45, -.68], [-.4, .68], [-.4, -.68]]) { const po = box(.05, .74, .05, dk); po.position.set(x, 1.82, z); g.add(po); }
  const ws = new THREE.Mesh(new THREE.PlaneGeometry(1.3, .6), glassM); ws.rotation.y = Math.PI / 2; ws.position.set(.74, 1.78, 0); g.add(ws);
  const seat = box(.7, .4, 1.3, std({ color: 0x3a2a1e })); seat.position.set(-.15, 1.35, 0); g.add(seat); const seat2 = seat.clone(); seat2.position.x = -1.1; g.add(seat2);
  const fM = std({ color: 0x141414, roughness: .5, metalness: .3 }); g.userData.wheels = [];
  for (const [x, z] of [[1.3, .78], [1.3, -.78], [-1.15, .78], [-1.15, -.78]]) { const w = wheel(); w.position.set(x, .42, z); g.add(w); g.userData.wheels.push(w);
    const fg = new THREE.CylinderGeometry(.52, .52, .3, 14, 1, true, -Math.PI / 2, Math.PI); const f = sh(new THREE.Mesh(fg, fM)); f.rotation.x = Math.PI / 2; f.position.set(x, .45, z + Math.sign(z) * .02); g.add(f); }
  for (const z of [.8, -.8]) { const rb = box(1.25, .05, .3, fM); rb.position.set(.07, .55, z); g.add(rb); }
  for (const z of [.4, -.4]) { const hl = cyl(.13, .13, .14, std({ color: 0x2a2a2a, metalness: .7, roughness: .3 }), 12); hl.rotation.z = Math.PI / 2; hl.position.set(2.05, 1.32, z); g.add(hl); const ln = new THREE.Mesh(new THREE.CircleGeometry(.11, 12), new THREE.MeshStandardMaterial({ color: 0xfff4d0, emissive: 0x302820 })); ln.rotation.y = Math.PI / 2; ln.position.set(2.125, 1.32, z); g.add(ln); }
  const sp = wheel(); sp.position.set(-1.95, 1.05, 0); sp.rotation.y = Math.PI / 2; g.add(sp); return g; }
const spinWheels = (car, dist) => car.userData.wheels.forEach(w => w.rotation.z = -dist / .42);

// ---------- household load ----------
const stripeTex = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#e8e0cc'; g.fillRect(0, 0, w, h); g.fillStyle = '#7a8aa8'; for (let x = 0; x < w; x += 16) g.fillRect(x, 0, 5, h); g.fillStyle = 'rgba(120,90,50,.15)'; g.fillRect(0, 0, w, h); }, true);
function loadItem(k) { const g = new THREE.Group();
  if (k === 'mattress') { const m = box(1.9, .24, 1.25, std({ map: stripeTex })); g.add(m); }
  if (k === 'springs') { const fr = std({ color: 0x4a4a48, metalness: .6, roughness: .5 }); for (const z of [-.6, .6]) { const b = box(1.9, .05, .05, fr); b.position.z = z; g.add(b); } for (const x of [-.95, .95]) { const b = box(.05, .05, 1.25, fr); b.position.x = x; g.add(b); } for (let i = 0; i < 9; i++) for (let j = 0; j < 5; j++) { const c = new THREE.Mesh(new THREE.TorusGeometry(.07, .012, 4, 8), fr); c.rotation.x = Math.PI / 2; c.position.set(-.8 + i * .2, 0, -.48 + j * .24); g.add(c); } }
  if (k === 'chair') { const wm = woodTint(0x8a6a48); const s = box(.45, .05, .45, wm); s.position.y = .45; g.add(s); for (const [x, z] of [[-.2, -.2], [.2, -.2], [-.2, .2], [.2, .2]]) { const l = box(.04, .45, .04, wm); l.position.set(x, .22, z); g.add(l); } const bk = box(.45, .5, .04, wm); bk.position.set(0, .72, -.2); g.add(bk); }
  if (k === 'table') { const wm = woodTint(0x9a7a58); const t = box(1.2, .06, .8, wm); g.add(t); for (const [x, z] of [[-.55, -.35], [.55, -.35], [-.55, .35], [.55, .35]]) { const l = box(.06, .7, .06, wm); l.position.set(x, .38, z); g.add(l); } }
  if (k === 'tub') { const tm = std({ color: 0x9aa0a4, metalness: .7, roughness: .35, side: THREE.DoubleSide }); const t = sh(new THREE.Mesh(new THREE.CylinderGeometry(.42, .34, .38, 18, 1, true), tm)); t.position.y = .19; g.add(t); const bt = cyl(.34, .34, .02, tm, 18); g.add(bt); const rim = new THREE.Mesh(new THREE.TorusGeometry(.42, .02, 4, 18), tm); rim.rotation.x = Math.PI / 2; rim.position.y = .38; g.add(rim); }
  if (k === 'coop') { const wm = woodTint(0xa08060); for (const [x, z] of [[-.4, -.3], [.4, -.3], [-.4, .3], [.4, .3]]) { const l = box(.05, .55, .05, wm); l.position.set(x, .27, z); g.add(l); } const tp = box(.9, .05, .7, wm); tp.position.y = .55; g.add(tp); const bt = box(.9, .05, .7, wm); g.add(bt);
    const wire = new THREE.MeshStandardMaterial({ color: 0x8a8a88, metalness: .6, roughness: .5, wireframe: true }); const wb = new THREE.Mesh(new THREE.BoxGeometry(.86, .5, .66, 8, 5, 6), wire); wb.position.y = .28; g.add(wb); const hen = sh(new THREE.Mesh(new THREE.SphereGeometry(.13, 8, 6), std({ color: 0xc87a3a }))); hen.position.set(.1, .16, 0); hen.scale.set(1.3, 1, 1); g.add(hen); }
  if (k === 'barrel') { const wm = woodTint(0x8a6a44); const b = sh(new THREE.Mesh(new THREE.CylinderGeometry(.3, .3, .8, 14), wm)); b.scale.set(1, 1, 1); b.position.y = .4; g.add(b); for (const y of [.12, .4, .68]) { const r = new THREE.Mesh(new THREE.TorusGeometry(.305, .02, 4, 18), M.iron); r.rotation.x = Math.PI / 2; r.position.y = y; g.add(r); } }
  if (k === 'trunk') { const t = box(.9, .5, .5, woodTint(0x6a4a32)); t.position.y = .25; g.add(t); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; }
const popIn = (o, k, s = 1) => { o.visible = k > .001; o.scale.setScalar(Math.max(.001, back(k)) * s); };

// ---------- dust ----------
function dustWall(sc, n, seed = 3) { const r = rng(seed); const a = []; for (let i = 0; i < n; i++) { const dark = r(); const s = sprite(new THREE.Color().setHSL(.07, .35 + r() * .15, .08 + dark * .16), false); s.material.depthWrite = false; s.userData = { x: (r() - .5) * 2, y: Math.pow(r(), .8), d: r(), sz: .6 + r() * .7, ph: r() * 6.3, lit: r() }; sc.add(s); a.push(s); } return a; }
// front: z position of the leading edge; height H; width Wd; depth Dp; rolling time t
function placeWall(a, cx, fz, H, Wd, Dp, t, op = 1, dir = 1) { a.forEach(s => { const u = s.userData; const y = u.y * H; const roll = Math.sin(t * .8 + u.ph) * .06;
  s.position.set(cx + u.x * Wd / 2, y * (1 + roll) + 20, fz - dir * u.d * Dp + Math.cos(t * .6 + u.ph) * 15); const base = (H * .35 + 120) * u.sz * (1 + .3 * (1 - u.y)); s.scale.setScalar(base);
  s.material.rotation = u.ph + t * .05 * (u.lit - .5); s.material.opacity = op * (.75 + .25 * u.lit); s.visible = op > .01 && H > 1; }); }
const dustM = mkPuffs; // alias
// solid rolling dust wall (shader sheet) — front edge at z = fz, faces +z
const NZ_GLSL = `float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);} float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*vn(p);p=p*2.03+vec2(1.7,9.2);a*=.5;}return v;}`;
function wallSheet(sc, Wd = 9000, col = [.20, .13, .08]) { const u = { uT: { value: 0 }, uH: { value: 1000 }, uC: { value: new THREE.Vector3(...col) }, uRim: { value: 1 }, uSun: { value: new THREE.Vector3(1, .8, .55) } };
  const g = new THREE.PlaneGeometry(Wd, 1, 260, 80); g.translate(0, .5, 0);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false,
    vertexShader: `uniform float uT,uH; varying vec2 vP; varying float vY; ${NZ_GLSL}
      void main(){ vec3 p=position; vY=p.y; float x=p.x; float lump=fbm(vec2(x*.0022,p.y*2.2-uT*.15)); p.y*=uH*(.86+.28*fbm(vec2(x*.0016+uT*.02,1.3))); p.z+= (lump-.5)*uH*.32 - pow(vY,1.5)*uH*.18 + sin(x*.003+uT*.4)*uH*.03; vP=vec2(x,p.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
    fragmentShader: `uniform float uT,uH,uRim; uniform vec3 uC,uSun; varying vec2 vP; varying float vY; ${NZ_GLSL}
      void main(){ vec2 q=vP/uH; float n=fbm(vec2(q.x*2.4,q.y*2.6-uT*.09)); float n2=fbm(vec2(q.x*7.,q.y*7.-uT*.25));
        float bil=smoothstep(.25,.85,n*.7+n2*.45); vec3 c=uC*(.45+.9*bil); c+=uSun*.10*uRim*smoothstep(.62,1.,vY)*bil; c*=.65+.35*smoothstep(0.,.25,vY);
        float edge=vY+ (n-.5)*.35; float a=1.-smoothstep(.78,.98,edge); a*=smoothstep(0.,.02,vY);
        gl_FragColor=vec4(c,a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` }));
  m.frustumCulled = false; m.renderOrder = 2; sc.add(m); m.userData.u = u; return m; }
function setSheet(m, cx, fz, H, t, a = 1) { m.visible = H > 2 && a > .01; m.position.set(cx, 0, fz); const u = m.userData.u; u.uT.value = t; u.uH.value = H; }
