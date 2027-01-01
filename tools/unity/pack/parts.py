"""raw parts of the browser edition -> packs of the Unity edition (one file for eight parts of a column)"""
import sys,os,glob,gzip,struct,json,io,numpy as np,multiprocessing as mp,collections
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from raw import load
from bpk import *
from PIL import Image
RAW=WORK+'raw/';OUT=sys.argv[1] if len(sys.argv)>1 else PACKS
PS=153.6;CS=51.2
MODELS,_=load(RAW+'models.bin');TREE={i for i,m in enumerate(MODELS) if m.get('tree')}
def far_y():
    r={}
    for f in glob.glob(DIST+'c/f*.bin'):
        b=open(f,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;n=struct.unpack('<I',b[4:8])[0];J=json.loads(b[8:8+n]);r[tuple(J['c'])]=J['y']
    return r
FY=far_y();CLEAR=json.load(open(WORK+'rawmisc/clear.json'))
def cell(x,z,px,pz):
    i=np.clip(np.floor((x-px+PS/2)/CS),0,2);j=np.clip(np.floor((z-pz+PS/2)/CS),0,2);return (i*3+j).astype(int)
class Mesh:
    """sets of triangles (one per layer) sorted by cell; one vertex list"""
    def __init__(s,sets):s.S=[[[] for _ in range(9)] for _ in range(sets)];s.V=[];s.n=0
    def verts(s,v20):
        b=s.n;v=np.frombuffer(v20,np.uint8).reshape(-1,20) if isinstance(v20,bytes) else v20;s.V.append(v);s.n+=len(v);return b
    def put(s,k,c,ix):
        ix=ix.reshape(-1,3);g=(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2]);ix=ix[g]
        if len(ix):s.S[k][c].append(ix.reshape(-1))
    def build(s,scale=(1/200,)*3):
        V=np.concatenate(s.V) if s.V else np.zeros((0,20),np.uint8);I=[];T=[];a=0
        for k in s.S:
            t0=a
            for c in k:
                n=sum(len(x) for x in c);T.append((a,n));I+=c;a+=n
            T.append((t0,a-t0))
        I=np.concatenate(I) if I else np.zeros(0,np.int64);V,I=order(V,I)
        P=V[:,:6].copy().view('<i2').reshape(-1,3)*np.array(scale);B=[]
        for st,n in T:
            if n:q=P[I[st:st+n]];B.append([*q.min(0),*q.max(0)])
            else:B.append([0]*6)
        return V,I,np.array(T,'<i4'),np.array(B,'<f4')
def rnd(a,k):return np.round(np.asarray(a,np.float64)*k)/k
def dxt(im,levels):
    import etcpak
    o=[]
    for l in range(levels):
        w=im.size[0]>>l;q=im if l==0 else im.resize((w,w),Image.BOX);a=np.asarray(q.convert('RGBA'));o.append(etcpak.compress_bc1(a.tobytes(),w,w))
    return b''.join(o)
def mips(a,levels):
    o=[a]
    for l in range(1,levels):
        b=o[-1].astype(np.uint16);o.append(((b[0::2,0::2]+b[1::2,0::2]+b[0::2,1::2]+b[1::2,1::2]+2)>>2).astype(np.uint8))
    return o
