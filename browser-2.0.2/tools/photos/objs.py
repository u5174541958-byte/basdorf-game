# things seen on the street photos that the game did not have: signs, banners, flags, pylons, railings, walls -> objs.pkl
import sys,pickle,random,collections,math,numpy as np
sys.path.insert(0,'/home/claude/rl');sys.path.insert(0,'/home/claude/sv')
import notes2 as Q,geo
from geo import *
from photo import place,axis,cam,line,ray,FP as HOUSE
from free import *
import free
gy=lambda x,z:float(ground(x,z));WH=(236,234,228);ST=collections.Counter();MISS=[];POST=(150,154,156)
def post(x,z,h,r=.035,c=POST,y=None):y=gy(x,z) if y is None else y;rod((x,y-.2,z),(x,y+h,z),r,c,64,8);SOLID.append([x,z,max(.05,r),y-.2,y+h]);free.own.append((x,z))
def seg(a,b,h):SEG.append([round(float(v),2) for v in(a[0],a[1],b[0],b[1])]+[round(min(gy(*a),gy(*b))-.1,2),round(max(gy(*a),gy(*b))+h,2)])
def side(p):
    A,t=axis(p);w=np.asarray(p)-A;l=np.linalg.norm(w);return A,t,(-w/l if l>.1 else np.array([1.,0]))
def fit(t,w,h,k=.44):return min(h*k,w*.86/max(.01,width(t,1.)))
def panel(fr,w,h,v,bg,k=.02,both=True,frame=(120,122,124)):
    if bg is not None:
        fr.box(-w/2,w/2,v,v+h,-k,k,64,bg)
        for a in((-w/2-.02,-w/2,v-.02,v+h+.02),(w/2,w/2+.02,v-.02,v+h+.02),(-w/2,w/2,v-.02,v),(-w/2,w/2,v+h,v+h+.02)):fr.box(*a,-k-.006,k+.006,64,frame)
def words(fr,t,w,h,v,c,z,both=True,arrow=None):
    l=t.split('|') if '|' in t else [t]
    if len(t)>9 and ' ' in t and w/h<2.6 and '|' not in t:i=t.index(' ');l=[t[:i],t[i+1:]]
    hh=min(fit(s,w,h/len(l),.62 if len(l)>1 else .46) for s in l);n=len(l);top=v+h/2+(n*hh+(n-1)*hh*.45)/2
    if arrow:top+=h*.13
    for i,s in enumerate(l):text(fr,s,0,top-(i+1)*hh-i*hh*.45,hh,z,c,both=both)
    if arrow:
        y=v+h*.20;a=w*.26;q=h*.07
        for P in([(-a,y-q*.45),(a*.4,y-q*.45),(a*.4,y+q*.45),(-a,y+q*.45)],[(a*.4,y-q*1.3),(a,y),(a*.4,y+q*1.3)]):
            fr.face(P,z,64,arrow)
            if both:fr.face([(-u,b) for u,b in P],-z,64,arrow,True)
def fence_at(p,reach=5.):
    k=FS.nearest(Point(p));l=FL[k];d=l.distance(Point(p))
    if d>reach:return None
    s=l.project(Point(p));return l,s,FO[k][1]
def banner(p,k,c0):
    w,h=k['w'],k['h'];F=fence_at(p);_,t,n=side(p);n=n if n@(c0-np.asarray(p))>0 else -n
    if F:
        l,s,H=F;s=min(max(s,w/2),max(w/2,l.length-w/2));a,b=l.interpolate(max(0,s-w/2)),l.interpolate(min(l.length,s+w/2));m=l.interpolate(s);e=np.array([b.x-a.x,b.y-a.y]);L=np.linalg.norm(e)
        if L>.6*w:
            e/=L;nn=np.array([-e[1],e[0]]);nn=nn if nn@n>0 else -nn;c=np.array([m.x,m.y])+nn*.16
            if min(GT.query(c)[0:1])>gates[GT.query(c)[1],2]/2+w*.45:
                y=gy(*c);v=max(.12,min(H,1.5)-h+.02);fr=Fr(c[0],y,c[1],*nn);fr.box(-w/2,w/2,v,v+h,-.004,.006,64,k['bg']);words(fr,k['txt'],w,h,v,k['fg'],.012,False)
                fr.face([(-w/2,v+h*.0),(w/2,v),(w/2,v+h*.10),(-w/2,v+h*.10)],.011,64,sh(k['fg'],.9));ST['banner on a fence']+=1;return 1
    q=spot(p,.1,lambda q:all(not ok(*(np.array(q)+t*s*w/2)) for s in(-1,1)))
    if q is None:return 0
    y=gy(*q);fr=Fr(q[0],y,q[1],*n)
    for s in(-1,1):post(*(q+np.array([fr.t[0],fr.t[2]])*s*(w/2+.03)),h+.75,.03,(120,96,72))
    fr.box(-w/2,w/2,.65,.65+h,-.006,.006,64,k['bg']);words(fr,k['txt'],w,h,.65,k['fg'],.014,True);ST['banner on posts']+=1;return 1
def board(p,k,c0):
    w,h,z=k['w'],k['h'],k.get('z',2.4);d=c0-np.asarray(p);n=d/np.linalg.norm(d);t=np.array([-n[1],n[0]]);mono=k.get('mono');E=[0] if mono or w<1.4 else [-w*.36,w*.36]
    q=spot(p,.12,lambda q:all(not ok(*(np.array(q)+t*e),.05) for e in E) and net.sd(*(np.array(q)+t*w/2))<-.5 and net.sd(*(np.array(q)-t*w/2))<-.5 and wall(q[0],q[1],gy(*q)+z)>w/2+.2,plot=False,reach=9.)
    if q is None:return 0
    y=gy(*q);fr=Fr(q[0],y,q[1],*n)
    for e in E:post(*(q+t*e),z+h/2 if not mono else z-h/2,.09 if mono else .04,k.get('post',(118,122,126)))
    panel(fr,w,h,z-h/2,k['bg'],.09 if mono else .02,frame=(150,154,156) if not mono else (92,96,100));words(fr,k['txt'],w,h,z-h/2,k['fg'],.098 if mono else .028,True,k.get('arrow'))
    if mono or w>2.2:
        for s in(-1,1):fr.box(s*w*.25-.10,s*w*.25+.10,z+h/2+.10,z+h/2+.16,.25,.55,64,(60,62,64));rod(fr.P(s*w*.25,z+h/2,.0),fr.P(s*w*.25,z+h/2+.12,.3),.015,(60,62,64));LAMP.append((fr.P(s*w*.25,z+h/2-.15,.55),4.6,(255,240,214),1.5,(-n[0],-n[1])))
    ST['board']+=1;return 1
