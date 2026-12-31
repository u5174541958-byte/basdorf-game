# fourth part: covers, cracks, patches, cabinets, plates, numbers on lamps, leaves, weeds, stop lines, what the old map loses
from plan3 import *
R1=lambda a,b:float(rng.uniform(a,max(a+1e-6,b)))
inn2=lambda p:-512<p[0]<1512 and -512<p[1]<1512
newz=lambda p:max(p[0],p[1])>500
def paved_at(p):return kind(*p) in(1,3)
CB=[]                                             # places of covers, to keep them apart
def cap(k,p,a=0.,sep=.9,free=.12):
    p=np.asarray(p,float)
    if not inn2(p) or any(abs(p[0]-q[0])<sep and abs(p[1]-q[1])<sep for q in CB) or clear(*p,1.)<free:return False
    CAP.append((k,round(float(p[0]),2),round(float(p[1]),2),round(float(a)%360)));CB.append((float(p[0]),float(p[1])));return True
def atfence(p,d,m,e0,mx=6.5):
    """place for a small plate at the far edge of the footway: at a fence, a hedge or where the grass begins"""
    best=None
    for a in(0,.9,-.9,1.8,-1.8,2.8,-2.8,4,-4):
        for o in np.arange(.8,mx,.25):
            q=p+d*a+m*(e0+o)
            if sd(*q)>-.55 or onway(*q,.3):continue
            g=clear(*q)
            if g<.17:break
            if g<.5 or kind(*q) not in(1,3):
                if g>=.2 and (best is None or abs(a)*.5+o*.3<best[0]):best=(abs(a)*.5+o*.3,q)
                break
    return None if best is None else best[1]
# ======== hydrants of OpenStreetMap: oval cap in the ground and the plate with the distances on a post beside the street
hy_=0;hp_=0
for i,(p,t) in N.items():
    if t.get('emergency')!='fire_hydrant' or not inn2(p):continue
    s=street(np.array(p),16.)
    if s is None:continue
    w,k,d=s;q=np.array(p,float);ax=w.P[k];T_=w.T[k];n=q-ax;l=np.hypot(*n);n=n/l if l>.5 else right(T_)
    for e in(0,.3,-.3,.6,-.6,1.,1.5):
        if cap('H',q+T_*e,yaw(T_),.9,.2):hy_+=1;q=q+T_*e;break
    else:continue
    sg_=1 if (n@right(T_))>0 else -1;m=right(T_)*sg_;c=atfence(ax+T_*float((q-ax)@T_),T_,m,(w.R if sg_>0 else w.L)[k])
    if c is not None:add('hp',c,yaw(-m),'hydr2' if t.get('fire_hydrant:diameter')=='100' else 'hydr',rad=.05);hp_+=1
print('hydrants',hy_,'plates',hp_)
# ======== valve caps: at the junctions in the carriageway, at every wicket gate in the footway
for j in J:
    p=np.array(j['p'],float);A=[a for a in j['A'] if a['name'] and hard(a['w'])]
    if len(A)<2:continue
    for n_ in range(3):
        a=A[int(rng.integers(len(A)))];P=a['P'];i=min(len(P)-1,int(R1(5,min(18,len(P)-2))));d=P[min(i+2,len(P)-1)]-P[max(0,i-2)];d=d/max(np.hypot(*d),1e-9);o=R1(-1.9,1.9);cap('W' if n_<2 else 'G',P[i]+right(d)*o,yaw(d),2.)
    # small blue and yellow plates that point to them
    if rng.random()<.55:
        a=A[0];P=a['P'];i=max(0,min(len(P)-3,int(R1(16,30))));d=P[min(i+2,len(P)-1)]-P[i];d=d/max(np.hypot(*d),1e-9);s_=1 if rng.random()<.5 else -1;q=atfence(P[i],d,right(d)*s_,edge(P[i],d,s_))
        if q is not None:add('hp',q,yaw(-right(d)*s_),'wasser' if rng.random()<.6 else 'gas',rad=.05)
for gx,gz,gw in GATE:
    if gw>1.1 or not inn2((gx,gz)):continue
    s=street(np.array((gx,gz)),16.)
    if s is None:continue
    w,k,d=s;v=w.P[k]-np.array((gx,gz));v=v/max(np.hypot(*v),1e-9);cap('W',np.array((gx,gz))+v*R1(.7,1.3)+right(v)*R1(-.9,.9),R1(0,360),1.2,.14)
    if rng.random()<.45:cap('G',np.array((gx,gz))+v*R1(.6,1.2)+right(v)*R1(.5,1.4),R1(0,360),1.2,.14)
