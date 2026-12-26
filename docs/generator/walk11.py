"""What the walk videos of 12.2026 show along their route: house colours, windows of the walls that were visible, fences, gates, hedges, small things.
Pictures are a visual reference only. Positions: survey (LoD2, cadastre) plus stations measured in the frames (vid/fit.py, vid/ann.py)."""
from sites10 import *
import plants as PL
from front import Front
from walkdata import *
from platform11 import platform
from station11 import station_extras
from small11 import small_things
import kita11 as K11
import dimi11 as D11
corner=K11.corner;dimitroff=D11.dimitroff;crossing=D11.crossing;waldheim=D11.waldheim
SRC='Видео прогулки 12.2026';_F={};BY={b['id'][-4:]:i for i,b in enumerate(B)};KNOWN=[]
def fr(k):
    if k not in _F:n=STREETS[k];_F[k]=Front(pts=n[0]) if isinstance(n[0],list) else Front(*n)
    return _F[k]
# ---------- fences: pattern, metres per picture, tint, height, post colour, post size, panel, height of the kerb or low wall below, its colour, material, thickness
C1=(150,148,142);AN=(54,60,66)
KN=dict(mesh=('matA',2.5,None,1.05,AN,.06,2.5,.10,C1,CONC,.08),matg=('mat',2.5,None,1.25,(38,74,58),.06,2.5,0,C1,CONC,.08),chain=('chain',2.5,(150,156,150),1.35,(84,92,86),.05,2.7,0,C1,CONC,.1),
 grid=('wire',2.4,(120,124,124),1.05,(60,64,66),.05,2.5,.12,C1,CONC,.08),wire=('wire',2.3,(122,104,92),1.05,(112,98,88),.05,2.3,.32,(132,130,124),CONC,.16),
 picket=('white',2.5,(112,100,88),1.05,(96,84,74),.09,2.5,0,C1,CONC,.1),pdark=('white',2.5,(66,58,54),1.1,(58,50,46),.09,2.5,0,C1,CONC,.1),pbrown=('white',2.5,(150,104,68),1.05,(110,78,52),.09,2.5,0,C1,CONC,.1),pblue=('white',2.5,(58,104,186),.85,(52,92,170),.08,2.5,0,C1,CONC,.1),pblack=('white',2.5,(54,54,56),1.15,(48,48,50),.08,2.5,0,C1,CONC,.1),pgrey=('white',2.5,(140,140,136),1.05,(120,118,112),.09,2.5,0,C1,CONC,.1),
 boards=('boards',2.5,None,1.7,(96,72,52),.10,2.5,0,C1,CONC,.1),boardr=('boards',2.5,(255,196,176),1.35,(150,96,80),.10,2.2,.08,C1,CONC,.1),low=('boards',2.5,(196,206,160),.95,(104,92,62),.10,2.4,.12,C1,CONC,.14),
 jaeger=('jaeger',2.5,None,1.05,(104,76,52),.08,2.5,0,C1,CONC,.1),jold=('jaeger',2.5,(196,196,168),1.45,(104,92,70),.09,2.5,0,C1,CONC,.1),
 bars=('rail',2.0,(66,70,74),1.1,(46,50,54),.07,2.0,.10,C1,CONC,.12),flat=('rail',1.5,(74,80,88),1.05,(62,68,76),.09,2.3,.10,C1,CONC,.12),galv=('rail',2.0,(236,240,242),1.0,(168,172,174),.06,2.4,0,C1,CONC,.1),
 arch=('arch',2.5,(58,62,64),1.2,(48,52,54),.07,2.5,.30,(150,92,76),BRICK,.22),archk=('arch',2.5,(58,62,64),1.2,(48,52,54),.07,2.5,.12,C1,CONC,.12),gatea=('arch',4.,(50,52,54),1.75,(46,48,50),.08,2.0,0,C1,CONC,.1),
 arcs=('arcs',2.2,(30,66,54),1.1,(24,54,46),.09,2.3,.05,C1,CONC,.1),hslat=('hslat',2.4,(92,50,44),1.2,(82,42,38),.16,2.35,.12,(150,122,104),CONC,.16),iron=('iron',2.4,(170,150,140),1.1,(66,60,56),.06,2.3,.10,C1,CONC,.12),
 wood=('slats',2.5,(210,180,150),1.6,(84,66,50),.10,2.0,0,C1,CONC,.1),greys=('slats',2.5,(255,255,250),1.6,(120,112,104),.10,2.0,0,C1,CONC,.1))
KN.update(galvg=('wire',2.3,(176,182,186),1.9,(168,174,178),.08,2.4,0,C1,CONC,.1),blue=('wire',2.3,(44,74,190),1.9,(38,66,180),.08,2.5,0,C1,CONC,.1))
def run(W,a,b,kind,h=None,tint=None,post=None,psz=None,step=None,kh=None,kc=None,km=None,kw=None,ends=True):
    P=KN[kind];pat,pw=P[:2];tint,h,post,psz,step,kh,kc,km,kw=[v if v is not None else q for v,q in zip((tint,h,post,psz,step,kh,kc,km,kw),P[2:])];a,b=np.array(a,float),np.array(b,float);L=float(np.linalg.norm(b-a))
    if L<.25:return
    n=max(1,round(L/step));r=(b-a)/L;N=np.array((r[1],0,-r[0]));an=math.atan2(-r[1],r[0]);u0,v0,u1,v1=AD.FU[pat];k=1. if pat in('arch','arcs','wire') else min(1.,L/n/pw);u1=u0+(u1-u0)*k;tint=tint or (255,255,255);wood=pat in('white','boards','jaeger','slats','hslat')
    for i in range(n):
        p,q=a+r*L*i/n,a+r*L*(i+1)/n;y0,y1=ground(*p)+.02,ground(*q)+.02
        W.poly([(p[0],y0+kh,p[1]),(q[0],y1+kh,q[1]),(q[0],y1+h,q[1]),(p[0],y0+h,p[1])],[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],tint,FENCE,3,N)
        if ends or i:W.box((p[0],y0+(h+.06)/2-.1,p[1]),an,(psz,h+.26,psz),post,PLANK if wood else SEMI,1)
        if kh>.02:kerb_(W,p,q,y0,y1,kh,kw,kc,km,an)
        W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(min(y0,y1)-.4),float(max(y0,y1)+h)))
    if ends:W.box((b[0],ground(*b)+(h+.06)/2-.08,b[1]),an,(psz,h+.26,psz),post,PLANK if wood else SEMI,1)
    W.st['seen fence m']+=L
def kerb_(W,p,q,y0,y1,kh,kw,col,mat,an):
    """low wall or kerb that follows the ground"""
    m=(p+q)/2;l=math.dist(p,q);W.box((m[0],(y0+y1)/2+kh/2-.12,m[1]),an,(l+.01,kh+.24+abs(y1-y0),kw),col,mat,0)
def louvre(W,a,b,h=1.95):
    """closed wooden screen: planks, thick posts, open row of short bars at the top"""
    a,b=np.array(a,float),np.array(b,float);L=float(np.linalg.norm(b-a));n=max(1,round(L/2.0));r=(b-a)/L;an=math.atan2(-r[1],r[0]);N=np.array((r[1],0,-r[0]));u0,v0,u1,v1=AD.FU['rail']
    for i in range(n):
        p,q=a+r*L*i/n,a+r*L*(i+1)/n;m=(p+q)/2;y=min(ground(*p),ground(*q));l=L/n
        for j in range(8):W.box((m[0],y+.10+(j+.5)*.195,m[1]),an,(l-.10,.19,.03),[(196,196,92),(190,182,88),(184,166,88),(178,150,88),(172,140,86),(168,134,84),(166,130,84),(166,130,84)][j],PLANK,0)
        W.poly([(p[0],y+1.66,p[1]),(q[0],y+1.66,q[1]),(q[0],y+h-.03,q[1]),(p[0],y+h-.03,p[1])],[(u0,v1),(u1,v1),(u1,v0+.03),(u0,v0+.03)],(160,120,80),FENCE,3,N);W.box((m[0],y+h-.02,m[1]),an,(l,.05,.07),(176,140,90),PLANK,1);W.box((p[0],y+h/2,p[1]),an,(.12,h+.3,.12),(158,84,52),PLANK,0)
        W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(y-.4),float(y+h)))
    W.box((b[0],ground(*b)+h/2,b[1]),an,(.12,h+.3,.12),(158,84,52),PLANK,0);W.st['seen fence m']+=L
def oldboards(W,a,b,h=1.5,new=False):
    """weathered grey boards lying between square concrete posts"""
    a,b=np.array(a,float),np.array(b,float);L=float(np.linalg.norm(b-a));n=max(1,round(L/2.35));r=(b-a)/L;an=math.atan2(-r[1],r[0]);C=((150,148,138),(134,132,122),(160,156,146),(142,138,126),(126,122,112),(154,152,144)) if not new else ((166,124,82),(150,110,72),(176,134,92),(158,116,76),(144,104,68),(170,128,86))
    for i in range(n):
        p,q=a+r*L*i/n,a+r*L*(i+1)/n;m=(p+q)/2;y=min(ground(*p),ground(*q));k=round(h/.21)
        for j in range(k):W.box((m[0],y+.05+(j+.5)*h/k,m[1]),an,(L/n-.12,h/k-.012,.035),C[(i*5+j*3)%6],PLANK,0)
        W.box((p[0],y+(h+.12)/2-.1,p[1]),an,(.12,h+.32,.12),(164,162,154),CONC,0);W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(y-.4),float(y+h)))
    W.box((b[0],ground(*b)+(h+.12)/2-.1,b[1]),an,(.12,h+.32,.12),(164,162,154),CONC,0);W.st['seen fence m']+=L
def gabion(W,a,b,h=1.8,th=.25,col=(128,130,130)):
    """stones in a wire cage"""
    a,b=np.array(a,float),np.array(b,float);L=float(np.linalg.norm(b-a));n=max(1,round(L/2.0));r=(b-a)/L;an=math.atan2(-r[1],r[0]);N=np.array((r[1],0,-r[0]));u0,v0,u1,v1=AD.FU['matA'];o=np.array((N[0],N[2]))
    for i in range(n):
        p,q=a+r*L*i/n,a+r*L*(i+1)/n;m=(p+q)/2;y=min(ground(*p),ground(*q));W.box((m[0],y+h/2-.1,m[1]),an,(L/n,h+.2,th),col,GRAVEL,0,'',4.)
        for k in range(1,4):r_=p+(q-p)*k/4;[W.box((r_[0]+o[0]*s*(th/2+.01),y+h/2,r_[1]+o[1]*s*(th/2+.01)),an,(.012,h,.012),(150,156,160),GALV,1) for s in(1,-1)]
        W.box((p[0],y+h/2,p[1]),an,(.06,h+.12,th+.05),(120,124,128),GALV,1);W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(y-.4),float(y+h)))
    W.st['seen fence m']+=L
def pvc(W,a,b,h=1.8,col=(150,154,156)):
    """bar mat fence woven with plastic strips"""
    a,b=np.array(a,float),np.array(b,float);L=float(np.linalg.norm(b-a));n=max(1,round(L/2.5));r=(b-a)/L;an=math.atan2(-r[1],r[0]);N=np.array((r[1],0,-r[0]));u0,v0,u1,v1=AD.FU['matA']
    for i in range(n):
        p,q=a+r*L*i/n,a+r*L*(i+1)/n;m=(p+q)/2;y=min(ground(*p),ground(*q))
        for j in range(9):k=1. if j%3 else .9;W.box((m[0],y+.05+(j+.5)*h/9.2,m[1]),an,(L/n-.05,h/9.2-.006,.012),tuple(c*k for c in col),SEMI,1)
        for k in range(1,5):r_=p+(q-p)*k/5;W.box((r_[0],y+h/2+.02,r_[1]),an,(.012,h,.022),(120,124,128),SEMI,1)
        W.box((p[0],y+h/2,p[1]),an,(.06,h+.2,.06),(96,100,104),SEMI,1);W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(y-.4),float(y+h)))
    W.st['seen fence m']+=L
