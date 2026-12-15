Du bist Art-Director einer Spiele-Asset-Fabrik. Erfinde {COUNT} NEUE, unterschiedliche 3D-Spiel-Assets (einzelne Objekte, kein Charakter-Rig, keine Szenen).

Vorgaben fuer diese Runde:
- Kategorien (je Asset eine davon, moeglichst verschieden): {CATEGORIES}
- Stilrichtungen zur Auswahl: {STYLES}
- Jedes Asset muss aus einfachen Primitiven (Boxen, Zylinder, Kegel, Kugeln, Torus, Prismen) in Blender modellierbar sein und mit ca. 1500 bis 8000 Dreiecken gut aussehen (setze `poly_budget` auf 3000 bis 8000, je nach Detailreichtum).
- Waehle Objekte, die aus Primitiven GUT aussehen: Hard-Surface-Props mit klaren geometrischen Einzelteilen (Fass, Kiste, Truhe, Turm, Laterne, Tisch, Regal, Schild, Brunnen, Bruecke, Tor, Lampe, Geraet, Schwert, Axt, Hammer, Schild, Zaun, Wagenrad, Container, Terminal ...). Jedes Objekt sollte aus mindestens 8 erkennbaren Einzelteilen bestehen.
- Vermeide: organische oder weiche Formen (Pilze, Pflanzen, Tiere, Obst, Stoff, Fell, freie Kristalle), filigrane Teile (Zangen, Scheren, Ketten), Fahrzeuge mit vielen Rundungen und alles, was erst durch Feinmodellierung erkennbar wird. Hoechstens eines von {COUNT} Assets darf so ein schwierigeres Objekt sein.
- Realistische Groesse in Metern (Breite, Tiefe, Hoehe).
- 1 bis 3 Materialien. Pro Material Farbe als Hex, roughness, metallic. Fuer Materialien, bei denen eine Textur sinnvoll ist (Holz, Stein, Stoff, Metall, Rost ...), gib `texture_prompt` an: eine Beschreibung einer nahtlos kachelbaren Textur.
- `image_prompt`: englischer Prompt fuer ein Konzeptbild (Objekt freigestellt, neutraler Hintergrund, Stil nennen).
- `trellis_prompt`: englische Kurzbeschreibung fuer einen Text-zu-3D-Generator, HOECHSTENS 77 Zeichen, konkret und visuell (Objekt, Material, Stil), z. B. "low-poly stylized wooden treasure chest with iron bands".
- `build_notes`: 3 bis 6 Saetze auf Englisch, wie das Objekt aus Primitiven zusammengesetzt wird (Teile, Proportionen, Positionen).

Bereits vorhanden oder in Arbeit, NICHT wiederholen und keine Varianten davon:
{EXISTING}

# Vom Nutzer als brauchbar markierte Assets (Art, Komplexitaet und Stil gerne aehnlich, aber keine Duplikate)
{LIKED}

Antworte AUSSCHLIESSLICH mit einem JSON-Array ohne Erklaerung. Jedes Element:
{
  "name": "Englischer Name, 2-4 Woerter",
  "category": "eine der Kategorien",
  "style": "Stil",
  "description": "1-2 Saetze Beschreibung (Deutsch)",
  "tags": ["tag1", "tag2", "tag3"],
  "poly_budget": 2500,
  "size_m": [breite, tiefe, hoehe],
  "materials": [{"name": "wood", "color": "#8b5a2b", "roughness": 0.8, "metallic": 0.0, "texture_prompt": "seamless tileable ... texture, top-down"}],
  "image_prompt": "...",
  "trellis_prompt": "max 77 Zeichen, englisch",
  "build_notes": "..."
}
