/* Welt um das Buero: Lager (alle Modelle), Aussenbereich, Boden, Kollision und First-Person-Boss. */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

export function initWorld(c) {
  const { scene, camera, canvas, wrap, M, box, canvasTex, rr, sprite, makeBot, esc, state, GX, GZ, cam } = c;
  const gltf = new GLTFLoader(), texLoader = new THREE.TextureLoader();
  const $ = (id) => document.getElementById(id);

  /* ---------- Modelle laden, zaehlen, wieder freigeben ---------- */
  const entries = new Map();
  function acquire(id) {
    let e = entries.get(id);
    if (!e) {
      e = { ref: 0, dead: null, p: new Promise((res) => gltf.load(`assets/${id}/model.glb?o=1`, (g) => {
        g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; if (o.material) o.material.metalness = Math.min(o.material.metalness ?? 0, 0.3); } }); res(g.scene);
      }, undefined, () => res(null))) };
      entries.set(id, e);
    }
    e.ref++; clearTimeout(e.dead); return e.p;
  }
  function release(id) {
    const e = entries.get(id); if (!e) return; e.ref--;
    if (e.ref <= 0) e.dead = setTimeout(() => { if (e.ref <= 0) { entries.delete(id); e.p.then((t) => t && disposeTree(t)); } }, 20000);
  }
  function disposeTree(o) { o.traverse((q) => { q.geometry?.dispose?.(); const ms = q.material ? (Array.isArray(q.material) ? q.material : [q.material]) : []; ms.forEach((m) => { for (const k in m) if (m[k]?.isTexture) m[k].dispose(); m.dispose?.(); }); }); }
  function placed(tpl, { h, w, fit, rot = 0 }) {
    const m = tpl.clone(true), b = new THREE.Box3().setFromObject(m), size = b.getSize(new THREE.Vector3()), ct = b.getCenter(new THREE.Vector3());
    const s = fit ? fit / Math.max(size.x, size.y, size.z, 0.001) : w ? w / Math.max(size.x, size.z, 0.001) : h / Math.max(size.y, 0.001);
    m.position.set(-ct.x, -b.min.y, -ct.z); const pivot = new THREE.Group(); pivot.add(m); const outer = new THREE.Group(); outer.add(pivot); pivot.scale.setScalar(s); outer.rotation.y = rot; return outer;
  }

  /* ---------- Boden, Wege, Nebel ---------- */
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), new THREE.MeshStandardMaterial({ color: 0x1f2c2e, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.32; ground.receiveShadow = true; scene.add(ground);
  scene.fog = new THREE.Fog(0x2a3558, 75, 210);
  let staticG = new THREE.Group(); scene.add(staticG);
  const slotRoot = new THREE.Group(); scene.add(slotRoot);

  /* ---------- Kollision ---------- */
  let colsMain = [], colsWorld = [];
  const addCol = (x, z, w, d, list = colsMain) => { const r = { x0: x - w / 2, x1: x + w / 2, z0: z - d / 2, z1: z + d / 2 }; list.push(r); return r; };
  const hit = (x, z, rad) => { for (const l of [colsMain, colsWorld]) for (const r of l) { const nx = Math.max(r.x0, Math.min(x, r.x1)), nz = Math.max(r.z0, Math.min(z, r.z1)); if ((x - nx) ** 2 + (z - nz) ** 2 < rad * rad) return true; } return false; };

  /* ---------- Katalog -> Lager + Aussenbereich ---------- */
  let catalog = null, rowsN = 3, slots = [], lager = { cx: 42, cz: 0, w: 20, d: 12 };
  const hashOf = (s) => { let h = 2166136261; for (const ch of s) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
  const previewTex = new Map();
  const getPreview = (a) => { if (!previewTex.has(a.id)) { const t = texLoader.load(`assets/${a.id}/preview.webp`); t.colorSpace = THREE.SRGBColorSpace; previewTex.set(a.id, t); } return previewTex.get(a.id); };
  function label(a, w = 2.3) {
    const { t } = canvasTex(384, 120, (g, W, H) => { g.clearRect(0, 0, W, H); rr(g, 4, 4, W - 8, H - 8, 20); g.fillStyle = "rgba(226,232,240,.96)"; g.fill(); g.fillStyle = "#0f172a"; g.font = "700 34px system-ui,sans-serif"; g.textAlign = "center";
      let n = a.name; while (g.measureText(n).width > W - 30 && n.length > 6) n = n.slice(0, -2); if (n !== a.name) n += "…"; g.fillText(n, W / 2, 50); g.fillStyle = "#475569"; g.font = "26px system-ui,sans-serif"; g.fillText(`${a.category}${a.score ? "  ★" + a.score : ""}`, W / 2, 92); });
    return sprite(w, w * 120 / 384, t);
  }
  const OUT_CATS = new Set(["architecture", "vehicles", "nature"]);

  function clearSlots() { for (const s of slots) unloadSlot(s, true); slots = []; while (slotRoot.children.length) { const o = slotRoot.children.pop(); o.traverse((q) => { if (q.isSprite) { q.material.map?.dispose(); q.material.dispose(); } q.geometry?.dispose?.(); }); } colsWorld = []; }
  function addSlot(parent, a, kind, x, z, y, rot, fit) {
    const holder = new THREE.Group(); holder.position.set(x, y, z); parent.add(holder);
    const ph = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: getPreview(a), transparent: true, side: THREE.DoubleSide }));
    const phs = Math.min(1.4, Math.max(0.9, fit * 0.4)); ph.scale.setScalar(phs); ph.position.y = phs / 2 + 0.15; ph.userData.asset = a; holder.add(ph);
    const s = { a, kind, x, z, y, rot, fit, holder, ph, obj: null, state: "idle", want: false, col: null };
    slots.push(s); return s;
  }
  function loadSlot(s) {
    s.state = "loading"; s.want = true;
    acquire(s.a.id).then((tpl) => {
      if (!tpl || !s.want) { if (!tpl) s.state = "failed"; else { release(s.a.id); s.state = "idle"; } return; }
      const o = placed(tpl, { fit: s.fit, rot: s.rot }); o.traverse((q) => { q.userData.asset = s.a; }); o.userData.asset = s.a; s.holder.add(o); s.obj = o; s.state = "loaded"; s.ph.visible = false;
      o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o); if (s.kind === "yard" || s.kind === "lager") s.col = addCol((b.min.x + b.max.x) / 2, (b.min.z + b.max.z) / 2, Math.max(0.5, b.max.x - b.min.x) * 0.8, Math.max(0.5, b.max.z - b.min.z) * 0.8, colsWorld);
      o.scale.setScalar(0.01); s.pop = 0;
    });
  }
  function unloadSlot(s, force) {
    s.want = false; if (s.state === "loaded") { s.holder.remove(s.obj); s.obj = null; release(s.a.id); if (s.col) { colsWorld = colsWorld.filter((r) => r !== s.col); s.col = null; } s.ph.visible = true; s.state = "idle"; }
    else if (s.state === "loading") { /* wird nach dem Laden freigegeben */ }
  }

  function buildSlots() {
    clearSlots(); if (!catalog) return; const list = (catalog.assets || []).slice().sort((p, q) => String(p.theme || "~").localeCompare(String(q.theme || "~")) || p.category.localeCompare(q.category) || p.name.localeCompare(q.name));   // Lagerist-Ordnung: Paket > Kategorie > Name
    // Lager
    const COLSL = 6, SX = 3.6, SZ = 3.9, n = list.length, rowsL = Math.max(1, Math.ceil(n / COLSL));
    const LX = GX * 2 + 8, LZ = -6, W = COLSL * SX + 3, D = rowsL * SZ + 4;
    lager = { cx: LX + W / 2, cz: LZ + D / 2, w: W, d: D, x0: LX, z0: LZ };
    const g = slotRoot; const floorM = M(0x3a4160), wallM = M(0x2d3552);
    const fl = box(W, 0.3, D, floorM, LX + W / 2, -0.15, LZ + D / 2, false); g.add(fl);
    g.add(box(W, 3.6, 0.3, wallM, LX + W / 2, 1.8, LZ + 0.15), box(0.3, 3.6, D, wallM, LX + W - 0.15, 1.8, LZ + D / 2));
    addCol(LX + W / 2, LZ + 0.15, W, 0.3, colsWorld); addCol(LX + W - 0.15, LZ + D / 2, 0.3, D, colsWorld);
    const sign = sprite(6.2, 1.3, canvasTex(640, 134, (gg, WW, HH) => { rr(gg, 4, 4, WW - 8, HH - 8, 24); gg.fillStyle = "#e2e8f0"; gg.fill(); gg.fillStyle = "#1e293b"; gg.font = "800 64px system-ui"; gg.textAlign = "center"; gg.fillText(`Lager · ${n} Modelle`, WW / 2, 90); }).t); sign.position.set(LX + 4.5, 3.2, LZ + 0.6); g.add(sign);
    // Lagerist "Lotte" am Eingang des Lagers
    const lot = makeBot({ color: 0xf59e0b }); lot.position.set(LX + W - 2.5, 0, LZ + 1.4); lot.rotation.y = 0.5; lot.scale.setScalar(0.95); g.add(lot);
    const lcv = canvasTex(512, 224, (gg, WW, HH) => { rr(gg, 6, 6, WW - 12, HH - 40, 28); gg.fillStyle = "#fff"; gg.fill(); gg.fillStyle = "#1e293b"; gg.textAlign = "center"; gg.font = "700 40px system-ui"; gg.fillText("Alles sortiert:", WW / 2, 70); gg.font = "800 46px system-ui"; gg.fillText(`${n} Modelle im Regal`, WW / 2, 130); });
    const lb = sprite(3.1, 1.36, lcv.t); lb.position.set(LX + W - 2.5, 4.0, LZ + 1.4); g.add(lb);
    const ln = sprite(2.6, 0.7, canvasTex(512, 138, (gg, WW, HH) => { rr(gg, 4, 4, WW - 8, HH - 8, 22); gg.fillStyle = "#e2e8f0"; gg.fill(); gg.fillStyle = "#1e293b"; gg.textAlign = "center"; gg.font = "800 54px system-ui"; gg.fillText("Lotte", WW / 2, 62); gg.font = "600 32px system-ui"; gg.fillStyle = "#64748b"; gg.fillText("Lagerist · Inventar", WW / 2, 112); }).t); ln.position.set(LX + W - 2.5, 0.55, LZ + 2.0); g.add(ln);
    addCol(LX + W - 2.5, LZ + 1.4, 1.2, 1.2, colsWorld);
    list.forEach((a, i) => {
      const col = i % COLSL, row = Math.floor(i / COLSL), x = LX + 2.4 + col * SX, z = LZ + 3.2 + row * SZ;
      g.add(box(1.5, 0.55, 1.5, M(0x6b4c32), x, 0.275, z)); addCol(x, z, 1.5, 1.5, colsWorld);
      const lab = label(a); lab.position.set(x, 0.3, z + 1.15); lab.userData.asset = a; g.add(lab);
      addSlot(g, a, "lager", x, z, 0.55, 0, 1.5);
    });
    // Aussenbereich: grosse Stuecke (Architektur, Fahrzeuge, Natur)
    const out = list.filter((a) => OUT_CATS.has(a.category)).sort((p, q) => hashOf(p.id) - hashOf(q.id));
    const front = rowsN * GZ + 12, pos = [];
    for (let x = -10; x <= 62; x += 9.5) pos.push([x, -30]);
    for (let z = -18; z <= front; z += 11) pos.push([-24, z]);
    for (let x = -10; x <= 62; x += 10) pos.push([x, front]);
    for (let x = -14; x <= 66; x += 9.5) pos.push([x, -46]);
    for (let z = -24; z <= front + 12; z += 11) pos.push([76, z]);
    out.forEach((a, i) => {
      const p = pos[i % pos.length], d = a.dims || [2, 2, 2], fit = Math.max(2.5, Math.min(9, Math.max(d[0], d[1], d[2]))), h = hashOf(a.id);
      addSlot(slotRoot, a, "yard", p[0] + ((h % 7) - 3) * 0.4, p[1] + (((h >> 3) % 7) - 3) * 0.4, 0, ((h % 100) / 100 - 0.5) * 1.2, fit);
    });
    // Wege
    const pm = M(0x2c3a40, { roughness: 1 });
    staticPath(pm);
  }
  function staticPath(pm) {
    scene.remove(staticG); staticG = new THREE.Group(); scene.add(staticG);
    const p = (x, z, w, d) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.02, d), pm); m.position.set(x, -0.29, z); m.receiveShadow = true; staticG.add(m); };
    p(GX / 2 - 0.5, (rowsN * GZ) / 2 - 8, 3.2, rowsN * GZ + 8); p(GX * 1.5 + 8, 2, GX + 14, 3.2); p(GX / 2 - 0.5, -6.4, 40, 2.4);
  }

  /* ---------- Lazy-Loading nach Abstand ---------- */
  let acc = 0;
  function updateSlots(dt, fx, fz) {
    acc += dt; for (const s of slots) { if (s.pop !== undefined && s.obj) { s.pop += dt; const k = Math.min(1, s.pop / 0.5); s.obj.scale.setScalar(Math.max(0.01, 1 - Math.pow(1 - k, 3) + (k < 1 ? Math.sin(k * Math.PI) * 0.1 : 0))); if (k >= 1) { s.obj.scale.setScalar(1); s.pop = undefined; } } if (s.ph.visible) s.ph.rotation.y = Math.atan2(camera.position.x - (s.x), camera.position.z - (s.z)); }
    if (acc < 0.4) return; acc = 0;
    let loading = slots.filter((s) => s.state === "loading").length;
    const need = []; for (const s of slots) { const d = Math.hypot(s.x - fx, s.z - fz), R = s.kind === "lager" ? 30 : 50;
      if (d > R + 14 && s.state === "loaded") unloadSlot(s); else if (d < R && s.state === "idle") need.push([d, s]); }
    need.sort((p, q) => p[0] - q[0]); for (const [, s] of need) { if (loading >= 2) break; loadSlot(s); loading++; }
  }

  /* ---------- Boss ---------- */
  const boss = makeBot({ id: "boss", color: 0x1f2937 });
  { const u = boss.userData; u.head.add(box(0.95, 0.17, 0.05, M(0x05070d), 0, 0.1, 0.44, false)); u.body.add(box(0.15, 0.55, 0.05, M(0xdc2626), 0, 0.12, 0.31, false)); boss.traverse((o) => { o.userData.boss = true; }); u.armL.rotation.x = u.armR.rotation.x = 0.05; u.zzz.visible = false; }
  const bossLab = sprite(1.6, 0.56, canvasTex(256, 90, (g, W, H) => { rr(g, 4, 4, W - 8, H - 8, 16); g.fillStyle = "rgba(220,38,38,.95)"; g.fill(); g.fillStyle = "#fff"; g.font = "800 46px system-ui"; g.textAlign = "center"; g.fillText("BOSS", W / 2, 60); }).t);
  bossLab.position.set(0, 3.3, 0); boss.add(bossLab); scene.add(boss);

  /* ---------- First Person ---------- */
  const fp = { on: false, x: GX / 2 - 0.5, z: -8.1, yaw: Math.PI, pitch: 0, keys: new Set(), mx: 0, mz: 0, lookX: 0, lookY: 0, look: null, locked: false };
  const coarse = matchMedia("(pointer: coarse)").matches;
  wrap.insertAdjacentHTML("beforeend", `
    <div class="fp-hud" id="fp-hud" hidden>
      <div class="fp-cross"></div><div class="fp-name" id="fp-name" hidden></div>
      <button class="fp-exit" id="fp-exit">✕ Boss-Modus beenden</button>
      <div class="fp-hint" id="fp-hint">${coarse ? "Links: laufen · Rechts ziehen: umsehen · Tippen auf Objekt: Info" : "WASD laufen · Shift rennen · Maus umsehen (Klick = Maus fangen) · E oder Klick auf Objekt: Info · Esc: Maus lösen"}</div>
      <div class="fp-joy" id="fp-joy" ${coarse ? "" : "hidden"}><i id="fp-knob"></i></div>
      <div class="fp-look" id="fp-look" ${coarse ? "" : "hidden"}></div>
      <div class="fp-card" id="fp-card" hidden></div>
    </div>`);
  const hud = $("fp-hud"); let hintT = 0;
  function setFP(on) {
    fp.on = on; hud.hidden = !on; boss.visible = !on; $("fp-card").hidden = true;
    if (on) { camera.rotation.order = "YXZ"; camera.fov = 70; camera.updateProjectionMatrix(); cam.goal = null; if (!coarse) canvas.requestPointerLock?.(); }
    if (on) { clearTimeout(hintT); $("fp-hint").style.opacity = 1; hintT = setTimeout(() => ($("fp-hint").style.opacity = 0), 9000); }
    else { unfade([scene]); camera.fov = 38; camera.updateProjectionMatrix(); camera.rotation.order = "XYZ"; document.exitPointerLock?.(); fp.keys.clear(); fp.mx = fp.mz = 0; }
    document.dispatchEvent(new CustomEvent("o3-fp", { detail: on }));
  }
  $("fp-exit").addEventListener("click", () => setFP(false));
  addEventListener("keydown", (e) => { if (!fp.on) return; const k = e.key.toLowerCase(); if (["w", "a", "s", "d", "shift", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(k)) { fp.keys.add(k); e.preventDefault(); } if (k === "e") openLook(); });
  addEventListener("keyup", (e) => fp.keys.delete(e.key.toLowerCase()));
  document.addEventListener("pointerlockchange", () => { fp.locked = document.pointerLockElement === canvas; });
  canvas.addEventListener("click", () => { if (!fp.on || coarse) return; if (!fp.locked) canvas.requestPointerLock?.(); else openLook(); });
  addEventListener("mousemove", (e) => { if (fp.on && fp.locked) { fp.yaw -= e.movementX * 0.0022; fp.pitch = Math.max(-1.2, Math.min(1.2, fp.pitch - e.movementY * 0.0022)); } });
  // Touch: Joystick links, Umsehen rechts
  const joy = $("fp-joy"), knob = $("fp-knob"), lookz = $("fp-look"); let jp = null, lp = null, lmoved = 0;
  joy.addEventListener("pointerdown", (e) => { jp = { id: e.pointerId }; joy.setPointerCapture(e.pointerId); joyMove(e); });
  joy.addEventListener("pointermove", (e) => { if (jp) joyMove(e); });
  const joyEnd = () => { jp = null; fp.mx = fp.mz = 0; knob.style.transform = ""; };
  joy.addEventListener("pointerup", joyEnd); joy.addEventListener("pointercancel", joyEnd);
  function joyMove(e) { const b = joy.getBoundingClientRect(), dx = e.clientX - (b.left + b.width / 2), dy = e.clientY - (b.top + b.height / 2), r = b.width / 2, l = Math.min(1, Math.hypot(dx, dy) / r), a = Math.atan2(dy, dx); fp.mx = Math.cos(a) * l; fp.mz = Math.sin(a) * l; knob.style.transform = `translate(${Math.cos(a) * l * r * 0.6}px,${Math.sin(a) * l * r * 0.6}px)`; }
  lookz.addEventListener("pointerdown", (e) => { lp = { x: e.clientX, y: e.clientY }; lmoved = 0; lookz.setPointerCapture(e.pointerId); });
  lookz.addEventListener("pointermove", (e) => { if (!lp) return; const dx = e.clientX - lp.x, dy = e.clientY - lp.y; lp = { x: e.clientX, y: e.clientY }; lmoved += Math.abs(dx) + Math.abs(dy); fp.yaw -= dx * 0.005; fp.pitch = Math.max(-1.2, Math.min(1.2, fp.pitch - dy * 0.004)); });
  lookz.addEventListener("pointerup", () => { if (lmoved < 8) openLook(); lp = null; });
  function openLook() {
    const a = fp.look, card = $("fp-card"); if (!a) { card.hidden = true; return; }
    card.hidden = false; card.innerHTML = `<b>${esc(a.name)}</b> <i>${esc(a.category)}</i><p>${esc(a.description || "")}</p><small>${a.tris ? a.tris.toLocaleString("de-DE") + " Tris" : ""}${a.score ? " · ★" + a.score : ""} · von der Agentur erzeugt</small><div><a href="./#${esc(a.id)}" target="_blank" rel="noopener">Galerie</a><button id="fp-card-x">Schließen</button></div>`;
    $("fp-card-x").onclick = () => (card.hidden = true);
  }
  const ray = new THREE.Raycaster(); ray.far = 14; let lookT = 0; const centre = new THREE.Vector2(0, 0);
  function updateLook(dt, roots) {
    lookT += dt; if (lookT < 0.2) return; lookT = 0; ray.setFromCamera(centre, camera);
    const hits = ray.intersectObjects(roots, true).find((h) => h.object.userData.asset); fp.look = hits ? hits.object.userData.asset : null;
    const n = $("fp-name"); n.hidden = !fp.look; if (fp.look) n.textContent = `${fp.look.name} · ${fp.look.category}${coarse ? "" : "  (E)"}`;
  }
  function updateFP(dt, roots) {
    const f = (fp.keys.has("w") || fp.keys.has("arrowup") ? 1 : 0) - (fp.keys.has("s") || fp.keys.has("arrowdown") ? 1 : 0), r = (fp.keys.has("d") ? 1 : 0) - (fp.keys.has("a") ? 1 : 0);
    if (fp.keys.has("arrowleft")) fp.yaw += dt * 1.8; if (fp.keys.has("arrowright")) fp.yaw -= dt * 1.8;
    let mf = f - fp.mz, mr = r + fp.mx; const len = Math.hypot(mf, mr); if (len > 1) { mf /= len; mr /= len; }
    const sp = (fp.keys.has("shift") ? 7 : 3.8) * dt, sy = Math.sin(fp.yaw), cy = Math.cos(fp.yaw);
    const dx = (-sy * mf + cy * mr) * sp, dz = (-cy * mf - sy * mr) * sp;
    const stuck = hit(fp.x, fp.z, 0.4);   // steckt man (noch) in einem Hindernis, darf man sich frei bewegen
    if (stuck || !hit(fp.x + dx, fp.z, 0.4)) fp.x += dx; if (stuck || !hit(fp.x, fp.z + dz, 0.4)) fp.z += dz;
    camera.position.set(fp.x, 1.7 + Math.sin(performance.now() / 160) * 0.025 * Math.min(1, Math.hypot(mf, mr)), fp.z); camera.rotation.set(fp.pitch, fp.yaw, 0);
    updateLook(dt, roots);
    fade += dt; if (fade > 0.3) { fade = 0; for (const r of roots) r.traverse((o) => { if (o.isSprite && o.renderOrder === 20) { const d = Math.hypot(o.getWorldPosition(tmp).x - fp.x, tmp.z - fp.z); o.material.opacity = d < 13 ? 1 : 0; } }); }
  }
  let fade = 0; const tmp = new THREE.Vector3();
  function unfade(roots) { for (const r of roots) r.traverse((o) => { if (o.isSprite && o.renderOrder === 20) o.material.opacity = 1; }); }

  return {
    acquire, release, placed, fp, setFP, addCol, resetCols() { colsMain = []; },
    setCatalog(cat) { catalog = cat; buildSlots(); },
    setLayout(n) { rowsN = n; if (catalog) buildSlots(); else staticPath(M(0x2c3a40, { roughness: 1 })); },
    get lager() { return lager; },
    get roots() { return [slotRoot]; },
    update(dt, roots) {
      const fx = fp.on ? fp.x : cam.tx, fz = fp.on ? fp.z : cam.tz; updateSlots(dt, fx, fz);
      boss.position.set(fp.x, 0, fp.z); boss.rotation.y = fp.yaw + Math.PI; boss.userData.head.rotation.y = Math.sin(performance.now() / 1500) * 0.3;
      if (fp.on) updateFP(dt, roots);
      return fp.on;
    },
    isLoaded() { return slots.filter((s) => s.state === "loaded").length + "/" + slots.length; },
  };
}