def band(W,a,b,h=1.85,col=(24,88,70)):
    """wire fence whose upper half is covered with a green sheet"""
    run(W,a,b,'chain',h=h,tint=(96,132,112),post=(30,74,58),psz=.08);a,b=np.array(a,float),np.array(b,float);L=float(np.linalg.norm(b-a));n=max(1,round(L/2.7));r=(b-a)/L;an=math.atan2(-r[1],r[0])
    for i in range(n):p,q=a+r*L*i/n,a+r*L*(i+1)/n;m=(p+q)/2;y=(ground(*p)+ground(*q))/2;W.box((m[0],y+h*.74,m[1]),an,(L/n-.03,h*.50,.012),tuple(c*(1.-.06*(i%2)) for c in col),SEMI,0)
def split(W,a,b,h=1.15,col=(128,112,92)):
    """three split rails between posts"""
    a,b=np.array(a,float),np.array(b,float);L=float(np.linalg.norm(b-a));n=max(1,round(L/2.6));r=(b-a)/L;an=math.atan2(-r[1],r[0])
    for i in range(n+1):
        p=a+r*L*i/n;y=ground(*p);W.box((p[0],y+h/2-.05,p[1]),an,(.13,h+.3,.13),col,PLANK,0)
        if i<n:
            q=a+r*L*(i+1)/n;m=(p+q)/2;y=(y+ground(*q))/2
            for k,f in enumerate((.28,.58,.90)):W.box((m[0],y+h*f,m[1]),an,(L/n,.10,.06),tuple(c*(1.06-.05*k) for c in col),PLANK,0)
            W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(y-.4),float(y+h)))
    W.st['seen fence m']+=L
