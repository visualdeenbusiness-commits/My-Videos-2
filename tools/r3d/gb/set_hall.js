// ===== SET hall: Friedrichstrasse border control hall ("Traenenpalast") 1962 + split station extras =====
function setHall() { const night = !!CFG.night;
  const fl = box(60, .2, 30, std({ map: terrazzo, color: 0xb0aca2, roughness: .6 })); add(fl, 0, -.1, 0);
  const steel = std({ color: 0x3a3e44, metalness: .6, roughness: .4 }); const glass = std({ color: 0x9ab8c8, roughness: .05, metalness: .2, transparent: true, opacity: .28, depthWrite: false });
  for (const sz of [-1, 1]) { const g = box(60, 9, .05, glass); add(g, 0, 4.5, sz * 15); for (let x = -30; x <= 30; x += 2.5) add(box(.12, 9, .12, steel), x, 4.5, sz * 15); for (const y of [3, 6]) add(box(60, .1, .1, steel), 0, y, sz * 15); }
  for (const sx of [-1, 1]) { const g = box(.05, 9, 30, glass); add(g, sx * 30, 4.5, 0); for (let z = -15; z <= 15; z += 2.5) add(box(.12, 9, .12, steel), sx * 30, 4.5, z); }
  const roof = box(61, .5, 31, mat(0x4a4e52)); add(roof, 0, 9.2, 0); for (let x = -28; x <= 28; x += 4) add(box(.3, .6, 30, steel), x, 8.7, 0);
  const outside = box(400, .1, 400, std({ color: 0x5a5a58, roughness: 1 })); add(outside, 0, -.2, 0);
  for (let x = -26; x <= 26; x += 8) { const pl = new THREE.PointLight(0xfff0d8, 20, 24, 1.3); pl.position.set(x, 8, 0); G.add(pl); add(box(2.4, .1, .4, M2.tube), x, 8.4, 0); }
  const sun = new THREE.DirectionalLight(0xfff0e0, night ? .3 : 2.2); sun.position.set(-30, 50, 40); G.add(sun);
  // control cabins: narrow booths with doors in a row
  const cabM = mat(0x8a8470), cabs = []; for (let k = 0; k < 8; k++) { const x = -14 + k * 4; const g = new THREE.Group(); g.position.set(x, 0, -2);
    for (const sx of [-1, 1]) { const wl = box(.1, 2.6, 3, cabM); wl.position.set(sx * 1.0, 1.3, 0); g.add(wl); } const tp = box(2.1, .1, 3, cabM); tp.position.y = 2.6; g.add(tp);
    const desk = box(.8, 1.1, .5, mat(0x5a4a3a)); desk.position.set(-.5, .55, -1.2); g.add(desk); const win = box(.6, .5, .04, std({ color: 0xd0e0e8, transparent: true, opacity: .4 })); win.position.set(-.5, 1.5, -1.45); g.add(win);
    const door = box(.05, 2.2, 1.2, mat(0x6a6250)); door.position.set(.95, 1.1, 1.0); g.add(door); const lamp = new THREE.PointLight(0xffe0b0, 3, 4); lamp.position.set(0, 2.3, 0); g.add(lamp); G.add(g); cabs.push(g);
    if (CFG.metal) { const mtl = box(2.0, 1.4, .06, std({ color: 0x8a8e94, metalness: .7, roughness: .35 })); mtl.position.set(0, 1.9, -1.5); g.add(mtl); g.userData.mtl = mtl; } }
  // queue barriers
  for (let x = -24; x < 20; x += 3) add(box(2.6, .05, .05, M2.steel), x, .9, 3.5); 
  // camera on the ceiling
  const camg = new THREE.Group(); camg.add(box(.5, .25, .25, M2.dark)); const lens = cyl(.08, .08, .1, M2.black, 10); lens.rotation.x = Math.PI / 2; lens.position.z = .17; camg.add(lens); camg.position.set(-6, 7.6, 1); camg.rotation.x = .5; G.add(camg); camg.visible = false;
  // files on a desk (Stasi)
  const files = new THREE.Group(); for (let i = 0; i < 18; i++) { const f = box(.32, .04, .24, mat([0xc8b890, 0xd8c8a0, 0xb8a878][i % 3])); f.position.set(-22 + (i % 6) * .36, .95 + Math.floor(i / 6) * .045, -10); files.add(f); } add(box(2.6, .9, 1.2, mat(0x5a4a3a)), -21.1, .45, -10); G.add(files);
  spawn(CFG.ppl);
  UPD = () => { applySky(A, night ? 'street' : 'day', night ? 'street' : 'day', 0); A.clouds.visible = !night; scene.fog.density = .004;
    camg.visible = ev('camera') > 0; camg.rotation.y = Math.sin(T * .6) * .5; const kf = ev('files', 3); files.children.forEach((f, i) => f.visible = i / 18 < kf);
    if (CFG.metal) { const km = ev('metal', 1.2); cabs.forEach(c => { c.userData.mtl.visible = km > 0; c.userData.mtl.scale.y = Math.max(.01, km); }); }
    hidePeople(); animPeople(); }; }
if (CFG.set === 'hall') setHall();
