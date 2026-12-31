# closing pieces must not lie in front of something that is drawn already, nor cut through it
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections
import cover as CV
O=pickle.load(open('patches3.pkl','rb'));sc,T,TN,TM,TC,K=CV.scene();WM=np.isin(TM,[0,1,2,108,109,110,129]);WC=T[WM].mean(1);WA=np.linalg.norm(np.cross(T[WM][:,1]-T[WM][:,0],T[WM][:,2]-T[WM][:,0]),axis=1);WMt=TM[WM];WCl=TC[WM]
keep=[];bad=0
for i,o in enumerate(O):
    if o['b']==1588:continue                       # hand-made house of the old village, its own backs are enough
    if o['k']=='R' and o['n'][1]<-.25:o['look']=(64,150,142,130)
    if o['k']=='W' and o['look'][0] in(64,65,66,6,7,142,143) and not(o['look'][0]==64 and o['look'][1]<100):
        d=np.linalg.norm(WC-o['V'].mean(0),axis=1);m=np.flatnonzero(d<7);cc=collections.Counter()
        for j in m:cc[(int(WMt[j]),*[int(v) for v in WCl[j]])]+=float(WA[j])
        if cc:print('look',o['b'],o['look'],'->',cc.most_common(1)[0][0]);o['look']=cc.most_common(1)[0][0]
    sm=CV.samples(o['V'],o['t'],.3)
    if not sm:continue
    P=np.array([p for p,_ in sm]);n=o['n'];c=P.mean(0)
    def fronts(d0,d1):
        """share of samples with a drawn surface facing the same way between d0 in front and d1 behind the piece"""
        q=(P+n*d0).astype(np.float32);d=np.repeat((-n)[None],len(P),0).astype(np.float32);rest=np.full(len(P),d0+d1);al=np.arange(len(P));hit=np.zeros(len(P),bool)
        for _ in range(8):
            if not len(al):break
            r=sc.run(q[al],d[al],output=1);h=(r['primID']>=0)&(r['tfar']<rest[al]);p=r['primID'][h];j=al[h];f=(d[j]*TN[p]).sum(1)<-.3;hit[j[f]]=True;j=j[~f];t=r['tfar'][h][~f]+.003;q[j]+=d[j]*t[:,None];rest[j]-=t;al=j
        return hit.mean()
    behind=fronts(-.004,.6);near=fronts(.10,.0);odd=o['look'][0] in(64,6,65,66,141) and o['n'][1]>-.25 or o['k']=='W' and o['look'][0] in(3,4,5,9,20,21,22,23)
    f=dict(i=i,b=o['b'],k=o['k'],look=o['look'],c=c.round(1).tolist(),behind=round(float(behind),2),near=round(float(near),2),odd=odd,A=round(sum(w for _,w in sm),1))
    if behind>.22 or near>.35 or odd and behind>.08:bad+=1;print('drop',f)
    else:keep.append(o)
print('kept',len(keep),'of',len(O));pickle.dump(keep,open('patches4.pkl','wb'))
import prune_write as PW;PW.write(keep)
print(collections.Counter(o['look'][0] for o in keep))
