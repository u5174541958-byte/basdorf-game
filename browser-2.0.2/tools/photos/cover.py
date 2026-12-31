# is there a roof, a scaffold or a wall of the game above or around this spot? the survey is older than some buildings of the game
import sys,numpy as np
sys.path.insert(0,'/home/claude/rl')
from free import *
UPR=np.array([0.,1.,0.])
def covered(x,z,top=26.):
    y=float(ground(x,z));P=np.array([[x+a,y+.5,z+b] for a,b in((0,0),(.9,0),(-.9,0),(0,.9),(0,-.9))]);t,i=TOWN.ray(P,UPR,top);return bool(np.isfinite(t).sum()>=2)
def room(x,z):
    """free radius for a crown, measured at three heights"""
    y=float(ground(x,z));return min(float(np.nanmin(TOWN.ray(np.tile([x,y+h,z],(32,1)),DIR,14.)[0])) for h in(2.2,4.5,7.))
if __name__=='__main__':
    import pickle
    T=pickle.load(open('trees.pkl','rb'))['inst']+pickle.load(open('swap.pkl','rb'))[1];B=pickle.load(open('bush.pkl','rb'))
    c=[t for t in T if covered(t[1],t[3])];print('trees',len(T),'covered',len(c),[(round(t[1]),round(t[3])) for t in c][:40]);c=[t for t in B if covered(t[1],t[3])];print('bushes',len(B),'covered',len(c),[(round(t[1]),round(t[3])) for t in c][:20])
    r=np.array([room(t[1],t[3]) for t in T]);print('free radius',np.percentile(r,[1,5,25,50]).round(1),(r<1.5).sum())
