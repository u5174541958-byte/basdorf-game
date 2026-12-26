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
    p=lambda a,b=None:np.vstack([a,b if b is not None else np.zeros_like(a)]);o=[greenplates(atl(31)),p(atl(33)),p(atl(34)),p(atl(35),atl(36)),p(stationbrick(atl(37)),newsigns())];return o
def greenplates(a):
    """street name plates of Basdorf are green with white letters and a white line (IMG_1256 0:21, IMG_1259 2:13), not blue"""
    from streets import SG
    a=a.copy()
    for k,(x,y,w,h) in SG.items():
        if k.startswith('n:'):q=a[y:y+h,x:x+w,:3].astype(np.float32);t=np.clip((q[...,:1]-30.)/195.,0,1);a[y:y+h,x:x+w,:3]=np.clip(np.array((8,100,54),np.float32)*(1-t)+np.array((236,242,238),np.float32)*t,0,255).astype(np.uint8)
    return a
def stationbrick(a):
    """the brick of the station is a pale beige (walk video 12.2026), the first picture was too yellow"""
    from legacy import ST
    a=a.copy();x,y,w,h=[int(v) for v in ST.UV['ybrick']];q=a[y:y+h,x:x+w,:3].astype(np.float32)*np.array((.72,.75,.93),np.float32);a[y:y+h,x:x+w,:3]=np.clip(q,0,255).astype(np.uint8);return a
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
        x=8+i*420;C0,C1,C2=np.array((74,170,206)),np.array((120,200,204)),np.array((208,226,176))      # sky colours, blossoms in the corners, light green letters (IMG_1255)
        for j in range(120):t=j/119;c=C0+(C1-C0)*min(1,t*1.8) if t<.55 else C1+(C2-C1)*(t-.55)/.45;d.line((x,120+j,x+400,120+j),fill=(*[int(v) for v in c],255))
        for j in range(60):e=r.random();a,b=x+(12+e*84 if j%2 else 388-e*84),238-r.uniform(2,8+34*(1-abs(e-.5)));q=r.uniform(3,8);d.ellipse((a-q,b-q,a+q,b+q),fill=r.choice([(240,206,84,255),(246,226,120,255),(236,150,90,255)]) if j%2 else r.choice([(206,60,92,255),(226,96,120,255),(180,40,84,255)]))
        txt('_t',x+82,168,236,66,s,(48,164,50,255));reg(k,x,120,400,120)
    d.ellipse((1290,20,1690,230),fill=(206,212,208,255));d.ellipse((1300,28,1680,222),outline=(96,130,104,255),width=5);ft=ImageFont.truetype(S,72);d.text((1490,140),'BLUMEN',font=ft,fill=(52,104,66,255),anchor='mm');d.text((1490,84),'Schlestein',font=ImageFont.truetype(S,34),fill=(96,120,100,255),anchor='mm');reg('oval',1290,20,400,210)
    for i,(k,s,fg,bg) in enumerate((('p','P',(255,255,255,255),(24,82,164,255)),('no1','1',(30,30,30,255),(236,236,230,255)),('no2','2',(30,30,30,255),(236,236,230,255)),('no11','11',(30,30,30,255),(236,236,230,255)),('no12','12',(30,30,30,255),(236,236,230,255)))):txt(k,8+i*140,260,128,128,s,fg,bg)
    # pedestrian and no stopping signs, simple drawings
    d.ellipse((760,260,888,388),fill=(196,30,36,255));d.ellipse((774,274,874,374),fill=(24,82,164,255));d.line((790,290,858,358),fill=(196,30,36,255),width=14);reg('nostop',760,260,128,128)
    txt('bib11',210,470,300,62,'Bibliothek',(206,52,60,255),f='/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf' if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf') else F);txt('taxi',80,472,120,44,'TAXI',(248,248,250,255),(24,82,164,255));d.ellipse((900,260,1028,388),fill=(24,82,164,255));d.ellipse((954,280,974,300),fill=(255,255,255,255));d.polygon([(950,304),(978,304),(974,338),(954,338)],fill=(255,255,255,255));d.line((960,338,948,370),fill=(255,255,255,255),width=9);d.line((968,338,982,370),fill=(255,255,255,255),width=9);reg('ped',900,260,128,128)
    d.ellipse((8,470,72,534),fill=(196,30,36,255));d.ellipse((17,479,63,525),fill=(250,250,248,255));d.text((40,502),'30',font=ImageFont.truetype(F,26),fill=(28,28,30,255),anchor='mm');reg('z30',8,470,64,64)
    txt('baudeinbad',8,420,500,46,'BAUDEINBAD',(236,238,238,255),sp=8);txt('hoer11',520,420,500,90,'Hörakustik',(248,246,240,255),(214,84,46,255),f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    for i in range(3):     # flower trolleys: rows of blossoms
        x=8+i*300;d.rectangle((x,540,x+290,808),fill=(30,40,26,255));
        for row in range(4):
            y=540+row*67;d.rectangle((x,y+58,x+290,y+67),fill=(120,126,128,255));cl=r.sample([(226,60,60),(246,200,60),(150,80,180),(250,250,244),(240,130,170),(240,140,50),(90,100,200)],3)
            for j in range(210):a,b=x+r.uniform(3,287),y+r.uniform(13,55);q=r.uniform(3,7);d.ellipse((a-q,b-q*.8,a+q,b+q*.8),fill=(*[int(v*r.uniform(.7,1)) for v in (r.choice(cl) if r.random()<.5 else (60,104,44))],255))
        reg(f'trolley{i}',x,540,290,268)
    # corner at the nursery school (IMG_1259): plain letters on the northern gable, sign with a dog, sign with a T junction
    txt('bbowl',8,814,470,46,'BARNIM BOWLING',(66,70,78,255),sp=5)
    d.rectangle((490,814,560,898),fill=(238,238,234,255));d.rectangle((493,817,557,895),outline=(70,72,76,255),width=1);K_=(26,26,28,255)
    d.polygon([(506,850),(512,846),(518,846),(521,852),(541,852),(545,856),(546,872),(542,872),(540,862),(524,862),(523,872),(519,872),(517,860),(512,854),(506,854)],fill=K_);d.line((543,854,550,846),fill=K_,width=2);reg('dog11',490,814,70,84)
    d.rectangle((566,814,650,886),fill=(238,238,234,255));d.rectangle((598,818,616,882),fill=(150,152,158,255));d.rectangle((590,818,626,826),fill=(150,152,158,255));reg('tee11',566,814,84,72);d.rectangle((660,814,740,894),fill=(24,82,164,255));d.ellipse((664,818,736,890),fill=(206,40,44,255));d.ellipse((673,827,727,881),fill=(24,82,164,255));d.line((680,834,720,874),fill=(206,40,44,255),width=9);d.line((720,834,680,874),fill=(206,40,44,255),width=9);reg('stopx',660,814,80,80)
    # direction boards at the crossing and the board of the senior home (IMG_1265): plain letters
    txt('friedhof11',4,852,200,36,'Friedhof',(244,240,232,255),(98,54,44,255),f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf');txt('sport11',1488,240,232,34,'Sportplatz',(244,240,232,255),(98,54,44,255),f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf');txt('atrium11',1252,232,232,44,'Atriumhaus',(64,70,84,255),f=S)
    # Netto: plain bold letters in the shop's colours, own posters
    ft=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',236) if os.path.exists('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') else ImageFont.truetype(F,212)
    d.text((1540,372),'NETTO',font=ft,fill=(22,22,24,255),anchor='mm',stroke_width=11,stroke_fill=(246,200,24,255));d.text((1540,372),'NETTO',font=ft,fill=(22,22,24,255),anchor='mm',stroke_width=3,stroke_fill=(22,22,24,255));reg('netto_roof',1044,262,992,224)
    d.rectangle((8,906,568,1018),fill=(246,184,18,255));d.text((288,964),'NETTO',font=ft.font_variant(size=112),fill=(24,24,26,255),anchor='mm',stroke_width=2,stroke_fill=(24,24,26,255));reg('netto_band',8,906,560,112)
    q=[(1712+112+a*112/.9239,8+112+b*112/.9239) for a,b in((math.cos(math.radians(22.5+45*k)),math.sin(math.radians(22.5+45*k))) for k in range(8))];d.rectangle((1708,4,1940,236),fill=(244,244,240,255));d.polygon([(1824+(a-1824)*.93,120+(b-120)*.93) for a,b in q],fill=(192,24,32,255));d.text((1824,120),'STOP',font=ImageFont.truetype(F,74),fill=(248,248,244,255),anchor='mm');reg('stop',1712,8,224,224)
    d.rectangle((1952,8,2040,236),fill=(52,60,72,255));d.rectangle((1952,8,2040,34),fill=(28,84,150,255));d.text((1996,21),'Fahrkarten',font=ImageFont.truetype(F,13),fill=(250,250,250,255),anchor='mm');d.rectangle((1964,48,2028,98),fill=(150,196,214,255));d.rectangle((1964,108,1992,136),fill=(196,200,204,255));d.rectangle((2002,108,2028,122),fill=(20,22,26,255));d.rectangle((1968,186,2024,208),fill=(18,20,22,255));reg('ticket',1952,8,88,228)
    txt('thomas',950,908,548,104,'Thomas Philipps',(196,40,44,255),(242,240,235,255),f='/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf')
    # walk video 12.2026: plain lettering, no logo
    txt('barnimer',720,8,560,96,'Barnimer Hof',(44,40,44,255),f='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf');txt('grundschule',1044,488,480,38,'GRUNDSCHULE',(70,64,66,255),sp=6);txt('basdorf',1534,488,330,38,'BASDORF',(62,62,74,255),sp=6);txt('pizzeria',580,972,360,44,'PIZZERIA',(176,40,36,255),(240,238,232,255))
    # shop row on Am Markt (IMG_1257, IMG_1258), plain lettering
    X9=908;txt('kopf',X9,542,596,62,'Kopfschwärmer',(238,238,234,255),(24,24,26,255),f=S);txt('fuss',X9,608,596,84,'Fußböden',(30,28,30,255));txt('beauty',X9,696,596,52,'beauty nails & haircare',(198,58,82,255),(246,238,238,255),f=F.replace('-Bold',''))
    txt('spiel11',X9,752,290,60,'SPIELHALLE',(196,40,48,255),(240,176,58,255));txt('freenet11',X9+300,752,296,60,'freenet',(240,244,248,255),(40,58,96,255));txt('hier11',X9,816,290,42,'Hier am Markt',(250,240,238,255),(206,48,58,255));txt('cafe11',X9+300,816,296,42,'Eiscafé',(44,96,196,255));txt('service11',X9,862,290,38,'Servicebüro',(250,244,240,255),(196,52,48,255));txt('rossini',X9+300,862,290,38,'Rossini',(246,246,240,255),(40,96,66,255),f='/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf')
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
U0=lambda uv:(lambda q:q[:,0].min()>.75 and q[:,1].min()>.5)(np.asarray(uv,float))
def take(W,Q,BX,base,drop=lambda st,P:False,cls=0,plaster=None):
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
        if plaster is not None and st=='Surface36' and U0(uv):mt,U,cut=plaster,np.zeros((len(P),2)),False          # rendered walls: neutral plaster with the seen colour
        y=base(m[0],m[2]);V=[p+Y*y for p in P];k=outward(V,n);u=list(U) if np.allclose(k[0],V[0]) else list(U)[::-1]
        if np.linalg.norm(k[2]-k[3])<1e-4 or np.linalg.norm(k[3]-k[0])<1e-4:k,u=k[:3],u[:3]
        elif np.linalg.norm(k[1]-k[0])<1e-4:k,u=[k[0],k[2],k[3]],[u[0],u[2],u[3]]
        W.poly(k,u,col(c),mt,3 if cut else cls,n)
    for p,a,w,c in BX:
        y=base(p[0],p[2]);v=min(w)*max(w);big=max(w)>1.2 and sorted(w)[1]>.12;W.box((p[0],p[1]+y,p[2]),a,w,col(c),GALV if c in(0x9aa0a2,0x8d9294,0x9a9fa1,0x9aa0a4) else MATT,0 if big or p[1]-w[1]/2<.05 and w[1]>.7 else 1)
FU=json.load(open(DATA+'fence_uv.json'));FU['picket']=FU['white'];TINT=dict(picket=(165,126,90))       # brown pickets: the white ones with a tint
def fence_panel(W,m,ax,up,y,kind='matA'):
    u0,v0,u1,v1=FU[kind];m=np.array((m[0],m[1]+y,m[2]));P=[m-ax-up,m+ax-up,m+ax+up,m-ax+up];n=nrm(np.cross(ax,Y));L=2*np.linalg.norm(ax);k=min(1.,L/2.5);W.poly(P,[(u0,v1),(u0+(u1-u0)*k,v1),(u0+(u1-u0)*k,v0),(u0,v0)],TINT.get(kind,(255,255,255)),FENCE,3,n)
def fence_run(W,a,b,kind,h,step=2.5,post=(52,60,58),y=None,wall=True,base=None):
    """fence from a to b (xz) with posts; every panel follows the ground"""
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a)
    if L<.3:return
    n=max(1,round(L/step));r=(b-a)/L;u0,v0,u1,v1=FU[kind];N=np.array((r[1],0,-r[0]))
    for i in range(n):
        p,q=a+r*L*i/n,a+r*L*(i+1)/n;y0,y1=ground(*p)+.03,ground(*q)+.03;P=[(p[0],y0,p[1]),(q[0],y1,q[1]),(q[0],y1+h,q[1]),(p[0],y0+h,p[1])];W.poly(P,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],TINT.get(kind,(255,255,255)),FENCE,3,N);W.box((p[0],y0+h*.5,p[1]),math.atan2(-r[1],r[0]),(.055,h+.12,.055),post,SEMI,1)
        if wall:W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(min(y0,y1)-.4),float(max(y0,y1)+h)))
        if base:W.box(((p[0]+q[0])/2,(y0+y1)/2+.02,(p[1]+q[1])/2),math.atan2(-r[1],r[0]),(L/n,.30,.14),base,CONC,0)
    W.box((b[0],ground(*b)+h*.5,b[1]),math.atan2(-r[1],r[0]),(.055,h+.12,.055),post,SEMI,1)
    W.st['fence m '+kind]+=L
def colliders(W,WALL,POLE,base=None):
    for h,p in WALL:
        p=np.asarray(p,float);y=[ground(*q) for q in p] if base is None else [base(*q) for q in p];W.wall(p,min(y)-.4,max(y)+h)
    for x,z,r in POLE:y=ground(x,z);W.cyl(x,z,r,y-.4,y+2.6)
