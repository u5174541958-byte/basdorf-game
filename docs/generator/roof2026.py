"""Roofs of the official house model that disagree with the measured surface of 2026 (LGB bDOM) are measured again.
The outline stays official. Across the ridge the roof gets the profile that the surface shows (ridge beside the middle, lower annex, flat part), along the ridge it may
change up to a few times, both ends may be hipped. A roof is replaced only when the new one fits clearly better; trees over the roof are left out.
roof2026.py [ids] -> data/roof2026.json: id -> W, R; before that every height is an absolute one, never 'above the ground'"""
import sys,json,math,ctypes,os,subprocess,numpy as np
from base import *
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
if not os.path.exists(HERE+'fit.so') or os.path.getmtime(HERE+'fit.so')<os.path.getmtime(HERE+'fit.c'):subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',HERE+'fit.so',HERE+'fit.c','-lm'],check=True)
_C=ctypes.CDLL(HERE+'fit.so');_d=np.ctypeslib.ndpointer(np.float64,flags='C');_i=np.ctypeslib.ndpointer(np.int32,flags='C');_C.roofdp.restype=ctypes.c_double
_C.roofdp.argtypes=[ctypes.c_int]*2+[_d,_d]+[ctypes.c_int]*5+[ctypes.c_double]*4+[_i]*4
PX=.2;PA=PX*PX;BIN=.25;LAM,MU,LH=1.1,3.2,2.0;EPS=1e-7
class Surface:
    def __init__(s):
        s.S=np.array(np.load(RASTER+'s.npy',mmap_mode='r'),np.float32)-H0;D=np.array(dop());v=(D[...,3].astype(np.float32)-D[...,2])/(D[...,3].astype(np.float32)+D[...,2]+1);v=cv2.GaussianBlur(v,(0,0),1.5)
        l=np.abs(cv2.Laplacian(cv2.GaussianBlur(s.S,(0,0),.8),cv2.CV_32F,ksize=1));r=cv2.blur(l,(9,9));s.veg=((v>.12)&(cv2.GaussianBlur(D[...,1],(0,0),1.5).astype(np.float32)>=.93*cv2.GaussianBlur(D[...,2],(0,0),1.5))).astype(np.uint8);s.tree=cv2.dilate(((r>.16)|(v>.12)&(r>.07)).astype(np.uint8),np.ones((3,3),np.uint8))>0;s.N=s.S.shape[0];s.T=cv2.resize(np.load(RASTER+'g.npy').astype(np.float32)-H0,(s.N,s.N),interpolation=1)      # a smooth green surface is a green roof, not a tree
def fill(P,j0,i0,w,h):
    """mask of plan polygons (x,z) in the raster window"""
    m=np.zeros((h,w),np.uint8)
    for p in P:cv2.fillPoly(m,[np.round(np.stack([(p[:,0]+HW)/PX-.5-j0,(HW-p[:,1])/PX-.5-i0],1)*16).astype(np.int32)],1,8,4)
    return m
def top_of(R,j0,i0,w,h):
    """height of the upper roof plane at every pixel, nan outside"""
    t=np.full((h,w),-99.);from_=__import__('pack').earclip
    for p in R:
        n=np.zeros(3)
        for k in range(1,len(p)-1):n+=np.cross(p[k]-p[0],p[k+1]-p[0])
        l=np.linalg.norm(n)
        if l<1e-6 or abs(n[1])<.05*l:continue
        m=fill([p[:,[0,2]]],j0,i0,w,h)>0;i,j=np.nonzero(m);x=(j+j0+.5)*PX-HW;z=HW-(i+i0+.5)*PX;c=p.mean(0);y=c[1]-(n[0]*(x-c[0])+n[2]*(z-c[2]))/n[1];t[i,j]=np.maximum(t[i,j],y)
    return np.where(t>-90,t,np.nan)
# ---------- plan polygons
def area(p):return float((p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]).sum()/2)
def split(p,n,c):
    """simple polygon cut by the line n.x=c -> pieces with n.x<c, pieces with n.x>c"""
    d=p@n-c;d=np.where(np.abs(d)<1e-6,1e-6,d)
    if (d>0).all():return [],[p]
    if (d<0).all():return [p],[]
    V=[];k=len(p);u=np.array((-n[1],n[0]))
    for i in range(k):
        V.append((p[i],d[i]>0,None))
        if (d[i]>0)!=(d[(i+1)%k]>0):t=d[i]/(d[i]-d[(i+1)%k]);q=p[i]+(p[(i+1)%k]-p[i])*t;V.append((q,None,q@u))
    X=sorted((i for i,v in enumerate(V) if v[1] is None),key=lambda i:V[i][2]);mate={X[i]:X[i^1] for i in range(len(X))};out=([],[]);n_=len(V)
    for side in(0,1):
        todo={i for i in X if V[(i+1)%n_][1]==bool(side)}
        while todo:
            s=i=todo.pop();q=[V[i][0]];g=0
            while g<4*n_:
                i=(i+1)%n_;g+=1;q.append(V[i][0])
                if V[i][1] is None:
                    i=mate[i]
                    if i==s:break
                    todo.discard(i);q.append(V[i][0])
            q=np.array([a for a,b in zip(q,q[-1:]+q[:-1]) if np.abs(a-b).max()>1e-6])
            if len(q)>2 and abs(area(q))>.02:out[side].append(q)
    return out
