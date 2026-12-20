// loads every window.GLB entry into window.MODELS (gltf objects); sets window.READY
window.MODELS = {}; const AFTER = []; let MODELS_OK = false; const whenModels = f => { if (MODELS_OK) f(); else AFTER.push(f); };
const _prevReady = window.READY;
window.READY = (async () => { if (_prevReady) await _prevReady; const L = new GLTFLoader();
  for (const [k, b64] of Object.entries(window.GLB || {})) { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer;
    window.MODELS[k] = await new Promise((res, rej) => L.parse(bin, "", res, e => { console.error("PARSE " + e); rej(e); })); }
  MODELS_OK = true;
  for (const f of AFTER) { try { f(); } catch (e) { console.error("AFTER " + e.message + " " + e.stack.slice(0, 300)); } } })();
function rigged(name, o = {}) { const src = MODELS[name]; const root = SkeletonUtils.clone(src.scene); const mix = new THREE.AnimationMixer(root); const acts = {};
  for (const c of src.animations) acts[c.name] = mix.clipAction(c);
  root.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; if (o.mat) m.material = o.mat(m) || m.material; } });
  root.userData = { mix, acts, play(n, t, speed = 1) { for (const a of Object.values(acts)) { a.stop(); } const a = acts[n]; if (!a) return; a.reset(); a.play(); mix.setTime(t * speed); } };
  return root; }
// realistic-proportion person (Xbot mannequin, Mixamo animations: idle walk run sneak_pose agree headShake sad_pose)
function attachTo(root, boneName, obj) { root.updateMatrixWorld(true); let bone = null; root.traverse(b => { if (b.isBone && b.name === 'mixamorig' + boneName) bone = b; });
  if (!bone) return; const ws = new THREE.Vector3(); bone.getWorldScale(ws); const rs = new THREE.Vector3(); root.getWorldScale(rs); obj.scale.multiplyScalar(rs.x / ws.x); bone.add(obj); }
function human(o = {}) { const coat = new THREE.MeshStandardMaterial({ color: o.coat ?? 0x3a4250, roughness: .82 }), dark = new THREE.MeshStandardMaterial({ color: o.dark ?? 0x17181b, roughness: .6 }); const joint = new THREE.MeshStandardMaterial({ color: new THREE.Color(o.coat ?? 0x3a4250).multiplyScalar(.9), roughness: .85 });
  const r = rigged('Xbot', { mat: m => /Joints/i.test(m.material.name) ? joint : coat });
  { const sc = (o.h || 1.78) / 1.93; r.scale.set(sc * (o.female ? 1 : 1.1), sc, sc * (o.female ? 1 : 1.06)); } const g = new THREE.Group(); g.add(r); g.userData = r.userData;
  if (o.hat === 'cap') { const cap = new THREE.Group(); const cm = new THREE.MeshStandardMaterial({ color: o.capc ?? o.coat ?? 0x2e3b50, roughness: .7 });
    const band = new THREE.Mesh(new THREE.CylinderGeometry(.098, .1, .05, 24), dark); band.position.set(0, .135, 0); band.scale.z = 1.1;
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(.128, .1, .055, 24), cm); crown.position.set(0, .185, -.012); crown.scale.z = 1.18; crown.rotation.x = -.12;
    const visor = new THREE.Mesh(new THREE.CylinderGeometry(.085, .085, .01, 18, 1, false, -Math.PI / 2, Math.PI), dark); visor.position.set(0, .118, .075); visor.rotation.x = .35; visor.scale.z = .7;
    const badge = new THREE.Mesh(new THREE.SphereGeometry(.012, 8, 6), new THREE.MeshStandardMaterial({ color: 0xd9b65a, metalness: .7, roughness: .35 })); badge.position.set(0, .16, .112);
    cap.add(crown, band, visor, badge); cap.rotation.x = -.06; attachTo(r, 'Head', cap); }
  if (o.coatSkirt || o.jacket !== false) { const sl = o.coatSkirt ? .52 : .26; const sk = new THREE.Mesh(new THREE.CylinderGeometry(.17, o.coatSkirt ? .225 : .2, sl, 20, 1, true), new THREE.MeshStandardMaterial({ color: o.coat ?? 0x3a4250, roughness: .85, side: THREE.DoubleSide })); sk.position.y = o.coatSkirt ? -.25 : -.09; sk.scale.z = .78; attachTo(r, 'Hips', sk);
    const tor = new THREE.Mesh(new THREE.CapsuleGeometry(o.female ? .15 : .175, .2, 4, 14), coat); tor.scale.set(1, 1, .8); tor.position.y = .02; attachTo(r, 'Spine1', tor); }
  if (o.hat === 'hat') { const hm = new THREE.MeshStandardMaterial({ color: o.hatc ?? 0x2a2622, roughness: .9 }); const h = new THREE.Group(); const cr = new THREE.Mesh(new THREE.CylinderGeometry(.1, .115, .11, 18), hm); cr.position.y = .2; const br = new THREE.Mesh(new THREE.CylinderGeometry(.19, .19, .012, 20), hm); br.position.y = .15; h.add(cr, br); attachTo(r, 'Head', h); }
  if (o.rifle) { const rf = new THREE.Group(); const wd = new THREE.MeshStandardMaterial({ color: 0x4a3424, roughness: .7 }), mt = new THREE.MeshStandardMaterial({ color: 0x1a1a1c, roughness: .45, metalness: .6 });
    const st = new THREE.Mesh(new THREE.BoxGeometry(.045, .6, .06), wd); const br = new THREE.Mesh(new THREE.CylinderGeometry(.011, .011, .28, 6), mt); br.position.y = .43; const mg = new THREE.Mesh(new THREE.BoxGeometry(.04, .2, .05), mt); mg.position.set(0, .2, .07); mg.rotation.x = .3; rf.add(st, br, mg);
    rf.position.set(.06, .0, -.15); rf.rotation.set(0, 0, -.42); attachTo(r, 'Spine2', rf); }
  if (o.boots !== false) for (const sd of ['Left', 'Right']) { const bt = new THREE.Mesh(new THREE.CylinderGeometry(.062, .056, .3, 12), dark); bt.position.y = .2; attachTo(r, sd + 'Leg', bt); }
  if (o.belt) { const b = new THREE.Mesh(new THREE.TorusGeometry(.15, .022, 6, 24), dark); b.rotation.x = Math.PI / 2; b.scale.set(1, .78, 1); b.position.y = .02; attachTo(r, 'Hips', b); }
  return g; }
