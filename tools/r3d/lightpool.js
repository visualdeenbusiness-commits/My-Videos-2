// speed: forward shading cost grows with light count, so all point lights become "virtual" and the N most relevant are copied into a fixed pool every frame
(function () { const N = CFG.poolN || 8; let V = null; const pool = []; const wp = new THREE.Vector3();
  const visibleChain = o => { while (o) { if (!o.visible) return false; o = o.parent; } return true; };
  function init() { V = []; scene.traverse(o => { if (o.isPointLight && !o.userData.pool) V.push(o); }); for (const l of V) { l.userData.on = true; } for (let i = 0; i < N; i++) { const p = new THREE.PointLight(0xffffff, 0, 10, 1.4); p.userData.pool = 1; scene.add(p); pool.push(p); } }
  window.POOL = { update() { if (!V) init(); const cand = []; for (const l of V) { const vis = l.userData.on && l.parent && visibleChain(l.parent) && l.intensity > 0; l.visible = false; if (!vis) continue; l.getWorldPosition(wp); const d = wp.distanceTo(camera.position); if (d > l.distance * 1.6 + 25) continue; cand.push([l.intensity / (1 + (d / Math.max(4, l.distance * .35)) ** 2), l, wp.clone()]); }
      cand.sort((a, b) => b[0] - a[0]); for (let i = 0; i < N; i++) { const p = pool[i], c = cand[i]; if (!c) { p.intensity = 0; continue; } p.position.copy(c[2]); p.color.copy(c[1].color); p.intensity = c[1].intensity; p.distance = c[1].distance; p.decay = c[1].decay; } } };
  // visibility of the original lights is the "on" switch now; keep a hook so scenes can still toggle them
})();
