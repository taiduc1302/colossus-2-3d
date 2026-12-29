    // ---------------- equipment from exact parts (web/models/eq_*.glb) in the places of the boxes
    // The scene goes on moving its boxes, this code reads where they stand. Close to the camera a box gives way to the part, further away to a lighter version of it;
    // where there is no light version the box itself stays in the distance. The parts are typical shapes, a concept: no maker's drawing.
    function attachEquipment() {
      const MD = S.models || {}, has = n => MD["eq_" + n]; if (!has("battery")) return;
      const LOOKS = { white: [0xf1f0ec, 0.55, 0.02], panel: [0xdfded8, 0.6, 0.02], unit: [LK.unit, 0.65, 0.12], louvre: [0x8f9190, 0.65, 0.05], coil: [0x59646d, 0.8, 0.1], dark: [0x24282d, 0.65, 0.1], frame: [0x9aa2a6, 0.5, 0.35], tyre: [0x17191b, 0.9, 0], pipe: [0xd3d6d8, 0.55, 0.05], duct: [0x8d949b, 0.4, 0.5],
        ladder: [0xa98a45, 0.6, 0.3], concrete: [0xbdb9ae, 0.9, 0], weight: [0x3a3f46, 0.7, 0.05], paint: [0xeceae4, 0.5, 0.12], window: [0x26303a, 0.2, 0.5], tank: [0x5d7a63, 0.7, 0.05], porcelain: [0x7a5a46, 0.35, 0], rack: [0x15181d, 0.45, 0.3], tray: [0x2b3138, 0.5, 0.3], skid: [0x5f8fa3, 0.6, 0.05], pump: [0x2f7fd6, 0.55, 0.05],
        cdu: [0x7f93a8, 0.55, 0.1], cable: [0x1d2024, 0.8, 0], copper: [0xb4693a, 0.4, 0.6], cold: [0x2f7fd6, 0.5, 0], warm: [0xd6452f, 0.5, 0], power: [0xe8601c, 0.6, 0], orange: [0xe8601c, 0.6, 0], yellow: [0xf2b01e, 0.6, 0], red: [0xc62828, 0.6, 0], steel: [LK.steel, 0.6, 0.3] };
      const made = { glass: GLASS, led: glow(0.45, 1.5, 2.3), led2: glow(0.35, 1.7, 0.65), boom: SYS.crane };
      const look = (role, inside) => made[role] || made[role + inside] || (made[role + inside] = (inside ? (c, o) => imat(c, 0.3, o) : mat)(LOOKS[role][0], { roughness: LOOKS[role][1], metalness: LOOKS[role][2] }));
      const partsOf = n => { const L = []; has(n).updateMatrixWorld(true); has(n).traverse(o => { if (o.isMesh) L.push([o.material.name, o.geometry.clone().applyMatrix4(o.matrixWorld), n]); }); return L; };
      const instanced = (geo, m, n, like, shadow, name) => { const q = new THREE.InstancedMesh(geo, m, n); q.name = name; q.count = 0; q.frustumCulled = false; q.castShadow = shadow; q.receiveShadow = true; q.renderOrder = like.renderOrder; like.parent.add(q); return q; };

      const all = [], twins = new Map(), move = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z), turnY = a => new THREE.Matrix4().makeRotationY(a), HALF = turnY(Math.PI);
      // the visible copy of a mesh of boxes: every frame it takes the boxes that no part stands for
      const twin = old => { if (!twins.has(old)) { const g = instanced(old.geometry, old.material, old.instanceMatrix.count, old, old.castShadow, "box"); g.receiveShadow = old.receiveShadow; twins.set(old, { g, k: 0 }); } return twins.get(old); };
      // base: the boxes that tell the places. levels: [pixels per metre from which it is drawn, names of files]; a last level with 0 leaves no boxes. boxes: [mesh, boxes per place, the first one]; none = the box of the base.
      // The boxes are hidden by their layer, not by `visible`: that stays the word of the scene, which shows and hides a set as the story goes (the pod of the close-up).
      // r: radius of the place, each: base boxes per place, shift: from the middle of the box to the zero of the part, half(i): turned by 180 degrees, wide: a room, measured to its near side
      const swap = (base, levels, o = {}) => { if (levels.some(l => l[1].some(n => !has(n)))) return; const inside = base.parent === inner, boxes = o.boxes || [[base]], always = levels[levels.length - 1][0] === 0; boxes.forEach(b => { b[0].layers.disableAll(); });
        const W = { base, each: o.each || 1, r: o.r || 1, wide: o.wide ? o.r : 0, half: o.half || null, shift: o.shift || null, boxes: always ? [] : boxes.map(([m, per = 1, first = 0]) => ({ old: m, t: twin(m), per, first })),
          levels: levels.map(([px, names]) => ({ px, k: 0, set: names.flatMap(partsOf).map(([role, geo, n]) => instanced(geo, look(role, inside), base.instanceMatrix.count / (o.each || 1), base, base.castShadow && !/led|glass|panel|duct|copper|pipe/.test(role), n)) })) };
        W.rest = always ? W.levels[W.levels.length - 1] : null; all.push(W); };

      const frustum = new THREE.Frustum(), PM = new THREE.Matrix4(), QM = new THREE.Matrix4(), ball = new THREE.Sphere(), [U, V] = [at([0, 0], 1, 0), at([0, 0], 0, 1)]; let seen = "", fresh = true;
      const place = cam => {
        const e = cam.matrixWorld.elements, key = [e[0], e[1], e[2], e[8], e[9], e[10], e[12], e[13], e[14], cam.fov, S.canvas.height].join(); if (key === seen && !fresh) return; seen = key; fresh = false;
        frustum.setFromProjectionMatrix(PM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const f = S.canvas.height / (2 * Math.tan(cam.fov * Math.PI / 360)); twins.forEach(t => { t.k = 0; });
        const x = e[12] - B1.c[0], y = -e[14] - B1.c[1], indoors = Math.abs(x * U[0] + y * U[1]) < B1.w / 2 && Math.abs(x * V[0] + y * V[1]) < B1.l / 2 && e[13] < F1 + 7;      // from inside Building 1 nobody sees the yard
        all.forEach(W => { const far = indoors && W.base.parent !== inner, A = W.base.instanceMatrix.array, n = W.base.parent.visible && W.base.visible ? Math.floor(W.base.count / W.each) : 0; W.levels.forEach(l => { l.k = 0; });
          for (let i = 0; i < n; i++) { const j = 16 * i * W.each; if (A[j] * A[j] + A[j + 1] * A[j + 1] + A[j + 2] * A[j + 2] < 1e-5) continue;            // not built yet
            let level = W.rest; ball.center.set(A[j + 12], A[j + 13], A[j + 14]); ball.radius = W.r; if (!far && frustum.intersectsSphere(ball)) { const px = f / Math.max(1, Math.hypot(ball.center.x - e[12], ball.center.y - e[13], ball.center.z - e[14]) - W.wide); level = W.levels.find(l => px >= l.px); }
            if (level) { QM.fromArray(A, j); if (W.shift) QM.multiply(W.shift); if (W.half && W.half(i)) QM.multiply(HALF); level.set.forEach(m => QM.toArray(m.instanceMatrix.array, 16 * level.k)); level.k++; }
            else W.boxes.forEach(b => { const from = 16 * (b.first + i * b.per); b.t.g.instanceMatrix.array.set(b.old.instanceMatrix.array.subarray(from, from + 16 * b.per), 16 * b.t.k); b.t.k += b.per; }); }
          W.levels.forEach(l => l.set.forEach(m => { m.count = l.k; m.instanceMatrix.needsUpdate = true; })); });
        twins.forEach(t => { t.g.count = t.k; t.g.instanceMatrix.needsUpdate = true; });
      };

      // ---- the yard. The limits are pixels for one metre: 15 = a battery block 130 pixels long
      swap(pack.g, [[15, ["battery"]], [4.5, ["battery_mid"]], [0, ["battery_far"]]], { r: 4.7, boxes: [[pack.g], [packCap.g], [packSkid.g]] }); swap(MP.g, [[0, ["battery"]]], { r: 4.7, boxes: [[MP.g], [MPcap.g]] });
      [chill.g, tmpCh.g].forEach(g => swap(g, [[10, ["chiller", "trailer"]], [4.5, ["chiller_mid", "trailer_mid"]], [0, ["chiller_far", "trailer_far"]]], { r: 7 })); TRAIL.visible = WHEEL.visible = false; swap(cupCh.g, [[10, ["chiller"]], [4.5, ["chiller_mid"]], [0, ["chiller_far"]]], { r: 7, shift: turnY(Math.PI / 2) });
      swap(fanB.g, [[5, ["cell"]]], { r: 8 }); fans.forEach((F, j) => swap(F.g.g, [[6, [j ? "cell_s" : "cell_n"]]], { r: 5 })); swap(cool3.g, [[7, ["drycooler"]], [0, ["drycooler_far"]]], { r: 6 });
      swap(raft.g, [[4, ["truss"]]], { r: 39 }); swap(xf.g, [[2.5, ["transformer"]], [0, ["transformer_far"]]], { r: 8 }); swap(xfm.g, [[4.5, ["padxf"]]], { r: 3, half: i => i >= XN }); swap(mvs.g, [[5, ["mvskid"]], [0, ["mvskid_far"]]], { r: 5 });
      // ---- inside Building 1: racks, then what hangs over them, then the rooms and galleries
      const back = i => Math.floor(i / 12) % 2 === 1; swap(rack.g, [[42, ["rack"]]], { r: 1.3, half: back }); swap(podRack, [[42, ["rack"]]], { r: 1.3, half: back }); swap(cdu.g, [[20, ["cdu"]]], { r: 1.3, half: i => i % 2 === 1 });
      swap(capG.g, [[13, ["pod"]]], { r: 5, shift: move(0, -2.3, 0), boxes: [[capG.g], [busI.g, 2]] });
      swap(fH.g, [[8, ["hall"]]], { r: 45, wide: true, boxes: [[trayI.g, 4], [trunk.g, 4], [pipeS.g, 4], [pipeR.g, 4]] }); swap(fE.g, [[9, ["elec"]]], { r: 30, wide: true, boxes: [[lineup.g, 4]] }); swap(fM.g, [[9, ["mech"]]], { r: 32, wide: true, boxes: [[skid.g, 16], [pump.g, 8], [hdrS.g], [hdrR.g]] });
      swap(msb.g, [[9, ["gallery_west"]]], { r: 8, each: 2, shift: move(4, -1.2, 0), boxes: [[msb.g, 2]] }); swap(galP.g, [[8, ["gallery_east"]]], { r: 8, shift: move(3.5, -0.9, 0) });

      // ---- one shape for one shape: the mesh stays, its box gives way
      const shape = (m, n) => { if (has(n)) m.geometry = partsOf(n)[0][1]; }; shape(cols.g, "column"); shape(ebeam.g, "beam"); shape(galS.g, "main"); shape(galR.g, "main"); shape(hyd.g, "hydrant");
      if (has("crane")) { const L = partsOf("crane"); CR.forEach(c => { c.g.clear(); L.forEach(([role, geo]) => { c.g.add(K.solid(new THREE.Mesh(geo, look(role, false)))); }); }); }
      const round = new THREE.CylinderGeometry(0.5, 0.5, 1, 16, 1, true).rotateX(Math.PI / 2); cboom.g.geometry = new THREE.CylinderGeometry(0.5, 0.5, 1, 8).rotateX(Math.PI / 2);
      const knees = [mainS, mainR, brS, brR, storm, fire].map(p => { p.g.geometry = round; return { p: p.g, g: instanced(new THREE.SphereGeometry(0.5, 16, 10), p.g.material, 2 * p.n, p.g, p.g.castShadow, "knee") }; });           // pipes are round, a ball at every bend

      // the rented chillers lay across their trailers. Chiller, deck and wheels are one now: they back into place lengthwise from the edge of the yard and leave the same way, so that neighbours never cross
      const level = c => ground.height(c[0], c[1]), road = [], fanSeat = [0, 1, 2, 3].map(k => move(3 * k - 4.5, 1.625, 0)), vaneSeat = [0, 1, 2, 3].map(k => move(3 * k - 4.5, 1.75, 0)), size = (A, j) => Math.hypot(A[j], A[j + 1], A[j + 2]);
      const [discs, vanes] = [chFan.g, fanBlades].map((g, i) => instanced(g.geometry, g.material, 4 * (CHILL.n + 86), chill.g, !i, "fan"));      // fans of the units on the road and of the third row: the scene has them only on the first two rows
      const haul = (g, n, stand) => { const A = g.instanceMatrix.array, F = chFan.g.instanceMatrix.array, V = fanBlades.instanceMatrix.array;
        for (let i = 0; i < n; i++) { const j = 16 * i; if (size(A, j) < 0.5) continue; const s = stand(i), o = P(s[0], s[1], 0), way = 0.265 * Math.hypot(A[j + 12] - o.x, A[j + 14] - o.z); QM.fromArray(A, j);
          if (way > 0.01) { const c = at(s, way, 0), rear = level(at(c, -4, 0)), front = level(at(c, 5, 0)); QM.makeRotationY(-TH).multiply(PM.makeRotationZ(Math.atan2(front - rear, 9))).setPosition(P(c[0], c[1], 2.8 + (5 * rear + 4 * front) / 9)); QM.toArray(A, j); road.push(c); }
          if (g === chill.g && size(F, 4 * j) > 0.5) continue;
          for (let k = 0; k < 4; k++) { const v = 16 * (4 * (i % CHILL.n) + k); PM.multiplyMatrices(QM, fanSeat[k]).toArray(discs.instanceMatrix.array, 16 * discs.count++); PM.makeRotationY(size(V, v) > 0.5 ? Math.atan2(-V[v + 2], V[v]) : k).premultiply(vaneSeat[k]).premultiply(QM).toArray(vanes.instanceMatrix.array, 16 * vanes.count++); } } };
      const X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3();
      const draw0 = film.draw; film.draw = (t, f) => { draw0.call(film, t, f); road.length = discs.count = vanes.count = 0; haul(chill.g, CHILL.n, i => chillAt(i)); haul(tmpCh.g, 86, i => tmpAt(i)); discs.instanceMatrix.needsUpdate = vanes.instanceMatrix.needsUpdate = true;
        if (road.length) TRACTORS.forEach((tr, i) => { const c = road[road.length - 1 - 3 * i], q = c && at(c, 9.3, 0); if (q) tr.place(q[0], q[1], level(q), TH + Math.PI / 2, true); else tr.place(0, 0, 0, 0, false); });
        knees.forEach(q => { q.g.count = 0; for (let i = 0; i < q.p.count; i++) { QM.fromArray(q.p.instanceMatrix.array, 16 * i).extractBasis(X, Y, Z); const w = X.length(); if (w < 1e-3) continue; [-0.5, 0.5].forEach(e => { const u = QM.elements; PM.makeScale(w, Y.length(), w).setPosition(u[12] + e * Z.x, u[13] + e * Z.y, u[14] + e * Z.z).toArray(q.g.instanceMatrix.array, 16 * q.g.count++); }); } q.g.instanceMatrix.needsUpdate = true; });
        fresh = true; };
      const before = S.scene.onBeforeRender; S.scene.onBeforeRender = function (r, sc, cam, target) { before.call(this, r, sc, cam, target); place(cam); };
    }
