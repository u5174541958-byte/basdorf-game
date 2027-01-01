"""Where no blades of grass may grow: cells of 0.6 m with a slab, terrace, step or floor just above the ground. Writes rawmisc/clear.json anew; of the old list only the shops stay."""
import sys,os,json,numpy as np,multiprocessing as mp
from soup import *
from PIL import Image,ImageDraw
def one(k):
    m,a,s=soup(*k)
    if s is None:return k,[]
    P,mt,src,num,c,n,u=s;q=(n[:,1].astype(float)>95)&(mt!=172);P=P[q];C=P.mean(1);g=height(m,a,C[:,0],C[:,2]);h=C[:,1]-g;q=(h>.006)&(h<.75);P=P[q];S=768;im=Image.new('1',(S,S));d=ImageDraw.Draw(im);X=(P[...,0]-m['x']+76.8)/153.6*S;Z=(76.8-(P[...,2]-m['z']))/153.6*S
    for x,z in zip(X,Z):
        if x.max()<0 or z.max()<0 or x.min()>S or z.min()>S:continue
        d.polygon([(float(x[i]),float(z[i])) for i in range(3)],fill=1)
    b=np.array(im).reshape(256,3,256,3).sum((1,3));kd=a['kind'].reshape(256,256);w=(b>=5)&((kd==0)|(kd==5));return k,np.flatnonzero(w.ravel()).tolist()
if __name__=='__main__':
    f=WORK+'rawmisc/clear.json';bak=LIFE+'clear.json'
    if not os.path.exists(bak):open(bak,'w').write(open(f).read())
    O=json.load(open(bak));new={}
    with mp.Pool(2) as p:
        for k,l in p.imap_unordered(one,parts(),chunksize=4):
            old=O.get(f'{k[0]}_{k[1]}',[]) if k[1]<0 or k==(0,1) else [];w=sorted(set(l)|set(old))
            if w:new[f'{k[0]}_{k[1]}']=w
    json.dump(new,open(f,'w'));print('parts',len(new),'cells',sum(len(v) for v in new.values()),'before',sum(len(v) for v in O.values()),'at the villa',len(new.get('-1_8',[])),len(new.get('-2_8',[])))
