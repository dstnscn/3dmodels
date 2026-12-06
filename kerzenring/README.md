# Kerzenring

Schlichter Kerzenring für 4 Kerzen mit Ø 14 mm, im Stil der Holz-Geburtstagsringe. Die oberen Kanten sind gerundet, unten hat er eine kleine 45°-Fase. Dazu gibt es einen kleinen Passtest-Streifen, mit dem du die Lochgröße vorher an den eigenen Kerzen prüfen kannst.

![Vorschau](vorschau.png)

## Dateien

| Datei | Beschreibung |
|---|---|
| `models/Kerzenring_4er_14mm.3mf` | Druckmodell: Ring mit 4 Kerzenlöchern Ø 14,4 mm |
| `models/Passtest_14-14.8mm.3mf` | Teststreifen mit Löchern Ø 14,0 / 14,2 / 14,4 / 14,6 / 14,8 mm, Kerbe auf der 14,0er-Seite |
| `models/*.stl` | dieselben Modelle als STL |
| `source/make_kerzenring.py` | parametrisches Skript (manifold3d, trimesh) |

## Maße

- Ring: Außen-Ø 150 mm, Innen-Ø 90 mm, Breite 30 mm, Höhe 20 mm
- 4 Kerzenlöcher im 90°-Abstand auf Ø 120 mm, jeweils Ø 14,4 mm, 13 mm tief, 1 mm Fase am Rand
- Boden unter den Löchern 7 mm, ca. 215 cm³ Volumen
- Passtest: 104 × 22 × 12 mm, Löcher 9 mm tief

## Drucktipps

- Zuerst den Passtest drucken (dauert nur ein paar Minuten). Wenn 14,4 mm nicht passt, `HOLE_D` im Skript anpassen und neu erzeugen.
- Flach aufs Bett legen, keine Stützen nötig
- 0,2 mm Schichthöhe, 3 Wände, 15 % Infill
- Holz-Filament (PLA + Holzfasern) für die Holzoptik
- PLA und PETG werden bei Wärme weich, also Kerzen nicht bis zum Ring herunterbrennen lassen

## Anpassen

Alle Maße stehen als Parameter oben im Skript (`R_OUT`, `R_IN`, `H`, `HOLE_D`, `HOLE_DEPTH`, `N_CANDLES`). Aufruf:

```
python3 source/make_kerzenring.py
```

Das Skript schreibt 3MF und STL nach `models/`.
