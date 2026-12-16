/* Asset-Fabrik: Galerie, Viewer, Downloads. Reines JS, keine Build-Schritte. */
(() => {
  const PAGE = 48;
  const $ = (id) => document.getElementById(id);
  const RAW = "https://raw.githubusercontent.com/Roiizzza/asset-fabrik/main/docs/";   // FBX liegen nur im Repo, nicht auf Pages
  const state = { all: [], cat: "alle", q: "", sort: "new", shown: PAGE, sel: new Set(), meta: null,
                  mode: "all", cur: {}, pend: {} };
  const PEND_KEY = "asset-fabrik-pending-v1";
  const DEFAULT_CATS = ["Props", "Waffen", "Möbel", "Gebäude", "Umgebung", "Fahrzeuge", "Sci-Fi", "Fantasy", "Charakter-Zubehör", "Deko", "Sonstiges"];

  /* Auswahl: veröffentlichter Stand (curated.json) + noch nicht gespeicherte Änderungen (localStorage) */
  const cur = (id) => (id in state.pend ? state.pend[id] : state.cur[id]) || null;    // {usable, category} oder null
  const isOk = (id) => !!cur(id)?.usable;
  const catOf = (a) => (state.mode === "ok" && isOk(a.id) ? cur(a.id).category : a.category);
  function savePend() { try { localStorage.setItem(PEND_KEY, JSON.stringify(state.pend)); } catch (e) { /* ignorieren */ } }
  function setCur(id, usable, category) {
    const a = state.all.find((x) => x.id === id);
    const val = usable ? { usable: true, category: (category || cur(id)?.category || a?.category || "Sonstiges").trim().slice(0, 40) } : null;
    const base = state.cur[id] || null;
    const same = JSON.stringify(val) === JSON.stringify(base);
    if (same) delete state.pend[id]; else state.pend[id] = val;
    savePend();
  }

  const fmtBytes = (n) => (n >= 1e6 ? (n / 1e6).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1e3)) + " KB");
  const fmtDate = (s) => new Date(s).toLocaleDateString("de-DE", { day: "2-digit", month: "short", year: "numeric" });
  const isNew = (a) => Date.now() - new Date(a.created).getTime() < 48 * 3600e3;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  async function load() {
    try {
      const res = await fetch("catalog.json", { cache: "no-cache" });
      state.meta = await res.json();
      state.all = state.meta.assets || [];
    } catch (e) {
      state.meta = { assets: [], categories: {} };
    }
    try {
      const r = await fetch("curated.json", { cache: "no-cache" });
      state.cur = (await r.json()).items || {};
    } catch (e) { state.cur = {}; }
    try {
      state.pend = JSON.parse(localStorage.getItem(PEND_KEY) || "{}");
      for (const id of Object.keys(state.pend)) {          // schon gespeicherte Änderungen aus dem Zwischenspeicher entfernen
        if (JSON.stringify(state.pend[id]) === JSON.stringify(state.cur[id] || null)) delete state.pend[id];
      }
      savePend();
    } catch (e) { state.pend = {}; }
    setupLinks();
    renderStats();
    renderChips();
    render();
    const id = decodeURIComponent(location.hash.slice(1));
    if (id) openAsset(id);
  }

  function setupLinks() {
    const m = location.hostname.match(/^(.+)\.github\.io$/);
    const repo = location.pathname.split("/").filter(Boolean)[0];
    if (m && repo) {
      $("repo").href = `https://github.com/${m[1]}/${repo}`;
      $("releases").href = `https://github.com/${m[1]}/${repo}/releases`;
    } else {
      $("repo").remove();
      $("releases").remove();
    }
    const lic = state.meta.license;
    $("license").textContent = lic ? `Lizenz der Assets: ${lic.assets}. ${lic.note}` : "";
  }

  function renderStats() {
    const a = state.all;
    const today = a.filter((x) => Date.now() - new Date(x.created).getTime() < 24 * 3600e3).length;
    const tris = a.reduce((s, x) => s + (x.tris || 0), 0);
    $("stats").innerHTML = [
      [a.length, "Modelle"],
      [a.filter((x) => isOk(x.id)).length, "brauchbar"],
      [today, "letzte 24 h"],
      [Object.keys(state.meta.categories || {}).length, "Kategorien"],
      [tris.toLocaleString("de-DE"), "Dreiecke"],
    ].map(([n, l]) => `<div class="stat"><b>${n}</b><span>${l}</span></div>`).join("");
  }

  function renderChips() {
    const cats = {};
    for (const a of modeList()) cats[catOf(a)] = (cats[catOf(a)] || 0) + 1;
    const mk = (id, label, n) =>
      `<button class="chip" role="tab" data-cat="${esc(id)}" aria-selected="${state.cat === id}">${esc(label)}<small>${n}</small></button>`;
    $("chips").innerHTML = mk("alle", "Alle", modeList().length) +
      Object.entries(cats).sort((x, y) => x[0].localeCompare(y[0])).map(([c, n]) => mk(c, c, n)).join("");
  }

  function modeList() {
    return state.all.filter((a) => (!state.pack || (state.pack === "_none" ? !a.theme : a.theme === state.pack)) && (state.mode === "all" || (state.mode === "ok" ? isOk(a.id) : !cur(a.id))));
  }

  function filtered() {
    const q = state.q.trim().toLowerCase();
    let list = modeList().filter((a) => state.cat === "alle" || catOf(a) === state.cat);
    if (q) list = list.filter((a) => [a.name, a.style, a.description, ...(a.tags || [])].join(" ").toLowerCase().includes(q));
    const s = state.sort;
    list = [...list];
    if (s === "old") list.sort((a, b) => a.created.localeCompare(b.created));
    else if (s === "name") list.sort((a, b) => a.name.localeCompare(b.name));
    else if (s === "lager") { const pk = (z) => z.theme || "~"; list.sort((p, q) => pk(p).localeCompare(pk(q)) || catOf(p).localeCompare(catOf(q)) || p.name.localeCompare(q.name)); }
    else if (s === "tris") list.sort((a, b) => a.tris - b.tris);
    return list;
  }

  function render() {
    const list = filtered();
    const grid = $("grid");
    grid.innerHTML = list.slice(0, state.shown).map((a) => `
      <article class="card ${isOk(a.id) ? "is-ok" : ""} ${a.files.concept ? "has-ref" : ""}" data-id="${esc(a.id)}">
        <input class="pick" type="checkbox" aria-label="Auswählen" ${state.sel.has(a.id) ? "checked" : ""}>
        ${isNew(a) ? '<span class="badge">neu</span>' : (a.method === "trellis" ? '<span class="badge alt">Text→3D</span>' : "")}
        ${a.files.concept ? '<span class="ref" title="Mit KI-Referenzbild">Ref</span>' : ""}
        <button class="ok" title="Als brauchbar markieren">${isOk(a.id) ? "✓ brauchbar" : "☐ brauchbar"}</button>
        <div class="thumb"><img loading="lazy" src="${esc(a.files.preview)}" alt="${esc(a.name)}"></div>
        <div class="info"><h3>${esc(a.name)}</h3>
          <div class="row"><span>${isOk(a.id) ? `<b class="curcat-badge">${esc(cur(a.id).category)}</b>` : esc(a.category)}${a.review ? " · ★" + a.review.score + (a.review.draft ? " · Entwurf" : "") : ""}</span><span>${(a.tris || 0).toLocaleString("de-DE")} Tris</span></div>
        </div>
      </article>`).join("");
    $("more").hidden = list.length <= state.shown;
    const empty = $("empty");
    empty.hidden = list.length > 0;
    if (!list.length) {
      empty.textContent = state.all.length
        ? "Keine Treffer für diese Suche."
        : "Noch keine Modelle. Der erste Lauf der Pipeline füllt diese Seite automatisch.";
    }
    renderSel();
    renderSave();
  }

  function renderSel() {
    const n = state.sel.size;
    $("selbar").hidden = n === 0;
    $("selcount").textContent = `${n} ausgewählt`;
  }

  function renderSave() {
    const n = Object.keys(state.pend).length;
    $("savebar").hidden = n === 0;
    $("savecount").textContent = `${n} Änderung${n === 1 ? "" : "en"} der Auswahl noch nicht dauerhaft gespeichert (nur in diesem Browser)`;
    $("okbar").hidden = state.mode !== "ok" || !modeList().length;
    const cats = new Set([...DEFAULT_CATS, ...Object.values({ ...state.cur }).map((v) => v.category)]);
    $("catlist").innerHTML = [...cats].map((c) => `<option value="${esc(c)}">`).join("");
  }

  /* Änderungen dauerhaft speichern: vorausgefülltes GitHub-Issue, das ein Workflow ins Repo übernimmt (nur vom Besitzer) */
  function saveToRepo() {
    const m = location.hostname.match(/^(.+)\.github\.io$/);
    const repo = location.pathname.split("/").filter(Boolean)[0];
    if (!m || !repo) return alert("Speichern geht nur auf der GitHub-Pages-Seite.");
    const entries = Object.entries(state.pend);
    const chosen = {};
    let url = "";
    for (const [id, v] of entries) {
      const next = { ...chosen, [id]: v || { usable: false } };
      const body = "```json\n" + JSON.stringify({ curate: next }) + "\n```";
      const u = `https://github.com/${m[1]}/${repo}/issues/new?title=${encodeURIComponent("curate: " + Object.keys(next).length + " Aenderungen")}&body=${encodeURIComponent(body)}`;
      if (u.length > 7000 && Object.keys(chosen).length) break;
      Object.assign(chosen, { [id]: v || { usable: false } });
      url = u;
    }
    if (entries.length > Object.keys(chosen).length) alert("Es sind viele Änderungen. Ich speichere jetzt den ersten Teil; danach die Seite neu laden und nochmal „Dauerhaft speichern“ klicken.");
    window.open(url, "_blank", "noopener");
  }

  /* ---------- Detailansicht ---------- */
  function setView(view) {
    const showRef = view === "ref";
    document.querySelectorAll(".vtab").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.view === view)));
    $("refimg").hidden = !showRef;
    $("refnote").hidden = !showRef;
    const hasViewer = !!customElements.get("model-viewer");
    $("mv").hidden = showRef || !hasViewer;
    $("fallback").hidden = showRef || hasViewer;
  }

  function openAsset(id) {
    const a = state.all.find((x) => x.id === id);
    if (!a) return;
    $("d-name").textContent = a.name;
    $("d-meta").textContent = `${a.category} · ${a.style} · ${fmtDate(a.created)}`;
    $("d-desc").textContent = a.description || "";
    $("d-tags").innerHTML = (a.tags || []).map((t) => `<span class="tag">#${esc(t)}</span>`).join("");
    const mv = $("mv");
    const fb = $("fallback");
    const hasViewer = !!customElements.get("model-viewer");
    fb.hidden = hasViewer;          // Bild-Fallback, falls das CDN blockiert ist
    mv.hidden = !hasViewer;
    if (!hasViewer) fb.src = a.files.preview;
    mv.setAttribute("src", a.files.glb);
    const refTab = document.querySelector('.vtab[data-view="ref"]');
    refTab.hidden = !a.files.concept;          // Tab nur, wenn es ein Referenzbild gibt
    $("vtabs").hidden = !a.files.concept;
    if (a.files.concept) $("refimg").src = a.files.concept;
    $("refnote").textContent = a.method === "trellis"
      ? "Unabhängiges KI-Referenzbild zur Idee. Das 3D-Modell wurde per Text-zu-3D (Microsoft TRELLIS) erzeugt, Abweichungen sind normal."
      : "Dieses Bild hat die Bild-KI als Vorlage erzeugt. Das 3D-Modell wurde separat aus Beschreibung und Proportionen gebaut, Abweichungen sind normal.";
    setView("3d");
    state.openId = id;
    $("d-ok").checked = isOk(id);
    $("d-catwrap").hidden = !isOk(id);
    $("d-cat").value = cur(id)?.category || a.category;
    mv.setAttribute("poster", a.files.preview);
    const f = a.files, b = a.bytes || {};
    $("d-dl").innerHTML = [
      `<a class="btn primary" href="${esc(f.glb)}" download="${esc(a.id)}.glb">GLB · Godot ${b["model.glb"] ? "(" + fmtBytes(b["model.glb"]) + ")" : ""}</a>`,
      f.fbx ? `<a class="btn primary fbx-dl" href="${esc(RAW + f.fbx)}" data-name="${esc(a.id)}.fbx">FBX · Unity ${b["model.fbx"] ? "(" + fmtBytes(b["model.fbx"]) + ")" : ""}</a>` : "",
      `<a class="btn" href="${esc(f.preview)}" download="${esc(a.id)}.webp">Vorschau</a>`,
      f.concept ? `<a class="btn" href="${esc(f.concept)}" download="${esc(a.id)}-concept.webp">Konzeptbild</a>` : "",
      f.script ? `<a class="btn" href="${esc(f.script)}" target="_blank" rel="noopener">Blender-Skript</a>` : "",
    ].join("");
    const d = a.dims || [];
    $("d-tech").innerHTML = [
      ["Dreiecke", (a.tris || 0).toLocaleString("de-DE")],
      ["Maße (B×T×H)", d.length ? d.map((x) => x.toFixed(2)).join(" × ") + " m" : "–"],
      ["Materialien", (a.materials || []).join(", ")],
      ["KI-Prüfung", a.review ? `${a.review.score}/10${a.review.draft ? " (Entwurf)" : ""} · ${a.review.passes} Durchläufe (${(a.review.scores || []).join(" → ")})${a.review.criteria ? " · Form " + a.review.criteria.silhouette + ", Teile " + a.review.criteria.teile + ", Proportion " + a.review.criteria.proportionen + ", Details " + a.review.criteria.details : ""}` : "–"],
      ["Erzeugt mit", a.method === "trellis" ? "Text-to-3D (TRELLIS)" : "Blender-Skript (KI-Code)"],
      ["ID", a.id],
    ].map(([k, v]) => `<tr><td>${k}</td><td>${esc(v)}</td></tr>`).join("");
    history.replaceState(null, "", "#" + encodeURIComponent(id));
    $("dlg").showModal();
  }

  async function zipSelection() {
    const btn = $("zipsel");
    if (typeof JSZip === "undefined") return alert("ZIP-Bibliothek konnte nicht geladen werden.");
    btn.disabled = true;
    const zip = new JSZip();
    let i = 0;
    for (const id of state.sel) {
      const a = state.all.find((x) => x.id === id);
      if (!a) continue;
      btn.textContent = `Lade ${++i}/${state.sel.size} …`;
      for (const key of ["glb", "fbx", "preview"]) {
        if (!a.files[key]) continue;
        const r = await fetch(key === "fbx" ? RAW + a.files[key] : a.files[key]);
        if (r.ok) zip.file(`${isOk(a.id) ? cur(a.id).category : a.category}/${a.id}/${a.files[key].split("/").pop()}`, await r.blob());
      }
    }
    const blob = await zip.generateAsync({ type: "blob" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "assets-auswahl.zip";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 5000);
    btn.disabled = false;
    btn.textContent = "Auswahl als ZIP";
  }

  /* ---------- Events ---------- */
  $("q").addEventListener("input", (e) => { state.q = e.target.value; state.shown = PAGE; render(); });
  // Lagerist: Inventar-Zusammenfassung
  fetch("inventory.json", { cache: "no-cache" }).then((r) => r.json()).then((i) => {
    const packs = Object.entries(i.by_pack || {}).map(([k, v]) => `${k}: ${v.count}`).join(" · ");
    $("lb-sum").textContent = `${i.count} Assets · ${i.usable} brauchbar · ${packs}` + (i.problems?.length ? ` · ⚠ ${i.problems.length} Auffälligkeiten` : " · alles sortiert ✓");
  }).catch(() => { $("lb-sum").textContent = "Inventar wird beim nächsten Build erstellt."; });
  // Pakete (Themen) aus status.json: Mittelalter-Fantasy, Sci-Fi ...
  state.pack = "";
  fetch("status.json", { cache: "no-cache" }).then((r) => r.json()).then((s) => {
    const sel = $("pack"); const have = new Set(state.all.map((a) => a.theme).filter(Boolean));
    for (const t of s.themes || []) if (have.has(t.slug) || t.assets) sel.insertAdjacentHTML("beforeend", `<option value="${esc(t.slug)}">📦 ${esc(t.name)} (${t.assets})</option>`);
    sel.insertAdjacentHTML("beforeend", `<option value="_none">Ohne Paket (gemischt)</option>`);
  }).catch(() => {});
  $("pack").addEventListener("change", (e) => { state.pack = e.target.value; state.cat = "alle"; state.shown = PAGE; renderChips(); render(); });
  $("mode").addEventListener("change", (e) => { state.mode = e.target.value; state.cat = "alle"; state.shown = PAGE; renderChips(); render(); });
  $("savebtn").addEventListener("click", saveToRepo);
  $("undobtn").addEventListener("click", () => { state.pend = {}; savePend(); renderStats(); renderChips(); render(); });
  $("zipok").addEventListener("click", () => { state.sel = new Set(modeList().map((a) => a.id)); renderSel(); zipSelection(); });
  $("d-ok").addEventListener("change", (e) => {
    setCur(state.openId, e.target.checked, $("d-cat").value);
    $("d-catwrap").hidden = !e.target.checked;
    renderStats(); renderChips(); render();
  });
  $("d-cat").addEventListener("change", (e) => {
    if (!isOk(state.openId)) return;
    setCur(state.openId, true, e.target.value || "Sonstiges");
    renderStats(); renderChips(); render();
  });
  // FBX liegen im Repo (raw.githubusercontent), nicht auf Pages: per Blob laden, damit der Browser sie speichert statt anzeigt
  document.addEventListener("click", async (e) => {
    const l = e.target.closest?.(".fbx-dl"); if (!l) return; e.preventDefault();
    const t = l.textContent; l.textContent = "Lade …";
    try { const r = await fetch(l.href); const u = URL.createObjectURL(await r.blob()); const d = document.createElement("a"); d.href = u; d.download = l.dataset.name; d.click(); setTimeout(() => URL.revokeObjectURL(u), 4000); }
    catch { window.open(l.href, "_blank"); }
    l.textContent = t;
  });
  $("sort").addEventListener("change", (e) => { state.sort = e.target.value; render(); });
  $("more").addEventListener("click", () => { state.shown += PAGE; render(); });
  $("chips").addEventListener("click", (e) => {
    const c = e.target.closest(".chip");
    if (!c) return;
    state.cat = c.dataset.cat; state.shown = PAGE; renderChips(); render();
  });
  $("grid").addEventListener("click", (e) => {
    const card = e.target.closest(".card");
    if (!card) return;
    const id = card.dataset.id;
    if (e.target.classList.contains("ok")) {
      setCur(id, !isOk(id));
      renderStats(); renderChips(); return render();
    }
    if (e.target.classList.contains("pick")) {
      e.target.checked ? state.sel.add(id) : state.sel.delete(id);
      return renderSel();
    }
    openAsset(id);
  });
  $("clearsel").addEventListener("click", () => { state.sel.clear(); render(); });
  $("zipsel").addEventListener("click", zipSelection);
  $("vtabs").addEventListener("click", (e) => { const b = e.target.closest(".vtab"); if (b) setView(b.dataset.view); });
  $("dlgclose").addEventListener("click", () => $("dlg").close());
  $("dlg").addEventListener("click", (e) => { if (e.target === $("dlg")) $("dlg").close(); });
  $("dlg").addEventListener("close", () => { history.replaceState(null, "", location.pathname); $("mv").removeAttribute("src"); });

  load();
})();
