"""Plants -> plants.bpk: all models of the town (the plants among them replaced by the grown ones), pictures of leaves and bark."""
import sys,os,json,pickle,struct,numpy as np,cv2,multiprocessing as mp
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);LIFE=os.path.join(H,"..","life")
T=os.path.join(H,'..');sys.path.insert(0,T);sys.path.insert(0,T+'/pack')
from paths import *
from raw import load
from bpk import *
import etcpak
from trees import MAT,BARK
def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def enc(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
def half(f):return (f[0::2,0::2]+f[1::2,0::2]+f[0::2,1::2]+f[1::2,1::2])*.25
def chain(f,srgb,cover=False,normal=False):
    """All smaller versions as BC7. cover: the share of pixels that the cut keeps stays the same. First row = upper edge, as v is turned in the shader."""
    o=[];n=0;c0=(f[...,3]>.5).mean() if cover else 0
    while True:
        q=f.copy()
        if cover and n:
            lo,hi=.25,4.
            for _ in range(14):
                m=(lo+hi)/2
                if (np.clip(f[...,3]*m,0,1)>.5).mean()>c0:hi=m
                else:lo=m
            q[...,3]=np.clip(f[...,3]*min(m,3.),0,1)
        if normal:
            v=np.stack([q[...,0]*2-1,q[...,1]*2-1],-1);q[...,:2]=v*.5+.5
        if srgb:q[...,:3]=enc(np.clip(q[...,:3],0,1))
        b=np.clip(np.round(q*255),0,255).astype(np.uint8);h,w=b.shape[:2]
        if h<4:b=np.pad(b,((0,4-h),(0,4-w),(0,0)),'edge')
        o.append(etcpak.compress_bc7(np.ascontiguousarray(b).tobytes(),b.shape[1],b.shape[0]));n+=1
        if h==1:break
        f=half(f)
    return b''.join(o),n
def sheet(j):
    k,i,which=j;q=pickle.load(open(WORK+'plants/sheets.pkl','rb'))[k]
    if which=='A':d,n=chain(np.concatenate([q['rgb'],q['a'][...,None]],-1).astype(np.float32),True,True)
    else:d,n=chain(np.stack([q['n'][...,0]*.5+.5,q['n'][...,1]*.5+.5,q['thin'],q['ao']],-1).astype(np.float32),False)
    p=deflate(d);return f'tLeaf{which}.{i}',len(d),p,(1024,1024,n,(3 if which=='A' else 2)|8<<16)
SRC=['bark_willow_02','bark_brown_02','knotted_pine_bark','sakura_bark','sakura_bark','pine_bark','trident_maple_bark'];MEAN=[(.155,.130,.105),(.135,.122,.095),(.150,.142,.118),(.135,.100,.078),(.50,.48,.45),(.155,.095,.062),(.125,.092,.070)];KEEP=[.55,.5,.5,.6,.25,.75,.6]
def bark(j):
    i,which=j;sys.path.insert(0,os.path.join(H,'..','photo'));from sources import ph
    o=ph(SRC[i]);c=lin(o['rgb']).astype(np.float32);m=c.mean((0,1));l=(c@np.array([.2126,.7152,.0722]))[...,None];l/=l.mean();t=np.array(MEAN[i],np.float32);c=(c/m*t)*KEEP[i]+l*t*(1-KEEP[i]);h=o['h'];h=(h-np.percentile(h,1))/(np.percentile(h,99)-np.percentile(h,1)+1e-6);h=np.clip(h,0,1)
    if i==4:                                                  # birch: white bark with dark stripes across, black clefts
        from scipy.ndimage import gaussian_filter as gf;B=lambda a,x,y:gf(a,(y,x),mode='wrap');R=np.random.RandomState(3);g=B(R.rand(1024,1024).astype(np.float32),26,2.2);g=(g-g.mean())/g.std();s=np.clip((g-1.45)*2.2,0,1);g2=B(R.rand(1024,1024).astype(np.float32),60,26);g2=(g2-g2.mean())/g2.std();p=np.clip((g2-1.7)*2.5,0,1);d=np.maximum(s*.85,p)[...,None];w=.86+.28*B(R.rand(1024,1024).astype(np.float32),14,5)[...,None];w/=w.mean();c=c*w*(1-d)+np.array([.045,.040,.036])*d*(.7+.6*l)
    if which=='A':d,n=chain(np.concatenate([np.clip(c,0,1),h[...,None]],-1).astype(np.float32),True)
    else:d,n=chain(np.stack([o['n'][...,0],o['n'][...,1],o['r'],o['ao']],-1).astype(np.float32),False)
    p=deflate(d);return f'tBark{which}.{i}',len(d),p,(1024,1024,n,(3 if which=='A' else 2)|1<<8|8<<16)
def models(pk):
    M,a=load(WORK+'raw/models.bin');v=a['b'].reshape(-1,24);ix=a['i'].astype(np.int64);O=pickle.load(open(WORK+'plants/trees.pkl','rb'));V=[];I=[];nv=ni=0;rows=[];g=lambda x:repr(round(float(x),4));DIST=dict(tree=[20,50,104,900],shrub=[15,40,190],hedge=[22,80,340],grass=[9,60])
    for m in M:
        nm=m['name'];lod=[]
        if nm in O:
            kind='tree' if m.get('tree') else 'hedge' if nm.startswith('hedge') else 'grass' if nm[:5] in('grass','weed1') else 'shrub';L=O[nm][:len(DIST[kind])-(1 if kind=='tree' else 0)];dist=DIST[kind][:len(L)] if kind=='grass' else DIST[kind]
            if kind in('tree','shrub'):                       # the map knows how wide every tree is: same width as the plants it was made with
                q=L[0][0];f=.96*m['w']/np.percentile(np.hypot(q[:,0],q[:,2]),99.5);f=1.18 if nm.startswith('pine') else f
                for l in L:l[0]=l[0]*np.array([f,1,f],np.float32);e=l[1]/np.array([f,1,f],np.float32);l[1]=e/np.linalg.norm(e,axis=1,keepdims=True)
                print(nm,'wider by',round(float(f),2),end='; ')
            for p,n,mt,u,c,i in L:
                b=np.zeros((len(p),24),np.uint8);b[:,:12]=p.astype('<f4').view(np.uint8).reshape(-1,12);b[:,12:15]=np.clip(np.round(n*127),-127,127).astype(np.int8).view(np.uint8);b[:,15]=mt;q=u.copy();k=(mt>=32)&(mt<64);q[k]/=32.;assert abs(q).max()<=1,(nm,abs(q).max());b[:,16:20]=np.round(q*32767).astype('<i2').view(np.uint8).reshape(-1,4);b[:,20:24]=np.clip(np.round(c*255),0,255);V.append(b);I.append(i.astype(np.int64)+nv);lod.append((ni,len(i)));nv+=len(p);ni+=len(i)
            p=L[0][0];h=p[:,1].max();w=np.hypot(p[:,0],p[:,2]).max() if kind!='hedge' else m['w'];r=np.linalg.norm(p-[0,h/2,0],axis=1).max();sl=1;leaf,tree=1,int(bool(m.get('tree')));scale=int(bool(m.get('scale')))
            rows.append([nm,lod,dist,r,h,w,leaf,tree,int(bool(m.get('noshadow'))),sl,scale])
        else:
            for s,c in m['lod']:
                q=ix[s:s+c];u,f=np.unique(q,return_inverse=True);V.append(v[u]);I.append(f.reshape(-1)+nv);lod.append((ni,c));nv+=len(u);ni+=c
            rows.append([nm,lod,m['dist'],m['r'],m['h'],m['w'],int(bool(m.get('leaf'))),int(bool(m.get('tree'))),int(bool(m.get('noshadow'))),int(m.get('sl') or 0),int(bool(m.get('scale')))])
    # ---- what moves: train, booms, cars of the traffic (tools/unity/life)
    sys.path.insert(0,LIFE);import train,cars
    for nm,(p,n,mt,u,c,i) in {**train.all_models(),**cars.all_cars()}.items():
        b=np.zeros((len(p),24),np.uint8);b[:,:12]=p.astype('<f4').view(np.uint8).reshape(-1,12);b[:,12:15]=np.clip(np.round(n*127),-127,127).astype(np.int8).view(np.uint8);b[:,15]=mt;b[:,16:20]=np.round(np.clip(u,-1,1)*32767).astype('<i2').view(np.uint8).reshape(-1,4);b[:,20:24]=np.clip(np.round(c*255),0,255);V.append(b);I.append(i.astype(np.int64)+nv)
        rows.append([nm,[(ni,len(i))],[400],np.linalg.norm(p,axis=1).max(),p[:,1].max(),np.hypot(p[:,0],p[:,2]).max(),0,0,0,0,0]);nv+=len(p);ni+=len(i)
    v=np.concatenate(V);i=np.concatenate(I).astype('<u4');p=v[:,:12].copy().view('<f4').reshape(-1,3);pk.add('models.p',planes4(p.T),(len(v),));pk.add('models.r',v[:,12:].T.tobytes(),(len(v),));pk.add('models.i',planes4(i),(len(i),))
    pk.add('models.t','\n'.join(';'.join([r[0],','.join(f'{s}:{c}' for s,c in r[1]),','.join(g(d) for d in r[2]),g(r[3]),g(r[4]),g(r[5])]+[str(x) for x in r[6:]]) for r in rows).encode());print('models',len(rows),'corners',len(v),'triangles',len(i)//3)
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else PACKS;pk=Pak();models(pk)
    with mp.Pool(2) as P:R=P.map(sheet,[(k,i,w) for k,i in MAT.items() for w in 'AB'])+P.map(bark,[(i,w) for i in range(len(SRC)) for w in 'AB'])
    k=0;print('plants',pk.write(out+'plants.bpk'));pk=Pak()
    def put(n,rs,d,m):pk.E.append((n,rs,len(d),pk.n,1,m));pk.D.append(d);pk.n+=len(d);e=-pk.n%8;pk.D.append(b'\0'*e);pk.n+=e
    for n,rs,d,m in R:
        if pk.n+len(d)>21e6:print('plants_tex',k,pk.write(out+f'plants_{k}.bpk'));k+=1;pk=Pak()
        put(n,rs,d,m)
    print('plants_tex',k,pk.write(out+f'plants_{k}.bpk'))
