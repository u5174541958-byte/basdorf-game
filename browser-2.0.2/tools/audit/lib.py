# geometry dump of the whole map: world coordinates, passes, facing
import numpy as np,json,os
G='/home/claude/au/geo/'
PASS=['solid','fine','decal','cut']
def load(k,kind='n',G=G):
    f=G+f'{k}.{kind}'
    if not os.path.exists(f+'.v'):return None
    b=np.fromfile(f+'.v',np.uint8).reshape(-1,20);ix=np.fromfile(f+'.i',np.uint32).reshape(-1,3);J=json.load(open(f+'.json'))
    p=b[:,:6].copy().view(np.int16).reshape(-1,3).astype(np.float32)*.005;V=p+np.array([J['x'],J['y'],J['z']],np.float32)
    r=np.full(len(ix),-1,np.int8);cell=np.full(len(ix),-1,np.int32)
    for c,q in enumerate(J['cells']):
        for i,(a,n) in enumerate(q):
            if n:r[a//3:(a+n)//3]=i;cell[a//3:(a+n)//3]=c
    return dict(k=k,V=V,N=b[:,8:11].copy().view(np.int8)/120.,M=b[:,11].copy(),UV=b[:,12:16].copy().view(np.int16).reshape(-1,2),C=b[:,16:20].copy(),I=ix,P=r,cell=cell,base=J['base'],J=J)
def parts(kind='n'):return sorted(f[:-4] for f in os.listdir(G) if f.endswith(f'.{kind}.v'))
GR=np.load('/home/claude/rd/rground.npy',mmap_mode='r')
def ground(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);u=np.clip((x+520)*5-.5,0,10198.99);v=np.clip((1520-z)*5-.5,0,10198.99);j=u.astype(int);i=v.astype(int);f=u-j;g=v-i;A=GR
    return (A[i,j]*(1-f)+A[i,j+1]*f)*(1-g)+(A[i+1,j]*(1-f)+A[i+1,j+1]*f)*g