SOLID=dict(oldb=oldboards,louvre=louvre,gabion=gabion,pvc=pvc,band=band,split=split)
PIER=dict(brick=((166,92,70),BRICK),brown=((140,92,78),BRICK),dbrown=((112,74,66),BRICK),stone=((226,218,200),SETT),white=((226,222,212),PLASTER),grey=((150,146,138),SETT),yellow=((206,170,112),CLINKER),conc=((168,164,156),CONC))
def pier(W,p,an,h,kind='brick',w=.36,cap=True,d=None):
    c,m=PIER[kind];x,z=p;y=ground(x,z);d=d or w;W.box((x,y+h/2-.12,z),an,(w,h+.24,d),c,m,0)
    if cap:W.box((x,y+h+.03,z),an,(w+.09,.07,d+.09),(172,168,160),CONC,0)
    W.wall([(x+math.cos(an)*i*w/2+math.sin(an)*j*d/2,z-math.sin(an)*i*w/2+math.cos(an)*j*d/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],y-.4,y+h)
def along(F,sd,s0,s1,off=0.):return F.poly(sd,s0,s1,off)
def heading(F,sd,s):a,b=F(sd,s-.4),F(sd,s+.4);r=nrm(b-a);return math.atan2(-r[1],r[0])
# ---------- walls: openings by compass direction of the wall; u from the left edge seen from outside (negative: from the right), y = centre above the ground
def soft(c,k=.20):g=.30*c[0]+.59*c[1]+.11*c[2];return tuple(v+(g-v)*k for v in c)
def paint(W,f,y0,y1,col,mat,o=.012,u0=0.,u1=None):
    """part of a wall in another colour; follows the slope of a gable"""
    u1=f['L'] if u1 is None else u1;S=sorted({u0,u1,*[float(t-f['u0']) for t in f['ts'] if u0<t-f['u0']<u1]});top=[min(f['g']+y1,float(np.interp(f['u0']+s,f['ts'],f['tops']))) for s in S];k=[i for i,v in enumerate(top) if v>f['g']+y0+.03]
    if len(k)<2:return
    S=[S[i] for i in k];top=[top[i] for i in k];q=[f['pt'](f['u0']+s)+f['n']*o for s in S];wallpoly(W,np.array([q[0]+Y*(f['g']+y0),q[-1]+Y*(f['g']+y0)]+[p+Y*(t-.02) for p,t in zip(q[::-1],top[::-1])]),f['n'],col,mat)
def detail(W,f,T,sp,R=()):
    F=Fa(f,f['g']);U=lambda u:F.L+u if u<0 else u
    for it in T:
        k=it[0]
        if not isinstance(k,str):
            u,y,w,h,c=U(it[0]),*it[1:5];u=float(np.clip(u,w/2+.06,F.L-w/2-.06))
            if c in(40,41,42,43,52,53,54,49):f['door']=True;F.win(W,u,y,w,h,c,False);step(W,F.P(u,-f['g']+f['g'],.5)*np.array((1,0,1)),F.a,w+.5,1.,F.y0+y-h/2,(158,154,146))
            else:F.win(W,u,y,w,h,c,not(len(it)>5 and it[5]==0))
        elif k=='slab':_,a,b,y0,y1,col,mat=it;F.slab(W,U(a),U(b) if b else F.L,y0,y1,col,mat,.035)
        elif k=='paint':paint(W,f,it[1],it[2],soft(it[3]),*it[4:])
        elif k=='box':_,u,y,o,s,col,mat=it;F.box(W,U(u),y,o,s,col,mat)
        elif k=='sign':_,u,y,w,h,s=it;F.sign(W,U(u),y,w,h,s,.06,3)
        elif k=='surr':_,u,y,w,h,col=it;surround(W,F,U(u),y,w,h,col,.11,.2)
        elif k=='timber':half_timber(W,F,it[1])
        elif k=='gab':gab(W,R,F,U(it[1]),*it[2:7],(soft((it[7] if len(it)>7 else sp['wall'])[0]),PLASTER),*it[8:])
        elif k=='arch':archwin(W,F,U(it[1]),*it[2:],wall=soft(sp['wall'][0]))
        elif k=='shop':shopfront(W,F,U(it[1]),U(it[2]),*it[3:])
        elif k=='balcony':balcony(W,F,U(it[1]),U(it[2]),*it[3:])
        elif k=='vsign':
            _,u,y,w_,h_,q=it;u=U(u);a0,b0,a1,b1=SGN[q];c=F.P(u,y,.06);T_=F.T;W.poly([c-T_*w_/2-Y*h_/2,c-T_*w_/2+Y*h_/2,c+T_*w_/2+Y*h_/2,c+T_*w_/2-Y*h_/2],[(a0,b0),(a1,b0),(a1,b1),(a0,b1)],(255,255,255),37,3,F.n)
        elif k=='panels':panels(W,F,U(it[1]),F.L if it[2] is None else U(it[2]),*it[3:])
        elif k=='block':block_front(W,F,*it[1:])
        elif k=='garage':
            n_,cs=it[1:];w_=F.L/n_
            for i in range(n_):F.slab(W,i*w_+.17,(i+1)*w_-.17,.03,2.12,soft(cs[i%len(cs)],.3),SHEET,.02);F.box(W,(i+.5)*w_,1.02,.045,(.22,.05,.04),(40,40,42),SEMI,1)
        elif k=='rail':railing(W,F.P(U(it[1]),it[3],it[4]),F.P(U(it[2]),it[3],it[4]),*it[5:])
        elif k=='terrace':terrace(W,F,U(it[1]),U(it[2]),*it[3:])
        elif k=='canopy':_,u,y,w,d,col=it;F.box(W,U(u),y,d/2,(w,.12,d),col,SEMI);[F.box(W,U(u)+s*(w/2-.08),y/2-.03,d-.1,(.09,y-.06,.09),col,SEMI,1) for s in(-1,1)]
    f['known']=True
def roof_at(R,F,u,y):
    """how far behind the wall the main roof reaches the height y (above the floor), and its slope"""
    n=F.n;p=F.P(u,y);best=None
    for r in R:
        N=r.n if r.n[1]>0 else -r.n
        if N[1]>.97 or nrm(np.array((N[0],0,N[2])))@n<.8:continue
        d=-((r.P[0]-p)@N)/(n@N)                                                   # p - n*d lies on the plane
        A=(r.P-p)@F.T
        if A.min()-.5<0<A.max()+.5 and d>-.3 and (best is None or d<best):best=d
    return best
def gab(W,R,F,u,w,y0,yw,yr,wins=(),wall=None,depth=None,o=.03,over=.28,roof=None):
    """gable standing on the wall: wall w wide up to yw, ridge at yr, its roof runs back into the main roof"""
    wall=wall or ((236,236,232),PLASTER);d=roof_at(R,F,u,yr) if depth is None else depth;d=2.5 if d is None else max(.8,d+.25);a,b=u-w/2,u+w/2;q=[F.P(a,y0,o),F.P(b,y0,o),F.P(b,yw,o),F.P(u,yr,o),F.P(a,yw,o)];wallpoly(W,np.array(q),F.n,*wall);sl=(yr-yw)/(w/2);ds=roof_at(R,F,u,yw) if depth is None else d;ds=d if ds is None else max(.3,ds+.2)
    if depth:wallpoly(W,np.array([F.P(a,yw-.05,-d+.03),F.P(b,yw-.05,-d+.03),F.P(u,yr,-d+.03)]),-F.n,*wall)
    for x,s in((a,-1),(b,1)):wallpoly(W,np.array([F.P(x,y0,o),F.P(x,yw,o),F.P(x,yw,-ds),F.P(x,y0,-ds)]),F.T*s,*wall)
    m,c=roof or (20,(128,)*3)
    for s in(-1,1):
        e=u+s*(w/2+over);ye=yw-over*sl;P=[F.P(e,ye+.10,o+over),F.P(u,yr+.10,o+over),F.P(u,yr+.10,-d),F.P(e,ye+.10,-d)];n=nrm(np.cross(P[1]-P[0],P[2]-P[1]));n=n if n[1]>0 else -n;ln=np.linalg.norm(P[1]-P[0]);D=d+o+over;V=outward(P,n);uv={0:(0,0),1:(0,ln/2.2),2:(D/2.2,ln/2.2),3:(D/2.2,0)};ix=[next(i for i in range(4) if np.allclose(v,P[i])) for v in V];W.poly(V,[uv[i] for i in ix],c,m,0,n)
        W.poly(outward([v-Y*.11 for v in P],-n),[(0,0)]*4,(92,70,58),PLANK,0,-n);p0,p1=P[0]+F.n*.012,P[1]+F.n*.012;W.poly(outward([p0-Y*.13,p1-Y*.13,p1+Y*.015,p0+Y*.015],F.n),[(0,0),(1,0),(1,.1),(0,.1)],(84,60,50),PLANK,0,F.n)
        g0,g1=P[0],P[3];W.poly(outward([g0-Y*.12,g1-Y*.12,g1+Y*.01,g0+Y*.01],F.T*s),[(0,0),(1,0),(1,.1),(0,.1)],(84,60,50),PLANK,1,F.T*s)
    F2=Fa(F.f,F.y0);F2.P=lambda u_,y,o_=0.:F.P(u_,y,o_+o)
    for v in wins:archwin(W,F2,u+v[1],*v[2:],wall=wall[0]) if v[0]=='arch' else F2.win(W,u+v[0],*v[1:])
    W.st['gables seen']+=1
def archwin(W,F,u,y,w,h,cell=3,wall=(236,236,232),rise=None):
    """window whose upper corners are closed by the wall in an arc"""
    F.win(W,u,y,w,h,cell);r=min(rise or w*.42,h*.5);n=6
    for s in(-1,1):
        A=[(math.sin(i/n*math.pi/2)*w/2,h/2-r+math.cos(i/n*math.pi/2)*r) for i in range(n+1)]
        for (x0,y0),(x1,y1) in zip(A,A[1:]):W.poly(outward([F.P(u+s*x0,y+y0,.03),F.P(u+s*x1,y+y1,.03),F.P(u+s*x1,y+h/2+.04,.03),F.P(u+s*x0,y+h/2+.04,.03)],F.n),[(0,0)]*4,wall,PLASTER,1,F.n)
def shopfront(W,F,u0,u1,h,n,door=None,sill_=.32,tr=.55,frame=(236,238,238),lit=27):
    """joined shop windows with fanlights in white frames, the door goes down to the floor"""
    w=(u1-u0)/n
    F.slab(W,u0-.05,u1+.05,.02,sill_-.02,frame,SEMI,.03)
    for i in range(n):
        u=u0+(i+.5)*w;b=.04 if i==door else sill_;F.win(W,u,(b+h-tr)/2,w-.02,h-tr-b,28 if i==door and w<1.3 else lit,False,.036 if i==door else .012);F.win(W,u,h-tr/2,w-.02,tr-.03,lit,False,.012)
def railing(W,p,q,kind='panel',col=(150,158,164),h=.95):
    l=float(np.linalg.norm(q-p));T=(q-p)/l;an=math.atan2(-T[2],T[0]);W.box((p+q)/2+Y*h,an,(l+.05,.06,.07),tuple(c*.8 for c in col),SEMI,1)
    if kind=='panel':
        n=max(1,round(l/1.0));W.box((p+q)/2+Y*.10,an,(l,.05,.05),tuple(c*.8 for c in col),SEMI,1)
        for i in range(n):m=p+T*l*(i+.5)/n;W.box(m+Y*(h/2+.02),an,(l/n-.09,h-.18,.03),col,SEMI,0);W.box(p+T*l*i/n+Y*h/2,an,(.05,h,.05),tuple(c*.8 for c in col),SEMI,1)
        W.box(q+Y*h/2,an,(.05,h,.05),tuple(c*.8 for c in col),SEMI,1)
    else:
        pt,pw=KN[kind][:2];a0,b0,a1,b1=AD.FU[pt];n=max(1,round(l/pw))
        for i in range(n):a,b=p+T*l*i/n,p+T*l*(i+1)/n;W.poly([a+Y*.04,b+Y*.04,b+Y*h,a+Y*h],[(a0,b1),(a1,b1),(a1,b0),(a0,b0)],col,FENCE,3)
def balcony(W,F,u0,u1,ys,d,cols=((176,184,188),),posts=True,slab=(206,206,202)):
    """stack of balconies on steel posts"""
    m=(u0+u1)/2
    for i,y in enumerate(ys):
        c=cols[min(i,len(cols)-1)];F.box(W,m,y-.09,d/2,(u1-u0,.18,d),slab,CONC,0);A=[F.P(u0+.04,y,.05),F.P(u0+.04,y,d-.05),F.P(u1-.04,y,d-.05),F.P(u1-.04,y,.05)]
        for a,b in zip(A,A[1:]):railing(W,a,b,'panel',c)
    if posts:
        for u in(u0+.10,u1-.10):
            p=F.P(u,0,d-.12);y0=ground(p[0],p[2])-.15;W.box((p[0],(y0+F.y0+ys[-1])/2,p[2]),F.a,(.10,F.y0+ys[-1]-y0,.10),(120,126,130),GALV,1);W.cyl(p[0],p[2],.08,y0,F.y0+ys[-1])
    W.st['balconies seen']+=len(ys)
def terrace(W,F,u0,u1,y,d,kind,col,ct=(168,164,156)):
    """raised terrace or balcony in front of a wall with a railing of the given pattern; y = floor above the ground, 0.9 m rail"""
    m=(u0+u1)/2;w=u1-u0;gr=y<1.6;F.box(W,m,(y-.3)/2 if gr else y-.09,d/2,(w,y+.3 if gr else .18,d),ct,CONC);pt,pw=KN[kind][:2] if kind in KN else (kind,2.5);a0,b0,a1,b1=AD.FU[pt];A=[F.P(u0,y,.03),F.P(u0,y,d-.04),F.P(u1,y,d-.04),F.P(u1,y,.03)]
    for p,q in zip(A,A[1:]):
        l=np.linalg.norm(q-p);k=min(1,l/pw);n=max(1,round(l/pw));T=(q-p)/l
        for i in range(n):a,b=p+T*l*i/n,p+T*l*(i+1)/n;W.poly([a+Y*.06,b+Y*.06,b+Y*.95,a+Y*.95],[(a0,b1),(a0+(a1-a0)*k,b1),(a0+(a1-a0)*k,b0),(a0,b0)],col,FENCE,3)
        W.box((p+q)/2+Y*.97,math.atan2(-T[2],T[0]),(l+.06,.06,.08),col,MATT,1);W.box(p+Y*.5,math.atan2(-T[2],T[0]),(.08,1.,.08),col,MATT,1);W.wseg(p[[0,2]],q[[0,2]],F.y0+(-.4 if gr else y-.2),F.y0+y+.95,F.y0+y+.95)
def half_timber(W,F,col):
    L,H=F.L,F.H;U=[.07]+[L*i/3 for i in(1,2)]+[L-.07]
    for u in U:F.slab(W,u-.07,u+.07,0,H-.02,col,PLANK,.03)
    for y in(.07,H*.5,H-.10):F.slab(W,0,L,y-.07,y+.07,col,PLANK,.032)
    for a,b in((U[0],U[1]),(U[3],U[2])):
        p,q=F.P(a,.1,.018),F.P(b,H*.5,.018);l=np.linalg.norm(q-p);r=(q-p)/l;n=np.cross(r,F.n);W.poly(outward([p-n*.06,q-n*.06,q+n*.06,p+n*.06],F.n),[(0,0),(1,0),(1,.1),(0,.1)],col,PLANK,0,F.n)
def lowered(b,x0,z0,x1,z1,r,y):
    """copy of a survey building whose part inside a strip (line x0,z0 - x1,z1, half width r) ends at the height y above the ground"""
    a,c=np.array((x0,z0)),np.array((x1,z1));L=np.hypot(*(c-a));t=(c-a)/L;g=ground(*((a+c)/2));b=dict(b)
    def f(P):
        P=np.array(P,float).copy();q=P[:,[0,2]]-a;k=(q@t>-.08)&(q@t<L+.08)&(np.abs(q@np.array((-t[1],t[0])))<r)&(P[:,1]>g+y);P[k,1]=g+y;return P
    b['W']=[f(P) for P in b['W']];b['R']=[f(P) for P in b['R']];return b
def houses11(W,skip):
    """every house of the tables; returns their numbers in the building list"""
    done=set()
    for k,sp in HOUSES.items():
        i=BY.get(k)
        if i is None or i in skip or i in SKIP:print('walk11: not built',k);continue
        if sp.get('drop'):done.add(i);continue                                 # survey object that is something else in reality and is built elsewhere
        b=B[i];cut=sp.get('cut')
        if sp.get('parts'):b=K11.dropped(b,sp['parts'])
        if cut:b=lowered(b,*cut)
        T=sp.get('w') or {};q={a:v for a,v in sp.items() if a not in('w','line','cut','parts')};q['ok']=True;q['wall']=(soft(sp['wall'][0]),sp['wall'][1])
        def walls(W,faces,b,R,pad,T=T,sp=sp):
            for a,items in T.items():
                nth=int(round(a%1*10));a=int(a);n=np.array((math.sin(math.radians(a)),0,math.cos(math.radians(a))));C=[f for f in faces if f['base'] and f['n']@n>.93 and f['L']>1.2 and (nth or not f.get('known'))];C.sort(key=lambda f:-f['L'] if not nth else f['pt'](f['um'])@np.cross(n,Y))
                if len(C)>max(0,nth-1):detail(W,C[max(0,nth-1)],items,sp,R)
                else:print('walk11: wall not found',b['id'][-4:],a)
            for l,r,items in sp.get('line',()):
                l,r=np.array((l[0],0.,l[1])),np.array((r[0],0.,r[1]));Tn=nrm(r-l);n=np.array((Tn[2],0,-Tn[0]));C=[f for f in faces if f['n']@n>.93 and f['L']>.5]
                for it in items:
                    k=isinstance(it[0],str);u=it[1] if k else it[0];u2=it[2] if k and it[0] in('shop','balcony','terrace','rail') else u;y=(it[3]-.6 if it[0]=='gab' else 1.) if k else it[1];best=None
                    for f in C:
                        t=(l+Tn*(u+u2)/2-f['pt'](f['u0']))@f['T'];o=(f['pt'](f['um'])-l)@n
                        if -.15<t<f['L']+.15 and (f['base'] or f['lo']<f['g']+y) and f['hi']>f['g']+y-.2 and abs(o)<9 and (best is None or o>best[0]+.05):best=(o,f,t)
                    if best is None:print('walk11: no wall for',b['id'][-4:],it[:3]);continue
                    _,f,t=best;d=t-(u+u2)/2;it=list(it)
                    if k:it[1]=max(0.,it[1]+d) if it[1]>-.2 else it[1]
                    else:it[0]=min(max(it[0]+d,it[2]/2+.05),f['L']-it[2]/2-.05)
                    if k and u2 is not u:it[2]+=d
                    detail(W,f,[tuple(it)],sp,R)
            if b['id'][-4:] in SPECIAL:SPECIAL[b['id'][-4:]](W,faces,b,R,pad)
        if T or k in SPECIAL or sp.get('line'):q['walls']=walls
        rc=q.pop('rcol',None);op=q.pop('open',None);sky=q.pop('sky',());sk=q.pop('skip',());faces,R,pad=building(W,i,b,q,('walls','windows','plinth') if op else sk)
        if op:open_side(W,faces,op,q['wall'])
        if rc:                                                               # roof covering whose colour the aerial photograph does not show
            for l_ in W.o.tri:
                for v in l_:
                    k_=(v['m']>=20)&(v['m']<=24)
                    if k_.any():v['m'][k_]=rc[1];v['c'][k_,:3]=rc[0]
        for a,u,y,*z in sky:rooflight(W,R,faces,a,u,y,*z)
        W.st['houses from the video']+=1;done.add(i)
    return done
def open_side(W,faces,op,wall):
    """carport or shelter in the outline of a building: posts on the open sides, boards on the others"""
    for f in faces:
        if f['L']<.6:continue
        if any(f['n']@np.array((math.sin(math.radians(a)),0,math.cos(math.radians(a))))>.9 for a in op):
            p0,p1=f['pt'](f['u0'])[[0,2]],f['pt'](f['u0']+f['L'])[[0,2]];on=lambda q:abs((np.array(q)-p0)@f['n'][[0,2]])<.12 and -.1<(np.array(q)-p0)@f['T'][[0,2]]<f['L']+.1
            W.o.col=[c for c in W.o.col if not(c[0]=='foot' or c[0]=='ws' and on(c[1]) and on(c[2]))]
            n=max(1,round(f['L']/2.6))
            for i in range(n+1):p=f['pt'](f['u0']+.08+(f['L']-.16)*i/n)-f['n']*.08;y=ground(p[0],p[2])-.15;W.box((p[0],(y+f['wt'])/2,p[2]),math.atan2(-f['T'][2],f['T'][0]),(.13,f['wt']-y,.13),wall[0],PLANK,0)
            W.box(f['pt'](f['um'])-f['n']*.06+Y*(f['wt']-.12),math.atan2(-f['T'][2],f['T'][0]),(f['L'],.22,.10),wall[0],PLANK,0)
        else:paint(W,f,-.3,99,wall[0],wall[1],0.)
def rooflight(W,R,faces,a,u,y,w=.78,h=1.18):
    """window in the roof above the wall that faces a, y = height of its middle above the ground"""
    n=np.array((math.sin(math.radians(a)),0,math.cos(math.radians(a))));C=[f for f in faces if f['base'] and f['n']@n>.93];f=max(C,key=lambda f:f['L']);u=f['L']+u if u<0 else u;p=f['pt'](f['u0']+u);best=None
    for r in R:
        N=r.n if r.n[1]>0 else -r.n
        if N[1]>.97 or nrm(np.array((N[0],0,N[2])))@n<.9:continue
        t=((r.P[0]-p)@N-(f['g']+y)*N[1])/(-n@N);q=p-n*t+Y*(f['g']+y)      # point of the plane at that height
        if t>-.5 and (best is None or t<best[0]):best=(t,q,N)
    if best is None:print('walk11: no roof for a window',a,u);return
    _,q,N=best;T=nrm(np.cross(N,(0,1.,0)));U=np.cross(T,N);U=U if U[1]>0 else -U;q=q+N*.05;P=lambda i,j,o=0.:q+T*i+U*j+N*o
    for i0,i1,j0,j1 in((-w/2-.06,-w/2,-h/2-.06,h/2+.06),(w/2,w/2+.06,-h/2-.06,h/2+.06),(-w/2,w/2,-h/2-.06,-h/2),(-w/2,w/2,h/2,h/2+.06)):W.poly(outward([P(i0,j0,.03),P(i1,j0,.03),P(i1,j1,.03),P(i0,j1,.03)],N),[(0,0)]*4,(70,72,74),SEMI,1,N)
    W.poly(outward([P(-w/2,-h/2),P(w/2,-h/2),P(w/2,h/2),P(-w/2,h/2)],N),[(0,0),(1,0),(1,1),(0,1)],(88,104,122),GLASS,1,N)
    for s in(-1,1):W.poly(outward([P(s*(w/2+.06),-h/2-.06,-.12),P(s*(w/2+.06),h/2+.06,-.12),P(s*(w/2+.06),h/2+.06,.03),P(s*(w/2+.06),-h/2-.06,.03)],T*s),[(0,0)]*4,(70,72,74),SEMI,1,T*s)
    W.poly(outward([P(-w/2-.06,-h/2-.06,-.12),P(w/2+.06,-h/2-.06,-.12),P(w/2+.06,-h/2-.06,.03),P(-w/2-.06,-h/2-.06,.03)],-U),[(0,0)]*4,(70,72,74),SEMI,1,-U);W.st['roof windows seen']+=1
def fences11(W):
    for n,(k,sd,s0,s1,kind,*o) in enumerate(FENCES):
        o=dict(o[0]) if o else {};off=o.pop('off',0.);F=fr(k);P=along(F,sd,s0,s1,off);W.begin(f'Zaun {k}{sd} {s0:g}','fence',SRC,True,260)
        for a,b in zip(P,P[1:]):SOLID[kind](W,a,b,**o) if kind in SOLID else run(W,a,b,kind,**o)
        KNOWN.append(P)
    for k,sd,S,h,kind,*o in PIERS:
        o=dict(o[0]) if o else {};off=o.pop('off',0.);F=fr(k);W.begin(f'Pfeiler {k}{sd} {S[0]:g}','fence',SRC,True,260)
        for s in S:pier(W,F(sd,s,off),heading(F,sd,s),h,kind,**o)
    for k,sd,s0,s1,h,d,*o in HEDGES:
        off=o[0] if o else .45;F=fr(k);P=along(F,sd,s0,s1,off);W.begin(f'Hecke {k}{sd} {s0:g}','trees',SRC,True)
        for a,b in zip(P,P[1:]):PL.hedge_run(W,a,b,h,d,o[1] if len(o)>1 else 'hedge1')
        KNOWN.append(P)
    for k,P,*o in LINES:
        P=np.asarray(P,float);W.begin(f'{"Hecke" if k=="hedge" else "Zaun"} {P[0][0]:.0f} {P[0][1]:.0f}','trees' if k=='hedge' else 'fence',SRC,True,260)
        for a,b in zip(P,P[1:]):
            if k=='hedge':PL.hedge_run(W,a,b,*o,'hedge1')
            elif k in SOLID:SOLID[k](W,a,b,**(o[0] if o else {}))
            else:run(W,a,b,k,**(o[0] if o else {}))
        KNOWN.append(P)
    for k,sd,s0,s1 in OPEN:KNOWN.append(along(fr(k),sd,s0,s1))
def mark(occ,r=.55):
    """keeps measured hedges and shrubs off the fences and gates that were seen"""
    for P in KNOWN:cv2.polylines(occ,[PL.HS.PX(np.asarray(P))],False,1,max(1,int(2*r/.3)),8,4)
    for q in json.load(open(DATA+'ground_seen.json')):                       # nothing grows on the footways that were walked
        if q['k'] in('pave','asph','sett') and any(w in q['note'] for w in('footway','pavers','walk','way','lane')):p=PL.HS.PX(np.asarray(q['p'],float));cv2.fillPoly(occ,[p],1,8,4);cv2.polylines(occ,[p],True,1,4,8,4)
def near_known(a,b,r=2.6):
    """is an assumed fence on a plot line whose real boundary was seen?"""
    m=[np.asarray(a)+(np.asarray(b)-np.asarray(a))*t for t in(.15,.5,.85)];n=0
    for p in m:
        for P in KNOWN:
            A,V=P[:-1],P[1:]-P[:-1];t=np.clip(((p-A)*V).sum(1)/((V**2).sum(1)+1e-9),0,1)
            if np.hypot(*(A+V*t[:,None]-p).T).min()<r:n+=1;break
    return n>=2
def barnimer(W,faces,b,R,pad):
    """curved dining room in front of the long west side: joined windows, white band with lettering, terrace railing on its roof"""
    K11.hotel_gable(W,faces)
    w=(236,236,232);O=np.array((221.,124.));n0=np.array((math.sin(math.radians(252)),0,math.cos(math.radians(252))));B_=[f for f in faces if 3.2<f['wt']-f['g']<5. and f['n']@n0>.3 and f['L']>.25];q=[]
    for f in B_:
        F=Fa(f,f['g']);L=F.L;k=max(1,round(L/1.15))
        for i in range(k):F.win(W,L*(i+.5)/k,1.78,L/k-.03,2.20,30,False);F.win(W,L*(i+.5)/k,3.14,L/k-.03,.42,30,False)
        f['known']=True;q.append((F.P(0,F.H,-.12),F.P(L,F.H,-.12)));F.slab(W,0,L,.0,.42,(212,212,208),PLASTER,.03);F.slab(W,-.02,L+.02,F.H-.16,F.H+.02,(60,62,66),SEMI,.09)
    for a,c in q:railing(W,a,c,'bars',(70,76,82),.9)
    C=[f for f in B_ if f['L']>.25]
    if C:
        f=min(C,key=lambda f:abs((f['pt'](f['um'])[[0,2]]-O)@np.array((-n0[2],n0[0])))) if 0 else max(C,key=lambda f:f['n']@n0);F=Fa(f,f['g'])
        for t,(k0,k1) in((-4.6,(0,.655)),(-1.95,(.68,1.))):
            x0,y0,x1,y1=SGN['barnimer'];a=x0+(x1-x0)*k0;c=x0+(x1-x0)*k1;wd=5.2*(k1-k0);m=F.P(F.L/2+t,F.H-.62,.16+.012*t*t);T=F.T;W.poly([m-T*wd/2-Y*.42,m-T*wd/2+Y*.42,m+T*wd/2+Y*.42,m+T*wd/2-Y*.42],[(a,y1),(a,y0),(c,y0),(c,y1)],(255,255,255),37,3,F.n)
def panels(W,F,u0,u1,n,fh,seq):
    """school front: joined windows in every storey, coloured fields below them; None in the list = staircase"""
    w=(u1-u0)/len(seq)
    for i,cs in enumerate(seq):
        a,b=u0+i*w,u0+(i+1)*w
        if cs is None:
            for j in range(n*2-1):F.win(W,(a+b)/2,1.9+j*fh/2,min(1.7,w-1.6),.55,4,False)
            if F.f['blk'].max()<F.y0+2:F.win(W,(a+b)/2,1.1,1.7,2.1,49,False)
            continue
        m=max(1,round((w-.7)/2.6))
        for k in range(n):
            for q in range(m):F.win(W,a+.35+(w-.7)*(q+.5)/m,1.75+k*fh,(w-.7)/m-.04,1.45,12 if (q+k)%2 else 2,False)
            c=cs[k] if k<len(cs) else None
            if c and k<n-1:F.slab(W,a+.32,b-.32,2.56+k*fh,.98+(k+1)*fh,soft(c),PLASTER,.025)
def block_front(W,F,n,fh,col,step_,at_):
    """precast block: rows of windows, every step_ axes a balcony with a coloured front"""
    m=max(1,round(F.L/3.0));w=F.L/m
    for i in range(m):
        u=(i+.5)*w;bal=i%step_==step_//2
        for k in range(n):
            y=1.75+k*fh
            if y+.9>F.H:break
            if bal and k:
                F.win(W,u-.35,y-.25,.9,2.05,52,False);F.win(W,u+.65,y+.05,.95,1.4,1,False);F.box(W,u,y-1.32,.65,(w-.25,.16,1.3),(206,206,200),CONC,0);A=[F.P(u-w/2+.16,y-1.24,.03),F.P(u-w/2+.16,y-1.24,1.24),F.P(u+w/2-.16,y-1.24,1.24),F.P(u+w/2-.16,y-1.24,.03)]
                for p,q in zip(A,A[1:]):railing(W,p,q,'panel',soft(col),1.0)
            elif bal:F.win(W,u,1.15,1.3,2.2,49,False);F.box(W,u,2.5,.6,(2.2,.12,1.2),(196,198,198),CONC,0)
            else:F.win(W,u,y,1.5 if i%2 else 1.15,1.35,0 if i%2 else 1)
    F.f['door']=True
def library(W,faces,b,R,pad):
    """long low hall: yellow and cream panels between dark brown timbers. Street side: 31 panels counted on IMG_1256 0:00-0:17, seen from outside from left (south) to right"""
    tb=(74,57,50);ye=(240,208,112);cr=(244,226,184);r=random.Random(5)
    for f in faces:
        if not f['base'] or f['L']<3:continue
        F=Fa(f,f['g']);L=F.L;H=F.H;east=f['n'][0]>.9;n=31 if east else max(2,round(L/1.0));w=L/n;win={5,6,7,8,18,19,20,21,26,27,28,29} if east else set();door={12,13} if east else set();small={1,2} if east else set();y2=min(2.45,H-.55)
        F.slab(W,0,L,-.05,.30,(202,176,132),BRICK,.05)
        for i in range(n):
            u=(i+.5)*w;hi=y2 if not(i in door) else 2.42
            for y0,y1,hh in((.40,1.02,0),(1.02,y2,1),(y2,H-.32,2),(H-.32,H-.04,3)):
                if i in door and hh<2:continue
                if i in win and hh==1:F.win(W,u,(y0+y1)/2+.02,w-.12,y1-y0-.10,31,False,.012);F.slab(W,i*w+.05,(i+1)*w-.05,1.0,1.06,(44,40,40),SEMI,.07);continue
                if i==10 and hh==1:F.slab(W,i*w+.04,(i+1)*w-.04,1.0,2.52,(78,70,66),SEMI,.045);continue
                if y1-y0<.06:continue
                c=soft((ye if r.random()<.80 else cr) if i<22 or not east else (ye if r.random()<.55 else cr),.06);F.slab(W,i*w+.05,(i+1)*w-.05,y0+.05,y1-.05,c,PLASTER,.012)
            if i in small:F.win(W,u,2.17,w-.14,.52,1,False,.02);F.slab(W,i*w,(i+1)*w,1.80,1.90,tb,PLANK,.037)
        for i in range(n+1):
            if i-1 in door and i in door:continue
            F.slab(W,max(0,i*w-.065),min(L,i*w+.065),.30,H-.02,tb,PLANK,.035)
        for y in(.36,1.02,y2,H-.32,H-.05):
            for a,c in(((0,min(door)*w),((max(door)+1)*w,L)) if door and y<1.1 else ((0,L),)):F.slab(W,a,c,y-.055,y+.055,tb,PLANK,.037)
        for i,s in((n-1,1),(0,-1)):                                            # braces in the end panels
            p,q=F.P(i*w+(.1 if s>0 else w-.1),1.1,.03),F.P(i*w+(w-.1 if s>0 else .1),y2-.06,.03);l=np.linalg.norm(q-p);t=(q-p)/l;m=np.cross(t,F.n);W.poly(outward([p-m*.055,q-m*.055,q+m*.055,p+m*.055],F.n),[(0,0),(1,0),(1,.1),(0,.1)],tb,PLANK,0,F.n)
        if door:
            a=min(door)*w;c=(max(door)+1)*w;d_=(c-a-.16)/2
            for k in(0,1):x0=a+.08+k*d_;F.win(W,x0+d_/2,.60,d_-.02,1.04,30 if 0 else 27,False,.03);F.win(W,x0+d_/2,1.74,d_-.02,1.14,27,False,.03);[F.slab(W,*q,(240,240,236),SEMI,.055) for q in((x0,x0+.07,.04,2.36),(x0+d_-.07,x0+d_,.04,2.36),(x0,x0+d_,.04,.14),(x0,x0+d_,1.08,1.18),(x0,x0+d_,2.28,2.37))]
            f['door']=True
            F.box(W,11.62*w,2.02,.08,(.34,.42,.15),(214,216,212),SEMI,0,'f');F.box(W,11.55*w,1.62,.06,(.36,.30,.12),(110,108,106),SEMI,0,'f');F.box(W,14.35*w,2.05,.08,(.36,.44,.15),(214,216,212),SEMI,0,'f')
            # arched sign on the eaves above the door, down pipe
            uc=14.8;n_=F.n;c0=F.P(uc,0,.74);T=F.T;ys=pad+H+.12-c0[1]+0. if 0 else H+.16;K=12;top=[(-1.85+3.7*k/K,.10+.62*math.sin(math.pi*k/K)**.8) for k in range(K+1)];P=[F.P(uc-1.85,ys-.05,.74),F.P(uc+1.85,ys-.05,.74)]+[F.P(uc+x,ys+y,.74) for x,y in top[::-1]]
            W.poly(outward(P,n_),[(0,0)]*len(P),(232,234,232),SEMI,0,n_);W.poly(outward([p-n_*.05 for p in P],-n_),[(0,0)]*len(P),(196,198,196),SEMI,0,-n_)
            for (x0,z0),(x1,z1) in zip(top,top[1:]):q=[F.P(uc+x0,ys+z0,.74),F.P(uc+x1,ys+z1,.74)];W.poly(outward([q[0],q[1],q[1]-n_*.05,q[0]-n_*.05],Y),[(0,0)]*4,(150,154,152),SEMI,0,Y)
            F.sign(W,uc+.12,ys+.27,2.3,.36,'bib11',.755,3)
            p=F.P(16.45,0,.10);W.tube(np.array((p[0],f['g']-.1,p[2])),np.array((p[0],f['g']+H-.42,p[2])),.05,.05,(150,152,150),GALV,8,0);q=F.P(16.45,H-.05,.66);W.tube(np.array((p[0],f['g']+H-.42,p[2])),q,.05,.05,(150,152,150),GALV,8,0)
        f['known']=True
SPECIAL=dict(clk3=barnimer,cmdn=library,cliN=K11.am10_gable)
# ---------- small structures and things
def carport(W,p,ev,col=(58,56,54),roof=(150,150,148),n=3,back=(),mat=PLANK,name='Carport',ok=True):
    """flat roof on posts over a measured rectangle; back = sides (0..3) closed with boards"""
    p=np.asarray(p,float);W.begin(name,'structure',SRC,ok,9999,50);l_=max(((p[(i+1)%4]-p[i],i) for i in range(4)),key=lambda v:np.hypot(*v[0]));t=l_[0];L=float(np.hypot(*t));t=t/L;w=p[(l_[1]+2)%4]-p[(l_[1]+1)%4];Q=float(np.hypot(*w));w=w/Q;a=math.atan2(-t[1],t[0]);c=p.mean(0);g=float(np.mean([ground(*q) for q in p]));y=g+ev
    W.box((c[0],y-.03,c[1]),a,(L+.3,.07,Q+.3),roof,CORR,0,'',2.);W.box((c[0],y-.16,c[1]),a,(L+.2,.18,Q+.2),col,mat,0,'ub')
    W.poly(outward([(c[0]+t[0]*i*(L/2+.08)+w[0]*j*(Q/2+.08),y-.25,c[1]+t[1]*i*(L/2+.08)+w[1]*j*(Q/2+.08)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],-Y),[(0,0)]*4,tuple(v*1.25 for v in col),mat,0,-Y)
    for s in(-1,1):
        for k in range(n):q=c+t*(L-.3)*(k/(n-1)-.5)+w*s*(Q/2-.12);y0=ground(*q)-.15;W.box((q[0],(y0+y-.22)/2,q[1]),a,(.11,y-.22-y0,.11),col,mat,1);W.cyl(q[0],q[1],.08,y0,y)
    for k in back:q0,q1=p[k],p[(k+1)%4];m=(q0+q1)/2;v=q1-q0;W.box((m[0],(g-.1+y-.25)/2,m[1]),math.atan2(-v[1],v[0]),(float(np.hypot(*v))-.1,y-.15-g,.05),col,mat,0);W.wall([q0,q1,q1+.02,q0+.02],g-.4,y)
    W.st['carports']+=1
def structure(W,j,x,z):
    """structures that were seen in the videos replace the assumed shed; None = there is nothing"""
    for sx,sz,kw in CARPORTS:
        if math.hypot(x-sx,z-sz)<3.:
            if kw is not None:
                e=poi['extra'][j] if j<10000 else None;kw=dict(kw);kw.setdefault('ev',max(2.2,e['h']) if e else 2.4);p=kw.pop('p',None) or [(a,-c) for a,c in e['p']];carport(W,p,**kw)
            return True
    return False
CARS_=[(-118.1,95.6,math.radians(167),4.5),(-115.0,96.3,math.radians(167),4.5),(76.8,465.8,math.radians(238),4.9),(78.3,463.4,math.radians(58),4.6)]+CARS_MORE                       # two cars under the open carport in Erlenstrasse

def things11(W):
    bins(W)
    for f in THINGS:globals()[f[0]](W,*f[1:])

def bollards(W,P,step=2.2,col=(70,120,204),h=.78,chain=(44,72,160),r=.06):
    """round posts with a ball on top and a hanging chain"""
    P=np.asarray(P,float);W.begin(f'Poller {P[0][0]:.0f} {P[0][1]:.0f}','furniture',SRC,True,220,40);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=max(1,round(L[-1]/step));Q=[np.array([np.interp(L[-1]*i/n,L,P[:,k]) for k in(0,1)]) for i in range(n+1)]
    for q in Q:
        y=ground(*q);W.tube((q[0],y-.15,q[1]),(q[0],y+h,q[1]),r,r,col,SEMI,8);W.tube((q[0],y+h,q[1]),(q[0],y+h+.05,q[1]),r*.55,r*1.15,col,SEMI,8);W.tube((q[0],y+h+.05,q[1]),(q[0],y+h+.12,q[1]),r*1.15,r*.5,col,SEMI,8,0,True);W.cyl(q[0],q[1],r+.02,y-.3,y+h+.12)
    if chain:
        for a,b in zip(Q,Q[1:]):
            ya,yb=ground(*a)+h-.10,ground(*b)+h-.10;V=[np.array((a[0]+(b[0]-a[0])*t,ya+(yb-ya)*t-.26*4*t*(1-t),a[1]+(b[1]-a[1])*t)) for t in np.linspace(0,1,7)]
            for p,q in zip(V,V[1:]):W.tube(p,q,.016,.016,chain,SEMI,4,1)
            W.wall([a+.02,b+.02,b-.02,a-.02],min(ya,yb)-h,max(ya,yb))
    W.st['bollards']+=len(Q)
def box(W,x,z,yaw,size,col,col2=None,name='Schaltschrank'):
    """cabinet: width, height, length along the direction yaw (degrees, 0 = north)"""
    w,h,l=size;y=min(ground(x+i,z+j) for i in(-.4,.4) for j in(-.6,.6));a=math.radians(yaw);W.begin(f'{name} {x:.0f} {z:.0f}','furniture',SRC,True,300,40);W.box((x,y+h/2-.1,z),a,(w,h+.2,l),col,SEMI,0)
    if col2:W.box((x,y+h*.70,z),a,(w+.012,h*.42,l*.96),col2,SEMI,0)
    W.box((x,y+h+.02,z),a,(w+.06,.05,l+.06),tuple(c*.86 for c in col),SEMI,1);W.cbox((x,y+h/2,z),a,(w,h+.4,l))
def post(W,x,z,r,h,col,name='Pfosten'):y=ground(x,z);W.begin(f'{name} {x:.0f} {z:.0f}','furniture',SRC,True,200,40);W.tube((x,y-.2,z),(x,y+h,z),r,r,col,SEMI,12,0,True);W.cyl(x,z,r+.01,y-.3,y+h)
def lamps(W,k,sd,S,lat,model='lamp_blue',sy=1.):
    F=fr(k);W.begin(f'Laternen {k}','lamps',SRC,True)
    for s in S:
        i=int(np.clip(round(s/.25),0,len(F.S)-1));q=F.C[i]+F.n[sd][i]*lat;y=ground(*q);c=F.C[i]-q;W.put(model,q[0],y,q[1],math.atan2(c[0],c[1]),1.,sy);W.cyl(q[0],q[1],.09,y-.5,y+4.5*sy);W.st[model]+=1
def boulder(W,x,z,w,h,d,rot=0.,col=(172,166,156),seed=1):
    """natural stone: a squashed, dented sphere with smooth shading"""
    r=np.random.default_rng(seed);y=ground(x,z);n,m=18,10;D=r.normal(0,1,(7,3));A=r.uniform(.03,.085,7);f=lambda v:1+sum(a*math.sin(2.7*float(v@d_)+i) for i,(a,d_) in enumerate(zip(A,D)));ca,sa=math.cos(rot),math.sin(rot);G=np.zeros((m+1,n,3))
    for j in range(m+1):
        t=math.pi*(j/m)*.64
        for i in range(n):
            u=math.tau*i/n;v=np.array((math.sin(t)*math.cos(u),math.cos(t),math.sin(t)*math.sin(u)));k=f(v);sx=np.sign(v[0])*abs(v[0])**.86*w/2*k;sz=np.sign(v[2])*abs(v[2])**.86*d/2*k;G[j,i]=(x+sx*ca+sz*sa,y+h*(.28+.72*v[1]*k) if j<m else y-.15,z-sx*sa+sz*ca)
    c0=np.array((x,y+h*.12,z));Nn=np.zeros_like(G)
    for j in range(m+1):
        for i in range(n):
            a=G[min(m,j+1),i]-G[max(0,j-1),i];b=G[j,(i+1)%n]-G[j,i-1];q=np.cross(a,b);q=q if np.linalg.norm(q)>1e-9 else np.array((0,1.,0));q=nrm(q);Nn[j,i]=q if q@(G[j,i]-c0)>0 else -q
    Nn[0]=nrm(Nn[0].mean(0))
    for j in range(m):
        for i in range(n):
            I=[(j,i),(j,(i+1)%n),(j+1,(i+1)%n),(j+1,i)] if j else [(0,i),(1,(i+1)%n),(1,i)];U_=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)] if j else [(i+.5,0),(i+1,1),(i,1)];P=[G[a] for a in I];q=np.cross(P[1]-P[0],P[2]-P[0])
            if q@(np.mean(P,0)-c0)<0:I=I[::-1];P=P[::-1];U_=U_[::-1]
            W.poly(P,[(q0*(w+d)*.087*max(.25,math.sin(math.pi*.64*min(1,max(.6,q1)/m))),q1*h*.08) for q0,q1 in U_],col,CONC,0,np.array([Nn[a] for a in I]))
    W.wall([(x+(i*w*.42)*ca+(j*d*.42)*sa,z-(i*w*.42)*sa+(j*d*.42)*ca) for i,j in((-1,-.6),(-.6,-1),(.6,-1),(1,-.6),(1,.6),(.6,1),(-.6,1),(-1,.6))],y-.4,y+h*.92)

