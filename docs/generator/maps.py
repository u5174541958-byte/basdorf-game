"""class distance maps T1 (asphalt, pavers, loose) T2 (setts, forest floor, sky visibility) and the colour map"""
from ground import *
AL=json.load(open(GEO+'alkis.json'));print(collections.Counter(a[0] for a in AL['N']).most_common(30))
z=np.load(DATA+'cls0.npz');cl,mat,bld,h=z['cl'],z['mat'],z['B'],z['h']/4.;T=road_table();gm=np.load(DATA+'gmesh.npz')
g_=lambda p:[(a,-b) for a,b in p]
def zone(*names):
    m=np.zeros((N,N),np.uint8)
    for a,b,r in AL['N']:
        if a in names:
            for k,p in r:poly(m,g_(p),255 if k=='e' else 0)
    return m>0
rail=zone('Bahnverkehr');wood=zone('Wald','Gehölz')
C=crop(np.array(dop())).astype(np.float32);v=cv2.GaussianBlur((C[...,3]-C[...,2])/(C[...,3]+C[...,2]+1),(0,0),1.1);C=C[...,:3];br=cv2.GaussianBlur(C.mean(2),(0,0),1.1);sat=cv2.GaussianBlur(C[...,2]-C[...,0],(0,0),2.)
# ---- complete the cover: nearest seen ground
k=(cl==0)&(mat==0);d,l=cv2.distanceTransformWithLabels((cl==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);iy,ix=np.nonzero(cl);t=np.zeros(l.max()+1,np.uint8);t[l[iy,ix]]=cl[iy,ix];c=np.where(cl==0,t[l],cl);c[(cl==0)&(d*R>9)]=1
dense=cv2.GaussianBlur(((h>5)&~bld).astype(np.float32),(0,0),22);forest=np.clip((np.maximum(dense-.45,wood*.35)*3.2),0,1);forest[(cl>0)&(cl<3)&(v>.2)]*=.55
pv=((c==4)|(c==3)|(c==5)).astype(np.float32);pv[(cl==0)&(forest>.5)&(mat==0)]=0;pv=(cv2.GaussianBlur(pv,(0,0),1.6)>.5)
def despeck(m,a,b):
    for inv,s in((0,a),(1,b)):
        q=(m if not inv else ~m).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(q,connectivity=4);sm=st[:,4]*R*R<s;sm[0]=False;w=sm[lb];m=np.where(w,bool(inv),m)
    return m
pv=despeck(pv,9.,5.)
loose=(rail&pv)|(pv&(cv2.GaussianBlur((br>158).astype(np.float32)*(sat>10),(0,0),5)>.5)&(mat==0))|(mat==4)
loose=despeck(cv2.GaussianBlur(loose.astype(np.float32),(0,0),2)>.5,14,8)
# paved areas that crowns hid in the ortho photo, known from the pictures: REWE car park with its drive
LOT=[[191.9,-337.6],[274.8,-318.7],[275.8,-323.1],[279.1,-322.4],[292.2,-379.9],[260.6,-387.1],[265.9,-410.5],[261.1,-411.6],[260.6,-409.7],[211.4,-420.9],[207.2,-402.4],[204.1,-386.6]]
fm=np.zeros((N,N),np.uint8);HOME and (poly(fm,LOT),poly(fm,[(175.8,-341.3),(192.4,-337.5),(195.4,-345.4),(178.1,-349.3)]));fm=fm>0;pv|=fm;loose&=~fm;forest[fm]=0;c[fm&(c<3)]=4
NETTO_SQ=[(55.5,398.8),(61.,397.4),(67.,400.8),(63.6,412.),(68.,413.),(69.5,408.),(71.7,399.),(82.9,368.6),(79.,367.),(74.6,378.),(66.,376.4),(63.6,371.6),(59.,378.),(56.6,386.),(53.6,392.6)];nq=np.zeros((N,N),np.uint8);HOME and poly(nq,NETTO_SQ);nq=nq>0;pv|=nq;loose&=~nq;forest[nq]=0;c[nq&(c<3)]=5
def sdf(m):
    m=m.astype(np.uint8);a=cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5);return cv2.GaussianBlur(np.clip(a,-14,14)*R,(0,0),1.6)