# telecom covers along the footways of the bigger streets
for F,a,b,st,oo in((L1,-10,2290,62,5.2),(DW,-20,1580,74,4.6)):
    s_=1
    for t in np.arange(a,b,st):
        s_=-s_
        for e in(0,4,-4,9,-9,14):
            for o in(oo,oo+.6,oo-.5,oo+1.2):
                q=F.at(t+e,s_*o)
                if kind(*q)==3 and sd(*q)<-.6 and cap('T',q,yaw(F.dir(t)),1.6,.62):break
            else:continue
            break
print('covers',collections.Counter(c[0] for c in CAP))
# ======== asphalt: cracks, sealed joints, patches, trenches; the old shader has none in the southern districts
def along(w,s,n,off,wob=.0,step=1.2):
    P=[];
    for i in range(n):
        k=min(len(w.P)-1,int(round(s+i*step)));T_=w.T[k];P.append(w.P[k]+right(T_)*(off+R1(-wob,wob)))
        if k>=len(w.P)-1:break
    return P
cnt=collections.Counter()
def deco(k,w_,P,s,far=False):DE.append((k,w_,[tuple(map(float,p)) for p in P],s));cnt[k]+=1
named=[w for w in RW if w.name and hard(w) and w.t.get('surface','asphalt') not in STONE]
def on(p,m=.3):return sd(*p)>m and not inband(p) and inn2(p)
for w in named:
    s=R1(4,14);big=w.name in BIG_ or w.name=='Dimitroffstraße'
    while s<len(w.P)-6:
        k=int(s);p=w.P[k];T_=w.T[k];l,r=w.L[k],w.R[k];z=rng.random();q=.5 if newz(p) else 1.
        if not on(p,.8):s+=6;continue
        if z<.30*q:                                          # crack across, or part of it
            a=R1(-l+.15,-l*.2);b=R1(r*.2,r-.15);n=max(4,int((b-a)/.55));sk=R1(-.35,.35);P=[p+right(T_)*(a+(b-a)*i/n)+T_*(sk*(a+(b-a)*i/n)+R1(-.13,.13)) for i in range(n+1)];deco(*((0,.12 if rng.random()<.5 else .16) if rng.random()<.7 else (1,.065)),P,R1(.45,.95))
        elif z<.52*q:                                        # crack along the lane
            o=R1(-l+.5,r-.5);n=int(R1(4,11));P=[v for v in along(w,k,n,o,.11,R1(.8,1.5)) if on(v,.12)]
            if len(P)>2:deco(0,.14,P,R1(.4,.9))
        elif z<.66*q:                                        # seam of the two lanes, poured with bitumen
            n=int(R1(6,16));P=[v for v in along(w,k,n,(r-l)/2+.05,.012,1.6) if on(v,.4)]
            if len(P)>2 and not big:deco(1,.075,P,R1(.5,.85))
        elif z<.80*q:                                        # patch
            L_=R1(1.1,4.6);W_=R1(.7,1.5);o=R1(-l+.3+W_/2,r-.3-W_/2);a=p+right(T_)*o;P=[a+T_*L_*i/2 for i in range(3)]
            if all(on(v,W_/2-.05) for v in P):
                deco(4,W_,P,R1(.55,1.));h=right(T_)*W_/2;deco(1,.04,[P[0]-h,P[-1]-h,P[-1]+h,P[0]+h,P[0]-h],R1(.3,.8))
        elif z<.86*q:                                        # trench across the street
            a=-l+.05;b=r-.05;W_=R1(.45,.8);P=[p+right(T_)*(a+(b-a)*i/4) for i in range(5)];deco(4,W_,P,R1(.6,1.));[deco(1,.035,[v+T_*W_/2*e for v in P],R1(.3,.8)) for e in(-1,1)]
        elif z<.90*q and not big:                            # long trench beside the kerb
            sg=1 if rng.random()<.5 else -1;W_=R1(.5,.75);n=int(R1(6,18));P=[v for v in along(w,k,n,sg*((r if sg>0 else l)-.75-W_/2),0,2.) if on(v,.3)]
            if len(P)>3:deco(4,W_,P,R1(.6,1.));[deco(1,.035,[v+right(T_)*W_/2*e for v in P],R1(.3,.8)) for e in(-1,1)]
        elif z<.96:deco(6,(u:=R1(.35,.9)),[p+right(T_)*(o:=R1(-l+.6,r-.6))-T_*u*.5,p+right(T_)*o+T_*u*.5],R1(.35,.8))
        s+=R1(5,13)
