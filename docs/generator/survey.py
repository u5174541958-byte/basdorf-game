"""Corrections of the official LoD2 building model by the official surface model and aerial photo of 2026 (LGB bDOM, TrueDOP20).
gone   - the footprint lies at ground level now: demolished or never a building
shift  - the whole roof is displaced against the measured surface by more than 0.7 m (even residual)
scale  - LoD2 took the roof height from tree tops: height limited, needs a check on site
shape  - placeholder box of a new house replaced by the measured roof"""
import json,os,numpy as np
D='/home/claude/v11/data/'
KEEP={'00000clma','00000cmap','00000cmaN','00000cmL5','1000c426y'}                      # partly covered or rebuilt, see below
GONE={'00000cmd6','00000cmLA','00000clma','00000cmLC'}
SCALE={'00000cmas':3.8,'00000cmad':3.6,'00000cmcr':3.4,'00000cmbZ':3.3,'00000cloR':3.6}
SHAPE={'1000cMeYA':dict(c=(-232.8,-461.6),s=(16.2,9.7),a=0.,eaves=5.7,ridge=8.3,hip=True),
       '00000clmT':dict(c=(367.31,361.22),s=(3.5,2.4),a=17.6,eaves=27.1,ridge=27.1,hip=False),                 # chimney of the heating plant
       '1000dcPG1':dict(c=(-395.3,370.0),s=(9.2,8.5),a=-18.4,eaves=4.05,ridge=7.95,hip=False)}
H_=lambda id,x,z,l,w,a,e,r,hip=False:dict(id=id,fn='1010',c=(x,z),s=(l,w),a=a,eaves=e,ridge=r,hip=hip)
# houses that LoD2 does not have yet; outline, eaves and ridge measured in the surface model of 2026 (outline of some from OpenStreetMap)
NEW=[H_('BDOM20260',318.9,-114.1,13.3,11.0,102.5,5.45,7.55),                                                 # replaces 00000clma
     H_('BDOM00552',439.83,-419.24,11.6,10.1,103.1,6.2,8.5,True),H_('BDOM10003',506.99,220.85,11.4,9.8,116.6,3.3,8.3),H_('BDOM10044',72.87,-327.04,16.4,11.3,8.8,2.9,5.6),
     H_('BDOM10060',368.74,-347.62,10.6,9.3,12.9,7.55,7.85,True),H_('BDOM10062',-11.41,201.0,13.8,11.4,12.,4.6,8.5),H_('BDOM10063',-48.2,192.82,14.1,11.6,11.1,4.6,8.3),
     H_('BDOM10064',-83.3,179.6,11.9,11.8,103.1,6.5,9.0,True),H_('BDOM10067',298.5,50.6,11.2,10.9,104.,6.4,9.3,True),H_('BDOM10076',-138.8,171.1,13.6,12.2,103.2,5.9,8.7,True),
     H_('BDOM10077',-242.08,-180.63,9.9,9.1,0.,6.2,8.4,True),H_('BDOM10078',-368.64,361.6,10.4,10.1,160.7,5.6,7.4),H_('BDOM00078',270.01,328.18,20.0,11.6,137.4,4.4,7.9),
     H_('BDOM00396',323.31,-144.62,10.6,10.3,14.1,3.3,5.9),H_('BDOM00028',187.4,452.8,9.6,8.2,122.,3.6,8.5),
     dict(id='BDOM10061',fn='1010',c=(418.1,-334.2),osm=10061,h=6.8)]
OUTLINE10061=[[423.69, -325.28], [412.26, -327.98], [413.9, -334.9], [411.2, -335.53], [412.97, -342.95], [423.46, -340.47], [421.88, -333.82], [425.51, -332.96]]      # OpenStreetMap
# modelled by hand from the user's pictures (sites10.py): they keep their shape and height
PHOTO={'00000cmdx','00000cmdr','00000cmeh','00000cmeW','00000cmfc','00000cmfx','00000cmfm','00000cmdq','00000cmdu','00000cmdw','00000clhm','00000clij','1000aFVtE','00000clhH','00000clhM','00000cli4','00000cli3','00000cli0'}
def rows(name):
    f=D+name
    return json.load(open(f)) if os.path.exists(f) else []
