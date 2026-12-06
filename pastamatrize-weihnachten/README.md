# Pastamatrize Weihnachten – Philips Pasta Maker Avance / 7000

Matrize für Linien-Nudeln mit Tannenbaum, Schneemann und Lebkuchenmann. Passt in den Philips Pasta Maker der Avance Collection und der Serie 7000 (HR2353–HR2358, HR2365, HR2375, HR2378, HR2380–HR2382, HR2660, HR2665).

![Vorschau](vorschau.png)

![Nudelformen](nudeln.png)

## Dateien

| Datei | Beschreibung |
|---|---|
| `models/Pastamatrize_Weihnachten.3mf` | Druckmodell |
| `models/Pastamatrize_Weihnachten.stl` | dasselbe Modell als STL |
| `vector/Pastamatrize_Weihnachten_Motive.svg` | Schlitzkonturen der Motive in mm |
| `source/make_die.py` | parametrisches Skript (trimesh, manifold3d, shapely) |

## Maße

- Außen Ø 78,9 mm (Kragen, leicht konisch), unten Ø 65,7 mm, Höhe 29 mm
- Kammer Ø 50 mm, oben Ø 59 mm, Zentrierzapfen Ø 8,1 mm
- V-Nut mit 2,4-mm-Schlitz am Kragen als Verdrehsicherung
- Lochboden 9,4 mm: 3 mm gerade Führung am Austritt, 2 mm Schweißkammer, darüber Einlauftaschen mit Haltestegen für die Innenteile
- Motive je ca. 17 mm, Schlitzbreite 1,2 mm (= Wandstärke der Nudel)

Das Gehäuse ist eigenständig modelliert, die Maße wurden an einer passenden Matrize vermessen.

## Drucktipps

- PETG, 0,2 mm Schichthöhe, 8–10 Wände, 100 % Infill
- Austrittsseite (Unterseite mit den Motiven) aufs Bett, keine Stützen nötig
- Ungetestet: Wenn der Teig nicht sauber durchkommt, `SLOT` im Skript auf 1,4 mm erhöhen; wenn Stege brechen, `RIB` auf 2 mm
- Nudeln mit dem Pastaschneider kurz abschneiden
