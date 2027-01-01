"""Everything that stops a car, as points on a map: samples of walls and posts that reach into the height of a car."""
import sys,os,glob,numpy as np,pickle
from soup import *
from scipy.ndimage import map_coordinates
O=[]
for f in sorted(glob.glob(RAW+'part_*_*.bin')):
    m,a=load(f);H=a['H'].reshape(129,129)
    def g(x,z):
        u=np.clip((x+76.8)/1.2,0,128);v=np.clip((76.8-z)/1.2,0,128);return map_coordinates(H,[v,u],order=1)
    s=a['seg'].reshape(-1,8).astype(float)
    if len(s):
        l=np.hypot(s[:,2]-s[:,0],s[:,3]-s[:,1]);n=np.maximum(1,np.ceil(l/.3)).astype(int);i=np.repeat(np.arange(len(s)),n+1);k=np.concatenate([np.linspace(0,1,q+1) for q in n]);x=s[i,0]+(s[i,2]-s[i,0])*k;z=s[i,1]+(s[i,3]-s[i,1])*k
        sg=(np.abs(s[:,0])<400)
        # positions in the raw files are in metres of the world
        X,Z=x-m['x'],z-m['z'];y=g(X,Z);top=s[i,5]+(s[i,6]-s[i,5])*k;ok=(s[i,4]<y+1.3)&(top>y+.16);O.append(np.c_[x,z,np.zeros(len(x)),top-y][ok])
    c=a['cir'].reshape(-1,5).astype(float)
    if len(c):
        y=g(c[:,0]-m['x'],c[:,1]-m['z']);ok=(c[:,3]<y+1.3)&(c[:,4]>y+.16);O.append(np.c_[c[:,0],c[:,1],c[:,2],c[:,4]-y][ok])
P=np.concatenate(O);print(len(P),P[:3].round(2),P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max());np.save(LIFE+'solid.npy',P.astype('f4'))
