# small modelling kit: triangles [material, r,g,b, normal, three corners], cross product along the normal
import math,numpy as np
TRI=[];SOLID=[];SEG=[];LAMP=[];UPV=np.array([0,1.,0])
rgb=lambda c:tuple(int(max(0,min(255,round(v)))) for v in c[:3])
sh=lambda c,k:tuple(max(0,min(255,v*k)) for v in c)
def tri(m,c,a,b,d,out):
    a,b,d=[np.asarray(q,float) for q in(a,b,d)];g=np.cross(b-a,d-a);l=np.linalg.norm(g)
    if l<1e-9:return
    g/=l
    if g@np.asarray(out,float)<0:b,d=d,b;g=-g
    TRI.append([m,*rgb(c),*np.round(g,3).tolist(),*np.round(np.r_[a,b,d],3).tolist()])
def quad(m,c,a,b,d,e,out):tri(m,c,a,b,d,out);tri(m,c,a,d,e,out)
class Fr:
    """frame at (x,y,z): u to the right seen from the front, v up, w towards the viewer (nx,nz)"""
    def __init__(s,x,y,z,nx,nz):l=math.hypot(nx,nz) or 1;s.o=np.array([x,y,z],float);s.n=np.array([nx/l,0,nz/l]);s.t=np.array([-nz/l,0,nx/l])
    def P(s,u,v,w=0.):return s.o+s.t*u+UPV*v+s.n*w
    def N(s,a,b,c):return s.t*a+UPV*b+s.n*c
    def box(s,l,r,b,t,k,f,m,c,skip=''):
        for q,a,bb,d,e,n in(('f',(l,b,f),(r,b,f),(r,t,f),(l,t,f),(0,0,1)),('k',(l,b,k),(r,b,k),(r,t,k),(l,t,k),(0,0,-1)),('r',(r,b,k),(r,b,f),(r,t,f),(r,t,k),(1,0,0)),('l',(l,b,k),(l,b,f),(l,t,f),(l,t,k),(-1,0,0)),('t',(l,t,k),(r,t,k),(r,t,f),(l,t,f),(0,1,0)),('b',(l,b,k),(r,b,k),(r,b,f),(l,b,f),(0,-1,0))):
            if q in skip:continue
            quad(m,c,s.P(*a),s.P(*bb),s.P(*d),s.P(*e),s.N(*n))
    def face(s,Q,w,m,c,back=False):
        """flat convex polygon given by (u,v) in the plane w"""
        P=[s.P(u,v,w) for u,v in Q];n=s.N(0,0,-1 if back else 1)
        for i in range(1,len(P)-1):tri(m,c,P[0],P[i],P[i+1],n)
def rod(a,b,r,c,m=64,n=6,r2=None,cap=True):
    a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;l=np.linalg.norm(d);r2=r if r2 is None else r2
    if l<1e-4:return
    d/=l;s=np.cross(d,UPV if abs(d[1])<.9 else np.array([1.,0,0]));s/=np.linalg.norm(s);h=np.cross(d,s)
    for i in range(n):
        p,q=2*math.pi*i/n,2*math.pi*(i+1)/n;A=s*math.cos(p)+h*math.sin(p);B=s*math.cos(q)+h*math.sin(q);quad(m,c,a+A*r,a+B*r,b+B*r2,b+A*r2,A+B)
        if cap:tri(m,c,b,b+A*r2,b+B*r2,d);tri(m,c,a,a+A*r,a+B*r,-d)
def dome(p,r,h,c,m=64,n=8,k=3):
    p=np.asarray(p,float)
    for j in range(k):
        a,b=math.pi/2*j/k,math.pi/2*(j+1)/k
        for i in range(n):
            s,t=2*math.pi*i/n,2*math.pi*(i+1)/n;Q=lambda e,f:p+np.array([math.cos(f)*math.cos(e)*r,math.sin(e)*h,math.sin(f)*math.cos(e)*r]);quad(m,c,Q(a,s),Q(a,t),Q(b,t),Q(b,s),Q((a+b)/2,(s+t)/2)-p+UPV*.01)
