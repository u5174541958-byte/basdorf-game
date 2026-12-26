"""Buildings from the LGB LoD2 model: real outlines, heights and roof planes; chimneys and dormers from the 0.2 m surface model;
roof colour from the ortho photo. Window and door positions and wall colours are plausible assumptions unless a picture exists (see SPEC)."""
from pack import *
from ground import lod2,road_table,P as PX
from scipy.spatial import cKDTree
TRACKS=[rs(smooth(g,2),2.)[0] for g,w,k,n,i in roads(('rail',))]
from scipy import ndimage as nd
SUN=np.array((.4056,.7071,-.579));B=lod2();SOLAR=[np.array(f['q'],float) for f in json.load(open(DATA+'solar.json'))]
S_=np.load(RASTER+'s.npy',mmap_mode='r');V_=None
def raster_roofs():
    """highest LoD2 roof and owner per 0.3 m pixel, plus measured extra structures"""
    top=np.full((4096,4096),-99,np.float32);own=np.full((4096,4096),-1,np.int32)
    for i,b in enumerate(B):
        for p in b['R']:
            q=PX(p[:,[0,2]]);x0,y0=(q.min(0)>>4)-1;x1,y1=(q.max(0)>>4)+2;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,4096),min(y1,4096)
            if x1<=x0 or y1<=y0:continue
            m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[q-np.array([x0,y0])*16],1,8,4);n=np.zeros(3)
            for k in range(1,len(p)-1):n+=np.cross(p[k]-p[0],p[k+1]-p[0])
            if abs(n[1])<1e-6:continue
            X,Z=np.meshgrid((np.arange(x0,x1)+.5)*.3-E_,E_-(np.arange(y0,y1)+.5)*.3);h=np.clip(p[0][1]-(n[0]*(X-p[0][0])+n[2]*(Z-p[0][2]))/n[1],p[:,1].min(),p[:,1].max());t=top[y0:y1,x0:x1];k=(m>0)&(h>t);t[k]=h[k];own[y0:y1,x0:x1][k]=i
    for j,e in enumerate(poi['extra']):
        if e.get('bad'):continue
        p=np.array([(a,-c) for a,c in e['p']]);m=np.zeros((4096,4096),np.uint8) if j<0 else None;q=PX(p);x0,y0=(q.min(0)>>4)-1;x1,y1=(q.max(0)>>4)+2;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,4096),min(y1,4096)
        if x1<=x0 or y1<=y0:continue
        m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[q-np.array([x0,y0])*16],1,8,4);h=ground(*p.mean(0))+e['h'];t=top[y0:y1,x0:x1];k=(m>0)&(h>t);t[k]=h;own[y0:y1,x0:x1][k]=10000+j
    return top,own
TOP,OWN=raster_roofs()
SHEDS=json.load(open(DATA+'roof2026.json')).get('shed',{}) if os.path.exists(DATA+'roof2026.json') else {}
at=lambda a,x,z:a[int(np.clip((E_-z)/.3,0,4095)),int(np.clip((x+E_)/.3,0,4095))]
BASE=cv2.resize(cv2.cvtColor(cv2.imread(DATA+'roof.png'),cv2.COLOR_BGR2RGB),(4096,4096),interpolation=cv2.INTER_LINEAR)
RT=[t for t in road_table() if t['k'] in('secondary','residential','living_street')];RP=np.concatenate([rs(t['g'],3.)[0] for t in RT]);RK=cKDTree(RP)
WALLS=[((236,233,226),PLASTER,24),((233,222,194),PLASTER,16),((231,210,152),PLASTER,9),((212,197,172),PLASTER,12),((205,205,201),PLASTER,10),((176,168,154),PLASTER,12),((229,190,150),PLASTER,5),((162,124,101),BRICK,4),((186,132,92),CLINKER,2),((206,214,198),PLASTER,2),((222,176,122),PLASTER,3)]
def pick(r,T):
    t=r.random()*sum(w[-1] for w in T)
    for w in T:
        t-=w[-1]
        if t<=0:return w
    return T[-1]
def face(W,o,N,w,h,col,mat,cls=0,uv=None,off=0.,size=None):
    """upright rectangle centred at o (3-vector, centre) facing N"""
    N=nrm(N);T=nrm(np.cross(N,Y)) if abs(N[1])<.99 else np.array((1.,0,0));U=np.cross(T,N);U=U if U[1]>=0 else -U;c=np.asarray(o,float)+N*off;a,b,d,e=c-T*w/2-U*h/2,c+T*w/2-U*h/2,c+T*w/2+U*h/2,c-T*w/2+U*h/2
    if uv is None:
        s=size or SIZE.get(mat,1.);k=np.array([(q@T/s,q[1]/s) for q in(a,b,d,e)]);k-=np.floor(k.min(0));uv=k
    W.poly([a,e,d,b],[uv[0],uv[3],uv[2],uv[1]],col,mat,cls,N)
def opening(W,o,N,w,h,cell,off=.008):
    if h<.30 or w<.25:return
    """window or door in the wall plane; the shader sets it back into the wall"""
    face(W,o,N,w,h,(w/6*255,h/6*255,cell),WIN,2,[(0,0),(1,0),(1,1),(0,1)],off)
def sill(W,o,N,w,h,col=(186,184,178)):
    if h<.30 or w<.25:return
    T=np.cross(N,Y);W.box(np.asarray(o,float)-Y*(h/2+.025)+N*.05,math.atan2(-T[2],T[0]),(w+.12,.045,.15),col,MATT,1,'f')
def wallpoly(W,P,N,col,mat,cls=0,size=None):
    N=nrm(N);T=np.cross(N,Y);s=size or SIZE.get(mat,1.);P=np.asarray(P,float);uv=np.stack([P@T/s,P[:,1]/s],1);uv-=np.floor(uv.min(0))
    q=np.stack([P@T,P[:,1]],1)
    for t in earclip(q):
        k=outward(P[list(t)],N);i=list(t) if np.allclose(k[0],P[t[0]]) else list(t)[::-1];W.poly(P[i],uv[i],col,mat,cls,N)
def step(W,c,a,w,d,top,col):
    """block in front of a door, down into the ground on every side"""
    x,z=np.array((math.cos(a),0,-math.sin(a)))*w/2,np.array((math.sin(a),0,math.cos(a)))*d/2;lo=min(ground(*(c+x*i+z*j)[[0,2]]) for i in(-1,1) for j in(-1,1))-.12;lo=min(lo,top-.2);W.box(np.array((c[0],(top+lo)/2,c[2])),a,(w,top-lo,d),col,CONC,0,'u')
def frame2(P):
    n=np.zeros(3)
    for i in range(1,len(P)-1):n+=np.cross(P[i]-P[0],P[i+1]-P[0])
    n=nrm(n)
    if n[1]<0:P=P[::-1];n=-n
    e2=Y-n*n[1];e2=nrm(e2) if np.linalg.norm(e2)>.03 else None;return P,n,e2
def clean(P,eps=.03):
    o=[p for i,p in enumerate(P) if np.linalg.norm(p-P[i-1])>eps]
    return np.array(o)
class Roof:
    """one roof plane: overhang at free edges, fascia, soffit, gutter"""
    def __init__(s,P):
        s.P,s.n,e2=frame2(clean(P));s.slope=math.degrees(math.acos(min(1,s.n[1])))
        if e2 is None:d=s.P[1]-s.P[0];d[1]=0;e1=nrm(d);e2=np.cross(s.n,e1)
        else:e1=np.cross(e2,s.n)
        s.e1,s.e2=e1,e2;s.A=np.stack([(s.P-s.P[0])@e1,(s.P-s.P[0])@e2],1)
    def back(s,q):q=np.asarray(q,float);return s.P[0]+q[...,0:1]*s.e1+q[...,1:2]*s.e2
key=lambda p:tuple(np.round(p/.06).astype(int))
def near_keys(p):k=np.round(p/.06).astype(int);return[(k[0]+a,k[1]+b,k[2]+c) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1)]
def shared_edges(R):
    E=collections.defaultdict(list)
    for i,r in enumerate(R):
        for j in range(len(r.P)):E[frozenset((key(r.P[j]),key(r.P[(j+1)%len(r.P)])))].append((i,j))
    S={}
    for i,r in enumerate(R):
        for j in range(len(r.P)):
            a,b=r.P[j],r.P[(j+1)%len(r.P)];m=None
            for ka in near_keys(a):
                for kb in near_keys(b):
                    for q in E.get(frozenset((ka,kb)),()):
                        if q[0]!=i:m=q;break
                    if m:break
                if m:break
            S[i,j]=m
    for (i,j),m in S.items():
        if m:continue
        r=R[i];a,b=r.P[j],r.P[(j+1)%len(r.P)];L=np.linalg.norm(b-a)
        if L<.05:continue
        for k,q in enumerate(R):
            if k==i or m:continue
            for e in range(len(q.P)):
                c,d=q.P[e],q.P[(e+1)%len(q.P)];l=np.linalg.norm(d-c)
                if l<.05 or abs((b-a)@(d-c))/(L*l)<.995:continue
                t=(d-c)/l
                if all(-.05<(p-c)@t<l+.05 and np.linalg.norm(p-c-t*((p-c)@t))<.07 for p in(a*.75+b*.25,(a+b)/2,a*.25+b*.75)):m=(k,e);break
        S[i,j]=m
    return S
