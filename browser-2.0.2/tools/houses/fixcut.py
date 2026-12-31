# fix.bin without the repairs of houses that rehide.py takes away: python3 fixcut.py IN OUT
import sys,json,struct,gzip,pickle,numpy as np
from shapely.geometry import Polygon
from shapely import contains_xy
raw=open(sys.argv[1],'rb').read();gz=raw[:2]==b'\x1f\x8b';b=gzip.decompress(raw) if gz else raw;n=struct.unpack('<I',b[:4])[0];H=json.loads(b[4:4+n]);o=4+n;P=[Polygon(p).buffer(.85) for p in pickle.load(open('/home/claude/rl/hide.pkl','rb'))['poly']];out=[];cut=0
for q in H:
    k,close,al,nv,nc,ns,fv,fc,fs,ng,nh=q;x,z=[(int(v)+.5)*153.6 for v in k.split(',')];s=o;o+=al*56;t=o
    for c in(nc,fc):o+=c*5+(c&1)
    if ng:
        g=np.frombuffer(b,np.uint16,ng*3,o);o+=ng*6+int(g[2::3].astype(int).sum());o+=o&1
    if nh:o+=nh*8
    o=o+3&~3;T=b[s:t]
    if al:
        A=np.frombuffer(T,np.uint8).reshape(-1,56);C=A[:,8:44].copy().view(np.int32).reshape(-1,3,3)/200.;X=C[:,:,0]+x;Z=C[:,:,2]+z;hit=np.zeros(al,bool)
        for p in P:
            if p.distance(Polygon([(x-77,z-77),(x+77,z-77),(x+77,z+77),(x-77,z+77)]))<1:hit|=contains_xy(p,X.ravel(),Z.ravel()).reshape(-1,3).all(1)
        if hit.any():cut+=int(hit.sum());T=A[~hit].tobytes();q[1]=int((~hit[:close]).sum());q[2]=int((~hit).sum())
    out.append(T+b[t:o])
h=json.dumps(H,separators=(',',':')).encode();h+=b' '*((4-(len(h)+4)%4)%4);r=struct.pack('<I',len(h))+h+b''.join(q+b'\0'*(-len(q)%4) for q in out)
open(sys.argv[2],'wb').write(gzip.compress(r,9,mtime=0) if gz else r);print('repairs cut',cut,'bytes',len(r))
