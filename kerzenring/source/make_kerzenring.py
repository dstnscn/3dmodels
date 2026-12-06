"""Kerzenring mit 4 Kerzen + Passtest-Streifen.

Erzeugt models/Kerzenring_4er_14mm.(3mf|stl) und models/Passtest_14-14.8mm.(3mf|stl).
Benötigt: manifold3d, trimesh, numpy
"""
import math
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

# ---- Parameter (mm) ----
R_OUT = 75.0        # Außenradius  -> 150 mm Durchmesser
R_IN = 45.0         # Innenradius  -> 30 mm Ringbreite
H = 20.0            # Höhe
FILLET = 3.5        # Rundung der oberen Kanten
BOTTOM_CHAMFER = 1.0  # 45°-Fase unten (kein Überhang, kein Elefantenfuß)
HOLE_D = 14.4       # Lochdurchmesser (14 mm Kerze + Spiel)
HOLE_DEPTH = 13.0   # Lochtiefe (Boden bleibt 7 mm)
CHAMFER = 1.0       # Fase am Lochrand
N_CANDLES = 4
SEG = 256

TEST_SIZES = [14.0, 14.2, 14.4, 14.6, 14.8]

OUT = Path(__file__).resolve().parent.parent / "models"


def ring_profile(n=24):
    """Querschnitt (r, z): oben gerundet, unten 45°-Fase."""
    c = BOTTOM_CHAMFER
    pts = [(R_IN + c, 0), (R_OUT - c, 0), (R_OUT, c)]
    for cx, a0 in [(R_OUT - FILLET, 0), (R_IN + FILLET, 90)]:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + FILLET * math.cos(a), H - FILLET + FILLET * math.sin(a)))
    pts.append((R_IN, c))
    return CrossSection([pts])


def hole(d, depth, chamfer, top_z):
    body = Manifold.cylinder(depth + 1, d / 2, d / 2, 96).translate([0, 0, top_z - depth])
    cone = Manifold.cylinder(chamfer + 0.01, d / 2, d / 2 + chamfer + 0.01, 96).translate(
        [0, 0, top_z - chamfer])
    return body + cone


def ring():
    body = Manifold.revolve(ring_profile(), SEG)
    r_mid = (R_IN + R_OUT) / 2
    for i in range(N_CANDLES):
        a = 2 * math.pi * i / N_CANDLES + math.pi / 4
        body -= hole(HOLE_D, HOLE_DEPTH, CHAMFER, H).translate(
            [r_mid * math.cos(a), r_mid * math.sin(a), 0])
    return body


def test_strip():
    pitch = 20.0
    L = pitch * len(TEST_SIZES) + 4
    W, T = 22.0, 12.0
    body = Manifold.cube([L, W, T]).translate([-2 - pitch / 2, -W / 2, 0])
    for i, d in enumerate(TEST_SIZES):
        body -= hole(d, 9.0, CHAMFER, T).translate([i * pitch, 0, 0])
    # Kerbe markiert die 14,0er-Seite
    body -= Manifold.cube([3, 6, T + 2]).translate([-2 - pitch / 2 - 1.5, -3, -1])
    return body


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.array(mesh.vert_properties)[:, :3],
                           faces=np.array(mesh.tri_verts))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, m in [("Kerzenring_4er_14mm", ring()), ("Passtest_14-14.8mm", test_strip())]:
        tm = to_trimesh(m)
        print(f"{name}: watertight={tm.is_watertight} extents={np.round(tm.extents, 2)} "
              f"vol={tm.volume / 1000:.1f} cm3")
        tm.export(OUT / f"{name}.stl")
        tm.export(OUT / f"{name}.3mf")