def downpipe(W,R,bi,p,e,t,o,L,done,gc):
    """from the gutter to the ground, or to the roof of the same house that lies below; one pipe at a corner; none where a higher part of the house stands"""
    for off in(.28,.7,1.2,1.8,2.5):
        if off>L*.5+.02:return
        w=p+t*off;top=e+t*off;fx,fz=w[0]+o[0]*.095,w[2]+o[2]*.095;y1=min(top[1]-.45,p[1]-.30);x,z=w[0]+o[0]*.16,w[2]+o[2]*.16
        if any(math.hypot(fx-a,fz-b)<1.6 for a,b in done):return
        h=[plane_y(q,x,z) for q in R if cv2.pointPolygonTest(q.P[:,[0,2]].astype(np.float32),(float(x),float(z)),True)>-.05]
        if any(v>y1-.1 for v in h):continue
        y0=max(h)+.03 if h else ground(w[0]+o[0]*.12,w[2]+o[2]*.12)-.1
        if y1-y0<.35 or at(TOP,fx+o[0]*.3,fz+o[2]*.3)>y1-1.2 and at(OWN,fx+o[0]*.3,fz+o[2]*.3)!=bi:continue
        W.tube((top[0]+o[0]*.05,top[1]-.12,top[2]+o[2]*.05),(fx,y1,fz),.045,.045,gc,GALV,6,1);W.tube((fx,y1,fz),(fx,y0,fz),.045,.045,gc,GALV,6,1);done.append((fx,fz));return
def roofs(W,b,bi,mat,style,ov,trim,pad):
    """draws all planes of a building; returns planes"""
    R=[Roof(p) for p in b['R'] if len(clean(p))>2];R=[r for r in R if r.n[1]>.05];S=shared_edges(R);om={TILE:20,FELT:21,SHEET:22,CORR:23,FLAT:24}[mat];tone=[];pipes_=[]
    for i,r in enumerate(R):
        k=len(r.P);d=[];kind=[]
        for j in range(k):
            a,c=r.P[j],r.P[(j+1)%k];L=math.hypot(a[0]-c[0],a[2]-c[2])
            if S[i,j] or L<.05:d.append(0.);kind.append('s');continue
            m2=(r.A[j]+r.A[(j+1)%k])/2;t=r.A[(j+1)%k]-r.A[j];o2=np.array((t[1],-t[0]))/(np.linalg.norm(t)+1e-9);o3=r.back(o2)-r.P[0];o3[1]=0;o3=nrm(o3);mid=(a+c)/2;q=mid+o3*.55
            hid=at(OWN,q[0],q[2])not in(-1,bi) and at(TOP,q[0],q[2])>mid[1]-.5
            flat=abs(a[1]-c[1])/L<.07;kd='e' if flat and (r.slope<4 or o2[1]<-.5) else 'h' if flat else 'v';dd={'e':ov,'h':min(ov,.15),'v':min(ov,.28)}[kd]/(max(.3,r.n[1]) if kd!='v' else 1.);dd=min(dd,.04) if kd=='e' and L<.8 and r.slope>30 else dd;d.append(.015 if hid else dd);kind.append('n' if hid else kd)      # the side of a shallow bay gets no eaves of its own
        r.kind,r.d=kind,d
    # eaves that meet in a corner run at one height: the steeper plane gets the shorter overhang
    tn=[math.sqrt(max(0.,1-r.n[1]**2))/r.n[1] for r in R];EV=[(i,j) for i,r in enumerate(R) for j in range(len(r.P)) if r.kind[j]=='e' and tn[i]>.05];up={e:e for e in EV}
    def root(e):
        while up[e]!=e:e=up[e]
        return e
    at_c=collections.defaultdict(list)
    for i,j in EV:
        for q in(j,(j+1)%len(R[i].P)):
            for k_ in near_keys(R[i].P[q]):
                for o_ in at_c.get(k_,()):
                    if o_[0]!=i:up[root((i,j))]=root(o_)
            at_c[key(R[i].P[q])].append((i,j))
    dr=collections.defaultdict(lambda:9e9)
    for i,j in EV:dr[root((i,j))]=min(dr[root((i,j))],R[i].d[j]*R[i].n[1]*tn[i])
    for i,j in EV:R[i].d[j]=max(.015,dr[root((i,j))]/tn[i]/R[i].n[1])
    for i,r in enumerate(R):
        k=len(r.P);d,kind=r.d,r.kind
        # offset polygon: intersect neighbouring shifted edges
        Q=[]
        for j in range(k):
            p0,p1,p2=r.A[j-1],r.A[j],r.A[(j+1)%k];t0,t1=p1-p0,p2-p1;t0,t1=t0/(np.linalg.norm(t0)+1e-9),t1/(np.linalg.norm(t1)+1e-9);n0,n1=np.array((t0[1],-t0[0])),np.array((t1[1],-t1[0]));c=t0[0]*t1[1]-t0[1]*t1[0]
            if abs(c)<.12:Q.append(p1+(n0*d[j-1] if d[j-1]>d[j] else n1*d[j]));continue
            a0=p1+n0*d[j-1];a1=p1+n1*d[j];u=((a1-a0)[0]*t1[1]-(a1-a0)[1]*t1[0])/c;v=a0+t0*u;v=v if np.linalg.norm(v-p1)<1.7 else p1+(n0*d[j-1]+n1*d[j]);Q.append(v)
        r.Q=np.array(Q);r.V=r.P+(r.back(r.Q)-r.back(r.A))
    # planes that meet in a corner share one moved corner, otherwise gaps open along their common edge
    C_=collections.defaultdict(list)
    for i,r in enumerate(R):
        for j in range(len(r.P)):C_[key(r.P[j])].append((i,j))
    done=set()
    for i,r in enumerate(R):
        for j in range(len(r.P)):
            if (i,j) in done:continue
            m=[(i,j)]+[q for k_ in near_keys(r.P[j]) for q in C_.get(k_,()) if q!=(i,j) and np.abs(R[q[0]].P[q[1]]-r.P[j]).max()<.05];done.update(m)
            if len({q[0] for q in m})<2:continue
            F=[];D=[]
            for a,b_ in m:
                q=R[a];k=len(q.P)
                for e in((b_-1)%k,b_):
                    t3=q.P[(e+1)%k]-q.P[e];l3=np.linalg.norm(t3)
                    if l3<.05:continue
                    if q.kind[e]=='s':
                        t3=(t3 if e!=b_ else -t3)/l3                      # away from the edge, over the corner
                        if not any(t3@u>.97 for u in D):D.append(t3)
                        continue
                    if q.d[e]<=.0:continue
                    t=t3[[0,2]];l=np.hypot(*t)
                    if l<.05:continue
                    o=np.array((t[1],-t[0]))/l;c=(q.P.mean(0)-q.P[e])[[0,2]];o=-o if o@c>0 else o;F.append((o,q.d[e]*q.n[1] if q.kind[e]!='v' else q.d[e]))
            if len(D)==1:
                u=[f_[1]/(D[0][[0,2]]@f_[0]) for f_ in F if D[0][[0,2]]@f_[0]>.15];mv=D[0]*min(min(u),1.4) if u else np.zeros(3)
                for a,b_ in m:q=R[a];p=r.P[j]+mv;q.V[b_]=p;q.Q[b_]=((p-q.P[0])@q.e1,(p-q.P[0])@q.e2)
                continue
            if len(D)>1:
                for a,b_ in m:q=R[a];q.V[b_]=r.P[j].copy();q.Q[b_]=((r.P[j]-q.P[0])@q.e1,(r.P[j]-q.P[0])@q.e2)
                continue
            if not F:mv=np.zeros(2)
            else:
                best=(0,0,0)
                for x in range(len(F)):
                    for y in range(x):
                        w=abs(F[x][0][0]*F[y][0][1]-F[x][0][1]*F[y][0][0])
                        if w>best[0]:best=(w,x,y)
                if best[0]<.22:mv=np.mean([f_[0] for f_ in F],0);mv=mv/max(np.hypot(*mv),1e-6)*max(f_[1] for f_ in F)
                else:mv=np.linalg.solve(np.array([F[best[1]][0],F[best[2]][0]]),np.array([F[best[1]][1],F[best[2]][1]]))
                l=np.hypot(*mv);mv=mv*min(1,1.2/l) if l>1.2 else mv
            ds=[float(-(R[a].n[0]*mv[0]+R[a].n[2]*mv[1])/R[a].n[1]) for a,_ in m]          # planes that only touch in a point keep their own height
            for (a,b_),y_ in zip(m,ds):q=R[a];p=r.P[j]+np.array((mv[0],y_,mv[1]));q.V[b_]=p;q.Q[b_]=((p-q.P[0])@q.e1,(p-q.P[0])@q.e2)
    for i,r in enumerate(R):
        k=len(r.P);cen=r.A.mean(0);d,kind,Q,V=r.d,r.kind,r.Q,r.V
        g=1.0;tone.append(g);uv=(Q-np.floor(Q.min(0)))/SIZE[mat]
        c=(min(255,128*g),)*3
        for t in earclip(Q):W.poly(V[list(t)],uv[list(t)],c,om,0,r.n)
        # edges
        for j in range(k):
            if kind[j] in 's':continue
            a,c_=V[j],V[(j+1)%k];L=np.linalg.norm(c_-a)
            if L<.12:continue
            t=(c_-a)/L;h=.19 if style!='flat' else .24;dn=Y*h;o=np.cross(t,Y);o=-o if (r.back(Q[j]+(Q[(j+1)%k]-Q[j])*.5)-r.back(cen))@o<0 else o;o=nrm(o*np.array((1,0,1)))
            W.poly(outward([a,c_,c_-dn,a-dn],o),[(0,0),(L,0),(L,h),(0,h)],trim,SEMI if style=='flat' else MATT,0,o)
            if d[j]>.012 and kind[j]!='n':      # soffit back to the wall
                pa,pc=r.P[j],r.P[(j+1)%k];sc=tuple(v*.92 for v in trim) if sum(trim)>300 else (150,128,104);W.poly(outward([a-dn,c_-dn,pc-dn,pa-dn],-Y),[(0,0)]*4,sc,MATT,0,-Y)
                for e,p_,q_,nb,ex in((a,pa,-t,kind[j-1],R[S[i,(j-1)%k][0]].d[S[i,(j-1)%k][1]-1] if S[i,(j-1)%k] else 1),(c_,pc,t,kind[(j+1)%k],0 if S[i,(j+1)%k] is None else 1)):
                    if nb=='n' or kind[j]=='v' and np.linalg.norm(e-p_)>.02 and nb=='s':W.poly(outward([e,e-dn,p_-dn,p_],q_),[(0,0)]*4,trim,MATT,1,nrm(q_))
            if kind[j]=='e' and style in('house','block') and L>1.5:
                gc=(158,162,164);p=a+o*.055-Y*.04;q=c_+o*.055-Y*.04;W.poly(outward([p+o*.055,q+o*.055,q+o*.055-Y*.09,p+o*.055-Y*.09],o),[(0,0)]*4,gc,GALV,1,o);W.poly(outward([p-o*.05-Y*.085,q-o*.05-Y*.085,q+o*.055-Y*.09,p+o*.055-Y*.09],-Y),[(0,0)]*4,(120,122,124),GALV,1,-Y);W.poly(outward([p-o*.055-Y*.012,q-o*.055-Y*.012,q+o*.055-Y*.012,p+o*.055-Y*.012],Y),[(0,0)]*4,(70,70,68),MATT,1,Y)
                for e_,n_ in((p,-t),(q,t)):W.poly(outward([e_-o*.05,e_+o*.055,e_+o*.055-Y*.09,e_-o*.05-Y*.085],n_),[(0,0)]*4,gc,GALV,1,nrm(n_*np.array((1,0,1))))
                for e,s in((a,1),(c_,-1)):      # downpipes near the ends
                    if L<5 and s<0:continue
                    downpipe(W,R,bi,r.P[j] if s>0 else r.P[(j+1)%k],e,t*s,o,L,pipes_,gc)
    # ridge and hip caps
    if mat in(TILE,FLAT):
        for (i,j),m in S.items():
            if not m or m[0]<i:continue
            r,q=R[i],R[m[0]];a,c=r.V[j],r.V[(j+1)%len(r.P)];s=nrm(r.n+q.n)
            if (r.P.mean(0)-(a+c)/2)@q.n>-.02 or np.linalg.norm(c-a)<.4:continue       # valley
            t=nrm(c-a);x=nrm(np.cross(t,s));col=tuple(np.clip(np.median([BASE[int(np.clip((E_-p[2])/.3,0,4095)),int(np.clip((p[0]+E_)/.3,0,4095))] for p in(a*.7+c*.3,a*.5+c*.5,a*.3+c*.7)],0)*.95,0,255));w=.13
            for sg,nn in((1,nrm(s+x*.7)),(-1,nrm(s-x*.7))):e=[a+s*.09,c+s*.09,c+x*sg*w-s*.02,a+x*sg*w-s*.02];W.poly(outward(e,nn),[(0,0)]*4,col,MATT,1,nn)
            for p_,n_ in((a,-t),(c,t)):W.poly(outward([p_+s*.09,p_+x*w-s*.02,p_-x*w-s*.02],n_),[(0,0)]*3,col,MATT,1,n_)
    return R
