# Mini-Tresor

Geschenkbox im Tresor-Look: Am Handrad drehen, es klickt alle 10°, und vier Riegel fahren aus und verriegeln den Deckel. Die Mechanik ist von innen sichtbar. Keine Schrauben, keine Metallfedern, kein Kleber.

![Vorschau](vorschau.png)

*Rendering, kein Foto*

## Dateien

| Datei | Beschreibung |
|---|---|
| `models/Tresor.3mf` | alle 9 Teile, fertig ausgerichtet auf einer Platte |
| `models/Tresor_*.stl` | Teile einzeln (Riegel 4× drucken) |
| `source/make_tresor.py` | parametrisches Skript (manifold3d, trimesh, shapely) |

## Maße

- Ø 76 × 62 mm ohne Handrad, 72 mm mit Handrad
- Öffnung Ø 62 mm, nutzbare Innenhöhe ca. 38 mm
- Riegelhub 4,3 mm, 60° Drehung von auf bis zu

## Drucktipps

- PLA oder PETG, 0,2 mm Schichthöhe, 0,4er-Düse, 3 Wände, 15 % Infill, keine Stützen
- Ausrichtung aus der 3MF beibehalten: Deckel und Handrad mit der Front aufs Bett
- Elefantenfuß-Kompensation einschalten, vor allem für Scheibe und Riegel
- Mehrfarbig ohne AMS: Körper, Handrad und Scheibe einzeln in anderen Farben drucken

## Zusammenbau

1. Deckel mit der Front nach unten hinlegen
2. Die vier Riegel mit dem Zapfen nach oben in die Kanäle legen: erst zur Mitte, dann nach außen schieben, danach alle ganz nach innen ziehen
3. Scheibe auflegen, sodass die Zapfen in den vier Schlitzen am mittennahen Ende sitzen
4. Handrad von vorne durchstecken, der Punkt auf dem Rad zeigt auf den ersten langen Strich der Skala
5. Clip hinten in die Nut der Achse schieben
6. Deckel so aufsetzen, dass die vier Rippen in die Nuten greifen, dann im Uhrzeigersinn zudrehen

## Anpassen

Noch nicht testgedruckt, Passungen und Kräfte sind nur gerechnet. In `source/make_tresor.py`:

- Klick zu schwach oder zu stark: `RA` (Rasterhöhe)
- Höhe der Box: `H`
