# where the drawn ground (or a raised surface) shows through paint and strips: poke.py [roads.bin]
import sys
sys.path.insert(0,'/home/claude/rd')
from base import *
import gzip
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/rd/roads.bin'
D=json.loads(gzip.open(F).read())
px=[(p,math.cos(math.radians(p['a'])),math.sin(math.radians(p['a']))) for p in D['pads']]
def surf(x,z):
    """what is drawn below: ground, or the raised surface with its small offset"""
    y=gnd(x,z)
    for p,c,s in px:
        dx,dz=x-p['x'],z-p['z'];u=(dx*c-dz*s)/p['d'];v=(dx*s+dz*c)/p['d']
        if u<0 or v<0 or u>p['nx']-1 or v>p['nz']-1:continue
        i=min(p['nx']-2,int(u));j=min(p['nz']-2,int(v));f=u-i;g=v-j;o=j*p['nx']+i;n=p['nx']
        if not p['M'][j*(n-1)+i]:continue
        w=((1-f)*(1-g),f*(1-g),(1-f)*g,f*g);k=(o,o+1,o+n,o+n+1)
        if 'E' in p and sum(a*p['E'][b] for a,b in zip(w,k))<64:continue
        if 'S' in p:
            S_=(sum(a*p['S'][b] for a,b in zip(w,k))-128)/50;V_=(sum(a*p['V'][b] for a,b in zip(w,k))-128)/50
            if V_<-2.53 and S_<-.02:continue
        y=max(y,sum(a*p['Y'][b] for a,b in zip(w,k))/200+.008)
    return y
def p3(r):
    o=[];x=z=y=0
    for i in range(0,len(r),3):x+=r[i];z+=r[i+1];y+=r[i+2];o.append((x/100,z/100,y/200))
    return np.array(o)
DY=dict(s=.011,u=.010,b=.009,l=.009);tot=collections.Counter();bad=collections.Counter();W=[]
for T in D['tiles']:
    for r in T['p']:
        k=r[0]
        if r[1]<0:A,B=p3(r[2]),p3(r[3])
        else:
            P=p3(r[2]);d=tangents(P[:,:2]) if len(P)>1 else None;w=r[1]/200;m=np.c_[d[:,1],-d[:,0]]*w;A=np.c_[P[:,:2]-m,P[:,2]];B=np.c_[P[:,:2]+m,P[:,2]]
        for a,b,c,d in zip(A,A[1:],B[1:],B):
            L=np.hypot(*(b-a)[:2]);wd=np.hypot(*(d-a)[:2]);n=max(2,int(L/.2)+1);q=2 if wd<.2 else 4;worst=0;at=None
            for i in range(n+1):
                for j in range(q+1):
                    t,u=i/n,j/q;p=(a*(1-t)+b*t)*(1-u)+(d*(1-t)+c*t)*u;e=surf(p[0],p[1])-p[2]-DY.get(k,.010)
                    if e>worst:worst=e;at=p
            tot[k]+=1
            if worst>.002:bad[k]+=1;W.append((round(float(worst),3),k,round(float(at[0]),2),round(float(at[1]),2),round(float(L),2)))
print('quads',dict(tot),'poked through',dict(bad));W.sort(reverse=True)
for w in W[:25]:print(w)
import pickle;pickle.dump(W,open('/tmp/poke.pkl','wb'))