def plane_y(r,x,z):return r.P[0][1]-(r.n[0]*(x-r.P[0][0])+r.n[2]*(z-r.P[0][2]))/r.n[1]
def bumps(W,R,b,mat,wallc,trim,rnd,photo=False):
    """chimneys and dormers that stick out of the LoD2 planes in the measured surface"""
    global V_
    if V_ is None:D=np.load(RASTER+'d.npy',mmap_mode='r');V_=((D[...,3].astype(np.int16)-D[...,2])*100//(D[...,3].astype(np.int16)+D[...,2]+1)).astype(np.int8)
    foot=[q[:,[0,2]] for q in b['G']];st=[]
    if not foot or not R:return st
    a=np.concatenate(foot);x0,x1,z0,z1=a[:,0].min(),a[:,0].max(),a[:,1].min(),a[:,1].max();i0,i1,j0,j1=int((HW-z1)*5)-2,int((HW-z0)*5)+3,int((x0+HW)*5)-2,int((x1+HW)*5)+3
    if i0<0 or j0<0 or i1>HW*10 or j1>HW*10 or (i1-i0)*(j1-j0)>400000:return st
    X,Z=np.meshgrid((np.arange(j0,j1)+.5)*.2-HW,HW-(np.arange(i0,i1)+.5)*.2);m=np.zeros(X.shape,np.uint8)
    for p in foot:cv2.fillPoly(m,[np.round(np.stack([(p[:,0]+HW)*5-j0-.5,(HW-p[:,1])*5-i0-.5],1)*16).astype(np.int32)],1,8,4)
    m=cv2.erode(m,np.ones((5,5),np.uint8));pl=np.full(X.shape,-99.,np.float32);ow=np.full(X.shape,-1,np.int32)
    for k,r in enumerate(R):
        q=np.zeros(X.shape,np.uint8);cv2.fillPoly(q,[np.round(np.stack([(r.P[:,0]+HW)*5-j0-.5,(HW-r.P[:,2])*5-i0-.5],1)*16).astype(np.int32)],1,8,4);y=plane_y(r,X,Z);t=(q>0)&(y>pl);pl[t]=y[t];ow[t]=k
    s=np.array(S_[i0:i1,j0:j1])-H0;d=s-pl;d-=np.clip(np.median(d[(m>0)&(ow>=0)]) if ((m>0)&(ow>=0)).any() else 0,-.5,.5);ok=(m>0)&(ow>=0)&(V_[i0:i1,j0:j1]<10)&(d>.42)&(d<3.4);lb,n=nd.label(ok)
    sm=np.zeros(X.shape,np.uint8)                                     # raised solar panels are not dormers
    for q in SOLAR:
        if x0-3<q[0][0]<x1+3 and z0-3<q[0][1]<z1+3:cv2.fillPoly(sm,[np.round(np.stack([(q[:,0]+HW)*5-j0-.5,(HW-q[:,1])*5-i0-.5],1)*16).astype(np.int32)],1,8,4)
    for c in range(1,n+1):
        k=lb==c;ar=k.sum()*.04
        if ar<.12 or ar>26 or sm[k].mean()>.55:continue
        r=R[np.bincount(ow[k]).argmax()];hh=float(np.percentile(d[k],85));cx,cz=X[k].mean(),Z[k].mean()
        if ar<1.7:
            if hh<.5 or r.slope<12:continue
            w=float(np.clip(math.sqrt(ar)*.9,.42,.85));y=plane_y(r,cx,cz);top=y+max(.75,min(hh+.25,2.2));a_=math.atan2(-r.e1[2],r.e1[0]);col,mt=((158,92,72),BRICK) if rnd.random()<.6 else ((196,190,180),PLASTER);W.box((cx,(y-w*.9+top)/2,cz),a_,(w,top-y+w*.9,w*.8),col,mt,0,'u');W.box((cx,top+.03,cz),a_,(w+.10,.07,w*.8+.10),(120,118,114),CONC,0,'');W.box((cx,top+.10,cz),a_,(w*.5,.12,w*.4),(60,56,52),MATT,1,'u');st.append('chimney')
        elif r.slope>26 and hh>.55:
            up=nrm(r.e2*np.array((1,0,1)));u=(X[k]-cx)*r.e1[0]+(Z[k]-cz)*r.e1[2];v=(X[k]-cx)*up[0]+(Z[k]-cz)*up[2];w=float(np.ptp(np.percentile(u,[4,96])))+.2;dp=float(np.ptp(np.percentile(v,[4,96])))+.2
            if w<1.1 or w>9 or ar/(w*dp)<.5:continue
            if photo:                                                   # houses from the user's pictures keep the dormers they had
                f=np.array((cx,0,cz))+r.e1*float(np.mean(np.percentile(u,[4,96])))+up*float(np.percentile(v,3));y0=plane_y(r,f[0],f[2]);top=min(y0+max(1.25,min(float(np.percentile(d[k],92))+.55,2.1)),max(q.P[:,1].max() for q in R)-.12)
                if top-y0<1. or y0-ground(f[0],f[2])<2.2:continue
                fit=dormer_fits(R,r,f,up,w,y0,top)
                if fit is None:continue
                f,w,y0,top=fit;dormer(W,r,f,up,w,y0,top,wallc,trim,rnd,gable=w<2.4 and rnd.random()<.45);st.append('dormer');continue
            # the measured top: does it fall from the middle to both sides (gable) or only to the front, how high is it at the front wall
            um_=float(np.mean(np.percentile(u,[4,96])));vf=float(np.percentile(v,3));in_=np.abs(u-um_)<.44*w
            if in_.sum()<8:continue
            tn_=math.tan(math.radians(r.slope));q_=np.linalg.lstsq(np.c_[np.ones(in_.sum()),np.abs(u[in_]-um_),v[in_]],s[k][in_],rcond=None)[0];gb=bool(q_[1]<-.3);g_=.09 if gb else float(np.clip(q_[2],.02,max(.03,tn_-.3)))
            f=np.array((cx,0,cz))+r.e1*um_+up*vf;y0=plane_y(r,f[0],f[2]);hf=float(q_[0]+q_[2]*vf-(w/2*.75 if gb else -q_[1]*w*.22))-y0
            if hf<.62 and hh<1.1:W.st['low bumps, no dormers']+=1;continue
            top=min(y0+float(np.clip(hf,1.06,2.5)),max(q.P[:,1].max() for q in R)-.12)
            if top-y0<1. or y0-ground(f[0],f[2])<2.2:continue
            fit=dormer_fits(R,r,f,up,w,y0,top,g_)
            if fit is None and g_>.1:g_=.09;fit=dormer_fits(R,r,f,up,w,y0,top,g_)
            if fit is None and top-y0>1.3:fit=dormer_fits(R,r,f,up,w,y0,y0+1.25,g_)
            if fit is None:W.st['dormers dropped: no room on the roof']+=1;continue
            f,w,y0,top=fit;dormer(W,r,f,up,w,y0,top,wallc,trim,rnd,gable=gb,g=g_);st.append('dormer')
    return st
def dormer_fits(R,r,f,up,w,y0,top,g_=.09):
    """the front must stand on its own roof plane and the roof must end inside the house roof; tries a little higher, sideways or narrower first. Returns front, width, base, top or None"""
    T=r.e1;tn=math.tan(math.radians(r.slope));poly=lambda q:q.P[:,[0,2]].astype(np.float32).reshape(-1,1,2);own=poly(r);O_=[(q,poly(q)) for q in R];ridge=max(q.P[:,1].max() for q in R)-.12
    def roof(x,z):return max([plane_y(q,x,z) for q,p in O_ if cv2.pointPolygonTest(p,(float(x),float(z)),True)>-.05]+[-99.])
    C=sorted((du+abs(dl)*.8+(1-k)*3,du,dl,k) for du in(0.,.4,.8,1.2) for dl in(0.,.5,-.5,1.,-1.) for k in(1.,.85,.7,.55))
    for _,du,dl,k in C:
        hw=w*k/2;g=f+up*du+T*dl
        if hw*2<1.15 or any(cv2.pointPolygonTest(own,(float(p[0]),float(p[2])),True)<.10 for s in(-1,1) for p in(g+T*s*(hw+.12)-up*.10,g+T*s*(hw+.12)+up*.6)):continue
        y=plane_y(r,g[0],g[2]);t0=min(top+(y-y0),ridge)
        for t in(t0,(t0+y+1.05)/2,y+1.05):
            if t-y<1.04:continue
            dv=(t+.02-y)/(tn-g_)
            if all(roof(*(g+T*s*(hw+.10)+up*dv*d)[[0,2]])>t+g_*dv*d-.12-(1-d)*tn*dv for s in(-1,1) for d in(.7,1.)):return g,hw*2,y,t
    return None
def dormer(W,r,f,up,w,y0,top,col,trim,rnd,gable=False,cell=None,clad=None,g=.09):
    """dormer: front at f, r = main roof plane"""
    N=-up;T=r.e1;tn=math.tan(math.radians(r.slope));h=top-y0;c=clad or rnd.choice([(74,70,68),(92,74,60),(66,70,76),(214,208,196)]);L=lambda u,v,y:np.array((f[0],0,f[2]))+T*u+up*v+Y*y;hw=w/2;yy=y0-.12
    W.poly(outward([L(-hw,0,yy),L(hw,0,yy),L(hw,0,top),L(-hw,0,top)],N),[(0,0)]*4,c,FLAT if sum(c)<500 else PLASTER,0,N)
    dv=h/tn if gable else h/max(.12,tn-g);tb=top if gable else top+g*dv
    for s in(-1,1):W.poly(outward([L(s*hw,0,yy),L(s*hw,0,top),L(s*hw,dv,tb)],T*s),[(0,0),(0,h/2.4),(dv/2.4,(h+tb-top)/2.4)],c,FLAT if sum(c)<500 else PLASTER,0,T*s)
    wh=min(h-.45,1.25);m=1 if w<1.9 else 2 if w<3.6 else 3
    for k in range(m):opening(W,L((k-(m-1)/2)*w/m*.94,0,y0+.18+wh/2+.05),N,min(w/m-.22,1.35),wh,cell if cell is not None else 0,.012)
    om=(176,96,70) if gable else (112,114,116)
    if gable:
        rz=top+hw*.75;e=hw+.22
        W.poly(outward([L(-hw,0,top),L(hw,0,top),L(0,0,rz)],N),[(0,0)]*3,c,FLAT if sum(c)<500 else PLASTER,0,N)
        for s in(-1,1):
            lo,hi=L(s*e,-.25,top-.22*.75),L(0,-.25,rz);b0=lo+up*((top-.17-y0)/tn+.25);b1=hi+up*((rz-y0)/tn+.25);n=nrm(np.cross(hi-lo,up));n=n if n[1]>0 else -n;z_=SIZE[TILE];h_=float(np.linalg.norm(hi-lo))/z_;W.poly(outward([lo,hi,b1,b0],n),[(0,0),(0,h_),(float(np.linalg.norm(b1-hi))/z_,h_),(float(np.linalg.norm(b0-lo))/z_,0)],tone_at(r,f),TILE,0,n);W.poly(outward([lo,hi,hi-Y*.14,lo-Y*.14],N),[(0,0)]*4,trim,MATT,0,N);W.poly(outward([lo-Y*.12,hi-Y*.12,b1-Y*.12,b0-Y*.12],-n),[(0,0)]*4,tuple(v*.8 for v in trim),MATT,0,-n)
            W.poly(outward([lo,b0,b0-Y*.12,lo-Y*.12],T*s),[(0,0)]*4,trim,MATT,0,T*s)
    else:
        e=hw+.15;a,b=L(-e,-.25,top+.02),L(e,-.25,top+.02);dv2=(top+.02-y0+.0)/(tn-g) if tn>g+.05 else 3.;c1,d1=L(e,dv2,top+.02+g*dv2),L(-e,dv2,top+.02+g*dv2);n=nrm(np.cross(b-a,d1-a));n=n if n[1]>0 else -n;W.poly(outward([a,b,c1,d1],n),[(0,0),(w/4,0),(w/4,dv2/4),(0,dv2/4)],om,FELT,0,n);W.poly(outward([a-Y*.14,b-Y*.14,c1-Y*.14,d1-Y*.14],-n),[(0,0)]*4,tuple(v*.8 for v in trim),MATT,0,-n);W.poly(outward([a,b,b-Y*.16,a-Y*.16],N),[(0,0)]*4,trim,MATT,0,N)
        for s in(-1,1):p,q=L(s*e,-.25,top+.02),L(s*e,dv2,top+.02+g*dv2);W.poly(outward([p,q,q-Y*.14,p-Y*.14],T*s),[(0,0)]*4,trim,MATT,0,T*s)
def tone_at(r,f):
    c=np.array([BASE[int(np.clip((E_-f[2]-d*r.e2[2])/.3,0,4095)),int(np.clip((f[0]+E_+d*r.e2[0])/.3,0,4095))] for d in(1.5,2.5,3.5)]).mean(0);return tuple(np.clip(c*1.05,0,255))
KIND={'1010':'house','1000':'house','1120':'house','1310':'cabin','1313':'shed','1312':'cabin','2463':'garage','2723':'shed','2720':'shed','2724':'shed','9998':'shed','2721':'shed'}
NAME={'house':'Wohnhaus','garage':'Garage','shed':'Nebengebaeude','cabin':'Wochenendhaus','hall':'Gewerbebau','block':'Wohnblock'}
def open_gables(W,b,bi,R,wc,wm):
    """free roof edges of the official model that no wall reaches (left out where two parts of a house meet): closed down to what stands below"""
    S=shared_edges(R);WP=[]
    for p in b['W']:
        p=clean(np.asarray(p,float),.004)
        if len(p)<3:continue
        n=np.zeros(3)
        for i in range(1,len(p)-1):n+=np.cross(p[i]-p[0],p[i+1]-p[0])
        n[1]=0
        if np.linalg.norm(n)<1e-5:continue
        n=nrm(n);T=np.cross(n,Y);WP.append((n,T,p@T,p,p@n))
    def reach(q):
        """upper edge of the wall in whose plane this point lies"""
        o=-99.
        for n,T,u,p,d in WP:
            t=q@T
            if abs(q@n-d.mean())>.12 or t<u.min()-.03 or t>u.max()+.03:continue
            for i in range(len(p)):
                a,c=u[i],u[(i+1)%len(p)]
                if abs(c-a)>.02 and min(a,c)-.03<=t<=max(a,c)+.03:o=max(o,p[i][1]+(p[(i+1)%len(p)][1]-p[i][1])*np.clip((t-a)/(c-a),0,1))
        return o
    for i,r in enumerate(R):
        k=len(r.P);cen=r.P.mean(0);poly=r.P[:,[0,2]].astype(np.float32)
        for j in range(k):
            if S[i,j]:continue
            a,c=r.P[j],r.P[(j+1)%k];d=(c-a)[[0,2]];l=np.hypot(*d)
            if l<.15:continue
            d=d/l;o=np.array((d[1],-d[0]));m=(a+c)/2;o=-o if cv2.pointPolygonTest(poly,(float(m[0]+o[0]*.05),float(m[2]+o[1]*.05)),False)>0 else o;q=[a+(c-a)*t for t in(.12,.5,.88)];h=[reach(x) for x in q]
            if sum(y>x[1]-.15 for x,y in zip(q,h))>1:continue
            out=[at(TOP,x[0]+o[0]*.35,x[2]+o[1]*.35) for x in q]
            if sum(t>x[1]-.12 for x,t in zip(q,out))>1:continue                      # the roof goes on there or a higher part stands there
            y0=min(max(h_,ground(x[0]+o[0]*.3,x[2]+o[1]*.3)-.35,t-.6 if t>-90 else -99) if h_<x[1] else x[1] for x,h_,t in zip(q,h,out));y0=max(y0,ground(m[0],m[2])-.35)
            if m[1]-y0<.12:continue
            A,C=np.array((a[0],0,a[2])),np.array((c[0],0,c[2]));N=np.array((o[0],0,o[1]));P=[A+Y*min(y0,a[1]),C+Y*min(y0,c[1]),c.copy(),a.copy()];P=[p for e,p in enumerate(P) if np.linalg.norm(p-P[e-1])>.01]
            if len(P)<3:continue
            wallpoly(W,np.array(P),N,wc,wm);W.wseg(a[[0,2]],c[[0,2]],y0,a[1],c[1]);W.st['open gables closed']+=1;W.st['open gables m2']+=l*(m[1]-y0)
def open_walls(W,b,wc,wm):
    """official walls that end in the air although the walls on both sides go down to the ground: the model left the piece below out"""
    L=[];G_=[np.asarray(q)[:,[0,2]].astype(np.float32) for q in b['G']];ins=lambda x,z:any(cv2.pointPolygonTest(g,(float(x),float(z)),False)>=0 for g in G_)
    for p in b['W']:
        p=clean(np.asarray(p,float),.004)
        if len(p)<3:continue
        n=np.zeros(3)
        for i in range(1,len(p)-1):n+=np.cross(p[i]-p[0],p[i+1]-p[0])
        n[1]=0
        if np.linalg.norm(n)>1e-5:L.append((nrm(n),p))
    def foot(q):
        """lowest point of a wall edge that stands below this corner"""
        o=99.
        for _,p in L:
            for i in range(len(p)):
                a,c=p[i],p[(i+1)%len(p)]
                if np.hypot(a[0]-c[0],a[2]-c[2])<.05 and min(np.hypot(a[0]-q[0],a[2]-q[2]),np.hypot(c[0]-q[0],c[2]-q[2]))<.06 and max(a[1],c[1])>q[1]-.15:o=min(o,a[1],c[1])
        return o
    for n,p in L:
        T=np.cross(n,Y);u=p@T;q=np.stack([u,p[:,1]],1).astype(np.float32)
        for i in range(len(p)):
            a,c=p[i],p[(i+1)%len(p)];m=(a+c)/2
            if abs(u[i]-u[(i+1)%len(p)])<.15 or cv2.pointPolygonTest(q,(float(m@T),float(m[1]+.05)),False)<0 or cv2.pointPolygonTest(q,(float(m@T),float(m[1]-.05)),False)>=0:continue
            sd=[ins(m[0]+n[0]*e,m[2]+n[2]*e) for e in(.15,-.15)]
            if sd[0]==sd[1]:continue
            N=-n if sd[0] else n;g=ground(m[0]+N[0]*.3,m[2]+N[2]*.3)
            if m[1]<g+.5 or max(foot(a),foot(c))>min(a[1],c[1])-.4 or at(TOP,m[0]+N[0]*.35,m[2]+N[2]*.35)>m[1]-.15:continue
            if any(abs((m-r[0])@k)<.06 and abs(k@n)>.99 and cv2.pointPolygonTest(np.stack([r@T,r[:,1]],1).astype(np.float32),(float(m@T),float(m[1]-.3)),False)>=0 for k,r in L):continue
            y0=max(min(foot(a),foot(c)),g-.35);A,C=np.array((a[0],0,a[2])),np.array((c[0],0,c[2]));wallpoly(W,np.array([A+Y*y0,C+Y*y0,c.copy(),a.copy()]),N,wc,wm);W.wseg(a[[0,2]],c[[0,2]],y0,a[1],c[1]);W.st['open walls closed']+=1;W.st['open walls m2']+=abs(u[i]-u[(i+1)%len(p)])*(m[1]-y0)
def plinths(W,L_,col,mt,bi,d=.038):
    """base course 38 mm in front of the walls (less than 2 cm would count as one plane). It runs round the corners, meets the next one where a wall goes straight on, and is closed at the side where the next one is lower"""
    S=SIZE.get(mt,2.4)
    for k,(a,b,n,T,y1,y0,L) in enumerate(L_):
        E_=[]
        for e,s in((a,-1),(b,1)):
            nb=[q for m,q in enumerate(L_) if m!=k and min(np.hypot(*(q[0]-e)[[0,2]]),np.hypot(*(q[1]-e)[[0,2]]))<.06];on=any(q[2]@n>.97 for q in nb) or at(OWN,*(e+T*s*.3-n*.3)[[0,2]])not in(-1,bi);E_.append((e+T*s*(0 if on else d),s*(1 if on else 2),max([q[4] for q in nb if q[2]@n>.2 or abs(q[2]@n)<.2] or [-99.])))
        (a_,_,_),(b_,_,_)=E_;o=n*d;h=(y1-y0)/S;W.poly(outward([a_+o+Y*y0,b_+o+Y*y0,b_+o+Y*y1,a_+o+Y*y1],n),[(0,0),(L/S,0),(L/S,h),(0,h)],col,mt,0,n);W.poly(outward([a_+Y*y1,b_+Y*y1,b_+o+Y*y1,a_+o+Y*y1],Y),[(0,0)]*4,col,MATT,1,Y)
        for e,s,t in E_:
            q0=max(y0,t)
            if y1-q0<.02:continue
            W.poly(outward([e+Y*q0,e+o+Y*q0,e+o+Y*y1,e+Y*y1],T*s),[(0,0)]*4,col,mt,0,T*np.sign(s))
            if abs(s)>1:c=e-T*np.sign(s)*d;W.poly(outward([e+Y*q0,c+Y*q0,c+Y*y1,e+Y*y1],-n),[(0,0)]*4,col,mt,0,-n)      # the piece that stands past the corner
def porches(W,L,wc,wm):
    """open ground under an upper storey. Neighbouring walls make one space; its depth is not in the data: 1.4 m, 2.6 m under long walls, or the notch of a house corner"""
    U=set();CH=[]
    for s in range(len(L)):
        if s in U:continue
        c=[s];U.add(s);go=True
        while go:
            go=False
            for t in range(len(L)):
                if t in U:continue
                if np.hypot(*(L[c[-1]][1]-L[t][0]))<.1:c.append(t);U.add(t);go=True
                elif np.hypot(*(L[c[0]][0]-L[t][1]))<.1:c.insert(0,t);U.add(t);go=True
        CH.append([L[k] for k in c])
    for c in CH:
        W.st['passages']+=1;lo=min(x[3] for x in c);g_=min(x[4] for x in c);v3=lambda q,y:np.array((q[0],y,q[1]))
        if len(c)==1:                                                      # one wall: gate or door in the recess, posts under a wide one
            a2,b2,n,_,_,g1,l,pt,u0,um,T=c[0];dp=2.6 if l>3.5 else 1.4;a_,b_=v3(a2,0),v3(b2,0)
            W.poly(outward([a_+Y*lo,b_+Y*lo,b_-n*dp+Y*lo,a_-n*dp+Y*lo],-Y),[(0,0),(l/2.4,0),(l/2.4,dp/2.4),(0,dp/2.4)],wc,PLASTER,0,-Y)
            wallpoly(W,np.array([a_-n*dp+Y*g_,b_-n*dp+Y*g_,b_-n*dp+Y*lo,a_-n*dp+Y*lo]),n,wc,wm)
            for e_,s_ in((a_,1),(b_,-1)):wallpoly(W,np.array([e_+Y*g_,e_-n*dp+Y*g_,e_-n*dp+Y*lo,e_+Y*lo]),nrm(b_-a_)*s_,wc,wm);W.wseg((e_)[[0,2]],(e_-n*dp)[[0,2]],g_,lo,lo)
            W.wseg((a_-n*dp)[[0,2]],(b_-n*dp)[[0,2]],g_,lo,lo)
            if l>3.5:
                k_=max(1,int(round(l/3.7)))
                for q in range(k_+1):W.box(pt(u0+.2+(l-.4)*q/k_)-n*.2+Y*((g_+lo)/2),math.atan2(-T[2],T[0]),(.38,lo-g_,.38),wc,wm,0,'tu')
                for q in range(k_):opening(W,pt(u0+l*(q+.5)/k_)-n*dp+Y*(g1+.2+min(2.5,lo-g1-.6)/2),n,2.3,min(2.5,lo-g1-.6),24)
            elif l>1.5 and lo-g1>2.2:opening(W,pt(um)-n*dp+Y*(g1+1.05),n,.95,2.05,43)
            continue
        p=[c[0][0]]+[x[1] for x in c];N=[x[2][[0,2]] for x in c]
        if len(c)==2 and max(x[6] for x in c)<4.5 and abs(N[0]@N[1])<.5:q=[p[0],p[0]+p[2]-p[1],p[2]];NB=[N[1],N[0]]      # corner of the house: the notch
        else:
            dp=2.6 if max(x[6] for x in c)>3.5 else 1.4;q=[p[0]-N[0]*dp];NB=N
            for i in range(1,len(c)):
                a0,a1=p[i]-N[i-1]*dp,p[i]-N[i]*dp;t0,t1=nrm(p[i]-p[i-1]),nrm(p[i+1]-p[i]);k=t0[0]*t1[1]-t0[1]*t1[0];q.append(a0 if abs(k)<.1 else a0+t0*(((a1-a0)[0]*t1[1]-(a1-a0)[1]*t1[0])/k))
            q.append(p[-1]-N[-1]*dp)
        R=[v3(x,lo) for x in p]+[v3(x,lo) for x in q[::-1] if min(np.hypot(*(x-y)) for y in(p[0],p[-1]))>.02];A=np.array([[x[0],x[2]] for x in R])
        for t in earclip(A):W.poly(outward([R[i] for i in t],-Y),[tuple(A[i]/2.4) for i in t],wc,PLASTER,0,-Y)
        for a_,b_,n_ in zip(q,q[1:],NB):
            if np.hypot(*(b_-a_))>.05:wallpoly(W,np.array([v3(a_,g_),v3(b_,g_),v3(b_,lo),v3(a_,lo)]),v3(n_,0),wc,wm);W.wseg(a_,b_,g_,lo,lo)
        for e_,q_,d_ in((p[0],q[0],p[1]-p[0]),(p[-1],q[-1],p[-2]-p[-1])):
            if np.hypot(*(q_-e_))>.05:wallpoly(W,np.array([v3(e_,g_),v3(q_,g_),v3(q_,lo),v3(e_,lo)]),nrm(v3(d_,0)),wc,wm);W.wseg(e_,q_,g_,lo,lo)
def building(W,bi,b,spec=None,skip=()):
    """spec: dict(wall=(rgb,mat), trim, plinth, win cells, floors, no=set of generic parts)"""
    sp=spec or {};c=b['c'];r=random.Random(int(abs(c[0])*131+abs(c[1])*17));foot=[clean(np.c_[q[:,0],q[:,1],q[:,2]])[:,[0,2]] for q in b['G']];area=sum(abs(cv2.contourArea(f.astype(np.float32))) for f in foot);ally=np.concatenate(b['R'] or b['W'])[:,1];pad=min(ground(*p) for f in foot for p in f) if foot else 0.;pm=float(np.median([ground(*p) for f in foot for p in f])) if foot else 0.;top=ally.max();kd=KIND.get(b['fn'],'hall');eave=np.percentile(np.concatenate([p[:,1] for p in b['R']]),12) if b['R'] else top
    if kd=='house' and (area>420 and eave-pm>8 or eave-pm>10.5):kd='block'
    if kd=='house' and area<26:kd='shed'
    if kd=='shed' and area>120:kd='hall'
    BL=min(float(q[:,1].min()) for q in b['G']) if b['G'] else -99.;kd=sp.get('kind',kd);W.begin(sp.get('name') or f"{NAME[kd]} {b['id'][-9:]}",'building','LGB bDOM und TrueDOP20 2026' if 'BDOM' in b['id'] else 'LGB LoD2 '+b['id'],bool(sp.get('ok')),9999,60)
    if kd in('house','cabin','block'):wc,wm,_=pick(r,WALLS)
    elif kd=='garage':wc,wm=r.choice([((224,220,210),PLASTER),((196,192,184),PLASTER),((206,196,172),PLASTER)])
    elif kd=='shed':wc,wm=r.choice([((122,92,66),PLANK),((150,118,86),PLANK),((104,92,80),PLANK),((206,200,188),PLASTER),((170,160,146),PLASTER),((92,72,56),PLANK)])
    else:wc,wm=r.choice([((214,214,210),SHEET),((222,218,208),PLASTER),((196,190,178),PLASTER),((186,190,194),SHEET)])
    wc=tuple(v*.93 for v in wc);wc,wm=sp.get('wall',(wc,wm));trim=sp.get('trim') or (r.choice([(232,230,224),(84,60,44),(70,52,40),(112,82,58),(226,222,212)]) if kd in('house','cabin') else (150,152,152) if kd in('hall','block') else (96,80,66));pl=sp.get('plinth') or r.choice([(132,128,122),(150,146,138),(112,108,104),(142,120,104)])
    sl=[math.degrees(math.acos(min(1,Roof(p).n[1]))) for p in b['R'] if len(clean(p))>2];ms=max(sl or [0]);rm=sp.get('roof') or (TILE if ms>21 and kd in('house','block','cabin','garage','hall') else CORR if ms>5 and kd in('shed','cabin','garage') else SHEET if kd=='hall' and ms<14 and area>300 else FELT);style=sp.get('style') or ('flat' if ms<4 else 'house' if kd in('house','cabin','block') else 'small');ov=sp.get('over',.48 if kd in('house','cabin') and ms>12 else .55 if kd=='block' and ms>3 else .12 if ms<4 else .20)
    if 'roof' not in skip:R=roofs(W,b,bi,rm,style,ov,trim,pad)
    else:R=[Roof(p) for p in b['R']]
    bp=bumps(W,R,b,rm,wc,trim,r,bool(sp.get('ok'))) if kd in('house','block','cabin') and 'bumps' not in skip else []
    W.st['chimneys']+=bp.count('chimney');W.st['dormers']+=bp.count('dormer')
    # walls
    F=[f.astype(np.float32) for f in foot];ins=lambda x,z:any(cv2.pointPolygonTest(f,(float(x),float(z)),False)>=0 for f in F);faces=[];win=sp.get('win') or ([0,1,4] if r.random()<.62 else [3,1,4] if r.random()<.35 else [6,15,4] if r.random()<.3 else [9,10,4] if r.random()<.3 else [7,1,4])
    PAS=[];PLN=[]
    for P in b['W']:
        P=clean(P,.004)
        if len(P)<3:continue
        n=np.zeros(3)
        for i in range(1,len(P)-1):n+=np.cross(P[i]-P[0],P[i+1]-P[0])
        n[1]=0
        if np.linalg.norm(n)<1e-5:continue
        n=-nrm(n);m=P.mean(0);T=np.cross(n,Y);u=P@T;um=(u.min()+u.max())/2;mid=m+T*(um-m@T)      # the official polygons run clockwise in this frame: outside is -n
        if ins(mid[0]+n[0]*.12,mid[2]+n[2]*.12) and not ins(mid[0]-n[0]*.12,mid[2]-n[2]*.12):n=-n;T=-T;u=P@T;um=(u.min()+u.max())/2;mid=m+T*(um-m@T)
        L=np.ptp(u);lo=P[:,1].min();hi=P[:,1].max()
        if L<.006:continue
        o0=np.array((mid[0],0,mid[2]));pt=lambda t,o0=o0,T=T,um=um:o0+T*(t-um);ts=np.linspace(u.min()+.15,u.max()-.15,max(2,int(L/.6)+1)) if L>.4 else np.array([um]);blk=[]
        for t in ts:
            q=pt(t)+n*.45;w=at(OWN,q[0],q[2]);blk.append(at(TOP,q[0],q[2]) if w!=-1 and w!=bi else -99)
        blk=np.array(blk);prof=lambda t:max([-99]+[P[i][1]+(P[(i+1)%len(P)][1]-P[i][1])*np.clip((t-u[i])/(u[(i+1)%len(P)]-u[i]),0,1) for i in range(len(P)) if abs(u[(i+1)%len(P)]-u[i])>.02 and min(u[i],u[(i+1)%len(P)])-.01<=t<=max(u[i],u[(i+1)%len(P)])+.01])
        tops=np.array([prof(t) for t in ts])
        for u0_,u1_ in zip(*(lambda k:(k[:-1],k[1:]))(sorted({round(float(v),3) for v in u}))):      # solid up to the true upper edge, gables with their slope
            if u1_-u0_>.02:W.wseg(pt(u0_)[[0,2]],pt(u1_)[[0,2]],min(lo,ground(*pt((u0_+u1_)/2)[[0,2]])-.5) if lo<ground(*(pt((u0_+u1_)/2)+n*.25)[[0,2]])+1.2 or lo<BL+.35 else lo,prof(u0_+.004),prof(u1_-.004))
        if (blk>=tops-.25).all():                                          # against a neighbour: drawn plain, what nobody can see is taken out at the end
            W.st['party walls']+=1;Q=P.copy()
            if lo<BL+.35:Q[P[:,1]<lo+.05,1]=min(lo,min(ground(*(pt(t)+n*.25)[[0,2]]) for t in ts)-.35)
            if 'walls' not in skip:wallpoly(W,Q,n,wc,wm)
            continue
        gy=[ground(*(pt(t)+n*.25)[[0,2]]) for t in ts];g0,g1=min(gy),max(gy);Q=P.copy()
        # a gable triangle whose tip hangs close to the ground is no base: the wall below it is a piece of its own
        isbase=lo<BL+.35 or lo<g1+1.2 and np.ptp(u[P[:,1]<lo+.05])>.3 and not any(P2[:,1].min()<lo-.3 and P2[:,1].max()>lo-.35 and np.abs((P2-mid)@n).max()<.12 and (P2@T).min()-.05<um<(P2@T).max()+.05 for P2 in b['W'])
        if isbase:Q[P[:,1]<lo+.05,1]=min(lo,g0-.35)
        if 'walls' not in skip:
            wallpoly(W,Q,n,wc,wm)
            if isbase and kd!='shed' and 'plinth' not in skip and L>.5:
                PLN.append((pt(u.min()),pt(u.max()),n,T,g1+(.42 if kd!='hall' else .25),g0-.35,L))
        if not isbase and lo>g1+1.6 and hi-lo>1.2 and L>.9 and at(OWN,*(mid+n*.5)[[0,2]])==-1 and not any(P2[:,1].min()<lo-.5 and P2[:,1].max()>=lo-.35 and np.abs((P2-mid)@n).max()<.35 and (P2@T).min()-.3<um<(P2@T).max()+.3 for P2 in b['W']):
            PAS.append((pt(u.min())[[0,2]],pt(u.max())[[0,2]],n,lo,g0-.35,g1,L,pt,u.min(),um,T))
        rd=RK.query((mid+n*4)[[0,2]])[0];faces.append(dict(o=o0,T=T,n=n,L=L,u0=u.min(),um=um,pt=pt,ts=ts,blk=blk,tops=tops,g=g1,base=isbase,lo=lo,rd=rd,wt=float(min(tops[0],tops[-1])),hi=hi))
    plinths(W,PLN,pl,sp.get('plm',PLASTER),bi)
    porches(W,PAS,wc,wm)
    if kd in('house','block','cabin') and foot:
        Wq=[clean(P) for P in b['W']];Wq=[P for P in Wq if len(P)>2];ins_=lambda x:any(cv2.pointPolygonTest(f_,(float(x[0]),float(x[1])),False)>=0 for f_ in F)
        for q in foot:
            for a_,c_ in zip(q,np.roll(q,-1,0)):
                l_=np.hypot(*(c_-a_))
                if l_<.8:continue
                d_=(c_-a_)/l_;n_=np.array((-d_[1],d_[0]));m_=(a_+c_)/2;i0,i1=ins_(m_+n_*.35),ins_(m_-n_*.35)
                if i0==i1:continue
                n_=n_ if i1 else -n_
                if any(np.abs((P[:,[0,2]]-a_)@n_).max()<.14 and ((P[:,[0,2]]-a_)@d_).min()<l_*.75 and ((P[:,[0,2]]-a_)@d_).max()>l_*.25 for P in Wq) or at(OWN,*(m_+n_*.5))not in(-1,bi):continue
                h_=[at(TOP,*(a_+d_*l_*t_-n_*.4)) for t_ in(.1,.5,.9)];
                if min(h_)<pad+2.:continue
                N_=np.array((n_[0],0,n_[1]));A_,C_1=np.array((a_[0],0,a_[1])),np.array((c_[0],0,c_[1]));M_=(A_+C_1)/2;wallpoly(W,np.array([A_+Y*(pad-.35),C_1+Y*(pad-.35),C_1+Y*(h_[2]-.06),M_+Y*(h_[1]-.06),A_+Y*(h_[0]-.06)]),N_,wc,wm);W.wseg(a_,c_,pad-.5,h_[0],h_[2]);W.st['missing walls closed']+=1
    if 'walls' not in skip:open_gables(W,b,bi,R,wc,wm);open_walls(W,b,wc,wm)
    if foot:
        for f in foot:W.foot(f,min(ground(*p) for p in f)-.5,max(eave,pad+2.))
    if 'windows' in skip:return faces,R,pad
    if sp.get('walls'):sp['walls'](W,faces,b,R,pad)                       # openings seen on a picture; walls marked 'known' get no assumed ones
    auto=[f for f in faces if not f.get('known')]
    F_=[f for f in faces if f['base'] and f['L']>2.2 and (f['blk']<f['g']+.6).mean()>.7];street=min(F_,key=lambda f:f['rd']+(0 if f['L']>4 else 6)) if F_ else None
    # one floor level for the whole house: on a slope the lower walls get their windows in the same rows, whole storeys below the front door
    if street and kd in('house','block','cabin'):
        for f in faces:
            d=street['g']-f['g']
            if f is street or not f['base'] or abs(d)<.45:continue
            f['g']=street['g']-2.75*(math.floor((d+.35)/2.75) if d>0 else -math.ceil((-d-.35)/2.75))
    low=lambda f,t:f['g']-ground(*(f['pt'](t)+f['n']*.6)[[0,2]])            # how far the floor lies above the ground outside
    free=lambda f,t,y,w:all(f['blk'][k]<y for k in np.flatnonzero(np.abs(f['ts']-t)<w/2+.35)) and min(f['tops'][k] for k in np.flatnonzero(np.abs(f['ts']-t)<=max(w/2+.1,.35)) if 1) if len(np.flatnonzero(np.abs(f['ts']-t)<=max(w/2+.1,.35))) else False
    def put(f,t,y,w,h,cell,sl=True):
        """window with sill if the wall is free there; y = centre"""
        k=np.flatnonzero(np.abs(f['ts']-t)<w/2+.30)
        if t-w/2<f['u0']+.25 or t+w/2>f['u0']+f['L']-.25 or not f['base'] and y-h/2<f['lo']+.08 or any(f['blk'][k]>y-h/2-.15) or prof_ok(f,t,w)<y+h/2+.12:return False
        o=f['pt'](t)+Y*y;opening(W,o,f['n'],w,h,cell)
        if sl:sill(W,o,f['n'],w,h)
        return True
    def prof_ok(f,t,w):return min(np.interp(q,f['ts'],f['tops']) for q in(t-w/2,t,t+w/2))
    F_=[f for f in F_ if not f.get('known')]
    for f in auto:                                                        # a track that enters a shed needs a gate
        if not f['base'] or f['L']<4.5:continue
        a_=f['pt'](f['u0'])[[0,2]];d_=f['T'][[0,2]]*f['L'];n_=f['n'][[0,2]]
        for q in TRACKS:
            v=q[:-1];w=np.diff(q,axis=0);k=d_[0]*w[:,1]-d_[1]*w[:,0];ok=np.abs(k)>1e-6;k=np.where(ok,k,1);s_=((v-a_)[:,0]*w[:,1]-(v-a_)[:,1]*w[:,0])/k;u_=((v-a_)[:,0]*d_[1]-(v-a_)[:,1]*d_[0])/k
            for i in np.flatnonzero(ok&(s_>=0)&(s_<=1)&(u_>=0)&(u_<=1)):
                if abs(w[i]@n_)<.55*np.hypot(*w[i]):continue
                t=f['u0']+float(np.clip(s_[i]*f['L'],2.15,f['L']-2.15));h=min(4.9,prof_ok(f,t,3.9)-f['g']-.35)
                if h<3.2 or (np.abs(f['ts']-t)<2.3).any() and f['blk'][np.abs(f['ts']-t)<2.3].max()>900:continue
                opening(W,f['pt'](t)+Y*(f['g']+.02+h/2),f['n'],3.9,h,48);f['blk'][np.abs(f['ts']-t)<2.35]=999.;W.st['track gates']+=1
    if kd in('house','block','cabin'):
        door=r.choice([40,41,42,43,52,53,54]) if kd!='block' else 49;placed=any(f.get('door') for f in faces);door=sp.get('door',door)
        for f in auto:
            H=f['wt']-f['g']
            if f['L']<1.6 or H<2.05:continue
            if not f['base']:base=f['lo']+.1
            else:base=f['g']+.38
            n=max(1,int(round((f['wt']-base-.1)/2.8)));n=min(n,7);fh=min(3.1,(f['wt']-base)/n);side=f is street;p=(3.0 if kd=='block' else r.uniform(2.5,3.3))*(1. if side or f['L']>9 else 1.25);m=max(1,int((f['L']-.9)/p)) if f['L']>2.4 else 1;cols=[f['u0']+f['L']*(i+.5)/m for i in range(m)];big=r.uniform(1.15,1.5);ww=min(big,f['L']-.8);wh=min(1.35,fh-1.15);tp=[r.random() for _ in cols];dc=min(range(m),key=lambda i:abs(i-(m-1)/2+r.uniform(-1,1))+9*max(0.,low(f,cols[i])-.35)) if side else -1
            for fl in range(n):
                y=base+fl*fh+.88+wh/2
                for i,t in enumerate(cols):
                    if fl==0 and i==dc and not placed and kd!='block' and H>2.3:
                        dh=min(2.12,f['wt']-f['g']-.45);o=f['pt'](t)+Y*(f['g']+.16+dh/2);k=np.flatnonzero(np.abs(f['ts']-t)<.8)
                        if all(f['blk'][k]<f['g']+.5):
                            opening(W,o,f['n'],1.05 if door!=53 else 1.45,dh,door);a_=math.atan2(-f['T'][2],f['T'][0]);step(W,f['pt'](t)+f['n']*.55,a_,1.7,1.1,f['g']+.16,(150,146,138));placed=True;W.st['doors']+=1
                            if r.random()<.6 and fh>2.5 or n>1:W.box(f['pt'](t)+f['n']*.48+Y*(f['g']+.16+dh+.28),a_,(1.9,.09,.95),r.choice([(92,64,44),(196,196,192),(70,74,78)]),SEMI,0);[W.box(f['pt'](t+s*.8)+f['n']*.40+Y*(f['g']+dh+.18),a_,(.05,.07,.78),(80,70,60),MATT,1) for s in(-1,1)]
                            continue
                    if kd=='block' and fl==0 and f['base'] and side and i%4==1:
                        o=f['pt'](t)+Y*(f['g']+.10+1.1);opening(W,o,f['n'],1.7,2.2,49);W.box(f['pt'](t)+f['n']*.7+Y*(f['g']+2.5),math.atan2(-f['T'][2],f['T'][0]),(2.6,.14,1.4),(186,188,188),CONC,0);continue
                    if kd!='block' and not side and tp[i]<.20:continue
                    if kd!='block' and tp[i]>.86:put(f,t,y+.22,.62,.82,win[2]);continue
                    if kd=='house' and fl==0 and not side and H>2.4 and tp[i]>.70 and i==m//2 and f['rd']>14 and low(f,t)<.45:
                        if put(f,t,f['g']+.22+1.05,min(1.9,ww+.4),2.1,5,False):step(W,f['pt'](t)+f['n']*.6,math.atan2(-f['T'][2],f['T'][0]),2.6,1.2,f['g']+.17,(168,164,156));continue
                    put(f,t,y,ww if tp[i]<.55 else ww*.72,wh,win[0] if tp[i]<.55 else win[1])
            # attic window in the gable
            if f['hi']-f['wt']>2.1 and kd!='block':
                t=f['ts'][int(np.argmax(f['tops']))];rise=f['hi']-f['wt'];wd=f['L']*(1-1.55/rise)*.8
                for s in((-.75,.75) if wd>3. else (0,)):put(f,t+s,f['wt']+.62+.1,1.0 if wd>1.6 else .7,1.05,win[1])
        if not placed and kd!='block' and F_ and not street.get('known'):
            f=street;t=f['um'];opening(W,f['pt'](t)+Y*(f['g']+1.15),f['n'],1.0,2.05,door)
    elif kd=='garage' and F_:
        f=min(F_,key=lambda f:f['rd']+(0 if f['wt']-f['g']>2.05 else 60));H=f['wt']-f['g'];m=max(1,int(f['L']/2.9)) if H>1.75 else 0
        for i in range(m):opening(W,f['pt'](f['u0']+f['L']*(i+.5)/m)+Y*(f['g']+min(2.1,H-.3)/2),f['n'],min(2.45,f['L']/m-.4),min(2.1,H-.3),r.choice([44,46,45]))
    elif kd=='shed' and F_:
        f=max(F_,key=lambda f:f['L']-f['rd']*.05);opening(W,f['pt'](f['um']-f['L']*.18)+Y*(f['g']+min(1.95,f['wt']-f['g']-.1)/2),f['n'],.92,min(1.95,f['wt']-f['g']-.1),r.choice([51,47,45]))
        if f['L']>3.2:put(f,f['um']+f['L']*.22,f['g']+1.4,.8,.65,r.choice([15,1]),False)
    elif kd=='hall':
        for f in F_:
            H=f['wt']-f['g'];m=max(1,int(f['L']/4.6))
            for i in range(m):
                t=f['u0']+f['L']*(i+.5)/m
                if f is street and i==m//2 and H>3:opening(W,f['pt'](t)+Y*(f['g']+min(3.2,H-.5)/2),f['n'],3.,min(3.2,H-.5),48);continue
                for fl in range(max(1,int((H-.8)/3.2))):put(f,t,f['g']+1.75+fl*3.1,2.2,1.15,24)
    return faces,R,pad
PLAIN=dict(wall=((206,204,198),PLASTER),trim=(192,190,184),plinth=(176,174,168),roof=FELT,over=.02,style='plain')
def neutral(W,bi,b):
    """house of a new zone nobody has taken a photo of: exact outline, height and roof of the official model, colour of the roof from the aerial photo, plain walls. No windows, doors, gutters, chimneys or signs are made up"""
    building(W,bi,b,PLAIN,('bumps','windows','plinth'));W.st['neutral houses']+=1
def shed(W,j,e,plain=False):
    """small structure measured in the surface model but missing in the cadastre"""
    p=np.array([(a,-c) for a,c in e['p']]);cx,cz=e['c'];r=random.Random(j*7+1);g=min(ground(*q) for q in p);gx=float(np.mean([ground(*q) for q in p]));W.begin(f'Schuppen {j}','structure','LGB bDOM 0.2 m',False,9999,50)
    ar=e['area'];hh=max(1.9,e['h']);gab=e['ridge']-e['eave']>.55 and e['rect'] and e['fill']>.72;ev=gx+(max(1.9,e['eave']) if gab else hh);big=ar>45;col,mt=r.choice([((122,92,66),PLANK),((150,118,86),PLANK),((104,92,80),PLANK),((200,194,182),PLASTER),((88,70,54),PLANK),((176,168,154),PLASTER)]) if not big else r.choice([((214,208,196),PLASTER),((196,192,184),PLASTER),((150,118,86),PLANK)])
    if ev-gx>4.2 or ar>150:col,mt=r.choice([((214,208,196),PLASTER),((206,202,194),PLASTER),((196,192,184),PLASTER)])      # tall or large: walls, not boards
    ft_=SHEDS.get(str(j)) or {}
    if 'dy' in ft_:ev+=ft_['dy']
    if ar<0:return
    if plain:col,mt=PLAIN['wall']                                         # nobody knows the material
    br=lambda c:PLAIN['trim'] if plain else c
    if e.get('open') and not plain:                                                     # roof on posts
        l_=max(((p[(i+1)%4]-p[i],i) for i in range(4)),key=lambda v:np.hypot(*v[0]));t=l_[0];L=np.hypot(*t);t=t/L;w=p[(l_[1]+2)%4]-p[(l_[1]+1)%4];B=np.hypot(*w);w=w/B;a_=math.atan2(-t[1],t[0]);c=p.mean(0);C0=np.array((c[0],0,c[1]));T3,W3=np.array((t[0],0,t[1])),np.array((w[0],0,w[1]))
        W.box(C0+Y*(ev-.05),a_,(L,.10,B),(128,)*3,21,0,'u',4.);W.box(C0+Y*(ev-.056),a_,(L-.07,.10,B-.07),(120,122,122),GALV,0,'t')
        for s in(-1,1):
            W.box(C0+W3*s*(B/2-.28)+Y*(ev-.16),a_,(L-.3,.10,.08),(112,116,118),GALV,1)
            for k in range(7):
                q=C0+T3*(L-.5)*(k/6-.5)+W3*s*(B/2-.28);y0=ground(q[0],q[2])-.1;W.box(q+Y*(y0+ev-.21)/2,a_,(.08,ev-.21-y0,.08),(112,116,118),GALV,1);W.cyl(q[0],q[2],.06,y0,ev) if hasattr(W,'cyl') else W.wall([(q[0]-.05,q[2]-.05),(q[0]+.05,q[2]-.05),(q[0]+.05,q[2]+.05),(q[0]-.05,q[2]+.05)],y0,ev)
        W.st['open shelters']+=1;return
    if 'R' in ft_:                                                        # measured walls and roof (roof2026.py)
        P_=[np.array(q,float) for q in ft_['W']];R_=[np.array(q,float) for q in ft_['R']];faces=[];G_=[np.c_[p[:,0],np.full(len(p),g),p[:,1]]];b_=dict(R=R_,W=P_,G=G_,c=np.array((cx,-cz)));ms_=max(math.degrees(math.acos(min(1,Roof(q).n[1]))) for q in R_)
        roofs(W,b_,-7,(21 and FELT if ms_<6 or plain else CORR),'shed',.14,br((96,82,68)),None);pf=p.astype(np.float32);low=min(float(q[:,1].min()) for q in P_)
        for q in P_:
            nn=np.zeros(3)
            for i in range(1,len(q)-1):nn+=np.cross(q[i]-q[0],q[i+1]-q[0])
            nn[1]=0
            if np.linalg.norm(nn)<1e-5:continue
            N=-nrm(nn);T=np.cross(N,Y);u=q@T;m=q.mean(0)+T*((u.min()+u.max())/2-q.mean(0)@T);Q=q.copy();base_=q[:,1].min()<low+.05
            if base_:Q[q[:,1]<low+.05,1]=g-.3
            wallpoly(W,Q,N,col,mt)
            if not base_:continue
            top=q[q[:,1]>low+.05];o_=np.argsort(top@T);top=top[o_];L=float(np.ptp(u))
            for x_,y_ in zip(top,top[1:]):
                if np.hypot(*(y_-x_)[[0,2]])>.03:W.wseg(x_[[0,2]],y_[[0,2]],g-.5,float(x_[1]),float(y_[1]))
            faces.append((L,m[[0,2]],N,float(top[:,1].min())))
        if faces:
            faces.sort(key=lambda f:-f[0]);L,m,N,ev=faces[0];q=np.array((m[0],0,m[1]));gd=max(ground(*(q+N*k+np.array((N[2],0,-N[0]))*t)[[0,2]]) for k in(.15,.5) for t in(-.5,0,.5))+.02
            if ev-gd>1.72 and L>1.6 and not plain:opening(W,q+Y*(gd+min(1.95,ev-gd-.08)/2),N,min(.95,L-.4),min(1.95,ev-gd-.08),r.choice([51,47,45]) if not big else 44)
        W.st['structures']+=1;W.st['structures measured again']+=1;return
    A=cv2.contourArea(p.astype(np.float32),True);p=p if A>0 else p[::-1];n=len(p);faces=[]
    for i in range(n):
        a,b=p[i],p[(i+1)%n];L=np.linalg.norm(b-a)
        if L<.25:continue
        t=(b-a)/L;N=np.array((t[1],0,-t[0]));m=(a+b)/2;N=-N if cv2.pointPolygonTest(p.astype(np.float32),(float(m[0]+N[0]*.1),float(m[1]+N[2]*.1)),False)>0 else N;V=[(a[0],g-.3,a[1]),(b[0],g-.3,b[1]),(b[0],ev,b[1]),(a[0],ev,a[1])];wallpoly(W,V,N,col,mt);faces.append((L,m,N))
    if gab:
        ax=math.radians(e['a']);X=np.array((math.cos(ax),0,-math.sin(ax)));V=np.array((X[2],0,-X[0]));c0=np.array((cx,0,-cz));l,w=e['L']/2,e['W']/2;top=ev+max(.4,min(e['ridge']-e['eave'],w*1.1));o=.22;s=(top-ev)/w;gc=(128,)*3
        q_=4. if plain else 1.6
        for sd in(1,-1):
            n_=nrm(V*sd*(top-ev)+Y*w);q=[c0-X*(l+o)+V*sd*(w+o)+Y*(ev-s*o),c0+X*(l+o)+V*sd*(w+o)+Y*(ev-s*o),c0+X*(l+o)+Y*top,c0-X*(l+o)+Y*top];q=[a+Y*.03 for a in q];W.poly(outward(q,n_),[(0,0),(2*l/q_,0),(2*l/q_,w/q_),(0,w/q_)],gc,21 if plain else 23,0,n_);W.poly(outward([a-n_*.05 for a in q],-n_),[(0,0)]*4,br((110,98,84)),MATT,0,-n_);E=c0+X*sd*l;wallpoly(W,[E-V*w+Y*ev,E+V*w+Y*ev,E+Y*top],X*sd,col,mt)
            W.poly(outward([q[0],q[1],q[1]-Y*.10,q[0]-Y*.10],V*sd),[(0,0)]*4,br((96,82,68)),MATT,0,V*sd)
    else:
        m=p.mean(0);v=p-m;q=m+v*(1+.16/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),.5));V=np.array([(a[0],ev+.04,a[1]) for a in q])
        for t in earclip(q):W.poly(outward(V[list(t)],Y),(q[list(t)]-q.min(0))/4.,(128,)*3,21,0,Y)
        for i in range(n):
            a,b=V[i],V[(i+1)%n];t=nrm(b-a);N=np.cross(t,Y);N=N if N@((a+b)/2-np.array((m[0],ev,m[1])))>0 else -N;W.poly(outward([a,b,b-Y*.15,a-Y*.15],N),[(0,0)]*4,br((104,92,78) if not big else (160,160,156)),MATT,0,N)
            W.poly(outward([a-Y*.15,b-Y*.15,(m[0]+(b[0]-m[0])*.95,ev-.11,m[1]+(b[2]-m[1])*.95),(m[0]+(a[0]-m[0])*.95,ev-.11,m[1]+(a[2]-m[1])*.95)],-Y),[(0,0)]*4,br((90,80,70)),MATT,1,-Y)
    faces.sort(key=lambda f:-f[0]);L,m,N=faces[0];q=np.array((m[0],0,m[1]))
    gd=max(ground(*(q+N*k+np.array((N[2],0,-N[0]))*t)[[0,2]]) for k in(.15,.5) for t in(-.5,0,.5))+.02
    if ev-gd>1.72 and L>1.6 and not plain:opening(W,q+Y*(gd+min(1.95,ev-gd-.08)/2),N,min(.95,L-.4),min(1.95,ev-gd-.08),r.choice([51,47,45]) if not big else 44)
    W.wall(p,g-.5,ev);W.st['structures']+=1
