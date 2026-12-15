"""Namensschilder für Aufbewahrungskisten (Collin, Logan).

Grundplatte mit erhabenem Schriftzug und Rand, dazu zwei Schlitze für
Kabelbinder. Erzeugt models/<Name>.(3mf|stl) und vector/<Name>.svg.
Benötigt: manifold3d, trimesh, shapely, matplotlib, numpy
"""
from pathlib import Path

import numpy as np
import trimesh
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath
from manifold3d import CrossSection, Manifold
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

# ---- Parameter (mm) ----
NAMES = ["Collin", "Logan"]
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
W, H = 170.0, 50.0      # Plattengröße
R = 8.0                 # Eckenradius
T_BASE = 3.0            # Plattenstärke
T_RELIEF = 1.6          # Höhe von Schrift und Rand über der Platte
RIM_INSET, RIM_W = 2.5, 2.0
TEXT_MAX_W, TEXT_CAP_H = 118.0, 23.0   # max. Textbreite, Höhe der Großbuchstaben
SLOT_W, SLOT_H = 2.2, 6.0              # Kabelbinder bis 4,8 mm breit
SLOT_X = W / 2 - 11.0

ROOT = Path(__file__).resolve().parent.parent


def rounded_rect(w, h, r):
    return box(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, resolution=32)


def text_shape(s):
    fp = FontProperties(fname=FONT)
    tp = TextPath((0, 0), s, size=100, prop=fp)
    polys = [Polygon(p) for p in tp.to_polygons(closed_only=True) if len(p) >= 3]
    # Kontur innerhalb einer größeren = Loch (Innenraum von o, a, g ...)
    polys.sort(key=lambda p: -p.area)
    shape = Polygon()
    for p in polys:
        p = p.buffer(0)
        shape = shape.difference(p) if shape.contains(p) else shape.union(p)
    cap = TextPath((0, 0), "H", size=100, prop=fp).get_extents().height
    shape = affinity.scale(shape, TEXT_CAP_H / cap, TEXT_CAP_H / cap, origin=(0, 0))
    f = TEXT_CAP_H / cap
    minx, _, maxx, _ = shape.bounds
    if maxx - minx > TEXT_MAX_W:
        g = TEXT_MAX_W / (maxx - minx)
        shape = affinity.scale(shape, g, g, origin=(0, 0))
        f *= g
    # gemeinsame Grundlinie für alle Namen: Mitte zwischen Ober- und Unterlänge ("lg")
    ref = TextPath((0, 0), "lg", size=100, prop=fp).get_extents()
    miny, maxy = ref.y0 * f, ref.y1 * f
    minx, _, maxx, _ = shape.bounds
    return affinity.translate(shape, -(minx + maxx) / 2, -(miny + maxy) / 2)


def extrude(shape, h, z0=0.0):
    geoms = getattr(shape, "geoms", [shape])
    contours = []
    for g in geoms:
        g = orient(g, 1.0)  # außen CCW, Löcher CW
        contours.append(np.array(g.exterior.coords[:-1]))
        contours += [np.array(i.coords[:-1]) for i in g.interiors]
    return Manifold.extrude(CrossSection(contours), h).translate([0, 0, z0])


def build(name):
    plate = rounded_rect(W, H, R)
    slots = unary_union([box(x - SLOT_W / 2, -SLOT_H / 2, x + SLOT_W / 2, SLOT_H / 2).buffer(0.5)
                         for x in (-SLOT_X, SLOT_X)])
    plate = plate.difference(slots)
    outer = rounded_rect(W - 2 * RIM_INSET, H - 2 * RIM_INSET, R - RIM_INSET)
    rim = outer.difference(outer.buffer(-RIM_W))
    txt = text_shape(name)
    relief = unary_union([rim, txt])
    body = extrude(plate, T_BASE) + extrude(relief, T_RELIEF + 0.01, T_BASE - 0.01)
    return body, plate, relief


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.array(mesh.vert_properties)[:, :3],
                           faces=np.array(mesh.tri_verts))


def svg(plate, relief, path):
    def d(shape):
        out = []
        for g in getattr(shape, "geoms", [shape]):
            for ring in [g.exterior, *g.interiors]:
                pts = [(x + W / 2, H / 2 - y) for x, y in ring.coords]
                out.append("M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + " Z")
        return " ".join(out)
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">\n'
        f'<path d="{d(plate)}" fill="#d9b382" fill-rule="evenodd"/>\n'
        f'<path d="{d(relief)}" fill="#2b2b2b" fill-rule="evenodd"/>\n</svg>\n')


if __name__ == "__main__":
    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "vector").mkdir(exist_ok=True)
    for n in NAMES:
        body, plate, relief = build(n)
        tm = to_trimesh(body)
        print(f"{n}: watertight={tm.is_watertight} extents={np.round(tm.extents, 2)} "
              f"vol={tm.volume / 1000:.1f} cm3 text={np.round(np.array(text_shape(n).bounds), 1)}")
        tm.export(ROOT / "models" / f"Namensschild_{n}.3mf")
        tm.export(ROOT / "models" / f"Namensschild_{n}.stl")
        svg(plate, relief, ROOT / "vector" / f"Namensschild_{n}.svg")
