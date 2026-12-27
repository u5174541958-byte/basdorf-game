"""One finished zone (web/world.bin, colour and surface pictures) -> square parts of 153.6 m that the game loads around the player.
Every part has a near file (everything) and a far file (house shells, coarse ground, trees as cards). A part is found by two whole numbers that count
from the origin of the whole map, so zones fit together: zone (a,b) covers the parts 8a-4..8a+3, 8b-4..8b+3.
python3 chunks.py [zone east] [zone north] [out folder] -> web/map/map.json, core.bin, c/*.bin"""
import sys,os,json,gzip,struct,hashlib,io,shutil
from pack import *
from PIL import Image
CH=153.6;NZ=8;T=dict(f4=np.float32,i4=np.int32,u4=np.uint32,i2=np.int16,u2=np.uint16,i1=np.int8,u1=np.uint8)
def read(f):
    r=gzip.open(f).read();n=struct.unpack('<I',r[4:8])[0];J=json.loads(r[8:8+n]);b=(8+n+3)&~3;return J,{k:np.frombuffer(r,T[t],c,b+o) for k,(o,c,t) in J['a'].items()}
def pack_file(head,arr):
    """'BDC2', length, json, aligned arrays; gzip without a time stamp, so equal content gives an equal file"""
    out=Out()
    for k,(v,t,*e) in arr.items():
        v=np.ascontiguousarray(v,T[t])
        if not e:out.add(k,v,t);continue
        b=ENC[e[0]](v,*e[1:]);out.add(k,b,'u1');out.a[k]=[out.a[k][0],int(v.size),t,*e]
    j=json.dumps(dict(head,a=out.a),ensure_ascii=False,separators=(',',':')).encode();raw=b'BDC2'+struct.pack('<I',len(j))+j;raw+=b'\0'*(-len(raw)%4)+b''.join(out.b);return gzip.compress(raw,9,mtime=0),len(raw)
# ---- numbers are stored so that gzip finds more in them; web/src/chunks.js has the way back
two=lambda a:np.concatenate([a.astype(np.uint8).ravel(),(a>>8).astype(np.uint8).ravel()])      # low bytes, then high bytes
def e_delta(v,w):a=v.reshape(-1,w).astype(np.int32);d=np.diff(a,axis=0,prepend=np.zeros((1,w),np.int32)).T.astype(np.int16).astype(np.int32);return two(((d<<1)^(d>>31))&65535)
def e_planar(v,w):return v.reshape(-1,w).T.copy().view(np.uint8).ravel()
def e_index(v):      # distance to the highest corner used so far; corners are numbered in the order of their first use
    big=v.dtype==np.uint32;v=v.astype(np.int64);h=np.maximum.accumulate(np.concatenate([[-1],v]))[:-1]+1;d=h-v;assert (d>=0).all();return np.concatenate([two(d&65535),two(d>>16)]) if big else two(d)
def e_grid(v,w):      # difference to the plane through the three neighbours seen before
    a=v.reshape(-1,w).astype(np.int64);d=a.copy();d[1:,1:]=a[1:,1:]-a[1:,:-1]-a[:-1,1:]+a[:-1,:-1];d[0,1:]=np.diff(a[0]);d[1:,0]=np.diff(a[:,0]);return two(d&65535) if v.dtype==np.uint16 else (d&255).astype(np.uint8).ravel()
ENC=dict(d=e_delta,p=e_planar,i=e_index,g=e_grid)
def first_use(ix,V):
    if not len(ix):return ix,V
    u,f_=np.unique(ix,return_index=True);od=np.argsort(f_);rk=np.empty(len(u),np.int64);rk[od]=np.arange(len(u));return rk[np.searchsorted(u,ix)],[v[u[od]] for v in V]