def pylon(p,k,c0):
    d=c0-np.asarray(p);A,t,_=side(p);n=t if t@d>0 else -t;q=spot(p,.25,lambda q:net.sd(*(np.array(q)+np.array([-n[1],n[0]])*1.))<-.5 and net.sd(*(np.array(q)-np.array([-n[1],n[0]])*1.))<-.5)
    if q is None:return 0
    y=gy(*q);H=k['h'];fr=Fr(q[0],y,q[1],*n)
    for e in(-.55,.55):post(*(q+np.array([fr.t[0],fr.t[2]])*e),H,.05,(70,74,78))
    b=H-3.1;fr.box(.12,.72,b,H,-.08,.08,64,k['bg']);fr.box(-.72,.08,b,H,-.08,.08,64,(240,238,234));fr.box(-.72,.72,b-.05,b,-.09,.09,64,(70,74,78))
    for i,ch in enumerate('HOTEL'):
        for s,w in((1,.09),(-1,-.09)):
            f=Fr(q[0],y,q[1],*(n*s));text(f,ch,.42*s,H-.56-i*.58,.40,.088,(255,250,240))
    for i,t_ in enumerate(('BARNIMER HOF','RESTAURANT','SUSHI BAR','BOWLING','KEGELBAHN')):
        for s in(1,-1):f=Fr(q[0],y,q[1],*(n*s));text(f,t_,-.32*s,H-.42-i*.56,min(.13,.66/width(t_,1.)),.088,(60,44,42));f.box(-.32*s-.36,-.32*s+.36,H-.62-i*.56,H-.61-i*.56,.08,.084,64,(180,176,170))
    fr.face([(-.72,H-.55),(-1.12,H-.95),(-.72,H-1.35)],.0,64,k['bg']);fr.face([(-.72,H-.55),(-1.12,H-.95),(-.72,H-1.35)],-.001,64,k['bg'],True)
    for s in(1,-1):LAMP.append((fr.P(.1,H-1.2,.5*s),6.,(255,120,100),1.7,(n[0]*s,n[1]*s)))
    ST['pylon']+=1;return 1
def flag(p,k):
    q=spot(p,.1)
    if q is None:return 0
    y=gy(*q);H=k.get('h',7.);post(q[0],q[1],H,.045,(214,216,218));rod((q[0],y+H,q[1]),(q[0],y+H+.05,q[1]),.06,(214,216,218));A,t,n=side(q);a=t*.9+n*.35;a/=np.linalg.norm(a);fr=Fr(q[0],y,q[1],-a[1],a[0]);w,h=1.15,3.0;rod(fr.P(0,H-.12),fr.P(w,H-.12),.014,(214,216,218));R=[(228,40,40),(240,140,30),(244,220,50),(40,150,70),(40,80,180),(120,50,140)];rnd=random.Random(int(q[0]*10))
    ph=rnd.random()*6;W=lambda u,v:.10*math.sin(u*4.2+ph+v*.8)*u/w;n_=6
    for i in range(n_):
        for j in range(6 if k.get('sym')=='rainbow' else 3):
            m=6 if k.get('sym')=='rainbow' else 3;u0,u1=w*i/n_+.02,w*(i+1)/n_+.02;v1,v0=H-.14-h*j/m,H-.14-h*(j+1)/m;c=R[j] if m==6 else sh(k['rgb'],.93+.14*((i%2)))
            for s in(1,-1):quad(64,c,fr.P(u0,v0,W(u0,v0)),fr.P(u1,v0,W(u1,v0)),fr.P(u1,v1,W(u1,v1)),fr.P(u0,v1,W(u0,v1)),fr.N(0,0,s))
    ST['flag']+=1;return 1
def run(p,off,l,f,name,step=2.,gap=1.2,house=True):
    """a line parallel to the street: calls f(a,b,i) for the free pieces"""
    A,t=axis(p);r=np.array([t[1],-t[0]]);o=(np.asarray(p)-A)@r;P=[]
    for s in np.arange(-l/2,l/2+.01,step):
        c=np.asarray(p)+t*s;A2,t2=axis(c);t2=t2 if t2@t>0 else -t2;P.append(A2+np.array([t2[1],-t2[0]])*o)
    n=0;good=[]
    for a,b in zip(P,P[1:]):
        m=(a+b)/2;g=.5*step<np.linalg.norm(b-a)<1.7*step and not any(net.sd(*x)>-.4 for x in(a,m,b)) and min(FL[FS.nearest(Point(x))].distance(Point(x)) for x in(a,m,b))>gap and all(GT.query(x)[0]>gates[GT.query(x)[1],2]/2+.8 for x in(a,m,b)) and all(TT.query(x)[0]>.45 for x in(a,m,b)) and all(OT.query(x)[0]>.5 for x in(a,m,b)) and (not house or min(wall(x[0],x[1],gy(*x)+1.) for x in(a,b))>.45)
        good.append(g)
    for i,(a,b) in enumerate(zip(P,P[1:])):
        if good[i]:f(a,b,i,i==0 or not good[i-1],i==len(good)-1 or not good[i+1]);n+=1
    ST[name+' m']+=int(n*step);return n
def frame(a,b):
    d=b-a;L=float(np.linalg.norm(d));d/=L;m=(a+b)/2;_,_,n=side(m);nn=np.array([-d[1],d[0]]);nn=nn if nn@n>0 else -nn;fr=Fr(a[0],gy(*a),a[1],*nn)
    if fr.t[0]*d[0]+fr.t[2]*d[1]<0:fr=Fr(b[0],gy(*b),b[1],*nn);dy=gy(*a)-gy(*b)
    else:dy=gy(*b)-gy(*a)
    return fr,L,dy
def strip(fr,L,dy,v0,v1,k,f,m,c,skip='b'):
    """box that follows the slope"""
    P=lambda u,v,w:fr.P(u,v+dy*u/L,w)
    for q,a,bb,d,e,n in(('f',(0,v0,f),(L,v0,f),(L,v1,f),(0,v1,f),(0,0,1)),('k',(0,v0,k),(L,v0,k),(L,v1,k),(0,v1,k),(0,0,-1)),('r',(L,v0,k),(L,v0,f),(L,v1,f),(L,v1,k),(1,0,0)),('l',(0,v0,k),(0,v0,f),(0,v1,f),(0,v1,k),(-1,0,0)),('t',(0,v1,k),(L,v1,k),(L,v1,f),(0,v1,f),(0,1,0)),('b',(0,v0,k),(L,v0,k),(L,v0,f),(0,v0,f),(0,-1,0))):
        if q not in skip:quad(m,c,P(*a),P(*bb),P(*d),P(*e),fr.N(*n))
def plainwall(q,n,y,w,h,z):
    """the nearest stretch of wall without window for a sign"""
    t=np.array([-n[1],0,n[0]]);O=np.array([q[0]+n[0]*2.2,y,q[1]+n[1]*2.2]);U=np.arange(-9,9.01,.2);V=np.arange(1.9,6.6,.15);P=O[None,None]+t[None,None]*U[:,None,None]+UPV[None,None]*V[None,:,None];r,i=TOWN.ray(P.reshape(-1,3),[-n[0],0,-n[1]],4.5);r=r.reshape(len(U),-1);m=np.where(i>=0,TOWN.M[i],0).reshape(r.shape);f=r[np.isfinite(r)]
    if not len(f):return None
    b=np.median(f);g=(abs(r-b)<.08)&(m!=32)&(m!=34);nu,nv=int(math.ceil(w/.2))+1,int(math.ceil(h/.15))+1;best=None
    for a in range(len(U)-nu+1):
        for c in range(len(V)-nv+1):
            if g[a:a+nu,c:c+nv].all():
                u,v=U[a]+(nu-1)*.1,V[c]+(nv-1)*.075;d=abs(u)+1.4*abs(v-z)
                if best is None or d<best[0]:best=(d,u,v,b)
    return best
