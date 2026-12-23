"""Party Popper mit Gummiband: Flasche, Kolben, Korken, Zugstift, Sicherungsstift.
Koordinaten der Flasche wie gedruckt: z=0 Halsoberkante (auf dem Bett), +z zur Muendung."""
import os,sys,numpy as np,trimesh
from manifold3d import Manifold,CrossSection
from shapely.geometry import Polygon,LineString,Point,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.affinity import translate
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
TEXT='2027'; L=100.; RK=25.; RI=22.6; HUB=42.; ZP=14.5      # Laenge, Koerper aussen/innen, Kolbenhub, Lage Zugstift
RS,FL=5.,4.2; SP=.35                                        # Stange: Radius, halbe Flachseite, Spiel
DV=96.; TIEF=12.                                            # Kolbenflaeche nach dem Schuss, Stange im Korken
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
def schrift():
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; import subprocess
    f=subprocess.check_output(['fc-match','-f','%{file}','Archivo Black']).decode()
    g=Polygon()
    for q in TextPath((0,0),TEXT,size=21,prop=FontProperties(fname=f)).to_polygons(): g=g.symmetric_difference(Polygon(q).buffer(0))
    x0,y0,x1,y1=g.bounds; g=translate(g,-(x0+x1)/2,-(y0+y1)/2)
    def w(p): a=-np.pi/2-p[0]/RK; r=RK-.4+p[2]; return (r*np.cos(a),r*np.sin(a),76-p[1])
    return ex(g,0,1.2).refine_to_length(1.2).warp(w)
def flasche():
    m=rev([(0,0),(12,0),(13,1),(13,7),(11,9),(11,20),(RK,34),(RK,L-7),(RK+1.2,L-5.8),(RK+1.2,L-.6),(RK+.6,L),(0,L)])
    m-=rev([(0,19),(RS+SP,19),(RI,19+RI-RS-SP),(RI,L+1),(0,L+1)])
    fin=Polygon([(23,32),(33,42),(33,52),(32.3,53),(30.2,53),(30.2,45.5),(29.5,44.8),(27.7,44.8),(27,45.5),(27,56),(23,60)])
    f=ex(fin,-3,3).rotate((90,0,0)); m+=(f+f.rotate((0,0,180)))-cyl(RI+.6,0,99)
    m-=ex(stange(SP),-1,20); m-=quer(2.3,40,ZP,'y')
    for k in range(8):
        a=np.radians(22.5+45*k); m-=cyl(3.5,10,45).translate((17.7*np.cos(a),17.7*np.sin(a),0))   # Luftloecher
    return m+schrift()
LS=DV-0+TIEF                                               # Kolbenflaeche bis Stangenende
def kolben():
    m=cyl(RI-.9,0,.5,RI-.5)+cyl(RI-.5,.5,10)-cyl(RI-2.3,2.6,11)
    m+=cyl(13,2.5,10.5,RS)+ex(stange(),0,LS-1)+ex(stange(-.5),LS-1.01,LS)
    m=m^(cyl(RI,0,10.6)+ex(stange(),0,LS))
    return m-quer(2.3,30,DV-HUB-ZP,'y')-quer(1.7,30,LS-6,'x')
def korken():
    m=cyl(12.2,0,.8,13)+cyl(13,.8,13)+cyl(13,13,16,10.5)
    m-=ex(stange(.2),-1,TIEF+.2); m-=quer(1.7,40,6,'x')
    kern=box(-10.8,-20,10.8,20)
    m-=ex(box(-20,-5.5,20,5.5).difference(kern),-1,20)+ex(box(-20,-5.5,20,5.5),14,20)          # Rille fuers Gummiband
    return m
def prisma(p,h,c): return Manifold.batch_hull([ex(p.buffer(-c),0,h),ex(p,c,h-c)])
def zugstift():
    r=Point(0,0).buffer(9.5,quad_segs=24).difference(Point(0,0).buffer(5.5,quad_segs=24))
    return prisma(box(8,-1.8,40,1.8),3.6,.7)+ex(r.buffer(-.4),0,.4)+ex(r,.4,3.2)+ex(r.buffer(-.4),3.2,3.6)
def sicherung(): return prisma(box(-10.3,-1.5,10.3,1.5),2.8,.6)
def tm(m): g=m.to_mesh();return trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts)
def teile(): return {'Flasche':flasche(),'Kolben':kolben(),'Korken':korken(),'Zugstift':zugstift(),'Sicherungsstift':sicherung()}
POS={'Flasche':(-35,0),'Kolben':(25,0),'Korken':(-5,-42),'Zugstift':(26,-42),'Sicherungsstift':(-38,-45)}
if __name__=='__main__':
    sc=trimesh.Scene()
    for n,m in teile().items():
        t=tm(m);assert t.is_watertight and len(t.split())==1 and abs(t.bounds[0,2])<1e-6,(n,len(t.split()),t.bounds)
        print(n,t.extents.round(1),'%.1f cm3'%(t.volume/1000));t.export(f'{OUT}/models/Popper_{n}.stl')
        T=np.eye(4);T[:2,3]=np.array(POS[n])+128;sc.add_geometry(t,node_name=n,geom_name=n,transform=T)
    sc.export(f'{OUT}/models/Partypopper.3mf')
