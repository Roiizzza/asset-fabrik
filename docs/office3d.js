/* Asset-Fabrik: Büro in 3D (three.js). Live-Daten: live.json (Branch "live") + status.json. */
import * as THREE from "three";
import { initWorld } from "./office-world.js";

const $ = (id) => document.getElementById(id);
const root = $("office");
if (root) boot();

function boot() {
  const REPO = (() => {
    const m = location.hostname.match(/^(.+)\.github\.io$/), r = location.pathname.split("/").filter(Boolean)[0];
    return m && r ? `${m[1]}/${r}` : "Roiizzza/asset-fabrik";
  })();
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  /* ---------- Rollen, Namen, Räume ---------- */
  const ROLES = [
    { id: "ida", role: "Ideen & Prompts", model: "Nemotron 3 Ultra", color: 0xf59e0b, about: "Denkt sich Asset-Ideen aus, schreibt die kurzen TRELLIS-Prompts und verbessert sie, wenn die Prüfung etwas auszusetzen hat." },
    { id: "flo", role: "Konzeptbilder", model: "FLUX.2 klein", color: 0xec4899, about: "Malt das Konzeptbild zu jedem Asset. Es ist die Referenz für Analyse und Prüfung." },
    { id: "vera", role: "Analyse & Prüfung", model: "Nemotron 3.5 Super VL", color: 0x14b8a6, about: "Sieht sich Konzeptbild und 3D-Modell von allen Seiten an, vergibt Noten und schreibt Korrekturen." },
    { id: "trixie", role: "3D-Modelle", model: "Microsoft TRELLIS", color: 0x8b5cf6, about: "Formt aus dem Prompt das 3D-Modell. Der Server steht bei NVIDIA und ist manchmal überlastet, dann heißt es warten." },
  ];
  const GUEST = { id: "kimi", role: "Reserve (Blender-Skripte)", model: "Kimi K3.1 Pro", color: 0x94a3b8, about: "Springt nur ein, wenn das Blender-Skript als Reserve gebraucht wird. Sonst schläft die Reserve auf der Bank." };
  const NAMES = [
    ["Mila", "Juri", "Nora", "Taro", "Pelle"], ["Otto", "Lena", "Piet", "Greta", "Rudi"], ["Zoe", "Emil", "Hanna", "Bruno", "Fips"], ["Leo", "Ayla", "Finn", "Rosa", "Mo"],
    ["Sami", "Ella", "Kuno", "Tilda", "Lui"], ["Ines", "Jonas", "Mara", "Oskar", "Kai"], ["Vito", "Lotte", "Egon", "Yara", "Nils"], ["Wanda", "Hugo", "Elif", "Anton", "Bo"],
  ];
  const MIN_ROOMS = 4, letter = (i) => String.fromCharCode(65 + i);
  const makeRoom = (i) => {
    const nm = NAMES[i % NAMES.length], sfx = i >= NAMES.length ? ` ${Math.floor(i / NAMES.length) + 1}` : "";
    const th = (state.status?.themes || []).find((x) => x.slot === letter(i));
    return { slot: letter(i), title: th ? th.name : "Allrounder", sub: `Raum ${letter(i)}` + (th ? ` · ${th.assets} Assets im Paket` : " · gemischt"), staff: [...ROLES, GUEST].map((r, k) => ({ ...r, name: nm[k] + sfx, key: `${letter(i)}:${r.id}` })) };
  };
  const IDEA_ROOM = { slot: "ideas", title: "Ideenlabor", sub: "Aufträge & neue Ideen", small: true, staff: [{ ...ROLES[0], name: "Sven", key: "ideas:ida" }] };
  const IDLE = { ida: "sortiert Ideenzettel", flo: "skizziert nur so", vera: "putzt die Brille", trixie: "dreht einen Würfel", kimi: "schläft auf der Bank" };

  const state = { live: null, status: null, seenLog: new Set(), firstLog: true, liveNote: "", sel: null, focus: "all" };
  let rooms = [];

  /* ---------- HTML-Gerüst ---------- */
  root.innerHTML = `
    <div class="of-head">
      <div><h2>Das Büro <button id="of-leave" class="of-leave">✕ Büro verlassen</button></h2><p class="of-sub">Ein Raum pro Worker mit eigenem Team. Ziehen = drehen, Mausrad, Pinch oder ＋/− = zoomen, Doppelklick auf eine Figur = ranzoomen, Klick = Details.</p></div>
      <div class="of-hud" id="of-hud"></div>
    </div>
    <div class="o3-bar" id="o3-bar"></div>
    <div class="o3-wrap" id="o3-wrap"><canvas id="o3-canvas"></canvas><div class="o3-toast" id="o3-toast"></div><div class="o3-nogl" id="o3-nogl" hidden>Dein Browser kann kein WebGL. Die 3D-Ansicht braucht es.</div></div>
    <div class="of-info" id="of-info" hidden></div>
    <p class="of-foot" id="of-foot"></p>`;

  $("of-leave").addEventListener("click", () => { world?.fp?.on && world.setFP(false); document.dispatchEvent(new Event("office-leave")); });
  document.addEventListener("o3-fp", (e) => root.classList.toggle("fpmode", e.detail));
  const wrap = $("o3-wrap"), canvas = $("o3-canvas");
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false }); } catch (e) { $("o3-nogl").hidden = false; return; }
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, 2, 0.1, 400);
  const amb = new THREE.HemisphereLight(0xffffff, 0x5a6490, 1.5); scene.add(amb);
  const sun = new THREE.DirectionalLight(0xffffff, 1.5); sun.position.set(14, 30, 24); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 100 }); scene.add(sun);

  /* ---------- Helfer ---------- */
  const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, metalness: 0.05, ...o });
  const box = (w, h, d, mat, x = 0, y = 0, z = 0, shadow = true) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = shadow; m.receiveShadow = true; return m; };
  function canvasTex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return { c, g, t }; }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function wrapText(g, text, maxW) { const words = String(text).split(" "), lines = []; let cur = ""; for (const w of words) { const t = cur ? cur + " " + w : w; if (g.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; } if (cur) lines.push(cur); return lines; }
  function sprite(w, h, tex) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false })); s.scale.set(w, h, 1); s.renderOrder = 20; return s; }

  function labelSprite(name, role, color) {
    const { t } = canvasTex(320, 112, (g, w, h) => {
      g.clearRect(0, 0, w, h); rr(g, 4, 4, w - 8, h - 8, 18); g.fillStyle = "rgba(226,232,240,.96)"; g.fill();
      g.fillStyle = "#" + color.toString(16).padStart(6, "0"); rr(g, 4, 4, 14, h - 8, 7); g.fill();
      g.fillStyle = "#0f172a"; g.font = "700 40px system-ui,sans-serif"; g.textAlign = "center"; g.fillText(name, w / 2 + 6, 52);
      g.fillStyle = "#475569"; g.font = "24px system-ui,sans-serif"; g.fillText(role, w / 2 + 6, 88);
    });
    return sprite(2.3, 0.8, t);
  }
  const bubbleSprite = () => { const cv = canvasTex(512, 224, () => {}); const s = sprite(3.1, 1.36, cv.t); s.userData = { cv, text: "" }; s.visible = false; return s; };
  function paintBubble(s, mode, task, asset, meta) {
    const sig = [mode, task, asset, meta].join("|"); if (s.userData.text === sig) return; s.userData.text = sig;
    const { g, c, t } = s.userData.cv, w = c.width, h = c.height; g.clearRect(0, 0, w, h);
    const bad = mode === "waiting";
    rr(g, 6, 6, w - 12, h - 34, 22); g.fillStyle = bad ? "#fee2e2" : "#ffffff"; g.fill(); g.lineWidth = 5; g.strokeStyle = bad ? "#7f1d1d" : "#11162a"; g.stroke();
    g.beginPath(); g.moveTo(w / 2 - 16, h - 30); g.lineTo(w / 2, h - 4); g.lineTo(w / 2 + 16, h - 30); g.closePath(); g.fillStyle = bad ? "#fee2e2" : "#fff"; g.fill(); g.stroke();
    g.textAlign = "center"; g.fillStyle = "#334155"; g.font = "28px system-ui,sans-serif";
    const tl = wrapText(g, task, w - 50).slice(0, 2); tl.forEach((l, i) => g.fillText(l, w / 2, 44 + i * 32));
    g.fillStyle = "#7c3aed"; g.font = "700 32px system-ui,sans-serif"; let a = asset; while (g.measureText(a).width > w - 40 && a.length > 6) a = a.slice(0, -2); if (a !== asset) a += "…";
    g.fillText(a, w / 2, 50 + tl.length * 32 + 6);
    g.fillStyle = "#64748b"; g.font = "24px system-ui,sans-serif"; g.fillText(meta, w / 2, 50 + tl.length * 32 + 40);
    t.needsUpdate = true;
  }

  /* ---------- Figur ---------- */
  const zzzTex = canvasTex(128, 128, (g) => { g.font = "800 70px system-ui"; g.fillStyle = "#e2e8f0"; g.strokeStyle = "#1e293b"; g.lineWidth = 8; g.strokeText("Z", 20, 100); g.fillText("Z", 20, 100); }).t;
  function makeBot(def) {
    const swap = [], col = def.color, g = new THREE.Group(), mat = M(col), dark = M(0x10141f, { roughness: 0.4 });
    const body = box(0.9, 0.95, 0.6, mat, 0, 1.0, 0); body.add(box(0.5, 0.25, 0.04, M(0x000000, { transparent: true, opacity: 0.25 }), 0, 0.1, 0.31, false));
    const head = new THREE.Group(); head.position.set(0, 1.95, 0);
    head.add(box(1.05, 0.8, 0.8, mat, 0, 0, 0)); head.add(box(0.85, 0.55, 0.05, dark, 0, 0.02, 0.4, false));
    const eyeMat = new THREE.MeshStandardMaterial({ color: 0x7cf0c9, emissive: 0x7cf0c9, emissiveIntensity: 1.4 });
    const eyeL = box(0.18, 0.22, 0.05, eyeMat, -0.22, 0.08, 0.43, false), eyeR = box(0.18, 0.22, 0.05, eyeMat, 0.22, 0.08, 0.43, false); head.add(eyeL, eyeR);
    const mouth = box(0.3, 0.05, 0.05, eyeMat, 0, -0.17, 0.43, false); head.add(mouth);
    head.add(box(0.05, 0.3, 0.05, M(0xcbd5e1), 0, 0.55, 0, false));
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 12), new THREE.MeshStandardMaterial({ color: 0xfde047, emissive: 0xfde047, emissiveIntensity: 0.6 })); tip.position.set(0, 0.72, 0); head.add(tip);
    // Zubehör je Rolle
    if (def.id === "trixie") { const h = new THREE.Mesh(new THREE.SphereGeometry(0.58, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), M(0xfacc15)); h.position.y = 0.38; head.add(h, box(1.3, 0.07, 0.95, M(0xeab308), 0, 0.38, 0.05, false)); }
    if (def.id === "flo") { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.13, 24), M(0x9d174d)); b.position.set(-0.1, 0.46, 0); b.rotation.z = 0.12; head.add(b); const k = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 8), M(0x9d174d)); k.position.set(-0.12, 0.56, 0); head.add(k); swap.push(b, k); }
    if (def.id === "vera") for (const sx of [-0.22, 0.22]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.03, 8, 20), M(0xe2e8f0)); r.position.set(sx, 0.08, 0.45); head.add(r); swap.push(r); }
    if (def.id === "ida") { const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 16), new THREE.MeshStandardMaterial({ color: 0xfde047, emissive: 0xfacc15, emissiveIntensity: 0.3, transparent: true, opacity: 0.95 })); bulb.position.set(0, 0.98, 0); head.add(bulb); g.userData.bulb = bulb; head.remove(tip); }
    if (def.id === "kimi") { const c1 = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.05, 8, 16, Math.PI * 1.4), M(0xe2e8f0)); c1.position.set(0.15, 0.78, 0); head.add(c1); }
    const mkArm = (sx) => { const p = new THREE.Group(); p.position.set(sx * 0.58, 1.38, 0.05); p.add(box(0.22, 0.75, 0.22, mat, 0, -0.34, 0)); p.add(box(0.26, 0.2, 0.26, M(0xe2e8f0), 0, -0.76, 0, false)); p.rotation.x = -1.15; return p; };
    const armL = mkArm(-1), armR = mkArm(1);
    const zzz = new THREE.Group(); for (let i = 0; i < 2; i++) { const z = sprite(0.5 + i * 0.25, 0.5 + i * 0.25, zzzTex); z.position.set(0.7 + i * 0.35, 2.65 + i * 0.5, 0.2); zzz.add(z); }
    const sweat = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 10), new THREE.MeshStandardMaterial({ color: 0x7dd3fc, emissive: 0x38bdf8, emissiveIntensity: 0.5 })); sweat.scale.set(0.8, 1.2, 0.8); sweat.visible = false;
    g.add(body, head, armL, armR, zzz, sweat);
    g.userData = { ...g.userData, swap, head, armL, armR, eyeL, eyeR, mouth, zzz, sweat, eyeMat, tip, body, seed: Math.random() * 10 };
    return g;
  }

  /* ---------- Raum ---------- */
  const RW = 14, RD = 10, WALL_H = 3.4;
  const floorMat = M(0x3c4260), wallMat = M(0x2d3552), trimMat = M(0x232a42), woodMat = M(0x7c5a3c), woodDark = M(0x5a3f28);
  function makeDesk() {
    const d = new THREE.Group();
    d.add(box(2.3, 0.14, 1.2, woodMat, 0, 0.95, 0)); d.add(box(2.1, 0.5, 0.06, woodDark, 0, 0.62, 0.55));
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) d.add(box(0.1, 0.9, 0.1, woodDark, sx * 1.05, 0.45, sz * 0.5));
    return d;
  }
  function makeMonitor(color) {
    const m = new THREE.Group(); m.add(box(1.0, 0.7, 0.08, M(0xcbd5e1), 0, 0.5, 0)); m.add(box(0.12, 0.25, 0.12, M(0x94a3b8), 0, 0.12, 0));
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.88, 0.58), new THREE.MeshStandardMaterial({ color: 0x0b1020, emissive: color, emissiveIntensity: 0.15 })); scr.position.set(0, 0.5, 0.045); m.add(scr); m.userData.scr = scr;
    return m;
  }
  function textPlane(w, h, px, draw) { const { t, g, c } = canvasTex(px, Math.round(px * h / w), draw); const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true })); p.userData = { g, c, t }; return p; }

  function buildRoom(r, pos) {
    const g = new THREE.Group(); g.position.copy(pos);
    const w = r.small ? 7 : RW;
    g.add(box(w, 0.3, RD, floorMat, 0, -0.15, 0)); g.children[0].castShadow = false;
    // Parkett-Linien
    for (let i = 1; i < w; i += 2) g.add(box(0.04, 0.01, RD, M(0x343a56), -w / 2 + i, 0.01, 0, false));
    g.add(box(w, WALL_H, 0.3, wallMat, 0, WALL_H / 2, -RD / 2 + 0.15)); g.add(box(w, 0.25, 0.34, trimMat, 0, 0.12, -RD / 2 + 0.17));
    g.add(box(0.3, WALL_H, RD, wallMat, -w / 2 + 0.15, WALL_H / 2, 0)); g.add(box(0.34, 0.25, RD, trimMat, -w / 2 + 0.17, 0.12, 0));
    const sign = textPlane(4.6, 1.15, 768, (gg, W, H) => { gg.fillStyle = "#e2e8f0"; rr(gg, 4, 4, W - 8, H - 8, 28); gg.fill(); gg.fillStyle = "#1e293b"; let fs = 92; gg.font = `800 ${fs}px system-ui`; while (gg.measureText(r.title).width > W - 50 && fs > 40) { fs -= 4; gg.font = `800 ${fs}px system-ui`; } gg.textAlign = "center"; gg.fillText(r.title, W / 2, H * 0.55); gg.fillStyle = "#64748b"; gg.font = "600 40px system-ui"; gg.fillText(r.sub || "", W / 2, H * 0.88); });
    sign.position.set(-w / 2 + 3.2, 2.45, -RD / 2 + 0.32); g.add(sign);
    if (!r.small) {
      g.add(box(1.5, 2.6, 0.1, woodDark, 5.6, 1.3, -RD / 2 + 0.33)); g.add(box(1.2, 2.3, 0.1, woodMat, 5.6, 1.2, -RD / 2 + 0.4)); const knob = new THREE.Mesh(new THREE.SphereGeometry(0.07), M(0xfde047)); knob.position.set(6.0, 1.2, -RD / 2 + 0.5); g.add(knob);
      const bench = new THREE.Group(); bench.add(box(2.6, 0.3, 1.1, M(0x475569), 0, 0.5, 0), box(2.6, 0.7, 0.25, M(0x475569), 0, 0.95, -0.5), box(0.12, 0.5, 0.9, woodDark, -1.15, 0.25, 0), box(0.12, 0.5, 0.9, woodDark, 1.15, 0.25, 0)); bench.position.set(4.6, 0, 1.9); bench.rotation.y = -0.35; g.add(bench);
      r.benchPos = new THREE.Vector3(4.6, 0, 1.9);
    }
    // Pflanze
    const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.24, 0.5, 12), M(0x92400e)); pot.position.set(w / 2 - 0.7, 0.25, -RD / 2 + 1); pot.castShadow = true; g.add(pot);
    for (let i = 0; i < 5; i++) { const l = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.9, 6), M(0x22c55e)); l.position.set(w / 2 - 0.7 + Math.cos(i * 1.3) * 0.15, 0.95, -RD / 2 + 1 + Math.sin(i * 1.3) * 0.15); l.rotation.set(Math.sin(i * 1.3) * 0.4, 0, -Math.cos(i * 1.3) * 0.4); g.add(l); }
    // Personal
    r.nodes = {};
    const xs = r.small ? [0] : [-4.2, -1.4, 1.4, 4.2].map((x) => x - 0.9);
    const stf = r.staff.filter((s) => s.id !== "kimi");
    stf.forEach((s, i) => {
      const x = xs[i], z = -2.4, desk = makeDesk(); desk.position.set(x, 0, z + 1.0); g.add(desk);
      const mon = makeMonitor(s.color); mon.position.set(x + 0.7, 1.02, z + 0.95); mon.rotation.y = -0.45; g.add(mon);
      const keyb = box(0.7, 0.05, 0.26, M(0x475569), x - 0.3, 1.04, z + 1.35, false); g.add(keyb);
      const bot = makeBot(s); bot.position.set(x, 0, z); g.add(bot);
      const bub = bubbleSprite(); bub.position.set(x, 3.75 + (i % 2) * 0.95, z); g.add(bub);
      const lab = labelSprite(s.name, s.role, s.color); lab.position.set(x, 0.55, z + 2.4); g.add(lab);
      const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.05, 32), new THREE.MeshBasicMaterial({ color: 0xfde047, side: THREE.DoubleSide, transparent: true, opacity: 0.9 })); ring.rotation.x = -Math.PI / 2; ring.position.set(x, 0.03, z + 0.3); ring.visible = false; g.add(ring);
      bot.traverse((o) => { o.userData.key = s.key; }); bot.userData.key = s.key; desk.traverse((o) => { o.userData.key = s.key; }); lab.userData.key = s.key;
      r.nodes[s.key] = { bot, bub, lab, ring, mon, x, z, def: s };
    });
    const k = r.staff.find((s) => s.id === "kimi");
    if (k) {
      const bot = makeBot(k); bot.scale.setScalar(0.85); bot.position.set(4.6, 0.55, 1.9); bot.rotation.y = -0.35; g.add(bot);
      const bub = bubbleSprite(); bub.position.set(4.6, 4.2, 1.9); g.add(bub);
      const lab = labelSprite(k.name, k.role, k.color); lab.position.set(4.7, 0.5, 3.6); lab.scale.multiplyScalar(0.9); g.add(lab);
      const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.05, 32), new THREE.MeshBasicMaterial({ color: 0xfde047, side: THREE.DoubleSide, transparent: true })); ring.rotation.x = -Math.PI / 2; ring.position.set(4.6, 0.03, 2.2); ring.visible = false; g.add(ring);
      bot.traverse((o) => { o.userData.key = k.key; }); lab.userData.key = k.key;
      r.nodes[k.key] = { bot, bub, lab, ring, def: k, guest: true };
    }
    r.group = g; r.center = pos.clone(); r.w = w;
    return g;
  }

  /* ---------- Lobby ---------- */
  const lobby = { group: null };
  function buildLobby(pos, width) {
    const g = new THREE.Group(); g.position.copy(pos); const D = 8;
    g.add(box(width, 0.3, D, M(0x3a4160), 0, -0.15, 0)); g.children[0].castShadow = false;
    g.add(box(width, 4, 0.3, wallMat, 0, 2, -D / 2 + 0.15)); g.add(box(width, 0.25, 0.34, trimMat, 0, 0.12, -D / 2 + 0.17));
    // Fenster
    const skyTex = canvasTex(256, 192, () => {}); const win = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 2.7), new THREE.MeshBasicMaterial({ map: skyTex.t })); win.position.set(-width / 2 + 3, 2.2, -D / 2 + 0.32); g.add(win);
    g.add(box(3.9, 0.15, 0.12, M(0xe2e8f0), -width / 2 + 3, 3.6, -D / 2 + 0.33, false), box(3.9, 0.15, 0.12, M(0xe2e8f0), -width / 2 + 3, 0.85, -D / 2 + 0.33, false), box(0.15, 2.9, 0.12, M(0xe2e8f0), -width / 2 + 1.2, 2.2, -D / 2 + 0.33, false), box(0.15, 2.9, 0.12, M(0xe2e8f0), -width / 2 + 4.8, 2.2, -D / 2 + 0.33, false), box(0.1, 2.7, 0.12, M(0xe2e8f0), -width / 2 + 3, 2.2, -D / 2 + 0.33, false));
    // Whiteboard
    const wb = textPlane(5.2, 2.6, 1024, () => {}); wb.position.set(-width / 2 + 8.2, 2.2, -D / 2 + 0.33); g.add(box(5.5, 2.9, 0.1, M(0xcbd5e1), -width / 2 + 8.2, 2.2, -D / 2 + 0.25, false), wb);
    // Uhr
    const clk = textPlane(1.8, 1.8, 256, () => {}); clk.position.set(-width / 2 + 12.2, 2.4, -D / 2 + 0.33); g.add(clk);
    // Poster
    const po = textPlane(3.4, 2.6, 512, () => {}); po.position.set(-width / 2 + 15.4, 2.3, -D / 2 + 0.33); g.add(box(3.6, 2.8, 0.1, M(0x475569), -width / 2 + 15.4, 2.3, -D / 2 + 0.28, false), po);
    // Server
    const rack = new THREE.Group(); rack.position.set(width / 2 - 3.2, 0, -D / 2 + 1.1);
    rack.add(box(2.2, 3.6, 1.4, M(0x1f2937), 0, 1.8, 0)); const leds = [];
    for (let i = 0; i < 5; i++) { rack.add(box(1.9, 0.5, 0.05, M(0x111827), 0, 0.5 + i * 0.64, 0.72, false)); const l = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.06), new THREE.MeshStandardMaterial({ color: 0x22c55e, emissive: 0x22c55e, emissiveIntensity: 1.2 })); l.position.set(0.75, 0.5 + i * 0.64, 0.76); rack.add(l); leds.push(l); rack.add(box(1.0, 0.06, 0.05, M(0x374151), -0.3, 0.5 + i * 0.64, 0.76, false)); }
    g.add(rack); const rl = textPlane(2.6, 0.6, 512, (gg, W, H) => { gg.fillStyle = "#cbd5e1"; gg.font = "600 52px system-ui"; gg.textAlign = "center"; gg.fillText("TRELLIS-Server (NVIDIA)", W / 2, H * 0.7); }); rl.position.set(width / 2 - 3.2, 4.0, -D / 2 + 0.34); g.add(rl);
    // Band
    const beltW = 16; const belt = new THREE.Group(); belt.position.set(-2, 0, 1.6); belt.add(box(beltW, 0.5, 1.7, M(0x1f2937), 0, 0.45, 0), box(beltW, 0.06, 1.1, M(0x374151), 0, 0.73, 0, false));
    const bl = textPlane(4.5, 0.5, 512, (gg, W, H) => { gg.fillStyle = "#94a3b8"; gg.font = "600 44px system-ui"; gg.fillText("AUSGABE: neueste Assets", 6, H * 0.75); }); bl.position.set(-beltW / 2 + 2.4, 0.95, 1.0); belt.add(bl);
    g.add(belt);
    const items = new THREE.Group(); items.position.set(0, 1.15, 0); belt.add(items);
    lobby.group = g; Object.assign(lobby, { win, skyTex, wb, clk, po, leds, items, beltW, width, belt, pos });
    return g;
  }
  function paintSky(dusk, day, tt) {
    const { g, t } = lobby.skyTex, W = 256, H = 192, top = mix(0x0b1230, 0x5aa9ff, dusk), bot = mix(0x1e2a4a, 0xbfe3ff, dusk);
    const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, top); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    if (day) { const a = Math.min(1, Math.max(0, (tt - 6.5) / 13)); g.fillStyle = "#fde047"; g.beginPath(); g.arc(30 + a * 196, 150 - Math.sin(a * Math.PI) * 100, 15, 0, 7); g.fill(); }
    else { g.fillStyle = "#e2e8f0"; g.beginPath(); g.arc(170, 52, 14, 0, 7); g.fill(); g.fillStyle = bot; g.beginPath(); g.arc(177, 47, 13, 0, 7); g.fill(); g.fillStyle = "#fff"; for (let i = 0; i < 24; i++) g.fillRect((i * 97) % 250, (i * 53) % 110, 2, 2); }
    t.needsUpdate = true;
  }
  const mix = (a, b, t) => { const c = new THREE.Color(a).lerp(new THREE.Color(b), t); return "#" + c.getHexString(); };
  const berlin = () => { const p = new Intl.DateTimeFormat("de-DE", { timeZone: "Europe/Berlin", hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false }).formatToParts(new Date()); const g = (t) => +p.find((x) => x.type === t).value; return { h: g("hour") % 24, m: g("minute"), s: g("second") }; };

  function paintClock() {
    const { g, t } = lobby.clk.userData, S = 256, { h, m, s } = berlin(); g.clearRect(0, 0, S, S);
    g.fillStyle = "#e2e8f0"; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = "#f8fafc"; g.beginPath(); g.arc(128, 128, 110, 0, 7); g.fill();
    g.fillStyle = "#334155"; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.fillRect(128 + Math.sin(a) * 92 - 3, 128 - Math.cos(a) * 92 - 3, 6, 6); }
    const hand = (deg, len, wd, col) => { const a = deg * Math.PI / 180; g.strokeStyle = col; g.lineWidth = wd; g.lineCap = "round"; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.sin(a) * len, 128 - Math.cos(a) * len); g.stroke(); };
    hand(((h % 12) + m / 60) * 30, 58, 10, "#1e293b"); hand((m + s / 60) * 6, 84, 7, "#475569"); hand(s * 6, 92, 3, "#ef4444"); t.needsUpdate = true;
  }
  let lastBoard = "";
  function paintBoards() {
    const st = state.status; if (!st) return; const sig = [st.pending, st.today, st.cap].join(); if (sig === lastBoard) return; lastBoard = sig;
    { const { g, t, c } = lobby.wb.userData, W = c.width, H = c.height; g.fillStyle = "#f8fafc"; g.fillRect(0, 0, W, H); g.fillStyle = "#334155"; g.font = "700 64px system-ui"; g.textAlign = "left"; g.fillText("Warteschlange", 36, 86); g.fillStyle = "#7c3aed"; g.textAlign = "right"; g.fillText(String(st.pending), W - 36, 86);
      const cols = ["#fde68a", "#fbcfe8", "#bae6fd", "#bbf7d0", "#ddd6fe"]; for (let i = 0; i < Math.min(st.pending, 24); i++) { g.save(); g.translate(60 + (i % 8) * 118 + 50, 160 + Math.floor(i / 8) * 130 + 45); g.rotate(((i * 7) % 5 - 2) * 0.03); g.fillStyle = cols[i % 5]; g.fillRect(-50, -45, 100, 90); g.fillStyle = "rgba(0,0,0,.18)"; g.fillRect(-36, -22, 60, 6); g.fillRect(-36, -6, 72, 6); g.restore(); } t.needsUpdate = true; }
    { const { g, t, c } = lobby.po.userData, W = c.width, H = c.height; g.fillStyle = "#1e293b"; g.fillRect(0, 0, W, H); g.textAlign = "center"; g.fillStyle = "#7cf0c9"; g.font = "700 46px system-ui"; g.fillText("HEUTE FERTIG", W / 2, 80); g.fillStyle = "#fff"; g.font = "800 190px system-ui"; g.fillText(String(st.today), W / 2, 280); g.fillStyle = "#94a3b8"; g.font = "36px system-ui"; g.fillText(`von ${st.cap} möglich`, W / 2, 340);
      g.fillStyle = "#0f172a"; g.fillRect(60, 380, W - 120, 36); g.fillStyle = "#7cf0c9"; g.fillRect(60, 380, (W - 120) * Math.min(1, st.today / Math.max(1, st.cap)), 36); t.needsUpdate = true; }
  }
  const texLoader = new THREE.TextureLoader(); let beltSig = "";
  function paintBelt() {
    const st = state.status; if (!st) return; const sig = st.recent.map((r) => r.id).join(); if (sig === beltSig) return; beltSig = sig;
    while (lobby.items.children.length) { const o = lobby.items.children.pop(); o.material?.map?.dispose?.(); o.material?.dispose?.(); }
    const n = st.recent.length, gap = 2.0; lobby.itemsSpan = Math.max(n * gap, lobby.beltW);
    const make = (r, x) => { const mat = new THREE.MeshBasicMaterial({ color: 0xffffff }); texLoader.load(`assets/${r.id}/preview.webp`, (t) => { t.colorSpace = THREE.SRGBColorSpace; mat.map = t; mat.needsUpdate = true; }); const m = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.0), mat); m.position.set(x, 0.5, 0); m.userData.x0 = x; return m; };
    st.recent.forEach((r, i) => lobby.items.add(make(r, -lobby.beltW / 2 + 0.8 + i * gap)));
  }

  /* ---------- Räume anordnen ---------- */
  const COLS = 2, GX = 17, GZ = 13;
  let roomsGroup = new THREE.Group(); scene.add(roomsGroup);
  function disposeGroup(grp) { grp.traverse((o) => { o.geometry?.dispose?.(); if (o.material) { (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => { m.map?.dispose?.(); m.dispose?.(); }); } }); }
  function buildAll(n) {
    world.resetCols(); scene.remove(roomsGroup); disposeGroup(roomsGroup); roomsGroup = new THREE.Group(); scene.add(roomsGroup);
    rooms = Array.from({ length: n }, (_, i) => makeRoom(i)); rooms.push(IDEA_ROOM);
    const totalW = COLS * GX - 3;
    rooms.forEach((r, i) => { const col = i % COLS, row = Math.floor(i / COLS); roomsGroup.add(buildRoom(r, new THREE.Vector3(col * GX + (r.small ? -3.5 : 0), 0, row * GZ))); r.row = row; r.col = col; });
    const rowsN = Math.ceil(rooms.length / COLS); state.rowsN = rowsN;
    roomsGroup.add(buildLobby(new THREE.Vector3(GX / 2 - 0.5, 0, -GZ + 1.4), 32));
    for (const r of rooms) { const c = r.center, w = r.w; world.addCol(c.x, c.z - RD / 2 + 0.15, w, 0.3); world.addCol(c.x - w / 2 + 0.15, c.z, 0.3, RD); if (!r.small) world.addCol(c.x + 4.6, c.z + 1.9, 2.6, 1.1);
      for (const k in r.nodes) { const n = r.nodes[k]; if (!n.guest) world.addCol(c.x + n.x, c.z + n.z + 1.0, 2.3, 1.2); } }
    { const lx = GX / 2 - 0.5, lz = -GZ + 1.4; world.addCol(lx, lz - 3.85, 32, 0.3); world.addCol(lx + 12.8, lz - 2.9, 2.2, 1.4); world.addCol(lx - 2, lz + 1.6, 16, 1.7); world.addCol(lx - 16, lz, 0.3, 8); world.addCol(lx + 16, lz, 0.3, 8); }
    world.setLayout(rowsN);
    state.cx = GX / 2; state.cz = ((rowsN - 1) * GZ) / 2 - 2;
    buildBar(); lastBoard = ""; beltSig = ""; applyCamTarget(true); dress();
  }
  function buildBar() {
    const bar = $("o3-bar"), btns = [["all", "Übersicht"], ["lobby", "Eingangshalle"], ...rooms.map((r) => [r.slot, r.title]), ["lager", "Lager"], ["yard", "Draußen"]];
    bar.innerHTML = btns.map(([k, l]) => `<button data-focus="${k}" class="${state.focus === k ? "on" : ""}">${esc(l)}</button>`).join("") +
      `<span class="o3-sp"></span><button data-zoom="0.75" title="Hineinzoomen" aria-label="Hineinzoomen">＋</button><button data-zoom="1.33" title="Herauszoomen" aria-label="Herauszoomen">−</button><button data-boss="1" class="order">🚶 Boss-Modus</button><button data-order="1" class="order">📝 Auftrag ans Ideenlabor</button>`;
  }


  /* ---------- Objekte aus eigener Produktion (GLB aus dem Katalog) ---------- */
  let catalog = null; const byId = () => new Map((catalog?.assets || []).map((a) => [a.id, a]));
  const popIns = [];
  const loadModel = (id) => world.acquire(id);          // fest gehalten (Bueroprops)
  const placed = (tpl, spec) => world.placed(tpl, spec);
  // [Asset-ID, Ort, x, z, Hoehe, Drehung, y]
  const ROOM_PROPS = [
    ["low-poly-stylized-water-barrel", -6.1, -3.9, 0.95, 0.4], ["cartoon-chunky-treasure-chest", -5.2, -4.1, 0.55, 0.2], ["rusted-jerrycan", -6.2, -2.9, 0.5, 0.9],
    ["cartoon-chunky-trash-can", 6.3, -2.4, 0.85, 0], ["fantasy-prism-crystal-cluster", 6.1, 3.7, 1.3, 0.5], ["medieval-iron-brazier", -6.0, 2.3, 0.9, 0.3],
    ["cute-pastel-tea-chest", 2.9, 3.6, 0.45, -0.3], ["retro-arcade-bar-stool", 0.0, 3.6, 0.9, 0],
  ];
  const DESK_PROPS = { ida: ["glowing-crystal-geode", 0.3], flo: ["cute-pastel-treasure-box", 0.3], vera: ["arcade-token-dispenser", 0.42], trixie: ["medieval-carpenter-mallet", 0.4] };
  const LOBBY_PROPS = [["low-poly-stylized-award-pedestal", -0.6, -2.6, 1.9, 0], ["retro-arcade-high-score-pedestal", 3.2, -2.6, 1.2, 0], ["sci-fi-power-relay", 9.6, -2.4, 1.6, 0.3], ["sci-fi-hard-surface-ion-thruster", -12.2, -2.4, 1.5, 0.3], ["low-poly-stylized-cheese-wheel", 5.6, 1.6, 0.3, 0, 0.73]];
  const IDEA_PROPS = [["fantasy-prism-crystal-cluster", 2.6, -3.6, 1.3, 0.4], ["cute-pastel-tea-chest", -2.6, 2.6, 0.5, 0.4], ["pastel-magic-staff", 2.8, 0.2, 1.9, 0.5]];
  let dressGen = 0, propCount = 0;
  function place(grp, id, spec, node) {
    const a = byId().get(id); if (!a) return; const gen = dressGen;
    loadModel(id).then((tpl) => {
      if (!tpl || gen !== dressGen) return; const o = placed(tpl, spec); o.position.set(spec.x ?? 0, spec.y ?? 0, spec.z ?? 0);
      o.traverse((q) => { q.userData.asset = a; }); o.userData.asset = a; o.scale.setScalar(0.01); grp.add(o); popIns.push({ o, t: -Math.random() * 0.5 }); propCount++; (node ? node : grp).userData.dressed = true;
    });
  }
  function dress() {
    if (!catalog) return; const gen = ++dressGen; propCount = 0;
    const have = byId();
    for (const r of rooms) {
      if (r.small) { IDEA_PROPS.forEach(([id, x, z, h, rot]) => place(r.group, id, { x, z, h, rot })); }
      else ROOM_PROPS.forEach(([id, x, z, h, rot]) => place(r.group, id, { x, z, h, rot }));
      // auf den Schreibtischen
      for (const k in r.nodes) { const n = r.nodes[k]; if (n.guest) continue; const dp = DESK_PROPS[n.def.id]; if (dp) place(r.group, dp[0], { x: n.x - 0.8, z: n.z + 0.9, y: 1.02, h: dp[1], rot: 0.3 }); }
      // Charakter-Zubehoer
      for (const k in r.nodes) {
        const n = r.nodes[k], u = n.bot.userData, id = n.def.id;
        const acc = (aid, head, pos, spec, rot) => { if (!have.has(aid)) return; loadModel(aid).then((tpl) => { if (!tpl || gen !== dressGen) return; const o = placed(tpl, spec); o.position.copy(pos); o.rotation.y += rot || 0; o.traverse((q) => { q.userData.asset = have.get(aid); q.userData.key = n.def.key; }); (head ? u.head : n.bot).add(o); u.swap.forEach((s) => (s.visible = false)); }); };
        if (id === "flo") acc("cute-pastel-cat-ear-headband", true, new THREE.Vector3(0, 0.4, -0.02), { w: 0.66 });
        if (id === "vera") acc("cute-pastel-steampunk-goggles", true, new THREE.Vector3(-0.02, 0.1, 0.44), { w: 0.78 }, 0);
        if (id === "trixie") acc("post-apocalyptic-utility-belt", false, new THREE.Vector3(0, 0.62, 0), { w: 1.05 });
        if (id === "ida") acc("cartoon-chunky-explorer-satchel", false, new THREE.Vector3(0.62, 0.55, 0.05), { h: 0.5 }, -0.4);
      }
    }
    if (lobby.group) LOBBY_PROPS.forEach(([id, x, z, h, rot, y]) => place(lobby.group, id, { x, z, h, rot, y }));
  }
  fetch("catalog.json", { cache: "no-cache" }).then((r) => r.json()).then((c) => { catalog = c; world.setCatalog(c); dress(); }).catch(() => {});

  /* ---------- Kamera ---------- */
  const cam = { az: 0.0, pol: 1.0, dist: 40, tx: 0, ty: 0, tz: 0, goal: null };
  function focusTarget(k) {
    if (k === "lager") { const L = world.lager; return { tx: L.cx, ty: 1, tz: L.cz + 2, dist: 30, pol: 1.0 }; }
    if (k === "yard") return { tx: 14, ty: 0, tz: -36, dist: 46, pol: 0.85 };
    if (k === "lobby") return { tx: GX / 2 - 0.5, ty: 1.5, tz: -GZ + 1.8, dist: 24, pol: 1.15 };
    const r = rooms.find((x) => x.slot === k);
    if (r) return { tx: r.center.x, ty: 1.2, tz: r.center.z + 0.5, dist: r.small ? 15 : 21, pol: 1.0 };
    const rows = state.rowsN || 3; return { tx: state.cx, ty: 0, tz: state.cz + 0.5, dist: 19 + rows * 6.3, pol: 0.95 };
  }
  function applyCamTarget(snap) { const g = focusTarget(state.focus); cam.goal = { ...g, az: 0 }; if (snap) Object.assign(cam, g, { az: 0, goal: null }); }
  function placeCam() { const sp = Math.sin(cam.pol), x = cam.tx + cam.dist * sp * Math.sin(cam.az), y = cam.ty + cam.dist * Math.cos(cam.pol), z = cam.tz + cam.dist * sp * Math.cos(cam.az); camera.position.set(x, y, z); camera.lookAt(cam.tx, cam.ty, cam.tz); }
  const world = initWorld({ scene, camera, canvas, wrap, M, box, canvasTex, rr, sprite, makeBot, esc, state, GX, GZ, cam });
  const ptrs = new Map(); let drag = null, moved = 0, pinch0 = null, lastTap = { t: 0, x: 0, y: 0 };
  const clampD = (d) => Math.max(5, Math.min(120, d));
  canvas.addEventListener("pointerdown", (e) => {
    if (world.fp.on) return;
    ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY }); canvas.setPointerCapture(e.pointerId); cam.goal = null;
    if (ptrs.size === 1) { drag = { x: e.clientX, y: e.clientY, az: cam.az, pol: cam.pol }; moved = 0; }
    else if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch0 = { d: Math.hypot(a.x - b.x, a.y - b.y), dist: cam.dist }; drag = null; moved = 99; }
  });
  canvas.addEventListener("pointermove", (e) => {
    if (world.fp.on) return;
    if (!ptrs.has(e.pointerId)) return; ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (ptrs.size === 2 && pinch0) { const [a, b] = [...ptrs.values()]; cam.dist = clampD(pinch0.dist * pinch0.d / Math.max(10, Math.hypot(a.x - b.x, a.y - b.y))); return; }
    if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; moved = Math.max(moved, Math.abs(dx) + Math.abs(dy));
    cam.az = Math.max(-1.1, Math.min(1.1, drag.az - dx * 0.006)); cam.pol = Math.max(0.3, Math.min(1.45, drag.pol - dy * 0.005));
  });
  const endPtr = (e) => { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch0 = null; };
  canvas.addEventListener("pointercancel", endPtr);
  canvas.addEventListener("pointerup", (e) => {
    if (world.fp.on) return;
    const was = drag; endPtr(e); drag = null;
    if (!was || moved >= 6) return;
    const now = Date.now(), dbl = now - lastTap.t < 350 && Math.hypot(e.clientX - lastTap.x, e.clientY - lastTap.y) < 24; lastTap = { t: now, x: e.clientX, y: e.clientY };
    const hit = hitAt(e); 
    if (dbl) zoomTo(hit); else pick(hit);
  });
  canvas.addEventListener("wheel", (e) => { if (world.fp.on) return; e.preventDefault(); cam.goal = null; cam.dist = clampD(cam.dist * (1 + Math.sign(e.deltaY) * 0.1)); }, { passive: false });
  function zoomBy(f) { const d = clampD((cam.goal?.dist ?? cam.dist) * f); cam.goal = { tx: cam.goal?.tx ?? cam.tx, ty: cam.goal?.ty ?? cam.ty, tz: cam.goal?.tz ?? cam.tz, pol: cam.goal?.pol ?? cam.pol, az: cam.goal?.az ?? cam.az, dist: d }; }
  function nodeWorld(key) { for (const r of rooms) { const n = r.nodes?.[key]; if (n) { const v = new THREE.Vector3(); n.bot.getWorldPosition(v); return v; } } return null; }
  function zoomTo(hit) {
    if (hit?.userData?.key) { const v = nodeWorld(hit.userData.key); if (v) { cam.goal = { tx: v.x, ty: 1.8, tz: v.z + 0.5, dist: 7.5, pol: 1.15, az: 0 }; return; } }
    if (hit) { cam.goal = { tx: hit.point.x, ty: Math.max(0.5, hit.point.y), tz: hit.point.z, dist: clampD(cam.dist * 0.5), pol: cam.pol, az: cam.az }; }
  }
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  function hitAt(e) { const b = canvas.getBoundingClientRect(); ndc.set(((e.clientX - b.left) / b.width) * 2 - 1, -((e.clientY - b.top) / b.height) * 2 + 1); ray.setFromCamera(ndc, camera); const hits = ray.intersectObjects(roomsGroup.children, true); const h = hits.find((x) => x.object.userData.key) || hits.find((x) => x.object.userData.asset); return h ? { ...h, userData: h.object.userData } : hits[0] ? { ...hits[0], userData: {} } : null; }
  function pick(h) { state.selAsset = h?.userData?.key ? null : (h?.userData?.asset || null); if (state.selAsset) { state.sel = null; render(); return; } const k = h?.userData?.key; state.sel = k ? (state.sel === k ? null : k) : null; render(); }
  $("o3-bar").addEventListener("click", (e) => {
    if (e.target.closest("[data-boss]")) { wrap.scrollIntoView({ block: "center", behavior: "smooth" }); return world.setFP(true); }
    const z = e.target.closest("[data-zoom]"); if (z) return zoomBy(+z.dataset.zoom);
    if (e.target.closest("[data-order]")) { state.sel = "ideas:ida"; state.focus = "ideas"; cam.goal = { ...focusTarget("ideas"), az: 0 }; buildBar(); render(); $("of-info").scrollIntoView({ block: "nearest", behavior: "smooth" }); return; }
    const b = e.target.closest("[data-focus]"); if (!b) return; state.focus = b.dataset.focus; cam.goal = { ...focusTarget(state.focus), az: 0 }; buildBar(); });

  /* ---------- Zustand ---------- */
  const fmtDur = (ms) => { const s = Math.max(0, Math.floor(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
  function actorState(s, r) {
    const fresh = Date.now() / 1000 - 15 * 60, slot = r.slot.toLowerCase();
    const jobs = Object.entries(state.live?.jobs || {}).map(([k, v]) => ({ key: k, ...v })).filter((j) => j.actor === s.id && String(j.slot || "").toLowerCase() === slot && (j.ts || 0) >= fresh).sort((a, b) => b.ts - a.ts);
    if (!jobs.length) return { mode: "idle", jobs };
    return { mode: jobs.every((j) => /wartet/.test(j.task)) ? "waiting" : "working", jobs };
  }
  const allStaff = () => rooms.flatMap((r) => r.staff.map((s) => ({ ...s, room: r })));

  /* ---------- Render (Daten -> Anzeige) ---------- */
  function ensureRooms() {
    const letters = Object.values(state.live?.jobs || {}).map((j) => String(j.slot || "").toUpperCase()).filter((s) => /^[A-Z]$/.test(s)).map((s) => s.charCodeAt(0) - 64);
    const n = Math.min(26, Math.max(MIN_ROOMS, state.status?.workers || 0, ...letters));
    const sig = (state.status?.themes || []).map((x) => x.slot + x.name).join();
    if (rooms.length - 1 !== n || sig !== state.themeSig) { state.themeSig = sig; buildAll(n); }
  }
  function render() {
    ensureRooms();
    const st = state.status, down = st?.trellis?.state === "stoerung";
    let busy = 0, trixWork = false;
    for (const r of rooms) {
      let act = 0;
      for (const s of r.staff) {
        const n = r.nodes[s.key]; if (!n) continue; const a = actorState(s, r); n.mode = a.mode; n.jobs = a.jobs; n.ring.visible = state.sel === s.key;
        if (a.mode !== "idle") { busy++; act++; } if (s.id === "trixie" && a.mode === "working") trixWork = true;
        const showB = a.mode !== "idle";
        n.bub.visible = showB;
        if (showB) { const j = a.jobs[0]; paintBubble(n.bub, a.mode, j.task, j.asset, `seit ${fmtDur(Date.now() - (j.since || j.ts) * 1000)}${a.jobs.length > 1 ? ` · +${a.jobs.length - 1} parallel` : ""}`); }
        if (n.guest) n.bot.visible = true;
      }
      r.act = act;
    }
    lobby.down = down; lobby.busyT = trixWork;
    const hud = [], b = berlin();
    hud.push(`<span class="chip">🕒 ${String(b.h).padStart(2, "0")}:${String(b.m).padStart(2, "0")}</span>`);
    if (st) { hud.push(`<span class="chip">🏆 heute ${st.today}/${st.cap}</span>`, `<span class="chip">📝 Warteschlange ${st.pending}</span>`, `<span class="chip">📦 gesamt ${st.total}</span>`, `<span class="chip ${down ? "bad" : "good"}">${down ? "⚠ TRELLIS-Server gestört" : "✓ TRELLIS-Server ok"}</span>`); }
    hud.push(`<span class="chip ${busy ? "good" : ""}">${busy ? `${busy} arbeiten` : "Büro ruhig"} · ${rooms.length - 1} Räume</span>`);
    $("of-hud").innerHTML = hud.join("");
    renderInfo(); paintBoards(); paintBelt();
    $("of-foot").textContent = state.liveNote || (state.live ? `Live-Daten von ${new Date(state.live.updated * 1000).toLocaleTimeString("de-DE", { timeZone: "Europe/Berlin" })} Uhr, Aktualisierung etwa jede Minute. Neue Worker bekommen automatisch einen neuen Raum.` : "Live-Daten werden geladen …");
  }
  function renderInfo() {
    const box = $("of-info"), s = state.sel && allStaff().find((x) => x.key === state.sel);
    if (state.selAsset && !s) { const a = state.selAsset; box.hidden = false; box.dataset.sig = ""; box.innerHTML = `<div class="inf-top"><b>${esc(a.name)}</b> <i>${esc(a.category)}</i><button class="inf-x" aria-label="Schließen">×</button></div><p>Dieses Objekt hat die Agentur selbst erzeugt (${esc(a.method || "trellis")}${a.score ? `, Note ★${esc(a.score)}` : ""}) und steht jetzt im Büro.</p><p><a href="./#${esc(a.id)}">In der Galerie ansehen</a></p>`; return; }
    if (!s) { box.hidden = true; return; }
    const { jobs } = actorState(s, s.room); box.hidden = false;
    const ae = document.activeElement; if (s.room.slot === "ideas" && ae && box.contains(ae) && /^(oo-|o3-)/.test(ae.id)) return;   // nicht waehrend des Tippens neu zeichnen
    const sig = [s.key, jobs.map((j) => j.task + j.asset).join()].join("|"); if (box.dataset.sig === sig && Math.floor(Date.now() / 5000) === +box.dataset.tk) return; box.dataset.sig = sig; box.dataset.tk = Math.floor(Date.now() / 5000);
    box.innerHTML = `<div class="inf-top"><span class="dot" style="background:#${s.color.toString(16).padStart(6, "0")}"></span><b>${esc(s.name)}</b> · ${esc(s.role)} <i>${esc(s.model)}</i><button class="inf-x" aria-label="Schließen">×</button></div>
      <p>${esc(s.about)}</p><p class="inf-today">${esc(s.room.title)}${s.room.slot.length === 1 ? ` (Worker ${s.room.slot})` : ""}</p>
      ${s.room.slot === "ideas" ? orderForm() : ""}
      ${jobs.length ? `<ul>${jobs.map((j) => `<li><b>${esc(j.asset)}</b>: ${esc(j.task)} <small>(seit ${fmtDur(Date.now() - (j.since || j.ts) * 1000)})</small></li>`).join("")}</ul>` : `<p class="muted">Gerade nichts zu tun.</p>`}`;
  }
  const CATS = ["", "props", "furniture", "weapons", "tools", "containers", "nature", "architecture", "vehicles", "sci-fi", "food", "decoration", "characters-accessories"];
  const orderDraft = { text: "", count: 4, category: "" };
  function orderForm() {
    return `<form class="o3-order" id="o3-order"><b>📝 Auftrag an Sven (Ideenlabor)</b>
      <textarea id="oo-text" rows="2" maxlength="300" placeholder="z. B. 5 mittelalterliche Waffen, oder: ein Holzfass mit Eisenbändern">${esc(orderDraft.text)}</textarea>
      <div class="oo-row"><label>Anzahl <input id="oo-count" type="number" min="1" max="12" value="${orderDraft.count}"></label>
      <label>Kategorie <select id="oo-cat">${CATS.map((c) => `<option value="${c}" ${c === orderDraft.category ? "selected" : ""}>${c || "egal"}</option>`).join("")}</select></label>
      <button type="submit">Auftrag erteilen</button></div>
      <small>Es öffnet sich ein vorausgefülltes GitHub-Issue. Dort nur auf „Submit new issue“ klicken. Sven macht Ideen daraus, die Worker bauen sie vorrangig.</small></form>`;
  }
  root.addEventListener("input", (e) => { if (e.target.id === "oo-text") orderDraft.text = e.target.value; if (e.target.id === "oo-count") orderDraft.count = +e.target.value || 1; if (e.target.id === "oo-cat") orderDraft.category = e.target.value; });
  root.addEventListener("submit", (e) => {
    if (e.target.id !== "o3-order") return; e.preventDefault();
    const text = orderDraft.text.trim(); if (text.length < 3) return alert("Bitte beschreibe kurz, was gebaut werden soll.");
    const m = REPO.split("/"); const body = "```json\n" + JSON.stringify({ order: { text, count: Math.max(1, Math.min(12, orderDraft.count)), category: orderDraft.category } }) + "\n```";
    window.open(`https://github.com/${REPO}/issues/new?title=${encodeURIComponent("order: " + text.slice(0, 50))}&body=${encodeURIComponent(body)}`, "_blank", "noopener");
  });
  root.addEventListener("click", (e) => { if (e.target.closest(".inf-x")) { state.sel = null; state.selAsset = null; render(); } });

  /* ---------- Animation ---------- */
  const clock = new THREE.Clock(); const confetti = [];
  function animate() {
    const dt = Math.min(clock.getDelta(), 0.1), T = clock.elapsedTime;
    for (const r of rooms) for (const k in r.nodes) {
      const n = r.nodes[k], u = n.bot.userData, sd = u.seed, mode = n.mode || "idle";
      const work = mode === "working", wait = mode === "waiting", idle = mode === "idle";
      u.zzz.visible = idle; if (idle) u.zzz.children.forEach((z, i) => { const p = (T * 0.5 + i * 0.5) % 1; z.position.y = 2.6 + i * 0.4 + p * 0.5; z.material.opacity = 1 - p; });
      u.sweat.visible = wait; if (wait) { const p = (T * 1.2) % 1; u.sweat.position.set(0.62, 2.4 - p * 0.6, 0.35); u.sweat.material.opacity = 1; }
      const blink = (Math.sin(T * 1.3 + sd) > 0.985 || (T + sd) % 4.5 < 0.12) ? 0.1 : 1;
      const eyeS = idle ? 0.12 : wait ? 0.55 : blink; u.eyeL.scale.y = u.eyeR.scale.y = THREE.MathUtils.lerp(u.eyeL.scale.y, eyeS, 0.25);
      u.eyeMat.color.set(wait ? 0xfca5a5 : 0x7cf0c9); u.eyeMat.emissive.set(wait ? 0xef4444 : 0x7cf0c9); u.eyeMat.emissiveIntensity = idle ? 0.3 : 1.4;
      u.mouth.scale.x = wait ? 0.6 : 1; u.mouth.position.y = wait ? -0.2 : -0.17;
      const base = n.guest ? 0.55 : 0;
      if (work) {
        u.armL.rotation.x = -1.2 + Math.sin(T * 14 + sd) * 0.14; u.armR.rotation.x = -1.2 + Math.sin(T * 14 + sd + 1.7) * 0.14;
        u.head.rotation.set(Math.sin(T * 2 + sd) * 0.05, Math.sin(T * 1.2 + sd) * 0.15, 0); n.bot.position.y = base + Math.abs(Math.sin(T * 7 + sd)) * 0.02;
        if (n.mon) n.mon.userData.scr.material.emissiveIntensity = 0.55 + Math.sin(T * 10 + sd) * 0.15;
      } else if (wait) {
        u.armL.rotation.x = -0.4; u.armR.rotation.x = -0.4 + Math.sin(T * 5) * 0.1; u.head.rotation.set(0.1, Math.sin(T * 2) * 0.2, Math.sin(T * 6) * 0.04); n.bot.position.y = base;
        if (n.mon) n.mon.userData.scr.material.emissiveIntensity = 0.12;
      } else {
        u.armL.rotation.x = u.armR.rotation.x = 0.05 + Math.sin(T * 1.2 + sd) * 0.03; u.head.rotation.set(0.28, 0, 0.14 + Math.sin(T * 1.1 + sd) * 0.02); n.bot.position.y = base + Math.sin(T * 1.1 + sd) * 0.015;
        if (n.mon) n.mon.userData.scr.material.emissiveIntensity = 0.08;
      }
      if (u.bulb) u.bulb.material.emissiveIntensity = work ? 0.9 + Math.sin(T * 6) * 0.5 : 0.1;
      if (n.ring.visible) n.ring.rotation.z += dt;
      n.bub.position.y = n.bub.position.y + (((n.guest ? 4.2 : 3.75 + (rooms.indexOf(r) >= 0 ? (n.def.id === "flo" || n.def.id === "trixie" ? 0.95 : 0) : 0)) + Math.sin(T * 2 + sd) * 0.05) - n.bub.position.y) * 0.2;
    }
    if (lobby.leds) lobby.leds.forEach((l, i) => { const bad = lobby.down, busy = lobby.busyT; const on = bad ? Math.sin(T * 5) > 0 : busy ? Math.sin(T * 9 + i * 2) > -0.3 : true; const c = bad ? 0xef4444 : busy && i % 2 ? 0xfacc15 : 0x22c55e; l.material.color.set(c); l.material.emissive.set(c); l.material.emissiveIntensity = on ? 1.4 : 0.1; });
    if (lobby.items) { const span = lobby.itemsSpan || lobby.beltW; lobby.items.children.forEach((m) => { let x = m.userData.x0 + T * 0.6; const a = -lobby.beltW / 2, w = Math.max(span, lobby.beltW); x = a + (((x - a) % w) + w) % w; m.position.x = x; m.visible = x < lobby.beltW / 2 - 0.5; }); }
    for (let i = confetti.length - 1; i >= 0; i--) { const c = confetti[i]; c.life -= dt; c.v.y -= 6 * dt; c.m.position.addScaledVector(c.v, dt); c.m.rotation.x += dt * 6; c.m.rotation.z += dt * 4; if (c.life <= 0) { c.m.parent?.remove(c.m); c.m.geometry.dispose(); c.m.material.dispose(); confetti.splice(i, 1); } }
    for (let i = popIns.length - 1; i >= 0; i--) { const q = popIns[i]; q.t += dt; if (q.t < 0) continue; const k = Math.min(1, q.t / 0.5), e = 1 - Math.pow(1 - k, 3) * (1 - 0.0) ; q.o.scale.setScalar(Math.max(0.01, e * (1 + Math.sin(k * Math.PI) * 0.12))); if (k >= 1) { q.o.scale.setScalar(1); popIns.splice(i, 1); } }
    if (cam.goal) { const g = cam.goal, k = 1 - Math.pow(0.0015, dt); for (const p of ["tx", "ty", "tz", "dist", "pol", "az"]) cam[p] += (g[p] - cam[p]) * k; }
    const fpOn = world.update(dt, [roomsGroup, ...world.roots]); if (!fpOn) placeCam(); renderer.render(scene, camera);
  }

  let tick = 0, vis = true;
  new IntersectionObserver((en) => { vis = en[0].isIntersecting; }, { threshold: 0.01 }).observe(wrap);
  const details = root.closest("details");
  function loop() { requestAnimationFrame(loop); if (document.hidden || root.hidden || !vis || (details && !details.open)) return; animate(); }
  function resize() { const w = wrap.clientWidth, h = wrap.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  new ResizeObserver(resize).observe(wrap); details?.addEventListener("toggle", resize);

  /* ---------- Tageszeit ---------- */
  function updateDaylight() {
    const { h, m } = berlin(), t = h + m / 60, day = t >= 6.5 && t <= 19.5;
    const dusk = t < 6.5 ? Math.max(0, 1 - (6.5 - t) / 1.5) : t > 19.5 ? Math.max(0, 1 - (t - 19.5) / 1.5) : 1;
    scene.background = new THREE.Color(mix(0x141a30, 0x2a3558, dusk)); scene.fog.color.copy(scene.background); amb.intensity = 1.5 + dusk * 0.4; sun.intensity = 1.1 + dusk * 1.0;
    if (lobby.skyTex) paintSky(dusk, day, t);
    if (lobby.clk) paintClock();
  }

  /* ---------- Daten ---------- */
  let etag = null, pauseUntil = 0;
  async function pollLive() {
    if (document.hidden || root.hidden || Date.now() < pauseUntil) return;
    try {
      const r = await fetch(`https://api.github.com/repos/${REPO}/contents/live.json?ref=live`, { headers: { Accept: "application/vnd.github.raw+json", ...(etag ? { "If-None-Match": etag } : {}) } });
      if (r.status === 304) { state.liveNote = ""; return; }
      if (r.status === 403 || r.status === 429) { const reset = +(r.headers.get("x-ratelimit-reset") || 0) * 1000; pauseUntil = Math.max(Date.now() + 120000, reset || 0); state.liveNote = "Live-Daten pausiert (GitHub-Anfrage-Limit), ich zeige den letzten Stand."; return; }
      if (!r.ok) { state.liveNote = "Live-Daten gerade nicht erreichbar."; return; }
      etag = r.headers.get("etag"); const data = await r.json(); state.liveNote = ""; state.live = data;
      for (const e of data.log || []) { const key = `${e.t}|${e.asset}`; if (state.seenLog.has(key)) continue; state.seenLog.add(key); if (!state.firstLog && e.ok) celebrate(e); }
      state.firstLog = false;
    } catch (e) { state.liveNote = "Live-Daten gerade nicht erreichbar."; }
  }
  async function pollStatus() { try { const r = await fetch(`status.json?t=${Math.floor(Date.now() / 60000)}`, { cache: "no-cache" }); if (r.ok) state.status = await r.json(); if (catalog && state.status && state.status.total !== catalog.assets.length) refreshCatalog(); } catch (e) { /* egal */ } }
  async function refreshCatalog() { try { const c = await (await fetch("catalog.json", { cache: "no-cache" })).json(); catalog = c; world.setCatalog(c); dress(); } catch (e) { /* egal */ } }
  function celebrate(e) {
    const t = $("o3-toast"), d = document.createElement("div"); d.className = "pop"; d.textContent = `🎉 +1 ${e.asset}${e.score ? " ★" + e.score : ""}`; t.appendChild(d); setTimeout(() => d.remove(), 4200);
    if (lobby.group) for (let i = 0; i < 50; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.15, 0.04), new THREE.MeshBasicMaterial({ color: [0xf59e0b, 0xec4899, 0x14b8a6, 0x8b5cf6, 0x7cf0c9][i % 5] })); m.position.set(-2 + (Math.random() - 0.5) * 6, 2.5, 1.6); lobby.group.add(m); confetti.push({ m, life: 2.2, v: new THREE.Vector3((Math.random() - 0.5) * 6, 3 + Math.random() * 4, (Math.random() - 0.3) * 3) }); }
    pollStatus();
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden) { pollLive(); pollStatus(); } });

  buildAll(MIN_ROOMS); resize(); updateDaylight();
  (async () => { await Promise.all([pollStatus(), pollLive()]); render(); })();
  setInterval(render, 1000); setInterval(updateDaylight, 1000); setInterval(pollLive, 75000); setInterval(pollStatus, 120000);
  window.__office = { state, cam, THREE, world, dress: () => propCount };
  loop();
}
