# Engelskrone

Sehr schlichte, massive Krone für Engelsfiguren: 6 Zacken mit abgerundeten Spitzen, keine Verzierungen, 3 mm Wandstärke.

![Vorschau](vorschau.png)

## Dateien

| Datei | Beschreibung |
|---|---|
| `models/Engelskrone_aussen40mm.3mf` | Außen Ø 40 mm, innen Ø 34 mm |
| `models/Engelskrone_innen40mm.3mf` | Innen Ø 40 mm, außen Ø 46 mm |
| `models/*.stl` | dieselben Modelle als STL |
| `source/make_engelskrone.py` | parametrisches Skript (numpy, trimesh) |

## Maße

- Höhe 18 mm an den Spitzen, 8 mm zwischen den Zacken
- Wandstärke 3 mm, 0,5 mm Fase an den Kanten
- ca. 4,5 bzw. 5,2 cm³ Volumen

## Drucktipps

- Aufrecht drucken, flache Unterseite aufs Bett, keine Stützen nötig
- PLA oder PETG, 0,2 mm Schichthöhe (0,12 mm für glattere Spitzen), 3–4 Wände
- Andere Größe: Durchmesser unten im Skript ändern, Zackenzahl und Höhe über `N`, `TAL`, `SPITZE`
