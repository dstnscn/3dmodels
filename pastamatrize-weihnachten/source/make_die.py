"""Weihnachts-Matrize mit Umriss-Motiven (Linien-Nudeln) für Philips Pasta Maker Avance / 7000.
Abhängigkeiten: pip install trimesh manifold3d shapely"""
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity

H_TOTAL = 9.4  # Bodenstärke
# ---- Matrize ----
SLOT   = 1.2   # Schlitzbreite = Nudel-Wandstärke
LAND   = 3.0   # gerade Führung am Austritt
WELD   = 2.0   # Schweißkammer: Teig fließt hinter den Stegen wieder zusammen
WELD_W = 1.0   # Aufweitung der Schweißkammer je Seite
POCKET = 1.5   # Einlauftasche um das Motiv
RIB    = 1.6   # Breite der Haltestege für die Innenteile
SIZE   = 17.0  # Motivgröße
R_POS  = 13.5  # Abstand der Motive von der Mitte

def ring(pts): return LineString(list(pts)+[pts[0]])

def tree():
    tiers=[(9,0),(4,-3.5),(4.8,-2),(-0.5,-6),(0.5,-4.5),(-5,-8.5),(-1.5,-8.5),(-1.5,-11),(1.5,-11),(1.5,-8.5),(5,-8.5),(-0.5,-4.5),(0.5,-6),(-4.8,-2),(-4,-3.5)]
    # Kontur symmetrisch bauen
    right=[(0,9),(4,3.5),(2,3.5),(6,-1.5),(3.5,-1.5),(7.5,-7),(1.5,-7),(1.5,-10),(-1.5,-10),(-1.5,-7)]
    left=[(-7.5,-7),(-3.5,-1.5),(-6,-1.5),(-2,3.5),(-4,3.5)]
    outline=ring(right+left)
    garland=LineString([(-3.2,1.6),(0,0.6),(3.6,-0.4)]), LineString([(-5.3,-4.4),(0,-3.2),(5.6,-5.4)])
    return outline,list(garland)

def snowman():
    body=unary_union([Point(0,-4.5).buffer(6,32),Point(0,4).buffer(4,32)])
    hat=box(-3,7,3,11.5).union(box(-4.5,7,4.5,8.2))
    outline=unary_union([body,hat]).exterior
    smile=LineString([(-1.8,3.2),(-0.6,2.4),(0.6,2.4),(1.8,3.2)])
    scarf=LineString([(-3.6,0.4),(0,-0.4),(3.6,0.4)])
    return LineString(outline.coords),[scarf]  # nur Linien, die den Umriss berühren

def gingerbread():
    head=Point(0,6).buffer(3.3,32)
    body=Polygon([(-3,3),(3,3),(3.3,-3.5),(-3.3,-3.5)])
    arms=box(-8,0,8,3).buffer(1,16)
    legL=Polygon([(-3.3,-2.5),(-0.4,-2.5),(-2.6,-9.5),(-5.8,-9)]).buffer(0.8,16)
    legR=affinity.scale(legL,-1,1,origin=(0,0))
    shp=unary_union([head,body,arms,legL,legR]).buffer(0.6).buffer(-0.6)
    smile=LineString([(-1.5,5.2),(0,4.4),(1.5,5.2)])
    icingL=LineString([(-7.4,0.4),(-6.6,2.6),(-5.8,0.4)])
    icingR=affinity.scale(icingL,-1,1,origin=(0,0))
    return LineString(shp.exterior.coords),[]

def place(fn,x,y):
    outline,details=fn()
    filled=Polygon(outline.coords)
    minx,miny,maxx,maxy=filled.bounds
    s=SIZE/max(maxx-minx,maxy-miny); c=filled.centroid
    tf=lambda g: affinity.translate(affinity.scale(affinity.translate(g,-c.x,-c.y),s,s,origin=(0,0)),x,y)
    outline=tf(outline); details=[tf(d) for d in details]; filled=tf(filled)
    slots=unary_union([outline.buffer(SLOT/2,16)]+[d.buffer(SLOT/2,16) for d in details])
    region=unary_union([filled,slots])
    return slots,region

motifs=[]
for i,fn in enumerate([tree,snowman,gingerbread]):
    a=np.deg2rad(90+i*120)
    motifs.append(place(fn,R_POS*np.cos(a),R_POS*np.sin(a)))

def polys(g):
    if g.is_empty: return []
    return list(g.geoms) if hasattr(g,'geoms') else [g]
