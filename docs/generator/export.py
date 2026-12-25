"""World -> world.bin (browser, Unity and audit read the same file)"""
from pack import *
def ground_arrays(out):
    z=np.load(DATA+'gmesh.npz');G,F=z['G'],z['F'];gz,gx=np.gradient(cv2.GaussianBlur(G,(0,0),.8),1.2);T=[];K=[]
    def nz(p):
        a=samp_(gx.astype(np.float32),p[:,0],p[:,2],1.2);b=samp_(gz.astype(np.float32),p[:,0],p[:,2],1.2);n=np.stack([-a,np.ones(len(p)),b],1);return n/np.linalg.norm(n,axis=1,keepdims=True)
    # samp_ expects pixel centres: grid vertices lie on half pixels of a 1.2 m raster, shift accordingly
    P=[];N=[];W=[]
    for k,w in(('land',0),('road',1),('kerb',2)):
        p=z[k].astype(np.float32);p=orient(p.reshape(-1,3,3));P.append(p.reshape(-1,3));N.append(nz(P[-1]));c_=p.mean(1);W.append(np.repeat(np.where(samp_(z["K"],c_[:,0]+.6,c_[:,2]-.6,1.2)<.0135,0,2),3) if w==2 else np.full(len(P[-1]),w))      # a flush edge has no kerb stones
    s=z['seg'];a,b=s[:,0],s[:,1];fz,fx=np.gradient(F,1.2);m=(a[:,:3]+b[:,:3])/2;gx_=samp_(fx.astype(np.float32),m[:,0],m[:,2],1.2);gz_=-samp_(fz.astype(np.float32),m[:,0],m[:,2],1.2);n=np.stack([-gx_,np.zeros(len(m)),-gz_],1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    lo=lambda q:np.c_[q[:,0],q[:,1]-q[:,3]-.03,q[:,2]]
    A,B,C,D=lo(a),lo(b),b[:,:3],a[:,:3];cr=np.cross(B-A,D-A);fl=(cr*n).sum(1)<0
    q=np.stack([A,B,C,A,C,D],1);q[fl]=q[fl][:,::-1];P.append(q.reshape(-1,3));N.append(np.repeat(n,6,0));W.append(np.repeat(np.where((a[:,3]+b[:,3])/2<.0135,0,2),6))
    P,N,W=np.concatenate(P),np.concatenate(N),np.concatenate(W);t=P.reshape(-1,3,3).mean(1);c=np.clip(((t[:,0]+E_)/CS).astype(int),0,NC-1)*NC+np.clip(((t[:,2]+E_)/CS).astype(int),0,NC-1);o=np.argsort(c,kind='stable');ix=(o[:,None]*3+np.arange(3)).ravel();P,N,W=P[ix],N[ix],W[ix];c=c[o]
    k=np.zeros(len(P),[('p','<i2',3),('n','i1',4)]);k['p']=np.round(P*(50,500,50));k['n'][:,:3]=np.round(N*120);k['n'][:,3]=W
    b=k.view(np.dtype((np.void,k.dtype.itemsize)));_,i,j=np.unique(b,return_index=True,return_inverse=True);u=np.argsort(i);r=np.empty(len(i),np.int64);r[u]=np.arange(len(i));k=k[i[u]];idx=r[j.ravel()].astype(np.uint32)
    out.add('gp',k['p'],'i2');out.add('gn',k['n'],'i1');out.add('gi',idx,'u4');R={}
    for v in np.unique(c):s=np.searchsorted(c,v);e=np.searchsorted(c,v,'right');R[int(v)]=(int(s*3),int((e-s)*3),*P[s*3:e*3].min(0).tolist(),*P[s*3:e*3].max(0).tolist())
    print('ground verts',len(k),'tris',len(idx)//3);return R
def orient(t):
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);f=n[:,1]<0;t=t.copy();t[f]=t[f][:,::-1];return t
def export(W,dst,meta):
    out=Out();GR=ground_arrays(out);cells=collections.defaultdict(list)
    for i,o in enumerate(W.objs):
        v=[np.concatenate(t) if t else None for t in o.tri]
        if all(a is None for a in v):o.c=np.zeros(3);continue
        a=np.concatenate([q['p'] for q in v if q is not None]);o.lo,o.hi=a.min(0),a.max(0);o.c=(o.lo+o.hi)/2
        c=int(np.clip((o.c[0]+E_)/CS,0,NC-1))*NC+int(np.clip((o.c[2]+E_)/CS,0,NC-1));cells[c].append((i,v))
    sp,sn,su,sc,si,C=[],[],[],[],[],[];nv=ni=0;T=[None]*len(W.objs)
    for c in range(NC*NC):
        ox,oz=(c//NC+.5)*CS-E_,(c%NC+.5)*CS-E_;L=cells.get(c,[]);r=[[ni,0] for _ in range(4)];g=GR.get(c);box=[min(ox-CS/2,g[2]),g[3]-.5,min(oz-CS/2,g[4]),max(ox+CS/2,g[5]),g[6]+.5,max(oz+CS/2,g[7])] if g else [ox,0,oz,ox,0,oz]
        if L:
            soup=[];cnt=0
            for k in range(4):
                r[k][0]=ni+cnt
                for i,v in L:
                    s=cnt
                    if len(v)>k and v[k] is not None:soup.append(v[k]);cnt+=len(v[k])
                    if T[i] is None:T[i]=[c,[]]
                    T[i][1].append([ni+s,cnt-s])
                r[k][1]=ni+cnt-r[k][0]
            v=np.concatenate(soup);v['p'][:,0]-=ox;v['p'][:,2]-=oz;q,ix=index(v);assert np.abs(q['a']).max()<32767,(c,ox,oz,[(W.objs[i].name,W.objs[i].lo.round().tolist(),W.objs[i].hi.round().tolist()) for i,_ in L if np.abs(W.objs[i].lo[[0,2]]-(ox,oz)).max()>150 or np.abs(W.objs[i].hi[[0,2]]-(ox,oz)).max()>150 or np.abs(W.objs[i].lo[1])>150])
            sp.append(q['a'].astype(np.int16));sn.append(np.c_[q['n'],q['m'].astype(np.int8)]);su.append(q['uv']);sc.append(q['c']);si.append(ix)
            lo=np.min([W.objs[i].lo for i,_ in L],0);hi=np.max([W.objs[i].hi for i,_ in L],0);box=[float(min(box[a],lo[a])) for a in range(3)]+[float(max(box[a+3],hi[a])) for a in range(3)]
            C.append([nv,ox,oz,[round(b,2) for b in box],r,list(g[:2]) if g else [0,0]]);nv+=len(q);ni+=len(ix)
        else:C.append([nv,ox,oz,[round(b,2) for b in box],r,list(g[:2]) if g else [0,0]])
    if sp:
        out.add('sp',np.concatenate(sp),'i2');out.add('sn',np.concatenate(sn),'i1');out.add('su',np.concatenate(su),'i2');out.add('sc',np.concatenate(sc),'u1');out.add('si',np.concatenate(si),'u4')
    # models
    mp,mn,mu,mc,mi=[],[],[],[],[];mv=mt=0;M=[];ID=[];no=0
    for n,m in W.models.items():
        L=[]
        for l in m['lod']:
            v=l if l.dtype==VT else None;q,ix=index(v);assert np.abs(q['a']).max()<32767;mp.append(q['a'].astype(np.int16));mn.append(np.c_[q['n'],q['m'].astype(np.int8)]);mu.append(q['uv']);mc.append(q['c']);mi.append(ix+mv);L.append([mt,len(ix)]);mv+=len(q);mt+=len(ix)
        a=np.array(W.inst.get(n,[]),np.float32).reshape(-1,10);c=np.clip(((a[:,0]+E_)/CS).astype(int),0,NC-1)*NC+np.clip(((a[:,2]+E_)/CS).astype(int),0,NC-1);a=a[np.argsort(c,kind='stable')]
        p=np.concatenate([l['p'] for l in m['lod'][:1]]);lo,hi=p.min(0),p.max(0);r=float(max(np.linalg.norm(l['p']-(0,round(float(hi[1]),2)/2,0),axis=1).max() for l in m['lod']))+.01
        lin=lambda s:(s*(s*(s*.305+.68)+.0125));b=np.zeros((len(a),11),np.float32);b[:,:7]=a[:,:7];b[:,7:10]=lin(a[:,7:10]/255.);ID.append(b.ravel())
        M.append(dict(name=n,lod=L,dist=m['dist'],r=round(r,2),h=round(float(hi[1]),2),w=round(float(np.abs(p[:,[0,2]]).max()),2),o=no,n=len(a),**{k:m[k] for k in m if k not in('lod','dist')}));no+=len(a)
    if mp:
        out.add('mp',np.concatenate(mp),'i2');out.add('mn',np.concatenate(mn),'i1');out.add('mu',np.concatenate(mu),'i2');out.add('mc',np.concatenate(mc),'u1');out.add('mi',np.concatenate(mi),'u4');out.add('id',np.concatenate(ID),'f4')
    # height grid (exact mesh heights at 1.2 m) and street field for the physics
    z=np.load(DATA+'gmesh.npz');out.add('hg',np.round((z['GP']+30)*1000).astype(np.uint16),'u2');out.add('hf',np.round(np.clip(z['F'],-3,3)*40).astype(np.int8),'i1');out.add('hk',np.round(z['K']*1000).astype(np.uint8),'u1')
    # colliders
    seg=[];cyl=[];box=[];tri=[];O=[]
    for i,o in enumerate(W.objs):
        a=(len(seg),len(cyl),len(box),len(tri))
        for q in o.col:
            if q[0]=='ring':
                p=q[1]
                for u,w in zip(p,p[1:]+p[:1]):
                    if math.hypot(u[0]-w[0],u[1]-w[1])>.02:seg.append((u[0],u[1],w[0],w[1],q[2],q[3],q[3]))
            elif q[0]=='seg':seg.append((q[1][0],q[1][1],q[2][0],q[2][1],q[3],q[4],q[4]))
            elif q[0]=='ws':seg.append((*q[1],*q[2],*q[3:]))
            elif q[0]=='tri':tri.append(q[1:])
            elif q[0]=='foot':pass
            elif q[0]=='cyl':cyl.append(q[1:])
            else:box.append((*q[1],q[2],*q[3]))
        O.append([o.name,o.kind,o.src,int(o.ok),*(T[i] or [-1,[]]),[round(float(v),2) for v in o.c],a[0],len(seg)-a[0],a[1],len(cyl)-a[1],a[2],len(box)-a[2],o.far,o.near,a[3],len(tri)-a[3]])
    out.add('ct',np.array(tri,np.float32).reshape(-1,9),'f4');out.add('cs',np.array(seg,np.float32).reshape(-1,7),'f4');out.add('cc',np.array(cyl,np.float32).reshape(-1,5),'f4');out.add('cb',np.array(box,np.float32).reshape(-1,7),'f4')
    J=dict(v=1,E=E_,a=out.a,cells=C,models=M,objs=O,**meta);j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();raw=b'BDW1'+struct.pack('<I',len(j))+j;raw+=b'\0'*(-len(raw)%4)+b''.join(out.b);g=gzip.compress(raw,6,mtime=0);open(dst,'wb').write(g)
    print('static verts',nv,'tris',ni//3,'model tris',mt//3,'instances',no,'segs',len(seg),'cyl',len(cyl),'box',len(box),'floor triangles',len(tri),'objects',len(O),'raw MB',round(len(raw)/1e6,1),'gz MB',round(len(g)/1e6,1));return J
def tex_pack(dst,atlas,leaf):
    import io;from PIL import Image
    b=[];J={};n=0
    def add(k,im,q=84,lossless=False,exact=False):
        nonlocal n
        f=io.BytesIO();Image.fromarray(im).save(f,'WEBP',quality=q,lossless=lossless,method=5,exact=exact);d=f.getvalue();J[k]=[n,len(d),'image/webp'];b.append(d);n+=len(d)
    rd=lambda f:cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB);i=0
    while os.path.exists(ROOT+f'tex/a{i:02d}.png'):add(f'a{i}',rd(ROOT+f'tex/a{i:02d}.png'),80);add(f'n{i}',rd(ROOT+f'tex/n{i:02d}.png'),82);i+=1
    J['count']=i;J['atlas']=len(atlas)
    def two(k,a):      # colour and transparency as two pictures: a browser may drop the colour of transparent pixels
        add(k,a[...,:3].copy(),88)
        if a.shape[2]>3 and a[...,3].min()<255:add(k+'a',np.dstack([a[...,3]]*3),lossless=True)
    for k,a in enumerate(atlas):two(f'x{k}',a);Image.fromarray(a).save(DATA+f'x{k}.png')      # lossless copy for Unity
    add('map',rd(DATA+'map.png'),80);two('leaf',leaf[0]);add('leafn',leaf[1],82)
    j=json.dumps(J).encode();open(dst,'wb').write(struct.pack('<I',len(j))+j+b''.join(b));print('textures MB',round(n/1e6,1),{k:round(J[k][1]/1e6,2) for k in('map','leaf','leafn')})
