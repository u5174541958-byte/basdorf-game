# where the ground shows through covers, arrows and leaf pictures
import sys
sys.path.insert(0,'/home/claude/rd')
from base import *
import gzip
D=json.loads(gzip.open('/home/claude/rd/roads.bin').read())
SZ=dict(W=(.17,.17),G=(.17,.17),H=(.34,.22),T=(.9,.66),B=(.78,.78))
def p3(r):
    o=[];x=z=y=0
    for i in range(0,len(r),3):x+=r[i];z+=r[i+1];y+=r[i+2];o.append((x/100,z/100,y/200))
    return np.array(o)
cnt=collections.Counter();bad=collections.Counter();W=[]
for T in D['tiles']:
    for c in T.get('c',[]):
        k,x,z,a,y,gx,gz=c[0],c[1]/100,c[2]/100,c[3],c[4]/200,c[5]/1e3,c[6]/1e3;w,h=SZ[k];C,S_=math.cos(math.radians(a)),math.sin(math.radians(a));e=0
        for i in range(5):
            for j in range(5):
                u=(i/4-.5)*w*.96;v=(j/4-.5)*h*.96;X=u*C+v*S_;Z=v*C-u*S_;e=max(e,gnd(x+X,z+Z)-(y+X*gx+Z*gz+.008))
        cnt[k]+=1
        if e>.003:bad[k]+=1;W.append((round(e,3),k,round(x,1),round(z,1)))
    for r in T.get('a',[]):
        P=p3(r);n=len(P);c=P.mean(0);e=0
        for i in range(n):
            for f in(0,.25,.5,.75,1):
                for g in(0,.5):q=(P[i]*(1-f)+P[(i+1)%n]*f)*(1-g)+c*g;e=max(e,gnd(q[0],q[1])-q[2]-.010)
        cnt['a']+=1
        if e>.002:bad['a']+=1;W.append((round(float(e),3),'a',*c.round(1)))
    for l in T.get('l',[]):
        x,z,s,y=l[0]/100,l[1]/100,l[2]/100,l[4]/200;e=max(gnd(x+i*s*.35,z+j*s*.35)-y-(.024 if len(l)>5 else .014) for i in(-1,0,1) for j in(-1,0,1));cnt['l']+=1
        if e>.004:bad['l']+=1;W.append((round(e,3),'l',x,z))
print(dict(cnt),'through',dict(bad));W.sort(reverse=True,key=lambda w:w[0])
for w in W[:14]:print(w)
