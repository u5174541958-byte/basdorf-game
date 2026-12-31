# stage 1: gates, driveways and garden paths of every private plot
import pickle,json,math,random,collections,numpy as np,cv2,sys
from multiprocessing import Pool
from shapely.geometry import Point,LineString,Polygon,MultiPolygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from skimage.graph import MCP_Geometric
from scipy import ndimage as nd
ES=pickle.load(open('edges.pkl','rb'));R=ES['R'];DO=json.load(open('doors.json'));EX=pickle.load(open('extract.pkl','rb'));OLD=json.load(open('oldf.json'));BL=json.load(open('blobs.json'))
o='/home/claude/geo/';TOP=np.load('gtop.npy',mmap_mode='r');NH=np.load(o+'ndsm.npy',mmap_mode='r');NV=np.load(o+'ndvi.npy',mmap_mode='r');EV=np.load('paved.npy',mmap_mode='r');RGB=np.load(o+'rgbi.npy',mmap_mode='r');KD=np.load('kind.npy')
DT=STRtree([Point(d[0],d[1]) for d in DO])
TR=[c[2:] for c in EX['C'] if c[6]-c[5]>1.4 and c[4]<.62];TT=STRtree([Point(c[0],c[1]) for c in TR])
WA=json.load(open('walls.json'));WL=[w for w in WA if w[-2] in('wall','seen') and not(w[-1]==w[-1] and w[-1]<.5)];WT=STRtree([LineString([(w[2],w[3]),(w[4],w[5]+1e-4)]) for w in WL])
_gr=np.load('gground.npy',mmap_mode='r')
def _g0(x,z):
    i,j=int(np.clip((1520-z)*5-.5,0,10199)),int(np.clip((x+520)*5-.5,0,10199));return float(_gr[i,j])
