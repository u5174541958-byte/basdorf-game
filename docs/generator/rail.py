"""tracks from OpenStreetMap, sleepers, parked trains (only the first zone)"""
from houses import *
import seam
def railway(W):
    v=World();v.begin('s','rail');[v.box((0,.055,(k-1.5)*.65),0,(2.5,.13,.26),(150,146,138),CONC,0,'u') for k in range(4)];W.models['sleeper']=dict(lod=[np.concatenate(v.o.tri[0])],dist=[95],noshadow=1)
    for g,w,k,n,i in roads(('rail',)):
        q,d,s=rs(smooth(g,2),2.6)
        for k_,(a,b,da,db) in enumerate(zip(q,q[1:],d,d[1:])):
            if k_%24==0:W.begin(f'Gleis {i}-{k_//24}','rail','OpenStreetMap',True,900,120)
            c_=seam.clip(a,b)                                             # exactly up to the border, the next zone goes on from there
            if c_ is None:continue
            a,b=c_
            ya,yb=ground(*a),ground(*b)
            for s_ in(-1,1):
                na,nb=np.array((da[1],-da[0]))*s_*.7175,np.array((db[1],-db[0]))*s_*.7175
                for o0,o1,y0,y1,c in((-.035,.035,.27,.27,(150,148,146)),(-.035,-.035,.12,.27,(96,72,56)),(.035,.035,.27,.12,(96,72,56))):
                    P=[np.array((a[0]+na[0]*(1+o0/.7175),ya+y0,a[1]+na[1]*(1+o0/.7175))),np.array((b[0]+nb[0]*(1+o0/.7175),yb+y0,b[1]+nb[1]*(1+o0/.7175))),np.array((b[0]+nb[0]*(1+o1/.7175),yb+y1,b[1]+nb[1]*(1+o1/.7175))),np.array((a[0]+na[0]*(1+o1/.7175),ya+y1,a[1]+na[1]*(1+o1/.7175)))];N=Y if o0!=o1 else np.array((na[0],0,na[1]))*(1 if o0>0 else -1);W.poly(outward(P,N),[(0,0)]*4,c,GALV if o0!=o1 else MATT,0,nrm(N))
            m=(a+b)/2
            if np.abs(m).max()<E_:W.put('sleeper',m[0],(ya+yb)/2,m[1],math.atan2(da[0],da[1]))
        W.st['rail m']+=s[-1]
RAILS=[(q,d) for g,w,k,n,i in roads(('rail',)) for q,d,_ in [rs(smooth(g,2),2.)]];RQ=np.concatenate([q for q,_ in RAILS]);RD=np.concatenate([d for _,d in RAILS]);RT_=__import__('scipy.spatial',fromlist=['x']).cKDTree(RQ)
def track_at(W,c,f,L):
    """side shift that puts a train on the mapped track; draws the siding when the map has none"""
    r=np.array((f[1],-f[0]));o=[]
    for t in np.arange(-L/2,L/2+.1,4.):
        p=c+f*t;m=[(abs((RQ[i]-p)@r),(RQ[i]-p)@r) for i in RT_.query_ball_point(p,3.) if abs(RD[i]@f)>.985]
        if m:o.append(min(m)[1])
    n=len(np.arange(-L/2,L/2+.1,4.))
    if len(o)>.6*n and np.ptp(o)<1.3:W.st['trains set on mapped track']+=1;return c+r*float(np.median(o))
    W.st['sidings added']+=1;W.begin('Abstellgleis %.0f %.0f'%(c[0],c[1]),'rail','TrueDOP20, Lage unter dem Zug',False,900,120);k=int((L+6)/2.6)
    for a in range(k):
        p,q=c+f*(-L/2-3+(L+6)*a/k),c+f*(-L/2-3+(L+6)*(a+1)/k);y0,y1=ground(*p),ground(*q)
        for s_ in(-1,1):
            for u0,u1,h0,h1,cc,N in((-.035,.035,.27,.27,(150,148,146),Y),(-.035,-.035,.12,.27,(96,72,56),-np.array((r[0],0,r[1]))),(.035,.035,.27,.12,(96,72,56),np.array((r[0],0,r[1])))):
                A,B_=p+r*(s_*.7175+u0),p+r*(s_*.7175+u1);C,D=q+r*(s_*.7175+u1),q+r*(s_*.7175+u0);W.poly(outward([(A[0],y0+h0,A[1]),(D[0],y1+h0,D[1]),(C[0],y1+h1,C[1]),(B_[0],y0+h1,B_[1])],N),[(0,0)]*4,cc,GALV if h0==h1 else MATT,0,N)
        for u in(.12,.37,.62,.87):m=p+(q-p)*u;W.put('sleeper',m[0],y0+(y1-y0)*u,m[1],math.atan2(f[0],f[1]))
    return c
