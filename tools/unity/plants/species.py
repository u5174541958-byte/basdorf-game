"""Twigs of every kind of tree and shrub of the town."""
import numpy as np
from bake import *
LIN=dict(linden=(.060,.104,.022),maple=(.066,.112,.024),oak=(.056,.092,.022),horn=(.060,.104,.026),fruit=(.058,.094,.026),birch=(.072,.118,.030),lilac=(.050,.090,.022),privet=(.050,.088,.020),hazel=(.062,.104,.028),laurel=(.040,.080,.018),thuja=(.036,.070,.020))
def library():
    L=Lib();L.add('linden',crops('ls23')+crops('ls04')[:3],LIN['linden']);L.add('maple',crops('ls10'),LIN['maple']);o=crops('ls16');L.add('oak',[o[0],o[3],o[5],o[1]],LIN['oak']);L.add('horn',crops('ls14'),LIN['horn']);L.add('fruit',crops('ls24')[:6],LIN['fruit']);L.add('birch',crops('ls14'),LIN['birch'])
    L.add('lilac',crops('ls04'),LIN['lilac']);L.add('privet',crops('ls02')[1:],LIN['privet']);L.add('hazel',crops('ls24'),LIN['hazel']);l=crops('ls22');L.add('laurel',[l[1],l[2],l[3],l[5]],LIN['laurel']);L.add('thuja',crops('ls19'),LIN['thuja']);L.add('ivy',[x for i,x in enumerate(crops('ls29')) if i not in(2,5)],(.045,.082,.022))
    L.add('dandelion',[x for i,x in enumerate(crops('ls26')) if i in(1,3)],(.045,.080,.020));L.add('seed',crops('Foliage002',.0006)[:4],(.19,.165,.095));L.add('oat',crops('Foliage003',.0006)[:4],(.14,.15,.07));L.add('pneedle',[needle(rgb=(.046,.072,.036)),needle(rgb=(.040,.066,.034)),needle(rgb=(.055,.078,.034))]);L.add('sneedle',[needle(7,32,(.030,.054,.024)),needle(7,32,(.036,.062,.026))]);L.add('stick',[stick((.085,.066,.048))]);L.add('green',[stick((.075,.088,.038))]);L.add('dark',[stick((.05,.036,.028))]);L.add('tan',[stick((.20,.12,.065))]);L.done();return L
def curve(R,a,d,L,n,wob=.12,sag=0.):
    p=[np.array(a,float)];d=np.array(d,float);d/=np.linalg.norm(d)
    for i in range(n):d=d+R.normal(0,wob,3)*[1,1,.6]+np.array([0,-sag,0]);d/=np.linalg.norm(d);p.append(p[-1]+d*L/n)
    return p
def along(p,t):
    x=t*(len(p)-1);i=min(int(x),len(p)-2);f=x-i;return p[i]*(1-f)+p[i+1]*f,(p[i+1]-p[i])/np.linalg.norm(p[i+1]-p[i])
def leafy(L,name,seed,S,size,step,ang=(40,70),side=(.16,.34),gap=.085,tilt=34,droop=.25,both=False,rosette=0,outline='oval',petiole=0.,fold=.28,wob=.09,sag=0.):
    """A twig with side twigs; leaves alternate (both: in pairs)."""
    T=Twig(L,seed,S);R=T.R;ids=L.by[name];st=L.by['stick'][0];gr=L.by['green'][0]
    def leaf(p,d,z=0.):
        d=np.array(d,float);d[1]-=droop*R.rand();d[2]=R.normal(.05,.30);d/=np.linalg.norm(d);a=np.radians(R.normal(0,tilt));b=np.radians(R.normal(0,tilt*.55));up=np.array([np.sin(a),.35+np.sin(b),np.cos(a)*np.cos(b)+.15]);s=size*R.uniform(.72,1.15);v=R.uniform(.80,1.22);hue=R.normal(0,.07);T.quad(ids[R.randint(len(ids))],p+np.array([0,0,z+R.uniform(-.012,.012)]),d,up,s,(v*(1+hue*1.3),v,v*(1-hue)),fold=fold*R.uniform(.5,1.5),bend=R.uniform(-.5,.2))
    def twig(p,thick,first=.1):
        LN=sum(np.linalg.norm(p[i+1]-p[i]) for i in range(len(p)-1));T.line(p,thick,thick*.45,gr if thick<.003 else st);n=max(2,int(LN*(1-first)/step));sgn=R.choice([-1,1])
        for i in range(n):
            q,d=along(p,min(.999,first+(1-first)*(i+.7)/n));w=np.array([-d[1],d[0],0.])
            for s in((1,-1) if both else (sgn*(1 if i%2 else -1),)):
                a=np.radians(R.uniform(*ang));e=d*np.cos(a)+w*s*np.sin(a);leaf(q+e*petiole*size,e)
        q,d=along(p,.999)
        for i in range(max(1,rosette)):a=np.radians(R.uniform(-75,75) if rosette else 0);w=np.array([-d[1],d[0],0.]);leaf(q,d*np.cos(a)+w*np.sin(a))
    main=curve(R,(0,0,0),(R.normal(0,.06),1,0),S*.86,7,wob,sag);n=int(S*.80/gap);sg=R.choice([-1,1])
    for i in range(n):
        t=.10+.84*(i+.5)/n;q,d=along(main,t);w=np.array([-d[1],d[0],0.])
        for s in((1,-1) if both else (sg*(1 if i%2 else -1),)):
            env=np.sin(np.pi*min(1,.18+.82*t))**.7 if outline=='oval' else 1-.72*t;l=R.uniform(*side)*S*env*1.15+.05*S;a=np.radians(R.uniform(38,66)*(1-.35*t));e=d*np.cos(a)+w*s*np.sin(a)+np.array([0,0,R.normal(0,.35)]);twig(curve(R,q+[0,0,R.uniform(-.02,.03)],e,l,4,wob*1.5,sag*1.3),.0022 if S<1 else .0026)
    twig(main,.0055*S,.55);return T
