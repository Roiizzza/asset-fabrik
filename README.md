# Asset-Fabrik

Ein GitHub-Repo, das **dauerhaft 3D-Modelle für Spiele erzeugt** und auf einer Website zum Download anbietet (Godot und Unity).

- **Nemotron 3 Ultra** (kostenloser NVIDIA-Endpoint) erfindet die Assets, **Kimi K3.1 Pro** schreibt die Blender-Skripte (mit Nemotron als Fallback), **Nemotron 3.5 Super VL** prüft die Vorschau visuell.
- **Ein einziger API-Key** (`NVIDIA_API_KEY`) genügt für alle diese Modelle und die Bildgenerierung.
- **NVIDIA-Bild-API** (FLUX) erzeugt Konzeptbilder und kachelbare Texturen.
- **Blender (headless in GitHub Actions)** baut daraus Modelle, rendert Vorschauen und exportiert **GLB** (Godot) und **FBX** (Unity).
- **GitHub Pages** zeigt alles als Galerie mit 3D-Viewer, Suche, Filter, Einzel-Download und ZIP-Auswahl.

## Einrichtung (einmalig, ca. 10 Minuten)

1. **Repo anlegen:** Dieses Verzeichnis als **öffentliches** GitHub-Repo pushen (öffentlich = unbegrenzte Actions-Minuten und kostenloses Pages).
2. **NVIDIA-Key:** Auf <https://build.nvidia.com> anmelden (Telefonverifizierung nötig) und einen API-Key erzeugen.
   Im Repo unter *Settings → Secrets and variables → Actions* das Secret `NVIDIA_API_KEY` anlegen.
   Optional: `OPENROUTER_API_KEY` als Fallback für Nemotron (nutzt die `:free`-Variante).
3. **Pages aktivieren:** *Settings → Pages → Source: GitHub Actions*.
4. **Workflow-Rechte:** *Settings → Actions → General → Workflow permissions: Read and write permissions*.
5. **Probe starten:** *Actions → „0 · API-Probe" → Run workflow*. Die Tabelle zeigt, welche Modelle dein Key erreicht. Nicht erreichbare Bildmodelle werden automatisch übersprungen. Läuft gar kein Bildmodell, entstehen Modelle trotzdem, nur mit Flächenfarben statt Texturen.
6. **Ersten Lauf auslösen:** *„1 · Ideen" → Run workflow*. Danach stößt der Ideen-Workflow den Build-Workflow selbst an.

Die Seite erscheint unter `https://<dein-name>.github.io/<repo>/`.

## Die Workflows

| Workflow | Takt | Aufgabe |
|---|---|---|
| `0 · API-Probe` | manuell | Prüft Key und verfügbare Modelle |
| `1 · Ideen` | alle 6 h | Nemotron erfindet neue Assets (Duplikatschutz, Kategorien ausgewogen) und legt sie in `queue/pending/` |
| `2 · Bauen` | alle 3 h | **Parallele Matrix** (3 Jobs gleichzeitig, je ein Asset): Bilder, Blender-Skript, Build, QA. Danach Sammeln, Commit und Website-Deploy |
| `3 · Wochen-Paket` | sonntags | ZIP mit allen neuen Assets als GitHub Release |
| `Keepalive` | montags | Verhindert, dass GitHub die Zeitpläne nach 60 Tagen Inaktivität abschaltet |
| `Website` | bei Änderungen an `docs/` | Deployt Handänderungen an der Seite |

Ideen, Bauen und Veröffentlichen sind getrennt. Dadurch laufen die Asset-Jobs parallel, ein Fehler stoppt nicht die anderen, und Ideen-Läufe warten nicht auf Builds. Die Queue sind einfache JSON-Dateien im Repo, es gibt keine Datenbank.

## Text-to-3D mit TRELLIS

**Microsoft TRELLIS** (gehostet bei NVIDIA) erzeugt aus einem kurzen englischen Prompt (max. 77 Zeichen, von Nemotron als `trellis_prompt` geschrieben) ein texturiertes 3D-Modell. Blender importiert es, vereinfacht es auf ca. 10.000 Dreiecke, skaliert es auf die Zielgröße und exportiert GLB und FBX. Danach folgen dieselbe QA und Bildprüfung wie sonst.
Ist TRELLIS nicht erreichbar oder das Ergebnis schlecht (Review-Score unter 5), baut die Pipeline das Asset automatisch per Blender-Skript. Abschalten: `trellis.enabled: false` in `pipeline/config.yaml`.

Der Image-Modus von TRELLIS ist im kostenlosen Preview-Endpoint **nicht** nutzbar: Er akzeptiert nur vier vordefinierte Beispielbilder. Das FLUX-Referenzbild ist deshalb nur eine Illustration der Idee und nicht die Vorlage für das Modell.

## Zwei Prüfdurchläufe pro Asset

