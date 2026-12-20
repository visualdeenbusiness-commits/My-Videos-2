// speed: convert PBR materials to Lambert after the scene is built (keeps maps, colours, emissive, transparency)
(function () { const cache = new Map(); const conv = m => { if (!m || !m.isMeshStandardMaterial || m.userData.keepPBR) return m; if (cache.has(m)) return cache.get(m);
    const l = new THREE.MeshLambertMaterial({ color: m.color, map: m.map, emissive: m.emissive, emissiveIntensity: m.emissiveIntensity, emissiveMap: m.emissiveMap, transparent: m.transparent, opacity: m.opacity, side: m.side, depthWrite: m.depthWrite, vertexColors: m.vertexColors, fog: m.fog, polygonOffset: m.polygonOffset, polygonOffsetFactor: m.polygonOffsetFactor, polygonOffsetUnits: m.polygonOffsetUnits });
    if (m.metalness > .4) l.color = m.color.clone().multiplyScalar(.8); cache.set(m, l); return l; };
  const run = () => scene.traverse(o => { if (o.isMesh && !o.isSkinnedMesh) { o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material); } });
  const prev = window.READY; window.READY = (async () => { if (prev) await prev; run(); })(); window.LAMBERT = { conv, run }; })();