# ---------- the fit
class Fit:pass
def rho(r):return np.minimum(r*r,2.25)
def tidy(seg):
    """pieces that nearly meet do meet; nearly level ones are level. seg: [t0,t1,a,b] with y=a+b*t"""
    seg=[list(q) for q in seg]
    for q in seg:
        if abs(q[3])<.035:m=(q[0]+q[1])/2;q[2]+=q[3]*m;q[3]=0.
    for p,q in zip(seg,seg[1:]):
        T=p[1];h=p[2]+p[3]*T-q[2]-q[3]*T
        if abs(p[3]-q[3])>.06:
            X=(q[2]-p[2])/(p[3]-q[3])
            if abs(X-T)<.9 and p[0]+.3<X<q[1]-.3:p[1]=q[0]=X;continue
        if abs(h)<.35:
            m=(p[2]+p[3]*T+q[2]+q[3]*T)/2
            for r,far in((p,p[0]),(q,q[1])):
                y=r[2]+r[3]*far
                if abs(far-T)>.3 and r[3]!=0:r[3]=(y-m)/(far-T);r[2]=m-r[3]*T
                else:r[2]=m-r[3]*T
    return seg
def simplify(seg):
    """the surface model rounds ridges and eaves off: a narrow piece on a ridge or at the edge is no part of the roof"""
    seg=[list(q) for q in seg];go=True
    while go and len(seg)>1:
        go=False
        for i in range(1,len(seg)-1):
            p,q,r=seg[i-1:i+2]
            if q[1]-q[0]<2.3 and p[3]>.2 and r[3]<-.2:
                X=(r[2]-p[2])/(p[3]-r[3])
                if q[0]-.6<X<q[1]+.6 and p[2]+p[3]*X-q[2]-q[3]*min(max(X,q[0]),q[1])<1.:p[1]=r[0]=X;del seg[i];go=True;break
        if go:continue
        for i in range(1,len(seg)-1):                          # a short plane as steep as a wall is a step between two roofs
            p,q,r=seg[i-1:i+2]
            if abs(q[3])>1.55 and q[1]-q[0]<2.7 and (p[3]*q[3]<.6*q[3]**2) and (r[3]*q[3]<.6*q[3]**2):p[1]=r[0]=(q[0]+q[1])/2;del seg[i];go=True;break
        if go:continue
        for i,j,k in((0,1,0),(len(seg)-1,len(seg)-2,1)):
            q,r=seg[i],seg[j];m=(q[0]+q[1])/2;f=lambda v,x:v[2]+v[3]*x
            if q[1]-q[0]<1.5 and abs(f(q,q[k])-f(r,q[k]))<.65 and abs(f(q,m)-f(r,m))<.4:r[k]=q[k];del seg[i];go=True;break
    return seg
def predict(F,s,t):
    y=np.full(len(s),np.nan)
    for k,(s0,s1,seg) in enumerate(F.parts):
        m=(s>=(s0 if k else -1e9))&(s<(s1 if k<len(F.parts)-1 else 1e9))
        for i,(t0,t1,a,b) in enumerate(seg):q=m&(t>=(t0 if i else -1e9))&(t<(t1 if i<len(seg)-1 else 1e9));y[q]=a+b*t[q]
    for h,g,sg in F.hips:y=np.minimum(y,h+g*(s*sg))
    return y