def rail(k):
    c=k['rgb'];H=1.05
    def f(a,b,i,first,last):
        ya,yb=gy(*a),gy(*b);A=lambda h:np.array([a[0],ya+h,a[1]]);B=lambda h:np.array([b[0],yb+h,b[1]])
        for h in((H,.55) if not k.get('bars') else (H,.14)):rod(A(h),B(h),.024,c,64,6,cap=False)
        for x,y,z in([(a[0],ya,a[1])] if not last else [(a[0],ya,a[1]),(b[0],yb,b[1])]):rod((x,y-.1,z),(x,y+H,z),.026,c,64,6)
        if k.get('bars'):
            for e in np.linspace(.04,.96,16):p=A(.14)*(1-e)+B(.14)*e;rod(p,p+UPV*(H-.14),.007,c,64,3,cap=False)
        seg(a,b,H)
    return f
def lograil(a,b,i,first,last):
    r=random.Random(int(a[0]*7));c=(122,94,70);y0,y1=gy(*a),gy(*b);h=.42+(.10 if i%2 else 0);A=np.array([a[0],y0+h,a[1]]);B=np.array([b[0],y1+h,b[1]]);e=(B-A)/np.linalg.norm(B-A);rod(A-e*.22,B+e*.22,.085,sh(c,.9+.2*r.random()),64,8)
    for p,y in((a,y0),(b,y1)):rod((p[0],y-.1,p[1]),(p[0],y+.52,p[1]),.095,sh(c,.82),64,8)
    seg(a,b,.6)
def sheet(k):
    def f(a,b,i,first,last):
        fr,L,dy=frame(a,b);n=max(1,round(L/.25));r=random.Random(i*7+1)
        for j in range(n):
            u=L*j/n;q=L/n;c=sh(k['rgb'],.84+.3*r.random())
            if r.random()<.12:c=(118,86,66)
            P=[(0,0),(q*.5,0),(q*.62,.045),(q*.88,.045),(q,0)]
            for (x0,w0),(x1,w1) in zip(P,P[1:]):
                for s in(1,-1):quad(64,sh(c,1 if w0==w1==0 else 1.08 if w0==w1 else .9),fr.P(u+x0,.04+dy*u/L,w0),fr.P(u+x1,.04+dy*u/L,w1),fr.P(u+x1,k['h']+dy*u/L,w1),fr.P(u+x0,k['h']+dy*u/L,w0),fr.N((w0-w1)/q*3,0,1)*s)
        seg(a,b,k['h'])
    return f
def screen(k):
    def f(a,b,i,first,last):
        fr,L,dy=frame(a,b);r=random.Random(i+5);strip(fr,L,dy,-.05,.52,-.10,.10,64,(132,130,126),'b')
        for x in range(7):
            for y in range(2):u=L*x/7;c=sh((150,146,140),.72+.5*r.random());fr2=[(u+.02,.03+y*.24),(u+L/7-.02,.03+y*.24),(u+L/7-.02,.25+y*.24),(u+.02,.25+y*.24)];fr.face([(p,q+dy*p/L) for p,q in fr2],.106,64,c)
        nx_,ny_=16,9
        for x in range(nx_):
            for y in range(ny_):
                e=(k['h']-.56)/ny_;u=L*x/nx_;v=.56+y*e;c=sh(k['rgb'],.74+.40*r.random());d=[(r.random()-.5)*.07 for _ in range(4)];q=[(u,v),(u+L/nx_,v),(u+L/nx_,v+e),(u,v+e)]
                fr.face([(p,z+dy*p/L) for p,z in q],.012,64,c);fr.face([(p,z+dy*p/L) for p,z in q],-.012,64,sh(c,.9),True)
        for x in(0,L):rod(fr.P(x,-.1+dy*x/L),fr.P(x,k['h']+.06+dy*x/L),.03,(70,90,80))
        seg(a,b,k['h'])
    return f
def plain(k,mat=6,w=.10,relief=False):
    def f(a,b,i,first,last):
        fr,L,dy=frame(a,b);H=k['h'];r=random.Random(i*3);strip(fr,L,dy,-.15,H,-w,w,mat,sh(k['rgb'],.95+.1*r.random()));strip(fr,L,dy,H,H+.05,-w-.04,w+.04,64,sh(k['rgb'],1.12))
        if relief:
            strip(fr,L,dy,H+.05,H+.08,-w-.06,w+.06,64,(150,84,64))
            for s,bk in((w+.012,False),(-w-.012,True)):
                fr.face([(.28,.55+dy*.28/L),(L-.28,.55+dy*(L-.28)/L),(L-.28,H-.28+dy*(L-.28)/L),(.28,H-.28+dy*.28/L)],s,64,(214,186,150),bk)
                for j in range(5):
                    u=.45+(L-.9)*j/4;c=sh((190,158,122),.9+.2*r.random());g=dy*u/L;fr.face([(u-.1,H*.60+g-.1),(u+.1,H*.60+g-.1),(u+.13,H*.60+g+.06),(u,H*.60+g+.2),(u-.13,H*.60+g+.06)],s*1.05,64,c,bk)
            for x in([0] if not last else [0,L]):fr.box(x-.19,x+.19,dy*x/L-.15,dy*x/L+H+.16,-.19,.19,mat,k['rgb']);fr.box(x-.24,x+.24,dy*x/L+H+.16,dy*x/L+H+.22,-.24,.24,64,(150,84,64))
        seg(a,b,H)
    return f
def ribs(k):
    def f(a,b,i,first,last):
        fr,L,dy=frame(a,b);n=int(L/.17);strip(fr,L,dy,-.15,k['h'],-.12,.05,6,(196,192,184))
        for j in range(n):u=(j+.5)*L/n;fr.box(u-.055,u+.055,-.1+dy*u/L,k['h']-.02+dy*u/L,.05,.085,6,(204,200,192),'kb')
        seg(a,b,k['h'])
    return f
def picket(a,b,i,first,last):
    fr,L,dy=frame(a,b);strip(fr,L,dy,-.1,.32,-.12,.12,6,(120,122,124));n=int(L/.13)
    for v in(.45,.95):strip(fr,L,dy,v,v+.06,-.045,-.012,64,(226,226,222),'')
    for j in range(n):
        u=(j+.5)*L/n;g=dy*u/L;fr.box(u-.04,u+.04,.36+g,1.02+g,-.012,.01,64,(238,238,234),'bt')
        for s in(.01,-.012):fr.face([(u-.04,1.02+g),(u+.04,1.02+g),(u,1.10+g)],s,64,(238,238,234),s<0)
    if i%2==0 or first:fr.box(-.15,.15,-.1,1.22,-.15,.15,6,(120,122,124));fr.box(-.19,.19,1.22,1.27,-.19,.19,6,(150,150,148))
    seg(a,b,1.1)
