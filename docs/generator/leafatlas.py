"""Foliage atlas composed from CC0 leaf photographs (ambientCG, Poly Haven): 4 x 4 cards of 512 px, colour + alpha + normal."""
import cv2,zipfile,numpy as np,math
S='/home/claude/v10/tex/src/';C=512
def acg(n):
    z=zipfile.ZipFile(S+n+'.zip');g=lambda k:cv2.imdecode(np.frombuffer(z.read([q for q in z.namelist() if q.endswith(k+'.jpg')][0]),np.uint8),1);return g('Color'),g('Opacity')[...,0]
def ph(n):return cv2.imread(S+f'ph_{n}_diff.png'),cv2.imread(S+f'ph_{n}_alpha.png',0)
def sprites(c,a,mn=1500,mx=1e9,boxes=None):
    """cuts single leaves out, stem down where possible"""
    a=(a>110).astype(np.uint8)*255;n,l,st,_=cv2.connectedComponentsWithStats(a);o=[]
    if boxes:
        for x0,y0,x1,y1 in boxes:H,W=a.shape;q=slice(int(y0*H),int(y1*H)),slice(int(x0*W),int(x1*W));b=a[q];n_,l_,s_,_=cv2.connectedComponentsWithStats(b);j=1+int(np.argmax(s_[1:,4]));o.append(np.dstack([c[q],np.where(l_==j,b,0)]))
        return o
    for i in range(1,n):
        x,y,w,h,s=st[i]
        if s<mn or s>mx:continue
        q=slice(y,y+h),slice(x,x+w);o.append(np.dstack([c[q],np.where(l[q]==i,a[q],0)]))
    return o
def grade(sp,k,tint,sat=1.):
    o=[]
    for q in sp:
        q=q.copy();c=q[...,:3].astype(np.float32);l=c.mean(-1,keepdims=True);c=(l+(c-l)*sat)*k*np.array(tint[::-1],np.float32);q[...,:3]=np.clip(c,0,255);o.append(q)
    return o
class Card:
    def __init__(s,seed):s.c=np.zeros((C,C,3),np.float32);s.a=np.zeros((C,C),np.float32);s.n=np.zeros((C,C,3),np.float32);s.n[...,2]=1;s.r=np.random.default_rng(seed)
    def put(s,sp,x,y,size,ang,k=1.,flipx=None,tilt=None,squash=1.):
        """sprite with its foot (bottom centre) at x,y; size = height in px; ang 0 = up, clockwise"""
        h,w=sp.shape[:2];f=size/h;fx=(-1 if (s.r.random()<.5 if flipx is None else flipx) else 1)*squash;a=math.radians(ang);ca,sa=math.cos(a),math.sin(a);M=np.array([[f*fx*ca,-f*sa,0],[f*fx*sa,f*ca,0]],np.float32);p=M[:,:2]@np.array((w/2,h));M[:,2]=np.array((x,y))-p
        cs=(M[:,:2]@np.array([[0,w,w,0],[0,0,h,h]],np.float32))+M[:,2:];x0,y0=np.floor(cs.min(1)).astype(int)-1;x1,y1=np.ceil(cs.max(1)).astype(int)+2;X0,Y0,X1,Y1=max(x0,2),max(y0,2),min(x1,C-2),min(y1,C-2)
        if X1<=X0 or Y1<=Y0:return
        M[:,2]-=(X0,Y0);q=cv2.warpAffine(sp,M,(X1-X0,Y1-Y0),flags=cv2.INTER_AREA if f<.6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);al=(q[...,3]/255.).astype(np.float32);al=np.clip((al-.35)*3,0,1);t=slice(Y0,Y1),slice(X0,X1);e=al[...,None];s.c[t]=s.c[t]*(1-e)+q[...,:3]*k*e;s.a[t]=np.maximum(s.a[t],al)
        n=np.array(tilt if tilt is not None else (s.r.normal(0,.42),s.r.normal(.12,.40),1.));n/=np.linalg.norm(n);s.n[t]=s.n[t]*(1-e)+n.astype(np.float32)*e
    def twig(s,p,q,w,col=(62,74,88)):
        m=np.zeros((C,C),np.uint8);cv2.line(m,tuple(int(v) for v in p),tuple(int(v) for v in q),255,max(1,int(w)),cv2.LINE_AA);e=(m/255.)[...,None].astype(np.float32);s.c[:]=s.c*(1-e)+np.array(col,np.float32)*e;s.a[:]=np.maximum(s.a,e[...,0])
    def out(s):
        # spread colour under the transparent area so that mip levels stay clean
        a=s.a.copy();c=s.c*a[...,None];w=a.copy();r=c.copy();rw=w.copy()
        for k in(2,5,12,30,80):b=cv2.GaussianBlur(c,(0,0),k);bw=cv2.GaussianBlur(w,(0,0),k);m=np.clip(1-rw,0,1)*np.clip(bw*20,0,1);r+=b/np.maximum(bw,1e-4)[...,None]*m[...,None];rw+=m
        r/=np.maximum(rw,1e-3)[...,None];n=s.n/np.linalg.norm(s.n,axis=-1,keepdims=True);return np.dstack([np.clip(r,0,255),a*255]).astype(np.uint8),np.clip(n*127.5+127.5,0,255).astype(np.uint8)
