"""Ways over the junctions, stops at lights and level crossings, the finished network.   graph.py OUT -> life.bpk blocks life.ln life.lp life.ls, network.png"""
import pickle,math,collections,sys,numpy as np
import roads as R
from roads import free,LN,PC,at,TREE
import json
def unit(v):return v/max(1e-9,np.hypot(*v))
for i,l in enumerate(LN):l['i']=i;l['out']=[];l['dead']=False
by=collections.defaultdict(list)
for l in LN:by[l['a']].append(l)
CN=[];bad=0
def bez(p0,t0,p1,t1):
    d=np.hypot(*(p1-p0));c=unit(t0)@unit(t1);h=max(.05,math.acos(max(-1.,min(1.,c))));k=d*(4/3)*math.tan(h/4)/(2*math.sin(h/2));u=np.linspace(0,1,max(3,int(d*1.5)))[:,None];return (1-u)**3*p0+3*(1-u)**2*u*(p0+t0*k)+3*(1-u)*u*u*(p1-t1*k)+u**3*p1
for l in LN:
    for m in by[l['b']]:
        if str(l['b']).startswith('exit') or m['e']==l['e']:continue
        p0,p1=l['P'][-1],m['P'][0];t0=unit(l['P'][-1]-l['P'][-2]);t1=unit(m['P'][1]-m['P'][0]);c=float(t0@t1)
        if c<-.85:continue
        if np.hypot(*(p1-p0))>42:continue
        Q=bez(p0,t0,p1,t1);f=free(Q).min()
        if f<.92:
            # a wider or a narrower bend may be free
            best=(f,Q)
            for s in(.25,.45,.62,.8):
                d=np.hypot(*(p1-p0));u=np.linspace(0,1,max(3,int(d*1.5)))[:,None];q=(1-u)**3*p0+3*(1-u)**2*u*(p0+t0*d*s)+3*(1-u)*u*u*(p1-t1*d*s)+u**3*p1;g=free(q).min()
                if g>best[0]:best=(g,q)
            f,Q=best
        if f<.92:bad+=1;continue
        sd=float(t0[0]*t1[1]-t0[1]*t1[0]);CN.append(dict(f=l['i'],t=m['i'],P=Q,node=l['b'],turn=0 if c>.8 else 1 if sd<0 else -1))      # 1 right, -1 left
        l['out'].append(len(CN)-1)
# lanes without a way out are left away, step by step
alive=set(range(len(LN)))
while True:
    k=[i for i in alive if not str(LN[i]['b']).startswith('exit') and not any(CN[c]['t'] in alive for c in LN[i]['out'])]
    if not k:break
    alive-=set(k)
# lanes nobody can reach stay usable as starting places; single streets need both directions or none
print('ways over junctions',len(CN),'not free',bad,'lanes alive',len(alive),'km %.1f'%(sum(len(LN[i]['P']) for i in alive)/1000))
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f=plt.figure(figsize=(14,14));ax=f.add_subplot();
    for l in LN:
        c='#bbb' if l['i'] not in alive else 'r' if l['h']=='secondary' else '#d90' if l['single'] else '#06c';ax.plot(*l['P'].T,c=c,lw=.8)
    for c in CN:
        if c['f'] in alive and c['t'] in alive:ax.plot(*c['P'].T,c='g',lw=.5)
    ax.set_aspect('equal');ax.grid(lw=.3);f.tight_layout();f.savefig(R.LIFE+'network.png',dpi=100)