M=2048;res=lambda a:cv2.resize(a,(M,M),interpolation=cv2.INTER_AREA)
def group(f):F,_=street_field([t for t in T if f(t)],M,E_*2/M,4.);return -F
SA=np.maximum(group(lambda t:t['kerb']>0 and t['m']=='A' or t['m']=='A' and t['k']=='service'),-9)
SC=group(lambda t:t['m']=='C');SPr=group(lambda t:t['m']=='P');SS=group(lambda t:t['m']=='S')
sp=np.maximum(res(sdf(pv&~loose)),SPr);sl=np.maximum(res(sdf(loose)),SS);sa=SA;sc=SC
# the schoolyard court, car parks of the L100 shops etc. are asphalt in the photo: large, neutral grey, no joints visible -> asphalt
big=cv2.erode((pv&~loose).astype(np.uint8),np.ones((25,25),np.uint8));big=cv2.dilate(big,np.ones((27,27),np.uint8))>0;big&=pv&~loose&(sat<13)&(cv2.distanceTransform(((mat==0)).astype(np.uint8),cv2.DIST_L2,5)*R>3.4);sa=np.maximum(sa,res(sdf(despeck(big,250,40))));sa=np.maximum(sa,res(sdf(cv2.morphologyEx((cl==5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0)))
sa=np.minimum(sa,-res(sdf(nq|fm)));sp=np.maximum(sp,res(sdf(nq|fm)))      # shaped pavers on the pictures, not asphalt
sm_=np.zeros((N,N),np.uint8);[poly(sm_,q) for q in facts.SETTS if HOME];sq_=res(sdf(sm_>0));sc=np.maximum(sc,sq_);sp=np.minimum(sp,-sq_);sa=np.minimum(sa,-sq_)
# surfaces seen from the street (groundseen.py)
SEEN_=json.load(open(DATA+'ground_seen.json')) if HOME and os.path.exists(DATA+'ground_seen.json') else [];tints=[]
for o_ in SEEN_:
    m_=np.zeros((N,N),np.uint8);poly(m_,o_['p']);m_=m_>0
    if o_['soft']:m_&=pv
    q_=res(sdf(m_));ch=dict(asph=0,pave=1,loose=2,sett=3).get(o_['k'],9);sa,sp,sl,sc=[np.maximum(c_,q_) if i_==ch else np.minimum(c_,-q_) for i_,c_ in enumerate((sa,sp,sl,sc))];pv[m_]=o_['k']!='grass';loose[m_]=o_['k']=='loose';forest[m_]=0
    if o_['tint'] and m_.any():      # only the part of the mask that is used: whole masks of 60 surfaces took more than 2 GB
        ys,xs=np.nonzero(m_.any(1))[0],np.nonzero(m_.any(0))[0];b_=(max(0,ys[0]-6),min(N,ys[-1]+7),max(0,xs[0]-6),min(N,xs[-1]+7));tints.append((b_,m_[b_[0]:b_[1],b_[2]:b_[3]].copy(),o_['tint'][::-1]))
enc=lambda a:np.clip(np.round(a/2.5*127.5+127.5),0,255).astype(np.uint8)
# on paved ground the forest channel tells the shape of the pavers: 0 by colour, 102 interlocking, 178 rectangular, 255 washed concrete stones
fo_=res(forest.astype(np.float32));fo_[res(pv.astype(np.float32))>.02]=0
for o_ in SEEN_:
    m_=np.zeros((N,N),np.uint8);poly(m_,o_['p']);m_=(m_>0)&pv if o_['soft'] else m_>0
    if o_['k']=='pave':fo_[res(cv2.dilate(m_.astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32))>.3]={'i':.4,'r':.7,'a':1.}.get(o_.get('ty'),0.)
    elif o_['k']=='grass':fo_[res(m_.astype(np.float32))>.98]=0.
import seam as SM_
T1=SM_.conform(np.stack([enc(sa),enc(sp),enc(sl)],-1),lambda f:np.load(f+'T1.npy'),8,'surfaces');np.save(DATA+'T1.npy',T1);np.save(DATA+'T2a.npy',SM_.conform(np.stack([enc(sc),(fo_*255).astype(np.uint8)],-1),lambda f:np.load(f+'T2a.npy'),8,'setts and forest'))
# ---- colour of the ground without shadows, crowns and cars
hs=h;low=(hs<.45)&~bld&(br>66);grp=np.zeros((N,N),np.uint8);up=lambda a:cv2.resize(a,(N,N),interpolation=1)
grp[:]=1;grp[pv]=2;grp[loose]=3;grp[up(sa)>0]=4;grp[up(np.maximum(sc,SPr))>0]=5;grp[up(SS)>0]=3;grp[up(SA)>0]=6
out=np.zeros((N,N,3),np.float32);vb=v
pal={}
for g in range(1,7):
    zone_=grp==g;ok=zone_&low&((vb<.12) if g>1 else (vb>.06));ok=cv2.erode(ok.astype(np.uint8),np.ones((2,2),np.uint8))>0
    w=ok.astype(np.float32);B_=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
    m0=B_(C*w[...,None],14)/np.maximum(B_(w,14),1e-3)[...,None];dv=np.abs(C-m0).max(2);w*=(dv<(17 if g>4 else 24 if g==4 else 30 if g>1 else 44));w*=(C.mean(2)>m0.mean(2)-(9 if g>3 else 18 if g>1 else 40));med=np.median(C[w>0],0) if (w>0).any() else np.array((120,120,120));pal[g]=med.round()
    # light spots inside a wide tree shadow are still shadow: darker and bluer than the sunny ground around
    lum=C.mean(2);blue=C[...,0]-C[...,2];ref=np.median(lum[w>0]) if (w>0).any() else 120.;w1=w*(lum>ref*.80);q=np.maximum(B_(w1,45),1e-3);l1=B_(lum*w1,45)/q;b1=B_(blue*w1,45)/q;kn=B_(w1,45)>.01;w*=~(kn&(lum<l1*(.88 if g>1 else .74))&(blue>b1+(7 if g>1 else 12)));w*=~(~kn&(lum<ref*.78)&(blue>(np.median(blue[w1>0]) if (w1>0).any() else 0.)+9))
    acc=np.zeros((N,N,3),np.float32);aw=np.zeros((N,N),np.float32)
    for s in((2.2 if g>4 else 1. if g>1 else .8),4,8,16,34,70):      # finest scale that has data wins
        q=B_(w,s);x=B_(C*w[...,None],s)/np.maximum(q,1e-4)[...,None];a=np.clip((q-.12)/.35,0,1)*(1-aw);acc+=x*a[...,None];aw+=a
    acc+=med*(1-aw)[...,None];e=cv2.dilate(zone_.astype(np.uint8),np.ones((3,3),np.uint8))>0;out[zone_]=acc[zone_]
print('medians BGR',pal);del acc,aw,m0,dv,w,w1,l1,b1,kn,lum,blue,ok,zone_,q,x,a;import gc;gc.collect()
# calibration to plausible albedo in linear light
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
def cal(a,k,s,gamma=1.):
    x=lin(np.clip(a/255.,0,1).astype(np.float32));y=x@np.array((.07,.72,.21),np.float32);x=y[...,None]+(x-y[...,None])*s;return np.clip(srgb(np.clip(x*k,0,1)),0,1)*255
gr=cal(out,.56,1.15);r_,rk=__import__('roofmap').write(C);q=(grp==1)[...,None];gr=np.where(q,np.clip(gr*np.array((.80,1.13,.97),np.float32)*1.06,0,255),gr)
k_=cv2.GaussianBlur(nq.astype(np.float32),(0,0),1.)[...,None];lum=gr.mean(2,keepdims=True)/max(1.,float(gr[nq].mean()) if nq.any() else 1.);gr=gr*(1-k_)+np.clip(np.array((104,108,128),np.float32)*(.65+.35*lum),0,255)*k_      # red-brown shaped pavers on the pictures of the square
# the path on the east side of Prenzlauer Strasse: red half towards the street, beige half beyond it, grey with one red line north of the junction; grey on the west side (photos 2024-07, 2025-07)
def tint(m,c):
    global gr
    k=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),.6)[...,None]*.85;gr=gr*(1-k)+np.array(c,np.float32)*(.8+.2*np.clip(gr.mean(2,keepdims=True)/130,.6,1.3))*k