def webp(im,q=84):f=io.BytesIO();Image.fromarray(im).save(f,'WEBP',quality=q,method=5);return np.frombuffer(f.getvalue(),np.uint8)
lin=lambda c:c*c*(c*.305+.68)+c*.0125
_X=np.linspace(0,1,4097);_Y=lin(_X)
srgb=lambda v:np.interp(v,_Y,_X)                           # inverse of the curve in the shader
def far_colour(base,T1,T2,ao=True):
    """what the ground looks like from far away: the photo colour times the mean effect of the surface textures and of the shading; 0.6 m"""
    b=lin(cv2.resize(base,(2048,2048),interpolation=cv2.INTER_AREA).astype(np.float32)/255);d1=T1.astype(np.float32)/255-.5;ds=T2[...,0].astype(np.float32)/255-.5;st=lambda e,x:np.clip((x*5+e)/(2*e),0,1)
    a=st(.5,d1[...,0]);c=st(.5,ds)*(1-a);v=st(.5,d1[...,1])*(1-a)*(1-c);l=st(1.,d1[...,2])*(1-a)*(1-c)*(1-v);w=1-a-c-v-l;g=(b@np.array((.3,.5,.2),np.float32))[...,None];f=T2[...,1].astype(np.float32)/255
    gr=b*np.array((1.075,1.025,.965),np.float32)*.80;fo=(b*.8*.3+np.array((.105,.078,.045),np.float32)*.7);o=a[...,None]*(b*.28+g*.72)*.675+c[...,None]*(b*.4+g*.6)*.76+v[...,None]*(b*.8+g*.2)*.80+l[...,None]*b*.85+w[...,None]*(gr*(1-f[...,None])+fo*f[...,None])
    return o*(.55+.45*T2[...,2:3].astype(np.float32)/255)