# black marks of braking before the stop lines, oil where cars wait
def brake(F,t,o,dirn,n=2):
    for _ in range(n):
        L_=R1(3.5,9);s=R1(.3,2.5);e=o+R1(-.25,.25)
        for q in(-.76,.76):deco(3,.19,[F.at(t-dirn*(s+L_*i/4),e+q) for i in range(5)],R1(.25,.6))
    deco(6,.7,[F.at(t-dirn*2.2,o-.05),F.at(t-dirn*2.9,o+.05)],R1(.4,.8))
for F,t,o,d_ in((L1,797.,.9,1),(L1,799.7,3.7,1),(L1,832.7,-4.,-1),(L1,835.7,-.9,-1),(L1,318.6,1.6,1),(L1,327.,-1.4,-1),(L1,1346.9,1.7,1),(L1,1364.2,-1.4,-1),(L1,618.6,1.6,1),(L1,624.5,-1.4,-1),(DW,199.9,1.5,1),(DW,257.,-1.2,-1)):brake(F,t,o,d_)
for j in J:
    for a in j['A']:
        if a['name'] in BIG_ or not a['name'] or not hard(a['w']) or rng.random()>.35:continue
        P=a['P'];i=int(R1(8,13))
        if i+9<len(P) and on(P[i],.9) and on(P[i+8],.9):
            d=P[i]-P[i+8];d=d/max(np.hypot(*d),1e-9)
            for q in(-.76,.76):deco(3,.18,[P[i+8]+right(d)*(1.1+q),P[i+4]+right(d)*(1.1+q),P[i]+right(d)*(1.1+q)],R1(.2,.5))
print('flat things on the asphalt',dict(cnt))
# ======== dust, leaves and weeds along the kerbs
NOTAT=[(p['x'],p['z'],0) for p in PADS]
for k,old,Q,w in OUT:
    n=len(Q);i=int(R1(0,12))
    while i<n-6:
        m=int(R1(6,26));S_=Q[i:i+m]
        if len(S_)>4 and w is not None and not any(inband(q) for q in S_):
            g=outn(S_)
            if k in(1,2):
                if rng.random()<.62:deco(5,(wd:=R1(.22,.5)),rdp((S_-g*(wd/2+.03))[::1],.04,3.),R1(.3,.9))
                for q,v in zip(S_[::2],g[::2]):
                    if rng.random()<(.3 if k==1 else .2):b=q-v*R1(.12,.42);LEAF.append((b[0],b[1],R1(.22,.46),R1(0,360)))
        i+=m+int(R1(3,40))
    for q,v in list(zip(Q,outn(Q)))[::3] if len(Q)>3 else ():
        z=rng.random()
        if z<.16 and k in(1,2) and not inband(q) and not atstop(q):b=q+v*(.1 if k==1 else .07)+np.array((R1(-.05,.05),R1(-.05,.05)));WEED.append((b[0],b[1],R1(.08,.27),R1(0,100)))
# weeds at the foot of posts
for o in O:
    if o[0] in('sg','nm','hp','cb','ds','hs') and rng.random()<.5:WEED.append((o[1]+R1(-.12,.12),o[2]+R1(-.12,.12),R1(.10,.30),R1(0,100)))
