# Klicker ohne Tastaturschalter

Fidget-Klicker im Tasten-Look, komplett gedruckt: Statt eines MX-Switches sitzt innen ein flach gedruckter Klickeinsatz mit Feder und zwei Rastarmen. Durch eine Gehäuseecke geht ein schräges Loch für den Schlüsselring. Keine Schrauben, keine Metallfeder, kein Kleber.

![Vorschau](vorschau.png)

## Dateien

| Datei | Beschreibung |
|---|---|
| `models/Klicker.3mf` | alle 4 Teile, fertig ausgerichtet auf einer Platte |
| `models/Klicker_*.stl` | Gehäuse, Taste, Klickeinsatz und Deckel einzeln |
| `vector/Klickeinsatz.svg` | 2D-Kontur des Klickeinsatzes in mm |
| `source/make_klicker.py` | parametrisches Skript (manifold3d, trimesh, shapely) |
| `source/profil.py` | Maße und Kontur des Klickeinsatzes |
| `source/kraft_simulation.py` | Abschätzung von Druckkraft und Materialdehnung |

## Maße

- 27 × 27 × 31,7 mm zusammengebaut, Hub 3,2 mm
- Langloch schräg durch die Ecke: 3 × 4,5 mm, Wand außen und innen ca. 1,1 mm
- Klickeinsatz 22,2 × 25,3 × 8 mm, Federn und Arme 0,84 mm stark (2 Linien mit 0,4er-Düse)
- Berechnete Druckkraft am Klickpunkt: ca. 3,8 N mit PLA, ca. 2,8 N mit PETG; danach fällt sie auf etwa die Hälfte
- Berechnete Dehnung in der Feder: ca. 1 %

## Drucktipps

- Klickeinsatz aus PETG (hält länger) oder PLA (klickt härter), kein TPU
- 0,2 mm Schichthöhe, 4 Wände, 15 % Infill, 0,4er-Düse, keine Stützen
- Ausrichtung aus der 3MF beibehalten, vor allem den Klickeinsatz flach liegend drucken, sonst brechen die Federn
- Elefantenfuß-Kompensation einschalten, damit der 0,45-mm-Spalt an den Nasen frei bleibt

## Zusammenbau

1. Gehäuse mit der Öffnung nach oben hinlegen, Taste mit der Oberseite voran einlegen (Richtung egal)
2. Klickeinsatz mit dem Zapfen in den Schlitz der Taste stecken
3. Deckel so aufsetzen, dass der Einsatz zwischen den beiden Stegen sitzt, und zudrücken, bis er einrastet
4. Zum Öffnen an der Kerbe unten aufhebeln

## Anpassen

Die erste Version wurde in PETG gedruckt, dort hielt der Deckel nicht im Gehäuse. Die Rastung ist seitdem deutlich kräftiger (0,75 statt 0,35 mm Überdeckung, längere Arme), diese Version ist noch nicht testgedruckt. In `source/profil.py` (sofern nicht anders angegeben):

- Klick zu schwach: `INT` von 0,5 auf 0,6 erhöhen
- Klick zu schwergängig: `INT` auf 0,4 senken
- Loch größer oder kleiner: `LOCH_B` und `LOCH_H` in `source/make_klicker.py`
- Deckel hält zu locker oder zu fest: `NASE` in `source/make_klicker.py`
- Taste kommt nicht zurück: `PRE` (Vorspannung) erhöhen

Danach `python3 source/make_klicker.py` ausführen, das Skript schreibt 3MF, STL und SVG neu.