for t in T:
    if not t['i'].startswith('l100'):continue
    if t['i']=='l100West':m=np.zeros((N,N),np.uint8);ribbon(m,t['g'],1.05,1.05);tint(m,(124,131,134));continue
    g=t['g'];so=g[g[:,1]<292];no=g[g[:,1]>344];e=1. if side(g,1.)[:,0].mean()>g[:,0].mean() else -1.
    for q,o_,w_,c_ in((so,-.6,.6,(98,106,136)),(so,.6,.6,(124,136,143)),(no,0.,1.15,(124,131,134)),(no,-.35,.15,(98,106,136))):
        if len(q)>1:m=np.zeros((N,N),np.uint8);ribbon(m,side(q,e*o_),w_,w_);tint(m,c_)
whole=gr
for (a_,b_,c0_,c1_),m_,c_ in tints:gr=whole[a_:b_,c0_:c1_];tint(m_.astype(np.uint8),c_);whole[a_:b_,c0_:c1_]=gr
gr=whole
rm=bld.astype(np.uint8);gi=cv2.inpaint(np.clip(cv2.resize(gr,(2048,2048),interpolation=cv2.INTER_AREA),0,255).astype(np.uint8),cv2.dilate(cv2.resize(rm,(2048,2048),interpolation=cv2.INTER_AREA),np.ones((3,3),np.uint8)),3,cv2.INPAINT_TELEA) if 0 else None
w=(1-cv2.dilate(rm,np.ones((3,3),np.uint8))).astype(np.float32);g2=gr*w[...,None];q=w.copy();acc=g2.copy();aw=w.copy()      # ground colour runs on under the houses
for s_ in(2,5,12,30):
    b=cv2.GaussianBlur(w,(0,0),s_);x=cv2.GaussianBlur(g2,(0,0),s_)/np.maximum(b,1e-4)[...,None];a=np.clip((b-.02)/.1,0,1)*(1-aw);acc+=x*a[...,None];aw+=a
acc+=np.median(gr[w>0],0)*(1-aw)[...,None];import seam;acc=seam.conform(np.clip(acc,0,255).astype(np.float32),lambda f:cv2.imread(f+'base.png'),40,'ground colour');cv2.imwrite(DATA+'base.png',np.clip(acc,0,255).astype(np.uint8))
# roof.png is written by roofmap.py
# map picture: ground, roofs and measured crowns, a little lighter
mp=acc.copy();mp[rk>0]=r_[rk>0];cr=cv2.GaussianBlur(((h>4)&~bld).astype(np.float32),(0,0),1.2)[...,None]*.62;tr=np.array((62,96,74),np.float32)*(.82+.36*np.clip(cv2.GaussianBlur(h,(0,0),1.5)[...,None]/16,0,1));mp=mp*(1-cr)+tr*cr;e=cv2.dilate(rm,np.ones((3,3),np.uint8))-rm;mp[e>0]*=.72;mp=cv2.resize(mp,(1536,1536),interpolation=cv2.INTER_AREA);mp=255*np.clip(mp/255,0,1)**.74;cv2.imwrite(DATA+'map.png',np.clip(mp,0,255).astype(np.uint8));np.save(DATA+'grp.npy',grp);print('ok')
