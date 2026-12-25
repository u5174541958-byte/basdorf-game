"""turns the quads and boxes of the 0.9 photo models into world objects that stand on the measured terrain"""
from pack import *
import os
from legacy import SR,RW,ST
from houses import wallpoly,face,opening,sill,BASE
import streets as SV
IMG={};
def atl(n):
    if n not in IMG:
        a=cv2.imread(f'/home/claude/v08/out/res/Surface{n}.png',-1);IMG[n]=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA if a.shape[2]==4 else cv2.COLOR_BGR2RGBA)
    return IMG[n]
def atlas_layers():
    """x1 signs, x2 33, x3 34, x4 35 + 36, x5 37 (lower half: new signs)"""
    p=lambda a,b=None:np.vstack([a,b if b is not None else np.zeros_like(a)]);o=[atl(31),p(atl(33)),p(atl(34)),p(atl(35),atl(36)),p(atl(37),newsigns())];return o
SGN={}
def newsigns():
    """plain lettering for the shops on the new pictures, no logo artwork"""
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGBA',(2048,1024),(0,0,0,0));d=ImageDraw.Draw(im);F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';S='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
    def reg(k,x,y,w,h):SGN[k]=((x+1)/2048,(1024+y+1)/2048,(x+w-1)/2048,(1024+y+h-1)/2048)
    def txt(k,x,y,w,h,s,fg,bg=None,f=F,sp=0):
        if bg:d.rectangle((x,y,x+w,y+h),fill=bg)
        z=h
        while True:
            ft=ImageFont.truetype(f,z);b=d.textbbox((0,0),s,font=ft)
            if b[2]-b[0]+sp*len(s)<=w*.96 and b[3]-b[1]<=h*.86:break
            z-=2
        tw=b[2]-b[0]+sp*(len(s)-1);cx=x+(w-tw)/2-b[0];cy=y+(h-(b[3]-b[1]))/2-b[1]
        for c in s:d.text((cx,cy),c,font=ft,fill=fg);cx+=d.textlength(c,font=ft)+sp
        reg(k,x,y,w,h)
    txt('asia',8,8,700,96,'ASIABISTRO',(38,96,52,255),sp=14);r=random.Random(4)
    for i,(k,s) in enumerate((('blumen','BLUMEN'),('pflanzen','PFLANZEN'),('markt','MARKT'))):
        x=8+i*420;txt(k,x,120,400,120,s,(52,112,72,255),(238,238,232,255))
        for j in range(26):a,b=x+r.uniform(8,392),120+r.choice([r.uniform(4,24),r.uniform(96,116)]);q=r.uniform(4,9);d.ellipse((a-q,b-q,a+q,b+q),fill=r.choice([(224,120,150,255),(240,196,80,255),(120,168,220,255),(96,150,84,255),(206,90,120,255)]))
    d.ellipse((1290,20,1690,230),fill=(206,212,208,255));d.ellipse((1300,28,1680,222),outline=(96,130,104,255),width=5);ft=ImageFont.truetype(S,72);d.text((1490,140),'BLUMEN',font=ft,fill=(52,104,66,255),anchor='mm');d.text((1490,84),'Schlestein',font=ImageFont.truetype(S,34),fill=(96,120,100,255),anchor='mm');reg('oval',1290,20,400,210)
    for i,(k,s,fg,bg) in enumerate((('p','P',(255,255,255,255),(24,82,164,255)),('no1','1',(30,30,30,255),(236,236,230,255)),('no2','2',(30,30,30,255),(236,236,230,255)),('no11','11',(30,30,30,255),(236,236,230,255)),('no12','12',(30,30,30,255),(236,236,230,255)))):txt(k,8+i*140,260,128,128,s,fg,bg)
    # pedestrian and no stopping signs, simple drawings
    d.ellipse((760,260,888,388),fill=(196,30,36,255));d.ellipse((774,274,874,374),fill=(24,82,164,255));d.line((790,290,858,358),fill=(196,30,36,255),width=14);reg('nostop',760,260,128,128)
    d.ellipse((900,260,1028,388),fill=(24,82,164,255));d.ellipse((954,280,974,300),fill=(255,255,255,255));d.polygon([(950,304),(978,304),(974,338),(954,338)],fill=(255,255,255,255));d.line((960,338,948,370),fill=(255,255,255,255),width=9);d.line((968,338,982,370),fill=(255,255,255,255),width=9);reg('ped',900,260,128,128)
    txt('imbiss',8,420,500,90,'IMBISS',(170,34,30,255),(240,236,224,255));txt('laden',520,420,500,90,'ZU VERMIETEN',(40,60,90,255),(236,236,232,255))
    for i in range(5):     # flower trolleys: rows of blossoms
        x=8+i*300;d.rectangle((x,540,x+290,900),fill=(30,40,26,255));
        for row in range(4):
            y=540+row*90;d.rectangle((x,y+78,x+290,y+90),fill=(120,126,128,255));cl=r.sample([(226,60,60),(246,200,60),(150,80,180),(250,250,244),(240,130,170),(240,140,50),(90,100,200)],3)
            for j in range(210):a,b=x+r.uniform(3,287),y+r.uniform(18,74);q=r.uniform(3,7);d.ellipse((a-q,b-q*.8,a+q,b+q*.8),fill=(*[int(v*r.uniform(.7,1)) for v in (r.choice(cl) if r.random()<.5 else (60,104,44))],255))
        reg(f'trolley{i}',x,540,290,360)
    # Netto: plain bold letters in the shop's colours, own posters
    ft=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',236) if os.path.exists('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') else ImageFont.truetype(F,212)
    d.text((1540,372),'NETTO',font=ft,fill=(22,22,24,255),anchor='mm',stroke_width=11,stroke_fill=(246,200,24,255));d.text((1540,372),'NETTO',font=ft,fill=(22,22,24,255),anchor='mm',stroke_width=3,stroke_fill=(22,22,24,255));reg('netto_roof',1044,262,992,224)
    d.rectangle((8,906,568,1018),fill=(246,184,18,255));d.text((288,964),'NETTO',font=ft.font_variant(size=112),fill=(24,24,26,255),anchor='mm',stroke_width=2,stroke_fill=(24,24,26,255));reg('netto_band',8,906,560,112)
    q=[(1712+112+a*112/.9239,8+112+b*112/.9239) for a,b in((math.cos(math.radians(22.5+45*k)),math.sin(math.radians(22.5+45*k))) for k in range(8))];d.rectangle((1708,4,1940,236),fill=(244,244,240,255));d.polygon([(1824+(a-1824)*.93,120+(b-120)*.93) for a,b in q],fill=(192,24,32,255));d.text((1824,120),'STOP',font=ImageFont.truetype(F,74),fill=(248,248,244,255),anchor='mm');reg('stop',1712,8,224,224)
    d.rectangle((1952,8,2040,236),fill=(52,60,72,255));d.rectangle((1952,8,2040,34),fill=(28,84,150,255));d.text((1996,21),'Fahrkarten',font=ImageFont.truetype(F,13),fill=(250,250,250,255),anchor='mm');d.rectangle((1964,48,2028,98),fill=(150,196,214,255));d.rectangle((1964,108,1992,136),fill=(196,200,204,255));d.rectangle((2002,108,2028,122),fill=(20,22,26,255));d.rectangle((1968,186,2024,208),fill=(18,20,22,255));reg('ticket',1952,8,88,228)
    txt('thomas',950,908,548,104,'Thomas Philipps',(196,40,44,255),(242,240,235,255),f='/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf')
    txt('eingang',580,908,360,60,'EINGANG',(24,24,26,255),(246,184,18,255));r=random.Random(9)
    for i,(bg,cs,t) in enumerate((((86,66,48),[(196,146,88),(172,118,66),(222,188,140),(238,226,204)],'FRISCHES BROT'),((66,84,52),[(214,52,44),(240,176,48),(120,170,60),(236,120,40)],'OBST & GEMÜSE'))):
        x=1510+i*265;d.rectangle((x,530,x+258,1012),fill=(*bg,255))
        for j in range(70):a,b=x+r.uniform(24,234),r.uniform(664,986);q=r.uniform(16,34);c=r.choice(cs);d.ellipse((a-q,b-q*.82,a+q,b+q*.82),fill=(*[int(v*.72) for v in c],255));d.ellipse((a-q*.9,b-q*.8,a+q*.72,b+q*.55),fill=(*c,255));d.ellipse((a-q*.5,b-q*.55,a-q*.05,b-q*.2),fill=(*[min(255,int(v*1.18+18)) for v in c],255))
        d.rectangle((x,530,x+258,636),fill=(*bg,255));f2=ImageFont.truetype(F,26);d.text((x+129,583),t,font=f2,fill=(250,240,214,255),anchor='mm');reg(f'poster{i+1}',x,530,258,482)
    return np.array(im)
