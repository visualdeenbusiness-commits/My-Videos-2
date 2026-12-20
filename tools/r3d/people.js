Object.assign(M, { denim: std({ color: 0x6f7f96 }), denimD: std({ color: 0x4a5568 }), guard: std({ color: 0x1e2638 }), hair: std({ color: 0x2a1f18 }), steel: std({ color: 0xc4ccd4, roughness: .28, metalness: .85 }), conc: std({ color: 0xcfc8b8 }) });
// ---------- people ----------
function person2(o = {}) { const g = new THREE.Group(); const cap = (r, l, m) => sh(new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 4, 10), m)); const coat = o.coat || M.denim, legsM = o.legs || M.denimD; const arms = [];
  for (const sx of [-1, 1]) { const leg = cap(.16, .72, legsM); leg.position.set(sx * .19, .5, 0); const boot = cap(.17, .12, M.dark); boot.position.set(sx * .19, .15, .05); const piv = new THREE.Group(); piv.position.set(sx * .43, 1.7, 0); const arm = cap(.12, .62, o.bare ? M.skin : coat); arm.position.y = -.36; const hand = sh(new THREE.Mesh(new THREE.SphereGeometry(.11, 8, 6), M.skin)); hand.position.y = -.78; piv.add(arm, hand); piv.rotation.z = sx * .1; arms.push(piv); g.add(leg, boot, piv); }
  const body = cap(.3, .5, o.bare ? M.skin : coat); body.position.y = 1.36; body.scale.set(1, 1, .78); const head = sh(new THREE.Mesh(new THREE.SphereGeometry(.26, 14, 10), M.skin)); head.position.y = 2.1; g.add(body, head);
  if (o.hat === 'cap') { const h = cyl(.29, .27, .16, M.guard, 14); h.position.y = 2.38; const br = cyl(.2, .2, .03, M.dark, 12); br.position.set(0, 2.31, .2); const bd = cyl(.06, .06, .02, std({ color: 0xd9b65a, metalness: .6, roughness: .4 }), 8); bd.rotation.x = Math.PI / 2; bd.position.set(0, 2.4, .28); const belt = cyl(.31, .31, .1, M.dark, 12); belt.position.y = 1.05; belt.scale.z = .8; g.add(h, br, bd, belt); }
  else { const hr = sh(new THREE.Mesh(new THREE.SphereGeometry(.27, 12, 8, 0, 6.3, 0, 1.25), M.hair)); hr.position.y = 2.12; g.add(hr); }
  g.userData.arms = arms; g.scale.setScalar(o.s || .68); return g; }
const armsUp = (p, a, b = a) => { p.userData.arms[0].rotation.x = -a; p.userData.arms[1].rotation.x = -b; };