Ein Vision-Modell (Nemotron 3.5 Super VL) bekommt ein Bild mit **vier Ansichten** (3/4, vorne, seitlich, hinten), vergibt einen Score von 1 bis 10 und schreibt Korrekturen **für die jeweils zuständige KI**:

| Problem | Geht an | Aktion |
|---|---|---|
| Form, Proportionen, fehlende oder schwebende Teile | Modellier-KI (Kimi/Nemotron) | überarbeitet ihr Blender-Skript (bei TRELLIS: ein Textmodell schreibt den 77-Zeichen-Prompt neu) |
| Textur falsch oder unlesbar | Bild-KI (FLUX) | erzeugt die Textur mit verbessertem Prompt neu |
| Grundfarbe falsch | direkt in die Material-Spec | Farbe wird ersetzt |

Ablauf: bauen, **Prüfung 1**, Korrekturen, neu bauen, **Prüfung 2**. Behalten wird die Version mit dem besseren Score, bei Gleichstand die spätere. Vor dem Bauen analysiert die Vision-KI das Konzeptbild (Teile, Proportionen, Details, Farben). Die Farben und Texturen der Materialien werden an das Bild angepasst. Zwei Modellier-KIs bauen dann parallel eine Version: Kimi/Nemotron aus dem Text und der Beispiel-Skripte der bestbewerteten Assets, und Nemotron VL mit Blick auf das Konzeptbild (`review.vision_candidates`). Beide werden geprüft, die bessere wird mit den Korrekturen von beiden KIs neu gebaut (die VL-KI sieht dabei Referenz und Modell nebeneinander), und wieder geprüft. Diese Analyse bekommt die Modellier-KI als Vorgabe, und die Prüf-KI vergleicht das Modell direkt mit dem Konzeptbild. Sie bewertet vier Kriterien (Form, Teile, Proportionen, Details), aus denen der Score berechnet wird. Assets unter `review.draft_below` (6) tragen auf der Website das Badge „Entwurf“. Die Ideen-KI bevorzugt Hard-Surface-Props mit klaren Einzelteilen. Ein Score ab 9 ohne Beanstandungen überspringt die Korrektur. Liegt der beste Score unter dem Mindestwert (`review.accept_score`, bei TRELLIS `trellis.min_score`), gilt der Weg als gescheitert und die Pipeline probiert den anderen. Der Verlauf steht in `meta.json` (`review_history`) und auf der Website unter „Technische Daten".

## Endlosschleife

Nach jedem erfolgreichen Bau-Lauf entscheidet der Job `loop` (`pipeline/next_step.py`), was als Nächstes passiert: sind Specs in der Queue, startet er wieder „Bauen", ist sie leer, startet er „Ideen". So läuft die Fabrik ohne Wartezeit durch, bis das Tageslimit (`build.max_assets_per_day`) erreicht ist. Schutz vor Endlosschleifen: Es wird nur weitergemacht, wenn in den letzten 90 Minuten mindestens ein Asset fertig wurde. Ab dem nächsten UTC-Tag, bzw. nach einem Ausfall, übernehmen die Cron-Zeitpläne wieder.

## Wie ein Asset entsteht

```
Ideen (Nemotron)  →  queue/pending/<id>.json
   └─ Bauen (pro Asset, parallel):
        1. FLUX: Konzeptbild + Texturen            (optional)
        2. Nemotron schreibt build() für Blender
        3. Sicherheitsprüfung des Skripts (AST-Allowlist, kein Netzwerk/Dateizugriff, keine Secrets in der Umgebung)
        4. Blender: Mesh bauen, joinen, normalisieren, UV, Vorschau, GLB + FBX
        5. QA: Dreiecksbudget, Dateigröße, gültige GLB, Vorschau nicht leer
        6. Zwei KI-Prüfdurchläufe (siehe unten)
        7. Bei Blender- oder QA-Fehlern bekommt das Skriptmodell den Fehlertext und repariert das Skript (bis 3 Versuche)
   └─ Sammeln: docs/assets/<id>/ + docs/catalog.json  →  Pages-Deploy
```

Fehlgeschlagene Specs werden bis zu 3 Mal in späteren Läufen neu versucht und landen danach in `queue/failed/` (mit Fehlertext).

## Lokal testen

```bash
pip install -r requirements.txt bpy        # oder Blender installieren
cd pipeline
MOCK=1 python ideas.py --out /tmp/ideas    # Mock-Modus: kein API-Key nötig
python queue_ops.py --src /tmp/ideas
MOCK=1 python generate.py --id <id> --out /tmp/out
python collect.py --artifacts /tmp/out
python -m http.server --directory ../docs 8000
```

Mit echtem Key: `export NVIDIA_API_KEY=nvapi-...` und ohne `MOCK`.

## Einstellungen (`pipeline/config.yaml`)

**Modelle pro Aufgabe** stehen unter `nvidia.models` (`ideas`, `mesh`, `review`). Jede Liste ist eine Fallback-Kette: Das erste erreichbare Modell wird genutzt. Welche Modelle dein Key wirklich erreicht, zeigt der Workflow „0 · API-Probe". Die Vision-Prüfung lässt sich unter `review.enabled` abschalten.