MAP={'Surface31':(33,0,1),'Surface33':(34,0,.5),'Surface34':(35,0,.5),'Surface35':(36,0,.5),'Surface36':(36,.5,.5),'Surface37':(37,0,.5)}
def col(c):return ((c>>16)&255,(c>>8)&255,c&255) if isinstance(c,(int,np.integer)) else c
def split(P,uv,step):
    """splits a quad so that it can follow the terrain"""
    P=np.asarray(P,float);uv=np.asarray(uv,float);a=max(1,math.ceil(max(np.linalg.norm(P[1]-P[0]),np.linalg.norm(P[2]-P[3]))/step));b=max(1,math.ceil(max(np.linalg.norm(P[3]-P[0]),np.linalg.norm(P[2]-P[1]))/step));f=lambda Q,u,v:(Q[0]*(1-u)+Q[1]*u)*(1-v)+(Q[3]*(1-u)+Q[2]*u)*v
    for i in range(a):
        for j in range(b):t=[(i/a,j/b),((i+1)/a,j/b),((i+1)/a,(j+1)/b),(i/a,(j+1)/b)];yield [f(P,*q) for q in t],[f(uv,*q) for q in t]
class Base:
    """height of the ground below an element: common floor for buildings, local terrain elsewhere"""
    def __init__(s,rings=(),y=None,reach=1.6):s.r=[np.asarray(r,np.float32) for r in rings];s.y=y;s.reach=reach
    def __call__(s,x,z):
        if s.y is not None and any(cv2.pointPolygonTest(r,(float(x),float(z)),True)>-s.reach for r in s.r):return s.y
        return ground(x,z)