# ---------- the walk-through between the shops on Am Markt
PA=dict(p=(138.205,112.312),az=82.11,w=3.70,h=2.95,L=20.14)          # between the walls 59.25 and 62.95 m up the row, measured on both sides (IMG_1258 0:04 and 0:30)
def carve(o,P0,d,w,y0,y1,s0,s1):
    """takes a box out of an object: along d from s0 to s1, w wide, between the heights y0 and y1"""
    T=np.array((d[0],0.,d[1]));S=np.array((-d[1],0.,d[0]));O=np.array((P0[0],0.,P0[1]));pl=[(T,T@O+s1),(-T,-(T@O+s0)),(S,S@O+w/2),(-S,-(S@O)+w/2),(Y,y1),(-Y,-y0)]
    for k in range(4):
        new=[]
        for v in o.tri[k]:
            p=v['p'].reshape(-1,3).astype(float);D=np.stack([p@n-c for n,c in pl],1)
            if (D.min(0)>-1e-4).any():new.append(v);continue
            m=p.mean(0)
            if k==2 or k==1 and np.ptp(p,axis=0).max()<5.:                      # a window or a small part is left out as a whole
                q=(m-O)@S
                if abs(q)<w/2+.75 and y0-.5<m[1]<y1+.05 and s0-.2<(m-O)@T<s1+.2:continue
                if k==2:new.append(v);continue
            for t in range(0,len(v),3):
                R=[(p[t+i],v['uv'][t+i].astype(float)) for i in range(3)];out=[]
                for n,c in pl:
                    A,B_=[],[]
                    for i in range(len(R)):
                        (a,ua),(b,ub)=R[i],R[(i+1)%len(R)];da,db=a@n-c,b@n-c
                        (A if da>=0 else B_).append((a,ua))
                        if da*db<0:s=da/(da-db);x=(a+(b-a)*s,ua+(ub-ua)*s);A.append(x);B_.append(x)
                    if len(A)>2:out.append(A)
                    R=B_
                    if len(R)<3:break
                for A in out:
                    q=np.array([a for a,_ in A]);ar=sum(np.linalg.norm(np.cross(q[i]-q[0],q[i+1]-q[0])) for i in range(1,len(q)-1))/2
                    if ar<1e-4:continue
                    ix=[j for i in range(1,len(A)-1) for j in(0,i,i+1)];z=np.repeat(v[t:t+1],len(ix));z['p']=q[ix];z['uv']=np.array([u for _,u in A])[ix];new.append(z)
        o.tri[k]=new
    C=[]
    for c in o.col:
        if c[0]=='ws':
            a,b=np.array(c[1]),np.array(c[2]);A3,B3=np.array((a[0],0,a[1]))-O,np.array((b[0],0,b[1]))-O;f=lambda t:A3+(B3-A3)*t;ts=np.linspace(0,1,201);ins=np.array([abs(f(t)@S)<w/2 and s0<f(t)@T<s1 for t in ts])
            if not ins.any():C.append(c);continue
            t0,t1=ts[ins.argmax()],ts[len(ts)-1-ins[::-1].argmax()];h=lambda t:c[4]+(c[5]-c[4])*t;g=lambda t:[float(v) for v in a+(b-a)*t]
            for u,v,yy in((0,t0,c[3]),(t0,t1,y1),(t1,1,c[3])):
                if (v-u)*np.hypot(*(b-a))>.05 and max(h(u),h(v))>yy+.1:C.append(('ws',g(u),g(v),float(yy),float(h(u)),float(h(v))))
        elif c[0]=='foot':
            q=np.array(c[1])
            for s in(1,-1):
                r=[];n=np.array((S[0],S[2]))*s;e=np.array((O[0],O[2]))@n+w/2
                for a,b in zip(q,np.roll(q,-1,0)):
                    da,db=a@n-e,b@n-e
                    if da>=0:r.append(a)
                    if da*db<0:r.append(a+(b-a)*da/(da-db))
                if len(r)>2:C.append(('foot',np.array(r).tolist(),c[2],c[3]))
        elif c[0] in('ring','box','seg') and abs((np.r_[np.mean(np.array(c[1],float).reshape(-1,2),0) if c[0]=='ring' else np.array(c[1],float)[[0,2]] if c[0]=='box' else np.array(c[1],float)[:2]]-[O[0],O[2]])@np.array((S[0],S[2])))<w/2 and s0-2<(np.r_[np.mean(np.array(c[1],float).reshape(-1,2),0) if c[0]=='ring' else np.array(c[1],float)[[0,2]] if c[0]=='box' else np.array(c[1],float)[:2]]-[O[0],O[2]])@np.array((T[0],T[2]))<s1+2:continue
        else:C.append(c)
    o.col=C