print('leaves',len(LEAF),'weeds',len(WEED))
# ======== cabinets of telephone and power at the edge of the footways
CBN=0;last=[]
for j in sorted(J,key=lambda j:(round(j['p'][0]/40),j['p'][1])):
    p=np.array(j['p'],float);A=[a for a in j['A'] if a['name'] and hard(a['w'])]
    if len(A)<3 or not inn2(p):continue
    dd=min([math.hypot(p[0]-x,p[1]-z) for x,z in last]+[1e9])
    if dd<95:continue
    done_=False
    for a in A:
        P=a['P']
        for i,s_ in((24,1),(24,-1),(30,1),(30,-1),(18,1),(18,-1)):
            if i+3>=len(P):continue
            d=P[i+2]-P[i-2];d=d/max(np.hypot(*d),1e-9);e0=edge(P[i],d,s_);m=right(d)*s_
            for o in(2.6,2.2,3.,1.8,3.5):
                q=P[i]+m*(e0+o);kk=0 if CBN%5<2 else 1;W_=.66 if kk==0 else .44
                if sd(*q)<-1.15 and clear(*q)>.32 and clear(*(q+d*W_))>.3 and clear(*(q-d*W_))>.3 and not onway(*q,W_+.35) and not onway(*(q+d*W_),.3) and not onway(*(q-d*W_),.3):
                    add('cb',q,yaw(-m),kk,int(rng.integers(6)),rad=W_)
                    if CBN%3==0:
                        q2=q+d*(W_+.75)
                        if clear(*q2)>.35 and not onway(*q2,.8) and sd(*q2)<-1.:add('cb',q2,yaw(-m),1-kk,int(rng.integers(6)),rad=.5)
                    cap('T',q-m*1.1,yaw(d),1.2,.4);done_=True;break
            if done_:break
        if done_:break
    if done_:CBN+=1;last.append(p)
print('cabinets',LOG['cb'])
# ======== yellow boxes with grit at the station, the stops and on the slope
for p in(L1.at(872.,-8.6),L1.at(2215.,-6.6),L1.at(1338.,-7.4),DW.at(276.,6.),L1.at(330.,7.6),(-178.6,506.),DW.at(1392.,5.4)):
    s=street(np.array(p),20.);w,k,_=s;d=w.T[k];m=np.array(p)-w.P[k];m=m/max(np.hypot(*m),1e-9);q=spot(p,d,m,along=(0,1,-1,2,-2,3,-3,5,-5,7,-7),off=(0,.5,-.5,1.,1.5,-1.),c=.72,edge=1.)
    if q is not None:add('gb',q,yaw(-m),0,rad=.6)
# ======== guard rail with reflector posts at the exit of the car park, reflector posts on the stretch without houses
for t in range(1552,1652,24):
    for s_ in(-1,1):
        d=L1.dir(t);q=spot(L1.at(t,s_*4.6),d,right(d)*s_,along=(0,1,-1,2,-2,3,-3),off=(0,.3,.6,1.),c=.3,edge=.4)
        if q is not None:add('lp',q,yaw(-d if s_>0 else d),s_,rad=.06)
# ======== numbers and paper on the lamp posts
PO=[];
for x,y,z,k in lights():
    if k>7:continue
    d=[(math.hypot(p[0]-x,p[1]-z),p) for p in POLES if abs(p[0]-x)<1.4 and abs(p[1]-z)<1.4]
    if d:
        p=min(d,key=lambda a:a[0])[1]
        if all(math.hypot(p[0]-q[0],p[1]-q[1])>.4 for q in PO):PO.append(p)
by=collections.defaultdict(list)
for p in PO:
    s=street(np.array(p[:2]),25.)
    if s:by[s[0].name].append((p,s))
nl=0
for nm_,l in by.items():
    A=np.array([p[:2] for p,_ in l]);c=A-A.mean(0);u=np.linalg.svd(c,full_matrices=False)[2][0] if len(l)>1 else np.array((1.,0));
    for i,k in enumerate(np.argsort(c@u)):
        p,(w,j_,_d)=l[k];v=w.P[j_]-np.array(p[:2]);n_=i+1+(0 if len(l)<90 else 0);ad_=f'ad{1+int(rng.integers(3))}' if rng.random()<.16 else None
        O.append(['ln',round(p[0],2),round(p[1],2),round(yaw(v),1),n_,ad_,round(p[2],3)]);nl+=1
print('lamps with numbers',nl,'streets',len(by))
# ======== stop lines, tactile fields, light paving
for a,t in STOPL:
    P=a['P'];i=min(len(P)-4,int((t+.4)*2));d=P[i+2]-P[i-2];d=d/np.hypot(*d);e=edge(P[i],d,-1);m=-right(d);PAINT.append(('w',.5,[tuple(P[i]+m*.08),tuple(P[i]+m*(e-.15))]))
