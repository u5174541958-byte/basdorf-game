import sys,time,pickle
import os
from species import *
from leaves import WORK
os.makedirs(WORK+'plants',exist_ok=True)
t=time.time();L,A=all_sheets();print('made',round(time.time()-t,1),{k:len(v[0].P) for k,v in A.items()});O={}
for k,v in A.items():
    t=time.time();q=[x.bake(512 if len(v)==4 else 1024) for x in v];q=q*4 if len(q)==1 else q;one=len(v)==1;O[k]=dict(S=v[0].S,**{f:(q[0][f] if one else np.concatenate([np.concatenate([q[0][f],q[1][f]],1),np.concatenate([q[2][f],q[3][f]],1)],0)).astype(np.float32) for f in('rgb','a','n','ao','thin')});
    if k.startswith('wall'):                                  # no holes: dark inside of the hedge
        q=O[k];c=q['a'][...,None];q['rgb']=q['rgb']*c+np.array([.010,.014,.006],np.float32)*(1-c);q['ao']=q['ao']*(.35+.65*q['a']);q['thin']=q['thin']*q['a']*.5;q['a']=np.ones_like(q['a'])
    print(k,round(time.time()-t,1),'cover',O[k]['a'].mean().round(3))
pickle.dump(O,open(WORK+'plants/sheets.pkl','wb'))
from PIL import Image
K=list(O);w=640;c=4;o=Image.new('RGB',(c*w,-(-len(K)//c)*w))
for i,k in enumerate(K):
    q=O[k];n=q['n']/np.linalg.norm(q['n'],axis=-1,keepdims=True);l=np.clip(n@np.array([.35,.55,.75]),0,1)[...,None];img=q['rgb']*(l*2.6+.9*q['ao'][...,None]+.25);img=img*q['a'][...,None]+np.array([.30,.42,.62])*(1-q['a'][...,None]);o.paste(Image.fromarray((enc(np.clip(img*1.5,0,1))*255).astype(np.uint8)).resize((w,w),Image.LANCZOS),(i%c*w,i//c*w))
o.save(WORK+'plants/sheets.jpg',quality=90);print(o.size)