def decide():
    g={r[0] for r in rows('heights.json') if r[7]<.8 and r[0] not in KEEP}|GONE;s={}
    for i,x,z,n,m,mad,h in rows('offsets.json'):
        if i in g or i in SCALE or i in SHAPE or mad>=.55 or abs(m)<=.7 or i in('1000a8Ax1','00000cmde','1000c426y'):continue
        if m>2 and not i.startswith('1000'):continue                                 # trees over the roof
        s[i]=round(m,2)
    s['1000c426y']=1.2                                                               # terrace roof, surface model 2.0-2.5 m
    return g,s
def rect(d,y0):
    """walls, roof and ground of a gabled or hipped house; a = direction of the ridge in degrees from east to north"""
    a=np.radians(d['a']);e=np.array((np.cos(a),np.sin(a)));f=np.array((-e[1],e[0]));l,w=d['s'];c=np.array(d['c'])
    P=lambda u,v,h:np.array((*(c+e*u*l/2+f*v*w/2),0))[[0,2,1]]*np.array((1,0,1))+np.array((0,y0+h,0))
    E_,R_=d['eaves'],d['ridge'];k=1-w/l if d['hip'] else 1.;q=[(-1,-1),(1,-1),(1,1),(-1,1)]
    G=[np.array([P(*v,0) for v in q])];r0,r1=P(-k,0,R_),P(k,0,R_);A=[P(*v,E_) for v in q];R=[np.array([A[0],A[1],r1,r0]),np.array([A[2],A[3],r0,r1])];W=[]
    for i in range(4):
        a_,b_=q[i],q[(i+1)%4];w_=[P(*a_,0),P(*b_,0),P(*b_,E_),P(*a_,E_)]
        if i in(1,3):
            if d['hip']:R.append(np.array([A[i],A[(i+1)%4],(r1 if i==1 else r0)]))
            else:w_=w_[:3]+[r1 if i==1 else r0]+w_[3:]
        W.append(np.array(w_))
    return dict(W=W,R=R,G=G)
def surface(q):
    """heights of the 2026 surface model above the terrain inside a plan polygon"""
    import cv2
    from base import hgt,HW
    H_N=int(HW*10)
    global H_2026
    if 'H_2026' not in globals():H_2026=np.array(hgt(),np.float32)
    a=np.asarray(q,float);x0,z1=a.min(0)[0]-.4,a.max(0)[1]+.4;j0,i0=int((x0+HW)/.2),int((HW-z1)/.2);w,h=int((np.ptp(a[:,0])+.8)/.2)+2,int((np.ptp(a[:,1])+.8)/.2)+2;m=np.zeros((h,w),np.uint8)
    if min(i0,j0)<0 or i0+h>H_N or j0+w>H_N:return np.zeros(0)
    cv2.fillPoly(m,[np.round(np.stack([(a[:,0]+HW)/.2-j0,(HW-a[:,1])/.2-i0],1)).astype(np.int32)],1);e=cv2.erode(m,np.ones((3,3),np.uint8));e=e if e.sum()>6 else m;return H_2026[i0:i0+h,j0:j0+w][e>0]