def refine(F,s,t,y):
    for _ in range(4):
        for k,(s0,s1,seg) in enumerate(F.parts):
            m=(s>=(s0 if k else -1e9))&(s<(s1 if k<len(F.parts)-1 else 1e9))
            for h,g,sg in F.hips:m&=y>-1e9;m&=(h+g*(s*sg)>predict(P_(F),s,t))
            for i,q in enumerate(seg):
                u=m&(t>=(q[0] if i else -1e9)+.15)&(t<(q[1] if i<len(seg)-1 else 1e9)-.15)
                if u.sum()<12:continue
                r=y[u]-q[2]-q[3]*t[u];w=np.where(np.abs(r)<.45,(1-(r/.45)**2)**2,0)
                if w.sum()<8:r=r-np.median(r);w=np.where(np.abs(r)<.45,(1-(r/.45)**2)**2,0)
                if w.sum()<8:continue
                W_=w.sum();T=(w*t[u]).sum()/W_;Y_=(w*y[u]).sum()/W_;v=(w*(t[u]-T)**2).sum();b=(w*(t[u]-T)*(y[u]-Y_)).sum()/v if v>.02*W_ else 0.;b=float(np.clip(b,-2.2,2.2));q[3]=b;q[2]=float(Y_-b*T)
        F.parts=[(s0,s1,simplify(tidy(seg))) for s0,s1,seg in F.parts]
    return F
def P_(F):q=Fit();q.parts=F.parts;q.hips=[];return q
def hips(F,s,t,y):
    """a sloping plane at the ends of the ridge"""
    if len(F.parts)!=1:return F
    seg=F.parts[0][2]
    if len(seg)>3 or any(a[3]<b[3]-1e-6 for a,b in zip(seg,seg[1:])) or any(abs(a[2]+a[3]*a[1]-b[2]-b[3]*a[1])>.02 for a,b in zip(seg,seg[1:])) or all(abs(q[3])<.05 for q in seg):return F
    base=predict(P_(F),s,t);lo,hi=s.min(),s.max();L=hi-lo
    for sg,end in((1.,lo),(-1.,hi)):
        m=(s-end)*sg<L*.5;S_=s[m]*sg;Y_=y[m];B=base[m];c0=rho(Y_-B).sum()*PA;best=(c0-LH,None);e=end*sg
        for g in(.35,.5,.65,.8,.95,1.1,1.3,1.6):
            for h in np.arange(B.min()-2.5,B.max()-.3,.25):
                c=rho(Y_-np.minimum(B,h+g*(S_-e))).sum()*PA
                if c<best[0]:best=(c,(h,g))
        if best[1] is None:continue
        h,g=best[1]
        for _ in range(5):
            u=(h+g*(S_-e)<B-.05);r=Y_-h-g*(S_-e);w=np.where(u&(np.abs(r)<.5),(1-(r/.5)**2)**2,0)
            if w.sum()<15:break
            W_=w.sum();T=(w*S_).sum()/W_;V_=(w*Y_).sum()/W_;v=(w*(S_-T)**2).sum()
            if v<.02*W_:break
            g=float(np.clip((w*(S_-T)*(Y_-V_)).sum()/v,.2,1.75));h=float(V_-g*(T-e))
        F.hips.append((h-g*e,g,sg))
    return F
def sinks(F,fs,ft,gl,s,t,y):
    """a roof that runs down to the ground is mostly no roof: there the surface makes a step. Only when the whole slope is measured like that (A-frame house) it stays"""
    lo,hi=ft.min(),ft.max();P=predict(F,s,t);r=np.abs(y-P)<.4;real=lambda m:m.sum()*PA>14 and r[m].mean()>.8
    for k,(s0,s1,seg) in enumerate(F.parts):
        for i,(t0,t1,a,b) in enumerate(seg):
            v=sorted((a+b*(lo if i==0 else t0),a+b*(hi if i==len(seg)-1 else t1)))
            if v[1]>gl+2.4 and v[0]<gl+1.2 and not real((s>=(s0 if k else -1e9))&(s<(s1 if k<len(F.parts)-1 else 1e9))&(t>=(t0 if i else -1e9))&(t<(t1 if i<len(seg)-1 else 1e9))):return True
    return any(min(h+g*fs.min()*sg,h+g*fs.max()*sg)<gl+1.4 and not real(np.abs(h+g*s*sg-P)<1e-6) for h,g,sg in F.hips)
