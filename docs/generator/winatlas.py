"""Layer 0: windows, doors, shop fronts (8 x 8 cells, alpha 0 = glass). Layer 6: fence panels and railings. Everything is drawn here, nothing is taken from photographs."""
import numpy as np,cv2,random,math
K=512;OUT=256
class Cell:
    def __init__(s,seed=1):s.c=np.zeros((K,K,3),np.float32);s.a=np.zeros((K,K),np.float32);s.r=np.random.default_rng(seed)
    def rect(s,x0,y0,x1,y1,col,a=1.,bev=0.):
        """relative box, y down; bevelled edges"""
        i0,i1,j0,j1=[int(round(v*K)) for v in(y0,y1,x0,x1)];i1,j1=max(i1,i0+1),max(j1,j0+1);q=s.c[i0:i1,j0:j1];h,w=q.shape[:2]
        if h<1 or w<1:return
        col=np.array(col[::-1],np.float32);q[:]=col
        if bev:
            b=max(1,int(bev*K));q[:b]=col*1.10;q[-b:]=col*.72;q[:,:b]=col*1.04;q[:,-b:]=col*.80
        s.a[i0:i1,j0:j1]=a
    def glass(s,x0,y0,x1,y1,cur=0,col=(30,34,36),blind=0.,plant=False,seed=0):
        """dark room, optional net curtain / blind / plants behind the pane"""
        i0,i1,j0,j1=[int(round(v*K)) for v in(y0,y1,x0,x1)];h,w=i1-i0,j1-j0
        if h<4 or w<4:return
        r=np.random.default_rng(seed*77+int(x0*100)*3+int(y0*100));yy=np.linspace(0,1,h)[:,None];xx=np.linspace(0,1,w)[None];q=np.array(col[::-1],np.float32)*(1.25-.55*yy)[...,None]*np.ones((1,w,1),np.float32)
        if cur:       # curtains: 1 net full, 2 side drapes, 3 half net
            f=.5+.5*np.sin(xx*w*.10+np.cumsum(r.normal(0,.18,w))[None]);net=(150+52*f)[...,None]*np.array((.94,.97,1.),np.float32)
            m=np.ones((h,w),np.float32)*.74 if cur==1 else (np.clip((np.abs(xx-.5)*2-(.52+.16*yy))*9,0,1)*.92*np.ones((h,1)) if cur==2 else (yy<.46)*.70*np.ones((1,w)));q=q*(1-m[...,None])+net*m[...,None]
        if plant:
            for _ in range(26):
                cx,cy=r.uniform(.12,.88)*w,h*(1-abs(r.normal(0,.13)));cv2.ellipse(q,(int(cx),int(cy)),(int(r.uniform(6,18)),int(r.uniform(3,8))),float(r.uniform(0,180)),0,360,tuple(float(v) for v in np.array((38,82,52))*r.uniform(.5,1.2)),-1,cv2.LINE_AA)
        if blind>0:
            b=int(h*blind);l=np.arange(b)%9;q[:b]=(np.array((206,208,208))*(.80+.20*(l>1))[:,None])[:,None]*np.ones((1,w,1))
        s.c[i0:i1,j0:j1]=q;s.a[i0:i1,j0:j1]=0.
        if blind>0:s.a[i0:i0+b,j0:j1]=.9
    def sash(s,x0,y0,x1,y1,fc,f=.055,mun=(0,0),**k):
        s.rect(x0,y0,x1,y1,fc,1,.006);s.glass(x0+f,y0+f,x1-f,y1-f,**k);s.rect(x0+f-.008,y0+f-.008,x1-f+.008,y0+f,[v*.55 for v in fc]);
        nx,ny=mun;X0,Y0,X1,Y1=x0+f,y0+f,x1-f,y1-f
        for i in range(1,nx):x=X0+(X1-X0)*i/nx;s.rect(x-.009,Y0,x+.009,Y1,fc,1,.003)
        for i in range(1,ny):y=Y0+(Y1-Y0)*i/ny;s.rect(X0,y-.009,X1,y+.009,fc,1,.003)
    def grain(s,x0,y0,x1,y1,k=.10,vert=True):
        i0,i1,j0,j1=[int(round(v*K)) for v in(y0,y1,x0,x1)];h,w=i1-i0,j1-j0;n=s.r.normal(0,1,(h,w)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),sigmaX=1.2 if vert else 22,sigmaY=22 if vert else 1.2);n/=n.std()+1e-6;s.c[i0:i1,j0:j1]*=(1+k*n)[...,None]
    def out(s):o=np.dstack([np.clip(s.c,0,255),s.a*255]);return cv2.resize(o,(OUT,OUT),interpolation=cv2.INTER_AREA).astype(np.uint8)