BOXS=[]
for _b in EX['B']:
    x,y,z,a,w,h,d=map(float,_b[2:]);g=_g0(x,z)
    if w*d<9 and -.1<y+h/2-g<1.9:c,q=math.cos(a),math.sin(a);BOXS.append((Polygon([(x+u*w/2*c+v*d/2*q,z-u*w/2*q+v*d/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),y+h/2))
    if y-h/2>g+1.5 or y+h/2<g+.42:continue
    c,q=math.cos(a),math.sin(a);P=[(x+u*w/2*c+v*d/2*q,z-u*w/2*q+v*d/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4):WL.append([_b[0],-1,*P[i],*P[(i+1)%4],0,0,0,'wall',1.])
_ot=json.load(open('other.json'))
WL+=[[q[0],-2,*q[1:5],0,0,0,'wall',q[5]] for q in _ot['seg']];PO=[q[1:] for q in _ot['post']];POT=STRtree([Point(q[0],q[1]) for q in PO])
WT=STRtree([LineString([(w[2],w[3]),(w[4],w[5]+1e-4)]) for w in WL])
HE=[i for i in EX['I'] if i[2] in(18,19)];HT=STRtree([Point(i[3],i[5]) for i in HE])
from game import M as _M
SW=[(w[0],w[1],w[2],w[3]) for l in _M['surveyBuildings'].values() for h in l for w in h['walls']];SWT=STRtree([LineString([(w[0],w[1]),(w[2],w[3]+1e-4)]) for w in SW])
SEEN=[LineString(s['e']) for s in OLD if not s['ass']];ST=STRtree(SEEN)
BXT=STRtree([b[0] for b in BOXS])
POOL={q['p']:q for q in json.load(open('poolsel.json'))};_PR=pickle.load(open('props.pkl','rb'));HF={'Wohnhaus','Wohngebäude','Wohngebäude mit Handel und Dienstleistungen','Wochenendhaus','Ferienhaus'};HB=[b for b in _PR['bld'] if b['f'] in HF and b['a']>38];HBT=STRtree([b['g'] for b in HB])
def rect(cx,cz,w,h,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return Polygon([(cx+u*w/2*c-v*h/2*s,cz+u*w/2*s+v*h/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
class Win:
    def __init__(s,g,m=10.):
        x0,z0,x1,z1=g.bounds;s.j0=max(0,int((x0-m+520)*5));s.j1=min(10200,int((x1+m+520)*5)+1);s.i0=max(0,int((1520-z1-m)*5));s.i1=min(10200,int((1520-z0+m)*5)+1);s.sh=(s.i1-s.i0,s.j1-s.j0)
        q=np.s_[s.i0:s.i1,s.j0:s.j1];s.top=np.array(TOP[q]);s.nh=np.array(NH[q]);s.nv=np.array(NV[q]);s.ev=np.array(EV[q]).astype(np.float32)/255
    def ij(s,x,z):return int(round((1520-z)*5-.5-s.i0)),int(round((x+520)*5-.5-s.j0))
    def xz(s,i,j):return (j+s.j0+.5)/5-520,1520-(i+s.i0+.5)/5
    def ok(s,i,j):return 0<=i<s.sh[0] and 0<=j<s.sh[1]
    def fill(s,g,v=1,dt=np.uint8):
        m=np.zeros(s.sh,dt)
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            if p.is_empty or p.geom_type!='Polygon':continue
            f=lambda r:np.array([(round((x+520)*5-.5-s.j0),round((1520-z)*5-.5-s.i0)) for x,z in r.coords],np.int32);cv2.fillPoly(m,[f(p.exterior)],v)
            for r in p.interiors:cv2.fillPoly(m,[f(r)],0)
        return m
    def mean(s,A,pts):
        v=[A[i,j] for i,j in (s.ij(*p) for p in pts) if s.ok(i,j)];return float(np.mean(v)) if v else 0.
def disk(r):
    k=int(round(r*5));y,x=np.ogrid[-k:k+1,-k:k+1];return (x*x+y*y<=k*k+k*.6).astype(np.uint8)
def kind(x,z):
    i,j=int((1523.4-z)/.6),int((x+523.2)/.6);return KD[i,j] if 0<=i<3412 and 0<=j<3412 else 0
def reach(p,c,mx=9.):
    for e in np.arange(.4,mx,.3):
        k=kind(c[0]+p['o'][0]*e,c[1]+p['o'][1]*e)
        if k in(1,3):return round(float(e),2),int(k)
    return None
# ---------------- sheds that are on the photo and not in the game
def sheds():
    PT=STRtree([r['g'] for r in R]);S=collections.defaultdict(list)
    for b in BL:
        x,z,w,h,a,f=b['rect'];mn,mx=min(w,h),max(w,h)
        if b['s']>.62 or mn<1.35 or f<.68 or b['a']<3.4 or b['v']>13 or mx/mn>6:continue
        q=rect(*b['rect'][:5]);k=[int(i) for i in PT.query(q) if R[int(i)]['og'].intersection(q).area>.55*q.area]
        if not k:continue
        n=k[0];r=R[n]
        if r['old']>.2:continue
        # vans and caravans: 1.7-2.6 high, about 2 x 5 m and bright, stay out
        van=1.7<=mn<=2.45 and 4.2<=mx<=7.6 and b['h'][1]<290 and b['a']<16 and sum(b['rgb'])>480 and f>.85
        if van and (not r['og'].buffer(-.15).contains(q) or r['house'].distance(q)<.9):continue
        S[n].append(dict(b,van=van))
    return S
def landing(d):
    "a landing without steps in the old map: two or three steps are added in front"
    e_=0.;tp=0.;gap=0
    for e in np.arange(.1,3.2,.05):
        p=Point(d[0]+d[2]*e,d[1]+d[3]*e);t=[BOXS[int(i)][1] for i in BXT.query(p) if BOXS[int(i)][0].buffer(.02).contains(p)];t=[v for v in t if v>_g0(p.x,p.y)+.24]
        if t:e_=float(e);tp=max(t);gap=0
        else:
            gap+=1
            if gap>3 and e>.5:break
    if e_<.2:return None
    g=min(_g0(d[0]+d[2]*(e_+q),d[1]+d[3]*(e_+q)) for q in(.3,.6));h=tp-g
    if not .3<h<1.5:return None
    n=max(1,math.ceil(h/.19)-1);f=lambda e:(d[0]+d[2]*e,d[1]+d[3]*e);return [f(e_+n*.29+.12),f(.05)],dict(e=round(e_,2),h=round(h,2),n=n,y=round(g,2))
def stairs(d):
    "the way from the door over its landing and steps down to the ground"
    S=.1;m=5.2;x0,z0=d[0]-m,d[1]-m;n=int(2*m/S)+1;I,J=np.indices((n,n));X=x0+J*S;Z=z0+I*S;f=Polygon([(d[0]+d[2]*e-d[3]*u,d[1]+d[3]*e+d[2]*u) for u,e in((-.6,0),(.6,0),(.6,1.4),(-.6,1.4))])
    if not len(BXT.query(f,predicate='intersects')):return None
    G=_gr[np.clip(((1520-Z)*5-.5).round().astype(int),0,10199),np.clip(((X+520)*5-.5).round().astype(int),0,10199)].astype(np.float32);H=G.copy();on=np.zeros((n,n),bool)
    def fill(g):
        k=np.zeros((n,n),np.uint8);cv2.fillPoly(k,[np.array([(round((x-x0)/S),round((z-z0)/S)) for x,z in g.exterior.coords],np.int32)],1);return k>0
    for i in BXT.query(box(x0,z0,x0+2*m,z0+2*m)):k=fill(BOXS[int(i)][0]);H[k]=np.maximum(H[k],BOXS[int(i)][1]);on|=k&(BOXS[int(i)][1]>G+.06)
    i_,j_=int(round((d[1]+d[3]*.6-z0)/S)),int(round((d[0]+d[2]*.6-x0)/S))
    if (H-G)[i_-4:i_+5,j_-4:j_+5].max()<.36:return None
    w=np.zeros((n,n),np.uint8);bx=box(x0,z0,x0+2*m,z0+2*m)
    for T,L,o_ in((WT,WL,2),(SWT,SW,0)):
        for i in T.query(bx):
            q=L[int(i)]
            if o_==2 and q[1]<0:continue
            a,b,c,e=[int(round(v)) for v in((q[o_]-x0)/S,(q[o_+1]-z0)/S,(q[o_+2]-x0)/S,(q[o_+3]-z0)/S)];cv2.line(w,(a,b),(c,e),1,1)
    y,x=np.ogrid[-3:4,-3:4];k=(x*x+y*y<=7.2).astype(np.uint8);far_=cv2.dilate(w|on.astype(np.uint8),np.ones((9,9),np.uint8))>0;w=cv2.dilate(w,k)>0;top=cv2.dilate(H,k);ok=~w&(top<=H+.39)
    s=None
    for e in(.35,.45,.3,.55,.65):
        i,j=int(round((d[1]+d[3]*e-z0)/S)),int(round((d[0]+d[2]*e-x0)/S))
        if ok[i,j]:s=(i,j);break
    if s is None:return landing(d)
    fr={s:None};Q=collections.deque([s]);end=None;off=~far_
    while Q:
        c=Q.popleft()
        if off[c]:end=c;break
        for u,v in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            q=(c[0]+u,c[1]+v)
            if 0<=q[0]<n and 0<=q[1]<n and q not in fr and ok[q] and H[c]-H[q]<.39:fr[q]=c;Q.append(q)
    if end is None:return landing(d)
    P=[];c=end
    while c is not None:P.append((x0+c[1]*S,z0+c[0]*S));c=fr[c]
    return (P[::4]+[P[-1]] if len(P)>5 else P)+[(d[0]+d[2]*.05,d[1]+d[3]*.05)],None
def simplify(P,obst,W):
    "shorten a cell path without touching obstacles"
    if len(P)<3:return P
    out=[P[0]];i=0
    def free(a,b):
        n=max(2,int(math.dist(a,b)*5));return not any(obst[W.ij(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n)] for t in range(n+1))
    while i<len(P)-1:
        j=min(len(P)-1,i+90)
        while j>i+1 and not free(P[i],P[j]):j-=max(1,(j-i)//8)
        out.append(P[j]);i=j
    return out
def rnd(P,r=1.1):
    "round the corners"
    if len(P)<3:return P
    out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        a,b,c=map(np.array,(a,b,c));u=a-b;v=c-b;lu,lv=np.hypot(*u),np.hypot(*v)
        if lu<.05 or lv<.05:continue
        d=min(r,lu*.45,lv*.45);p,q=b+u/lu*d,b+v/lv*d
        for t in(0,.25,.5,.75,1):out.append(tuple(((1-t)**2*p+2*t*(1-t)*b+t*t*q).tolist()))
    out.append(P[-1]);return out
GS=[];GST=None
_RT=STRtree([r['g'] for r in R])
def allsheds(SH):
    global GS,GST
    GS=[(n,rect(*b['rect'][:5])) for n,l in SH.items() for b in l if not b['van']];GST=STRtree([g[1] for g in GS])
def one(arg):
    n,SH=arg;q=None
    for lv in(0,1,2,3):
        q=run1(n,SH,lv)
        if q.get('fail')!='no way to the door':break
    if q.get('fail')=='no way to the door':
        for lv in(0,1,2,3):
            q=run1(n,SH,lv,True)
            if q.get('fail')!='no way to the door':break
    q['lv']=lv;return q
NODRIVE=set();MAN={'Fuchsienstraße 3':[199.6,57.27,0.,1.,1.02,2.06,None,'h',990,.12]}   # the annex in front of this house gets the entrance
def run1(n,SH,lv,nd=False):
    r=R[n];g=r['g'];W=Win(g);rng=random.Random('g'+r['id']);res=dict(n=n,note=[])
    ins=W.fill(g);rf=cv2.morphologyEx((W.top>100).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));bl=cv2.erode(rf,disk(.62));bx=box(g.bounds[0]-9,g.bounds[1]-9,g.bounds[2]+9,g.bounds[3]+9)
    wal=np.zeros(W.sh,np.uint8)
    for i in WT.query(bx):
        w=WL[int(i)];(a,b),(c_,d_)=W.ij(w[2],w[3]),W.ij(w[4],w[5]);cv2.line(bl,(b,a),(d_,c_),1,1)
        if w[-2]!='seen':cv2.line(wal,(b,a),(d_,c_),1,1)
    for i in SWT.query(bx):
        w=SW[int(i)];(a,b),(c_,d_)=W.ij(w[0],w[1]),W.ij(w[2],w[3]);cv2.line(bl,(b,a),(d_,c_),1,1);cv2.line(wal,(b,a),(d_,c_),1,1)
    for i in POT.query(bx):
        a=W.ij(PO[int(i)][0],PO[int(i)][1])
        if W.ok(*a):cv2.circle(bl,(a[1],a[0]),int(PO[int(i)][2]*5+.5),1,-1)
    foreign=np.zeros(W.sh,np.uint8)
    for i in _RT.query(bx):
        if int(i)!=n:foreign|=W.fill(R[int(i)]['g'])
    def sight(d,e0,e1):                                          # no wall between the door and the place in front of it
        return not any(wal[i] for i in (W.ij(d[0]+d[2]*e,d[1]+d[3]*e) for e in np.arange(e0,e1+.01,.1)) if W.ok(*i))
    hdg=np.zeros(W.sh,np.uint8)
    for i in HT.query(bx):
        h=HE[int(i)];y=h[6];L=h[7]*.75;a=W.ij(h[3]-math.cos(y)*L,h[5]+math.sin(y)*L);b=W.ij(h[3]+math.cos(y)*L,h[5]-math.sin(y)*L);cv2.line(hdg,(a[1],a[0]),(b[1],b[0]),1,3)
    shp=[]
    for b in SH:
        if b['van']:continue
        x,z,w,h,a,f=b['rect'];q=rect(x,z,w,h,a);m=W.fill(q)>0
        cov=(rf[m]>0).mean() if m.any() else 1
        if cov>.45:continue
        shp.append(q)
    sm=W.fill(MultiPolygon(shp)) if shp else np.zeros(W.sh,np.uint8)
    for i in GST.query(bx):
        if GS[int(i)][0]!=n:sm|=W.fill(GS[int(i)][1])
    hard=((bl>0)|(sm>0 if lv<1 else False)).astype(np.uint8);soft=None;pq=POOL.get(n);pg=None
    if pq and lv<3:pg=rect(pq['x'],pq['z'],pq['w']+.9,pq['d']+.9,pq['a']);hard|=W.fill(pg)
    tr=[TR[int(i)] for i in TT.query(g.buffer(8))];tree=np.zeros(W.sh,np.uint8)
    for t in tr:
        i,j=W.ij(t[0],t[1])
        if W.ok(i,j):cv2.circle(tree,(j,i),max(1,int((t[2]+.1)*5)),1,-1)
    seen=[SEEN[int(i)] for i in ST.query(g.buffer(1.6))];seen=[l for l in seen if g.exterior.distance(l.interpolate(.5,normalized=True))<1.5];sf=np.zeros(W.sh,np.uint8)
    for l in seen:
        (a,b)=[W.ij(*p) for p in l.coords[:2]];cv2.line(sf,(a[1],a[0]),(b[1],b[0]),1,1)
    canopy=((W.nh>240)&(W.nv>14));ev=W.ev
    hid=None
    # outline of the plot is a wall; the street side opens where a gate may stand
    fr=[p for p in r['pc'] if p['lab'][0]=='r' and p['L']>1.3]
    if not fr:
        # hidden plots: the side that touches the best visible way, neighbours included
        best=None;cc_=g.centroid.coords[0];Wo,ob_,tr_,road_,co_=outfield(r,cc_,max(g.bounds[2]-g.bounds[0],g.bounds[3]-g.bounds[1])/2+55,1.1);ii_=np.argwhere(road_&(co_>0));cum_=None
        if len(ii_):cum_,_=MCP_Geometric(np.where(co_>0,co_,np.inf)).find_costs([tuple(v) for v in ii_[::7]])
        def far_(p,c):
            if cum_ is None:return 0.
            v=[cum_[i] for i in (Wo.ij(c[0]+p['o'][0]*e,c[1]+p['o'][1]*e) for e in(1.2,1.6,2.1)) if Wo.ok(*i)];v=min(v) if v else np.inf
            return min(9.,float(v)*.2*.05) if np.isfinite(v) else 9.
        for p in r['pc']:
            if p['L']<2.4:continue
            for s in np.arange(1.2,p['L']-1.1,.4):
                c=[p['a'][k]+p['t'][k]*s for k in(0,1)];pt=[(c[0]+p['o'][0]*d+p['t'][0]*u,c[1]+p['o'][1]*d+p['t'][1]*u) for d in(-1.6,-.8,0,.8,1.6,2.6) for u in(-1,0,1)];v=W.mean(ev,pt)-1.5*W.mean(hard,pt)-(0 if p['lab'][0]!='p' else .12)-far_(p,c)
                if best is None or v>best[0]:best=(v,p)
        if best:fr=[best[1]];res['note'].append('hidden plot');hid=far_
    if not fr:return dict(res,fail='no side')
    pos=[]
    for p in fr:
        for s in np.arange(.43 if lv>1 else .55,p['L']-.4,.25):
            c=(p['a'][0]+p['t'][0]*s,p['a'][1]+p['t'][1]*s);pos.append((p,float(s),c))
    if not pos:p=max(fr,key=lambda q:q['L']);pos=[(p,p['L']/2,((p['a'][0]+p['b'][0])/2,(p['a'][1]+p['b'][1])/2))]
    def strip(p,c,w,A,d=(-3.2,-2.4,-1.6,-.8,0,.8,1.6)):        # negative = inside
        return W.mean(A,[(c[0]+p['o'][0]*e+p['t'][0]*u,c[1]+p['o'][1]*e+p['t'][1]*u) for e in d for u in np.arange(-w/2+.1,w/2,.3)])
    hw_=cv2.dilate(((bl>0)|(sm>0)).astype(np.uint8),disk(.3));hc_=cv2.dilate(((bl>0)|(sm>0)).astype(np.uint8),disk(.95))
    fwb=cv2.dilate(foreign,disk(.3));fcb=cv2.dilate(foreign,disk(.6))
    def outside(p,c,w):                                          # trunks and walls on the public side
        pen=hid(p,c)*1.6 if hid else 0;H_=hc_ if w>2 else hw_;F_=(fcb if w>2 else fwb) if p['lab'][0]=='r' else None
        for e in((.3,.6,.9,1.2,1.5,1.9,2.4) if w>2 else (.15,.4,.7,1.,1.3)):
            i=W.ij(c[0]+p['o'][0]*e,c[1]+p['o'][1]*e)
            if W.ok(*i) and (H_[i] or F_ is not None and F_[i]):pen+=5
        for e in np.arange(-1.6 if w>2 else -.8,2.45 if w>2 else 1.35,.15):
            for u in((-.8,0,.8) if w>2 else (-.2,.2)):
                i=W.ij(c[0]+p['o'][0]*e+p['t'][0]*u,c[1]+p['o'][1]*e+p['t'][1]*u)
                if W.ok(*i) and wal[i]:pen+=6
        for t in tr:
            v=(t[0]-c[0],t[1]-c[1]);e=v[0]*p['o'][0]+v[1]*p['o'][1];u=v[0]*p['t'][0]+v[1]*p['t'][1]
            if -.6<e<4.6 and abs(u)<w/2+t[2]+.25:pen+=1.6 if e>.6 else 3
        return pen+4*strip(p,c,w,hard,(-1.8,-.9,0,.9,1.8,2.7))
    # ---------- driveway
    near=[DO[int(i)] for i in DT.query(g.buffer(.6)) if g.buffer(.6).contains(Point(DO[int(i)][0],DO[int(i)][1]))]
    gar=[d for d in near if d[7]=='g' and d[9]<1.1 and d[4]>1.9];softc=(cv2.dilate(tree,disk(1.05))>0)*26.+(cv2.dilate(hdg,disk(1.))>0)*9.
    edge=cv2.dilate((ins==0).astype(np.uint8),disk(1.35));drv=None
    carob=cost=None
    def drive(cl):
        nonlocal carob,cost
        st=[]
        for d in gar:
            for e in(2.4,3.,3.6,1.8):
                i,j=W.ij(d[0]+d[2]*e,d[1]+d[3]*e)
                if W.ok(i,j) and cost[i,j]>0 and sight(d,.35,e):st.append((i,j));break
        # car ports on the photo: open roof close to a paved way
        for q in shp:
            c=q.centroid;mr=q.minimum_rotated_rectangle.exterior.coords;ls=sorted([math.dist(mr[0],mr[1]),math.dist(mr[1],mr[2])])
            if ls[0]<2.3 or ls[1]<4 or q.area>60:continue
            ring=W.fill(q.buffer(1.4))-W.fill(q);ii,jj=np.nonzero((ring>0)&(cost>0)&(ev>.55))
            if len(ii)>12:k=len(ii)//2;st.append((int(ii[k]),int(jj[k])))
        parkd=False
        if not st:
            e2=cv2.blur(np.where(ins>0,ev,0),(13,13));dd=cv2.distanceTransform(ins,cv2.DIST_L2,5)/5
            ii,jj=np.nonzero((e2>.60)&(cost>0)&(dd>2.0));parkd=True
            if len(ii):
                F=np.array([q[2] for q in pos]);x,z=W.xz(ii,jj);m=np.min(np.hypot(x[:,None]-F[None,:,0],z[:,None]-F[None,:,1]),1);k=np.flatnonzero((m>3.6)&(m<13));k=k[np.argsort(-e2[ii[k],jj[k]]-.0*m[k])][:160]
                st=[(int(ii[q]),int(jj[q])) for q in k]
        drv=None
        if st:
            M=MCP_Geometric(np.where(cost>0,cost,np.inf));cum,_=M.find_costs(st);best=None
            for p,s,c in pos:
                if s<1.75 or p['L']-s<1.75:continue
                q=None
                for e in(1.5,1.9,2.3,2.8):
                    i,j=W.ij(c[0]-p['o'][0]*e,c[1]-p['o'][1]*e)
                    if W.ok(i,j) and np.isfinite(cum[i,j]):q=(i,j);break
                if q is None:continue
                D=strip(p,c,3.0,ev);sc=cum[q]*.2*.07+6.5*(1-D)+outside(p,c,3.0)+(1.2 if p['lab'][0]!='r' else 0)
                if strip(p,c,2.6,sf,(-.6,-.3,0,.3,.6))>.02:sc+=9
                if best is None or sc<best[0]:best=(sc,p,s,c,q,D)
            if best and (best[5]>.40 or gar) and best[0]<(9.8 if gar else 7.6):
                sc,p,s,c,q,D=best;run=[]                              # width of the visible opening
                for u in np.arange(-3.4,3.5,.2):
                    v=W.mean(ev,[(c[0]+p['o'][0]*e+p['t'][0]*u,c[1]+p['o'][1]*e+p['t'][1]*u) for e in(-1.2,-.6,0,.6,1.2)]);run.append(v>.5)
                k=len(run)//2;a=b=k
                while a>0 and run[a-1]:a-=1
                while b<len(run)-1 and run[b+1]:b+=1
                wv=(b-a)*.2 if run[k] else 0;w=min(4.6,max(3.1,wv if 2.6<wv<5.2 else rng.choice([3.1,3.4,3.7,4.0])));w=min(w,p['L']-.9)
                s1=min(max(s,w/2+.35),p['L']-w/2-.35)
                if 2.6<wv<5.2:
                    s2=s+((a+b)/2-k)*.2;s2=min(max(s2,w/2+.35),p['L']-w/2-.35);f_=lambda v:outside(p,(p['a'][0]+p['t'][0]*v,p['a'][1]+p['t'][1]*v),3.)
                    if f_(s2)>f_(s1)+3:s=s1;w=min(w,3.2)
                    else:s=s2
                else:s=min(max(s,w/2+.35),p['L']-w/2-.35)
                c=(p['a'][0]+p['t'][0]*s,p['a'][1]+p['t'][1]*s);tb=[W.xz(*t) for t in M.traceback(q)][::-1];pl=simplify(tb,((carob>0)|(softc>12)).astype(np.uint8),W)
                dr=[c]+[t for t in pl if math.dist(t,c)>1.2];drv=dict(out=reach(p,c),p=p,s=s,c=c,w=w,D=round(D,2),sc=round(float(sc),2),line=dr,gar=bool(gar),park=parkd)
                if gar:
                    e=min(gar,key=lambda d:math.dist((d[0]+d[2]*2.4,d[1]+d[3]*2.4),dr[-1]))
                    if math.dist((e[0],e[1]),dr[-1])<5.5:drv['door']=e;drv['line'].append((e[0]+e[2]*.05,e[1]+e[3]*.05))
        return drv
    for cl in(1.0,.7,.3,0.):
        carob=((cv2.dilate(hard,disk(1.1))>0)|(cv2.dilate((ins==0).astype(np.uint8),disk(cl))>0 if cl else ins==0)).astype(np.uint8);cost=np.where(carob>0,-1,1+7*(1-ev)+(edge>0)*1.5+softc)
        drv=drive(cl) if n not in NODRIVE else None
        if drv:break
    # ---------- garden path
    hd=[d for d in near if d[7]=='h' and d[9]<1.7 and g.buffer(-.2).contains(Point(d[0]+d[2]*.9,d[1]+d[3]*.9))];new=None;cands=[]
    if nd:hd=[]
    if r['adr'] in MAN:hd=[MAN[r['adr']]];cands=hd
    leaf=np.zeros(W.sh,np.uint8)
    if drv and lv<2:                                             # the open leaves of a double gate stand in the yard
        for e in(-1,1):
            a=(drv['c'][0]+drv['p']['t'][0]*e*drv['w']/2,drv['c'][1]+drv['p']['t'][1]*e*drv['w']/2);b=(a[0]-drv['p']['o'][0]*(drv['w']/2+.05),a[1]-drv['p']['o'][1]*(drv['w']/2+.05));(i,j),(k,l)=W.ij(*a),W.ij(*b);cv2.line(leaf,(j,i),(l,k),1,1)
    rc=(.42,.42,.3,.02)[lv];re=(.36,.32,.2,0.)[lv]
    wob=((cv2.dilate(hard,disk(rc))>0)|(cv2.dilate((ins==0).astype(np.uint8),disk(re))>0 if re else ins==0)|(cv2.dilate(leaf,disk(.32))>0)).astype(np.uint8);softw=(cv2.dilate(tree,disk(.42))>0)*22.+(cv2.dilate(hdg,disk(.42))>0)*8.+(cv2.dilate(sm,disk(.3))>0)*(60. if lv else 0.)+(cv2.dilate(sf,disk(.3))>0)*14.
    stc={}
    hc=r['house'].centroid;inw=np.array([hc.x,hc.y])
    if not hd:
        # no door drawn on this house: take the wall that looks to the street, a door is added there
        h=r['house'];hh=h if h.geom_type=='Polygon' else max(h.geoms,key=lambda q:q.area);cc=list(hh.exterior.coords)[:-1];ar=sum(cc[i][0]*cc[(i+1)%len(cc)][1]-cc[(i+1)%len(cc)][0]*cc[i][1] for i in range(len(cc)))
        if ar<0:cc=cc[::-1]
        F=np.array([q[2] for q in pos]);cand=[]
        for i in range(len(cc)):
            a,b=np.array(cc[i]),np.array(cc[(i+1)%len(cc)]);L=np.hypot(*(b-a))
            if L<2.6:continue
            t=(b-a)/L;nn=np.array((t[1],-t[0]));m=(a+b)/2;q=m+nn*1.;i_,j_=W.ij(*q)
            if not W.ok(i_,j_) or wob[i_,j_]:continue
            hw=W.top[W.ij(*(m-nn*.8))] if W.ok(*W.ij(*(m-nn*.8))) else 0
            if hw<220:continue
            cand.append((float(np.min(np.hypot(*(F-m).T)))-min(L,6)*.5,m,nn,L))
        if cand:
            hd=[[float(m[0]),float(m[1]),float(nn[0]),float(nn[1]),1.02,2.06,None,'h',990,.12] for _,m,nn,L in sorted(cand,key=lambda q:q[0])[:4 if nd else 2]];new=hd[0];cands=hd
    if not hd:return dict(res,drv=drv,fail='no door',shp=[q.exterior.coords[:-1] for q in shp])
    wc=np.where(wob>0,-1,1+3.2*(1-ev)**1.4+softw);wob=cv2.erode(wob,np.ones((3,3),np.uint8)) if lv==3 else wob;wss=((wob>0)|(softw>0)).astype(np.uint8)
    # the drive is a good way to walk on, its gate can be used as well
    dm=np.zeros(W.sh,np.uint8)
    if drv:dm=W.fill(LineString(drv['line']).buffer(drv['w']*.42,cap_style=2));wc=np.where((dm>0)&(wc>0),np.minimum(wc,1.6+softw),wc)
    bestd=None
    for d in hd:
        i=None;k_=(d[0],d[1])
        if k_ not in stc:stc[k_]=stairs(d)
        if stc[k_]:
            f0=stc[k_][0][0]
            for r_ in(0,1,2,3):
                for u in range(-r_,r_+1):
                    for v in range(-r_,r_+1):
                        q=W.ij(*f0);q=(q[0]+u,q[1]+v)
                        if i is None and W.ok(*q) and wc[q]>0:i=q
        else:
          for e in((.9,1.1,.7,1.4,.6) if lv<2 else (.9,.6,.45,.35,.25,1.2,1.6)):
            q=W.ij(d[0]+d[2]*e,d[1]+d[3]*e)
            if W.ok(*q) and wc[q]>0 and sight(d,.3,e):i=q;break
        if i is None:continue
        M=MCP_Geometric(np.where(wc>0,wc,np.inf));cum,_=M.find_costs([i]);b=None
        for p,s,c in pos:
            if min(s,p['L']-s)<(.8,.55,.42,.42)[lv]:
                if p['L']>2:continue
            if drv and (hid or p is drv['p'] and abs(s-drv['s'])<drv['w']/2+.75):continue
            q=None
            for e in(.7,.9,1.1,1.5):
                t=W.ij(c[0]-p['o'][0]*e,c[1]-p['o'][1]*e)
                if W.ok(*t) and np.isfinite(cum[t]):q=t;break
            if q is None:continue
            D=strip(p,c,1.1,ev,(-2.4,-1.8,-1.2,-.6,0,.6,1.2));sc=cum[q]*.2*.085+2.6*(1-D)+outside(p,c,1.1)
            if strip(p,c,1.0,sf,(-.6,-.3,0,.3,.6))>.03:sc+=9
            if drv and p is drv['p'] and abs(abs(s-drv['s'])-drv['w']/2-.95)<.3:sc-=.9
            if b is None or sc<b[0]:b=(sc,p,s,c,q,D,i,M,d)
        if b and (bestd is None or b[0]+(.8 if d[8] in(49,) else 0)<bestd[0]):bestd=b
    alone=False
    if bestd is None:
        for d in hd:
            for p in fr:
                v=(d[0]-p['a'][0],d[1]-p['a'][1]);u=v[0]*p['t'][0]+v[1]*p['t'][1];e=v[0]*p['o'][0]+v[1]*p['o'][1]
                if -1.7<e<.8 and .3<u<p['L']-.3 and d[2]*p['o'][0]+d[3]*p['o'][1]>.5:return dict(res,drv=drv,direct=True,door=d,new=new,shp=[q.exterior.coords[:-1] for q in shp])
    if bestd is None and drv:                                    # only the drive opens to the street
        for d in hd:
            for e in((.9,1.1,.7,1.4,.6) if lv<2 else (.9,.6,.45,.35,.25,1.2,1.6)):
                q=W.ij(d[0]+d[2]*e,d[1]+d[3]*e)
                if W.ok(*q) and wc[q]>0 and sight(d,.3,e):
                    M=MCP_Geometric(np.where(wc>0,wc,np.inf));cum,_=M.find_costs([q]);t=W.ij(drv['c'][0]-drv['p']['o'][0]*1.3,drv['c'][1]-drv['p']['o'][1]*1.3)
                    if W.ok(*t) and np.isfinite(cum[t]):bestd=(0,drv['p'],drv['s'],drv['c'],t,1,q,M,d);alone=True
                    break
            if bestd:break
    if bestd is None:return dict(res,drv=drv,fail='no way to the door',door=hd[0],new=new,shp=[q.exterior.coords[:-1] for q in shp])
    sc,p,s,c,q,D,i,M,d=bestd;ver=None;new=d if cands else None
    def wallrun(d,hw):
        for u in np.linspace(-hw,hw,9):
            a=W.ij(d[0]-d[2]*.55-d[3]*u,d[1]-d[3]*.55+d[2]*u)
            if not W.ok(*a) or W.top[a]<215:return False
            b=W.ij(d[0]+d[2]*.45-d[3]*u,d[1]+d[3]*.45+d[2]*u)
            if not W.ok(*b) or bl[b]:return False
        return True
    def eave(d,hw):
        v=[]
        for u in np.linspace(-hw,hw,5):
            t=[W.top[W.ij(d[0]+d[2]*e-d[3]*u,d[1]+d[3]*e+d[2]*u)]/100 for e in(.2,.35,.5)];t=[q for q in t if q>1.2];v.append(min(t)-.22 if t else W.top[W.ij(d[0]-d[2]*.3-d[3]*u,d[1]-d[3]*.3+d[2]*u)]/100-.12)
        return float(min(v))
    def boxat(d,hw,dp,e0=.04):
        f=lambda u,e:(d[0]+d[2]*e-d[3]*u,d[1]+d[3]*e+d[2]*u);return Polygon([f(-hw,e0),f(hw,e0),f(hw,dp),f(-hw,dp)])
    dg=LineString(drv['line']).buffer(drv['w']/2+.2,cap_style=2) if drv else None
    def fits(d,hw,dp):
        b=boxat(d,hw,dp,.3)
        if not g.buffer(-.55).contains(b) or not wallrun(d,hw):return False
        if dg is not None and dg.intersects(b):return False
        if pg is not None and pg.intersects(b):return False
        if any(b.buffer(t[2]+.12).contains(Point(t[0],t[1])) for t in tr):return False
        return not (hard[W.fill(b)>0]).any()
    vr=random.Random('v'+r['id']);alt=d[9] if d[9]==d[9] else .1
    stair=stc.get((d[0],d[1]))
    if d[8]!=49 and lv<2 and not alone and not stair:
        z=vr.random();ev_=None
        if z<.52:
            for hw,dp in sorted([(vr.uniform(1.2,2.3),vr.uniform(1.4,2.3)) for _ in range(5)],key=lambda t:-t[0]*t[1])+[(1.05,1.25)]:
                if fits(d,hw,dp) and eave(d,hw)>2.28:ver=dict(k='v',hw=round(hw,2),d=round(dp,2),H=round(eave(d,hw),2));break
        if ver is None and z<.86:
            hw=d[4]/2+vr.uniform(.22,.5)
            if eave(d,hw)>2.3 and fits(d,hw,.8):ver=dict(k='c',hw=round(hw,2),d=round(vr.uniform(.85,1.25),2),H=round(eave(d,hw),2))
    if ver and ver['k']=='v':
        vb=W.fill(boxat(d,ver['hw']+.02,ver['d']))>0;w2=np.where(cv2.dilate(vb.astype(np.uint8),disk(.4))>0,-1,wc);i2=None
        for e in(.62,.8,.5,1.):
            t=W.ij(d[0]+d[2]*(ver['d']+e),d[1]+d[3]*(ver['d']+e))
            if W.ok(*t) and wc[t]>0:i2=t;w2[t]=wc[t];break
        ok2=False
        if i2 is not None:
            M2=MCP_Geometric(np.where(w2>0,w2,np.inf));cum2,_=M2.find_costs([i2])
            if np.isfinite(cum2[q]):M=M2;ok2=True;wss=(wss>0)|(w2<0);wss[i2]=0;wss=wss.astype(np.uint8)
        if not ok2:ver=None
    tb=[W.xz(*t) for t in M.traceback(q)][::-1];pl=simplify(tb,wss,W)
    line=[c]+[t for t in pl if math.dist(t,c)>.6];dd=(d[0]+d[2]*.05,d[1]+d[3]*.05)
    while not stair and len(line)>1 and math.dist(line[-1],dd)<.75:line.pop()
    if ver and ver['k']=='v':
        dd=(d[0]+d[2]*ver['d'],d[1]+d[3]*ver['d']);a=(d[0]+d[2]*(ver['d']+.7),d[1]+d[3]*(ver['d']+.7))
        while len(line)>1 and math.dist(line[-1],dd)<.8:line.pop()
    else:a=(d[0]+d[2]*.85,d[1]+d[3]*.85)
    if not stair:line+= [a,dd] if math.dist(line[-1],a)>.25 else [dd]
    elif math.dist(line[-1],stair[0][0])>.12:line.append(tuple(map(float,stair[0][0])))
    # further dwellings on the same plot join the same net of paths
    more=[];net=W.fill(LineString(line).buffer(.4))
    if drv:net|=W.fill(LineString(drv['line']).buffer(.8,cap_style=2))
    mh=[HB[int(k)] for k in HBT.query(g) if HB[int(k)]['g'].representative_point().within(g)]
    for b in mh:
        if b['g'].distance(Point(d[0],d[1]))<.9 or len(mh)<2:continue
        for e_ in sorted([t for t in near if t[7]=='h' and t[9]<1.7 and b['g'].distance(Point(t[0],t[1]))<.9],key=lambda t:t[8]):
            t=next((t for t in (W.ij(e_[0]+e_[2]*e,e_[1]+e_[3]*e) for e in(.9,.7,1.1,.55)) if W.ok(*t) and wc[t]>0),None)
            if t is None:continue
            M3=MCP_Geometric(np.where(wc>0,wc,np.inf));cum3,_=M3.find_costs([t]);y=np.where(net>0,cum3,np.inf);k=np.unravel_index(np.argmin(y),y.shape)
            if not np.isfinite(y[k]):continue
            l3=simplify([W.xz(*t) for t in M3.traceback(k)][::-1],wss,W);more.append([tuple(map(float,t)) for t in l3]+[(e_[0]+e_[2]*.05,e_[1]+e_[3]*.05)]);net|=W.fill(LineString(l3).buffer(.4)) if len(l3)>1 else 0;break
    res.update(drv=drv,ver=ver,more=more,walk=dict(out=reach(p,c),p=p,s=s,c=c,w=rng.choice([1.0,1.05,1.1,1.2]) if alone or min(s,p['L']-s)>.72 else round(max(.72,2*min(s,p['L']-s)-.12),2),line=line,stair=stair[0] if stair else None,step=stair[1] if stair else None,D=round(float(D),2),sc=round(float(sc),2),alone=alone),door=d,new=new,shp=[t.exterior.coords[:-1] for t in shp],seen=len(seen),others=[t for t in hd if t is not d])
    return res
def outfield(r,c,m,wide):
    "costs of moving outside the plot: paved ground is cheap, walls and sheds are closed"
    W=Win(Point(*c).buffer(m),0.);rf=(W.top>100).astype(np.uint8);bl=cv2.erode(rf,disk(.62));bx=box(c[0]-m,c[1]-m,c[0]+m,c[1]+m)
    for T,L,o_ in((WT,WL,2),(SWT,SW,0)):
        for i in T.query(bx):w=L[int(i)];(a,b),(c_,d_)=W.ij(w[o_],w[o_+1]),W.ij(w[o_+2],w[o_+3]);cv2.line(bl,(b,a),(d_,c_),1,1)
    for i in POT.query(bx):
        a=W.ij(PO[int(i)][0],PO[int(i)][1])
        if W.ok(*a):cv2.circle(bl,(a[1],a[0]),int(PO[int(i)][2]*5+.5),1,-1)
    sh=np.zeros(W.sh,np.uint8)
    for i in GST.query(bx):sh|=W.fill(GS[int(i)][1])
    own=W.fill(r['g']);ob=((cv2.dilate(bl,disk(wide))>0)|(own>0));tr=np.zeros(W.sh,np.uint8)
    for k in TT.query(bx):
        i=W.ij(TR[int(k)][0],TR[int(k)][1])
        if W.ok(*i):cv2.circle(tr,(i[1],i[0]),int(wide*5),1,-1)
    oth=np.zeros(W.sh,np.uint8)
    for k in _RT.query(bx):oth|=W.fill(R[int(k)]['g'])
    I,Jj=np.indices(W.sh);x,z=W.xz(I,Jj);kk=KD[np.clip(((1523.4-z)/.6).astype(int),0,3411),np.clip(((x+523.2)/.6).astype(int),0,3411)];road=((kk==1)|(kk==3))&(oth==0)&(own==0);nc_,lb_,st_,_=cv2.connectedComponentsWithStats(road.astype(np.uint8),connectivity=4);road&=np.isin(lb_,[i for i in range(1,nc_) if st_[i,4]>1100]);cost=np.where(ob,-1,1+5*(1-W.ev)+(tr>0)*20.+(oth>0)*1.2+(cv2.dilate(sh,disk(wide*.8))>0)*30.)
    return W,ob,tr,road,cost
def corridor(q):
    r=R[q['n']];t=q.get('drv') or q.get('walk')
    if not t:return None
    p,c=t['p'],t['c'];wide=1.2 if q.get('drv') else .6;W,ob,tr,road,cost=outfield(r,c,62,wide)
    for e in(.7,1.,1.5,2.):
        s=W.ij(c[0]+p['o'][0]*e,c[1]+p['o'][1]*e)
        if W.ok(*s) and cost[s]>0:break
    else:return None
    M=MCP_Geometric(np.where(cost>0,cost,np.inf));cum,_=M.find_costs([s]);y=np.where(road,cum,np.inf);k=np.unravel_index(np.argmin(y),y.shape)
    if not np.isfinite(y[k]):return None
    l=[W.xz(*v) for v in M.traceback(k)];l=simplify(l,(ob|(tr>0)).astype(np.uint8),W);return dict(n=q['n'],line=[c]+[tuple(map(float,v)) for v in l],w=wide*2)
def needs(q):
    t=q.get('walk') or q.get('drv')
    return bool(t) and t['p']['lab'][0]!='r'
if __name__=='__main__':
    SH=sheds();allsheds(SH);jobs=[(n,SH.get(n,[])) for n in range(len(R)) if R[n]['old']<=.2]
    print('walls',len(WL),'plots',len(R),'left to the hand-made village green',len(R)-len(jobs),'sheds from the photo',sum(len(v) for v in SH.values()),'vans',sum(b['van'] for v in SH.values() for b in v))
    with Pool(8) as P:Q=P.map(one,jobs,chunksize=8)
    with Pool(8) as P:CO=[c for c in P.map(corridor,[q for q in Q if needs(q)]) if c]
    # a car needs a lane: a footpath between the houses gets a wicket only
    bad=[];GT_=[(q['n'],q[k]) for q in Q for k in('walk','drv') if q.get(k)];GP=STRtree([Point(*t['c']) for _,t in GT_])
    for c in CO:
        if c['w']<2:continue
        l=LineString(c['line']);b_=l.buffer(1.15);W=Win(b_,1.);m=W.fill(b_)>0;D=float(W.ev[m].mean());hit=0
        for i in GP.query(l.buffer(4)):
            n_,t=GT_[int(i)]
            if n_==c['n']:continue
            for e in(-1,1):hit+=l.distance(Point(t['c'][0]+t['p']['t'][0]*e*(t['w']/2+.1),t['c'][1]+t['p']['t'][1]*e*(t['w']/2+.1)))<1.0
        if D<.36 or hit:bad.append((c['n'],R[c['n']]['adr'],round(D,2),hit))
    print('back plots without a lane for cars',len(bad),bad[:20]);NODRIVE|={b[0] for b in bad}
    if bad:
        N=dict((n,one((n,SH.get(n,[])))) for n in NODRIVE);Q=[N.get(q['n'],q) for q in Q]
        with Pool(8) as P:CO=[c for c in P.map(corridor,[q for q in Q if needs(q)]) if c]
    have={c['n'] for c in CO};fail=[q for q in Q if needs(q) and q['n'] not in have]
    for q in fail:print('no way over other land to',R[q['n']]['adr'],'drive' if q.get('drv') else 'walk')
    pickle.dump(dict(Q=Q,SH=dict(SH),CO=CO),open('plan1.pkl','wb'));print('ways over other land',len(CO),'of',sum(needs(q) for q in Q));c=collections.Counter(q.get('fail','ok') for q in Q);print(c,collections.Counter(q['lv'] for q in Q),'driveways',sum(1 for q in Q if q.get('drv')),'of them to a garage gate',sum(1 for q in Q if q.get('drv') and q['drv']['gar']),'doors added',sum(1 for q in Q if q.get('new')),'verandas',sum(1 for q in Q if q.get('ver') and q['ver']['k']=='v'),'canopies',sum(1 for q in Q if q.get('ver') and q['ver']['k']=='c'),'paths to second houses',sum(len(q.get('more',[])) for q in Q))
    for q in Q:
        if q.get('fail'):print(q['fail'],R[q['n']]['adr'],[round(v) for v in R[q['n']]['g'].centroid.coords[0]],q['note'])
