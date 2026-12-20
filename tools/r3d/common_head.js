// Fort McHenry build short. Everything is a pure function of time t (seconds).
const W = CFG.w, H = CFG.h, TL = CFG.lines, CAPS = CFG.caps;
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
const back = x => { x = cl(x); const c = 1.70158; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
let T = 0;
const ls = i => TL[i][0], le = i => (i + 1 < TL.length ? TL[i + 1][0] : TL[i][1] + 3.2);
const P = (i, a = 0, b = 1) => cl(((T - ls(i)) / (le(i) - ls(i)) - a) / (b - a));
const lineAt = () => { let k = 0; for (let i = 0; i < TL.length; i++) if (T >= ls(i)) k = i; return k; };
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- textures ----------
function canvasTex(w, h, fn, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; } t.anisotropy = 4; return t; }
const brickTex = canvasTex(256, 256, (g, w, h) => { const r = rng(7); g.fillStyle = '#b9a892'; g.fillRect(0, 0, w, h); const bh = 16, bw = 42; for (let y = 0; y < h / bh; y++) for (let x = -1; x < w / bw + 1; x++) { const v = r(); const R = 138 + v * 40, G = 62 + v * 26, B = 48 + v * 20; g.fillStyle = `rgb(${R | 0},${G | 0},${B | 0})`; g.fillRect(x * bw + (y % 2) * bw / 2 + 1.5, y * bh + 1.5, bw - 3, bh - 3); } for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(0,0,0,${r() * .08})`; g.fillRect(r() * w, r() * h, 3, 2); } }, true);
function noiseTex(base, amp, seed, dots) { return canvasTex(256, 256, (g, w, h) => { const r = rng(seed); g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < dots; i++) { const v = r(); g.fillStyle = v > .5 ? `rgba(255,255,255,${(v - .5) * amp})` : `rgba(0,0,0,${(.5 - v) * amp})`; const s = 1 + r() * 4; g.fillRect(r() * w, r() * h, s, s * (0.5 + r())); } }, true); }
const groundTex = noiseTex('#e2e2e2', .5, 3, 9000); groundTex.repeat.set(60, 60);
const earthTex = noiseTex('#7a5a3c', .45, 5, 7000);
const woodTex = canvasTex(64, 64, (g, w, h) => { const r = rng(9); g.fillStyle = '#6b4a2e'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(0,0,0,${r() * .25})`; g.fillRect(0, r() * h, w, 1 + r() * 2); } for (let x = 0; x < w; x += 16) { g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(x, 0, 1.5, h); } }, true);
const roofTex = canvasTex(64, 64, (g, w, h) => { const r = rng(4); g.fillStyle = '#7b8089'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 8) for (let x = 0; x < w; x += 10) { g.fillStyle = `rgba(${r() * 50 | 0},${r() * 50 | 0},${r() * 60 | 0},.5)`; g.fillRect(x + (y / 8 % 2) * 5, y, 9, 7); } }, true); roofTex.repeat.set(3, 3);
const flagTex = canvasTex(840, 600, (g, w, h) => { for (let i = 0; i < 15; i++) { g.fillStyle = i % 2 ? '#f1ece0' : '#b3202c'; g.fillRect(0, i * h / 15, w, h / 15 + 1); } const cw = w * .36, ch = h * 8 / 15; g.fillStyle = '#1f2f66'; g.fillRect(0, 0, cw, ch); g.fillStyle = '#f1ece0'; for (let r = 0; r < 5; r++) for (let c = 0; c < 3; c++) { const cx = cw * (c + .5 + (r % 2 ? .25 : -.1)) / 3.2 + 12, cy = ch * (r + .5) / 5; g.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? 9 : 23; g.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.fill(); } });
const blobTex = canvasTex(128, 128, (g, w, h) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.4, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const cloudTex = canvasTex(512, 256, (g, w, h) => { const r = rng(21); for (let i = 0; i < 60; i++) { const x = 70 + r() * 370, yy = r(), y = 165 - yy * yy * 95 * (1 - Math.abs(x - 256) / 260), s = 22 + r() * 38; const gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.55, 'rgba(255,255,255,.85)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); } const sh2 = g.createLinearGradient(0, 120, 0, 200); sh2.addColorStop(0, 'rgba(120,135,160,0)'); sh2.addColorStop(1, 'rgba(120,135,160,.5)'); g.globalCompositeOperation = 'source-atop'; g.fillStyle = sh2; g.fillRect(0, 0, w, h); });
const waterN = (() => { const n = 256, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'), im = g.createImageData(n, n); const hf = (x, y) => { let v = 0; const f = [[1, 2, .9], [3, 1, .5], [2, 5, .35], [7, 3, .2], [5, 9, .14], [11, 6, .1]]; for (const [a, b, m] of f) v += Math.sin((x * a + y * b) * 2 * Math.PI / n + a * b) * m + Math.cos((x * b - y * a) * 2 * Math.PI / n + a) * m * .7; return v; }; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const dx = hf(x + 1, y) - hf(x - 1, y), dy = hf(x, y + 1) - hf(x, y - 1); const i = (y * n + x) * 4; im.data[i] = 128 + dx * 260; im.data[i + 1] = 128 + dy * 260; im.data[i + 2] = 255; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(150, 150); return t; })();

// ---------- renderer / scenes ----------
const gl = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas: gl, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
const camera = new THREE.PerspectiveCamera(38, W / H, 1, 6000);
function mkWorld() {
  const s = new THREE.Scene(); s.fog = new THREE.Fog(0xbfd4e6, 250, 2600);
  const hemi = new THREE.HemisphereLight(0xcfe2ff, 0x6b6a4a, 1.0); s.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1d6, 3.0); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const c = sun.shadow.camera; c.left = -190; c.right = 190; c.top = 190; c.bottom = -190; c.near = 10; c.far = 1200; sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.6;
  s.add(sun); s.add(sun.target);
  const skyG = new THREE.SphereGeometry(4500, 24, 16);
  const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, glow: { value: new THREE.Color() }, sd: { value: V(0, 0, 1) }, stars: { value: 0 } }, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 d;uniform vec3 top,hor,glow,sd;uniform float stars;float h(vec3 p){return fract(sin(dot(floor(p),vec3(12.9,78.2,37.7)))*43758.5);}void main(){float y=clamp(d.y,0.,1.);vec3 c=mix(hor,top,pow(y,.55));float g=pow(max(dot(normalize(d),normalize(sd)),0.),6.);c+=glow*g*.9;float s=step(.9985,h(d*260.))*stars*smoothstep(.05,.3,d.y);c+=vec3(s);gl_FragColor=vec4(c,1.);}' });
  const sky = new THREE.Mesh(skyG, skyM); sky.renderOrder = -10; s.add(sky);
  const clouds = new THREE.Group(); const r = rng(33); const cm = new THREE.MeshBasicMaterial({ map: cloudTex, transparent: true, depthWrite: false, fog: false, opacity: .95 });
  for (let i = 0; i < 80; i++) { const a = r() * 6.283, d = 2000 + r() * 1500, ww = 380 + r() * 460, m = new THREE.Mesh(new THREE.PlaneGeometry(ww, ww * .5), cm); m.position.set(Math.cos(a) * d, 260 + r() * r() * 1500, Math.sin(a) * d); m.userData.a = a; m.userData.d = d; clouds.add(m); }
  s.add(clouds);
  return { s, hemi, sun, skyM, clouds, cm };
}
const A = mkWorld(), B = mkWorld();
const scene = A.s, scene2 = B.s;

const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: .9, metalness: 0 }, o));
const M = {
  brick: std({ map: brickTex }), earth: std({ map: earthTex }), grassTop: std({ color: 0x6f9a48, map: groundTex.clone() }),
  wood: std({ map: woodTex }), iron: std({ color: 0x23252a, roughness: .55, metalness: .5 }), roof: std({ map: roofTex, color: 0xb0b4bc }),
  white: std({ color: 0xf2ede2 }), skin: std({ color: 0xd9a47a }), blue: std({ color: 0x24407e }), red: std({ color: 0xb5202a }), dark: std({ color: 0x1b1b1d }),
  hull: std({ color: 0x4a3524 }), sail: std({ color: 0xf0eadb, side: THREE.DoubleSide, roughness: 1 }), stone: std({ color: 0xa9a59c }), pack: std({ color: 0xc2ad84, map: groundTex })
};
M.grassTop.map.repeat.set(3, 3); M.grassTop.map.wrapS = M.grassTop.map.wrapT = THREE.RepeatWrapping;
const sh = (m, c = true, r = true) => { m.castShadow = c; m.receiveShadow = r; return m; };
const box = (w, h, d, mat) => sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat));
const cyl = (r1, r2, h, mat, seg = 12) => sh(new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat));

