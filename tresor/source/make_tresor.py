"""Mini-Tresor: Geschenkbox mit Handrad, vier Riegeln und Klick-Raster.
Deckelkoordinaten p = Druckhoehe des Deckels (Front auf dem Bett, p=0)."""
import os, numpy as np, trimesh
from manifold3d import Manifold, CrossSection
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.affinity import rotate, translate
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
R=38.; H=58.; FLOOR=2.4; RI=31.; RP=30.7           # aussen, Hoehe, Oeffnung, Deckelzapfen
P1,P2=4.,7.                                         # Flansch, Zapfenboden
TB=5.; P3=P2+TB+.4; TC=4.; P4=P3+TC; PE=17.         # Riegel-, Scheibenlage, Zapfenende
BW=9.; RZU=34.5; HUB=4.3; WINKEL=60.                # Riegelbreite, Spitze zu, Hub, Drehwinkel
PIN=2.5; RPIN=19.                                   # Pinradius, Pinposition zu
RC=26.2; ZAHN=36; RM,RA=27.1,.4                     # Scheibe, Raster: Zaehne, mittl. Radius, Amplitude
LAGER=5.8; HEX=5.2; HALS=3.4
def circ(r,n=128): return Point(0,0).buffer(r,quad_segs=n//4)
def ex(p,z0,z1):
    if p.is_empty: return Manifold()
    ps=[p] if p.geom_type=='Polygon' else [g for g in p.geoms if g.geom_type=='Polygon']; c=[]
    for q in map(orient,ps):
        c.append(np.array(q.exterior.coords)[:-1]); c+=[np.array(i.coords)[:-1] for i in q.interiors]
    return Manifold.extrude(CrossSection(c),z1-z0).translate((0,0,z0))
def cone(r0,r1,z0,z1): return Manifold.cylinder(z1-z0,r0,r1,128).translate((0,0,z0))
def vier(p,o=0): return unary_union([rotate(p,o+90*k,origin=(0,0)) for k in range(4)])
def sechs(r): return Polygon([(r*np.cos(a),r*np.sin(a)) for a in np.radians(np.arange(6)*60)])
def raster():
    a=np.radians(np.arange(0,360,.5)); r=RM+RA*np.cos(ZAHN*a); return Polygon(np.c_[r*np.cos(a),r*np.sin(a)])

def koerper():
    m=cone(R-1,R,0,1)+cone(R,R,1,H-1)+cone(R,R-1,H-1,H)
    zh=H-15
    m-=cone(35,35,FLOOR,zh-4)+cone(35,RI,zh-4.001,zh)+cone(RI,RI,zh-.01,H+1)+cone(RI,RI+.8,H-.8,H+.01)
    # Riegeltaschen: Deckel p -> z = H+P1-p
    m-=ex(vier(box(28,-BW/2-.4,RZU+.7,BW/2+.4)),H+P1-(P3+.3),H+P1-(P2-.2))
    m-=ex(vier(box(28,-3.3,32.8,3.3),45),zh,H+1)     # Fuehrungsnuten gegen Verdrehen
    for z in(9,H-19): m-=(cone(R+1,R+1,z,z+3.2)-(cone(R,R-1.2,z,z+1.2)+cone(R-1.2,R-1.2,z+1.2,z+2)+cone(R-1.2,R,z+2,z+3.2)))
    fl=unary_union([rotate(translate(Point(0,0).buffer(1.6,quad_segs=8),R+.5,0),a,origin=(0,0)) for a in np.arange(0,360,7.5)])
    return m-ex(fl,14.5,H-21.5)
def deckel():
    m=cone(R-1,R,0,1)+cone(R,R,1,P1)+cone(RP,RP,P1-.01,PE-.8)+cone(RP,RP-.8,PE-.8,PE)
    m+=ex(vier(box(28,-3,32.5,3),45),P1-.01,PE)
    m-=ex(raster(),P3,PE+1)
    m-=ex(unary_union([circ(7.2),vier(box(0,-BW/2-.2,40,BW/2+.2))]),P2,P3+.001)
    m-=cone(LAGER+.25,LAGER+.25,-1,P2+1)
    # Gravur Front: Ringnut, Nieten, Skala
    g=[circ(35.6).difference(circ(34.8))]
    g+=[rotate(translate(circ(1.7,32),31.2,0),a,origin=(0,0)) for a in range(15,360,30)]
    g+=[rotate(box(25.2,-(.8 if i in(0,6) else .4),28.6 if i in(0,6) else 27.2,.8 if i in(0,6) else .4),90+i*10,origin=(0,0)) for i in range(7)]
    return m-ex(unary_union(g),-1,.6)
def riegel():   # Lage "zu", liegt auf p=0..TB
    p=box(RZU-23.5,-BW/2,RZU,BW/2).buffer(-1).buffer(1)
    return ex(p.buffer(-.4),0,.4)+ex(p,.4,TB-.6)+ex(p.buffer(-.6),TB-.6,TB)+ex(translate(circ(PIN,48),RPIN,0),TB-.01,TB+TC-.3)
def scheibe():
    t=np.linspace(0,WINKEL,60); r=RPIN-HUB+HUB*t/WINKEL; a=-np.radians(t)
    slot=LineString(np.c_[r*np.cos(a),r*np.sin(a)]).buffer(PIN+.25)
    d=circ(RC).difference(vier(slot)).difference(sechs(HEX+.18))
    L=np.degrees(15/25.4)
    for o in(0,180):
        a=np.radians(np.linspace(0,L+4,30))
        gap=Polygon([(24.6*np.cos(x),24.6*np.sin(x)) for x in a]+[(23.4*np.cos(x),23.4*np.sin(x)) for x in a[::-1]])
        b=np.radians([L+1,L+4]); cut=Polygon([(23.4*np.cos(b[0]),23.4*np.sin(b[0])),(28*np.cos(b[0]),28*np.sin(b[0])),(28*np.cos(b[1]),28*np.sin(b[1])),(23.4*np.cos(b[1]),23.4*np.sin(b[1]))])
        nk=5+30; n=translate(circ(1.,32),26.3*np.cos(np.radians(30)),26.3*np.sin(np.radians(30)))
        arm=unary_union([gap.buffer(.01),cut]); d=d.difference(rotate(arm,o,origin=(0,0))).union(rotate(n,o,origin=(0,0)))
    return d
def scheibe3d(): return ex(scheibe(),0,TC)
def handrad(): # Druck: Front unten
    z=6; w=unary_union([circ(18.5).difference(circ(14)),circ(8.5)]+[rotate(LineString([(0,0),(23,0)]).buffer(2.4),90+72*k,origin=(0,0)) for k in range(5)]).buffer(-.8).buffer(1.6).buffer(-.8)
    m=ex(w.buffer(-.7),0,.7)+ex(w,.7,z-.7)+ex(w.buffer(-.7),z-.7,z)
    m-=ex(translate(circ(1.3,24),0,21.5),-1,.8)     # Zeigerpunkt
    q=lambda p:z+4+p
    m+=cone(8.5,8.5,z-.71,q(0))+cone(LAGER,LAGER,q(-.01),q(P3-.2))+ex(sechs(HEX),q(P3-.21),q(P4+.2))
    m+=cone(HALS,HALS,q(P4+.19),q(P4+2.3))
    m+=(cone(HALS,HALS+2.2,q(P4+2.29),q(P4+4.5))+cone(HEX,HEX,q(P4+4.49),q(P4+5.3)))^ex(sechs(HEX),0,99)
    return m
def clip():
    return ex(circ(8).difference(circ(HALS+.12)).difference(box(0,-HALS+.2,12,HALS-.2)),0,1.8)
def tm(m):
    g=m.to_mesh(); return trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts)
