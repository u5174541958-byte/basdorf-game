"""Fontanestrasse rows after the walk video IMG_1264 of 25.12.2026: yard sides, wing on Waldheimstrasse in three stepped parts, gables of the two end houses.
Volumes: surface model 2026 (0.2 m). Openings measured in the video. Street fronts that the user's pictures show stay as they were."""
import inspect,math,numpy as np
import site_town as ST
from site_town import Fr,G1,G2,el,letters,board,balcony,dormer,velux,velrow,gable,shell,bx,ang,WHITE,CREAM,RED,Y
DK=0x2f2925;W_=lambda u,v:WHITE;R_=lambda u,v:RED
def face(F,u,v,y,n):N=F.D(*n);N/=np.linalg.norm(N);return F.P(u,v,y),N,np.cross(Y,-N)
def paint(F,u,v,y,w,h,col,n=(0,1),off=.07):c,N,R=face(F,u,v,y,n);c=c+N*off;ST.add('Paint',[c-R*w/2-Y*h/2,c+R*w/2-Y*h/2,c+R*w/2+Y*h/2,c-R*w/2+Y*h/2],N,[(0,0)]*4,col)
def entry(F,u,v,n,lamp=-1,key='doorD',w=1.02,h=2.08):
    """house door with the bent canopy, round lamp and bell board"""
    el(F,u,v,h/2+.06,w,h,key,n);c,N,R=face(F,u,v,2.52,n);a=ang(N);bx(c+N*.50+Y*.07,a,1.35,.05,1.0,0x3a332e)
    for s in(-1,1):bx(c+N*.50+R*s*.82,a,.36,.05,1.0,0x3a332e);bx(c+N*.06+R*s*.80-Y*.16,a,.05,.34,.10,DK)
    bx(c+N*1.0+Y*.02,a,1.98,.10,.05,DK);c,N,R=face(F,u,v,2.28,n);bx(c+R*lamp*.92+N*.07,a,.24,.24,.12,0xfff2d2);bx(c+R*lamp*.92+N*.04-Y*.78,a,.26,.42,.06,0x9d8b6e);bx(F.P(u,v,.05)+N*.45,a,1.5,.10,.9,0xa9a69c)
def ac(F,u,v,y,n,two=False):
    c,N,R=face(F,u,v,y,n);a=ang(N);h=1.42 if two else .74;bx(c+N*.30,a,.95,h,.34,0xd6d8d4);bx(c+N*.12-Y*(h/2+.03),a,.80,.05,.40,0x9aa0a2)
    for q in((-.34,.34) if two else (0,)):paint(F,u,v,y+q,.52,.52,0x3b4144,n,.485)
def well(F,u,v,n,w=1.35):
    """slanting glass cover with a white frame over a cellar window"""
    c,N,R=face(F,u,v,0,n)
    for k,(q,o,col,st) in enumerate(((w/2,.0,0xe9ebe8,'Paint'),(w/2-.07,.014,0xaab4b8,'Glass'))):
        e=0. if k==0 else .06;lo,hi=c+N*(.62-e)+Y*(.05+e*.9),c+N*(.05+e)+Y*(.60-e*.9);m=np.cross(R,hi-lo);m/=np.linalg.norm(m);m=m if m@N>0 else -m;ST.add(st,[lo-R*q+m*o,lo+R*q+m*o,hi+R*q+m*o,hi-R*q+m*o],m,[(0,0)]*4,col)
def side(F,at,n,win,floors=(1.6,4.93),door=None,up=None,acs=(),wells=(),lamp=-1,w=.87,h=1.33):
    """yard side: window stations on the ground floor and above, door, air conditioners, cellar covers"""
    for q in win:el(F,*at(q),floors[0],w,h,'winS',n,True)
    for y in floors[1:]:
        for q in(up or win):el(F,*at(q),y,w,h,'winS',n,True)
    if door is not None:entry(F,*at(door),n,lamp)
    for q in acs:ac(F,*at(q[0]),q[1],n,len(q)>2)
    for q in wells:well(F,*at(q),n)