def take(W,Q,BX,base,drop=lambda st,P:False,cls=0):
    for st,P,n,uv,c in Q:
        P=np.asarray(P,float);n=np.asarray(n,float)
        if st=='MESH':fence_panel(W,P,n,uv,base(P[0],P[2]));continue
        m=P.mean(0)
        if drop(st,P):continue
        n=nrm(n);
        if st in MAP:mt,o,s=MAP[st];U=np.asarray(uv,float).copy();U[:,1]=o+(1-U[:,1])*s;im=atl(int(st[7:]));h,w=im.shape[:2];q=np.asarray(uv,float);x0,x1=sorted((q[:,0].min()*w,q[:,0].max()*w));y0,y1=sorted(((1-q[:,1].max())*h,(1-q[:,1].min())*h));a=im[int(y0):max(int(y0)+1,int(y1)),int(x0):max(int(x0)+1,int(x1)),3];cut=(a<200).mean()>.02 if a.size else False
        elif st in('Glass',):mt,U,cut=GLASS,np.zeros((4,2)),False
        elif st=='Paint':mt,U,cut=PAINT if 0 else SEMI,np.zeros((4,2)),False
        else:mt,U,cut=MATT,np.zeros((4,2)),False
        fl=abs(n[1])>.95 and P[:,1].max()<.12
        if fl:
            for V,u in split(P,U,2.4):
                V=[np.array((p[0],ground(p[0],p[2])+.006+p[1]*.25,p[2])) for p in V];k=outward(V,Y);u=u if np.allclose(k[0],V[0]) else u[::-1];W.poly(k,u,col(c),mt,2,Y)
            continue
        y=base(m[0],m[2]);V=[p+Y*y for p in P];k=outward(V,n);u=list(U) if np.allclose(k[0],V[0]) else list(U)[::-1]
        if np.linalg.norm(k[2]-k[3])<1e-4 or np.linalg.norm(k[3]-k[0])<1e-4:k,u=k[:3],u[:3]
        elif np.linalg.norm(k[1]-k[0])<1e-4:k,u=[k[0],k[2],k[3]],[u[0],u[2],u[3]]
        W.poly(k,u,col(c),mt,3 if cut else cls,n)
    for p,a,w,c in BX:
        y=base(p[0],p[2]);v=min(w)*max(w);big=max(w)>1.2 and sorted(w)[1]>.12;W.box((p[0],p[1]+y,p[2]),a,w,col(c),GALV if c in(0x9aa0a2,0x8d9294,0x9a9fa1,0x9aa0a4) else MATT,0 if big or p[1]-w[1]/2<.05 and w[1]>.7 else 1)
