"""Red surfaces (paving, running track) as quiet areas: world map 2048x2048, 1.2 m. Used by photo/ground.py."""
import sys,glob,io,numpy as np
import os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pack'))
from raw import load
from PIL import Image
from scipy import ndimage as nd
def red(raw):
    N=2048;C=np.zeros((N,N,3),np.float32);K=np.zeros((N,N),np.uint8);lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    for f in glob.glob(raw+'part_*_*.bin'):
        J,b=load(f);x=int(round((J['x']-76.8+614.4)/153.6))*128;y=int(round((1843.2-(J['z']+76.8))/153.6))*128
        if not(0<=x<=N-128 and 0<=y<=N-128):continue
        im=Image.open(io.BytesIO(b['wb'].tobytes())).convert('RGB');C[y:y+128,x:x+128]=lin(np.asarray(im.resize((128,128),Image.BOX)).astype(np.float32)/255);k=b['kind'].reshape(256,256);K[y:y+128,x:x+128]=k[::2,::2]
    hard=(K>=1)&(K<=3);w=nd.gaussian_filter(hard.astype(np.float32),1.2)+1e-3;q=np.stack([nd.gaussian_filter(C[...,i]*hard,1.2)/w for i in range(3)],-1);r=hard&(q[...,0]/np.maximum(q[...,2],.01)>1.55)
    a=r.sum();lab,n=nd.label(nd.binary_closing(r,np.ones((3,3)),2)&hard);s=nd.sum(np.ones_like(lab),lab,range(n+1));r=s[lab]>28;r[lab==0]=False;r&=hard            # at least 40 m2
    big=nd.binary_closing(r,iterations=5)&hard;inv=~big&hard;lab,n=nd.label(inv);s=nd.sum(np.ones_like(lab),lab,range(n+1));hole=s[lab]<260;hole[lab==0]=False;touch=nd.binary_dilation(big,iterations=1)
    r=big|(hole&nd.binary_closing(big,iterations=9)&hard);r=nd.median_filter(r.astype(np.uint8),5)>0;print('red cells before',int(a),'after',int((r&hard).sum()),'areas',nd.label(r)[1]);return r,K,C
