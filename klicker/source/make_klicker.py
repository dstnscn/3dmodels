"""Klicker ohne Tastaturschalter: Gehaeuse, Taste, Klickeinsatz, Deckel."""
import os, numpy as np, trimesh
from manifold3d import Manifold, CrossSection
from shapely.geometry import box
from shapely.geometry.polygon import orient
from profil import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
C=11.5; WALL=2.0; O=C+WALL; R=2.0      # Innen-/Aussen-Halbmass
LIP=1.8; OP=9.5; CAP=9.2; FL=11.2; FH=3.0; PROT=5.0; PLATE=2.2
YR=YF-PRE; TOP=YR+FH                   # Flanschunterkante in Ruhe, Unterseite Lippe
ECK=18.5                               # Eckpfosten innen: |x|+|y| >= ECK
LOCH_B,LOCH_H=3.0,4.5; LOCH_Z=TOP-5.0  # Langloch schraeg durch die Ecke, fuer Schluesselring
YB=11.0                                 # Hoehe Schnapprille
NASE=0.85; SPIEL=0.1; TAB=1.4          # Nasenueberstand, Spiel zur Wand, Dicke der Schnapparme

def rr(h,r): return box(-h+r,-h+r,h-r,h-r).buffer(r,quad_segs=12)
def ex(p,z0,z1):
    ps=[p] if p.geom_type=='Polygon' else list(p.geoms); c=[]
    for q in map(orient,ps):
        c.append(np.array(q.exterior.coords)[:-1]); c+= [np.array(i.coords)[:-1] for i in q.interiors]
    return Manifold.extrude(CrossSection(c),z1-z0).translate((0,0,z0))
def loft(*st):
    m=Manifold()
    for (a,z0),(b,z1) in zip(st[:-1],st[1:]):
        m+=Manifold.batch_hull([ex(a,z0,z0+.001),ex(b,z1-.001,z1)])
    return m
def ecke(s): return Polygon([(s-20,20),(20,s-20),(20,20)])      # Halbebene x+y>=s in der Ringecke
def achteck(g,s):                                             # Ecken bei |x|+|y|=s kappen
    return g.intersection(Polygon([(s,0),(0,s),(-s,0),(0,-s)]))
def loch():
    aus=(O*2**.5-R*(2**.5-1)); d=(ECK/2**.5+aus)/2            # mittig zwischen Pfosten und Aussenkante
    g=LineString([(0,-(LOCH_H-LOCH_B)/2),(0,(LOCH_H-LOCH_B)/2)]).buffer(LOCH_B/2,quad_segs=16)
    return ex(g,-20,20).rotate((90,0,0)).translate((d,0,LOCH_Z)).rotate((0,0,45))
def bx(x0,x1,y0,y1,z0,z1): return ex(box(x0,y0,x1,y1),z0,z1)
def prism(yz,hw):   # Profil in (y,z), entlang x
    return Manifold.hull_points(np.array([(x,y,z) for x in(-hw,hw) for y,z in yz],float))

# Einbaulage: z=Druckrichtung, z=0 = Oberseite Deckelplatte
def gehaeuse():
    H=TOP+LIP
    m=loft((rr(O,R),0),(rr(O,R),H-1),(rr(O-1,R-1),H))
    m-=ex(rr(C,1.0).difference(ecke(ECK)),-1,TOP); m-=ex(rr(OP,1.8),TOP-1,H+1)
    t=NASE-SPIEL+.12                                          # Rillentiefe
    for s in(1,-1): m-=prism([(s*(C-.1),YB-.85),(s*(C-.1),YB+1.45),(s*(C+t),YB+.25),(s*(C+t),YB-.2)],6.9)
    m-=loch()
    return m-bx(O-1.2,O+1,-4,4,-1,1.0)       # Kerbe zum Aufhebeln
def taste():
    z=YR; t=z+FH+LIP
    m=loft(*[(achteck(rr(h,1.0),ECK-.55),q) for h,q in((FL-.4,z),(FL,z+.4),(FL,z+FH))])
    m+=loft((rr(CAP,1.5),z+FH-.01),(rr(CAP,1.5),t),(rr(CAP-1.3,1.8),t+PROT-.8),(rr(CAP-2.1,1.4),t+PROT))
    return m-bx(-4.15,4.15,-B/2-.15,B/2+.15,z-1,z+5.4)
def deckel():
    m=loft((rr(O-.6,R-.6),-PLATE),(rr(O,R),-PLATE+.6),(rr(O,R),0))
    for s in(1,-1):
        m+=bx(-9,9,*sorted((s*4.2,s*7.4)),-.01,YR-STROKE)      # Anschlag, bildet Schlitz fuer Einsatz
        o=C-SPIEL; m+=prism([(s*(o-TAB),-.01),(s*o,-.01),(s*o,YB+1.4),(s*(o-.6),YB+2.4),(s*(o-TAB),YB+2.4)],6.3)
        m+=prism([(s*(o-.1),YB-.72),(s*(o-.1),YB+1.3),(s*(o+NASE),YB+.12),(s*(o+NASE),YB-.05)],6.3)   # unten steil = haelt, oben flach = rastet leicht ein
    return m
def einsatz3d(p=None): # stehend, Dicke in y
    return ex(p or einsatz(),-B/2,B/2).rotate((90,0,0))
def tm(m):
    g=m.to_mesh(); t=trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts); return t
def druck():
    f=lambda m:m.translate((0,0,-m.bounding_box()[2]))
    return {'Gehaeuse':f(gehaeuse().rotate((180,0,0))),'Taste':f(taste()),
            'Klickeinsatz':f(ex(einsatz(),0,B)),'Deckel':f(deckel())}
if __name__=='__main__':
    sc=trimesh.Scene(); pos={'Gehaeuse':(-18,18),'Taste':(18,18),'Klickeinsatz':(-18,-30),'Deckel':(18,-18)}
    for n,m in druck().items():
        t=tm(m); assert t.is_watertight and len(t.split())==1,n
        print(n,t.extents.round(2),'%.1f cm3'%(t.volume/1000))
        t.export(f'{OUT}/models/Klicker_{n}.stl')
        T4=np.eye(4);T4[:2,3]=pos[n]; T4[:2,3]+=128
        sc.add_geometry(t,node_name=n,geom_name=n,transform=T4)
    sc.export(f'{OUT}/models/Klicker.3mf')
    e=einsatz(); x0,y0,x1,y1=e.bounds
    d=' '.join('M'+' L'.join(f'{x-x0:.3f},{y1-y:.3f}' for x,y in r.coords)+'Z' for r in [e.exterior,*e.interiors])
    open(f'{OUT}/vector/Klickeinsatz.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{x1-x0:.2f}mm" height="{y1-y0:.2f}mm" viewBox="0 0 {x1-x0:.3f} {y1-y0:.3f}"><path fill-rule="evenodd" d="{d}"/></svg>\n')