def passage(W):
    """white walk-through with shop windows on both sides, light panels in the ceiling"""
    a=math.radians(PA['az']);d=np.array((math.sin(a),math.cos(a)));P0=np.array(PA['p']);w,h,L=PA['w'],PA['h'],PA['L'];T=np.array((d[0],0,d[1]));S=np.array((-d[1],0,d[0]));O=np.array((P0[0],0,P0[1]));gm=float(np.mean([ground(*(P0+d*s)) for s in np.linspace(0,L,9)]));y1=gm+h
    for o in W.objs:
        if o.kind=='building' and any(c[0]=='foot' and cv2.pointPolygonTest(np.array(c[1],np.float32),tuple(float(v) for v in P0+d*L/2),False)>=0 for c in o.col):carve(o,P0,d,w,gm-2.,y1,-1.6,L+1.6);W.st['walk-throughs']+=1
    import rowam11 as RA;RA.walk_through(W);RA.terrace(W)
def light_inside(AO):
    """daylight that reaches the walk-through"""
    a=math.radians(PA['az']);d=np.array((math.sin(a),math.cos(a)));P0=np.array(PA['p']);n=np.array((-d[1],d[0]));k=AO.shape[0]/(2*E_);m=np.zeros(AO.shape,np.float32)
    for s in np.arange(0,PA['L'],.5):q=P0+d*s;e=min(s,PA['L']-s);cv2.circle(m,(int((q[0]+E_)*k),int((E_-q[1])*k)),int(2.3*k)+1,float(.50+.30*math.exp(-e/2.2)),-1)
    np.maximum(AO,m,out=AO)