# ---- letters drawn with strokes on a field of 1 x 1.4
G={'A':[[0,0,.5,1.4,1,0],[.18,.5,.82,.5]],'B':[[0,0,0,1.4,.6,1.4,.85,1.22,.85,.95,.6,.76,0,.76],[.6,.76,.95,.55,.95,.2,.65,0,0,0]],'C':[[1,1.15,.75,1.38,.3,1.38,0,1.05,0,.35,.3,.02,.75,.02,1,.25]],'D':[[0,0,0,1.4,.55,1.4,.95,1.05,.95,.35,.55,0,0,0]],'E':[[.9,1.4,0,1.4,0,0,.9,0],[0,.73,.7,.73]],'F':[[.9,1.4,0,1.4,0,0],[0,.73,.7,.73]],'G':[[1,1.15,.75,1.38,.3,1.38,0,1.05,0,.35,.3,.02,.75,.02,1,.25,1,.65,.6,.65]],'H':[[0,0,0,1.4],[1,0,1,1.4],[0,.73,1,.73]],'I':[[.5,0,.5,1.4]],'J':[[.8,1.4,.8,.3,.6,.02,.25,.02,0,.3]],'K':[[0,0,0,1.4],[.95,1.4,0,.62],[.32,.88,1,0]],'L':[[0,1.4,0,0,.85,0]],'M':[[0,0,.05,1.4,.55,.45,1.05,1.4,1.1,0]],'N':[[0,0,0,1.4,1,0,1,1.4]],'O':[[.5,1.4,.12,1.2,0,.7,.12,.2,.5,0,.88,.2,1,.7,.88,1.2,.5,1.4]],'P':[[0,0,0,1.4,.65,1.4,.93,1.2,.93,.88,.65,.68,0,.68]],'Q':[[.5,1.4,.12,1.2,0,.7,.12,.2,.5,0,.88,.2,1,.7,.88,1.2,.5,1.4],[.6,.35,1.02,-.08]],'R':[[0,0,0,1.4,.65,1.4,.93,1.2,.93,.88,.65,.70,0,.70],[.5,.70,1,0]],'S':[[.95,1.15,.7,1.38,.28,1.38,.03,1.15,.08,.88,.85,.55,.97,.27,.72,.02,.25,.02,0,.25]],'T':[[0,1.4,1,1.4],[.5,1.4,.5,0]],'U':[[0,1.4,0,.35,.25,.02,.75,.02,1,.35,1,1.4]],'V':[[0,1.4,.5,0,1,1.4]],'W':[[0,1.4,.3,0,.6,1.0,.9,0,1.2,1.4]],'X':[[0,0,1,1.4],[0,1.4,1,0]],'Y':[[0,1.4,.5,.7,1,1.4],[.5,.7,.5,0]],'Z':[[0,1.4,1,1.4,0,0,1,0]],'-':[[.2,.7,.8,.7]],'&':[[1,0,.2,1.0,.25,1.3,.5,1.4,.72,1.2,.6,.9,.1,.5,.05,.2,.3,.0,.65,.05,1,.6]],'.':[[.45,.0,.55,.0]],' ':[],'0':[[.5,1.4,.12,1.2,0,.7,.12,.2,.5,0,.88,.2,1,.7,.88,1.2,.5,1.4]],'1':[[.2,1.1,.55,1.4,.55,0]],'2':[[.03,1.1,.3,1.38,.7,1.38,.95,1.1,.9,.8,0,0,1,0]],'3':[[.05,1.38,.9,1.38,.45,.85,.85,.65,.95,.35,.7,.02,.25,.02,0,.25]],'4':[[.75,0,.75,1.4,0,.4,1,.4]],'5':[[.9,1.4,.15,1.4,.08,.8,.6,.88,.95,.6,.95,.3,.65,.02,.2,.02,0,.2]],'6':[[.85,1.3,.4,1.35,.05,.8,.05,.3,.35,.02,.7,.05,.95,.35,.85,.7,.5,.8,.1,.6]],'7':[[0,1.4,1,1.4,.35,0]],'8':[[.5,.76,.15,.95,.15,1.2,.5,1.4,.85,1.2,.85,.95,.5,.76,.05,.5,.05,.2,.5,0,.95,.2,.95,.5,.5,.76]],'9':[[.15,.1,.6,.05,.95,.6,.95,1.1,.65,1.38,.3,1.35,.05,1.05,.15,.7,.5,.6,.9,.8]]}
for a_,b_ in(('Ä','A'),('Ö','O'),('Ü','U')):G[a_]=G[b_]+[[.26,1.60,.34,1.60],[.66,1.60,.74,1.60]]
AD=lambda t:.55 if t in'I.' else 1.28 if t=='M' else 1.38 if t=='W' else .7 if t==' ' else 1.2
def width(t,h):return sum(AD(c) for c in t)*h/1.4-.2*h/1.4
def text(fr,t,u,v,h,w,c,m=64,bold=.17,center=True,both=False):
    """flat letters of height h in the plane w of a frame, middle at u"""
    k=h/1.4;W=width(t,h);x=u-W/2 if center else u;r=bold*k*.5*1.05
    for ch in t:
        off=-.23*k if ch in'I.' else 0
        for l in G.get(ch,[]):
            Q=[(x+off+l[j]*k,v+l[j+1]*k) for j in range(0,len(l),2)];n=len(Q)
            for i in range(n-1):
                a,b=np.array(Q[i]),np.array(Q[i+1]);d=b-a;L=np.linalg.norm(d)
                if L<1e-6:continue
                d/=L;s=np.array([-d[1],d[0]])*r;a=a-d*r*(.8 if i==0 else .55);b=b+d*r*(.8 if i==n-2 else .55);P=[a-s,b-s,b+s,a+s];fr.face(P,w,m,c)
                if both:fr.face([(2*u-p[0],p[1]) for p in P],-w,m,c,True)
        x+=AD(ch)*k