def sprays(L,name,seed,S,n,size,fan=62,up=.2):
    """Shrubs whose scans are whole twigs already."""
    T=Twig(L,seed,S);R=T.R;ids=L.by[name];st=L.by['stick'][0]
    for i in range(n):
        h=R.uniform(0,.62)*S;a=np.radians(R.uniform(-fan,fan)*(1-.3*h/S));foot=np.array([R.normal(0,.05*S)*(1+h/S),h*.92,R.uniform(-.09,.09)]);d=np.array([np.sin(a),np.cos(a),R.normal(.1,.25)]);v=R.uniform(.72,1.28);q=np.array([np.sin(np.radians(R.normal(0,28))),up,1.]);s=size*R.uniform(.75,1.2);T.quad(ids[R.randint(len(ids))],foot,d,q,s,(v*(1+R.normal(0,.06)),v,v),fold=.15,bend=R.uniform(-.5,.2))
        if R.rand()<.7:T.line([np.array([foot[0]*.3,max(0,foot[1]-.14*S),foot[2]-.02]),foot+[0,0,-.01]],.0022,.0014,st)
    return T
def pine(L,seed,S=.62):
    """Shoots of a Scots pine: needles in pairs, 5 to 7 cm, bluish green, all around the shoot."""
    T=Twig(L,seed,S);R=T.R;ids=L.by['pneedle'];tan=L.by['tan'][0];dk=L.by['dark'][0];main=curve(R,(0,0,0),(R.normal(0,.1),1,0),S*.56,5,.10);T.line(main,.006,.0045,dk);ends=[(along(main,.98),.16)]
    for i in range(R.randint(10,14)):
        t=R.uniform(.12,.97);(q,d)=along(main,t);a=np.radians(R.uniform(34,72))*R.choice([-1,1]);w=np.array([-d[1],d[0],0]);e=d*np.cos(a)+w*np.sin(a)+[0,.18,R.normal(0,.5)];b=curve(R,q,e,S*R.uniform(.16,.30),3,.10,-.05);T.line(b,.004,.003,dk);ends.append((along(b,.98),R.uniform(.10,.15)))
    for (q,d),l in ends:
        ax=curve(R,q-d*l*.45,d,l*1.35,4,.05);T.line(ax,.0032,.0026,tan);n=int(210*l/.14)
        for i in range(n):
            t=R.rand()**.8;c,e=along(ax,min(.999,t));f=R.uniform(0,2*np.pi);x=np.cross(e,[0,0,1]);x/=np.linalg.norm(x)+1e-6;y=np.cross(x,e);r=x*np.cos(f)+y*np.sin(f);a=np.radians(R.uniform(22,52)*(1.12-.55*t));dv=e*np.cos(a)+r*np.sin(a);v=R.uniform(.72,1.25)*(1.08 if r[2]>0 else .8)
            for j in(0,1):T.quad(ids[R.randint(len(ids))],c+r*.002,dv+R.normal(0,.045,3),[0,0,1],R.uniform(.045,.068),(v,v,v*1.02),fold=0,wide=.0017/.056*64/9*R.uniform(.9,1.3))
    return T
