# where the drawn ground shows above the kerb stones: pokek.py [roads.bin]
import sys
sys.path.insert(0,'/home/claude/rd')
from base import *
import gzip
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/rd/roads.bin'
D=json.loads(gzip.open(F).read())
def p3(r):
    o=[];x=z=y=0
    for i in range(0,len(r),3):x+=r[i];z+=r[i+1];y+=r[i+2];o.append((x/100,z/100,y/200))
    return np.array(o)
W=[];n=0;L_=0.
for T in D['tiles']:
    for r in T.get('k',[]):
        w=r[0]/100;P=p3(r[1]);t=np.array(r[2])/200
        if len(P)<2:continue
        d=tangents(P[:,:2]);m=np.c_[d[:,1],-d[:,0]]
        for i in range(len(P)-1):
            l=np.hypot(*(P[i+1]-P[i])[:2]);k=max(2,int(l/.15));L_+=l
            for a in range(k+1):
                f=a/k;q=P[i]*(1-f)+P[i+1]*f;mm=m[i]*(1-f)+m[i+1]*f;top=q[2]+t[i]*(1-f)+t[i+1]*f;e=max(gnd(*(q[:2]+mm*s)) for s in(.02,w/2,w-.02))-top;n+=1
                if e>.001:W.append((round(e,3),round(float(q[0]),1),round(float(q[1]),1),round(float(t[i]),3),w,r[3]))
W.sort(reverse=True);print('kerb metres',round(L_),'samples',n,'below the ground',len(W),'by more than 1 cm',sum(w[0]>.01 for w in W))
c=collections.Counter(w[3]>.05 for w in W);print('high/low',c)
for w in W[:12]:print(w)