A_W,A_U,A_D=(4.93,6.56,8.57,10.16),(3.03,6.6,8.6,10.22),3.0      # the system module, seen from the yard; mirrored in every second one
mir=lambda L,q:tuple(L-v for v in q)
def module(F,a,b,r,v0,v1,e,yr,col):shell(F,[[(a,v0,e),(a,v1,e),(r,v1,yr),(r,v0,yr)],[(b,v1,e),(b,v0,e),(r,v0,yr),(r,v1,yr)]],col)
def rail(F,u,v,y,w,dp,n,col=0x4a3a30,slab=0xcfcac0,frame=0x54483e):
    c,N,R=face(F,u,v,y,n);a=ang(N);bx(c+N*dp/2,a,w,.15,dp,slab);bx(c+N*(dp-.03)+Y*.55,a,w-.08,.66,.03,col);bx(c+N*dp+Y*1.0,a,w+.04,.05,.06,frame)
    for s in(1,-1):bx(c+R*s*(w/2-.02)+N*dp/2+Y*.55,a,.03,.66,dp-.08,col);bx(c+R*s*w/2+N*dp/2+Y*1.0,a,.05,.05,dp,frame);bx(c+R*s*w/2+N*dp+Y*.52,a,.05,1.05,.05,frame)
def wing(F):
    """three parts on Waldheimstrasse, every one 12.4 m deep, each stepped by 1.5 m to the street"""
    for k,(v0,v1,a,b,r,col) in enumerate(((-10.8,-19.55,-3.0,9.4,3.2,R_),(-19.55,-28.5,-4.5,7.95,1.72,W_),(-28.5,-37.8,-6.0,6.4,.2,W_))):
        e,yr=7.25,13.1;module(F,a,b,r,v0,v1,e,yr,col);fr=lambda s,a=a,v0=v0:(a,v0-s);n=(-1,0);L=v0-v1;sl=(yr-e)/(r-a)
        for s,w,key in((2.2,1.82,'win'),(4.8,.82,'winS')):el(F,*fr(s),4.95,w,1.42,key,n,True)
        el(F,*fr(2.25),1.32,1.85,2.32,'win3',n)
        if k==2:el(F,*fr(7.45),4.95,1.86,1.42,'win',n,True);el(F,*fr(4.9),1.24,.9,2.36,'doorB',n);el(F,*fr(7.55),1.32,1.86,2.32,'win3',n)
        else:el(F,*fr(7.1),4.15,.92,2.1,'winS',n);el(F,*fr(4.85),1.55,.82,1.9,'winS',n);el(F,*fr(7.15),1.24,.95,2.3,'doorG',n);rail(F,*fr(7.3 if k else 6.7),3.0,2.95 if k else 3.8,1.4,n)
        for s,p in((2.2,True),(4.8,False),(7.4,True)) if k==2 else ((2.3,True),(6.2,False)):velux(F,a+(r-a)*.28,v0-s,e+(yr-e)*.28,sl,n,p);velux(F,a+(r-a)*.68,v0-s,e+(yr-e)*.68,sl,n,False)
        yd=lambda s,b=b,v1=v1:(b,v1+s);n=(1,0);sl=(yr-e)/(b-r)
        if k==0:side(F,yd,n,(1.0,4.35,6.2))
        else:side(F,yd,n,(2.5,),door=6.1,up=(2.7,6.05),acs=((2.2,3.3),) if k==1 else (),wells=(3.1,),lamp=-1)
        for s in(2.2,4.7,7.0):velux(F,b+(r-b)*.30,v1+s,e+(yr-e)*.30,sl,n,False)
    # gable towards Fontanestrasse: balconies on three levels in its northern half, one window on the ground floor
    n=(0,-1);v=-37.8;el(F,.85,v,1.55,.95,1.3,'winS',n,True)
    for y,col in((3.05,0x4d3b31),(6.15,0x4d3b31),(9.2,0x8c8f90)):el(F,.2,v,y+1.12,.95,2.06,'winS',n);el(F,2.0,v,y+1.12,1.5,2.06,'win',n);rail(F,1.1,v,y,4.1,1.35,n,col)
    bx(F.P(1.85,v,3.6)+F.D(*n)*.07,ang(F.D(*n)),.10,7.2,.10,0xa4a9ab)
