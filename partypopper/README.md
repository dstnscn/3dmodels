# Party Popper

Party Popper in Flaschenform, der ohne Knallladung funktioniert: Gummibänder spannen einen Kolben, ein Zugstift hält ihn fest. Stift an der Schnur rausziehen, und das Konfetti fliegt unten raus. Beliebig oft wiederverwendbar.

![Vorschau](vorschau.png)

## Dateien

| Datei | Beschreibung |
|---|---|
| `models/Partypopper.3mf` | alle 5 Teile, fertig ausgerichtet auf einer Platte |
| `models/Popper_*.stl` | Teile einzeln |
| `source/make_popper.py` | parametrisches Skript (manifold3d, trimesh, shapely, matplotlib) |

## Maße

- Flasche Ø 52 mm (66 mm über die Haken) × 100 mm, mit Korken 116 mm, gespannt 158 mm
- Kolbenhub 42 mm

Außerdem nötig: 2–4 Haushaltsgummis mit ca. 80 mm Durchmesser, ein Stück Schnur, Konfetti.

## Drucktipps

- PETG, 0,2 mm Schichthöhe, 4 Wände, 25 % Infill, keine Stützen
- Flasche steht auf dem Hals, dafür einen Brim (ca. 5 mm) einschalten
- Kolben mit 6 Wänden drucken, damit die Stange massiv wird

## Zusammenbau

1. Kolben von unten in die Flasche schieben, die Stange kommt oben aus dem Hals
2. Korken aufstecken und den Sicherungsstift quer durch Korken und Stange schieben
3. Schnur an den Ring des Zugstifts knoten
4. Gummibänder in einen Haken legen, über die Rille im Korken führen und in den anderen Haken legen

## Benutzen

1. Korken hochziehen, bis die Löcher in Hals und Stange fluchten, Zugstift durchstecken
2. Konfetti von unten locker einfüllen, optional mit Seidenpapier abdecken
3. Flasche am Körper festhalten, Finger weg von Hals und Korken, dann an der Schnur ziehen

**Sicherheit:** Nie auf Gesichter, Menschen oder Tiere richten und nur Papierkonfetti einfüllen. Kein Spielzeug für kleine Kinder. Nicht mit Pulver oder Knallkörpern verwenden.

## Anpassen

Noch nicht testgedruckt. In `source/make_popper.py`: `TEXT` für die Aufschrift, `HUB` für den Kolbenweg. Mehr Wucht gibt es am einfachsten mit einem weiteren Gummiband.