def annex(b,ground):
    """LoD2 lets the main roof run down to the ground over every part of the outline that projects from the house.
    Such parts become what the surface model shows: an annex with upright walls and a flat roof of the measured height.
    Eaves below 1.5 m are raised to 1.9 m."""
    n=[];g_=lambda p:float(ground(float(p[0]),float(p[2])));base=min(q[:,1].min() for q in b['G']);R=[]
    for q in b['R']:
        low=np.array([p[1]-g_(p)<2.05 for p in q])
        if not low.any() or np.ptp(q[:,1])<1.2 or (~low).sum()<3:R.append(q);continue
        k=len(q);st=[i for i in range(k) if low[i] and not low[i-1]]
        if len(st)!=1:R.append(q);continue
        i=st[0];run=[]
        while low[i%k]:run.append(q[i%k]);i+=1
        S,E=q[st[0]-1],q[i%k];yc=min(S[1],E[1]);lo=max(p[1] for p in run)
        if yc-g_(S)<1.7 or yc-lo<.8:R.append(q);continue
        cut=lambda p,d:p if p[1]<yc+.02 else p+(d-p)*((p[1]-yc)/(p[1]-d[1]))                       # point of the edge at the height of the eaves
        S1,E1=cut(S,run[0]),cut(E,run[-1]);F=np.array([S1,*run,E1]);h=surface(F[:,[0,2]]);g=max(g_(p) for p in F);y=g+float(np.clip(np.median(h) if len(h)>8 else 2.5,2.25,5.))
        if lo-g_(run[0])>1.3 and any(np.abs(p-o).max()<.05 for p in run for w in b['R'] if w is not q for o in w):R.append(q);continue      # a porch with a roof of its own
        if len(h)>8 and np.ptp(np.percentile(h,(15,85)))>1.5:y=min(y,max(yc,g+2.3))                                        # tree over it: height of the eaves
        if lo-g_(run[0])>1.3 and (len(h)<9 or np.median(h)-(F[:,1].mean()-g)<.6):R.append(q);continue          # a low porch roof that the surface model confirms
        rest=[]
        for t in range(k):
            if not low[t]:rest.append(q[t])
            elif t==st[0]:rest+=[S1,E1]
        rest=[p for n_,p in enumerate(rest) if np.abs(p-rest[n_-1]).max()>.02]
        if len(rest)<3:R.append(q);continue                                                         # a lean-to of its own
        up=lambda p,d:p+(p-d)*max(0.,(y-p[1])/max(p[1]-d[1],.3))                                    # up the slope to where the main roof is as high as the annex
        S2,E2=up(S1,run[0]),up(E1,run[-1]);path=[S1,*run,E1];R+=[np.array(rest),np.array([(p[0],y,p[2]) for p in [S2,*path,E2]])]
        edges=list(zip(run,run[1:]))
        def along(w):
            for a_,b_ in edges:
                d=(b_-a_)[[0,2]];l=np.hypot(*d)
                if l<.05:continue
                v=(w-a_)[:,[0,2]];t=v@d/l**2;o=np.abs(v[:,0]*d[1]-v[:,1]*d[0])/l
                if (o<.06).all() and (t>-.03).all() and (t<1.03).all():return True
            return False
        W=[]
        for w in b['W']:
            if along(w):continue
            for p1,l_ in((S1,run[0]),(E1,run[-1])):                                                   # side and gable walls that ran down with the roof end at the eaves
                if len(w)<3:break
                d=(p1-l_)[[0,2]];d=d/max(np.hypot(*d),1e-6);v=(w-p1)[:,[0,2]]
                if (np.abs(v[:,0]*d[1]-v[:,1]*d[0])<.06).all() and (np.abs((w-l_)[:,[0,2]]).max(1)<.05).any():
                    if (v@d).max()<.08:w=w[:0];continue
                    o=[]
                    for a_,b_ in zip(w,np.roll(w,-1,0)):
                        ta,tb=(a_-p1)[[0,2]]@d,(b_-p1)[[0,2]]@d
                        if ta>=0:o.append(a_)
                        if (ta>=0)!=(tb>=0):o.append(a_+(b_-a_)*(ta/(ta-tb)))
                    w=np.array(o)
            if len(w)>2:W.append(w)
        b['W']=W;m=np.mean([p[[0,2]] for p in path],0)
        def wall(w,out):
            w=np.array(w);nrm=np.cross(w[1]-w[0],w[2]-w[0])[[0,2]];b['W'].append(w[::-1] if nrm@out>0 else w)      # official walls run clockwise seen from outside
        def side(a_,b_):
            d=(b_-a_)[[0,2]];o=np.array((d[1],-d[0]));return o if o@((a_+b_)[[0,2]]/2-m)>0 else -o
        at=lambda p,h:(p[0],h,p[2])
        for a_,b_ in zip(path,path[1:]):
            if np.hypot(*(b_-a_)[[0,2]])>.05:wall([at(a_,y),at(b_,y),at(b_,base),at(a_,base)],side(a_,b_))
        if y>yc+.05:
            for a_,b_ in((S1,S2),(E1,E2)):wall([a_,b_,at(a_,y)],side(a_,b_))
        else:wall([S1,E1,at(E1,y-.3),at(S1,y-.3)],-side(S1,E1))
        n.append([round(float(v),1) for v in (m[0],m[1],y-g)])
    b['R']=R
    # roof polygons that are not flat are cut into triangles, so that they end exactly on the walls
    from pack import earclip
    T=[]
    for q in b['R']:
        c=q-q.mean(0);e=np.abs(c@np.linalg.svd(c)[2][2]).max() if len(q)>3 else 0
        T+=[q] if e<.10 else [q[list(t)] for t in earclip(q[:,[0,2]])]
    b['R']=T;mv={}
    for q in b['R']:
        for p in q:
            h=p[1]-g_(p)
            if h<1.5:mv[tuple(p.round(2))]=g_(p)+1.9
    if mv:
        lift=max(v-k[1] for k,v in mv.items())
        for k in('R','W'):
            for q in b[k]:
                for p in q:
                    y=mv.get(tuple(p.round(2)))
                    if y is not None and (k=='R' or p[1]>base+.02):p[1]=y
                    elif k=='R' and len(b['R'])<=3 or k=='W' and len(b['R'])<=3 and p[1]>base+.6:p[1]=max(p[1],base+2.3)
        n.append([round(float(b['c'][0]),1),round(float(b['c'][1]),1),round(float(-lift),1)])
    return n
