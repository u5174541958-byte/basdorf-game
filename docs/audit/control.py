"""positive control for sweep.py: puts parts that stand 15-25 mm in front of a wall back into the plane of the wall and looks whether the test sees them"""
import sys,gzip,json,struct,os,shutil,numpy as np
from scipy.spatial import cKDTree
S='/home/claude/v11/web/';T='/tmp/ctl/';r=open(S+'world.bin','rb').read();z=r[:2]==b'\x1f\x8b';r=bytearray(gzip.decompress(r) if z else r);n=struct.unpack('<I',r[4:8])[0];J=json.loads(bytes(r[8:8+n]));b=(8+n+3)&~3;K={'i2':'<i2','i1':'i1','u1':'u1','u2':'<u2','u4':'<u4','f4':'<f4'}
def A(k):o,c,t=J['a'][k];return np.frombuffer(r,K[t],c,b+o)
sp=A('sp').reshape(-1,3);si=A('si');print({k:v for k,v in J.items() if k in('grid','cell','E')},J['cells'][1]);sc=A('sc') if 'sc' in J['a'] else None;out=[];ends=[c[0] for c in J['cells'][1:]]+[len(sp)]
rng=np.random.default_rng(3);order=rng.permutation(len(J['cells']))
for ci in order:
    c=J['cells'][ci];s,k=c[4][0]
    if k<300:continue
    ix=si[s:s+k].astype(int)+c[0];ox,oz=c[1],c[2];P=sp[ix].astype(float).reshape(-1,3,3)/200;N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);a=np.linalg.norm(N,axis=1)/2;ok=np.nonzero((a>.12)&(np.abs(N[:,1])<.1*a*2))[0]
    if len(ok)<4:continue
    U=N[ok]/np.linalg.norm(N[ok],axis=1)[:,None];C=P[ok].mean(1);t=cKDTree(C);got=0
    for i in rng.permutation(len(ok)):
        if a[ok[i]]>2.5:continue
        d=((C[i]-P[ok][:,0])*U).sum(1);same=(U@U[i]>.999)&(d>.012)&(d<.026)&(a[ok]>2*a[ok[i]])
        for j in np.nonzero(same)[0]:
            q=P[ok[j]];u=q[1]-q[0];v=q[2]-q[0];w=C[i]-q[0];uu,uv,vv,wu,wv=u@u,u@v,v@v,w@u,w@v;D=uv*uv-uu*vv;s_=(uv*wv-vv*wu)/D;t_=(uv*wu-uu*wv)/D
            if s_<.05 or t_<.05 or s_+t_>.95:continue
            e=ix[ok[i]*3:ok[i]*3+3];sp.flags.writeable and None;M=np.round((P[ok[i]]-U[i]*d[j])*200).astype(np.int16)
            for h,g in zip(e,M):struct.pack_into('<3h',r,b+J['a']['sp'][0]+int(h)*6,*[int(x) for x in g])
            out.append((float(ox+C[i][0]),float(C[i][1]),float(oz+C[i][2]),float(U[i][0]),float(U[i][2]),float(a[ok[i]])));got=1;break
        if got:break
    if len(out)>=60:break
os.makedirs(T+'src',exist_ok=True);open(T+'world.bin','wb').write(gzip.compress(bytes(r),1) if z else bytes(r))
for f in('index.html','tex.bin'):shutil.copy(S+f,T+f)
json.dump(out,open(T+'places.json','w'));print(len(out),out[:2])