def cs(g):
    loops=[]
    for p in polys(g):
        if p.geom_type!='Polygon' or p.area<1e-3: continue
        p=orient(p,1)
        loops.append(list(p.exterior.coords)[:-1])
        for h in p.interiors: loops.append(list(h.coords)[:-1])
    return CrossSection(loops)
def ext(g,z0,z1): return Manifold.extrude(cs(g),z1-z0).translate([0,0,z0])


# ---- Eigenes Gehäuse (Maße am Philips-Avance/7000-Sitz vermessen) ----
FLOOR   = 9.4    # Bodenstärke mit Motiven
R_BASE  = 32.85  # unterer Zylinder Ø65,7
Z_FLAN  = 15.05  # Beginn Kragen
R_FLAN0, R_FLAN1 = 38.9, 39.45  # Kragen leicht konisch (Ø77,8 -> Ø78,9)
H_ALL   = 29.0
R_BORE1, Z_BORE2, R_BORE2 = 25.0, 20.6, 29.5   # Kammer Ø50, oben Ø59
R_PIN, H_PIN = 4.05, 3.95                       # Zentrierzapfen Ø8,1
NOTCH_Z_V, NOTCH_Z_SLOT, NOTCH_W = 20.6, 24.5, 2.44  # V-Nut + Schlitz bei 270°
F=256
def housing():
    h=Manifold.cylinder(Z_FLAN,R_BASE,R_BASE,F)
    h+=Manifold.cylinder(H_ALL-Z_FLAN,R_FLAN0,R_FLAN1,F).translate([0,0,Z_FLAN])
    h-=Manifold.cylinder(H_ALL,R_BORE1,R_BORE1,F).translate([0,0,FLOOR])
    h-=Manifold.cylinder(H_ALL,R_BORE2,R_BORE2,F).translate([0,0,Z_BORE2])
    h+=Manifold.cylinder(H_PIN,R_PIN,R_PIN,96).translate([0,0,FLOOR-0.01])
    hw=NOTCH_W/2
    vee=Polygon([(-3.85,-28.5),(3.85,-28.5),(hw,-33.05),(-hw,-33.05)])
    slot=box(-hw,-41,hw,-32.9)
    h-=ext(vee,NOTCH_Z_V,H_ALL+1)
    h-=ext(slot,NOTCH_Z_SLOT,H_ALL+1)
    return h
body=housing()
LIMIT=Point(0,0).buffer(24.3,64)
z_land=H_TOTAL-LAND; z_weld=z_land-WELD
cut=Manifold(); support=Manifold()
all_slots=unary_union([m[0] for m in motifs])
for slots,region in motifs:
    pocket=region.buffer(POCKET,16)
    weld=slots.buffer(WELD_W,16)
    cut+=ext(slots,z_land-0.01,H_TOTAL+0.5)
    cut+=ext(weld,z_weld-0.01,z_land+0.01)
    cut+=ext(pocket.intersection(LIMIT).difference(Point(0,0).buffer(4.3,64)),-0.5,z_weld+0.01)
    # Innenteile (Inseln) halten
    islands=[p for p in polys(region.difference(slots)) if p.area>0.5]
    cols=[]; ribs=[]
    for isl in islands:
        core=isl.difference(slots.buffer(WELD_W,16))
        core=max(polys(core),key=lambda p:p.area) if not core.is_empty else None
        if core is None or core.area<0.3:
            print('WARN kleine Insel',isl.area); continue
        cols.append(core)
        rp=core.representative_point()
        ribs.append(box(-50,rp.y-RIB/2,50,rp.y+RIB/2).intersection(pocket.buffer(0.5)))
    sup=unary_union(cols+ribs).intersection(pocket.buffer(0.5)).intersection(LIMIT.buffer(0.6))
    support+=ext(sup,0,z_weld)
    # Insel-Säule durch die Schweißkammer
    support+=ext(unary_union(cols),z_weld-0.01,z_land+0.01)
    print('Inseln:',len(islands))
support+=Manifold.cylinder(FLOOR+0.01,4.1,4.1,64)   # Zentrierzapfen bleibt abgestützt
# in Gehäuse-Koordinaten drehen: Austritt unten (z=0), lesbar von außen
cut=cut.rotate([0,180,0]).translate([0,0,FLOOR])
support=support.rotate([0,180,0]).translate([0,0,FLOOR])
die=(body-cut)+support
m=die.to_mesh()
tm=trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts)
tm=max(tm.split(only_watertight=False),key=lambda b:abs(b.volume))
print('watertight',tm.is_watertight,'extents',tm.extents.round(2),'vol',round(tm.volume,1))
tm.export('Pastamatrize_Weihnachten.stl')
