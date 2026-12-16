/* Asset-Fabrik: Büro-Ansicht. Zeigt live, was die KIs gerade tun.
   Datenquellen: live.json (Branch "live", GitHub-API, von der Pipeline gepflegt) und status.json (von collect.py). */
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const root = $("office");
  if (!root) return;

  const W = 960, H = 430;
  const REPO = (() => {
    const m = location.hostname.match(/^(.+)\.github\.io$/);
    const r = location.pathname.split("/").filter(Boolean)[0];
    return m && r ? `${m[1]}/${r}` : "Roiizzza/asset-fabrik";
  })();

  /* ---------------- die KIs ---------------- */
  const STAFF = [
    { id: "ida", name: "Ida", role: "Ideen & Prompts", model: "Nemotron 3 Ultra", color: "#f59e0b", x: 120,
      about: "Denkt sich neue Asset-Ideen aus, schreibt die kurzen TRELLIS-Prompts und verbessert sie, wenn Vera etwas auszusetzen hat." },
    { id: "flo", name: "Flo", role: "Konzeptbilder", model: "FLUX.2 klein", color: "#ec4899", x: 300,
      about: "Malt das Konzeptbild zu jedem Asset. Es dient als Referenz für Veras Analyse und für die Prüfung." },
    { id: "vera", name: "Vera", role: "Analyse & Prüfung", model: "Nemotron 3.5 Super VL", color: "#14b8a6", x: 480,
      about: "Sieht sich Konzeptbild und 3D-Modell von allen Seiten an, vergibt Noten und schreibt Korrekturen." },
    { id: "trixie", name: "Trixie", role: "3D-Modelle", model: "Microsoft TRELLIS", color: "#8b5cf6", x: 660,
      about: "Formt aus dem Prompt das 3D-Modell. Der Server steht bei NVIDIA und ist manchmal überlastet, dann muss Trixie warten." },
  ];
  const GUEST = { id: "kimi", name: "Kimi", role: "Reserve (Blender-Skripte)", model: "Kimi K3.1 Pro", color: "#94a3b8", x: 850,
    about: "Springt nur ein, wenn das Blender-Skript als Reserve gebraucht wird. Sonst schläft Kimi auf der Bank." };
  const ALL = [...STAFF, GUEST];
  const IDLE_LINES = {
    ida: ["Zzz … Ideen sortieren", "trinkt Kaffee ☕", "Ideenzettel ordnen"],
    flo: ["Zzz … Pinsel säubern", "trinkt Tee 🍵", "skizziert nur so"],
    vera: ["Zzz … Brille putzen", "wartet auf neue Modelle", "liest Berichte"],
    trixie: ["Zzz … Werkzeug ölen", "wartet auf einen Auftrag", "dreht Würfel in der Hand"],
    kimi: ["Zzz … schläft auf der Bank", "Reserve – heute nicht nötig"],
  };

  const state = { live: null, status: null, seenLog: new Set(), firstLog: true, liveNote: "", t0: Date.now(), sel: null, idleSeed: Math.floor(Date.now() / 60000) };
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  /* ---------------- Roboter ---------------- */
  function robot(c, acc) {
    return `
<g class="bot-body"><rect x="-16" y="12" width="32" height="30" rx="4" fill="${c}"/><rect x="-10" y="20" width="20" height="8" fill="rgba(0,0,0,.25)"/><rect x="-4" y="31" width="8" height="3" fill="rgba(255,255,255,.55)"/></g>
<g class="bot-head"><rect x="-18" y="-22" width="36" height="31" rx="6" fill="${c}"/><rect x="-13" y="-16" width="26" height="19" rx="3" fill="#10141f"/>
  <g class="eyes"><rect class="eye" x="-9" y="-11" width="6" height="8" fill="#7cf0c9"/><rect class="eye" x="3" y="-11" width="6" height="8" fill="#7cf0c9"/></g>
  <rect class="mouth" x="-5" y="-1" width="10" height="2" fill="#7cf0c9"/>
  <rect x="-1" y="-31" width="2" height="9" fill="#cbd5e1"/>${acc}</g>
<g class="bot-arms"><rect class="armL" x="-25" y="16" width="9" height="22" rx="3" fill="${c}"/><rect class="armR" x="16" y="16" width="9" height="22" rx="3" fill="${c}"/></g>
<g class="sweat"><path d="M22 -20 q4 7 0 10 q-4 -3 0 -10z" fill="#7dd3fc"/></g>
<g class="zzz"><text x="22" y="-24" font-size="11" fill="#cbd5e1" font-family="monospace" font-weight="700">z</text><text x="30" y="-33" font-size="14" fill="#cbd5e1" font-family="monospace" font-weight="700">Z</text></g>`;
  }
  const ACC = {
    ida: `<circle class="bulb" cx="0" cy="-35" r="6" fill="#facc15"/><rect x="-3" y="-30" width="6" height="3" fill="#a16207"/>`,
    flo: `<ellipse cx="-2" cy="-22" rx="17" ry="6" fill="#9d174d"/><circle cx="-2" cy="-29" r="2.5" fill="#9d174d"/><rect x="22" y="30" width="3" height="16" fill="#92400e" transform="rotate(20 22 30)"/><rect x="22" y="26" width="4" height="6" fill="#f472b6" transform="rotate(20 22 30)"/>`,
    vera: `<circle cx="-6" cy="-7" r="7" fill="none" stroke="#e2e8f0" stroke-width="2"/><circle cx="6" cy="-7" r="7" fill="none" stroke="#e2e8f0" stroke-width="2"/><rect x="-1" y="-8" width="2" height="2" fill="#e2e8f0"/>`,
    trixie: `<path d="M-19 -19 q19 -22 38 0z" fill="#facc15"/><rect x="-21" y="-20" width="42" height="4" rx="2" fill="#eab308"/><rect x="-1" y="-31" width="2" height="9" fill="#cbd5e1"/>`,
    kimi: `<path d="M-4 -33 a6 6 0 1 0 8 5 a5 5 0 1 1 -8 -5z" fill="#e2e8f0"/>`,
  };

  /* ---------------- Szene ---------------- */
  function stationSvg(s) {
    const cx = s.x;
    return `
<g id="st-${s.id}" class="station" data-id="${s.id}" transform="translate(${cx} 0)">
  <rect x="-80" y="278" width="160" height="12" fill="#7c5a3c"/><rect x="-80" y="290" width="160" height="6" fill="#5a3f28"/>
  <rect x="-74" y="296" width="8" height="38" fill="#5a3f28"/><rect x="66" y="296" width="8" height="38" fill="#5a3f28"/>
  <rect x="-70" y="296" width="140" height="22" fill="#6b4c32"/>
  <g transform="translate(-14 240)" class="bot" id="bot-${s.id}">${robot(s.color, ACC[s.id])}</g>
  <g class="monitor"><rect x="26" y="240" width="48" height="34" rx="3" fill="#cbd5e1"/><rect x="29" y="243" width="42" height="26" fill="#0b1020"/>
    <g class="lines"><rect x="32" y="247" width="26" height="2" fill="${s.color}"/><rect x="32" y="252" width="34" height="2" fill="#64748b"/><rect x="32" y="257" width="20" height="2" fill="#64748b"/><rect x="32" y="262" width="30" height="2" fill="${s.color}"/></g>
    <rect x="46" y="274" width="8" height="4" fill="#94a3b8"/></g>
  <rect x="-30" y="271" width="34" height="5" rx="1" fill="#475569"/>
</g>`;
  }

  function sceneSvg() {
    const stars = Array.from({ length: 14 }, (_, i) => `<rect class="star" x="${38 + (i * 37) % 118}" y="${30 + (i * 53) % 52}" width="2" height="2" fill="#fff"/>`).join("");
    return `
<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges" role="img" aria-label="Büro mit den vier KIs Ida, Flo, Vera und Trixie">
  <defs><linearGradient id="skyg" x1="0" y1="0" x2="0" y2="1"><stop id="sky1" offset="0" stop-color="#5aa9ff"/><stop id="sky2" offset="1" stop-color="#bfe3ff"/></linearGradient></defs>
  <rect width="${W}" height="212" fill="#2d3552"/>
  <rect y="204" width="${W}" height="8" fill="#232a42"/>
  <rect y="212" width="${W}" height="${H - 212}" fill="#3c4260"/>
  ${Array.from({ length: 12 }, (_, i) => `<rect x="${i * 80}" y="212" width="2" height="${H - 212}" fill="#343a56"/>`).join("")}
  <!-- Fenster -->
  <rect x="26" y="22" width="148" height="106" fill="#e2e8f0"/><rect x="32" y="28" width="136" height="94" fill="url(#skyg)"/>
  <g id="skyobj"><circle id="sun" cx="100" cy="70" r="11" fill="#fde047"/><g id="moon" opacity="0"><circle cx="100" cy="60" r="10" fill="#e2e8f0"/><circle cx="105" cy="57" r="9" fill="#1e2a4a"/></g><g id="stars" opacity="0">${stars}</g></g>
  <rect x="98" y="28" width="4" height="94" fill="#e2e8f0"/><rect x="32" y="72" width="136" height="4" fill="#e2e8f0"/>
  <!-- Whiteboard -->
  <rect x="200" y="20" width="236" height="108" rx="3" fill="#cbd5e1"/><rect x="205" y="25" width="226" height="98" fill="#f8fafc"/>
  <text x="212" y="42" font-size="13" font-weight="700" fill="#334155" font-family="system-ui,sans-serif">Warteschlange</text>
  <text id="wb-count" x="424" y="42" font-size="13" font-weight="700" fill="#7c3aed" text-anchor="end" font-family="system-ui,sans-serif">0</text>
  <g id="notes"></g>
  <!-- Uhr -->
  <circle cx="500" cy="64" r="32" fill="#e2e8f0"/><circle cx="500" cy="64" r="28" fill="#f8fafc"/>
  ${Array.from({ length: 12 }, (_, i) => { const a = i * Math.PI / 6; return `<rect x="${499 + Math.sin(a) * 23}" y="${63 - Math.cos(a) * 23}" width="2" height="2" fill="#334155"/>`; }).join("")}
  <line id="hand-h" x1="500" y1="64" x2="500" y2="48" stroke="#1e293b" stroke-width="3"/><line id="hand-m" x1="500" y1="64" x2="500" y2="42" stroke="#475569" stroke-width="2"/><line id="hand-s" x1="500" y1="64" x2="500" y2="40" stroke="#ef4444" stroke-width="1"/>
  <text x="500" y="112" font-size="10" fill="#94a3b8" text-anchor="middle" font-family="system-ui,sans-serif">Berlin</text>
  <!-- Poster HEUTE -->
  <rect x="552" y="20" width="150" height="108" rx="3" fill="#1e293b" stroke="#475569" stroke-width="2"/>
  <text x="627" y="40" font-size="12" font-weight="700" fill="#7cf0c9" text-anchor="middle" font-family="system-ui,sans-serif">HEUTE FERTIG</text>
  <text id="po-num" x="627" y="78" font-size="32" font-weight="800" fill="#fff" text-anchor="middle" font-family="system-ui,sans-serif">0</text>
  <text id="po-cap" x="627" y="94" font-size="10" fill="#94a3b8" text-anchor="middle" font-family="system-ui,sans-serif">von 0 möglich</text>
  <rect x="572" y="104" width="110" height="9" fill="#0f172a"/><rect id="po-bar" x="572" y="104" width="0" height="9" fill="#7cf0c9"/>
  <!-- Server-Rack (TRELLIS) -->
  <g id="rack"><rect x="772" y="22" width="150" height="206" rx="4" fill="#1f2937" stroke="#475569" stroke-width="2"/>
    ${[0, 1, 2, 3, 4].map((i) => `<rect x="782" y="${32 + i * 36}" width="130" height="28" rx="2" fill="#111827" stroke="#374151"/><rect id="led${i}" class="led" x="890" y="${42 + i * 36}" width="8" height="8" fill="#22c55e"/><rect x="790" y="${42 + i * 36}" width="60" height="3" fill="#374151"/><rect x="790" y="${49 + i * 36}" width="44" height="3" fill="#374151"/>`).join("")}
    <text x="847" y="218" font-size="10" fill="#94a3b8" text-anchor="middle" font-family="system-ui,sans-serif">TRELLIS-Server (NVIDIA)</text>
  </g>
  <!-- Deko -->
  <g><rect x="716" y="150" width="40" height="54" rx="3" fill="#475569"/><rect x="722" y="158" width="28" height="14" fill="#0f172a"/><rect x="728" y="180" width="16" height="16" fill="#94a3b8"/><rect id="coffee" x="731" y="176" width="10" height="3" fill="#a16207"/>
    <rect x="716" y="204" width="40" height="3" fill="#334155"/></g>
  <g><rect x="30" y="360" width="32" height="40" rx="3" fill="#92400e"/><path d="M46 360 q-20 -18 -10 -34 q10 8 10 34z M46 360 q22 -14 16 -32 q-12 8 -16 32z M46 360 q-2 -26 4 -36 q8 14 -4 36z" fill="#22c55e"/></g>
  <!-- Bank für Kimi (Reserve) -->
  <g><rect x="796" y="318" width="108" height="10" rx="2" fill="#7c5a3c"/><rect x="800" y="328" width="6" height="22" fill="#5a3f28"/><rect x="894" y="328" width="6" height="22" fill="#5a3f28"/><rect x="796" y="296" width="108" height="22" rx="4" fill="#475569"/></g>
  <g transform="translate(0 40)" id="guest"><g transform="translate(850 262)" class="station" data-id="kimi"><g class="bot" id="bot-kimi" transform="scale(.82)">${robot(GUEST.color, ACC.kimi)}</g></g></g>
  <!-- Stationen -->
  ${STAFF.map(stationSvg).join("")}
  <!-- Förderband -->
  <rect x="196" y="378" width="568" height="38" rx="4" fill="#1f2937"/><rect x="196" y="410" width="568" height="6" fill="#111827"/>
  <text x="200" y="374" font-size="9" fill="#64748b" font-family="system-ui,sans-serif">AUSGABE (neueste Assets)</text>
  <rect id="nightshade" width="${W}" height="${H}" fill="#050816" opacity="0" pointer-events="none"/>
</svg>`;
  }

  /* ---------------- Aufbau der Seite ---------------- */
  root.innerHTML = `
  <div class="of-head">
    <div><h2>Das Büro</h2><p class="of-sub">Hier siehst du live, wer gerade woran arbeitet. Klick auf eine KI für Details.</p></div>
    <div class="of-hud" id="of-hud"></div>
  </div>
  <div class="of-scroll"><div class="of-scene" id="of-scene">
    ${sceneSvg()}
    <div class="of-belt" id="of-belt"></div>
    ${ALL.map((s) => `<div class="of-bubble" id="bub-${s.id}" style="left:${s.x / W * 100}%"></div>
       <button class="of-plate" id="plate-${s.id}" data-id="${s.id}" style="left:${s.x / W * 100}%;top:${(s.id === "kimi" ? 362 : 322) / H * 100}%"><b>${s.name}</b><span>${s.role}</span><i>${s.model}</i></button>`).join("")}
    <div class="of-pop" id="of-pop"></div>
  </div></div>
  <div class="of-info" id="of-info" hidden></div>
  <p class="of-foot" id="of-foot"></p>`;

  /* ---------------- Statische Teile aktualisieren ---------------- */
  function berlinNow() {
    const p = new Intl.DateTimeFormat("de-DE", { timeZone: "Europe/Berlin", hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false }).formatToParts(new Date());
    const g = (t) => +p.find((x) => x.type === t).value;
    return { h: g("hour") % 24, m: g("minute"), s: g("second") };
  }
  const hand = (id, deg, len) => { const el = $(id); const r = deg * Math.PI / 180; el.setAttribute("x2", 500 + Math.sin(r) * len); el.setAttribute("y2", 64 - Math.cos(r) * len); };
  function lerp(a, b, t) { return a + (b - a) * t; }
  function mixHex(a, b, t) { const pa = a.match(/\w\w/g).map((x) => parseInt(x, 16)), pb = b.match(/\w\w/g).map((x) => parseInt(x, 16)); return "#" + pa.map((v, i) => Math.round(lerp(v, pb[i], t)).toString(16).padStart(2, "0")).join(""); }

  function updateClockAndSky() {
    const { h, m, s } = berlinNow();
    hand("hand-h", ((h % 12) + m / 60) * 30, 15); hand("hand-m", (m + s / 60) * 6, 22); hand("hand-s", s * 6, 24);
    const t = h + m / 60;                              // 0..24
    const day = t >= 6.5 && t <= 19.5;
    const dusk = t < 6.5 ? Math.max(0, 1 - (6.5 - t) / 1.5) : t > 19.5 ? Math.max(0, 1 - (t - 19.5) / 1.5) : 1;   // 0 Nacht, 1 Tag
    $("sky1").setAttribute("stop-color", mixHex("0b1230", "5aa9ff", dusk));
    $("sky2").setAttribute("stop-color", mixHex("1e2a4a", "bfe3ff", dusk));
    const arc = Math.min(1, Math.max(0, (t - 6.5) / 13));
    $("sun").setAttribute("cx", 40 + arc * 120); $("sun").setAttribute("cy", 100 - Math.sin(arc * Math.PI) * 52);
    $("sun").setAttribute("opacity", day ? 1 : 0);
    $("moon").setAttribute("opacity", day ? 0 : 1); $("stars").setAttribute("opacity", day ? 0 : 0.9);
    $("nightshade").setAttribute("opacity", ((1 - dusk) * 0.28).toFixed(2));
  }

  function fmtDur(ms) { const s = Math.max(0, Math.floor(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; }

  /* ---------------- Zustand pro KI ---------------- */
  function actorJobs(id) {
    const jobs = Object.entries(state.live?.jobs || {}).map(([k, v]) => ({ key: k, ...v }));
    const fresh = Date.now() / 1000 - 15 * 60;
    return jobs.filter((j) => j.actor === id && (j.ts || 0) >= fresh).sort((a, b) => b.ts - a.ts);
  }
  function actorState(id) {
    const jobs = actorJobs(id);
    if (!jobs.length) return { mode: "idle", jobs };
    const waiting = jobs.every((j) => /wartet/.test(j.task));
    return { mode: waiting ? "waiting" : "working", jobs };
  }

  function render() {
    updateClockAndSky();
    const st = state.status;
    const trellisDown = st?.trellis?.state === "stoerung" || ALL.some((a) => actorState(a.id).mode === "waiting" && a.id === "trixie");
    for (const s of ALL) {
      const { mode, jobs } = actorState(s.id);
      const bot = $(`bot-${s.id}`), station = bot.closest(".station");
      station.setAttribute("class", `station ${mode}`);
      const bub = $(`bub-${s.id}`);
      if (s.id === "kimi" && mode === "idle") { bub.innerHTML = ""; bub.className = "of-bubble hide"; continue; }
      let html;
      if (mode === "idle") {
        const lines = IDLE_LINES[s.id];
        html = `<span class="b-idle">${esc(lines[(state.idleSeed + ALL.indexOf(s)) % lines.length])}</span>`;
        bub.className = "of-bubble idle";
      } else {
        const j = jobs[0];
        html = `<span class="b-task">${esc(j.task)}</span><b class="b-asset">${esc(j.asset)}</b><span class="b-meta">seit ${fmtDur(Date.now() - (j.since || j.ts) * 1000)}${jobs.length > 1 ? ` · +${jobs.length - 1} parallel` : ""}</span>`;
        bub.className = `of-bubble ${mode}`;
      }
      if (bub.dataset.h !== html) { bub.innerHTML = html; bub.dataset.h = html; }
      else if (mode !== "idle") { bub.querySelector(".b-meta").textContent = `seit ${fmtDur(Date.now() - (jobs[0].since || jobs[0].ts) * 1000)}${jobs.length > 1 ? ` · +${jobs.length - 1} parallel` : ""}`; bub.dataset.h = bub.innerHTML; }
      $(`plate-${s.id}`).classList.toggle("on", mode !== "idle");
    }
    // TRELLIS-Rack
    const tw = actorState("trixie").mode;
    for (let i = 0; i < 5; i++) {
      const led = $(`led${i}`);
      led.setAttribute("fill", trellisDown ? "#ef4444" : tw === "working" ? (i % 2 ? "#facc15" : "#22c55e") : "#22c55e");
      led.setAttribute("class", `led ${trellisDown ? "bad" : tw === "working" ? "busy" : ""}`);
    }
    // Whiteboard
    if (st) {
      $("wb-count").textContent = st.pending;
      const cols = ["#fde68a", "#fbcfe8", "#bae6fd", "#bbf7d0", "#ddd6fe"];
      $("notes").innerHTML = Array.from({ length: Math.min(st.pending, 18) }, (_, i) => `<rect x="${212 + (i % 6) * 36}" y="${52 + Math.floor(i / 6) * 22}" width="30" height="17" fill="${cols[i % 5]}" transform="rotate(${(i * 7) % 5 - 2} ${227 + (i % 6) * 36} ${60 + Math.floor(i / 6) * 22})"/>`).join("");
      $("po-num").textContent = st.today; $("po-cap").textContent = `von ${st.cap} möglich`;
      $("po-bar").setAttribute("width", Math.min(110, 110 * st.today / Math.max(st.cap, 1)).toFixed(1));
      // Förderband
      const belt = $("of-belt"); const sig = st.recent.map((r) => r.id).join();
      if (belt.dataset.sig !== sig) {
        belt.dataset.sig = sig;
        const items = st.recent.map((r) => `<div class="bi" title="${esc(r.name)}${r.score ? ` · ★${r.score}` : ""}"><img src="assets/${esc(r.id)}/preview.webp" alt="" loading="lazy"><em>${r.score ? "★" + r.score : ""}</em></div>`).join("");
        belt.innerHTML = `<div class="belt-track">${items}${items}</div>`;
      }
    }
    // HUD
    const hud = [];
    const b = berlinNow();
    hud.push(`<span class="chip">🕒 ${String(b.h).padStart(2, "0")}:${String(b.m).padStart(2, "0")}</span>`);
    if (st) {
      hud.push(`<span class="chip">🏆 heute ${st.today}/${st.cap}</span>`, `<span class="chip">📝 Warteschlange ${st.pending}</span>`, `<span class="chip">📦 gesamt ${st.total}</span>`);
      hud.push(`<span class="chip ${trellisDown ? "bad" : "good"}">${trellisDown ? "⚠ TRELLIS-Server gestört" : "✓ TRELLIS-Server ok"}</span>`);
    }
    const busy = ALL.filter((a) => actorState(a.id).mode !== "idle").length;
    hud.push(`<span class="chip ${busy ? "good" : ""}">${busy ? `${busy} KI${busy > 1 ? "s" : ""} arbeiten` : "Büro ruhig"}</span>`);
    $("of-hud").innerHTML = hud.join("");
    renderInfo();
    $("of-foot").textContent = state.liveNote || (state.live ? `Live-Daten von ${new Date(state.live.updated * 1000).toLocaleTimeString("de-DE", { timeZone: "Europe/Berlin" })} Uhr, Aktualisierung etwa jede Minute.` : "Live-Daten werden geladen …");
  }

  function renderInfo() {
    const box = $("of-info"), id = state.sel;
    if (!id) { box.hidden = true; return; }
    const s = ALL.find((x) => x.id === id), { jobs, mode } = actorState(id), st = state.status;
    const today = st?.ai_today?.[id];
    const todayTxt = { ida: `${today ?? "?"} Ideen warten in der Schlange`, flo: `${today ?? "?"} Konzeptbilder heute`, vera: `${today ?? "?"} Prüfungen heute`, trixie: `${today ?? "?"} 3D-Modelle heute`, kimi: "springt nur bei Bedarf ein" }[id];
    box.hidden = false;
    box.innerHTML = `<div class="inf-top"><span class="dot" style="background:${s.color}"></span><b>${s.name}</b> · ${esc(s.role)} <i>${esc(s.model)}</i><button class="inf-x" aria-label="Schließen">×</button></div>
      <p>${esc(s.about)}</p><p class="inf-today">${esc(todayTxt)}</p>
      ${jobs.length ? `<ul>${jobs.map((j) => `<li><b>${esc(j.asset)}</b>: ${esc(j.task)} <small>(seit ${fmtDur(Date.now() - (j.since || j.ts) * 1000)}, Worker ${esc(j.slot)})</small></li>`).join("")}</ul>` : `<p class="muted">${mode === "idle" ? "Gerade nichts zu tun." : ""}</p>`}`;
  }

  /* ---------------- Daten holen ---------------- */
  let etag = null, pauseUntil = 0;
  async function pollLive() {
    if (document.hidden || Date.now() < pauseUntil) return;
    try {
      const r = await fetch(`https://api.github.com/repos/${REPO}/contents/live.json?ref=live`, {
        headers: { Accept: "application/vnd.github.raw+json", ...(etag ? { "If-None-Match": etag } : {}) },
      });
      if (r.status === 304) { state.liveNote = ""; return; }
      if (r.status === 403 || r.status === 429) {
        const reset = +(r.headers.get("x-ratelimit-reset") || 0) * 1000;
        pauseUntil = Math.max(Date.now() + 120000, reset || 0);
        state.liveNote = "Live-Daten pausiert (GitHub-Anfrage-Limit), ich zeige den letzten Stand.";
        return;
      }
      if (!r.ok) { state.liveNote = "Live-Daten gerade nicht erreichbar."; return; }
      etag = r.headers.get("etag");
      const data = await r.json();
      state.liveNote = "";
      state.live = data;
      for (const e of data.log || []) {
        const key = `${e.t}|${e.asset}`;
        if (state.seenLog.has(key)) continue;
        state.seenLog.add(key);
        if (!state.firstLog && e.ok) celebrate(e);
      }
      state.firstLog = false;
    } catch (e) { state.liveNote = "Live-Daten gerade nicht erreichbar."; }
  }
  async function pollStatus() {
    try {
      const r = await fetch(`status.json?t=${Math.floor(Date.now() / 60000)}`, { cache: "no-cache" });
      if (r.ok) state.status = await r.json();
    } catch (e) { /* ignorieren */ }
  }

  function celebrate(e) {
    const pop = $("of-pop");
    const el = document.createElement("div");
    el.className = "pop";
    el.textContent = `+1 ${e.asset}${e.score ? " ★" + e.score : ""}`;
    pop.appendChild(el);
    for (let i = 0; i < 14; i++) {
      const c = document.createElement("i");
      c.className = "conf"; c.style.setProperty("--dx", `${(Math.random() - 0.5) * 160}px`); c.style.setProperty("--dy", `${-40 - Math.random() * 70}px`);
      c.style.background = ["#f59e0b", "#ec4899", "#14b8a6", "#8b5cf6", "#7cf0c9"][i % 5];
      pop.appendChild(c); setTimeout(() => c.remove(), 1600);
    }
    setTimeout(() => el.remove(), 3200);
    pollStatus();
  }

  /* ---------------- Events ---------------- */
  root.addEventListener("click", (ev) => {
    if (ev.target.closest(".inf-x")) { state.sel = null; return render(); }
    const el = ev.target.closest("[data-id]");
    if (el && ALL.some((a) => a.id === el.dataset.id)) { state.sel = state.sel === el.dataset.id ? null : el.dataset.id; render(); }
  });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) { pollLive(); pollStatus(); } });

  (async () => { await Promise.all([pollStatus(), pollLive()]); render(); })();
  setInterval(render, 1000);
  setInterval(pollLive, 75000);
  setInterval(pollStatus, 120000);
  setInterval(() => { state.idleSeed++; }, 45000);
})();
