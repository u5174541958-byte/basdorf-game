import sys,json,numpy as np
sys.path.insert(0,'/home/claude/rd');sys.path.insert(0,'/home/claude/lt')
import net
A,B=json.load(open('/home/claude/rd/ll.json'));M=np.array([[A[0],A[1]],[B[0],B[1]]]);MI=np.linalg.inv(M)
def xz(lat,lng):return MI@np.array([lat-A[2],lng-B[2]])
if __name__=='__main__':
    st=float(sys.argv[1])
    for nm in sys.argv[2:]:
        for w in net.ways():
            if w.name==nm:
                P=w.P;L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
                if L[-1]<40:continue
                S=np.arange(st*.4,L[-1],st);x=np.interp(S,L,P[:,0]);z=np.interp(S,L,P[:,1]);print(nm,' '.join(f'{A[0]*a+A[1]*b+A[2]:.5f}/{B[0]*a+B[1]*b+B[2]:.5f}' for a,b in zip(x,z)))
