from profil import *
E=dict(PLA=2600,PETG=1900)
def frame(path,E_,Fn):
    # Balken-FEM; Fuss fest, Kopf gefuehrt (ux=0,rot=0)
    P=[]
    for a,b in zip(path[:-1],path[1:]):
        n=max(2,int(np.hypot(*(np.subtract(b,a)))/.5)); P+= [tuple(np.array(a)+(np.subtract(b,a))*i/n) for i in range(n)]
    P.append(path[-1]);P=np.array(P);N=len(P);K=np.zeros((3*N,3*N));A=B*T;I=B*T**3/12;els=[]
    for i in range(N-1):
        d=P[i+1]-P[i];l=np.hypot(*d);c,s=d/l
        a=E_*A/l;k1=12*E_*I/l**3;k2=6*E_*I/l**2;k3=4*E_*I/l
        k=np.array([[a,0,0,-a,0,0],[0,k1,k2,0,-k1,k2],[0,k2,k3,0,-k2,k3/2],[-a,0,0,a,0,0],[0,-k1,-k2,0,k1,-k2],[0,k2,k3/2,0,-k2,k3]])
        R=np.eye(6);r=np.array([[c,s],[-s,c]]);R[:2,:2]=r;R[3:5,3:5]=r
        ix=np.arange(3*i,3*i+6);K[np.ix_(ix,ix)]+=R.T@k@R;els.append((k@R,ix))
    fr=[i for i in range(3*N) if i not in (0,1,2,3*N-3,3*N-1)]
    f=np.zeros(3*N);f[3*N-2]=-1;u=np.zeros(3*N);u[fr]=np.linalg.solve(K[np.ix_(fr,fr)],f[fr])
    M=max(abs((k@u[ix])[[2,5]]).max() for k,ix in els)
    k=1/-u[3*N-2]; return k,M*T/2/I/E_,u.reshape(-1,3),P
from shapely.affinity import translate
H=head();Ar=arm(1)
s=np.linspace(0,STROKE,161);d=[]
for q in s:
    h=translate(H,0,-(q+PRE));lo,hi=0,2.
    if not h.intersects(Ar): d.append(0);continue
    for _ in range(25):
        m=(lo+hi)/2
        if h.intersects(translate(Ar,m,0)): lo=m
        else: hi=m
    d.append(hi)
d=np.array(d);sl=np.gradient(d,s)
la=YN-yb
if __name__=="__main__":
  print('YS',YS,'YN',YN,'YC',YC,'YF',YF,'maxdefl',d.max())
  for m,e in E.items():
    k,eps,_,_=frame(spring_path(),e,1); ka=3*e*B*T**3/12/la**3
    print(m,'k',k,'Dehnung max %',100*eps*k*(STROKE+PRE),'Arm k',ka,'Arm %',100*1.5*T*d.max()/la**2)
    for mu in(.2,.3,.4):
        th=np.arctan(sl);ph=np.arctan(mu)
        fs=k*(s+PRE); dn=fs+2*ka*d*np.tan(np.clip(th+ph,-1.5,1.5)); up=fs+2*ka*d*np.tan(th-ph)
        i=dn.argmax(); print(' mu',mu,'Druck Spitze %.1fN@%.1f danach min %.1f; Ende %.1f; Rueck min %.2fN'%(dn[i],s[i],dn[i:].min(),fs[-1],up.min()))
  e=einsatz();print(e.geom_type,e.bounds,len(e.interiors))
  # Druckspalte: Oeffnen mit kleinem Radius darf Topologie nicht aendern
  h=unary_union([head()]);print('Spalt Nase/Kopf',h.distance(arm(1)))
