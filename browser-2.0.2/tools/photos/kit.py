# window dressing: plaster bands, shutters, roller shutters, flower boxes, awnings -> kit.pkl {part: [[flags, colour a, colour b] per near window]}
# On photographed houses as seen there; elsewhere invented, one way of doing it per house. A piece goes on only where the wall beside the window is flat and free.
import sys,random,pickle,collections,math,numpy as np
sys.path.insert(0,'/home/claude/lt');from scene import *
from shapely import points
from shapely.strtree import STRtree
WIN=pickle.load(open('/home/claude/lt/wins.pkl','rb'));W,R,H,FP,HP=pickle.load(open('/home/claude/sv/houses.pkl','rb'));_,SEEN=pickle.load(open('/home/claude/rl/paint.pkl','rb'))
PAL=[(236,234,228),(214,206,190),(178,176,170),(96,100,104),(70,74,80),(206,190,150),(190,150,110),(150,86,66),      # 0-7 bands: white, cream, grey, dark grey, anthracite, sand, ochre, brick
     (30,92,58),(26,110,72),(92,60,42),(60,46,40),(44,84,128),(226,224,216),(132,44,40),(110,128,108),                  # 8-15 shutters: greens, browns, blue, white, red, sage
     (228,228,224),(200,200,196),(116,92,74),(74,78,82),(206,196,176),(164,60,50),(60,110,150),(222,196,120)]              # 16-23 roller boxes and awnings
T=Town();ids=[i for i,p in enumerate(FP) if p.area>14];TR=STRtree([FP[i].buffer(.7) for i in ids]);per=collections.Counter()
rows=[]
for k in parts('n'):
    for i,w in enumerate(WIN.get((k,0),[])):rows.append((k,i,w))
O=np.array([r[2]['o'] for r in rows]);N=np.array([r[2]['n'] for r in rows]);Tn=np.array([r[2]['t'] for r in rows]);Bn=np.array([r[2]['b'] for r in rows]);WW=np.array([r[2]['w'] for r in rows]);HH=np.array([r[2]['h'] for r in rows]);CE=np.array([r[2]['cell'] for r in rows])
mid=O+Tn*(WW/2)[:,None]+Bn*(HH/2)[:,None];a,b=TR.query(points(mid[:,0],mid[:,2]),predicate='within');own=np.full(len(rows),-1);own[a]=[ids[j] for j in b];cnt=collections.Counter(own.tolist())
vert=abs(N[:,1])<.1;gl=ground(mid[:,0]+N[:,0]*.6,mid[:,2]+N[:,2]*.6)
def free(U,V,d=.5,eps=.05):
    """is the wall plain at these places (metres from the lower left corner of each window)?"""
    P=O+Tn*np.asarray(U)[:,None]+Bn*np.asarray(V)[:,None];t,i=T.ray(P+N*d,-N,d+.4);m=np.where(i>=0,T.M[i],0);return (abs(t-d)<eps+.02)&(m!=32)
print('windows',len(rows),flush=True)
sw=np.clip(WW*.5,.22,.62);L=np.ones(len(rows),bool);Rr=L.copy()
for f in(.12,.5,.88):
    for e in(.3,.95):L&=free(-sw*e-.04,HH*f);Rr&=free(WW+sw*e+.04,HH*f)
