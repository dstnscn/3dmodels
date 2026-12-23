"""Party Popper mit Gummiband: Flasche, Kolben, Korken, Zugstift, Sicherungsstift.
Einbaulage: z=0 Halsoberkante, +z zur Muendung. Gedruckt wird die Flasche auf der Muendung stehend."""
import os,numpy as np,trimesh
from manifold3d import Manifold,CrossSection
from shapely.geometry import Polygon,Point,box
from shapely.geometry.polygon import orient
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
L=66.; RK=18.; RI=15.8; HUB=26.; ZP=10.       # Laenge, Koerper aussen/innen, Kolbenhub, Lage Zugstift
RS,FL=4.,3.4; SP=.35                         # Stange: Radius, halbe Flachseite, Spiel
RH,RL=8.,9.5                                 # Hals, Halslippe
DV=63.; TIEF=9.                              # Kolbenflaeche nach dem Schuss, Stange im Korken
def cs(p):
    ps=[p] if p.geom_type=='Polygon' else list(p.geoms); c=[]
    for q in map(orient,ps): c.append(np.array(q.exterior.coords)[:-1]);c+=[np.array(i.coords)[:-1] for i in q.interiors]
    return CrossSection(c)
def ex(p,a,b): return Manifold.extrude(cs(p),b-a).translate((0,0,a))
def rev(pts): return Manifold.revolve(cs(Polygon(pts)),128)
def cyl(r,a,b,r2=None): return Manifold.cylinder(b-a,r,r if r2 is None else r2,64).translate((0,0,a))
def stange(d=0): return Point(0,0).buffer(RS+d,quad_segs=24).intersection(box(-9,-FL-d,9,FL+d))
def quer(r,l,z,achse): 
    m=Manifold.cylinder(l,r,r,40).translate((0,0,-l/2)); m=m.rotate((0,90,0)) if achse=='x' else m.rotate((90,0,0)); return m.translate((0,0,z))
def flasche():
    zi=13.; zk=zi+RI-RS-SP
    m=rev([(0,0),(RL-.8,0),(RL,.8),(RL,5),(RH,6.5),(RH,14),(RK,14+RK-RH),(RK,L-4.5),(RK+.9,L-3.6),(RK+.9,L-.4),(RK+.5,L),(0,L)])
    # Haken: Schlitz ist zur Muendung offen, das Gummi wird von dort eingefaedelt
    fin=Polygon([(16.5,21.5),(25.2,30),(25.2,L-.4),(24.8,L),(22.2,L),(22.2,31),(21.4,30.2),(20,30.2),(19.2,31),(19.2,L),(16.5,L)])
    f=ex(fin,-2.5,2.5).rotate((90,0,0)); m+=f+f.rotate((0,0,180))
    m-=rev([(0,zi),(RS+SP,zi),(RI,zk),(RI,L+1),(0,L+1)])
    m-=ex(stange(SP),-1,zi+1); m-=quer(1.95,40,ZP,'y')
    for k in range(8):
        a=np.radians(22.5+45*k); m-=cyl(2.8,8,32).translate((12.6*np.cos(a),12.6*np.sin(a),0))   # Luftloecher
    return m
LS=DV+TIEF                                               # Kolbenflaeche bis Stangenende
def kolben():
    m=cyl(RI-.8,0,.4,RI-.4)+cyl(RI-.4,.4,8.5)-cyl(RI-2,2.2,9)
    m+=cyl(9.5,2.1,8.5,RS)+ex(stange(),0,LS-1)+ex(stange(-.5),LS-1.01,LS)
    m=m^(cyl(RI,0,8.6)+ex(stange(),0,LS))
    return m-quer(1.95,30,DV-HUB-ZP,'y')-quer(1.4,30,LS-4.5,'x')
def korken():
    m=cyl(RL-.7,0,.7,RL)+cyl(RL,.7,9.7)+cyl(RL,9.7,12,7.4)
    m-=ex(stange(.2),-1,TIEF+.2); m-=quer(1.4,40,4.5,'x')
    rille=box(-20,-4.2,20,4.2)
    return m-ex(rille.difference(box(-7.8,-20,7.8,20)),-1,20)-ex(rille,10.7,20)      # Rille fuers Gummiband
def prisma(p,h,c): return Manifold.batch_hull([ex(p.buffer(-c),0,h),ex(p,c,h-c)])
def zugstift():
    r=Point(0,0).buffer(7.5,quad_segs=24).difference(Point(0,0).buffer(4,quad_segs=24))
    return prisma(box(6,-1.5,31,1.5),3,.6)+ex(r.buffer(-.4),0,.4)+ex(r,.4,2.6)+ex(r.buffer(-.4),2.6,3)
def sicherung(): return prisma(box(-7.5,-1.2,7.5,1.2),2.2,.5)
def tm(m): g=m.to_mesh();return trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts)
def teile(): return {'Flasche':flasche().rotate((180,0,0)).translate((0,0,L)),'Kolben':kolben(),'Korken':korken(),'Zugstift':zugstift(),'Sicherungsstift':sicherung()}
POS={'Flasche':(-28,0),'Kolben':(20,0),'Korken':(-22,-34),'Zugstift':(8,-30),'Sicherungsstift':(-2,-46)}
if __name__=='__main__':
    sc=trimesh.Scene()
    for n,m in teile().items():
        t=tm(m);assert t.is_watertight and len(t.split())==1 and abs(t.bounds[0,2])<1e-6,(n,len(t.split()),t.bounds)
        print(n,t.extents.round(1),'%.1f cm3'%(t.volume/1000));t.export(f'{OUT}/models/Popper_{n}.stl')
        T=np.eye(4);T[:2,3]=np.array(POS[n])+128;sc.add_geometry(t,node_name=n,geom_name=n,transform=T)
    sc.export(f'{OUT}/models/Partypopper.3mf')