def fix(B):
    g,s=decide();o=[];log=dict(gone=[],shift=[],scale=[],shape=[],annex=[],roof=[]);from base import DATA
    RF=json.load(open(DATA+'roof2026.json')) if os.path.exists(DATA+'roof2026.json') else None
    if RF:s=dict(RF['shift'],**{i:v for i,v in s.items() if i in PHOTO},**{'1000c426y':1.2})                      # absolute heights; offsets.json compared heights above the ground
    new_=lambda i:dict(W=[np.array(p,float) for p in RF['roof'][i]['W']],R=[np.array(p,float) for p in RF['roof'][i]['R']])
    for b in B:
        i=b['id'][-9:];c=[round(float(v),1) for v in b['c']];y0=min(p[:,1].min() for p in b['G']);top=max(p[:,1].max() for p in b['R'])
        if i in g:log['gone'].append([i,*c,round(float(top-y0),1)]);continue
        if RF and i in RF['roof']:
            if i in SHAPE:b.update(rect(SHAPE[i],y0))
            b.update(new_(i));log['roof'].append([i,*c,*RF['roof'][i]['bad']]);o.append(b);continue
        if i in SHAPE:b.update(rect(SHAPE[i],y0));log['shape'].append([i,*c,round(float(top-y0),1),SHAPE[i]['ridge']])
        elif i in SCALE or i in s:
            h=float(top-y0);n=SCALE.get(i,h+s.get(i,0));mv=(lambda y:y0+(y-y0)*n/h) if i in SCALE else (lambda y:y+s[i])
            for k in('W','R'):
                for p in b[k]:m=p[:,1]>y0+.25 if i in SCALE or k=='R' else p[:,1]>y0+min(.3,h*.3);p[m,1]=mv(p[m,1])
            log['scale' if i in SCALE else 'shift'].append([i,*c,round(h,1),round(n,1)])
        from pack import ground as G_
        k=annex(b,G_)
        if k:log['annex'].append([i,k])
        o.append(b)
    from pack import ground
    for d in NEW:
        if 'osm' in d:
            p=np.array(OUTLINE10061,float);y0=float(min(ground(*q) for q in p));h=d['h'];r=np.c_[p[:,0],np.full(len(p),y0+h),p[:,1]];g=np.c_[p[:,0],np.full(len(p),y0),p[:,1]];q=dict(R=[r],G=[g],W=[np.array([g[k],g[(k+1)%len(p)],r[(k+1)%len(p)],r[k]]) for k in range(len(p))])
        else:
            a=np.radians(d['a']);e=np.array((np.cos(a),np.sin(a)));f=np.array((-e[1],e[0]));l,w=d['s'];y0=float(min(ground(*(np.array(d['c'])+e*u*l/2+f*v*w/2)) for u in(-1,1) for v in(-1,1)));q=rect(d,y0)
        if RF and d['id'] in RF['roof']:q.update(new_(d['id']))
        o.append(dict(id='DEBBAL6'+d['id'],fn=d['fn'],c=np.array(d['c']),**q));log['shape'].append([d['id'],*d['c'],0,d.get('ridge',d.get('h'))])
    return o,log
def measured(B):
    """zones without hand-checked lists: only what gen/roof2026.py measured"""
    from base import DATA
    f=DATA+'roof2026.json'
    if not os.path.exists(f):return B
    RF=json.load(open(f))
    for b in B:
        i=b['id'][-9:]
        if i in RF['roof']:q=RF['roof'][i];b['W'],b['R']=[np.array(p,float) for p in q['W']],[np.array(p,float) for p in q['R']]
        elif i in RF['shift'] and b['G']:
            y0=min(p[:,1].min() for p in b['G'])
            for k in('W','R'):
                for p in b[k]:p[p[:,1]>y0+.3,1]+=RF['shift'][i]
    return B