def branch(seed,sp,leaf,nt=9,per=11,spread=62,droop=0.,top=.96):
    """flat spray: main twig from the lower edge, side twigs, leaves in back to front order"""
    k=Card(seed);r=k.r;L=[];B=np.array((C/2,C*.99));A=np.array((C/2+r.uniform(-25,25),C*(1-top)));T=[(B,A)]
    for i in range(nt):
        t=.16+.78*(i+.5)/nt;p=B+(A-B)*t;sd=1 if i%2 else -1;a=math.radians(sd*(spread+r.uniform(-12,12))*(1-.35*t));l=C*(.47*(1-t*.62))*r.uniform(.85,1.08);q=p+np.array((math.sin(a),-math.cos(a)))*l+np.array((0,droop*l));T.append((p,q))
    for a,b in T:
        k.twig(a,b,3 if a is B else 2)
        n=int(per*np.linalg.norm(b-a)/(C*.45))+1
        for j in range(n):
            t=(j+.6)/n;p=a+(b-a)*t+r.normal(0,5,2);d=b-a;L.append((r.random(),p,math.degrees(math.atan2(d[0],-d[1]))+(1 if j%2 else -1)*r.uniform(18,74)))
        L.append((.9,b,math.degrees(math.atan2((b-a)[0],-(b-a)[1]))+r.uniform(-15,15)))
    L.sort(key=lambda q:q[0])
    for z,p,a in L:k.put(sp[r.integers(len(sp))],p[0],p[1],leaf*r.uniform(.72,1.12),a,.52+.50*z+r.normal(0,.05),squash=r.uniform(.6,1.))
    return k
