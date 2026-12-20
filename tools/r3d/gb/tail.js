// shots come from CFG.shots: [localLine, from, to, camFrom, camTo, lookFrom, lookTo, fov, near, cut, follow]
// follow: {obj: 'train0', off0:[x,y,z], off1:[..], look0:[..], look1:[..]} offsets in the followed object's local space
SH = CFG.shots || [];

function update(s) { UPD(); if (window.POOL && !CFG.nopool) POOL.update(); const f = s && s[10]; if (f && FOLLOW[f.obj]) { const o = FOLLOW[f.obj]; o.updateMatrixWorld(true); const k = sm(P(s[0], s[1], s[2]) * .94 + .03);
    const L3 = (a, b) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; const p = new THREE.Vector3(...L3(f.off0, f.off1 || f.off0)).applyMatrix4(o.matrixWorld); const l = new THREE.Vector3(...L3(f.look0, f.look1 || f.look0)).applyMatrix4(o.matrixWorld);
    camera.position.copy(p); camera.lookAt(l); camera.updateMatrixWorld(true); } }