def spruce(L,seed,S=1.05):
    """A flat spray of a spruce: side twigs in two rows, hanging a little, short needles all along."""
    T=Twig(L,seed,S);R=T.R;ids=L.by['sneedle'];dk=L.by['dark'][0]
    def hairy(p,den=1.):
        ln=sum(np.linalg.norm(p[i+1]-p[i]) for i in range(len(p)-1));n=int(ln*1500*den)
        for i in range(n):
            c,e=along(p,R.rand()*.999);f=R.uniform(0,2*np.pi);x=np.cross(e,[0,0,1]);x/=np.linalg.norm(x)+1e-6;y=np.cross(x,e);r=x*np.cos(f)+y*np.sin(f);a=np.radians(R.uniform(38,66));v=R.uniform(.7,1.3)*(1.12 if r[2]>0 else .72);T.quad(ids[R.randint(2)],c+r*.0015,e*np.cos(a)+r*np.sin(a),[0,0,1],R.uniform(.018,.027),(v,v,v),fold=0,wide=.0019/.022*32/7)
    main=curve(R,(0,0,0),(R.normal(0,.04),1,0),S*.93,7,.035);T.line(main,.0075*S,.002,dk);hairy(main,.9);n=int(S*.86/.038)
    for i in range(n):
        t=.05+.92*i/n;q,d=along(main,t);w=np.array([-d[1],d[0],0]);s=1 if i%2 else -1;l=S*(.44*(1-t)**.85+.05)*R.uniform(.78,1.1)*min(1,.45+t*4);a=np.radians(R.uniform(50,64)*(1-.35*t));b=curve(R,q,d*np.cos(a)+w*s*np.sin(a)+[0,0,R.normal(0,.12)],l,4,.06);T.line(b,.0022,.0012,dk);hairy(b)
        if l>.16:
            for j in range(int(l/.055)):
                u=.25+.7*j/max(1,int(l/.055));qq,dd=along(b,u);ww=np.array([-dd[1],dd[0],0]);c=curve(R,qq,dd*.62+ww*(1 if j%2 else -1)*.78+[0,0,R.normal(0,.15)],l*.36*(1-u*.6),2,.05);hairy(c,.9)
    return T
def herbs(L):
    """Lower pictures: heads of two grasses; upper pictures: leaves of the dandelion and of a broad weed."""
    O=[]
    for k in range(4):
        T=Twig(L,61+k,.5);R=T.R
        if k<2:T.quad(L.by['dandelion'][k],(0,.005,0),(0,1,0),(0,0,1),.49,fold=.2)
        else:
            n=5 if k==2 else 4
            for i in range(n):a=np.radians((i-(n-1)/2)*11+R.normal(0,4));T.quad(L.by['seed' if k==2 else 'oat'][i%len(L.by['seed' if k==2 else 'oat'])],(R.normal(0,.01),.002,R.uniform(-.01,.01)),(np.sin(a),np.cos(a),0),(0,0,1),.49*R.uniform(.75,1.),fold=.05)
        O.append(T)
    return O
def wall(L,name,seed,size,n,twigs=True):
    """One square metre of a trimmed hedge from outside, without gaps, endless in all directions."""
    T=Twig(L,seed,1.);R=T.R;ids=L.by[name]
    for i in range(n):
        x,y=R.uniform(-.5,.5),R.uniform(0,1);z=-.16*(1-i/n)**.8+R.uniform(-.03,.03);a=np.radians(R.normal(0,46 if twigs else 75));d=np.array([np.sin(a),np.cos(a),R.normal(.12,.30)]);q=np.array([R.normal(0,.38),.25+R.normal(0,.3),1.]);s=size*R.uniform(.72,1.15);v=R.uniform(.74,1.24)*(.62+.38*i/n);t=(v*(1+R.normal(0,.05)),v,v)
        for ox in(-1,0,1):
            for oy in(-1,0,1):
                if abs(x+ox)<.5+s and -s*1.1<y+oy<1+s*.3:T.quad(ids[i%len(ids)],(x+ox,y+oy,z),d,q,s,t,fold=.2,bend=-.1)
    return T
def all_sheets():
    L=library();q=lambda f,*a,**k:[f(L,*([a[0]] if a else []),s,*a[1:],**k) for s in(11,23,37,41)]
    return L,{
     'linden':q(leafy,'linden',.98,.100,.036,side=(.26,.44),gap=.046,petiole=.10,droop=.45),
     'maple':q(leafy,'maple',1.0,.130,.056,side=(.22,.40),gap=.092,both=True,petiole=.12,droop=.4),
     'oak':q(leafy,'oak',.98,.112,.046,side=(.24,.42),gap=.050,rosette=5,droop=.25),
     'horn':q(leafy,'horn',.95,.084,.030,side=(.26,.46),gap=.044,droop=.2,tilt=26),
     'fruit':q(leafy,'fruit',.80,.076,.032,side=(.20,.36),gap=.046,rosette=4,droop=.3),
     'birch':q(leafy,'birch',.92,.056,.026,side=(.26,.46),gap=.046,petiole=.25,droop=.7,sag=.05,outline='oval'),
     'pine':[pine(L,s) for s in(11,23,37,41)],'spruce':[spruce(L,s) for s in(11,23,37,41)],
     'lilac':q(leafy,'lilac',.72,.092,.044,side=(.20,.36),gap=.066,both=True,petiole=.15,droop=.25),
     'privet':q(sprays,'privet',.50,24,.20),'hazel':q(leafy,'hazel',.80,.092,.040,side=(.22,.40),gap=.050,droop=.25,petiole=.1),
     'laurel':q(leafy,'laurel',.62,.112,.030,side=(.16,.30),gap=.058,droop=.1,rosette=6,tilt=24),'thuja':q(sprays,'thuja',.62,30,.28,fan=52),'herb':herbs(L),'wallprivet':[wall(L,'privet',71,.17,520)],'wallhorn':[wall(L,'horn',72,.080,2300,False)]}