def tac(F,a,b,w):PAINT.append(('s',w,[tuple(F.at(*a)),tuple(F.at(*b))]))
PAINT.append(('l',4.8,[tuple(L1.at(621.3,o)) for o in(-6.,-4.6,-3.35)]));PAINT.append(('l',4.8,[tuple(L1.at(621.3,o)) for o in(3.45,4.6,5.9)]))
tac(L1,(622.5,-8.1),(622.5,-3.4),1.2);tac(L1,(619.4,-3.8),(621.9,-3.8),.9);tac(L1,(620.4,3.5),(620.4,7.),.6);tac(L1,(619.4,3.85),(623.2,3.85),.6)
for t,o0,o1 in((323.35,-5.6,-3.3),(323.35,3.4,5.6)):tac(L1,(t,o0),(t,o1),.9)
for F,c_,d_ in((L1,(803.45,-6.05),0),(L1,(803.55,6.7),0),(L1,(828.6,-7.75),0),(L1,(828.7,6.4),0)):
    t,o=c_;s_=1 if o>0 else -1;tac(F,(t,o),(t,o+s_*1.1),2.4)
for (t0,o0),(t1,o1) in(((808.6,-8.8),(808.6,-11.6)),((825.8,-9.3),(825.8,-11.9)),((807.2,9.7),(807.2,12.6)),((824.9,8.3),(824.9,11.6))):tac(L1,(t0,o0),(t1,o1),.6)
tac(L1,(2227.4,-6.),(2227.4,-3.45),.9);tac(L1,(2230.,-3.75),(2243.6,-3.75),.3);tac(L1,(2236.8,4.2),(2236.8,6.3),.9);tac(L1,(2220.4,4.45),(2235.6,4.45),.3)
_s=1 if SF.loc((331.2,304.3))[1]>0 else -1;PAINT.append(('s',.9,[tuple(SF.at(4.2,_s*.35)),tuple(SF.at(4.2,_s*1.9))]));PAINT.append(('s',.3,[tuple(SF.at(1.8,_s*.55)),tuple(SF.at(12.,_s*.55))]))
# chewing gum and spots where people wait
for F,t,o in((L1,2229.,-4.6),(L1,2231.,5.1),(L1,866.,-8.4),(L1,909.,5.4),(L1,621.,-4.6),(L1,621.,4.8),(L1,803.,8.),(L1,828.,-8.),(L1,1350.,-7.)):deco(7,2.6,[F.at(t-3,o),F.at(t,o),F.at(t+3,o)],R1(.6,1.))
# ======== narrowings
CK=0
for n_,p in enumerate(((-304.7,-283.8),(-257.8,-175.0),(-257.5,-140.7),(-254.0,-350.0),(-253.1,-420.7),(-91.2,-8.0),(5.5,12.7),(56.7,-38.9),(83.7,-212.0),(610.1,95.6))):
    w,i,_=street(np.array(p));placed=False
    for s_ in((1,-1) if n_%2 else (-1,1)):
        for sh_ in(0,3,-3,6,-6,9,-9):
            k=i+sh_
            if not 6<k<len(w.P)-6:continue
            S_=[];bad=False
            for e,b in((-4.,0.),(-3.2,.55),(-2.3,1.1),(-1.2,1.25),(0,1.25),(1.2,1.25),(2.3,1.1),(3.2,.55),(4.,0.)):
                q=w.P[k]+w.T[k]*e;m=right(w.T[k])*s_;d=edge(q,w.T[k],s_)
                if onway(*(q+m*(d+.8)),.6) or onway(*(q+m*(d-.4)),.6):bad=True;break
                a=q+m*(d+.1);c=q+m*(d-b-.02);S_.append([round(float(v),2) for v in(a[0],a[1],c[0],c[1])])
            if bad:continue
            c=w.P[k]-w.T[k]*2.2;m=right(w.T[k])*s_;d=edge(c,w.T[k],s_);q=c+m*(d-.55);f_=yaw(-w.T[k]) if s_>0 else yaw(w.T[k])
            if s_<0:c=w.P[k]+w.T[k]*2.2;d=edge(c,w.T[k],s_);q=c+m*(d-.55)
            add('ck',w.P[k]+m*(d-.4),0,S_,[round(float(q[0]),2),round(float(q[1]),2),round(f_,1)],rad=.3);CK+=1;placed=True;break
        if placed:break
for o in O:
    if o[0]=='ck':
        for _ in range(11):
            v=o[4][int(rng.integers(1,len(o[4])-1))];u=R1(.2,.8);WEED.append((v[0]+(v[2]-v[0])*u,v[1]+(v[3]-v[1])*u,R1(.25,.6),R1(0,100)))
print('narrowings',CK);print(collections.Counter(o[0] for o in O))
