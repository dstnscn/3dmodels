"""Namensschilder für Aufbewahrungskisten (Collin, Logan).

Grundplatte mit erhabenem Schriftzug und Rand, dazu zwei Schlitze für
Kabelbinder. Erzeugt pro Name eine zweifarbige 3MF (Bambu Studio / OrcaSlicer:
ein Objekt aus zwei Teilen, Platte = Filament 1, Schrift + Rand = Filament 2),
STLs der beiden Teile und ein SVG.
Benötigt: manifold3d, trimesh, shapely, matplotlib, numpy
"""
import zipfile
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
    return extrude(plate, T_BASE), extrude(relief, T_RELIEF, T_BASE), plate, relief


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.array(mesh.vert_properties)[:, :3],
                           faces=np.array(mesh.tri_verts))


COLORS = ["#D9B382", "#2F3A4A"]   # Anzeigefarben Platte / Schrift
BED_CENTER = (128.0, 128.0)        # Bambu P1S/X1


def mesh_xml(tm, oid, name, pid_index):
    v = "".join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in tm.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tm.faces)
    return (f'<object id="{oid}" name="{name}" type="model" pid="1" pindex="{pid_index}">'
            f'<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>')


def write_3mf(path, name, parts):
    """parts: [(Teilname, trimesh, Filament-Nr. ab 1)]"""
    objs = "".join(mesh_xml(tm, i + 1, pn, ext - 1) for i, (pn, tm, ext) in enumerate(parts))
    top = len(parts) + 1
    comps = "".join(f'<component objectid="{i + 1}"/>' for i in range(len(parts)))
    mats = "".join(f'<base name="Filament {i + 1}" displaycolor="{c}FF"/>' for i, c in enumerate(COLORS))
    model = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
        '<metadata name="Application">BambuStudio-01.10.00.00</metadata>'
        '<metadata name="BambuStudio:3mfVersion">1</metadata>'
        f'<metadata name="Title">{name}</metadata>'
        f'<resources><basematerials id="1">{mats}</basematerials>{objs}'
        f'<object id="{top}" name="{name}" type="model"><components>{comps}</components></object>'
        f'</resources><build><item objectid="{top}" '
        f'transform="1 0 0 0 1 0 0 0 1 {BED_CENTER[0]} {BED_CENTER[1]} 0" printable="1"/></build></model>')
    cfg_parts = "".join(
        f'<part id="{i + 1}" subtype="normal_part"><metadata key="name" value="{pn}"/>'
        f'<metadata key="extruder" value="{ext}"/></part>' for i, (pn, _, ext) in enumerate(parts))
    config = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>'
              f'<object id="{top}"><metadata key="name" value="{name}"/>'
              f'<metadata key="extruder" value="1"/>{cfg_parts}</object>'
              f'<plate><metadata key="plater_id" value="1"/><model_instance>'
              f'<metadata key="object_id" value="{top}"/><metadata key="instance_id" value="0"/>'
              '</model_instance></plate></config>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                   '<Default Extension="png" ContentType="image/png"/></Types>')
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
                   'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", config)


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
    for f in (ROOT / "models").glob("*"):
        f.unlink()
    for n in NAMES:
        base, top, plate, relief = build(n)
        tb, tt = to_trimesh(base), to_trimesh(top)
        both = trimesh.util.concatenate([tb, tt])
        print(f"{n}: watertight={tb.is_watertight and tt.is_watertight} "
              f"extents={np.round(both.extents, 2)} vol={(tb.volume + tt.volume) / 1000:.1f} cm3")
        write_3mf(ROOT / "models" / f"Namensschild_{n}.3mf", f"Namensschild_{n}",
                  [("Platte", tb, 1), ("Schrift", tt, 2)])
        tb.export(ROOT / "models" / f"Namensschild_{n}_Platte.stl")
        tt.export(ROOT / "models" / f"Namensschild_{n}_Schrift.stl")
        svg(plate, relief, ROOT / "vector" / f"Namensschild_{n}.svg")
