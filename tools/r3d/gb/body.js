const water = { material: { color: new THREE.Color(), envMapIntensity: 0 } };
const PART = CFG.part || CFG.set;
if (CFG.set === 'city' || CFG.city) { G.visible = false; UPD = () => { updCity(); }; } else { CG.visible = false; }
