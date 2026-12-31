import numpy as np,cv2
o='/home/claude/geo/';N=10200
H=np.load(o+'ndsm.npy',mmap_mode='r');V=np.load(o+'ndvi.npy',mmap_mode='r');R=np.load(o+'rgbi.npy',mmap_mode='r')
E=np.lib.format.open_memmap('paved.npy',mode='w+',dtype=np.uint8,shape=(N,N))
S=1020
for i in range(0,N,S):
    a=max(0,i-20);b=min(N,i+S+20)
    v=cv2.GaussianBlur(np.array(V[a:b]).astype(np.float32),(0,0),1.3);h=np.array(H[a:b]).astype(np.float32);c=cv2.GaussianBlur(np.array(R[a:b,:,:3]).astype(np.float32),(0,0),1.)
    mx=c.max(2);mn=c.min(2);sat=(mx-mn)/np.maximum(mx,1);tan=(c[...,0]-c[...,2])/np.maximum(c[...,0]+c[...,2],1)
    e=np.clip((21-v)/9,0,1)*np.clip((.30-tan)/.10,0,1)*np.clip((mx-38)/22,.45,1)
    low=np.clip((90-h)/40,0,1);car=((h>90)&(h<235)&(v<9)).astype(np.float32)*.8;e=e*np.maximum(low,car)
    dark=mx<52;e=np.where(dark,np.minimum(e,.45),e)
    can=(h>220)&(v>14);e=np.where(can,.3,e)
    E[i:i+S]=(e*255).astype(np.uint8)[i-a:i-a+S]
E.flush()