def teile():
    r=riegel(); d={'Koerper':koerper(),'Deckel':deckel(),'Handrad':handrad(),'Scheibe':scheibe3d(),'Clip':clip()}
    for k in range(4): d[f'Riegel_{k+1}']=r.translate((-RZU+11.75,0,0))
    return d
POS={'Koerper':(-42,42),'Deckel':(42,42),'Handrad':(-52,-30),'Scheibe':(4,-32),'Clip':(44,-20),'Riegel_1':(50,-38),'Riegel_2':(50,-52),'Riegel_3':(50,-66),'Riegel_4':(18,-68)}
if __name__=='__main__':
    sc=trimesh.Scene()
    for n,m in teile().items():
        t=tm(m); assert t.is_watertight and len(t.split())==1 and abs(t.bounds[0,2])<1e-6,(n,t.is_watertight,len(t.split()),t.bounds)
        print(n,t.extents.round(1),'%.1f cm3'%(t.volume/1000))
        if n in('Koerper','Deckel','Handrad','Scheibe','Clip','Riegel_1'): t.export(f"{OUT}/models/Tresor_{n.replace('_1','_4x')}.stl")
        T=np.eye(4);T[:2,3]=np.array(POS[n])+128; sc.add_geometry(t,node_name=n,geom_name=n,transform=T)
    sc.export(f'{OUT}/models/Tresor.3mf')