if __name__=='__main__':
    lind=grade(sprites(*acg('LeafSet023'),mn=9000),.60,(.98,1.0,.80));lind=[cv2.rotate(q,cv2.ROTATE_90_COUNTERCLOCKWISE) if q.shape[1]>q.shape[0] else q for q in lind];lind=[cv2.rotate(q,cv2.ROTATE_180) if 0 else q for q in lind]
    mapl=grade(sprites(*acg('LeafSet010'),mn=9000),.62,(.95,1.,.9));oak=grade(sprites(*acg('LeafSet016'),mn=9000),.50,(1.,1.,.72));horn=grade(sprites(*acg('LeafSet014'),mn=9000),.50,(1.,1.03,.78));ald=grade(sprites(*acg('LeafSet024'),mn=9000),.62,(1.0,1.03,.90))
    c,a=ph('pine_tree_01_twig');pine=grade(sprites(c,a,boxes=[(.02,.02,.24,.45),(.66,.33,.95,.53)]),1.05,(.92,1.02,.86));pine[1]=cv2.rotate(pine[1],cv2.ROTATE_90_COUNTERCLOCKWISE)
    c,a=ph('fir_tree_01_twig');fir=grade(sprites(c,a,boxes=[(.30,.40,.65,.79),(.63,.43,.97,.84),(.64,.03,.95,.38),(.18,.04,.44,.33)]),.95,(.92,1.02,.95))
    c,a=ph('grass_medium_02');bl=sprites(c,a,boxes=[(.02,.05,.10,.99),(.13,.12,.24,.99),(.33,.20,.42,.74),(.64,.12,.72,.90),(.88,.04,.97,1.)]);dryb=sprites(c,a,boxes=[(.42,.03,.60,.78),(.77,.25,.86,.62)])
    c,a=ph('nettle_plant');net=grade(sprites(c,a,mn=7000,mx=90000),1.0,(1,1,.9));c,a=ph('dandelion_01');dan=sprites(c,a,boxes=[(.58,.02,.79,.25),(.80,.02,.99,.24)]);dl=sprites(c,a,boxes=[(.04,.21,.17,.83),(.20,.18,.37,.82)])
    small=grade(sprites(*acg('LeafSet024'),mn=9000),.70,(1.05,1.04,.72));K=[None]*16
    K[0]=branch(1,lind,78,10,9);K[1]=branch(2,lind,70,11,10,70,.10);K[2]=branch(3,mapl,104,9,7);K[3]=branch(4,oak,88,10,9)
    K[4]=branch(5,horn,46,13,17,50,.34);K[5]=branch(6,small,54,11,14)
    for i,s in((6,7),(7,8)):      # pine: whorls of needle brushes at the end of a crooked twig
        k=Card(s);r=k.r;P=[];k.twig((C/2,C*.99),(C/2,C*.45),6)
        for j in range(11):
            a=r.uniform(-75,75);l=r.uniform(.20,.42)*C;p=np.array((C/2,C*r.uniform(.42,.80)));q=p+np.array((math.sin(math.radians(a)),-math.cos(math.radians(a))))*l;k.twig(p,q,4);P.append((q,a))
        L=[(r.random(),q+r.normal(0,16,2),a+r.uniform(-58,58)) for q,a in P for _ in range(5)];L.sort(key=lambda q:q[0])
        for z,p,a in L:k.put(pine[int(r.random()<.35)],p[0],p[1]+30,r.uniform(110,165),a,.60+.48*z,squash=r.uniform(.75,1.05))
        K[i]=k
    for i,s in((8,9),(9,10)):     # spruce spray
        k=Card(s);r=k.r;k.twig((C/2,C*.99),(C/2,C*.05),6);L=[]
        for j in range(13):t=j/13;sd=1 if j%2 else -1;L.append((t,(C/2,C*(.98-.80*t)),sd*r.uniform(46,66)*(1-.25*t),C*(.52*(1-t*.55))))
        for z,p,a,h in L:k.put(fir[r.integers(3)],p[0],p[1],h,a,.70+.32*r.random(),squash=r.uniform(.8,1.))
        k.put(fir[0],C/2,C*.30,C*.32,0,1.);K[i]=k
    # clipped hedge: dense leaves over the full card; thuja: scaly sprays
    k=Card(11);r=k.r;k.c[:]=(16,40,26)
    for j in range(620):z=j/620;k.put(small[r.integers(len(small))],r.uniform(-10,C+10),r.uniform(-10,C+30),r.uniform(34,54),r.uniform(0,360),.42+.62*z)
    k.a[:]=1;K[10]=k
    k=Card(12);r=k.r;k.c[:]=(18,30,18)
    for j in range(260):z=j/260;k.put(fir[r.integers(4)],r.uniform(-20,C+20),r.uniform(10,C+80),r.uniform(90,150),r.normal(0,22),(.45+.62*z),squash=.7)
    k.a[:]=1;K[11]=k
    def tuft(seed,n,bs,hh,sp,dk=1.):
        k=Card(seed);r=k.r
        for j in range(n):z=j/n;x=C/2+r.normal(0,C*.13);k.put(bs[r.integers(len(bs))],x,C*1.0,C*r.uniform(*hh),(x-C/2)/C*sp+r.normal(0,13),(.60+.5*z)*dk,squash=r.uniform(.8,1.6))
        return k
    g=grade(bl,.88,(.86,1.,.72));K[12]=tuft(13,58,g,(.42,.94),95);K[13]=tuft(14,64,g*2+grade(bl,.95,(1.45,1.12,.72)),(.45,.98),80)
    k=tuft(15,26,g,(.3,.7),90);r=k.r
    for j in range(16):k.put(net[r.integers(len(net))],C/2+r.normal(0,95),C*r.uniform(.5,.95),r.uniform(80,150),r.normal(0,55),.55+.5*j/16)
    for j in range(5):k.put(dan[j%2],C/2+r.normal(0,120),C*r.uniform(.25,.60),46,r.uniform(-20,20),1.)
    K[14]=k
    A=np.zeros((2048,2048,4),np.uint8);N=np.full((2048,2048,3),(128,128,255),np.uint8)
    for i,k in enumerate(K[:15]):c,n=k.out();y,x=(i//4)*C,(i%4)*C;A[y:y+C,x:x+C]=c;N[y:y+C,x:x+C]=n
    # bark, four strips of 128 px
    rd=lambda f,k,t:np.clip(cv2.resize(cv2.imread(f),(512,512),interpolation=3)[:,:128].astype(np.float32)*k*np.array(t[::-1]),0,255)
    import os,subprocess
    for n in('bark_brown_02','bark_platanus'):
        f=S+n+'_diff.jpg'
        if not os.path.exists(f):subprocess.run(['curl','-sfL','-m','100','-o',f,f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{n}/{n}_diff_1k.jpg'])
    B=[rd(S+'bark_brown_02_diff.jpg',.95,(1,1,1)),rd(S+'pine_bark_diff.jpg',1.05,(1.05,.95,.85)),None,rd(S+'pine_bark_diff.jpg',.62,(1,1,1))];r=np.random.default_rng(3);b=np.full((512,128,3),(214,218,218),np.float32)*(1+.05*cv2.GaussianBlur(r.normal(0,1,(512,128)),(0,0),6)[...,None]*4)
    for j in range(46):y,x,w=r.integers(0,512),r.integers(-10,128),r.integers(12,60);cv2.ellipse(b,(int(x),int(y)),(int(w),int(r.integers(1,5))),0,0,360,(52,56,58),-1,cv2.LINE_AA)
    B[2]=b
    for j,q in enumerate(B):A[1536:,1536+j*128:1664+j*128,:3]=q
    A[1536:,1536:,3]=255
    cv2.imwrite('/home/claude/v10/tex/leaf.png',A);cv2.imwrite('/home/claude/v10/tex/leafn.png',N[...,::-1])
    e=A[...,3:]/255.;v=(A[...,:3]*e+np.array((220,200,180))*(1-e)).astype(np.uint8);cv2.imwrite('/tmp/la.jpg',cv2.resize(v,(1100,1100),interpolation=3),[1,85])