Takt der Workflows steht in `.github/workflows/*.yml` (`cron`). In der Config stehen Ideen pro Lauf, Kategorien und Stile, Dreiecksbudget, Texturgröße und das **Tageslimit** `max_assets_per_day` (Standard 48), das das kostenlose Kontingent schützt.

## Wichtige Hinweise

- **Free-Tier-Grenzen:** Der kostenlose NVIDIA-Endpoint ist ein Prototyping-Angebot mit ca. 40 Requests/Minute. Pro Asset fallen etwa 2 bis 4 Chat- und 1 bis 3 Bild-Anfragen an. Der Client drosselt auf 10 RPM pro Job (3 Jobs = 30 RPM), wiederholt bei 429 mit Backoff und stoppt bei Ausschöpfung eines Limits sauber. Ob und wann Credits oder Endpoints ablaufen, entscheidet NVIDIA. Bei einem Ausfall zeigt die Website einfach weiter die vorhandenen Modelle, und der Workflow eröffnet ein Issue.
- **Lizenz der Assets:** `config.yaml` setzt `CC0-1.0` als Voreinstellung. Prüfe vor kommerzieller Nutzung die *NVIDIA API Trial Terms* und die Lizenz des genutzten Bildmodells. FLUX.1-schnell steht unter Apache 2.0. FLUX.1-dev ist meines Wissens nicht für kommerzielle Nutzung freigegeben. Die Reihenfolge der Bildmodelle steht in `config.yaml`, schnell zuerst.
- **Qualität:** Die Modelle sind stilisierte Low-Poly-Assets aus Primitiven und keine fotorealistischen Meshes. Nemotron ist ein Textmodell und sieht die Ergebnisse nicht, die QA ist deshalb regelbasiert.
- **Repo-Größe:** Ein Asset belegt ca. 50 bis 150 KB. Bei Tageslimit 24 sind das grob 1 GB pro Jahr. Die Pages-Seite darf maximal 1 GB groß sein. Wird es eng, archiviere ältere Assets als Release-ZIP und lösche sie aus `docs/assets/`.
- **Unity und GLB:** FBX funktioniert in Unity direkt. Für GLB braucht Unity das Paket *glTFast*.


## Brauchbare Modelle markieren

Auf der Website hat jedes Modell einen Button „☐ brauchbar“. Im Detaildialog kannst du dazu eine eigene Kategorie wählen oder eintippen (Waffen, Möbel, Gebäude …). Der Filter „✓ Brauchbar“ zeigt nur diese, gruppiert nach deiner Kategorie, und ein Button lädt alle als ZIP herunter (Ordner pro Kategorie).

Die Auswahl steht zuerst nur in deinem Browser. Mit „Dauerhaft speichern“ öffnet sich ein vorausgefülltes GitHub-Issue. Absenden genügt: Der Workflow `4 · Auswahl speichern` übernimmt es in `docs/curated.json` (nur wenn das Issue von dir als Repo-Besitzer stammt), schließt das Issue und aktualisiert die Website. Die Pipeline lernt daraus: Als brauchbar markierte Skript-Assets dienen als Vorbilder beim Modellieren, und die Ideen-KI bekommt sie als Beispiele.


## TRELLIS ist der Hauptweg

Die Modelle entstehen primär per **Text-zu-3D mit Microsoft TRELLIS**. Bild-zu-3D ist im kostenlosen Preview-Endpoint von NVIDIA nicht möglich: Er akzeptiert nur 4 fest vorgegebene Beispielbilder (laut API-Doku), eigene Bilder werden mit HTTP 422 abgelehnt. Der Prompt darf höchstens 77 Zeichen lang sein.

Die Qualität kommt deshalb aus dem Drumherum:
1. Die Vision-KI analysiert das Konzeptbild (Form, Material, Farben). Daraus entstehen drei Prompt-Varianten (Form zuerst, Material und Farbe zuerst, Details zuerst).
2. TRELLIS erzeugt pro Variante einen Kandidaten, mit leicht unterschiedlichen CFG-Werten und Seeds.
3. Die Prüf-KI vergleicht jeden Kandidaten mit dem Konzeptbild und die beste Variante gewinnt.
4. Bei Mängeln schreibt eine Text-KI den Prompt neu, und TRELLIS erzeugt zwei neue Kandidaten.
5. Der gehostete Dienst antwortet oft mit HTTP 500. Jeder Aufruf wird deshalb bis zu 25 Minuten lang mit neuem Seed und wachsender Wartezeit wiederholt (`trellis.retry_window_min`). Fällt TRELLIS ganz aus, bleibt die Idee in der Warteschlange, ohne dass ein Versuch verbraucht wird, und wird beim nächsten Lauf erneut versucht.

Das Blender-Skript ist nur noch Reserve (`trellis.script_fallback: true` schaltet es wieder zu).
