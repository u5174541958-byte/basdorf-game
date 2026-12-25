"""checks that need no picture: culling boxes, model sizes, ground mesh without gaps, steps, parts that vanish far away"""
import sys,json,numpy as np,collections
sys.path.insert(0,'/home/claude/v11/audit');from world import load,town
J,A=load();P=town(J,A);si=A['si'];E=614.4;bad=0
print('cells',len(J['cells']),'objects',len(J['objs']),'models',len(J['models']),'instances',sum(m['n'] for m in J['models']))
# 1 every triangle inside the box that decides whether its cell is drawn
w=0
for c in J['cells']:
    b=np.array(c[3]);
    for s,n in c[4]:
        if n:
            q=P[si[s:s+n].astype(np.int64)+c[0]];w=max(w,(b[:3]-q.min(0)).max(),(q.max(0)-b[3:]).max())
    if c[5][1]:
        q=A['gp'].reshape(-1,3)[A['gi'][c[5][0]:c[5][0]+c[5][1]]]*np.array((1/50,1/500,1/50));w=max(w,(b[:3]-q.min(0)).max(),(q.max(0)-b[3:]).max())
print('1 cell boxes: largest overhang %.3f m'%w)
mp=A['mp'].reshape(-1,3)/200.;mi=A['mi']
for m in J['models']:
    v=np.concatenate([mp[mi[s:s+n]] for s,n in m['lod']]);r=np.sqrt((v[:,0]**2+(v[:,1]-m['h']*.5)**2+v[:,2]**2).max())
    if r>m['r']*1.001+.02 and m['n']:print('  model',m['name'],'radius %.2f needs %.2f'%(m['r'],r))
# 2 ground mesh: closed, no folds, no steep steps except kerbs
gp=A['gp'].reshape(-1,3)*np.array((1/50,1/500,1/50));gi=A['gi'].reshape(-1,3).astype(np.int64);key=np.round(gp*np.array((50,500,50))).astype(np.int64);u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();t=inv[gi];ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t=t[ok]
e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);k,c=np.unique(e,axis=0,return_counts=True);V=u/np.array((50.,500.,50.));mid=(V[k[:,0]]+V[k[:,1]])/2;L=np.linalg.norm(V[k[:,0]]-V[k[:,1]],axis=1);inside=(np.abs(mid[:,0])<613.5)&(np.abs(mid[:,2])<613.5)
o=inside&(c==1);print('2 ground: triangles',len(t),'open edges inside the map',int(o.sum()),'length %.2f m'%L[o].sum(),'edges with more than two faces',int((c>2).sum()))
if o.any():print('   first',[tuple(np.round(m,2)) for m in mid[o][:8]])
a=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);print('   faces turned down',int((a[:,1]>1e-6).sum()) if (a[:,1]<0).mean()>.5 else int((a[:,1]<-1e-6).sum()))
# 3 T junctions and height jumps: same place, different height
xz=np.round(V[:,[0,2]]*50).astype(np.int64);q,iv=np.unique(xz,axis=0,return_inverse=True);iv=iv.ravel();lo=np.full(len(q),1e9);hi=np.full(len(q),-1e9);np.minimum.at(lo,iv,V[:,1]);np.maximum.at(hi,iv,V[:,1]);d=hi-lo;print('3 vertical steps in the ground: count',int((d>.02).sum()),'largest %.3f m'%d.max(),'over 0.20 m:',int((d>.2).sum()),[tuple(q[i]/50.) for i in np.argsort(-d)[:5]])
# 4 slope of the ground where one walks
n=a/np.linalg.norm(a,axis=1,keepdims=True);ang=np.degrees(np.arccos(np.clip(np.abs(n[:,1]),0,1)));ar=np.linalg.norm(a,axis=1)/2;f=(ang>45)&(ang<80)&(ar>.02);print('4 steep natural ground 45-80 deg:',int(f.sum()),'faces, %.1f m2'%ar[f].sum())
# 5 parts of class 1 (drawn only near) that are large
B=json.load(open('/home/claude/v11/data/audit.json')) if False else None
