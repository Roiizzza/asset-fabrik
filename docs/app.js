/* Asset-Fabrik: Galerie, Viewer, Downloads. Reines JS, keine Build-Schritte. */
(() => {
  const PAGE = 48;
  const $ = (id) => document.getElementById(id);
  const state = { all: [], cat: "alle", q: "", sort: "new", shown: PAGE, sel: new Set(), meta: null };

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
      [today, "letzte 24 h"],
      [Object.keys(state.meta.categories || {}).length, "Kategorien"],
      [tris.toLocaleString("de-DE"), "Dreiecke"],
    ].map(([n, l]) => `<div class="stat"><b>${n}</b><span>${l}</span></div>`).join("");
  }

  function renderChips() {
    const cats = state.meta.categories || {};
    const mk = (id, label, n) =>
      `<button class="chip" role="tab" data-cat="${esc(id)}" aria-selected="${state.cat === id}">${esc(label)}<small>${n}</small></button>`;
    $("chips").innerHTML = mk("alle", "Alle", state.all.length) + Object.entries(cats).map(([c, n]) => mk(c, c, n)).join("");
  }

  function filtered() {
    const q = state.q.trim().toLowerCase();
    let list = state.all.filter((a) => state.cat === "alle" || a.category === state.cat);
    if (q) list = list.filter((a) => [a.name, a.style, a.description, ...(a.tags || [])].join(" ").toLowerCase().includes(q));
    const s = state.sort;
    list = [...list];
    if (s === "old") list.sort((a, b) => a.created.localeCompare(b.created));
    else if (s === "name") list.sort((a, b) => a.name.localeCompare(b.name));
    else if (s === "tris") list.sort((a, b) => a.tris - b.tris);
    return list;
  }

  function render() {
    const list = filtered();
    const grid = $("grid");
    grid.innerHTML = list.slice(0, state.shown).map((a) => `
      <article class="card" data-id="${esc(a.id)}">
        <input class="pick" type="checkbox" aria-label="Auswählen" ${state.sel.has(a.id) ? "checked" : ""}>
        ${isNew(a) ? '<span class="badge">neu</span>' : (a.method === "trellis" ? '<span class="badge alt">Text→3D</span>' : "")}
        ${a.files.concept ? '<span class="ref" title="Mit KI-Referenzbild">Ref</span>' : ""}
        <div class="thumb"><img loading="lazy" src="${esc(a.files.preview)}" alt="${esc(a.name)}"></div>
        <div class="info"><h3>${esc(a.name)}</h3>
          <div class="row"><span>${esc(a.category)}${a.review ? " · ★" + a.review.score + (a.review.draft ? " · Entwurf" : "") : ""}</span><span>${(a.tris || 0).toLocaleString("de-DE")} Tris</span></div>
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
  }

  function renderSel() {
    const n = state.sel.size;
    $("selbar").hidden = n === 0;
    $("selcount").textContent = `${n} ausgewählt`;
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
    mv.setAttribute("poster", a.files.preview);
    const f = a.files, b = a.bytes || {};
    $("d-dl").innerHTML = [
      `<a class="btn primary" href="${esc(f.glb)}" download="${esc(a.id)}.glb">GLB · Godot ${b["model.glb"] ? "(" + fmtBytes(b["model.glb"]) + ")" : ""}</a>`,
      f.fbx ? `<a class="btn primary" href="${esc(f.fbx)}" download="${esc(a.id)}.fbx">FBX · Unity ${b["model.fbx"] ? "(" + fmtBytes(b["model.fbx"]) + ")" : ""}</a>` : "",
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
        const r = await fetch(a.files[key]);
        if (r.ok) zip.file(`${a.category}/${a.id}/${a.files[key].split("/").pop()}`, await r.blob());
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