def boulders(W,x=190.8,z=119.5):
    """group of boulders on a round, slightly raised bed of setts"""
    y=ground(x,z);W.begin('Findlinge Am Markt','furniture','Lage: OpenStreetMap, TrueDOP20; Aussehen: '+SRC,True,420,120);k=28;ring=[(math.cos(j*math.tau/k),math.sin(j*math.tau/k)) for j in range(k)];pt=lambda c,r,h:np.array((x+c[0]*r,y+h,z+c[1]*r));R=1.80
    for j in range(k):
        a,b=ring[j],ring[(j+1)%k]
        for r0,h0,r1,h1,c,m in((R,-.2,R,.10,(150,146,138),CONC),(R,.10,R-.16,.10,(158,154,146),CONC)):P=[pt(a,r0,h0),pt(b,r0,h0),pt(b,r1,h1),pt(a,r1,h1)];n=np.array((a[0]+b[0],0,a[1]+b[1])) if r0==r1 else Y;W.poly(outward(P,n),[(0,0)]*4,c,m,0,nrm(n))
        P=[pt(a,R-.16,.09),pt(b,R-.16,.09),pt((0,0),0,.16)];W.poly(outward(P,Y),[(q[0]/1.7,q[2]/1.7) for q in outward(P,Y)],(150,146,136),SETT,0,Y)
    W.cbox((x,y+.03,z),0,(2.6,.24,2.6))
    for dx,dz,w,h,d,r,c,s in((.30,.20,1.80,1.10,1.35,.4,(112,106,98),1),(-1.0,.45,.95,.74,.88,1.1,(84,78,74),2),(1.15,-.45,.90,.70,.84,2.,(78,74,70),3),(-.35,-.85,1.25,.62,.62,2.4,(150,128,116),4),(.05,1.15,.85,.58,.75,.3,(96,90,84),5)):boulder(W,x+dx*.76,z+dz*.76,w*.78,h*.84,d*.78,r,c,s)      # size measured on IMG_1258 0:41: ring 3.6 m, group 2.4 m wide

def binstore(W,k,sd,s0,s1,off,dp,h):
    """shelter for bins: brown boards with gaps in a grey steel frame, flat roof"""
    F=fr(k);a,b,c,d=F(sd,s0,off),F(sd,s1,off),F(sd,s1,off+dp),F(sd,s0,off+dp);W.begin(f'Muellplatz {a[0]:.0f} {a[1]:.0f}','structure',SRC,True,400,70);y=float(np.mean([ground(*p) for p in(a,b,c,d)]))
    for p,q in((a,b),(b,c),(c,d),(d,a)):
        l=float(np.hypot(*(q-p)));r=(q-p)/l;an=math.atan2(-r[1],r[0]);n=int(l/.15)
        for i in range(n):m=p+r*l*(i+.5)/n;W.box((m[0],y+h*.44,m[1]),an,(.115,h*.78,.022),(74,56,48) if i%7 else (84,64,54),PLANK,1 if i%2 else 0)
        for yy in(.12,h*.45,h*.82):m=(p+q)/2;W.box((m[0],y+yy,m[1]),an,(l,.06,.05),(150,158,164),GALV,1)
        W.box((p[0],y+h/2-.1,p[1]),an,(.10,h+.2,.10),(160,168,174),GALV,0);W.wall([p-.03,q-.03,q+.03,p+.03],y-.4,y+h)
    m=(a+c)/2;r=nrm(b-a);W.box((m[0],y+h+.05,m[1]),math.atan2(-r[1],r[0]),(float(np.hypot(*(b-a)))+.3,.14,dp+.3),(166,172,176),SHEET,0)
def planters(W,k,L):
    """round concrete bowls with plants"""
    F=fr(k)
    for i,(s,sd,off) in enumerate(L):
        q=F(sd,s,off);y=ground(*q);W.begin(f'Pflanzschale {q[0]:.0f} {q[1]:.0f}','furniture',SRC,True,220,40);W.tube((q[0],y-.05,q[1]),(q[0],y+.32,q[1]),.34,.56,(206,202,192),MATT,18);W.tube((q[0],y+.32,q[1]),(q[0],y+.42,q[1]),.56,.55,(206,202,192),MATT,18,0,True);W.put('shrub1',q[0],y+.34,q[1],i*2.1,.55,.20,(214,236,204));W.cyl(q[0],q[1],.56,y-.3,y+.6)
def posts(W,k,sd,S,off,h,col):
    F=fr(k)
    for s in S:q=F(sd,s,off);post(W,q[0],q[1],.07,h,col,'Holzpfosten')
def thicket(W,k,sd,s0,s1,o0,o1,step,h0,h1):
    """wild shrubs along a verge"""
    F=fr(k);r=random.Random(int(s0*7));s=s0;W.begin(f'Gebuesch {k}{sd} {s0:g}','trees',SRC,True)
    while s<s1:
        q=F(sd,s,r.uniform(o0,o1));h=r.uniform(h0,h1);w=h*r.uniform(.45,.75)
        if PL.fz(PL.dB,q[0],q[1],.3)>1.2 and PL.fz(PL.dR,q[0],q[1],.3)>2.4:W.put(r.choice(['shrub1','shrub2','shrub3','shrub4']),q[0],ground(*q)-.04,q[1],r.random()*6.28,w,h/1.6,r.choice([(236,240,206),(226,232,200),(244,236,206)]));W.st['shrubs seen']+=1
        s+=step*r.uniform(.6,1.4)

def timber_rail(W,k,sd,S,lat,col=(108,96,80)):
    """low barrier of round posts and a half-round timber between footway and carriageway"""
    F=fr(k);pt=lambda s:F.C[int(np.clip(round(s/.25),0,len(F.S)-1))]+F.n[sd][int(np.clip(round(s/.25),0,len(F.S)-1))]*lat
    for s0,s1 in S:
        W.begin(f'Holzbarriere {k} {s0:g}','fence',SRC,True,240,60);n=max(1,round((s1-s0)/2.5));Q=[pt(s0+(s1-s0)*i/n) for i in range(n+1)]
        for q in Q:y=ground(*q);W.tube((q[0],y-.2,q[1]),(q[0],y+.50,q[1]),.085,.08,col,MATT,8,0,True)
        for p,q in zip(Q,Q[1:]):
            r=nrm(q-p);o=np.array((-r[1],r[0]))*.10*(1 if np.array((-r[1],r[0]))@F.n[sd][int(s0/.25)]<0 else -1);y0,y1=ground(*p)+.36,ground(*q)+.36;W.tube((p[0]+o[0],y0,p[1]+o[1]),(q[0]+o[0],y1,q[1]+o[1]),.075,.075,tuple(c*1.1 for c in col),MATT,6);W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(min(y0,y1)-.8),float(max(y0,y1)+.15)))
        W.st['timber barrier m']+=s1-s0
