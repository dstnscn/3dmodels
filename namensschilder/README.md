# Namensschilder Collin & Logan

Zwei Namensschilder für die Bambus-Aufbewahrungskisten von Collin und Logan. Grundplatte mit abgerundeten Ecken, darauf erhabener Schriftzug (Poppins Bold) und ein umlaufender Rand. Links und rechts sitzt je ein Schlitz für Kabelbinder, damit sich das Schild zwischen den Bambusstreben festmachen lässt.

![Vorschau](vorschau.png)

## Dateien

| Datei | Beschreibung |
|---|---|
| `models/Namensschild_Collin.3mf` | Druckmodell Collin, zweifarbig (Platte + Schrift als Teile) |
| `models/Namensschild_Logan.3mf` | Druckmodell Logan, zweifarbig |
| `models/*_Platte.stl`, `models/*_Schrift.stl` | die beiden Teile einzeln als STL |
| `vector/*.svg` | 2D-Konturen (Platte + Relief) |
| `source/make_namensschilder.py` | parametrisches Skript (manifold3d, trimesh, shapely, matplotlib) |

## Maße

- Platte 170 × 50 mm, Ecken R 8 mm, 3 mm stark
- Schrift und Rand 1,6 mm erhaben, Gesamthöhe 4,6 mm
- Versalhöhe 23 mm, beide Namen auf gleicher Grundlinie
- Kabelbinder-Schlitze 3,2 × 7 mm (für Kabelbinder bis ca. 4,8 mm Breite), 74 mm von der Mitte

## Drucktipps

- Flach aufs Bett, keine Stützen nötig
- Zweifarbig per AMS/BMCU: Die 3MF enthält ein Objekt mit zwei Teilen – „Platte“ ist Filament 1, „Schrift“ (inkl. Rand) Filament 2. In Bambu Studio/OrcaSlicer einfach öffnen und den Slots die gewünschten Farben geben (z. B. Beige + Dunkelblau).
- Ohne Mehrfarbeinheit: Farbwechsel bei 3,0 mm Höhe (bei 0,2 mm Schichthöhe vor Schicht 16)
- 0,2 mm Schichthöhe, 3 Wände, 15 % Infill
- Befestigung mit Kabelbindern durch die Bambusstreben oder alternativ mit doppelseitigem Klebeband (Schlitze dann einfach ignorieren)

## Anpassen

Namen, Schrift und Maße stehen oben im Skript (`NAMES`, `FONT`, `W`, `H`, `T_BASE`, `T_RELIEF`, `TEXT_CAP_H`). Aufruf:

```
python3 source/make_namensschilder.py
```

Das Skript schreibt 3MF und STL nach `models/` und die SVGs nach `vector/`.