def tri_area(p):return np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2
def run(za=0,zb=0,out=WEB+'map/',src=WEB+'world.bin'):
    J,A=read(src);os.makedirs(out+'c',exist_ok=True);rd=lambda f:cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB);base=rd(DATA+'base.png');roof=rd(DATA+'roof.png');T1=np.load(DATA+'T1.npy');T2=np.load(DATA+'T2.npy');fc=far_colour(base,T1,T2);roof2=cv2.resize(roof,(1024,1024),interpolation=cv2.INTER_AREA)
    if roof.shape[0]!=2048:roof=cv2.resize(roof,(2048,2048),interpolation=cv2.INTER_AREA)
    C=J['cells'];O=J['objs'];M=J['models'];sp=A['sp'].reshape(-1,3);sn=A['sn'].reshape(-1,4);su=A['su'].reshape(-1,2);sc=A['sc'].reshape(-1,4);si=A['si'];gp=A['gp'].reshape(-1,3);gn=A['gn'].reshape(-1,4);gi=A['gi'];ID=A['id'].reshape(-1,11);hg=A['hg'].reshape(1025,1025);hf=A['hf'].reshape(1025,1025);hk=A['hk'].reshape(1025,1025)
    cs=A['cs'].reshape(-1,7);ct=A['ct'].reshape(-1,9);cc=A['cc'].reshape(-1,5);cb=A['cb'].reshape(-1,7);chk=dict(tris=0,ground=0,inst=0,seg=0,floor=0,post=0,box=0);man={};far_t=0
    part=lambda x,z:np.clip(((x+E_)/CH).astype(int),0,NZ-1)*NZ+np.clip(((z+E_)/CH).astype(int),0,NZ-1)
    im=np.concatenate([np.full(m['n'],i) for i,m in enumerate(M)]) if M else np.zeros(0,int);ip=part(ID[:,0],ID[:,2]);io_=[];OC=collections.defaultdict(list)
    collider_parts=part(cc[:,0],cc[:,1]) if za==1 else None
    for i,o in enumerate(O):      # solid things without a model of their own go by the middle of their outline
        if o[4]>=0:k=(o[4]//24//3)*NZ+(o[4]%24)//3
        else:
            q=[cs[o[7]:o[7]+o[8]][:,:2],cc[o[9]:o[9]+o[10]][:,:2],cb[o[11]:o[11]+o[12]][:,[0,2]]];q=np.concatenate(q)
            if not len(q):continue
            m=q.mean(0);k=int(part(m[0:1],m[1:2])[0])
        OC[k].append(i)
    for i in range(NZ):
        for j in range(NZ):
            k=i*NZ+j;x=(i+.5)*CH-E_;z=(j+.5)*CH-E_;cx,cz=8*za-4+i,8*zb-4+j;cells=[(i*3+a)*24+j*3+b for a in range(3) for b in range(3)];y0=int(np.floor(hg[(7-j)*128:(7-j)*128+129,i*128:i*128+129].mean()/1000-30))
            org=np.array((x,y0,z));V=[];ix=[[] for _ in range(4)];R=[[] for _ in range(9)];nv=0
            for c in cells:      # vertices relative to the middle of the part, still in 5 mm steps
                v0,ox,oz,bx,r,g=C[c];s=[q for q in r if q[1]]
                if s:
                    a=min(q[0] for q in s);b=max(q[0]+q[1] for q in s);n=int(si[a:b].max())+1;p=sp[v0:v0+n].astype(np.int32)+np.round(np.array((ox-x,-y0,oz-z))*200).astype(np.int32);assert np.abs(p).max()<32767,('object too large for its part',c,np.abs(p).max(0));V.append((p,sn[v0:v0+n],su[v0:v0+n],sc[v0:v0+n]))
                for q in range(4):ix[q].append(si[r[q][0]:r[q][0]+r[q][1]]+nv if s else np.zeros(0,np.uint32))
                nv+=n if s else 0
            o=[];st=0
            for q in range(4):
                for c in range(9):R[c].append([st,len(ix[q][c])]);st+=len(ix[q][c]);o.append(ix[q][c])
            sidx=np.concatenate(o).astype(np.uint32);P,N_,U,Cc=[np.concatenate([v[q] for v in V]) if V else np.zeros((0,(3,4,2,4)[q]),np.int32) for q in range(4)];sidx,(P,N_,U,Cc)=first_use(sidx,[P,N_,U,Cc])
            # ground
            gs=[gi[C[c][5][0]:C[c][5][0]+C[c][5][1]] for c in cells];a=np.concatenate(gs) if gs else np.zeros(0,np.uint32);u,inv=np.unique(a,return_inverse=True);p=gp[u].astype(np.int32)-np.round(np.array((x*50,y0*500,z*50))).astype(np.int32);assert np.abs(p).max()<32767;gx_,(p,gn_)=first_use(inv.ravel(),[p,gn[u]]);GR=[];st=0
            for c in range(9):GR.append([st,len(gs[c])]);st+=len(gs[c])
            CL=[[[round(float(v),2) for v in np.array(C[c][3])-np.array((x,y0,z)*2)],R[q],GR[q]] for q,c in enumerate(cells)]
            # models
            w=np.flatnonzero(ip==k);w=w[np.argsort(im[w],kind='stable')];rows=ID[w].copy();rows[:,:3]-=org;ins=[]
            for m in np.unique(im[w]):q=np.flatnonzero(im[w]==m);ins.append([int(m),int(q[0]),len(q)])
            # solid things
            ob=OC.get(k,[]);tk=lambda A_,a,n:np.concatenate([A_[O[i_][a]:O[i_][a]+O[i_][n]] for i_ in ob]) if ob else A_[:0]
            s1,s2,s3,s4=tk(cs,7,8).astype(np.float64),tk(cc,9,10).astype(np.float64),tk(cb,11,12).astype(np.float64),tk(ct,15,16).astype(np.float64)
            if collider_parts is not None:s2=cc[collider_parts==k].astype(np.float64)
            s1=s1-np.array((x,z,x,z,y0,y0,y0));s2=s2-np.array((x,z,0,y0,y0));s3=s3-np.array((x,y0,z,0,0,0,0));s4=s4-np.array((x,y0,z)*3)
            i0,j0=(7-j)*128,i*128;H=hg[i0:i0+129,j0:j0+129];hb=int(H.min());m0,n0=(7-j)*256,i*256;t2_=T2[m0:m0+256,n0:n0+256];mk=np.concatenate([T1[m0:m0+256,n0:n0+256].transpose(2,0,1).reshape(-1,256),t2_[...,0]]);ms=np.concatenate([cv2.resize(t2_[...,q],(128,128),interpolation=cv2.INTER_AREA) for q in(1,2)])
            small=len(P)<65536;head=dict(c=[cx,cz],y=y0,h=hb-30000-y0*1000,cells=CL,inst=ins)
            near,raw=pack_file(head,dict(sp=(P,'i2','d',3),sn=(N_,'i1','p',4),su=(U,'i2','d',2),sc=(Cc,'u1','p',4),si=(sidx,'u2' if small else 'u4','i'),gp=(p,'i2','d',3),gn=(gn_,'i1','p',4),gi=(gx_,'u2' if len(u)<65536 else 'u4','i'),id=(rows,'f4'),hg=(H-hb,'u2','g',129),hf=(hf[i0:i0+129,j0:j0+129],'i1'),hk=(hk[i0:i0+129,j0:j0+129],'u1'),cs=(s1,'f4'),ct=(s4,'f4'),cc=(s2,'f4'),cb=(s3,'f4'),mk=(mk,'u1','g',256),ms=(ms,'u1','g',128),wb=(webp(base[(7-j)*512:(7-j)*512+512,i*512:i*512+512]),'u1'),wr=(webp(roof[m0:m0+256,n0:n0+256]),'u1')))
            for n_,v in dict(tris=len(sidx)//3,ground=len(a)//3,inst=len(rows),seg=len(s1),floor=len(s4),post=len(s2),box=len(s3)).items():chk[n_]+=v
            # ---- far: shells of houses with their windows, trees, coarse ground
            FV=[];FC=[[],[]]
            for i_ in ob:
                q=O[i_]
                if q[1] not in('building','structure','train') or q[4]<0:continue
                v0,ox,oz=C[q[4]][:3]
                for cl,mn in((0,.35),(2,.4)):
                    s,n=q[5][cl]
                    if not n:continue
                    t=si[s:s+n].reshape(-1,3)+v0;w_=sp[t].astype(np.float32)/200;keep=tri_area(w_)>mn;mm=sn[t[:,0],3]
                    if cl==2:keep&=mm==32
                    else:keep&=~((mm>=33)&(mm<40)) if q[1]!='building' else np.ones(len(t),bool)
                    t=t[keep]
                    if not len(t):continue
                    v=t.ravel();p_=sp[v].astype(np.int32)+np.round(np.array((ox-x,-y0,oz-z))*200).astype(np.int32);nn=sn[v].copy();cc_=sc[v].copy()
                    if cl==0:
                        rf=(nn[:,3]>=20)&(nn[:,3]<25)
                        if rf.any():      # roofs carry their photo colour in the corners
                            wm=w_[keep].mean(1)[np.arange(len(v))//3][rf]+(ox,0,oz);px_=np.clip(((wm[:,0]+E_)/1.2).astype(int),0,1023);pz_=np.clip(((E_-wm[:,2])/1.2).astype(int),0,1023);col=srgb(np.clip(lin(roof2[pz_,px_]/255.)*(cc_[rf,:1]/255.)*1.99,0,1));cc_[rf,:3]=np.round(col*255);nn[rf,3]=np.array((3,4,5,9,19))[nn[rf,3]-20]
                    FC[cl//2].append((p_,nn,su[v],cc_))
            FA=[];st=0;FR=[[0,0]]*4
            for q,l in enumerate(FC):
                n=sum(len(e[0]) for e in l);FR[q*2]=[st,n];st+=n;FA+=l
            if FA:
                P_,Nn,Uu,Cl=[np.concatenate([e[q] for e in FA]) for q in range(4)];ky=np.zeros(len(P_),[('p','<i2',3),('n','i1',4),('u','<i2',2),('c','u1',4)]);ky['p']=P_;ky['n']=Nn;ky['u']=Uu;ky['c']=Cl;bb=ky.view(np.dtype((np.void,ky.dtype.itemsize)));_,f_,iv=np.unique(bb,return_index=True,return_inverse=True);od=np.argsort(f_);rk=np.empty(len(f_),np.int64);rk[od]=np.arange(len(f_));q=ky[f_[od]];fi=rk[iv.ravel()]
            else:q=np.zeros(0,[('p','<i2',3),('n','i1',4),('u','<i2',2),('c','u1',4)]);fi=np.zeros(0,int)
            assert len(q)<65536;far_t+=len(fi)//3
            tr=[(m,s,n) for m,s,n in ins if M[m].get('tree')];fr=np.concatenate([rows[s:s+n] for _,s,n in tr]) if tr else rows[:0];fins=[];st=0
            for m,s,n in tr:fins.append([m,st,n]);st+=n
            h17=H[::8,::8];tile=fc[m0:m0+256,n0:n0+256].reshape(64,4,64,4,3).mean((1,3));tile=np.round(srgb(np.clip(tile,0,1))*255);ys=[float(H.min())/1000-30,float(H.max())/1000-30]
            hi=max([float(q['p'][:,1].max())/200+y0 if len(q) else -99]+[float(r_[1]+y0+M[m]['h']*r_[5]) for m,s,n in tr for r_ in rows[s:s+n]]+[ys[1]])
            far,rawf=pack_file(dict(c=[cx,cz],y=y0,h=hb-30000-y0*1000,box=[ys[0]-1.5-y0,hi+.5-y0],r=FR,inst=fins),dict(sp=(q['p'],'i2','d',3),sn=(q['n'],'i1','p',4),su=(q['u'],'i2','d',2),sc=(q['c'],'u1','p',4),si=(fi,'u2','i'),id=(fr,'f4'),hg=(h17-hb,'u2'),fb=(tile,'u1')))
            nm=[]
            for tg,b in(('n',near),('f',far)):f='c/%s%d_%d-%s.bin'%(tg,cx,cz,hashlib.sha1(b).hexdigest()[:8]);open(out+f,'wb').write(b);nm.append(f)
            man['%d,%d'%(cx,cz)]=[nm[0],len(near),raw,nm[1],len(far),rawf,round(ys[0],1),round(hi,1)]
    keep={q for v in man.values() for q in(v[0],v[3])};[os.remove(out+'c/'+f) for f in os.listdir(out+'c') if 'c/'+f not in keep]
    # every triangle, model and solid thing exactly once
    tot=dict(tris=len(si)//3,ground=len(gi)//3,inst=len(ID),seg=len(cs),floor=len(ct),post=len(cc),box=len(cb));print('parts',len(man),'content',chk,'same as the whole map:',chk==tot);assert chk==tot,(chk,tot)
    core,craw=pack_file(dict(models=[{k:v for k,v in m.items() if k not in('o','n')} for m in M]),{k:(A[k],J['a'][k][2]) for k in('mp','mn','mu','mc','mi')});open(out+'core.bin','wb').write(core)
    mj=dict(v=2,E=E_,size=CH,zone=[[za,zb]],build=J['build'],start=J['start'],car=J['car'],streets=[[n,round(x+za*2*E_,1),round(z+zb*2*E_,1),t] for n,x,z,t in J.get('streets',[])],limits=[[za*2*E_-505,zb*2*E_-505,za*2*E_+505,zb*2*E_+505]],core=['core.bin',len(core),craw],chunks=man)
    json.dump(mj,open(out+'map.json','w'),ensure_ascii=False,separators=(',',':'));n=sum(v[1] for v in man.values());f=sum(v[4] for v in man.values());print('near files MB',round(n/1e6,2),'largest kB',max(v[1] for v in man.values())//1000,'far files kB',f//1000,'far triangles',far_t,'core kB',len(core)//1000);return mj
if __name__=='__main__':a=sys.argv[1:];run(*(int(v) for v in a[:2]),*a[2:3]) if len(a)>1 else run()
