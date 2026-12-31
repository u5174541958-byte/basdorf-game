# lanes.bin for controls.js: a point every 6 m along the streets - x*16, z*16 (int16), direction (0-255), half width*20 (uint8).
# The middle is measured between the two edges of the asphalt in the ground mask of the game, so it follows the drawn street.
import sys,math,numpy as np
sys.path.insert(0,'/home/claude/rd');import net
K=np.load('/home/claude/yd/kind.npy',mmap_mode='r');kind=lambda x,z:K[min(3411,max(0,int((1523.4-z)/.6))),min(3411,max(0,int((x+523.2)/.6)))]
OUT=sys.argv[1] if len(sys.argv)>1 else 'lanes.bin';b=[]
for w in net.ways():
    if w.h not in('residential','secondary','tertiary','living_street','unclassified'):continue
    P=np.asarray(w.P,float)[:,:2];s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    for q in np.arange(3.,s[-1]-2.,6.):
        c=np.array([np.interp(q,s,P[:,i]) for i in(0,1)]);d=np.array([np.interp(q+1.5,s,P[:,i])-np.interp(q-1.5,s,P[:,i]) for i in(0,1)]);d/=np.hypot(*d)+1e-9;n=np.array([d[1],-d[0]]);e=[]
        if not(-498<c[0]<1498 and -498<c[1]<1498) or kind(*c)!=1:continue
        for f in(1,-1):
            t=.3
            while t<9 and kind(*(c+n*f*t))==1:t+=.3
            e.append(t-.15)
        h=min(5.,(e[0]+e[1])/2);c=c+n*(min(e[0],5.)-min(e[1],5.))/2;b.append((round(c[0]*16),round(c[1]*16),int(math.atan2(d[0],d[1])%(2*math.pi)/(2*math.pi)*256)&255,min(255,round(h*20))))
a=np.zeros(len(b),dtype=[('x','<i2'),('z','<i2'),('a','u1'),('h','u1')])
for i,v in enumerate(b):a[i]=v
a.tofile(OUT);print(len(a),'points')