def train(W,e):
    """parked rolling stock, position and length from the 2026 surface model, generic body"""
    ax=math.radians(e['a']);f=np.array((math.cos(ax),0,-math.sin(ax)));r=np.array((f[2],0,-f[0]));c2=track_at(W,np.array((e['c'][0],-e['c'][1]),float),np.array((f[0],f[2])),e['L']);c=np.array((c2[0],0,c2[1]));n=max(1,round(e['L']/17.5));l=e['L']/n;W.begin('Zug '+str(round(c[0]))+' '+str(round(c[2])),'train','LGB bDOM, Aufbau allgemein',False,9999,60);y=ground(c[0],c[2])+.27
    sec=[(1.30,.42),(1.42,.75),(1.44,1.35),(1.44,2.75),(1.38,3.15),(1.05,3.62),(.45,3.82)];crm=abs(c[0]+184.7)<2.5 and c[2]>200                      # walk videos 12.2026: yellow doors on every train; blue and white in the yard, cream with a blue skirt at the eastern edge of the platform
    wh=(238,234,216) if crm else (232,235,237);bl=(34,52,132) if crm else (40,68,168);dc=(244,180,30);BD=lambda h0:(bl if h0<.7 else (46,76,158) if 3.1<h0<3.5 else (198,202,204) if h0>3.5 else wh) if crm else (bl if h0<1.4 and h0>.35 else (226,230,232))
    P=lambda u,x,h:c+f*u+r*x+Y*(y+h)
    for i in range(n):
        a,b=(i*l-e['L']/2)+.28,((i+1)*l-e['L']/2)-.28;y=(ground(*(c+f*(a+2.6))[[0,2]])+ground(*(c+f*(b-2.6))[[0,2]]))/2+.27      # every car on its own bit of track
        for s in(1,-1):
            for (x0,h0),(x1,h1) in zip(sec,sec[1:]):N=r*s*(h1-h0)+Y*(x0-x1);W.poly(outward([P(a,x0*s,h0),P(b,x0*s,h0),P(b,x1*s,h1),P(a,x1*s,h1)],N),[(0,0)]*4,BD(h0),SEMI,0,nrm(N))
            m=int((b-a)/2.1)
            for k in range(m):
                u=a+(b-a)*(k+.5)/m;o=r*s*1.457;dr=k in(int(m*.27),int(m*.73));hh=(.95,2.55) if not dr else (.45,2.75);w=1.45 if not dr else 1.25;q=[P(u-w/2,0,hh[0])+o,P(u+w/2,0,hh[0])+o,P(u+w/2,0,hh[1])+o,P(u-w/2,0,hh[1])+o] if dr else [P(u-w/2,0,1.62)+o,P(u+w/2,0,1.62)+o,P(u+w/2,0,2.62)+o,P(u-w/2,0,2.62)+o];W.poly(outward(q,r*s),[(0,0)]*4,dc if dr else (40,44,48),SEMI if dr else CARGLASS,0,r*s)
                if dr:o=r*s*1.475;q=[P(u-.42,0,1.5)+o,P(u+.42,0,1.5)+o,P(u+.42,0,2.55)+o,P(u-.42,0,2.55)+o];W.poly(outward(q,r*s),[(0,0)]*4,(40,44,48),CARGLASS,0,r*s)
        W.poly(outward([P(a,-.45,3.82),P(b,-.45,3.82),P(b,.45,3.82),P(a,.45,3.82)],Y),[(0,0)]*4,(166,170,172),SEMI,0,Y);W.box(P((a+b)/2,0,3.95),math.atan2(-f[2],f[0]),((b-a)*.35,.28,1.5),(150,154,156),SEMI,0)
        for u,s in((a,-1),(b,1)):
            ring=[P(u,x,h) for x,h in sec]+[P(u,-x,h) for x,h in sec[::-1]];W.poly(outward(ring,f*s),[(0,0)]*len(ring),(40,68,168) if (i==0 and s<0) or (i==n-1 and s>0) else (60,62,66),SEMI,0,f*s)
            if (i==0 and s<0) or (i==n-1 and s>0):
                o=f*s*.012;W.poly(outward([P(u,-1.15,1.75)+o,P(u,1.15,1.75)+o,P(u,.98,2.95)+o,P(u,-.98,2.95)+o],f*s),[(0,0)]*4,(20,22,24),CARGLASS,0,f*s);[W.box(P(u,q,1.15)+o,math.atan2(-r[2],r[0]),(.30,.16,.04),(236,236,226),SEMI,0) for q in(-.95,.95)]
        for u in(a+2.6,b-2.6):
            W.box(P(u,0,.32),math.atan2(-f[2],f[0]),(2.9,.36,2.),(46,48,50),DARK,0)
            for q in(-.95,.95):
                for s in(1,-1):W.tube(P(u+q,s*.62,.40),P(u+q,s*.80,.40),.42,.42,(74,70,68),GALV,10,0,True)
        W.box(P((a+b)/2,0,.38),math.atan2(-f[2],f[0]),((b-a)*.45,.5,2.2),(58,60,62),DARK,0);W.box(P((a+b)/2,0,.46),math.atan2(-f[2],f[0]),(b-a-.04,.10,2.58),(40,42,44),DARK,0)
    q=[c+f*u*e['L']/2+r*v*1.5 for u,v in((-1,-1),(1,-1),(1,1),(-1,1))];W.wall([p[[0,2]] for p in q],y-.6,y+3.8);W.st['trains']+=1