FU=json.load(open(DATA+'fence_uv.json'))
def fence_panel(W,m,ax,up,y,kind='matA'):
    u0,v0,u1,v1=FU[kind];m=np.array((m[0],m[1]+y,m[2]));P=[m-ax-up,m+ax-up,m+ax+up,m-ax+up];n=nrm(np.cross(ax,Y));L=2*np.linalg.norm(ax);k=min(1.,L/2.5);W.poly(P,[(u0,v1),(u0+(u1-u0)*k,v1),(u0+(u1-u0)*k,v0),(u0,v0)],(255,255,255),FENCE,3,n)
def fence_run(W,a,b,kind,h,step=2.5,post=(52,60,58),y=None,wall=True,base=None):
    """fence from a to b (xz) with posts; every panel follows the ground"""
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a)
    if L<.3:return
    n=max(1,round(L/step));r=(b-a)/L;u0,v0,u1,v1=FU[kind];N=np.array((r[1],0,-r[0]))
    for i in range(n):
        p,q=a+r*L*i/n,a+r*L*(i+1)/n;y0,y1=ground(*p)+.03,ground(*q)+.03;P=[(p[0],y0,p[1]),(q[0],y1,q[1]),(q[0],y1+h,q[1]),(p[0],y0+h,p[1])];W.poly(P,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],(255,255,255),FENCE,3,N);W.box((p[0],y0+h*.5,p[1]),math.atan2(-r[1],r[0]),(.055,h+.12,.055),post,SEMI,1)
        if wall:W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(min(y0,y1)-.4),float(max(y0,y1)+h)))
        if base:W.box(((p[0]+q[0])/2,(y0+y1)/2+.02,(p[1]+q[1])/2),math.atan2(-r[1],r[0]),(L/n,.30,.14),base,CONC,0)
    W.box((b[0],ground(*b)+h*.5,b[1]),math.atan2(-r[1],r[0]),(.055,h+.12,.055),post,SEMI,1)
    W.st['fence m '+kind]+=L
def colliders(W,WALL,POLE,base=None):
    for h,p in WALL:
        p=np.asarray(p,float);y=[ground(*q) for q in p] if base is None else [base(*q) for q in p];W.wall(p,min(y)-.4,max(y)+h)
    for x,z,r in POLE:y=ground(x,z);W.cyl(x,z,r,y-.4,y+2.6)