side=L&Rr;band=np.ones(len(rows),bool)
for u,v in((-.07,.2),(-.07,.8),(1.,.2),(1.,.8)):band&=free(np.where(u<0,-.08,WW+.08),HH*v)
top=free(WW*.2,HH+.08)&free(WW*.8,HH+.08);top2=free(WW*.2,HH+.17)&free(WW*.8,HH+.17);bot=free(WW*.2,np.full(len(rows),-.10))&free(WW*.8,np.full(len(rows),-.10))
front=T.ray(mid+N*.12,N,2.2)[0]>2.0
print('free sides',round(side.mean(),2),'bands',round((band&top).mean(),2),'below',round(bot.mean(),2),flush=True)
F=np.zeros((len(rows),3),int);use=collections.Counter()
def white(c):return min(c)>205 and max(c)-min(c)<28
HIDE=set(pickle.load(open('/home/claude/rl/hide.pkl','rb'))['ids'])      # houses that newb.py builds anew
for h in sorted(cnt):
    if h<0 or h in HIDE:continue
    I=np.flatnonzero((own==h)&vert&(CE<33)&(WW>.42)&(HH>.42));I=I[(mid[I,1]-gl[I])>.4]
    if not len(I):continue
    s=SEEN.get(h,{});rng=random.Random(h*7919+3);x,z=FP[h].centroid.coords[0];q=W.get(h);mc=q.most_common(1)[0][0] if q else (0,220,218,212);mat,c=mc[0],mc[1:];big=cnt[h]>34 or FP[h].area>420
    if 'W' in s:mat={'pl':0,'br':2,'wd':7,'st':1,'sheet':5}[s['W'][0]];c=s['W'][1]
    shop=(118<x<262 and 38<z<216) or (0<x<150 and 318<z<482) or (170<x<320 and -420<z<-270)      # buildings modelled after photos already
    if shop and not s:continue
    kind=0;ca=0;cb=8;shut=roll=flow=awn=0
    if s.get('shut'):shut=1;cb=min(range(8,16),key=lambda i:sum(abs(PAL[i][j]-s['shut'][j]) for j in range(3)))
    if s.get('shutters'):roll=.95 if s['shutters']==1 else .9;ra=19 if s['shutters']==2 else 16
    else:ra=rng.choice([16,16,16,17,18,19,20])
    if s.get('flowers'):flow=.8
    if not s and not shop:
        old=z>1180 and x<420                                                                             # the old village
        if mat in(0,109,110,153):
            if not big and rng.random()<(.55 if old else .36):kind=3 if old and rng.random()<.5 else 1;ca=rng.choice([0,0,0,1]) if not white(c) else rng.choice([2,3,4,5,6,1])
            elif not big and rng.random()<.14:kind=2;ca=7
        elif mat in(1,2,108) and rng.random()<.4:kind=1 if rng.random()<.5 else 2;ca=rng.choice([0,1,2])
        elif mat==7 and rng.random()<.6:kind=1;ca=rng.choice([0,0,13,10])
        if not big and FP[h].area>45:
            r=rng.random()
            if r<.12 and mat in(0,7,109,153):shut=1;cb=rng.choice([8,9,10,11,12,13,14,15])
            elif r<.52:roll=1.
            if rng.random()<.15:flow=.42
            if rng.random()<.16:awn=1
        elif big and FP[h].area>200 and rng.random()<.5:flow=.10
    elif s and not shop and mat==0 and not white(c) and not big and rng.random()<.4 and not shut:kind=1;ca=0
    if s.get('D')=='white' and mat==7:kind=1;ca=0
    low=min(mid[I,1]);any_=0;rf=rng.choice([0,0,.04,.12])
    for i in I:
        f=0;st=random.Random(int(i)*31+h);g=mid[i,1]-gl[i]
        if shut and side[i] and HH[i]<1.75 and WW[i]<2.1:f|=4;use['shutters']+=1
        elif roll and top2[i] and band[i] and front[i] and st.random()<roll and HH[i]>.7:
            r=st.random();f|=(1 if r<.80 else 2 if r<.92 else 3)<<3;use['roller boxes']+=1
        if kind and not f&4 and band[i]:
            if kind in(1,3) and top[i] and not f>>3&3:f|=kind;use['bands' if kind==1 else 'cornices']+=1
            elif kind==2 and top2[i] and not f>>3&3:f|=2;use['brick heads']+=1
        if flow and bot[i] and front[i] and .7<HH[i]<1.75 and st.random()<flow:f|=32;use['flower boxes']+=1
        if awn and g<2.4 and HH[i]>1.85 and WW[i]>1.4 and front[i] and top2[i] and not f>>3&3 and any_<1:f|=64;any_+=1;use['awnings']+=1
        if f:
            col=ra if f>>3&3 else ca;F[i]=(f,col,rng.choice([21,22,23,8,20]) if f&64 else cb);per[h]+=1
out={}
for (k,i,_),f in zip(rows,F):out.setdefault(k,[]).append(tuple(int(v) for v in f))
pickle.dump((out,PAL),open('/home/claude/rl/kit.pkl','wb'));print('houses',len(per),'windows dressed',int((F[:,0]>0).sum()),dict(use))