def yards_south(F):
    n=(0,-1);t=lambda u0,v:(lambda s:(u0+s,v))
    side(F,t(10.8,-9.4),n,A_W,door=A_D,up=A_U,acs=((10.85,3.15),),wells=(4.95,6.6,8.6))
    side(F,t(28.6,-9.4),n,mir(12.,(10.16,6.56,4.93)),door=9.0,up=mir(12.,(A_U)),acs=((3.5,3.85,2),),wells=(1.7,5.3,7.0),lamp=1);el(F,31.75,-9.4,1.12,.95,2.1,'doorG',n)
    c,N,R=face(F,39.15,-9.4,1.5,n);bx(c+N*.06,ang(N),.52,1.05,.09,0x70767a)
    # link with the balcony: doors above, dark house door and window below
    v=-7.9;el(F,24.0,v,4.95,.9,1.35,'winS',n,True);[el(F,q,v,4.55,.95,2.05,'winS',n) for q in(25.4,27.2)];rail(F,25.7,v,3.42,5.5,1.42,n);entry(F,25.3,v,n,1);el(F,27.3,v,1.6,.9,1.3,'winS',n,True)
    # back of the savings bank: gable
    side(F,t(40.7,-7.9),n,(4.5,),floors=(1.3,4.4),up=(4.5,6.6),acs=((2.85,3.15),),wells=(2.85,5.9),w=.72,h=1.2);c,N,R=face(F,47.0,-7.9,2.6,n);bx(c+N*.07,ang(N),.22,.22,.12,0xfff2d2)
def yards_north(F):
    n=(0,-1);t=lambda u0,v:(lambda s:(u0+s,v))
    side(F,t(10.6,-12.4),n,A_W,door=A_D,up=A_U,acs=((4.3,4.0),),wells=(4.95,6.6,8.6,10.2))
    v=-10.9;entry(F,24.6,v,n,-1,'doorG',1.05,2.1);el(F,27.0,v,1.6,1.05,1.35,'winS',n,True);[el(F,q,v,4.55,.95,2.05,'winS',n) for q in(24.3,26.9)];rail(F,25.7,v,3.42,5.5,1.42,n,0x4a3f3c)
    side(F,t(28.6,-12.4),n,(1.25,2.85,4.95,6.4,8.75,10.45),acs=((3.9,3.3),),wells=(1.3,2.9,5.0,6.5,8.8,10.5))
    side(F,t(40.6,-10.9),n,A_W,floors=(1.6,4.9,7.85),door=A_D,up=A_U,wells=(4.95,8.6,10.2))
    # stair house between the two high parts, salmon, narrow windows
    for y in(4.9,7.9):el(F,53.2,-11.55,y,.5,1.35,'winS',(-1,0),True)
    q=lambda s:(53.9,-12.2-(.0)-s);side(F,q,(-1,0),tuple(v-.5 for v in A_W),floors=(1.45,4.65,7.7),door=2.5,up=tuple(v-.5 for v in A_U))
def patched(f,rep):
    s=inspect.getsource(f)
    for a,b,k in rep:assert s.count(a)==k,(f.__name__,s.count(a),a[:60]);s=s.replace(a,b)
    exec(compile(s,'rows11:'+f.__name__,'exec'),ST.__dict__)