def shell_part(W,P,name,src,ok=True,skin=None):
    """four storeys with scaffolding on every side; skin(l,r,N) -> coloured strips (s0,s1,colour)"""
    P=np.array(P,float);g=float(np.mean([ground(*p) for p in P]));H=12.9;n=4;fh=H/n;W.begin(name,'building',src,ok,9999,90);A=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,np.roll(P,-1,0)));P=P if A>0 else P[::-1]
    for p,q in zip(P,np.roll(P,-1,0)):
        L=float(np.hypot(*(q-p)));r=(q-p)/L;N=np.array((r[1],0,-r[0]));l,rr=np.array((p[0],0,p[1])),np.array((q[0],0,q[1]));Tn=np.cross(N,Y);l,rr=(l,rr) if (rr-l)@Tn>0 else (rr,l);wallpoly(W,np.array([l+Y*(g-.4),rr+Y*(g-.4),rr+Y*(g+H),l+Y*(g+H)]),N,(214,212,206),BRICK if 0 else PLASTER);W.wseg(p,q,g-.5,g+H,g+H);an=math.atan2(-Tn[2],Tn[0]);u=lambda s,y,o=0.:l+Tn*s+Y*(g+y)+N*o
        for s0,s1,col in (skin(l,rr,N) if skin else ()):W.poly(outward([u(s0*L,-.3,.006),u(s1*L,-.3,.006),u(s1*L,H,.006),u(s0*L,H,.006)],N),[(0,0)]*4,col,PLASTER,0,N)
        for k in range(n+1):W.box(u(L/2,k*fh,.02),an,(L+.05,.26,.10),(168,166,160),CONC,0)
        for k in range(n):
            m=int((L-1.2)/2.9)
            for i in range(m):W.poly(outward([u(.6+(L-1.2)*(i+.5)/m+a,k*fh+b,.012) for a,b in((-.65,.95),(.65,.95),(.65,2.45),(-.65,2.45))],N),[(0,0)]*4,(34,36,38),MATT,0,N)
        m=max(2,round(L/2.6))
        for i in range(m+1):
            for o in(.35,1.15):c=u(L*i/m,(H+.5)/2-.2,o);W.box(c,an,(.055,H+.9,.055),(150,158,162),GALV,1)
        for k in range(1,n+1):
            y=k*fh-1.05;W.box(u(L/2,y,.75),an,(L+1.2,.05,.72),(176,160,128),PLANK,0);[W.box(u(L/2,y+h_,1.15),an,(L+1.2,.05,.04),(160,166,170),GALV,1) for h_ in(.5,1.)];W.box(u(L/2,y+.08,1.13),an,(L+1.2,.16,.03),(190,170,120),PLANK,1)
        if L>20 or abs(N[0])>.8:
            for i in range(0,m,3):s=L*(i+.5)/m;W.poly(outward([u(s-L/m/2,H-1.6,1.19),u(s+L/m/2,H-1.6,1.19),u(s+L/m/2,H+.3,1.19),u(s-L/m/2,H+.3,1.19)],N),[(0,0)]*4,(150,156,158),MATT,0,N)
        W.wall([p+np.array((N[0],N[2]))*.2,q+np.array((N[0],N[2]))*.2,q+np.array((N[0],N[2]))*1.25,p+np.array((N[0],N[2]))*1.25],g-.4,g+2.4)
    q=earclip(P)
    for t in q:W.poly(outward([(P[i][0],g+H,P[i][1]) for i in t],Y),[(0,0)]*3,(170,168,162),CONC,0,Y)
    W.foot(P,g-.5,g+H);W.st['building shells']+=1
def shell(W):
    """building site north of Waldheimstrasse, walk video 12/2026: first house on the outline of the aerial photograph 05/2026; the second one behind it was built since then, its place is measured from five frames"""
    shell_part(W,[(420.4,428.5),(424.4,415.2),(481.,432.8),(467.7,454.6),(456.6,450.),(461.,440.6)],'Rohbau Waldheimstrasse','Umriss: TrueDOP20 05/2026; Hoehe und Aussehen: '+SRC)
    shell_part(W,[(396.5,441.8),(441.,453.6),(437.5,466.7),(393.,454.9)],'Rohbau Heinrich-Heine-Ring',SRC+'; Lage aus fuenf Bildern gemessen, etwa 4 m genau; Rueckseite angenommen',False,lambda l,r,N:((0,.37,(142,138,134)),(.37,1,(222,214,180))) if N[2]<-.8 else ((0,1,(142,138,134)),) if N[0]<-.8 else ((0,1,(222,214,180)),))
    F=fr('W')
    for a,b in(((404.6,414.4),(408.,411.4)),((408.,411.4),(411.,408.)),((411.,408.),(455.5,421.)),((455.5,421.),(486.,429.9))):      # behind the green verge, 6.1 m from the axis (TrueDOP20)
                 # site fence of steel mesh with white sheets along the street
        W.begin(f'Bauzaun {a[0]:.0f}','fence',SRC,True,260);run(W,a,b,'galvg',h=1.95,step=3.4,post=(176,182,186));a,b=np.array(a),np.array(b);L=float(np.hypot(*(b-a)));n=max(1,round(L/3.4));r_=random.Random(int(L*7))
        for i in range(n):sheet(W,a+(b-a)*(i+.03)/n,a+(b-a)*(i+.97)/n,.10+r_.random()*.12,1.80+r_.random()*.08,r_.choice([(214,220,222),(206,212,214),(220,224,224)]),MATT,.035)

def guardrail(W,L,off=0.):
    """steel crash barrier: beam with two folds on posts every two metres"""
    W.begin(f'Schutzplanke {L[0][0]:.0f} {L[0][1]:.0f}','fence',SRC,True,320)
    for a,b in zip(L,L[1:]):
        a,b=np.array(a,float),np.array(b,float);l=float(np.hypot(*(b-a)));n=max(1,round(l/2.));r=(b-a)/l;N=np.array((r[1],0,-r[0]))
        for i in range(n):
            p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n;yp_,yq=ground(*p),ground(*q);W.box((p[0]-N[0]*.09,yp_+.30,p[1]-N[2]*.09),math.atan2(-r[1],r[0]),(.06,.95,.12),(150,154,156),GALV,1)
            for y0,y1,o0,o1 in((.42,.50,.02,.08),(.50,.56,.08,.02),(.56,.62,.02,.08),(.62,.72,.08,.02)):
                for s in(1,-1):P=[(p[0]+N[0]*o0,yp_+y0,p[1]+N[2]*o0),(q[0]+N[0]*o0,yq+y0,q[1]+N[2]*o0),(q[0]+N[0]*o1,yq+y1,q[1]+N[2]*o1),(p[0]+N[0]*o1,yp_+y1,p[1]+N[2]*o1)];W.poly(outward(P,N*s),[(0,0)]*4,(176,182,186),GALV,1,N*s)
            W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(min(yp_,yq)-.4),float(max(yp_,yq)+.74)))
    W.st['guard rail m']+=l
def sheet(W,a,b,y0,y1,col,mat=MATT,o=0.):
    """both faces of a cloth or board between two points on the ground"""
    a,b=np.array(a,float),np.array(b,float);r=nrm(b-a);N=np.array((r[1],0,-r[0]));ga,gb=ground(*a),ground(*b)
    for s in(1,-1):W.poly(outward([(a[0]+N[0]*o*s,ga+y0,a[1]+N[2]*o*s),(b[0]+N[0]*o*s,gb+y0,b[1]+N[2]*o*s),(b[0]+N[0]*o*s,gb+y1,b[1]+N[2]*o*s),(a[0]+N[0]*o*s,ga+y1,a[1]+N[2]*o*s)],N*s),[(0,0),(1,0),(1,1),(0,1)],col,mat,3,N*s)
def letterboxes(W,a,b):
    """stand with letter boxes: two black posts, flat black body, two rows of flaps"""
    a,b=np.array(a,float),np.array(b,float);L=float(np.hypot(*(b-a)));r=(b-a)/L;an=math.atan2(-r[1],r[0]);m=(a+b)/2;y=ground(*m);W.begin(f'Briefkaesten {m[0]:.0f} {m[1]:.0f}','furniture',SRC,True,260,40);N=np.array((r[1],-r[0]))
    for q in(a,b):W.box((q[0],y+.66,q[1]),an,(.09,1.52,.09),(30,30,32),SEMI,0)
    W.box((m[0],y+1.06,m[1]),an,(L-.10,.66,.34),(34,34,36),SEMI,0);n=max(3,int((L-.3)/.36))
    for s in(1,-1):
        for i in range(n):
            for j in(0,1):q=a+r*(.2+(L-.4)*(i+.5)/n)+N*.172*s;W.box((q[0],y+1.20-.31*j,q[1]),an,(.24,.028,.012),(150,152,154),SEMI,1)
    W.wall([a+N*.18,b+N*.18,b-N*.18,a-N*.18],y-.3,y+1.4);W.st['letter box stands']+=1
def gum(W,x,z,deg):
    """chewing gum machine: three red and white boxes on two posts, front to the footway"""
    a=math.radians(deg);y=ground(x,z);W.begin('Kaugummiautomat','furniture',SRC,True,260,40);X_=np.array((math.cos(a),0,-math.sin(a)));F_=np.array((-math.sin(a),0,-math.cos(a)));c=np.array((x,y,z))
    for s in(-.42,.42):W.box(c+X_*s+Y*.52,a,(.07,1.10,.07),(150,154,156),GALV,0);W.box(c+X_*s+Y*.02,a,(.16,.03,.16),(140,142,142),GALV,1)
    W.box(c+Y*1.36,a,(1.32,.62,.26),(190,34,40),SEMI,0)
    for i in(-1,0,1):
        W.box(c+X_*i*.43+Y*1.36+F_*.135,a,(.38,.54,.02),(238,238,234),SEMI,0);W.box(c+X_*i*.43+Y*1.47+F_*.147,a,(.26,.20,.012),(150,120,104),GLASS,1)
        for q in(-.10,.10):W.box(c+X_*(i*.43+q)+Y*1.24+F_*.15,a,(.07,.07,.03),(120,124,126),GALV,1)
    W.wall([(c+X_*s*.66+F_*q)[[0,2]] for s,q in((-1,-.13),(1,-.13),(1,.13),(-1,.13))],y-.3,y+1.68)
def speedsign(W,x,z,deg):
    """speed display with a solar panel on a galvanised post"""
    a=math.radians(deg);y=ground(x,z);W.begin('Geschwindigkeitsanzeige','sign',SRC,True,300,45);W.tube((x,y-.2,z),(x,y+3.55,z),.038,.038,(156,160,162),GALV,8,0,True);W.cyl(x,z,.06,y-.3,y+3.5);X_=np.array((math.cos(a),0,-math.sin(a)));F_=np.array((math.sin(a),0,math.cos(a)));c=np.array((x,y,z))
    W.box(c+Y*2.62+F_*.09,a,(.62,.42,.14),(62,66,70),SEMI,0);W.box(c+Y*2.62+F_*.165,a,(.52,.32,.012),(24,26,28),SEMI,1);W.box(c+Y*3.02+F_*.02,a,(.40,.30,.24),(190,194,196),SEMI,0)
    s=np.array((0,0,-1.));t=np.array((1.,0,0));u=nrm(np.array((0,.72,.69)));m=c+Y*3.62;P=[m-t*.42-u*.30,m+t*.42-u*.30,m+t*.42+u*.30,m-t*.42+u*.30];n=nrm(np.cross(t,u));n=n if n[1]>0 else -n
    W.poly(outward([p+n*.02 for p in P],n),[(0,0)]*4,(36,44,72),GLASS,0,n);W.poly(outward(P,-n),[(0,0)]*4,(196,198,200),SEMI,0,-n)
    for i in range(4):q0,q1=P[i],P[(i+1)%4];W.tube(q0+n*.01,q1+n*.01,.016,.016,(200,202,204),GALV,4,1)
def yards(W):
    """yards behind the Fontanestrasse rows: letter boxes, red and white posts, one more globe lamp"""
    for a,b in(((103.6,347.0),(101.6,346.3)),((92.9,349.3),(91.7,351.0)),((89.4,358.4),(88.6,360.4)),((66.9,420.6),(68.4,419.2)),((61.4,442.0),(62.2,443.8))):letterboxes(W,a,b)
    for x,z in((108.3,349.),(98.2,346.2),(90.2,356.1),(62.9,431.1),(61.4,436.5)):
        y=ground(x,z);W.begin(f'Pfosten rot-weiss {x:.0f} {z:.0f}','furniture',SRC,True,200,40)
        for k in range(4):W.tube((x,y-.1+k*.2175 if k else y-.2,z),(x,y+.1175+k*.2175,z),.055,.055,(172,48,40) if k%2 else (230,228,222),SEMI,8,0,k==3)
        W.cyl(x,z,.07,y-.3,y+.77)
    x,z=62.3,447.4;W.begin('Laterne Hof Fontanestrasse','lamps',SRC,True);W.put('lamp_globe',x,ground(x,z),z,0.);W.cyl(x,z,.08,ground(x,z)-.5,ground(x,z)+3.6)