def part(pk,ix,iz):
    f=RAW+f'part_{ix}_{iz}.bin';m,a=load(f);px,pz,y=m['x'],m['z'],m['y'];K=f'{ix}_{iz}.';st=collections.Counter()
    add=lambda n,d,meta=(0,0,0,0),codec=1:(pk.add(K+n,d,meta,codec),st.update({n:len(pk.D[-2])}))
    # ---- near mesh: town (4 layers), plain yards and roads (solid, decals, cut-outs)
    N=Mesh(7);gi=a.get('gi',np.zeros(0,np.uint32)).astype(np.int64)
    if 'gv' in a and len(a['gv']):N.verts(a['gv'].reshape(-1,20))
    for c in m['cells']:
        b=c['b']
        if b[0] is None:assert not any(n for _,n in c['r'][1:]),c;continue
        k=int(cell(np.array((b[0]+b[3])/2),np.array((b[2]+b[5])/2),px,pz))
        for q,(s,n) in enumerate(c['r']):
            if n:N.put(q,k,gi[s:s+n])
    F=Mesh(3)
    for w,v,i in(('yards','yv','yi'),('roads','rv','ri')):
        V=a[v].reshape(-1,20);I=a[i].astype(np.int64)
        for e in m[w]:
            b=e['b']
            if b[0]>b[3]:continue
            k=int(cell(np.array((b[0]+b[3])/2),np.array((b[2]+b[5])/2),px,pz));M=N if e['far'] else F;L=[l for l in e['L'] if l[3]]
            for q,(n0,nv,k0,nk) in enumerate(e['L']):
                if not nk:continue
                assert q!=1;s={0:0,2:1,3:2}[q]+(4 if e['far'] else 0);base=M.verts(V[n0:n0+nv]);M.put(s,k,I[k0:k0+nk]+base)
    for n,M in(('n',N),('f',F)):
        V,I,T,B=M.build();add(n+'v',vertices(V.tobytes()),(len(V),));add(n+'i',indices(I),(len(I),));add(n+'t',T.tobytes());add(n+'b',B.tobytes());st[n+'_verts']=len(V);st[n+'_tris']=len(I)//3
    # ---- ground near: x,z in 2 cm, y in 2 mm
    gv=a['ev'].reshape(-1,12);ei=a['ei'].astype(np.int64);G=[[] for _ in range(9)]
    for c in m['cells']:
        s,n=c['g']
        if n:
            b=c['b'];k=int(cell(np.array((b[0]+b[3])/2),np.array((b[2]+b[5])/2),px,pz));G[k].append(ei[s:s+n])
    T=[];I=[];q=0
    for g in G:
        n=sum(len(x) for x in g);T.append((q,n));I+=g;q+=n
    T.append((0,q));I=np.concatenate(I);P=gv[:,:6].copy().view('<i2').reshape(-1,3)*np.array([.02,.002,.02]);B=[]
    for s,n in T:B.append([*P[I[s:s+n]].min(0),*P[I[s:s+n]].max(0)] if n else [0]*6)
    u,fst,inv=np.unique(I,return_index=True,return_inverse=True);o=np.argsort(fst,kind='stable');r=np.empty(len(o),np.int64);r[o]=np.arange(len(o));gv=gv[u[o]];I=r[inv.reshape(-1)];i2=gv[:,:6].copy().view('<i2').reshape(-1,3)
    add('gv',b''.join([d16(i2[:,0]),d16(i2[:,1]),d16(i2[:,2]),d8(gv[:,8]),d8(gv[:,9]),d8(gv[:,10]),d8(gv[:,11])]),(len(gv),));add('gi',indices(I),(len(I),));add('gt',np.array(T,'<i4').tobytes());add('gb',np.array(B,'<f4').tobytes())
    # ---- far: town shell (solid, decals) and coarse ground
    A=Mesh(2);fi=a.get('fgi',np.zeros(0,np.uint32)).astype(np.int64)
    if 'fgv' in a and len(a['fgv']):A.verts(a['fgv'].reshape(-1,20))
    for c in m['fcells']:
        for q,(s,n) in enumerate(c['r']):
            if n:A.put(1 if q==2 else 0,0,fi[s:s+n])
    V,I,T,B=A.build();add('av',vertices(V.tobytes()),(len(V),));add('ai',indices(I),(len(I),));add('at',T.tobytes());add('ab',B.tobytes());st['a_verts']=len(V)
    ev,fei=order(a['fev'].reshape(-1,12),a['fei'].astype(np.int64));i2=ev[:,:6].copy().view('<i2').reshape(-1,3);add('ev',b''.join([d16(i2[:,0]),d16(i2[:,1]),d16(i2[:,2]),d8(ev[:,8]),d8(ev[:,9]),d8(ev[:,10]),d8(ev[:,11])]),(len(ev),));add('ei',indices(fei),(len(fei),))
    # ---- things: trees, then everything else; rows sorted by cell and model
    D=a['D'].reshape(-1,11);R=[]
    for c in m['L']:
        for mi,s,n in c['l']:
            d=D[s:s+n];k=cell(d[:,0].astype(float),d[:,2].astype(float),px,pz);R+=[(int(k[i]),mi,d[i]) for i in range(n)]
    for n,S in(('t',[r for r in R if r[1] in TREE]),('o',[r for r in R if r[1] not in TREE])):
        S.sort(key=lambda r:(r[0],r[1]));W=np.array([r[2] for r in S],np.float64).reshape(-1,11);g=[];bb=[]
        for i,(c,mi,d) in enumerate(S):
            if not g or g[-1][0]!=c or g[-1][1]!=mi:g.append([c,mi,i,0]);bb.append([1e9]*3+[-1e9]*3)
            g[-1][3]+=1;M_=MODELS[mi];s=max(d[4],d[6]);w=M_['r']*s;b=bb[-1];b[0]=min(b[0],d[0]-px-w);b[3]=max(b[3],d[0]-px+w);b[2]=min(b[2],d[2]-pz-w);b[5]=max(b[5],d[2]-pz+w);b[1]=min(b[1],d[1]-y-1);b[4]=max(b[4],d[1]-y+M_['h']*d[5]+1)
        W[:,0]=rnd(W[:,0]-px,512);W[:,1]=rnd(W[:,1]-y,1024);W[:,2]=rnd(W[:,2]-pz,512);W[:,3]=rnd(W[:,3]%(2*np.pi),1024);W[:,4:7]=rnd(W[:,4:7],1024);W[:,7:10]=rnd(W[:,7:10],256)
        add(n+'d',planes4(W[:,:10].T.astype('<f4')),(len(W),));add(n+'g',np.array(g,'<i4').tobytes(),(len(g),));add(n+'b',np.array(bb,'<f4').tobytes());st['things_'+n]=len(W)
    # ---- collisions: walls, posts, floors, roofs; heights and surface
    sg=a['seg'].reshape(-1,8).astype(np.float64).copy();sg[:,[0,2]]-=px;sg[:,[1,3]]-=pz;sg[:,4:7]-=y;add('sg',planes4(rnd(sg,2048).T.astype('<f4')),(len(sg),))
    ci=a['cir'].reshape(-1,5).astype(np.float64).copy();ci[:,0]-=px;ci[:,1]-=pz;ci[:,3:5]-=y;add('ci',planes4(rnd(ci,2048).T.astype('<f4')),(len(ci),))
    tr=a['tri'].reshape(-1,9).astype(np.float64).copy();tr[:,[0,3,5]]-=px;tr[:,[2,4,6]]-=pz;tr[:,1]-=y;q=tr.copy();q[:,:7]=rnd(tr[:,:7],2048);add('tr',planes4(q.T.astype('<f4')),(len(tr),))
    po=a['pol'].astype(np.float64).copy();i=0
    while i<len(po):
        po[i]-=y;n=int(po[i+1])
        for j in range(n):po[i+2+j*2]-=px;po[i+3+j*2]-=pz
        i+=2+2*n
    add('po',planes4(rnd(po,2048).astype('<f4')),(len(po),))
    H=np.round(a['H'].astype(np.float64)*1000).astype(np.int64).reshape(129,129);h0=int(H.min());add('hh',planes4(((H-h0).astype('<u2'))),(h0,));add('hf',a['HF'].view(np.uint8).tobytes());add('hk',a['HK'].tobytes())
    E_=a['edge'].copy().reshape(-1);E_[CLEAR.get(f'{ix}_{iz}',[])]=0;add('kd',grid(a['kind'].reshape(256,256)));add('eg',grid(E_.reshape(256,256)))
    # ---- pictures: ground colour, roof colour, surfaces (signed distances), forest and light
    im=lambda b,s:Image.open(io.BytesIO(b.tobytes())).convert('RGB').resize((s,s),Image.LANCZOS) if Image.open(io.BytesIO(b.tobytes())).size[0]!=s else Image.open(io.BytesIO(b.tobytes())).convert('RGB')
    add('pb',dxt(im(a['wb'],512),8));add('pr',dxt(im(a['wr'],256),7))
    mk=a['mk'].reshape(256,256,4);ms=a['ms'].reshape(256,256,2)
    add('pm',b''.join(grid(l[...,c]) for l in mips(mk,9) for c in range(4)));add('pa',b''.join(grid(l[...,c]) for l in mips(ms,9) for c in range(2)))
    add('in',np.array([px,y,pz,FY[(ix,iz)]],'<f4').tobytes());return st
def column(job):
    zx,zz,c=job;pk=Pak();st=collections.Counter()
    for j in range(8):
        ix=zx*8-4+c;iz=zz*8-4+j
        if os.path.exists(RAW+f'part_{ix}_{iz}.bin'):st.update(part(pk,ix,iz))
    n=pk.write(OUT+f'part_{zx}_{zz}_{c}.bpk');return job,n,st
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);J=[(zx,zz,c) for zx,zz in(tuple(z) for z in load(RAW+'map.bin')[0]['zone']) for c in range(8)];T=collections.Counter();S=0
    with mp.Pool(2) as p:
        for j,n,st in p.imap_unordered(column,J):T.update(st);S+=n;print(j,round(n/1e6,2),'MB',flush=True)
    print('total',round(S/1e6,1),'MB');print({k:(round(v/1e6,2) if not k.endswith(('verts','tris','_t','_o')) else v) for k,v in T.most_common()})