def sitefence(a,b,i,first,last):
    fr,L,dy=frame(a,b);H=2.;P=lambda u,v:fr.P(u,v+dy*u/L);c=(176,182,184)
    for p,q in((P(.03,.12),P(.03,H)),(P(L-.03,.12),P(L-.03,H)),(P(.03,H),P(L-.03,H)),(P(.03,.12),P(L-.03,.12))):rod(p,q,.021,c,64,5,cap=False)
    n=int(L/.14)
    for j in range(1,n):
        u=L*j/n
        for s in(1,-1):quad(64,c,P(u-.003,.12),P(u+.003,.12),P(u+.003,H),P(u-.003,H),fr.N(0,0,s))
    for v in(.55,1.0,1.45):
        for s in(1,-1):quad(64,c,P(.03,v),P(L-.03,v),P(L-.03,v+.006),P(.03,v+.006),fr.N(0,0,s))
    fr.box(-.12,.12,-.05,.13,-.34,.34,6,(150,146,138));seg(a,b,H)
def oldmesh(a,b,i,first,last):
    fr,L,dy=frame(a,b);H=1.35;P=lambda u,v,w=0:fr.P(u,v+dy*u/L,w);c=(136,92,64)
    fr.box(-.055,.055,-.2,H+.12,-.055,.055,6,(158,140,120));n=int(L/.16)
    for j in range(-9,n):
        for d in(1,-1):
            u0,u1=j*L/n,j*L/n+H;p=[(u0,.05),(u1,H)] if d>0 else [(u0,H),(u1,.05)];lo,hi=max(0,u0),min(L,u1)
            if hi-lo<.05:continue
            y=lambda u:p[0][1]+(p[1][1]-p[0][1])*(u-u0)/(u1-u0)
            for s in(1,-1):quad(64,c,P(lo,y(lo)-.004),P(hi,y(hi)-.004),P(hi,y(hi)+.004),P(lo,y(lo)+.004),fr.N(0,0,s))
    for v in(.06,H):
        for s in(1,-1):quad(64,c,P(0,v-.004),P(L,v-.004),P(L,v+.004),P(0,v+.004),fr.N(0,0,s))
    seg(a,b,H)
def bin_(x,z,n,c,lid):
    y=gy(x,z);fr=Fr(x,y,z,*n);l=lambda u,v:.5*(.42+.12*v/1.0);
    for s in(1,-1):
        fr2=[(-.21,.06),(.21,.06),(.27,1.0),(-.27,1.0)];P=[fr.P(u,v,s*(.23+.10*v)) for u,v in fr2];quad(64,c,*P,fr.N(0,-.1,s))
        P=[fr.P(s*(.21+.06*v),v,w) for v,w in((.06,-.23),(.06,.23),(1.,.33),(1.,-.33))];quad(64,sh(c,.9),*P,fr.N(s,-.06,0))
    fr.box(-.29,.29,1.0,1.06,-.36,.36,64,lid);rod(fr.P(-.29,1.02,-.40),fr.P(.29,1.02,-.40),.02,sh(c,.7),64,5);[rod(fr.P(s*.27,.10,-.27),fr.P(s*.32,.10,-.27),.10,(24,24,26),64,9) for s in(1,-1)];SOLID.append([x,z,.3,y-.1,y+1.05]);free.own.append((x,z))
def ruin(j,tags):
    """the empty concrete hall at the corner of Waldheimstrasse and Rosenstrasse: no windows any more, wide dark openings, slab joints, spray paint"""
    P=HOUSE[j];C_=(166,161,151)
    l=list(P.exterior.coords);k=0
    for a,b in zip(l,l[1:]):
        a,b=np.array(a),np.array(b);e=b-a;L=np.linalg.norm(e)
        if L<9:continue
        e/=L;n=np.array([-e[1],e[0]]);c=(a+b)/2;n=n if not P.contains(Point(*(c+n*.4))) else -n;y=float(ground(*(c+n*1.)));t,i=TOWN.ray([[c[0]+n[0]*2,y+3.,c[1]+n[1]*2]],[-n[0],0,-n[1]],4.)
        if not np.isfinite(t[0]):continue
        q=c+n*(2-t[0]);fr=Fr(q[0],y,q[1],*n);r_,_=TOWN.ray([[c[0]+n[0]*2+0*u,y+v,c[1]+n[1]*2] for u in(0,) for v in np.arange(3.,8.,.1)],[-n[0],0,-n[1]],4.);H=float(np.arange(3.,8.,.1)[np.isfinite(r_)&(abs(r_-t[0])<.12)].max()) if np.isfinite(r_).any() else 5.3
        fr.box(-L/2-.17,L/2+.17,-.25,H,-.02,.17,6,C_)
        for u in np.arange(-L/2+3,L/2-1,3.):fr.face([(u-.018,.3),(u+.018,.3),(u+.018,H),(u-.018,H)],.176,64,(96,92,86))
        fr.face([(-L/2+.2,3.02),(L/2-.2,3.02),(L/2-.2,3.06),(-L/2+.2,3.06)],.176,64,(96,92,86))
        for f,w in(((-.26,5.6),(.20,6.4)) if L>24 else ((.08,4.4),) if L>13 else ()):
            u=f*L;fr.face([(u-w/2,.12),(u+w/2,.12),(u+w/2,2.86),(u-w/2,2.86)],.18,64,(17,17,18));fr.box(u-w/2-.34,u+w/2+.34,2.86,3.24,.1,.40,6,(166,162,152))
            for v in(u-w/2-.17,u+w/2+.17):fr.box(v-.17,v+.17,-.1,2.86,.1,.40,6,(162,158,148))
            for v in(-.18,.16):fr.box(u+v*w-.11,u+v*w+.11,.05,2.86,.17,.30,6,(120,117,110))
        for tag,col,f,h in tags[k:k+2] if L>13 else ():text(fr,tag,f*L,1.05,h,.185,col,64,.22);k+=1
        ST['ruin fronts']+=1
