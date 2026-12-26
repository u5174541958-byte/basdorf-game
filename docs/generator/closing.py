"""the last steps of a build: shading of the walls, export, copies for the audits.
python3 closing.py   repeats them from /tmp/world_mid.pkl (left there by the finishing pass), about a minute"""
import json,pickle,sys
from pack import *
BUILD='0.11.0';START=[216.66,-337.83,-17.82];CAR=[218.4,-335.1,-103.247]
def shade(W,AO):
    """sky visibility in front of the surface, fading out with height"""
    for o in W.objs:
        for k in range(4):
            if not o.tri[k]:continue
            v=np.concatenate(o.tri[k]);o.tri[k]=[v]
            if k==2:continue
            p=v['p'];f=samp_(AO.astype(np.float32),p[:,0]+v['n'][:,0]*.9,p[:,2]+v['n'][:,2]*.9,.6);h=np.clip((p[:,1]-ground(p[:,0],p[:,2]))/4.5,0,1);a=np.where(v['n'][:,1]>.3,.5+.5*f,f*(1-h)+h*(.55+.45*f));a=np.where(v['n'][:,1]<-.5,a*.72,a);m=v['m']!=76;v['c'][m,3]=np.clip(a[m]*255,40,255).astype(np.uint8)
def export(W,streets):
    import export as X
    return X.export(W,WEB+'world.bin',dict(start=START,car=CAR,build=BUILD,streets=streets))
def save(W):
    pickle.dump([(o.name,o.kind,o.src,o.ok,o.col,[np.concatenate(t) if t else None for t in o.tri]) for o in W.objs],open(DATA+'world.pkl','wb'));pickle.dump(dict(W.inst),open(DATA+'inst.pkl','wb'))
if __name__=='__main__':
    import finish,streets,chunks;D,R=pickle.load(open(finish.MID,'rb'));W=World();W.models=D['models'];W.inst.update(D['inst'])
    for n,k,s,ok,f,ne,t,c in D['objs']:o=W.begin(n,k,s,ok,f,ne);o.tri=t;o.col=c
    finish.last(W,R);shade(W,np.load(DATA+'ao.npy'));export(W,streets.labels());save(W);chunks.run()