def cost(F,s,t,y):return float(rho(y-predict(F,s,t)).sum()*PA+LAM*sum(len(p[2]) for p in F.parts)+MU*(len(F.parts)-1)+LH*len(F.hips))
def fit(s,t,y,fs,ft,gl):
    """s along, t across; fs, ft: all pixels of the outline; gl: level of the ground"""
    s0,t0=fs.min(),ft.min();Ns,Nt=int((fs.max()-s0)/BIN)+1,int((ft.max()-t0)/BIN)+1
    if Nt>380 or Ns>800:return None
    i,j=((s-s0)/BIN).astype(int),((t-t0)/BIN).astype(int);q=np.zeros((Ns,Nt,6))
    for c,v in enumerate((np.ones_like(t),t,t*t,y,t*y,y*y)):q[...,c]=np.bincount(i*Nt+j,v,Ns*Nt).reshape(Ns,Nt)
    f=np.bincount(((fs-s0)/BIN).astype(int)*Nt+((ft-t0)/BIN).astype(int),minlength=Ns*Nt).reshape(Ns,Nt).astype(float);best=None
    def run(lo,hi,one):
        cs=np.zeros(64,np.int32);nc=np.zeros(1,np.int32);ct=np.zeros((64,64),np.int32);nt=np.zeros(64,np.int32);_C.roofdp(Ns,Nt,np.ascontiguousarray(q),np.ascontiguousarray(f),lo,hi,one,7,4,LAM,MU,2.2,PA,cs,nc,ct,nt);F=Fit();F.parts=[];F.hips=[]
        for k in range(nc[0]-1):
            seg=[]
            for a,b in zip(ct[k][:nt[k]],ct[k][1:nt[k]]):
                Q=q[cs[k]:cs[k+1],a:b].sum((0,1));n=Q[0]
                if n<max(3,.22*f[cs[k]:cs[k+1],a:b].sum()):h,g=((Q[3]/n if n>=3 else float(np.median(y))),0.)
                else:d=n*Q[2]-Q[1]**2;g=float(np.clip((n*Q[4]-Q[1]*Q[3])/d,-2.2,2.2)) if d>1e-6*n*n else 0.;h=(Q[3]-g*Q[1])/n
                seg.append([t0+a*BIN,t0+b*BIN,float(h),float(g)])
            if not seg:return None
            F.parts.append((s0+cs[k]*BIN,s0+cs[k+1]*BIN,seg))
        F.parts=[(a,b,tidy(g)) for a,b,g in F.parts];return F
    m=max(3,int(Ns*.14));C=[run(0,Ns,0),run(0,Ns,1),run(max(0,Ns//2-m),min(Ns,Ns//2+m),1)];lo,hi=np.percentile(y,(1,99));easy=None
    for k,F in enumerate(C):
        if F is None:continue
        F=refine(F,s,t,y);F=hips(F,s,t,y)
        if F.hips:F=refine(F,s,t,y)
        c=cost(F,s,t,y);r=y-predict(F,s,t);a=predict(F,fs,ft);wild=np.nanmax(a)>hi+.9 or sinks(F,fs,ft,gl,s,t,y);n=sum(len(p[2]) for p in F.parts)
        if wild:continue
        if best is None or c<best[0]:best=(c,F)
        q=float(np.where(r<0,rho(r),.35*rho(r)).sum()*PA)+LAM*n+LH*len(F.hips)              # dormers and cross gables stand on the simple roof later (houses.bumps)
        if len(F.parts)==1 and n<5 and (easy is None or q<easy[0]):easy=(q,F)
    if best is None:return None
    F=best[1]
    if (len(F.parts)>3 or sum(len(p[2]) for p in F.parts)>6) and easy:return (easy[0],easy[1],True)
    return (*best,False)
# ---------- back to polygons
def solid(F,G,e,f,o,gl=-99.):
    """walls and roof over the outline G (list of corners x,y,z of the official ground polygon); where the surface lies at ground level nothing is built"""
    P=np.stack([(G[:,[0,2]]-o)@e,(G[:,[0,2]]-o)@f],1);P=np.array([a for a,b in zip(P,np.roll(P,1,0)) if np.abs(a-b).max()>.02]);u_=np.roll(P,1,0)-P;v_=np.roll(P,-1,0)-P;P=P[np.abs(u_[:,0]*v_[:,1]-u_[:,1]*v_[:,0])/np.maximum(np.hypot(*(u_-v_).T),1e-9)>.004];Z=[]            # (polygon, a, bs, bt)
    PL=[]
    if F.hips:
        seg=F.parts[0][2];A=[(q[2],0.,q[3]) for q in seg]+[(h,g*sg,0.) for h,g,sg in F.hips]
        for k,p in enumerate(A):
            L=[P]
            for j,q in enumerate(A):
                if j==k:continue
                n=np.array((p[1]-q[1],p[2]-q[2]));c=q[0]-p[0]
                if np.hypot(*n)<1e-6:continue
                L=[r for v in L for r in split(v,n,c)[0]]
            Z+=[(v,p) for v in L]
    else:
        rest=[P];T=F.parts
        for k,(s0,s1,seg) in enumerate(T):
            if k<len(T)-1:here=[];nxt=[];[(here.extend(a),nxt.extend(b)) for a,b in (split(v,np.array((1.,0.)),s1) for v in rest)];rest=nxt
            else:here=rest
            for i,q in enumerate(seg):
                if i<len(seg)-1:a_=[];b_=[];[(a_.extend(a),b_.extend(b)) for a,b in (split(v,np.array((0.,1.)),q[1]) for v in here)];here=b_
                else:a_=here
                Z+=[(v,(q[2],0.,q[3])) for v in a_]
    if not Z:return None
    # corners of one piece on an edge of another one belong to both
    Q=np.concatenate([v for v,_ in Z]);N=[]
    for v,p in Z:
        o_=[]
        for a,b in zip(v,np.roll(v,-1,0)):
            d=b-a;l=np.hypot(*d);o_.append(a)
            if l<.02:continue
            u=(Q-a)@d/l;w=np.abs((Q-a)@np.array((-d[1],d[0]))/l);m=(w<2e-4)&(u>.01)&(u<l-.01)
            if m.any():
                x=np.sort(u[m]);x=x[np.r_[True,np.diff(x)>.01]];o_+=[a+d*(k/l) for k in x]
        N.append((np.array(o_),p))
    base=float(G[:,1].min());low=[max(p[0]+p[1]*c[0]+p[2]*c[1] for c in v)<gl+1.3 for v,p in N];N=[(v,(base,0.,0.) if l else p) for (v,p),l in zip(N,low)]
    if all(low):return None
    hgt_=lambda p,c:p[0]+p[1]*c[0]+p[2]*c[1];xyz=lambda c,y:np.array((*(o+e*c[0]+f*c[1]),y))[[0,2,1]];W=[];R=[];K=[v.astype(np.float32) for v,_ in N];cen=P.mean(0)
    sgn=np.sign(area(P))
    def wall(w,out):
        w=np.array([a for a,b in zip(w,w[-1:]+w[:-1]) if np.abs(a-b).max()>.004])
        if len(w)<3:return
        n=np.zeros(3)
        for k in range(1,len(w)-1):n+=np.cross(w[k]-w[0],w[k+1]-w[0])
        if np.linalg.norm(n)<.02:return
        W.append(w[::-1] if n[[0,2]]@out>0 else w)
    side=lambda a,b:(e*(b-a)[1]-f*(b-a)[0])*1.      # right-hand side of a->b in the plan, world
    edges=[(a,b,[]) for a,b in zip(P,np.roll(P,-1,0))]
    for i,(v,p) in enumerate(N):
        if low[i]:continue
        R.append(np.array([xyz(c,hgt_(p,c)) for c in v]));ccw=area(v)>0
        for a,b in zip(v,np.roll(v,-1,0)):
            d=b-a;l=np.hypot(*d)
            if l<.01:continue
            m=(a+b)/2;n=np.array((d[1],-d[0]))/l*(1 if ccw else -1);x=m+n*.004;j=next((j for j,k in enumerate(K) if j!=i and cv2.pointPolygonTest(k,(float(x[0]),float(x[1])),False)>=0),None);out=e*n[0]+f*n[1]
            if j is None:
                E_=min(edges,key=lambda E:abs((m-E[0])@np.array((-(E[1]-E[0])[1],(E[1]-E[0])[0])))/max(1e-9,np.hypot(*(E[1]-E[0])))+(0 if -.01<(m-E[0])@(E[1]-E[0])/max(1e-9,((E[1]-E[0])**2).sum())<1.01 else 9));q=(E_[1]-E_[0])/max(1e-9,np.hypot(*(E_[1]-E_[0])));u0,u1=(a-E_[0])@q,(b-E_[0])@q;h0,h1=hgt_(p,a),hgt_(p,b)
                if u0>u1:u0,u1,h0,h1=u1,u0,h1,h0
                E_[2].append((u0,u1,h0,h1,out))
            else:
                q=N[j][1];ha,hb,ga,gb=hgt_(p,a),hgt_(p,b),hgt_(q,a),hgt_(q,b)
                if max(ha-ga,hb-gb)>.03:wall([xyz(a,min(ga,ha)),xyz(b,min(gb,hb)),xyz(b,hb),xyz(a,ha)],out)
    for a,b,L in edges:
        if not L:continue
        L.sort(key=lambda r:r[0]);q=(b-a)/np.hypot(*(b-a));t=[];[t.extend((xyz(a+q*u0,h0),xyz(a+q*u1,h1))) for u0,u1,h0,h1,_ in L];t=[c for k,c in enumerate(t) if k==0 or np.abs(c-t[k-1]).max()>.004];t=[c for k,c in enumerate(t) if not(0<k<len(t)-1 and np.linalg.norm(np.cross(c-t[k-1],t[k+1]-c))<1e-3*(1+np.linalg.norm(t[k+1]-t[k-1])) and (c-t[k-1])@(t[k+1]-c)>=0)]
        wall([xyz(a+q*L[0][0],base),xyz(a+q*L[-1][1],base)]+t[::-1],L[0][4])
    return W,[r for r in R if len(r)>2]
def bad(d):return float((np.abs(d)>1).sum()*PA)
def minus(p,q):
    """polygon p without polygon q (plan), as pieces"""
    out=[p];Q=q.astype(np.float32)
    for a,b in zip(q,np.roll(q,-1,0)):
        d=b-a;l=np.hypot(*d)
        if l<.05:continue
        n=np.array((-d[1],d[0]))/l;c=float(n@a);nxt=[]
        for r in out:
            t=np.linspace(0,1,max(3,int(l/.25)));m=a+d*t[:,None]
            if any(cv2.pointPolygonTest(r.astype(np.float32),(float(x),float(y)),True)>.03 for x,y in m):u,v=split(r,n,c);nxt+=u+v
            else:nxt.append(r)
        out=nxt
    def inner(r):
        m=np.zeros((160,160),np.uint8);x0=r.min(0);s=max(np.ptp(r,axis=0).max(),.1)/150;cv2.fillPoly(m,[np.round((r-x0)/s+4).astype(np.int32)],1);d=cv2.distanceTransform(m,cv2.DIST_L2,3);i,j=np.unravel_index(d.argmax(),d.shape);return x0+(np.array((j,i))-4)*s
    return [r for r in out if cv2.pointPolygonTest(Q,tuple(map(float,inner(r))),False)<0]
def house(b,S,force=False):
    """returns None or dict(W,R) and a line for the log"""
    X=np.concatenate(b['G'])[:,[0,2]];j0,i0=int((X[:,0].min()+HW)/PX)-3,int((HW-X[:,1].max())/PX)-3;w,h=int(np.ptp(X[:,0])/PX)+8,int(np.ptp(X[:,1])/PX)+8
    if min(i0,j0)<0 or i0+h>S.N or j0+w>S.N:return None
    sf=S.S[i0:i0+h,j0:j0+w].astype(float);tr=S.tree[i0:i0+h,j0:j0+w];ii,jj=np.mgrid[0:h,0:w];x=(jj+j0+.5)*PX-HW;z=HW-(ii+i0+.5)*PX;all_=fill([q[:,[0,2]] for q in b['G']],j0,i0,w,h);core=cv2.erode(all_,np.ones((5,5),np.uint8))>0;ok=core&~tr;gl=float(np.median(S.T[i0:i0+h,j0:j0+w][all_>0]));old=top_of(b['R'],j0,i0,w,h);d=(sf-old)[ok];d=d[~np.isnan(d)];m2=all_.sum()*PA
    if ok.sum()*PA<5 or ok.sum()<.4*core.sum() or not len(d):return None
    B0=bad(d);c0=rho(d).sum()*PA
    if not force and B0<max(4.,.07*m2):return None
    W,R=[],[];c1=0.;B1=0.;note=[];easy_=False
    done_=np.zeros((h,w),bool);seen_=[]
    for q in sorted(b['G'],key=lambda q:-abs(area(q[:,[0,2]]))):
        m=fill([q[:,[0,2]]],j0,i0,w,h)
        if ((m>0)&done_).sum()>.8*max(1,(m>0).sum()):continue                # a part that lies inside of another one
        piece=[q]
        for o_ in seen_:
            if (fill([o_],j0,i0,w,h)&m).sum()*PA>.3:piece=[np.c_[r[:,0],np.full(len(r),q[:,1].min()),r[:,1]] for k_ in piece for r in minus(k_[:,[0,2]],o_)]
        seen_.append(q[:,[0,2]]);done_|=m>0;u=(cv2.erode(m,np.ones((5,5),np.uint8))>0)&~tr
        if u.sum()<40:u=(cv2.erode(m,np.ones((3,3),np.uint8))>0)&~tr
        if u.sum()<25:                                                      # a corner of a few square metres: flat, as high as the surface there
            k=(m>0)&~tr if ((m>0)&~tr).sum()>5 else m>0;y=float(np.median(sf[k])) if k.any() else None
            if y is None:return None
            F=Fit();F.hips=[];F.parts=[(-99.,99.,[[-99.,99.,y,0.]])];note.append('0')
            for g_ in piece:
                k=solid(F,g_,np.array((1.,0.)),np.array((0.,1.)),q[:,[0,2]].mean(0),gl)
                if k:W+=k[0];R+=k[1]
            continue
        o=q[:,[0,2]].mean(0);E=np.roll(q[:,[0,2]],-1,0)-q[:,[0,2]];l=np.hypot(*E.T);a=np.arctan2(E[:,1],E[:,0])*4;a=math.atan2((l*np.sin(a)).sum(),(l*np.cos(a)).sum())/4;best=None;mm=m>0
        for k in(0,1):
            e=np.array((math.cos(a+k*math.pi/2),math.sin(a+k*math.pi/2)));f=np.array((-e[1],e[0]));pr=lambda M:((x[M]-o[0])*e[0]+(z[M]-o[1])*e[1],(x[M]-o[0])*f[0]+(z[M]-o[1])*f[1]);s,t=pr(u);r=fit(s,t,sf[u],*pr(mm),gl)
            if r and (best is None or r[0]<best[0]):best=(r[0],r[1],e,f,s,t,r[2])
        if best is None:return None
        c,F,e,f,s,t,ez=best;r=sf[u]-predict(F,s,t);r=r[~np.isnan(r)];c1+=(rho(r)*np.where((r>0)&ez,.35,1.)).sum()*PA;B1+=bad(r[r<0]) if ez else bad(r);easy_|=ez;K_=[solid(F,g_,e,f,o,gl) for g_ in piece]
        for k in K_:
            if k:W+=k[0];R+=k[1]
        note.append('+'.join(str(len(p[2])) for p in F.parts)+('h%d'%len(F.hips) if F.hips else ''))
    if not R:return None
    if easy_:c0=(rho(d)*np.where(d>0,.35,1.)).sum()*PA;B0=bad(d[d<0])+.01
    if not force and not(c1<.55*c0 and B1<.6*B0):return ('kept',B0,B1,c0,c1,note)
    return dict(W=W,R=R),B0,B1,c0,c1,note
def shift(b,S):
    """whole roof displaced against the measured surface, or None when trees hide it"""
    X=np.concatenate(b['G'])[:,[0,2]];j0,i0=int((X[:,0].min()+HW)/PX)-3,int((HW-X[:,1].max())/PX)-3;w,h=int(np.ptp(X[:,0])/PX)+8,int(np.ptp(X[:,1])/PX)+8
    if min(i0,j0)<0 or i0+h>S.N or j0+w>S.N:return None
    core=cv2.erode(fill([q[:,[0,2]] for q in b['G']],j0,i0,w,h),np.ones((5,5),np.uint8))>0;ok=core&~S.tree[i0:i0+h,j0:j0+w];d=(S.S[i0:i0+h,j0:j0+w]-top_of(b['R'],j0,i0,w,h))[ok];d=d[~np.isnan(d)]
    if len(d)<100 or ok.sum()<.45*core.sum():return None
    m=float(np.median(d));return m,float(np.median(np.abs(d-m)))
def canopy(b,R,S):
    """a crown over a low house is smooth enough to pass as a roof (0.10.0 had towers of 20 m): a roof may only rise where the photo shows no leaves"""
    up=max(float(q[:,1].max()) for q in R)-max(float(np.asarray(q)[:,1].max()) for q in b['R']);X=np.concatenate(b['G'])[:,[0,2]];j0,i0=int((X[:,0].min()+HW)/PX)-3,int((HW-X[:,1].max())/PX)-3;w,h=int(np.ptp(X[:,0])/PX)+8,int(np.ptp(X[:,1])/PX)+8
    m=cv2.erode(fill([q[:,[0,2]] for q in b['G']],j0,i0,w,h),np.ones((3,3),np.uint8))>0;v=float(S.veg[i0:i0+h,j0:j0+w][m].mean()) if m.any() else 1.
    return up>.8 and v>.25 or up>6 and v>.08
def custom(c):
    """places modelled by hand from pictures: their roofs do not come from the official model"""
    return HOME and any(cv2.pointPolygonTest(np.array(g['p'],np.float32),(float(c[0]),float(c[1])),False)>0 for g in json.load(open(DATA+'groups.json')) if g['n'] in('rewe','nordzeile','suedzeile','bahnhof'))
if __name__=='__main__':
    from ground import lod2_raw
    import survey;S=Surface();only=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='-' else None;out={};mv={};L=[];g=survey.decide()[0] if HOME else set();T=[]
    for b in lod2_raw():
        i=b['id'][-9:]
        if i in g or only and i not in only or custom(b['c']) or HOME and (i in survey.SCALE or i in survey.PHOTO):continue
        if HOME and i in survey.SHAPE:
            if i=='00000clmT':continue                      # chimney
            b.update(survey.rect(survey.SHAPE[i],min(p[:,1].min() for p in b['G'])));T.append((i,b,True));continue
        T.append((i,b,False))
    if HOME:
        from pack import ground
        for d in survey.NEW:
            if 'osm' not in d and not(only and d['id'] not in only):a=np.radians(d['a']);e=np.array((np.cos(a),np.sin(a)));f=np.array((-e[1],e[0]));l,w=d['s'];y0=float(min(ground(*(np.array(d['c'])+e*u*l/2+f*v*w/2)) for u in(-1,1) for v in(-1,1)));T.append((d['id'],dict(id=d['id'],c=np.array(d['c']),**survey.rect(d,y0)),True))
    TREES=[]
    for i,b,force in T:
        r=house(b,S,force)
        if r is not None:L.append((i,*np.round(b['c'],1).tolist(),*[round(v,1) for v in r[1:5]],r[5],r[0]!='kept'))
        if r is not None and r[0]!='kept' and canopy(b,r[0]['R'],S):TREES.append(i);r=None;continue
        if r is not None and r[0]!='kept':out[i]=dict(W=[np.round(p,3).tolist() for p in r[0]['W']],R=[np.round(p,3).tolist() for p in r[0]['R']],bad=[round(r[1],1),round(r[2],1)]);continue
        m=shift(b,S)
        if m and .3<abs(m[0])<3. and m[1]<.3:mv[i]=round(m[0],2)
        if force:print('  not measured, box kept:',i)
    # sheds: outline from the surface model, heights were taken above the ground in the middle
    from pack import ground
    shed={};E_=[(j,e) for j,e in enumerate(poi['extra']) if not(e.get('bad') or e['train'] or e.get('open'))]+([(10000+k,e) for k,e in enumerate(json.load(open(DATA+'osm_only.json')))] if os.path.exists(DATA+'osm_only.json') else []);n_=[0,0]
    for j,e in E_:
        p=np.array([(a,-c) for a,c in e['p']]);ar=e['area']
        if only or ar<8 or custom((e['c'][0],-e['c'][1])):continue
        g=min(ground(*q) for q in p);gx=float(np.mean([ground(*q) for q in p]));gab=e['ridge']-e['eave']>.55 and e['rect'] and e['fill']>.72;ev=gx+(max(1.9,e['eave']) if gab else max(1.9,e['h']))
        if gab:
            ax=math.radians(e['a']);X=np.array((math.cos(ax),-math.sin(ax)));V=np.array((X[1],-X[0]));c0=np.array((e['c'][0],-e['c'][1]));l,w=e['L']/2,e['W']/2;top=ev+max(.4,min(e['ridge']-e['eave'],w*1.1));f=lambda u,v,y:np.array((*(c0+X*u+V*v),y))[[0,2,1]];R=[np.array([f(-l,s*w,ev),f(l,s*w,ev),f(l,0,top),f(-l,0,top)]) for s in(1,-1)]
        else:R=[np.c_[p[:,0],np.full(len(p),ev+.04),p[:,1]]]
        b=dict(id='S%d'%j,c=np.array((e['c'][0],-e['c'][1])),G=[np.c_[p[:,0],np.full(len(p),g),p[:,1]]],R=R,W=[]);r=house(b,S) if ar>=20 else None
        if r is not None and r[0]!='kept' and canopy(b,r[0]['R'],S):TREES.append('S%d'%j);r=None;continue
        if r is not None and r[0]!='kept' and r[2]<.5*r[1] and min(float(q[:,1].min()) for q in r[0]['R'])>gx+1.5:shed[str(j)]=dict(W=[np.round(q,3).tolist() for q in r[0]['W']],R=[np.round(q,3).tolist() for q in r[0]['R']],bad=[round(r[1],1),round(r[2],1)]);n_[0]+=1;continue
        m=shift(b,S)
        if m and .25<abs(m[0])<2.5 and m[1]<.35 and ev+m[0]>gx+1.7:shed[str(j)]=dict(dy=round(m[0],2));n_[1]+=1
    print('crowns taken for roofs, official height kept:',len(TREES),TREES)
    print('sheds measured again',n_[0],'moved',n_[1],'of',len(E_))
    json.dump(dict(roof=out,shift=mv,shed=shed),open(DATA+'roof2026.json' if not only else '/tmp/roof2026.json','w'));json.dump(L,open(DATA+'roof2026_log.json' if not only else '/tmp/roof2026.log.json','w'));print('roofs measured again',len(out),'of',len(L),'that disagree; wrong area before',round(sum(r[3] for r in L)),'after',round(sum(r[4] if r[8] else r[3] for r in L)),'m2; whole roofs moved',len(mv),'median',round(float(np.median(list(mv.values()) or [0])),2))