def binyard(W):
    """bins at the end of the garage lane: whitewashed wall on two sides, dark steel mesh on the others, two large containers"""
    W.begin('Muellplatz Garagen','structure',SRC,True,420,70);A=[(407.6,387.35),(404.0,386.2),(402.7,390.4)];y=float(np.mean([ground(*q) for q in A]));h=1.45
    for a,b in zip(A,A[1:]):
        a,b=np.array(a),np.array(b);r=nrm(b-a);an=math.atan2(-r[1],r[0]);m=(a+b)/2;L=float(np.hypot(*(b-a)));W.box((m[0],y+h/2-.2,m[1]),an,(L+.22,h+.4,.22),(200,210,216),BRICK,0);W.box((m[0],y+h+.03,m[1]),an,(L+.30,.07,.30),(150,150,144),CONC,0);N=np.array((r[1],-r[0]))*.12;W.wall([a+N,b+N,b-N,a-N],y-.4,y+h+.06)
    W.begin('Zaun Muellplatz Garagen','fence',SRC,True,260)
    for a,b in(((402.7,390.5),(402.0,392.9)),((402.0,392.9),(407.4,394.6)),((407.4,394.6),(409.2,388.9))):run(W,a,b,'grid',h=1.85,tint=(70,76,80),post=(52,56,60),psz=.07,kh=0)
    for (x,z),c,l in(((404.6,391.9),(30,84,168),(38,98,186)),((406.3,391.0),(108,72,56),(132,90,70))):
        a=math.radians(-17);y=ground(x,z);W.begin(f'Container {x:.0f} {z:.0f}','furniture',SRC,True,300,50);R_=np.array((math.cos(a),0,-math.sin(a)));Z_=np.array((math.sin(a),0,math.cos(a)));p=np.array((x,y,z))
        for o,w,h0,h1 in((.0,1.24,.18,.62),(.0,1.32,.60,1.12)):W.box(p+Y*(h0+h1)/2,a,(w,h1-h0,1.0+(w-1.24)),c,SEMI,0)
        for k in range(8):t0,t1=[-math.pi/2+math.pi*q/8 for q in(k,k+1)];V=[p+Z_*math.sin(t)*.56+Y*(1.12+math.cos(t)*.30)+R_*s*.68 for t,s in((t0,-1),(t0,1),(t1,1),(t1,-1))];n=Z_*math.sin((t0+t1)/2)+Y*math.cos((t0+t1)/2);W.poly(outward(V,n),[(0,0)]*4,l,SEMI,0,nrm(n))
        for s in(-1,1):W.poly(outward([p+Z_*math.sin(t)*.56+Y*(1.12+math.cos(t)*.30)+R_*s*.68 for t in np.linspace(-math.pi/2,math.pi/2,9)],R_*s),[(0,0)]*9,l,SEMI,0,R_*s)
        for i in(-1,1):
            for j in(-1,1):q=p+R_*i*.5+Z_*j*.38+Y*.09;W.tube(q-R_*.03,q+R_*.03,.09,.09,(30,30,32),SEMI,10,0,True)
        W.cbox(p+Y*.75,a,(1.36,1.5,1.12))
def ironfence(W,a,b,h=1.95):
    """old corrugated iron along the lane: grey-blue sheets of different age, partly rusty"""
    a,b=np.array(a,float),np.array(b,float);L=float(np.hypot(*(b-a)));r=(b-a)/L;N=np.array((r[1],0,-r[0]));an=math.atan2(-r[1],r[0]);W.begin('Wellblechzaun Garagenweg','fence',SRC,True,300);n=int(L/.8);rnd=random.Random(5);C=[(116,124,134),(104,112,124),(128,132,138),(98,92,92),(122,86,72),(112,120,132)]
    for i in range(n):
        p,q=a+r*L*i/n,a+r*L*(i+1)/n;y0,y1=ground(*p)-.05,ground(*q)-.05;c=rnd.choice(C);d=rnd.uniform(-.05,.05)
        for s in(1,-1):W.poly(outward([(p[0]+N[0]*.02*s,y0,p[1]+N[2]*.02*s),(q[0]+N[0]*.02*s,y1,q[1]+N[2]*.02*s),(q[0]+N[0]*.02*s,y1+h+d,q[1]+N[2]*.02*s),(p[0]+N[0]*.02*s,y0+h+d,p[1]+N[2]*.02*s)],N*s),[(0,0),(.36,0),(.36,.9),(0,.9)],c,CORR,0,N*s)
        if i%3==0:W.box((p[0]-N[0]*.07,y0+h/2,p[1]-N[2]*.07),an,(.07,h+.2,.07),(92,84,78),PLANK,1)
        W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(min(y0,y1)-.4),float(max(y0,y1)+h)))
    W.st['seen fence m']+=L
def shopsign(W,key,u,v,y,w,h):
    """board on the street front of the southern Fontanestrasse row: u along the row, v outwards"""
    from legacy import ST
    F=ST.Fr(**ST.G2);pad=[q['y'] for q in json.load(open(DATA+'groups.json')) if q['n']=='suedzeile'][0];N=nrm(F.D(0,1));T=np.cross(Y,-N);c=F.P(u,v,pad+y);x0,y0,x1,y1=SGN[key];W.begin('Ladenschild '+key,'sign',SRC+', Name: OpenStreetMap',True,320,60);W.box(c-N*.045,math.atan2(-T[2],T[0]),(w,h,.08),(196,74,40),SEMI,0);W.poly(outward([c-T*w/2-Y*h/2,c+T*w/2-Y*h/2,c+T*w/2+Y*h/2,c-T*w/2+Y*h/2],N),[(x0,y1),(x1,y1),(x1,y0),(x0,y0)] if np.allclose(outward([c-T*w/2-Y*h/2,c+T*w/2-Y*h/2,c+T*w/2+Y*h/2,c-T*w/2+Y*h/2],N)[1],c+T*w/2-Y*h/2) else [(x0,y1),(x0,y0),(x1,y0),(x1,y1)],(255,255,255),37,0,N)

# ---------- mapped small things whose look is known from the videos
BINS=[]
def free_bay(x,z):
    """bays that stand empty on the walk video, and the planted island between them (IMG_1257)"""
    u_,v_=(x-139.8)*-.1373+(z-50.85)*.9905,(x-139.8)*.9905+(z-50.85)*.1373;return 4<u_<34 and -10<v_<-3 or -5<u_<18 and -23<v_<-15 or -168<x<-159 and 233.9<z<247      # the last one: traffic island at the station
def in_bay(x,z):
    """cars of the station car park stand behind the row of blue posts"""
    return (min(x,-162.75),z) if -165<x<-158 and 194<z<234 else (x,z)
def on_row(x,z):
    """is a place on the shop row at Am Markt? it carries its own lettering (rowam11.py)"""
    u_,v_=(x-139.8)*-.1373+(z-50.85)*.9905,(x-139.8)*.9905+(z-50.85)*.1373;return -1<u_<126 and -4.5<v_<28.5
def take_poi(P):
    """bins on the market square are dark blue steel cabinets"""
    o=[]
    for p in P:
        x,z=p['p'][0],-p['p'][1]
        if on_row(x,z) and p['t'].get('name'):continue
        if p['t'].get('amenity')=='waste_basket' and 158<x<216 and 92<z<152:BINS.append((x,z));continue
        if p['t'].get('amenity')=='post_box' and math.hypot(x+167.6,z-280.9)<2.:p=dict(p,p=[-167.95,-285.4])                    # stands beside the north end of the library (IMG_1256 0:00)
        if -197<x<-184 and 190<z<342 and (p['t'].get('amenity') in('vending_machine','waste_basket') or p['t'].get('barrier')=='lift_gate'):continue      # platform11.py builds what the videos show there
        if p['t'].get('board_type')=='history' and math.hypot(x+169.6,z-267.1)<2.:continue      # hangs on the wall of the library, see library()
        if p['t'].get('information')=='guidepost' and math.hypot(x-45.4,z-305.9)<2.:continue      # dimi11.crossing builds it as the video shows it
        if p['t'].get('amenity')=='clock' and math.hypot(x+166.6,z-283.5)<2.:continue      # no post there on IMG_1256 0:00-0:04
        if p['t'].get('barrier')=='cycle_barrier' and math.hypot(x-226.3,z-218.6)<8:continue          # two planters stand there
        if p['t'].get('amenity')=='bench' and min(math.hypot(x-a,z-b) for a,b in((102.9,346.8),(91.7,350.9),(88.3,359.6),(-166.3,332.6)))<1.:continue      # stands with letter boxes, no benches there
        o.append(p)
    return o
def bins(W):
    for x,z in BINS:
        y=ground(x,z);a=math.atan2(190-x,120-z);W.begin(f'Papierkorb Am Markt {x:.0f}','furniture','Lage: OpenStreetMap; Aussehen: '+SRC,True,260,40);X_=np.array((math.cos(a),0,-math.sin(a)));Z_=np.array((math.sin(a),0,math.cos(a)));c=np.array((x,y,z));k=8;S=[(math.cos(math.pi*i/k)*.27,math.sin(math.pi*i/k)*.20) for i in range(k+1)];S=S+[(-.27,-.10),(.27,-.10)];pt=lambda q,h:c+X_*q[0]+Z_*q[1]+Y*h;col=(38,56,82)
        for q0,q1 in zip(S,S[1:]+S[:1]):n=nrm(X_*(q1[1]-q0[1])-Z_*(q1[0]-q0[0]));n=n if n@(X_*(q0[0]+q1[0])+Z_*(q0[1]+q1[1]-.1))>0 else -n;W.poly(outward([pt(q0,.12),pt(q1,.12),pt(q1,.98),pt(q0,.98)],n),[(0,0)]*4,col,SEMI,0,n)
        W.poly(outward([pt(q,.98) for q in S],Y),[(0,0)]*len(S),tuple(v*.9 for v in col),SEMI,0,Y);W.box(c+Y*.985+Z_*.04,a,(.26,.012,.14),(18,20,22),MATT,1)
        for s in(-1,1):W.box(c+X_*s*.235+Y*.02,a,(.06,.30,.22),(50,60,76),SEMI,1)
        W.cbox((x,y+.5,z),a,(.56,1.1,.36))

def zebra(W,k,x,z,l=3.6,n=6):
    """pedestrian crossing: white bars along the street"""
    F=fr(k);s,_,_=F.at(x,z);W.begin(f'Zebrastreifen {x:.0f} {z:.0f}','markings','Lage: TrueDOP20 05/2026, '+SRC,True,260)
    for i in range(n):
        o=(i-(n-1)/2)*1.0;a,b=[F.C[int(round(t/.25))]+F.n['L'][int(round(t/.25))]*o for t in(s-l/2,s+l/2)];SBAR(W,a,b,.5)
from streets import bar as SBAR

def racks(W,x,z,yaw,n,col):
    """bicycle stand: tube loops along a wall"""
    a=math.radians(yaw);d=np.array((math.cos(a),0,-math.sin(a)));y=ground(x,z);W.begin(f'Fahrradstaender {x:.0f} {z:.0f}','furniture',SRC,True,200,40);c=np.array((x,y,z));L=n*.55
    W.tube(c-d*L/2+Y*.12,c+d*L/2+Y*.12,.022,.022,col,SEMI,6)
    for i in range(n):
        m=c+d*(-L/2+(i+.5)*.55);h=.62 if i%2 else .82;P=[m-d*.13+Y*.05]+[m-d*.13*math.cos(t)+Y*(h-.13+.13*math.sin(t)) for t in np.linspace(0,math.pi,7)]+[m+d*.13+Y*.05]
        for p,q in zip(P,P[1:]):W.tube(p,q,.02,.02,col,SEMI,5)
    W.cbox((x,y+.4,z),a,(L,.8,.12))
