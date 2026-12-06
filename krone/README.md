# Krone

Massive Deko-Krone mit 8 Zacken, abwechselnd hoch (mit Rautenfenster) und niedrig, Kugeln auf den Spitzen, Wulst oben und unten am Band und Schmucksteinen auf dem Band. Auf Stabilität ausgelegt: Keine Stelle ist dünner als ca. 3,2 mm.

![Vorschau](vorschau.png)

## Dateien

| Datei | Beschreibung |
|---|---|
| `models/Krone_4mm.3mf` | Druckmodell (4 mm Zackenstärke) |
| `models/Krone_4mm.stl` | dasselbe Modell als STL |
| `source/make_krone.py` | parametrisches Skript (manifold3d, shapely, trimesh) |

## Maße

- Innen Ø 87 mm unten, 92 mm oben am Band (Wände um 7° ausgestellt)
- Außen Ø 99 mm am Boden, 116,5 mm über die Kugeln, Höhe 60,5 mm
- Band 20 mm hoch, 5 mm stark; Zacken 4 mm stark, Hals unter den Kugeln 6–7 mm breit
- Kugeln Ø 11 mm (hohe Zacken) und Ø 8,6 mm (niedrige Zacken)
- ca. 52 cm³ Volumen

## Drucktipps

- PLA oder PETG, 0,2 mm Schichthöhe, 3–4 Wände, 15–20 % Infill
- Aufrecht drucken, flache Unterseite aufs Bett, keine Stützen nötig
- Andere Größe: `R0` (Radius) im Skript ändern; für noch mehr Stabilität `ZACK_T` erhöhen
