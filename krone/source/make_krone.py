import numpy as np, manifold3d as mf, trimesh, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
mf.set_circular_segments(96)

N=8                      # Zacken (abwechselnd hoch/niedrig)
R0=46.0                  # Wandmitte-Radius am Boden
TAN=np.tan(np.radians(7))# Ausstellwinkel
BAND_H=20.0; BAND_T=5.0; ZACK_T=4.0
RREF=R0
def Rm(z): return R0+z*TAN

# --- Band (Rotation) ---
pts=[(Rm(0)-BAND_T/2,0),(Rm(0)+BAND_T/2,0),(Rm(BAND_H)+BAND_T/2,BAND_H),(Rm(BAND_H)-BAND_T/2,BAND_H)]
band2d=Polygon(pts)
def circ(cx,cy,r,n=64):
    a=np.linspace(0,2*np.pi,n,endpoint=False); return Polygon(np.c_[cx+r*np.cos(a),cy+r*np.sin(a)])
band2d=unary_union([band2d,
    circ(Rm(2.6)+BAND_T/2-0.6,2.6,2.6),            # Wulst unten
    circ(Rm(BAND_H-1.5)+BAND_T/2-0.8,BAND_H-1.5,2.2)]) # Wulst oben
band2d=band2d.intersection(Polygon([(0,0),(200,0),(200,100),(0,100)]))
cs=mf.CrossSection([np.array(band2d.exterior.coords[:-1])],mf.FillRule.EvenOdd)
band=mf.Manifold.revolve(cs,circular_segments=360)

# --- Zacken (abgewickelt, dann aufgewickelt) ---
half=RREF*np.pi/N - 0.05
def zacke(peak,neck,exp, cut=None):
    ys=np.linspace(BAND_H-1.0,peak,120)
    u=(ys-(BAND_H-1.0))/(peak-(BAND_H-1.0))
    w=np.maximum(half*(1-u)**exp, neck)
    poly=Polygon(list(zip(w,ys))+list(zip(-w[::-1],ys[::-1]))+[(-half,BAND_H-6),(half,BAND_H-6)][::-1])
    poly=poly.buffer(0)
    if cut is not None: poly=poly.difference(cut)
    return poly
def wrap(m2d,theta0):
    def f(v):
        s,y,t=v[:,0],v[:,1],v[:,2]
        a=theta0+s/RREF; r=Rm(y)+t
        return np.c_[r*np.cos(a),r*np.sin(a),y]
    return m2d.warp_batch(f)
def slab(poly):
    c=mf.CrossSection([np.array(poly.exterior.coords[:-1])]+[np.array(i.coords[:-1]) for i in poly.interiors],mf.FillRule.EvenOdd)
    return mf.Manifold.extrude(c,ZACK_T).translate([0,0,-ZACK_T/2]).refine_to_length(1.2)
def P(theta,y,t=0): r=Rm(y)+t; return [r*np.cos(theta),r*np.sin(theta),y]

HI,LO=52.0,40.0
raute=Polygon([(0,31),(4.2,36.5),(0,42),(-4.2,36.5)])   # Rautenfenster in hohen Zacken
z_hi=slab(zacke(HI,3.5,1.2,raute)); z_lo=slab(zacke(LO,3.0,1.15))
parts=[band]
for k in range(N):
    th=2*np.pi*k/N
    tall=k%2==0
    parts.append(wrap(z_hi if tall else z_lo,th))
    peak=HI if tall else LO; rb=5.5 if tall else 4.3
    parts.append(mf.Manifold.sphere(rb,48).translate(P(th,peak+rb*0.55)))
    # Schmucksteine auf dem Band
    g=mf.Manifold.sphere(1.0,32).scale([3.2,3.2,4.2]) if tall else mf.Manifold.sphere(2.4,32)
    gy=BAND_H/2+0.5
    parts.append(g.translate(P(th,gy,BAND_T/2-1.2)))
    tv=th+np.pi/N
    parts.append(mf.Manifold.sphere(1.8,24).translate(P(tv,gy,BAND_T/2-0.9)))
M=mf.Manifold.batch_boolean(parts,mf.OpType.Add)
mm=M.to_mesh(); R=trimesh.Trimesh(mm.vert_properties[:,:3],mm.tri_verts)
print('watertight',R.is_watertight,'bodies',len(R.split()),'bounds',R.bounds.round(2),'extents',R.extents.round(1),'vol cm3',round(R.volume/1000,1),'faces',len(R.faces))
R.export('krone.stl')