ruin(310,[('NEB 27',(40,70,170),-.02,.95),('BSD',(190,40,44),.42,1.05),('B109',(24,24,26),.36,.9),('BASDORF',(36,120,70),-.02,1.0),('27',(40,70,170),-.3,1.1),('NEB',(24,24,26),.3,.9)])
for kind,ph,px,off,k in Q.O:
    if kind=='hit':continue
    c0,h=cam(ph);p=place(ph,px,off,k.get('d'));w=0
    if kind=='banner':w=banner(p,k,c0)
    elif kind=='board':w=board(p,k,c0)
    elif kind=='pylon':w=pylon(p,k,c0)
    elif kind=='flag':w=flag(p,k)
    elif kind=='pole':
        q=spot(p,.05)
        if q is not None:post(q[0],q[1],k['h'],.05,(206,208,210));y=gy(*q);dome((q[0],y+k['h'],q[1]),.07,.08,(206,208,210));w=1;ST['flag pole']+=1
    elif kind=='beachflag':
        q=spot(p,.1)
        if q is not None:
            y=gy(*q);H=k['h'];post(q[0],q[1],1.,.02,(60,62,64));A,t,n=side(q);fr=Fr(q[0],y,q[1],*n);C=[(.0,.9),(.0,H-1.2),(.12,H-.55),(.38,H-.12),(.62,H)]
            for a,b in zip(C,C[1:]):rod(fr.P(*a),fr.P(*b),.012,(60,62,64),64,5)
            E=[(.02,1.0),(.62,1.45),(.82,2.4),(.80,H-.6),(.62,H),(.38,H-.12),(.12,H-.55),(.02,H-1.2)]
            for s,bk in((.004,False),(-.004,True)):fr.face(E,s,64,k['rgb'],bk);fr.face([(.02,1.),(.62,1.45),(.7,1.8),(.02,1.55)],s*1.6,64,(196,40,44),bk)
            w=1;ST['beach flag']+=1
    elif kind=='wallsign':
        j=k['b']
        w=0
        from shapely.geometry import LineString as LS
        P=HOUSE[j];l=list(P.convex_hull.exterior.coords) if P.geom_type!='Polygon' else list(P.exterior.coords);best=None;c1,dr,_=line(ph,px)
        for a,b in zip(l,l[1:]):
            a,b=np.array(a),np.array(b);e=b-a;L=np.linalg.norm(e)
            if L<k['w']*.8:continue
            e/=L;n=np.array([-e[1],e[0]]);n=n if not P.buffer(.01).contains(Point(*((a+b)/2+n*.3))) else -n
            if n@(c1-(a+b)/2)<0:continue
            M=np.array([dr,-e]).T
            if abs(np.linalg.det(M))<1e-6:continue
            s,u=np.linalg.solve(M,a-c1);u=min(max(u,k['w']/2+.1),max(k['w']/2+.1,L-k['w']/2-.1));q=a+e*u;v=abs(math.atan2(*(np.array([dr[0]*(q-c1)[1]-dr[1]*(q-c1)[0],dr@(q-c1)]))))+.002*np.linalg.norm(q-c1)
            if best is None or v<best[0]:best=(v,q,n)
        if best:
            v,q,n=best;y=gy(*(q+n*.8));H=k['z'];t,i=TOWN.ray([[q[0]+n[0]*2.2,y+H,q[1]+n[1]*2.2]],[-n[0],0,-n[1]],4.)
            if np.isfinite(t[0]):q=q+n*(2.2-t[0]) if abs(2.2-t[0])<1.6 else q
            for f_ in(1.,.85,.7,.55):
                B_=plainwall(q,n,y,k['w']*f_,k['h']*f_,H)
                if B_:break
            if B_:k=dict(k,w=k['w']*f_,h=k['h']*f_);_,u_,H,b_=B_;q=q+n*(2.2-b_)+np.array([-n[1],n[0]])*u_
            fr=Fr(q[0],y,q[1],*n)
            if k['bg'] is not None:fr.box(-k['w']/2,k['w']/2,H-k['h']/2,H+k['h']/2,.02,.09,64,k['bg'])
            if k.get('up'):
                hh=min(.3,k['h']/len(k['txt'])*.62)
                for a_,ch in enumerate(k['txt']):text(fr,ch,0,H+k['h']/2-(a_+1)*k['h']/len(k['txt'])+hh*.3,hh,.098,k['fg'])
            else:words(fr,k['txt'],k['w'],k['h'],H-k['h']/2,k['fg'],.098 if k['bg'] is not None else .05,False)
            LAMP.append((fr.P(0,H,.6),max(4.,k['w']*1.6),k['fg'] if k['bg'] is None else (255,236,206),1.2,(n[0],n[1])));w=1;ST['sign on a house']+=1
    elif kind=='rail':w=run(p,off,k['l'],rail(k),'railing')
    elif kind=='lograil':w=run(p,off,k['l'],lograil,'log rail',3.)
    elif kind=='sheetfence':w=run(p,off,k['l'],sheet(k),'sheet fence')
    elif kind=='screen':w=run(p,off,k['l'],screen(k),'green screen',2.5)
    elif kind=='wall':w=run(p,off,k['l'],plain(k),'concrete wall',2.5)
    elif kind=='reliefwall':w=run(p,off,k['l'],plain(k,1,.13,True),'relief wall',2.6)
    elif kind=='ribwall':w=run(p,off,k['l'],ribs(k),'retaining wall',2.,.5)
    elif kind=='picket':w=run(p,off,k['l'],picket,'white pickets')
    elif kind=='sitefence':w=run(p,off,k['l'],sitefence,'site fence',3.5)
    elif kind=='oldmesh':w=run(p,off,k['l'],oldmesh,'old mesh',2.8)
    elif kind=='bins':
        A,t,n=side(p);N=k.get('k',4);C=[((36,38,40),(36,38,40)),((36,38,40),(230,196,40)),((104,70,46),(104,70,46)),((34,84,176),(34,84,176))];g=0
        for i in range(N):
            q=np.asarray(p)+t*(i-N/2)*.72
            if not ok(*q,.05,plot=True,fence=.5):c,l=C[0] if N>6 else C[(i*3+1)%4];bin_(q[0],q[1],n,c,l);g+=1
        w=g;ST['bins']+=g
    elif kind=='showcase':
        _,t,n=side(p);q=spot(p,.3,lambda q:not ok(*(np.array(q)+t*.6)) and not ok(*(np.array(q)-t*.6)))
        if q is not None:
            y=gy(*q);fr=Fr(q[0],y,q[1],*n);[post(*(q+t*s*.72),2.15,.035,(96,100,102)) for s in(1,-1)];fr.box(-.70,.70,.95,2.0,-.05,.05,64,(110,114,116));fr.face([(-.64,1.0),(.64,1.0),(.64,1.94),(-.64,1.94)],.052,64,(222,218,206));r=random.Random(int(px));fr.box(-.76,.76,2.0,2.06,-.12,.14,64,(96,100,102))
            for a in range(6):u=-.42+.42*(a%3);v=1.08+.44*(a//3);c=r.choice([(250,250,246),(248,232,170),(196,222,236),(240,206,196)]);fr.face([(u-.15,v),(u+.15,v),(u+.15,v+.36),(u-.15,v+.36)],.055,64,c);[fr.box(u-.11,u+.11-.05*(b%2),v+.28-b*.06,v+.30-b*.06,.055,.057,64,(90,90,94)) for b in range(4)]
            w=1;ST['notice board']+=1
    elif kind=='postblock':
        q=spot(p,.2,plot=True);_,t,n=side(p)
        if q is not None:
            y=gy(*q);fr=Fr(q[0],y,q[1],*n);[post(*(q+t*s*.4),1.5,.03,(110,114,116)) for s in(1,-1)];fr.box(-.55,.55,.82,1.5,-.2,.2,64,(168,172,174))
            for a in range(8):u=-.41+.273*(a%4);v=.86+.32*(a//4);fr.box(u-.125,u+.125,v,v+.29,.2,.212,64,(186,190,192));fr.box(u-.10,u+.10,v+.20,v+.235,.212,.216,64,(70,74,76));fr.box(u-.06,u+.06,v+.10,v+.14,.212,.216,64,(244,244,240))
            w=1;ST['letter boxes']+=1
    elif kind=='lampad':
        i=OT.query(p)[1];d=[(math.hypot(l[0]-p[0],l[2]-p[1]),l) for l in json.load(open('/home/claude/oldlights.json')) if l[3]<5]+[(math.hypot(q['x']-p[0],q['z']-p[1]),(q['x'],q['l'][1],q['z'])) for q in pickle.load(open('/home/claude/lt/poles.pkl','rb'))];d.sort(key=lambda e:e[0])
        if d[0][0]<25:
            l=d[0][1];A,t,n=side((l[0],l[2]));y=gy(l[0],l[2]);fr=Fr(l[0],y,l[2],*t);fr.box(.06,.72,2.35,3.4,-.012,.012,64,k['bg'])
            for s in(1,-1):f=Fr(l[0],y,l[2],*(t*s));text(f,'BURGER',.39*s,2.85,.11,.018,k['fg']);f.box(.39*s-.22,.39*s+.22,2.55,2.62,.012,.016,64,k['fg'])
            w=1;ST['plate on a lamp']+=1
    elif kind=='signalbox':
        q=spot(p,1.4,reach=9.)
        if q is not None:
            _,t,n=side(q);y=gy(*q);fr=Fr(q[0],y,q[1],*n);fr.box(-1.,1.,-.2,1.25,-1.,1.,64,(44,120,72));fr.box(-1.,1.,1.25,1.75,-1.,1.,64,(238,238,234));fr.box(-1.,1.,1.75,2.55,-1.,1.,64,(228,232,234));fr.box(-1.,1.,2.55,3.0,-1.,1.,64,(70,140,190));fr.box(-1.25,1.25,3.0,3.12,-1.25,1.25,64,(128,112,92))
            for a in range(4):
                e=a*math.pi/2;f=Fr(q[0],y,q[1],n[0]*math.cos(e)-n[1]*math.sin(e),n[0]*math.sin(e)+n[1]*math.cos(e))
                for u in(-.62,0,.62):f.face([(u-.25,1.82),(u+.25,1.82),(u+.25,2.48),(u-.25,2.48)],1.006,64,(64,78,88));f.box(u-.27,u+.27,1.79,1.82,1.,1.03,64,(238,238,234))
                text(f,'NEB',.45 if a%2 else -.45,1.36,.27,1.008,(34,84,160))
            fr.box(-.38,.38,-.02,1.95,1.,1.03,64,(36,104,62));SOLID.append([q[0],q[1],1.25,y-.2,y+3.]);free.own.append(tuple(q));w=1;ST['old signal box']+=1
    elif kind=='mirror':
        q=spot(p,.1)
        if q is not None:
            n=c0-q;n/=np.linalg.norm(n);y=gy(*q);post(q[0],q[1],2.5,.035);fr=Fr(q[0],y+2.75,q[1],*n);P=[(.42*math.cos(a),.42*math.sin(a)) for a in np.arange(20)*math.pi/10]
            for i in range(20):a,b=P[i],P[(i+1)%20];fr.face([a,b,(b[0]*.82,b[1]*.82),(a[0]*.82,a[1]*.82)],.07,64,(206,34,34) if i//2%2 else (240,240,238))
            fr.face([(u*.83,v*.83) for u,v in P],.06,98,(200,210,214));fr.face([(-u,v) for u,v in P],.0,64,(70,72,74),True);w=1;ST['traffic mirror']+=1
    elif kind=='stele':
        q=spot(p,.4,plot=True)
        if q is not None:_,t,n=side(q);y=gy(*q);fr=Fr(q[0],y,q[1],*t);fr.box(-.5,.5,-.1,k['h'],-.06,.06,64,(236,236,232));fr.box(-.53,.53,-.1,.12,-.1,.1,64,(120,122,124));SOLID.append([q[0],q[1],.4,y-.1,y+k['h']]);w=1;ST['stele']+=1
    elif kind=='speed':
        q=spot(p,.1)
        if q is not None:
            n=c0-q;n/=np.linalg.norm(n);y=gy(*q);post(q[0],q[1],3.4,.035);fr=Fr(q[0],y,q[1],*n);fr.box(-.33,.33,2.35,3.2,-.06,.06,64,(28,30,32));fr.face([(-.35,2.33),(.35,2.33),(.35,3.22),(-.35,3.22)],-.001,64,(206,40,40));text(fr,'28',0,2.45,.38,.066,(60,240,90),136,.2);text(fr,'SIE FAHREN',0,3.03,.075,.066,(240,240,236));fr.box(-.4,.4,3.42,3.45,-.25,.25,64,(24,32,56));w=1;ST['speed display']+=1
    elif kind=='binbox':
        q=spot(p,.5,plot=True)
        if q is not None:
            _,t,n=side(q);y=gy(*q);fr=Fr(q[0],y,q[1],*n);c=(126,88,70);fr.box(-.37,.37,.0,.06,-.40,.40,64,sh(c,.6))
            for i in range(9):fr.box(-.37,.37,.08+i*.13,.19+i*.13,-.40,.40,64,sh(c,.86+.05*(i%4)))
            fr.box(-.42,.42,1.24,1.30,-.46,.46,64,sh(c,.75));fr.box(-.36,.36,1.30,1.36,-.40,.40,64,sh(c,.8));SOLID.append([q[0],q[1],.42,y,y+1.3]);w=1;ST['bin box']+=1
    elif kind=='postbox':w=1
    if not w:MISS.append((kind,ph,px))
# ---- things at fixed places (Mapillary, second part): brick wall with spray paint, crash barrier, boulders, transformer kiosk, clothes container, entrance sign, bench
def pline(pts,step):
    """points every step metres along a line"""
    P=[np.array(p,float) for p in pts];o=[P[0]]
    for a,b in zip(P,P[1:]):
        n=max(1,round(np.linalg.norm(b-a)/step));o+=[a+(b-a)*i/n for i in range(1,n+1)]
    return o
def frame2(a,b,toward):
    d=b-a;L=float(np.linalg.norm(d));d/=L;nn=np.array([-d[1],d[0]]);nn=nn if nn@(np.asarray(toward)-(a+b)/2)>0 else -nn;fr=Fr(a[0],gy(*a),a[1],*nn)
    if fr.t[0]*d[0]+fr.t[2]*d[1]<0:fr=Fr(b[0],gy(*b),b[1],*nn);return fr,L,gy(*a)-gy(*b)
    return fr,L,gy(*b)-gy(*a)
def grafwall(k):
    P=pline(k['pts'],3.1);H=k['h'];road=np.array([-330.,250.]);r=random.Random(5);u0=0;tags=list(k['tags']);C_=k['rgb']
    for i,(a,b) in enumerate(zip(P,P[1:])):
        fr,L,dy=frame2(a,b,road);strip(fr,L,dy,-.25,H,-.13,.13,1,sh(C_,.93+.12*r.random()));strip(fr,L,dy,H,H+.07,-.19,.19,1,sh(C_,.80));strip(fr,L,dy,-.25,.22,-.17,.17,6,(132,126,118),'b')
        for e in([0] if i<len(P)-2 else [0,L]):fr.box(e-.21,e+.21,dy*e/L-.25,dy*e/L+H+.12,-.21,.21,1,sh(C_,.90));fr.box(e-.26,e+.26,dy*e/L+H+.12,dy*e/L+H+.19,-.26,.26,6,(150,144,134))
        for t in[t for t in tags if u0<=t[0]<u0+L]:
            q=t[0]-u0;q=min(max(q,.9),L-.9)
            if fr.t@np.array([b[0]-a[0],0,b[1]-a[1]])<0:q=L-q
            h=t[2];W_=width(t[1],h);h=h*min(1,(L-.6)/W_);c=t[3];v=.55+.35*r.random() if h<1.2 else .38
            text(fr,t[1],q,v+dy*q/L,h,.142,sh(c,.55),64,.34);text(fr,t[1],q,v+dy*q/L,h,.147,c,64,.19)
        seg(a,b,H);u0+=L
    ST['brick wall with paint m']+=int(u0);return 1
def guard(k):
    P=pline(k['pts'],2.);road=np.array([-330.,270.]);c=(176,180,182)
    for i,(a,b) in enumerate(zip(P,P[1:])):
        fr,L,dy=frame2(a,b,road);U=[(.45,.02),(.52,.085),(.58,.085),(.63,.03),(.68,.03),(.73,.085),(.79,.085),(.85,.02)]
        for (v0,w0),(v1,w1) in zip(U,U[1:]):
            for s in(1,-1):quad(64,sh(c,1.06 if w0==w1 else .92),fr.P(0,v0,w0+.06),fr.P(L,v0+dy,w0+.06),fr.P(L,v1+dy,w1+.06),fr.P(0,v1,w1+.06),fr.N(0,(w0-w1)*8,1)*s)
        for e in([0] if i<len(P)-2 else [0,L]):fr.box(e-.05,e+.05,dy*e/L-.3,dy*e/L+.80,-.07,.05,64,sh(c,.82))
        seg(a,b,.85)
    ST['crash barrier m']+=int(len(P)*2);return 1
def boulder(x,z,w,d,h,yaw,c,seed):
    """uneven block of granite with a flat-ish top"""
    r=random.Random(seed);y=gy(x,z);n=9;R=[]
    for j,(v,f) in enumerate(((-.12,1.),(.34,1.06),(.72,.92),(.97,.55))):
        ring=[]
        for i in range(n):
            a=2*math.pi*(i+.35*(j%2))/n;q=f*(.86+.26*r.random());u,v_=math.cos(a)*w/2*q,math.sin(a)*d/2*q;ring.append(np.array([x+u*math.cos(yaw)-v_*math.sin(yaw),y+h*v*(.93+.14*r.random()),z+u*math.sin(yaw)+v_*math.cos(yaw)]))
        R.append(ring)
    m=np.array([x,y+h*.35,z])
    for A,B in zip(R,R[1:]):
        for i in range(n):
            a,b,e,f=A[i],A[(i+1)%n],B[(i+1)%n],B[i];k=.86+.26*r.random();tri(6,sh(c,k),a,b,e,(a+b+e)/3-m);tri(6,sh(c,k*(.95+.1*r.random())),a,e,f,(a+e+f)/3-m)
    t=sum(R[-1])/n+np.array([0,h*.03,0])
    for i in range(n):tri(6,sh(c,1.02+.1*r.random()),R[-1][i],R[-1][(i+1)%n],t,UPV)
    SOLID.append([x,z,max(w,d)*.42,y-.2,y+h]);free.own.append((x,z))
def rocks(k):
    import json as js
    r=random.Random(56);F=js.load(open('/home/claude/rl/fronts56.json'))[str(k['plot'])];n=0
    WY=[(LineString(c['line']),c['w']/2+1.15) for c in js.load(open('/home/claude/rl/ways56.json'))]      # the drive and the path stay open
    for p in F:
        s=.9
        while s<p['L']-.7:
            a=(p['a'][0]+p['t'][0]*s-p['o'][0]*.55,p['a'][1]+p['t'][1]*s-p['o'][1]*.55)
            if all(l.distance(Point(a))>d_ for l,d_ in WY) and GT.query(a)[0]>gates[GT.query(a)[1],2]/2+1.0 and not paved(*a) and net.sd(*a)<-.6:w=r.uniform(.85,1.45);boulder(a[0],a[1],w,r.uniform(.65,.95),r.uniform(.62,1.18),r.random()*3,r.choice([(150,146,142),(168,150,138),(132,132,134),(176,166,152),(124,116,112)]),n+3);n+=1;s+=w+r.uniform(.35,1.1)
            else:s+=.5
    ST['boulders']+=n;return n
def trafo(k):
    x,z=k['at'];q=spot((x,z),1.7,reach=7.,plot=True)
    if q is None:return 0
    a=math.radians(k['yaw']);_,t,n=side(q);y=gy(*q);fr=Fr(q[0],y,q[1],*n);H=2.45;W_,D=1.75,1.35;r=random.Random(3)
    fr.box(-W_,W_,-.3,.16,-D,D,6,(126,124,118));fr.box(-W_+.05,W_-.05,.16,H,-D+.05,D-.05,6,(222,224,222));fr.box(-W_-.10,W_+.10,H,H+.17,-D-.10,D+.10,6,(150,150,146))
    for s_ in(-1,1):
        f=Fr(q[0],y,q[1],*(n*s_))
        for u in(-.62,.62):f.box(u-.55,u+.55,.22,2.15,D-.05,D-.02,64,(66,104,156));[f.box(u-.42,u+.42,.45+i*.07,.48+i*.07,D-.02,D-.005,64,(48,80,126)) for i in range(7)];f.box(u+.40,u+.46,1.15,1.3,D-.02,D+.02,64,(40,42,44))
        text(f,('E.DIS','NEB')[s_<0],-.1,1.55,.42,D-.012,(232,236,238),64,.16);text(f,('BSC','27')[s_<0],.35,.5,.62,D-.004,(206,60,66),64,.2)
    for s_ in(-1,1):
        f=Fr(q[0],y,q[1],*(np.array([-n[1],n[0]])*s_));f.face([(-1.25,.2),(1.25,.2),(1.25,1.15),(-1.25,1.15)],W_-.045,64,(74,116,168));text(f,('BASDORF','B109')[s_<0],0,.95,.6,W_-.04,((240,196,60),(230,232,234))[s_<0],64,.22);f.face([(-.12,1.95),(.12,1.95),(0,2.17)],W_-.04,64,(246,206,40))
    SOLID.append([q[0],q[1],1.75,y-.2,y+H]);free.own.append(tuple(q));ST['transformer kiosk']+=1;return 1
def clothes(k):
    q=spot(k['at'],.75,reach=8.,plot=True)
    if q is None:return 0
    a=math.radians(k['yaw']);n=np.array([math.sin(a),math.cos(a)]);y=gy(*q);fr=Fr(q[0],y,q[1],*n);c=(196,40,42)
    fr.box(-.56,.56,.05,1.62,-.52,.52,64,c,'t')
    pr=[(-.52,1.62),(.52,1.62),(.30,1.98),(-.52,2.02)]                 # sloping top with the flap
    for s_ in(1,-1):P=[fr.P(s_*.56,v,w) for w,v in pr];quad(64,sh(c,.92),*P,fr.N(s_,0,0))
    quad(64,sh(c,1.08),fr.P(-.56,1.62,.52),fr.P(.56,1.62,.52),fr.P(.56,1.98,.30),fr.P(-.56,1.98,.30),fr.N(0,.5,1));quad(64,sh(c,1.05),fr.P(-.56,1.98,.30),fr.P(.56,1.98,.30),fr.P(.56,2.02,-.52),fr.P(-.56,2.02,-.52),UPV);quad(64,sh(c,.85),fr.P(-.56,1.62,-.52),fr.P(.56,1.62,-.52),fr.P(.56,2.02,-.52),fr.P(-.56,2.02,-.52),fr.N(0,0,-1))
    fr.box(-.40,.40,1.70,1.76,.44,.56,64,(60,62,64));fr.face([(-.44,.70),(.44,.70),(.44,1.38),(-.44,1.38)],.524,64,(240,240,236));text(fr,'KLEIDER',0,1.12,.15,.53,(196,40,42));text(fr,'SCHUHE',0,.86,.15,.53,(196,40,42))
    SOLID.append([q[0],q[1],.62,y-.1,y+2.]);free.own.append(tuple(q));ST['clothes container']+=1;return 1
def pylonx(k):
    q=spot(k['at'],.35,reach=8.)
    if q is None:return 0
    a=math.radians(k['yaw']);n=np.array([math.sin(a),math.cos(a)]);y=gy(*q);H=k['h'];fr=Fr(q[0],y,q[1],*n);fr.box(-.75,.75,-.2,.18,-.24,.24,6,(140,138,132));fr.box(-.62,.62,.18,H,-.11,.11,64,(196,28,34));fr.box(-.65,.65,H,H+.04,-.13,.13,64,(120,20,24))
    for s_ in(1,-1):
        f=Fr(q[0],y,q[1],*(n*s_));f.face([(-.56,H-.72),(.56,H-.72),(.56,H-.10),(-.56,H-.10)],.114,64,(246,244,240));text(f,k['txt'],0,H-.54,.27,.119,(196,28,34),136,.2);text(f,k['sub'].upper(),0,H-1.02,.13,.115,(250,250,248),136)
        f.face([(-.36,H-1.95),(.36,H-1.95),(.36,H-1.23),(-.36,H-1.23)],.114,64,(36,84,164));text(f,'P',0,H-1.86,.52,.119,(250,250,248),64,.2)
        u=-1 if s_>0 else 1;f.face([(-.36*u,.62),(.10*u,.62),(.10*u,.74),(-.36*u,.74)],.115,64,(250,250,248));f.face([(.10*u,.48),(.42*u,.68),(.10*u,.88)],.115,64,(250,250,248))
        LAMP.append((fr.P(0,H-.5,.6*s_),5.,(255,120,110),1.3,(n[0]*s_,n[1]*s_)))
    SOLID.append([q[0],q[1],.62,y-.1,y+H]);free.own.append(tuple(q));ST['entrance sign']+=1;return 1
def benchw(k):
    q=spot(k['at'],.7,reach=6.)
    if q is None:return 0
    _,t,n=side(q);y=gy(*q);fr=Fr(q[0],y,q[1],*n);w=(238,238,234)
    for s_ in(-1,1):fr.box(s_*.70-.04,s_*.70+.04,-.1,.42,-.22,.24,64,(70,74,78));fr.box(s_*.70-.04,s_*.70+.04,.42,.92,-.26,-.19,64,(70,74,78))
    for a in range(4):fr.box(-.92,.92,.42,.455,-.20+a*.115,-.105+a*.115,64,sh(w,.94+.04*(a%2)))
    for a in range(3):fr.box(-.92,.92,.56+a*.13,.66+a*.13,-.19,-.155,64,sh(w,.95+.03*(a%2)))
    SOLID.append([q[0],q[1],.6,y-.1,y+.9]);free.own.append(tuple(q));ST['white bench']+=1;return 1
def bake(k):
    """traffic board: red and white stripes that fall towards the lane, on both sides"""
    q=spot(k['at'],.12,reach=3.)
    if q is None:return 0
    q=np.asarray(q,float);n=np.array(k['look'])-q;n/=np.linalg.norm(n);y=gy(*q);post(q[0],q[1],1.55,.03,(150,154,156));fr=Fr(q[0],y,q[1],*n);w,b,t=.125,.55,1.55;fr.box(-w,w,b,t,-.012,.012,64,(240,240,238))
    for s_ in(1,-1):
        f=Fr(q[0],y,q[1],*(n*s_))
        for i in range(-1,5):
            v=b+i*.25;P=[(-w,v),(w,v+.25),(w,v+.375),(-w,v+.125)];P=[(u,min(t,max(b,z))) for u,z in P]
            if P[2][1]-P[0][1]>.01:f.face(P if s_>0 else [(u,z) for u,z in P],.0135,64,(200,30,36))
    ST['narrowing boards']+=1;return 1
exec(open('/home/claude/rl/newb.py').read());n0_=len(geo.TRI);go();NEW_=(n0_,len(geo.TRI));pickle.dump([(list(p.exterior.coords)[:4],float(y)) for p,y in BOX],open('/home/claude/rl/newbox.pkl','wb'));pickle.dump(ZONE,open('/home/claude/rl/newzone.pkl','wb'))
for kind,k in getattr(Q,'XO',[]):
    if not globals()[kind](k):MISS.append((kind,k.get('at')))
for x,z,y in pickle.load(open('/home/claude/rl/trees.pkl','rb'))['young']:   # YOUNG trees: three stakes with a frame, as on the photos
    c=(150,128,100);P=[(x+.62*math.cos(a),z+.62*math.sin(a)) for a in(.3,.3+2*math.pi/3,.3+4*math.pi/3)]
    for i,(a,b) in enumerate(P):rod((a,y-.2,b),(a*.94+x*.06,y+2.05,b*.94+z*.06),.042,sh(c,.9+.08*i),64,7);q=P[(i+1)%3];rod((a*.94+x*.06,y+1.9,b*.94+z*.06),(q[0]*.94+x*.06,y+1.9,q[1]*.94+z*.06),.034,c,64,6)
    ST['staked young trees']+=1
pickle.dump(dict(tri=geo.TRI,solid=geo.SOLID,seg=geo.SEG,lamp=geo.LAMP,new=NEW_),open('/home/claude/rl/objs.pkl','wb'));print('triangles',len(geo.TRI),'posts',len(geo.SOLID),'walls',len(geo.SEG));print(dict(ST));print('no room for',MISS)
