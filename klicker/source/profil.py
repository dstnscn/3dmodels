"""2D-Profil des Klickeinsatzes (x quer, y Druckrichtung), wie gedruckt (entspannt)."""
import numpy as np
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from shapely import affinity
T=0.84; B=8.0; L=15.0; STROKE=3.2; PRE=0.6
yb=1.8; g0=0.9; gaps=[0,1.5,4.3,1.5]   # mittlerer Spalt schliesst einseitig um den ganzen Weg (3.8)
rows=[yb+g0+T/2+i*T+sum(gaps[:i+1]) for i in range(4)]
YS=rows[-1]+T/2+g0            # Unterkante Kopf
YN=YS+0.9                      # Nasenmitte
XH=8.0; NG=0.45; INT=0.5; BH=NG+INT
YC=YN+1.9+PRE                  # Rastkamm (entspannt)
A1,A2=50,20
YF=YN+0.8+STROKE+PRE+0.5       # Auflage Kappe
XA=9.6
def spring_path():
    h=L/2
    r=rows
    return [(0,yb),(0,r[0]),(-h,r[0]),(-h,r[1]),(h,r[1]),(h,r[2]),(-h,r[2]),(-h,r[3]),(0,r[3]),(0,YS)]
def head():
    lo=BH/np.tan(np.radians(A1)); hi=BH/np.tan(np.radians(A2)); f=.15
    p=[(XH,YS),(XH,YC-f-lo),(XH+BH,YC-f),(XH+BH,YC+f),(XH,YC+f+hi),(XH,YF)]
    p=p+[(4,YF),(4,YF+5)]
    p=p+[(-x,y) for x,y in p[::-1]]
    return Polygon(p)
def arm(s=1):
    a=box(XA,yb-.2,XA+T,YN+.8)
    n=Polygon([(XH+NG+.25,YN-.25),(XH+NG+.25,YN+.25),(XA+.1,YN+.8),(XA+.1,YN-1.2)]).union(Point(XH+NG+.3,YN).buffer(.3))
    root=Polygon([(XA-.8,yb-.1),(XA+.1,yb-.1),(XA+.1,yb+1.2)])
    p=unary_union([a,n,root]); 
    return p if s>0 else affinity.scale(p,-1,1,origin=(0,0))
def einsatz():
    sp=LineString(spring_path()).buffer(T/2,cap_style=2,join_style=1)
    base=box(-11.1,0,11.1,yb)
    rund=lambda g: g.buffer(.35).buffer(-.35)          # Innenecken ausrunden
    # getrennt ausrunden, sonst verschmilzt der Spalt zwischen Nase und Kopf
    return unary_union([rund(unary_union([base,sp,head()])),rund(unary_union([base,arm(1),arm(-1)]))])
