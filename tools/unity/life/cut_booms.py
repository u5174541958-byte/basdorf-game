"""The booms of the level crossings move in this edition: their triangles are taken out of the finished map. Writes booms.json (cabinet, heading of the closing boom, length)."""
import sys,os,json,struct,shutil,numpy as np
from soup import dec,RAW,LIFE
from raw import load,T
yaw=lambda v:np.degrees(np.arctan2(v[0],v[1]))
# cabinets of the crossing at the main road: measured in the map; direction towards the middle of the road. The other crossing: planb.py of the street tools
A_=[((-118.57,796.55),70.4,4.2),((-121.,794.68),70.4,2.3),((-124.5,802.1),70.4,2.3),((-122.36,807.26),70.4,4.6),((-116.7,818.64),250.4,4.2),((-112.49,807.29),250.4,4.6),((-110.77,812.27),250.4,2.3),((-114.2,822.65),250.4,2.3)]
B_=[((-207.2,465.4),287.,4.6),((-209.,481.9),130.,4.2),((-190.9,481.2),330.,4.4),((-190.6,492.4),152.,4.4)]
COL={(196,30,34),(238,238,232),(176,26,28),(104,110,108),(120,126,124),(60,64,62),(96,100,100)};CAB=(84,110,98)
out=[];bak=LIFE;os.makedirs(bak,exist_ok=True)
for k,L in(((-1,5),A_),((-2,3),B_)):
    f=f'{RAW}part_{k[0]}_{k[1]}.bin'
    if not os.path.exists(bak+os.path.basename(f)):shutil.copyfile(f,bak+os.path.basename(f))
    raw=bytearray(open(bak+os.path.basename(f),'rb').read());n=struct.unpack('<I',raw[:4])[0];J=json.loads(raw[4:4+n]);o=4+n;a,l,t=J['a']['ri'];ri=np.frombuffer(raw,'<u4',l//4,o+a).copy();m,ar=load(bak+os.path.basename(f));V=ar['rv'].reshape(-1,20);cut={};cab={}
    for e in m['roads']:
        for n0,nv,k0,nk in e['L']:
            if not nk:continue
            p,_,mt,c,_=dec(V[n0:n0+nv],m['x'],m['y'],m['z']);tr=ri[k0:k0+nk].reshape(-1,3);P=p[tr];C=P.mean(1);col=c[tr[:,0],:3]
            for j,((x,z),yw,ln) in enumerate(L):
                near=(np.hypot(C[:,0]-x,C[:,2]-z)<.95)
                q=near&np.isin(mt[tr[:,0]],(65,66))
                top=q&(np.abs(col.astype(int)-CAB).sum(1)==0)
                if top.any() and not e['far']:w=P[top].reshape(-1,3);cab[j]=((w[:,0].min()+w[:,0].max())/2,(w[:,2].min()+w[:,2].max())/2,w[:,1].max())
                q&=np.array([tuple(int(v) for v in cc) in COL for cc in col])
                if q.any():
                    lo=P[q][:,:,1].min();ix=np.flatnonzero(q);tr[ix]=0;cut[j]=cut.get(j,0)+len(ix)
            ri[k0:k0+nk]=tr.ravel()
    raw[o+a:o+a+l]=ri.tobytes();open(f,'wb').write(raw);print(k,'cut',cut,'cabinets',{j:tuple(round(float(v),2) for v in c) for j,c in cab.items()})
    for j,((x,z),yw,ln) in enumerate(L):
        if j not in cab:print('no cabinet',k,j,(x,z));continue
        X,Z,Y=cab[j];out.append(dict(x=round(float(X),3),z=round(float(Z),3),y=round(float(Y)-.035-.14,3),yaw=yw,l=ln,g=0 if k==(-1,5) else 1,w=.24 if ln>3 else .17))
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'booms.json'),'w'));print(len(out))
