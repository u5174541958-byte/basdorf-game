"""textures of the browser edition -> packs with ready mip maps. format: 0 RGBA8, 1 RGBA8 sRGB, 2 BC7, 3 BC7 sRGB, 4 BC5, 5 RGBA32F, 7 R8; +256 repeat; aniso<<16"""
import sys,os,json,numpy as np,etcpak,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bpk import *
from PIL import Image
RT=WORK+'rawtex/';OUT=sys.argv[1] if len(sys.argv)>1 else PACKS
M={m['id']:m for m in json.load(open(RT+'textures.json'))}
# id, name, format, repeat, aniso, size (None = as it is), mip maps
L=[(29,'tA',3,1,8,None,1),(30,'tN',0,1,8,None,1),(2,'tX',3,0,8,None,1),(6,'tCar',3,1,8,None,1),(20,'tFront',3,0,8,1280,1),(11,'tStreet',3,1,8,None,1),(7,'tAvatar',3,0,8,None,1),(5,'tDetail',0,0,1,None,0),(8,'tG',0,0,1,None,0),(9,'tTrail',0,0,1,None,0),(10,'tRoad',0,0,1,None,0),
 (22,'tL',3,0,8,None,1),(25,'tLN',4,0,8,None,1),(27,'tI',2,0,1,None,1),(28,'tJ',2,0,1,None,1),(31,'tQ',0,1,1,None,1),
 (12,'rewe.products',3,0,8,1280,1),(13,'rewe.food',3,0,8,1280,1),(14,'rewe.labels',3,0,8,None,1),(15,'rewe.shade',7,0,1,None,1),(16,'rewe.forecourt',3,0,8,None,1),(17,'dm.products',3,0,8,None,1),(18,'dm.labels',3,0,8,None,1),(19,'dm.shade',7,0,1,None,1)]
def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def enc(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
def half(a,w,h):
    H,W=a.shape[:2]
    if W==w*2 and H==h*2:return (a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])*.25
    return np.stack([np.asarray(Image.fromarray(a[...,c].astype(np.float32)).resize((w,h),Image.BOX)) for c in range(4)],-1)
def one(j):
    i,name,fmt,rep,an,size,mip,z=j;m=M[i];w,h=m['w'],m['h'];a=np.fromfile(RT+f'tex_{i}.raw',np.uint8,w*h*4,offset=w*h*4*z).reshape(h,w,4)
    if size and size!=w:a=np.asarray(Image.merge('RGBA',[Image.fromarray(a[...,c]).resize((size,size),Image.LANCZOS) for c in range(4)]));w=h=size
    s=fmt in(1,3);f=a.astype(np.float32)/255
    if s:f[...,:3]=lin(f[...,:3])
    o=[];n=0;W,H=w,h
    while True:
        b=a if n==0 else np.clip(np.round((np.concatenate([enc(f[...,:3]),f[...,3:]],-1) if s else f)*255),0,255).astype(np.uint8)
        if fmt in(2,3,4):
            pw,ph=(W+3)//4*4,(H+3)//4*4;q=np.pad(b,((0,ph-H),(0,pw-W),(0,0)),'edge') if (pw,ph)!=(W,H) else b;q=np.ascontiguousarray(q).tobytes()
            o.append(etcpak.compress_bc7(q,pw,ph) if fmt<4 else etcpak.compress_bc5(q,pw,ph))
        elif fmt==7:o.append(b[...,0].tobytes())
        else:o.append(b.tobytes())
        n+=1
        if not mip or W==1 and H==1:break
        W2,H2=max(1,W//2),max(1,H//2);f=half(f,W2,H2) if W>1 and H>1 else np.stack([np.asarray(Image.fromarray(f[...,c]).resize((W2,H2),Image.BOX)) for c in range(4)],-1);W,H=W2,H2
    d=b''.join(o);p=deflate(d);ok=len(p)<len(d)*.97
    return f'{name}.{z}',len(d),p if ok else d,1 if ok else 0,(w,h,n,fmt|rep<<8|an<<16)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);J=[(i,n,f,r,an,s,mi,z) for i,n,f,r,an,s,mi in L for z in range(M[i]['d'])];F=[];cur=0;T={}
    with mp.Pool(2) as p:R=p.map(one,J,chunksize=1)
    pk=None;k=0
    class P2(Pak):
        def raw(s,name,rs,d,codec,meta):s.E.append((name,rs,len(d),s.n,codec,tuple(meta)));s.D.append(d);s.n+=len(d);e=-s.n%8;s.D.append(b'\0'*e);s.n+=e
    for n,rs,d,c,m in R:
        if pk is None or pk.n+len(d)>21e6:
            if pk:print(f'tex_{k}.bpk',pk.write(OUT+f'tex_{k}.bpk'));k+=1
            pk=P2()
        pk.raw(n,rs,d,c,m);g=n.rsplit('.',1)[0];a=T.setdefault(g,[0,0,0]);a[0]+=rs;a[1]+=len(d);a[2]+=1
    print(f'tex_{k}.bpk',pk.write(OUT+f'tex_{k}.bpk'))
    for g,a in T.items():print(g,a[2],'layers',round(a[0]/1e6,1),'->',round(a[1]/1e6,1),'MB')
    print('sum',round(sum(a[0] for a in T.values())/1e6,1),'->',round(sum(a[1] for a in T.values())/1e6,1))