WH=(238,238,234);BR=(92,60,38);AN=(62,66,70);GR=(168,170,170);GN=(46,84,62);RD=(142,52,42)
def windows():
    C={}
    def two(i,c,**k):
        q=Cell(i);q.rect(0,0,1,1,c,1,.01);q.sash(.02,.02,.505,.98,c,seed=i,**k);q.sash(.495,.02,.98,.98,c,seed=i+1,**k);C[i]=q
    def one(i,c,**k):q=Cell(i);q.rect(0,0,1,1,c,1,.012);q.sash(.03,.02,.97,.98,c,f=.075,seed=i,**k);C[i]=q
    two(0,WH,cur=2);one(1,WH,cur=3)
    q=Cell(2);q.rect(0,0,1,1,WH);[q.sash(.015+a*.325,.02,.34+a*.325,.98,WH,f=.045,cur=1 if a==1 else 2,seed=9+a) for a in range(3)];C[2]=q
    two(3,WH,mun=(2,3),cur=3);one(4,WH,cur=1,col=(170,176,176));q=Cell(5);q.rect(0,0,1,1,WH);[q.sash(.02+a*.48,.015,.50+a*.48,.99,WH,f=.07,cur=2,seed=20+a) for a in(0,1)];C[5]=q
    two(6,BR,cur=2);C[6].grain(0,0,1,1,.05);two(7,WH,blind=.55);q=Cell(8);q.rect(0,0,1,1,(212,212,208),1);[q.rect(0,y/26,1,y/26+.008,(150,150,148)) for y in range(27)];q.rect(0,0,.03,1,WH,1,.004);q.rect(.97,0,1,1,WH,1,.004);C[8]=q
    two(9,AN,cur=0);one(10,AN,cur=2);two(11,WH,cur=3,plant=True)
    q=Cell(12);q.rect(0,0,1,1,WH);[q.sash(.01+a*.245,.02,.255+a*.245,.98,WH,f=.035,cur=2 if a in(0,3) else 0,plant=a==1,seed=40+a) for a in range(4)];C[12]=q
    q=Cell(13);q.rect(0,0,1,1,(196,200,196))
    for a in range(5):
        for b in range(8):q.glass(.02+a*.194,.012+b*.123,.02+a*.194+.176,.012+b*.123+.108,col=(116,134,130),seed=a*9+b)
    C[13]=q;two(14,WH,mun=(1,2),cur=1);one(15,BR,mun=(2,2),cur=3)
    # shop fronts
    def shop(i,c,stall,seed,poster=None):
        q=Cell(i);q.rect(0,0,1,1,c);q.sash(.0,.0,1.,1.,c,f=.03,col=(44,46,46),seed=seed);r=np.random.default_rng(seed)
        if stall:                                                         # three shelves, goods stand in groups of equal packs
            pal=((176,62,52),(58,92,140),(214,208,194),(72,112,78),(204,160,72),(92,72,60),(160,166,170),(190,116,88),(110,82,112),(226,222,214))
            for lx in(.10,.42,.74):q.rect(lx,.085,lx+.17,.098,(214,218,212),.42)      # lamps at the ceiling
            for y,hm in((.475,.13),(.705,.15),(.945,.16)):
                x=.05+r.uniform(0,.03)
                while x<.92:
                    w,h,n=r.uniform(.022,.052),r.uniform(.055,hm),int(r.integers(2,6));col=np.array(pal[int(r.integers(len(pal)))])*r.uniform(.55,.85);lab=np.array(pal[int(r.integers(len(pal)))])*r.uniform(.7,.95)
                    for _ in range(n):
                        if x+w>.945:break
                        q.rect(x,y-h,x+w-.004,y,[float(v) for v in col],.72);q.rect(x+w*.18,y-h*.62,x+w*.78,y-h*.34,[float(v) for v in lab],.72);x+=w
                    x+=r.uniform(.008,.05)
                q.rect(.03,y,.97,y+.013,(134,130,122),.82);q.rect(.03,y+.013,.97,y+.030,(26,27,27),.55)
        if poster:q.rect(.10,.16,.42,.70,poster,1);q.rect(.13,.20,.39,.30,(245,245,240),1);[q.rect(.13,.36+j*.06,.36,.38+j*.06,(245,245,240),1) for j in range(4)]
        C[i]=q
    shop(16,AN,True,3);shop(17,WH,True,5);shop(18,AN,False,7,(44,110,160));shop(19,WH,False,9,(60,140,80));shop(20,BR,True,11)
    q=Cell(21);q.rect(0,0,1,1,WH);q.sash(0,0,1,1,WH,f=.04,col=(70,76,76),seed=3);q.rect(.04,.62,.96,.96,(232,238,236),.93);q.rect(.04,.80,.96,.96,(60,150,96),1.);[q.rect(.12+a*.0,.68+a*.05,.88,.69+a*.05,(120,150,140),1) for a in range(2)];C[21]=q     # frosted office window with a green strip
    q=Cell(22);q.rect(0,0,1,1,WH);q.sash(0,0,1,.30,WH,f=.022,col=(180,150,20),seed=1);q.rect(.022,.03,.978,.27,(232,184,24),1);q.sash(0,.30,1,1,WH,f=.022,col=(52,56,54),seed=2);q.rect(.022,.72,.978,.978,(236,190,30),1);C[22]=q       # market window, yellow film
    q=Cell(23);q.rect(0,0,1,1,WH);q.rect(.02,.02,.98,.98,(118,92,66),1);r=np.random.default_rng(8)
    for k in range(90):x,y=r.uniform(.05,.93),r.uniform(.10,.92);cv2.circle(q.c,(int(x*K),int(y*K)),int(r.uniform(10,30)),tuple(float(v) for v in[(52,96,168),(48,58,176),(60,140,214),(74,150,96),(196,206,220)][k%5]),-1,cv2.LINE_AA)
    C[23]=q
    # glass without curtains for the shop row on Am Markt (walk video 12.2026)
    def pane(i,c,f=.03,col=(38,42,44),**k):q=Cell(i);q.rect(0,0,1,1,c);q.sash(0,0,1,1,c,f=f,col=col,seed=i,**k);C[i]=q;return q
    pane(27,WH);q=pane(28,WH,.085);q.rect(.0,.0,1.,.035,WH,1);q.rect(.86,.46,.885,.60,(150,154,156),1.);q=pane(29,WH);q.rect(.03,.52,.97,.97,(150,158,160),.86)
    two(30,WH,cur=0);one(31,WH,cur=0);two(32,WH,blind=1.)
    for y in range(int(.05*K),int(.95*K)):
        m=C[32].a[y]==.9;C[32].c[y][m]=C[32].c[y][m]*np.array((1.02,.94,.95),np.float32)
    q=Cell(24);q.rect(0,0,1,1,GR);[q.sash(a*.25,.0,a*.25+.25,1,GR,f=.02,col=(66,76,80),seed=a) for a in range(4)];C[24]=q                      # industrial strip
    q=Cell(25);q.rect(0,0,1,1,WH);[q.sash(.0+a*.2,.0,.2+a*.2,1,WH,f=.018,cur=1 if a in(1,3) else 0,seed=70+a) for a in range(5)];C[25]=q         # bay window, five parts
    q=Cell(26);q.rect(0,0,1,1,(196,176,150));cv2.circle(q.c,(K//2,K//2),int(K*.46),(226,232,234),-1,cv2.LINE_AA);cv2.circle(q.c,(K//2,K//2),int(K*.38),(38,36,32),-1,cv2.LINE_AA);yy,xx=np.mgrid[:K,:K];d=np.hypot(xx-K/2,yy-K/2)/K;q.a[:]=np.where(d<.38,0,np.where(d<.47,1,0.));C[26]=q
    # doors 40..
    def door(i,c,glass=(),gc=(60,66,66),wood=False,side=0.,panels=()):
        q=Cell(i);fr=[v*.92 for v in c];q.rect(0,0,1,1,fr,1,.012);x0,x1=.05,.95-side
        if side:q.sash(.95-side+.01,.02,.98,.99,c,f=.03,col=gc,seed=i)
        q.rect(x0,.03,x1,.995,c,1,.008);w=x1-x0
        for a,b,d,e in panels:q.rect(x0+a*w,b,x0+d*w,e,[v*.93 for v in c],1,.012)
        for a,b,d,e in glass:q.rect(x0+a*w-.012,b-.012,x0+d*w+.012,e+.012,[v*.8 for v in c]);q.glass(x0+a*w,b,x0+d*w,e,col=gc,seed=i)
        if wood:q.grain(0,0,1,1,.07)
        q.rect(x0+w*.88,.47,x0+w*.93,.56,(190,192,192),1,.004);C[i]=q
    door(40,WH,[(.18,.10,.82,.50)],(150,158,158),panels=[(.16,.60,.84,.92)]);door(41,(120,76,42),[(.20,.10,.42,.46),(.56,.10,.78,.46)],wood=True,panels=[(.16,.56,.84,.92)]);door(42,AN,[(.36,.10,.62,.90)],(140,150,152));door(43,(86,56,36),[(.16,.08,.84,.34)],wood=True,panels=[(.12,.42,.47,.92),(.53,.42,.88,.92)])
    door(52,WH,[(.16,.08,.84,.45)],(28,30,30),panels=[(.24,.56,.76,.72)],side=0.);door(53,(120,76,42),[(.22,.08,.78,.52)],side=.30,wood=True);door(54,(64,96,78),[(.22,.08,.78,.40)],wood=True,panels=[(.18,.50,.82,.92)])
    q=Cell(44);q.rect(0,0,1,1,(232,232,228),1);[q.rect(0,.2*j,1,.2*j+.012,(168,168,166)) for j in range(6)];[q.rect(0,.2*j+.10,1,.2*j+.108,(206,206,204)) for j in range(5)];C[44]=q
    q=Cell(45);q.rect(0,0,1,1,(112,72,42),1);[q.rect(j/9,0,j/9+.008,1,(66,42,26)) for j in range(10)];q.grain(0,0,1,1,.09);q.rect(.49,0,.51,1,(60,40,26));C[45]=q
    q=Cell(46);q.rect(0,0,1,1,(176,180,180),1);[q.rect(j/22,0,j/22+.012,1,(134,138,138)) for j in range(23)];q.rect(.47,.52,.53,.55,(60,60,60));C[46]=q
    q=Cell(47);q.rect(0,0,1,1,(150,154,156),1,.012);q.rect(.05,.03,.95,.99,(170,174,176),1,.01);q.rect(.84,.48,.90,.56,(60,62,64));C[47]=q
    q=Cell(48);q.rect(0,0,1,1,(190,194,196),1);[q.rect(0,j/40,1,j/40+.007,(140,144,146)) for j in range(41)];C[48]=q
    q=Cell(49);q.rect(0,0,1,1,AN);[q.sash(.01+a*.49,.01,.50+a*.49,.99,AN,f=.05,col=(48,52,52),seed=90+a) for a in(0,1)];[q.rect(.44+a*.09,.45,.455+a*.09,.60,(200,202,202)) for a in(0,1)];C[49]=q
    q=Cell(50);q.rect(0,0,1,1,WH);[q.sash(a*.25,.0,a*.25+.25,1,WH,f=.018,col=(62,66,64),seed=95+a) for a in range(4)];C[50]=q
    q=Cell(51);q.rect(0,0,1,1,(96,70,48),1);[q.rect(j/12,0,j/12+.007,1,(54,38,26)) for j in range(13)];q.grain(0,0,1,1,.12);[q.rect(0,y,1,y+.05,(84,60,40),1,.006) for y in(.12,.82)];q.rect(.495,0,.505,1,(40,28,20));C[51]=q
    q=Cell(55);q.rect(0,0,1,1,(226,224,214),1);q.a[:]=1;q.rect(.03,.03,.97,1,(214,212,202),1,.01);C[55]=q                                         # bricked-up arch
    A=np.zeros((2048,2048,4),np.uint8);A[...,3]=255;A[...,:3]=128
    for i,q in C.items():y,x=(i>>3)*OUT,(i&7)*OUT;A[y:y+OUT,x:x+OUT]=q.out()
    return cv2.cvtColor(A,cv2.COLOR_BGRA2RGBA)
FN={}
def fences():
    """panels stored as pixel rectangles; returns image and uv table (u0,v0,u1,v1, v down)"""
    S=2048;C=np.zeros((S,S,3),np.uint8);A=np.zeros((S,S),np.uint8);C[:]=(70,84,60)
    def reg(n,x,y,w,h):FN[n]=((x+1)/S,(y+1)/S,(x+w-1)/S,(y+h-1)/S)
    def fill(x,y,w,h,c):C[y-4:y+h+4,x-4:x+w+4]=c[::-1]
    # double bar mat 2.5 x 1.23 m at 409 px/m
    for n,x,y,c in(('mat',8,8,(38,74,58)),('matA',8,528,(52,58,62))):
        w,h=1022,503;fill(x,y,w,h,c);r=h/1.23;m=np.zeros((h*2,w*2),np.uint8)
        for i in range(51):cv2.line(m,(int(i*.05*r*2),0),(int(i*.05*r*2),h*2),255,5)
        for i in range(7):q=int((.02+i*.20)*r*2);cv2.line(m,(0,q),(w*2,q),255,7);cv2.line(m,(0,q+9),(w*2,q+9),255,5)
        A[y:y+h,x:x+w]=cv2.resize(m,(w,h),interpolation=3);reg(n,x,y,w,h)
    w,h=1000,480;x,y=1040,8;fill(x,y,w,h,(120,132,120));m=np.zeros((h*2,w*2),np.uint8)
    for i in range(-40,60):p=int(i*.06*h*2/1.2*1.0);cv2.line(m,(p*1,0),(p+h*2,h*2),255,4);cv2.line(m,(p,h*2),(p+h*2,0),255,4)
    for q in(4,h,h*2-6):cv2.line(m,(0,q),(w*2,q),255,6)
    A[y:y+h,x:x+w]=cv2.resize(m,(w,h),interpolation=3);reg('chain',x,y,w,h)
    def planks(n,x,y,w,h,k,gap,c,top=0,rails=(.2,.75),seed=1):
        r=np.random.default_rng(seed);fill(x,y,w,h,c);m=np.zeros((h,w),np.uint8);p=w/k
        for q in rails:cv2.rectangle(m,(0,int(h*q)),(w,int(h*q)+int(h*.07)),255,-1);C[y+int(h*q):y+int(h*q)+int(h*.07),x:x+w]=(np.array(c[::-1])*.72).astype(np.uint8)
        for i in range(k):
            a,b=int(i*p+gap*p/2),int((i+1)*p-gap*p/2);t=int(top*h);poly=np.array([(a,t),((a+b)//2,0),(b,t),(b,h),(a,h)]);cv2.fillPoly(m,[poly],255);v=r.uniform(.82,1.12);g=cv2.GaussianBlur(r.normal(0,1,(h,b-a)).astype(np.float32),(0,0),sigmaX=1,sigmaY=25);g/=g.std()+1e-6
            q=np.clip(np.array(c[::-1],np.float32)*v*(1+.07*g[...,None]),0,255);q[:,:2]*=.7;q[:,-2:]*=.6;s=C[y:y+h,x+a:x+b];k_=cv2.fillPoly(np.zeros((h,b-a),np.uint8),[poly-(a,0)],1)>0;s[k_]=q[k_].astype(np.uint8)
        A[y:y+h,x:x+w]=m;reg(n,x,y,w,h)
    # brown pickets are the white ones with a tint (adapt.TINT); their place holds four light patterns that get their colour in the scene
    def pat(n,x,y,d,w=496,h=205,k=4):
        fill(x,y,w,h,(232,232,228));m=np.zeros((h*k,w*k),np.uint8);d(m,w*k,h*k);A[y:y+h,x:x+w]=cv2.resize(m,(w,h),interpolation=3);reg(n,x,y,w,h)
    def arch(m,w,h):                                                        # iron bars under a curved top rail
        f=lambda u:h*(.20-.17*math.sin(math.pi*u));t=[(int(w*i/40),int(f(i/40))) for i in range(41)]
        for i in range(24):u=(i+.5)/24;cv2.line(m,(int(u*w),int(f(u))),(int(u*w),h),255,15)
        for g in(0,int(h*.13)):cv2.polylines(m,[np.array([(a,b+g) for a,b in t],np.int32)],False,255,24)
        cv2.line(m,(0,int(h*.90)),(w,int(h*.90)),255,24)
    def arcs(m,w,h):                                                        # crossing arcs, curved top
        f=lambda u:h*(.05+.17*math.sin(math.pi*u))
        for i in range(-4,14):
            for s_ in(1,-1):q=[(int(w*(i/9+s_*.36*(1-math.cos(j/16*math.pi/2)))),int(h-h*1.02*math.sin(j/16*math.pi/2))) for j in range(17)];cv2.polylines(m,[np.array(q,np.int32)],False,255,22)
        t=np.array([(int(w*i/40),int(f(i/40))) for i in range(41)]);cv2.fillPoly(m,[np.vstack([t,[(w,0),(0,0)]]).astype(np.int32)],0);cv2.polylines(m,[t.astype(np.int32)],False,255,30);cv2.line(m,(0,h-16),(w,h-16),255,30)
    def hslat(m,w,h):[cv2.rectangle(m,(0,int(h*(i+.18)/9)),(w,int(h*(i+.80)/9)),255,-1) for i in range(9)]
    def wire(m,w,h):                                                        # welded mesh in an angle iron frame
        for i in range(41):cv2.line(m,(int(w*i/40),0),(int(w*i/40),h),255,8)
        for i in range(17):cv2.line(m,(0,int(h*i/16)),(w,int(h*i/16)),255,8)
        cv2.rectangle(m,(0,0),(w-1,h-1),255,44)
    pat('arch',1040,500,arch);pat('arcs',1544,500,arcs);pat('hslat',1040,715,hslat);pat('wire',1544,715,wire)
    planks('boards',8,1050,1000,520,9,.05,(122,88,58),0,(.12,.80),3);planks('white',1040,930,1000,400,20,.40,(226,226,220),.09,seed=5)
    # slats, horizontal
    x,y,w,h=8,1580,1000,440;fill(x,y,w,h,(112,78,48));r=np.random.default_rng(4);A[y:y+h,x:x+w]=0
    for i in range(14):a=y+int(i*h/14);b=a+int(h/14*.86);g=cv2.GaussianBlur(r.normal(0,1,(b-a,w)).astype(np.float32),(0,0),sigmaX=25,sigmaY=1);g/=g.std()+1e-6;C[a:b,x:x+w]=np.clip(np.array((48,78,112),np.float32)*r.uniform(.8,1.15)*(1+.08*g[...,None]),0,255);C[b-2:b,x:x+w]=(26,42,62);A[a:b,x:x+w]=255
    reg('slats',x,y,w,h)
    # hunter's fence: crossing half rounds
    x,y,w,h=1040,1340,1000,330;fill(x,y,w,h,(116,82,54));m=np.zeros((h*2,w*2),np.uint8);col=C[y:y+h,x:x+w].copy();cc=cv2.resize(col,(w*2,h*2))
    for s in(1,-1):
        for i in range(-6,26):p=int(i*.09*2*w);d=int(h*2*.95)*s;a=(p,h*2-1);b=(p+d,6);cv2.line(m,a,b,255,34);cv2.line(cc,a,b,(58,88,124) if s>0 else (46,72,104),34);cv2.line(cc,a,b,(74,108,146) if s>0 else (60,92,128),12)
    for q in(.22,.80):cv2.line(m,(0,int(h*2*q)),(w*2,int(h*2*q)),255,30);cv2.line(cc,(0,int(h*2*q)),(w*2,int(h*2*q)),(40,62,90),30) if 0 else None
    A[y:y+h,x:x+w]=cv2.resize(m,(w,h),interpolation=3);C[y:y+h,x:x+w]=cv2.resize(cc,(w,h),interpolation=3);reg('jaeger',x,y,w,h)
    # wrought iron panel with small rings (Bahnstrasse 12) and a plain bar railing
    x,y,w,h=1040,1690,560,330;fill(x,y,w,h,(66,60,56));m=np.zeros((h*3,w*3),np.uint8);H,Wd=h*3,w*3
    for q in(12,H-14):cv2.line(m,(0,q),(Wd,q),255,20)
    for q in(6,Wd-8):cv2.line(m,(q,0),(q,H),255,18)
    for i in range(7):
        a=int((i+.5)*Wd/7);cv2.line(m,(a,0),(a,H),255,9);[cv2.line(m,(a,int(H*.62)),(a+s*int(Wd/14),0),255,8) for s in(1,-1)];[cv2.line(m,(a,int(H*.62)),(a+s*int(Wd/14),H),255,8) for s in(1,-1)];cv2.circle(m,(a,int(H*.62)),44,0,-1);cv2.circle(m,(a,int(H*.62)),40,255,16)
    A[y:y+h,x:x+w]=cv2.resize(m,(w,h),interpolation=3);reg('iron',x,y,w,h)
    x,y,w,h=1620,1690,420,330;fill(x,y,w,h,(150,154,156));m=np.zeros((h*2,w*2),np.uint8);[cv2.line(m,(0,q),(w*2,q),255,14) for q in(8,h*2-40)];[cv2.line(m,(int(i*w*2/9),0),(int(i*w*2/9),h*2-40),255,8) for i in range(10)];A[y:y+h,x:x+w]=cv2.resize(m,(w,h),interpolation=3);reg('rail',x,y,w,h)
    return np.dstack([C[...,::-1],A])
if __name__=='__main__':
    a=windows();b=fences();cv2.imwrite('/home/claude/v11/tex/x0.png',cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA));cv2.imwrite('/home/claude/v11/tex/x6.png',cv2.cvtColor(b,cv2.COLOR_RGBA2BGRA));import json;json.dump(FN,open('/home/claude/v11/data/fence_uv.json','w'))
    g=lambda q:(q[...,:3].astype(np.float32)*(q[...,3:]/255.)+np.array((150,190,220))*(1-q[...,3:]/255.)*.6+q[...,:3]*(1-q[...,3:]/255.)*.4).astype(np.uint8)
    cv2.imwrite('/tmp/wa.jpg',np.hstack([cv2.resize(g(a)[:1792],(1000,875),interpolation=3),cv2.resize(g(b),(875,875),interpolation=3)])[...,::-1],[1,88])