def install():
    g=ST.__dict__;g.update(rail11=rail,wing11=wing,yards_s11=yards_south,yards_n11=yards_north,paint11=paint)
    S=inspect.getsource(ST.spark);i=S.index("    for u0,u1,a,b,e0,ur,yr in((-10.8");tail=S[i:]
    patched(ST.spark,[(tail,"    wing11(F);yards_s11(F)\n",1),
        ("[[(47.2,-1.7,10.5),(53,-7.9,e),(53,1.4,e)],[(47.2,-1.7,10.5),(40.7,-1.7,10.5),(40.7,-7.9,e),(53,-7.9,e)],[(47.2,-1.7,10.5),(53,1.4,e),(49.9,4.5,e)],[(47.2,-1.7,10.5),(49.9,4.5,e),(40.7,4.5,e),(40.7,-1.7,10.5)]]",
         "[[(53,1.4,e),(47.2,-2.2,10.3),(47.2,-7.9,10.3),(53,-7.9,e)],[(47.2,-2.2,10.3),(53,1.4,e),(49.9,4.5,e)],[(47.2,-2.2,10.3),(49.9,4.5,e),(40.7,4.5,e),(40.7,-2.2,10.3)],[(47.2,-2.2,10.3),(43.6,-5.25,7.25),(43.6,-7.9,7.25),(47.2,-7.9,10.3)],[(43.6,-5.25,7.25),(40.7,-6.1,6.4),(40.7,-7.9,6.4),(43.6,-7.9,7.25)],[(40.7,-2.2,10.3),(40.7,-6.1,6.4),(43.6,-5.25,7.25),(47.2,-2.2,10.3)]]",1),
        ("dormer(F,51.85,-3.4,e+1.25,1.3,1.5,(1,0),0x6e2f2c)","[dormer(F,51.85,q,e+1.25,1.3,1.5,(1,0),0x40322a) for q in(-2.7,-5.9)]",1),
        (";backwin(F,41,52.6,-7.9,(1.7,))","",1),(";backwin(F,28.6,40.7,-9.4,(1.7,4.9))","",1),("backwin(F,22.8,28.6,-7.9,(1.7,4.9));balcony(F,25.7,-7.9,3.95,4.2,1.3,(0,-1),False);","",1),(";backwin(F,10.7,22.8,-9.4,(1.7,4.9))","",1),
        # front of the hearing aid shop and of the corner: orange bands, bays, balcony over the northern bay
        ("el(F,12.9,3.0,1.7,2.4,2.2,'shop');","el(F,12.9,3.0,1.55,2.4,2.4,'win3');",1),("el(F,20.5,3.0,1.7,2.4,2.2,'shop');balcony(F,20.5,3.0,3.95,3.7);board(F,13.2,3.0,3.2,3.3,.50,'hoer');","el(F,20.5,3.0,1.55,2.4,2.4,'win3');[paint11(F,q,3.0,.60,2.3,.30,0xd8512c) for q in(12.9,20.5)];[paint11(F,q,3.0,3.25,.95,.80,0xd8512c) for q in(12.9,20.5)];bx(F.P(16.7,3.5,2.62),ang(F.D(0,1)),2.0,.08,1.0,0x3a332e);",1),
        ("    for u in(3.9,8.4):el(F,u,1.6,1.7,2.4,2.2,'shop')\n","    for u in(3.9,8.4):bx(F.P(u,1.9,1.45),ang(F.D(0,1)),2.9,2.2,.62,0x3a2a24);el(F,u,2.21,1.50,2.7,2.0,'win3',rec=False);paint11(F,u,2.21,.68,2.66,.34,0xd8512c)\n    balcony(F,8.4,1.6,3.95,3.7,1.3,plants=False);bx(F.P(6.2,1.64,2.98),ang(F.D(0,1)),9.0,.20,.08,0xd8512c)\n",1)])
    # station: the platform is built new (platform11.py); barriers and the hut beside the shelters stand where the videos show them
    S=inspect.getsource(ST.station);i=S.index("    for x0,x1 in((-196.4,-193.4),(-191.6,-187.6)):");j=S.index("    st['station']=1")
    patched(ST.station,[(S[i:j],"",1),
        ("    for u in(17.6,20.6,23.6,26.6):\n        for y in(1.95,5.45):el(F,u,b0,y,1.,1.8,'arch',(0,-1),rec=False,off=.08)\n","    for u in(18.2,22.5,26.8):\n        el(F,u,b0,5.45,1.05,1.7,'winW',(0,-1),True);[bx(F.P(u+q,b0-.06,5.45),ang(F.D(0,-1)),.52,1.75,.05,0xd9d8d0) for q in(-.82,.82)]\n        el(F,u,b0,1.95,1.15,1.9,'winW',(0,-1),True) if u!=22.5 else el(F,u,b0,1.35,1.15,2.5,'doorB',(0,-1))\n    for u,w,h_ in((2.0,.6,.6),(4.6,.95,1.3),(7.4,1.05,1.3),(11.6,1.6,1.3)):el(F,u,-7.6,1.85,w,h_,'winW',(0,-1),True)\n",1),
        ("((-170.2,-332.4,1),(-170.6,-333.6,.8),(-171.2,-336.4,1),(-172.6,-337.2,.9))","()",1),("((-171.4,-335.2),(-169.9,-331.2),(-173.4,-337.5))","()",1),("bench(-168.9,-334.3,math.pi/2)","0",1),("    for u in(2.2,4.6,7.0,9.4):el(F,u,0,1.75,.85,1.5,'shut',rec=False)\n    el(F,12.6,0,1.65,1.1,1.5,'winW');","    ",1),
        ("shelter(-181.2,-176.2,-337.0,-317.2,10,seed=3);shelter(-174.4,-171.2,-330.4,-319.6,5,seed=9)","[bikes(np.array((x,0,zz)),np.array((0,0,-1.)),k,0.,l,s) for x,zz,k,l,s in((-178.75,333.6,23,.08,3),(-176.35,333.6,23,-.08,8),(-171.25,323.9,9,.35,9))]",1),
        ("((-184.6,-340.6,3.4),(-190.2,-336.6,3.4))","((-184.3,-340.0,3.4),(-190.2,-334.9,3.4))",1),("bx((-178.7,1.15,325.),0,1.5,2.2,1.3,BL);bx((-183.6,.9,331.),0,.8,1.8,.6,0x5c7a68)","0",1)])
    patched(ST.fontane,[
        ("el(F,3.9,v,1.72,3.0,2.3,'shop')","el(F,3.9,v,1.72,3.0,2.3,'phwin')",1),("for q in(-3.6,-7.4):el(F,-1.5,q,1.72,2.6,2.2,'shop',(-1,0))","for q in(-3.6,-7.4):el(F,-1.5,q,1.72,2.6,2.2,'phwin',(-1,0))",1),("el(F,38.2,0,1.7,2.4,2.2,'shop')","el(F,38.2,0,1.7,2.4,2.2,'win3')",1),("for u,k in((43.0,'shop'),(50.4,'shop')):","for u,k in((43.0,'win3'),(50.4,'win3')):",1),
        ("el(F,54.8,0,1.7,2.4,2.2,'shop');el(F,59.3,0,1.7,2.4,2.2,'shop')","[rail11(F,54.45,0,q,3.1,1.45,(0,1)) for q in(3.45,6.5)];[rail11(F,65.4,-9.3,q,3.0,1.35,(1,0)) for q in(3.45,6.5)];bx(F.P(64.0,-1.4,2.72),ang(F.D(.707,.707)),2.6,.10,1.1,0x3a332e);el(F,54.8,0,1.6,2.5,2.3,'win3');el(F,59.3,0,1.6,2.5,2.3,'win3')",1),("for q in(-5.4,-9.2):el(F,65.4,q,1.7,2.2,2.0,'shop',(1,0))","for q in(-5.4,-9.2):el(F,65.4,q,1.6,2.4,2.2,'win3',(1,0))",1),
        ("[[(4.9,-4.7,10.6),(-1.5,-10.9,e),(10.6,-10.9,e),(10.6,-4.7,10.6)],[(4.9,-4.7,10.6),(-1.5,-1.6,e),(-1.5,-10.9,e)],[(4.9,-4.7,10.6),(1.6,1.6,e),(-1.5,-1.6,e)],[(4.9,-4.7,10.6),(10.6,-4.7,10.6),(10.6,1.6,e),(1.6,1.6,e)]]",
         "[[(-1.5,-1.6,e),(-1.5,-10.9,e),(4.7,-10.9,10.3),(4.7,-5.0,10.3)],[(4.7,-5.0,10.3),(1.6,1.6,e),(-1.5,-1.6,e)],[(4.7,-5.0,10.3),(10.6,-5.0,10.3),(10.6,1.6,e),(1.6,1.6,e)],[(4.7,-5.0,10.3),(8.4,-8.1,7.2),(8.4,-10.9,7.2),(4.7,-10.9,10.3)],[(8.4,-8.1,7.2),(10.6,-9.2,6.1),(10.6,-10.9,6.1),(8.4,-10.9,7.2)],[(10.6,-5.0,10.3),(10.6,-9.2,6.1),(8.4,-8.1,7.2),(4.7,-5.0,10.3)]]",1),
        ("dormer(F,-.35,-5.6,e+1.25,1.3,1.5,(-1,0),0x6e2f2c)","[dormer(F,-.35,q,e+1.25,1.3,1.5,(-1,0),0x40322a) for q in(-4.6,-8.0)]",1),
        ("    backwin(F,1,10.4,-10.9,(1.7,))\n","    yards_n11(F)\n",1),(";backwin(F,10.6,22.8,-12.4,(1.7,4.9))","",1),("backwin(F,22.8,28.6,-10.9,(1.7,4.9));balcony(F,25.7,-10.9,3.95,4.2,1.3,(0,-1),False)","0",1),(";backwin(F,28.6,40.6,-12.4,(1.7,4.9))","",1),(";backwin(F,40.6,52.8,-10.9,(1.7,4.8,7.8))","",1),
        ("el(F,53.9,q,y,1.3,1.4,'win',(-1,0),True);el(F,66.4,","el(F,66.4,",1),
        ("    for q in(-15,-18.5):velux(F,56.4,q,12.5,1.0,(-1,0),True)","    for q in(-15,-18.5):velux(F,56.4,q,12.5,1.0,(-1,0),True)\n    shell(F,[[(53.2,-12.17,10.3),(53.2,-10.93,10.3),(59.6,-10.93,16.2),(59.6,-12.17,16.2)],[(65.6,-10.93,10.4),(65.6,-12.17,10.4),(59.6,-12.17,16.2),(59.6,-10.93,16.2)]],lambda u,v:RED)",1)])
