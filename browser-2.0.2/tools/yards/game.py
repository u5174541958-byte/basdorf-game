# reads the web edition: map parts, colliders, meshes, props (absolute game coordinates)
import json,gzip,struct,os,numpy as np
D='/home/claude/basdorf-check/browser-2.0.2/dist/';PS=153.6
def manifest():
    s=open(D+'index.html',encoding='utf8').read();t='if(!window.__noboot)start(';return json.JSONDecoder().raw_decode(s[s.index(t)+len(t):])[0]
M=manifest()
TY=dict(f4='<f4',i4='<i4',u4='<u4',i2='<i2',u2='<u2',i1='i1',u1='u1')
class Part:
    def __init__(s,k,far=False):
        c=M['chunks'][k];s.k=k;raw=gzip.decompress(open(D+c[3 if far else 0],'rb').read());n=struct.unpack_from('<I',raw,4)[0];s.J=json.loads(raw[8:8+n]);s.raw=raw;s.base=(8+n+3)&~3
        s.x=(s.J['c'][0]+.5)*PS;s.z=(s.J['c'][1]+.5)*PS;s.y=s.J['y']
    def get(s,k):
        if k not in s.J['a']:return None
        a=s.J['a'][k];o,c,t=a[:3];e=a[3] if len(a)>3 else None;w=a[4] if len(a)>4 else 1
        if not e:return np.frombuffer(s.raw,TY[t],c,s.base+o)
        two=t in('u2','i2','u4');b=np.frombuffer(s.raw,'u1',c*2 if e=='d' else c if e=='p' or(e=='g' and t=='u1') else c*4 if t=='u4' else c*2,s.base+o)
        if e=='d':
            v=(b[:c].astype(np.int64)|b[c:2*c].astype(np.int64)<<8);v=(v>>1)^-(v&1);return np.cumsum(v.reshape(w,-1),1).T.astype(np.int16)
        if e=='p':return b.reshape(w,-1).T
        if e=='g':
            v=b[:c].astype(np.int64) if t=='u1' else b[:c].astype(np.int64)|b[c:2*c].astype(np.int64)<<8;v=np.cumsum(np.cumsum(v.reshape(-1,w),0),1);return v.astype(TY[t])
        v=b[:c].astype(np.int64)|b[c:2*c].astype(np.int64)<<8
        if t=='u4':v|=(b[2*c:3*c].astype(np.int64)|b[3*c:4*c].astype(np.int64)<<8)<<16
        z=v==0;h=np.cumsum(z)-z;return h-v
    def mesh(s):
        "positions, normals, material, uv, colour, index"
        p=s.get('sp')
        if p is None or not len(p):return None
        n=s.get('sn').astype(np.int16);nn=n[:,:3].astype(np.int8)
        return p/200.+np.array([s.x,s.y,s.z]),nn/127.,n[:,3]&255,s.get('su')/32767.,s.get('sc'),s.get('si').reshape(-1,3)
    def ground(s):
        a=s.get('hg').astype(np.int64);return a/1000.+s.J['h']/1000.+s.y,s.get('hf').astype(np.int8).reshape(129,129),s.get('hk').reshape(129,129)
parts=list(M['chunks'])
_g={}
def G(k):
    if k not in _g:p=Part(k);h,f,q=p.ground();h=h.copy();w=f<0;hh=h.copy();hh[w]-=q[w]/1000.;_g[k]=hh
    return _g[k]
def ground(x,z):
    "same triangles as the engine; arrays"
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));o=np.full(x.shape,np.nan);a=np.floor(x/PS).astype(int);b=np.floor(z/PS).astype(int)
    for i,j in set(zip(a.ravel(),b.ravel())):
        k=f'{i},{j}'
        if k not in M['chunks']:continue
        m=(a==i)&(b==j);h=G(k);u=(x[m]-i*PS)/1.2;v=((j+1)*PS-z[m])/1.2;I=np.clip(u.astype(int),0,127);Jj=np.clip(v.astype(int),0,127);f=u-I;g=v-Jj;A=h[Jj,I];Bb=h[Jj,I+1];C=h[Jj+1,I];Dd=h[Jj+1,I+1]
        e=(np.floor((x[m]+614.4)/1.2).astype(int)+np.floor((614.4-z[m])/1.2).astype(int))&1
        r0=np.where(f>g,A+(Bb-A)*f+(Dd-Bb)*g,A+(Dd-C)*f+(C-A)*g);r1=np.where(f+g<1,A+(Bb-A)*f+(C-A)*g,Dd+(C-Dd)*(1-f)+(Bb-Dd)*(1-g));o[m]=np.where(e==0,r0,r1)
    return o
if __name__=='__main__':
    p=Part('0,1');print(p.J.keys());print({k:v for k,v in p.J['a'].items()});print(p.J['cells'][0],len(p.J['cells']),p.J['inst'][:4]);m=p.mesh();print([np.shape(q) for q in m]);import collections;print(collections.Counter(m[2][m[5][:,0]].tolist()).most_common())
    print(ground([10,60,-3],[170,200.4,155]))
